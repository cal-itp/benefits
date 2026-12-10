from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum

import sentry_sdk
from django.shortcuts import redirect
from django.utils import timezone

from benefits.core import models, session
from benefits.routes import routes

from . import analytics


class Status(Enum):
    # SUCCESS means the enrollment went through successfully
    SUCCESS = 1

    # SYSTEM_ERROR means the enrollment system encountered an internal error (returned a 500 HTTP status)
    SYSTEM_ERROR = 2

    # EXCEPTION means the enrollment system is working, but something unexpected happened
    # because of a misconfiguration or invalid request from our side
    EXCEPTION = 3

    # REENROLLMENT_ERROR means that the user tried to re-enroll but is not within the reenrollment window
    REENROLLMENT_ERROR = 4


@dataclass
class EnrollmentDecision:
    status: Status
    expiry_to_store: datetime | None = None
    expiry_to_send: datetime | None = None
    should_enroll: bool = False
    should_remove_expiry: bool = False


def _is_expired(expiry_date: datetime):
    """Returns whether the given datetime is in the past or not."""
    return expiry_date <= timezone.now()


def _is_within_reenrollment_window(expiry_date: datetime, reenrollment_date: datetime):
    """Returns if the current datetime is between the reenrollment_date and the expiry_date (the reenrollment window)."""
    return reenrollment_date <= timezone.now() < expiry_date


def _calculate_expiry(expiration_days: int):
    """Returns the expiry datetime, which should be midnight in the configured timezone of the (N + 1)th day from now,
    where N is expiration_days."""
    default_time_zone = timezone.get_default_timezone()
    expiry_date = timezone.localtime(timezone=default_time_zone) + timedelta(days=expiration_days + 1)
    expiry_datetime = expiry_date.replace(hour=0, minute=0, second=0, microsecond=0)

    return expiry_datetime


def _calculate_reenrollment_start(expiry: datetime, reenrollment_days: int) -> datetime:
    """Returns the first date at which reenrollment can occur (renenrollment_days before the expiry)."""
    return expiry - timedelta(days=reenrollment_days)


def resolve_enrollment_decision(
    request, flow: models.EnrollmentFlow, already_enrolled: bool, existing_expiry: datetime | None
) -> EnrollmentDecision:
    """
    Make a (provider-agnostic) enrollment decision given the inputs based on:

    - If the flow supports expiration or not (and whether or not that is a manually-entered expiration)
    - If the user is already enrolled or not
    - If the enrollment has an existing expiry or not
    - If the existing expiry is valid, within the reenrollment window, or expired
    """

    # flow supports manually-entered expiration for in-person enrollments
    if flow.supports_custom_expiration:
        if custom_expiry := session.enrollment_expiry(request):
            # get timedelta of days between today and custom_expiry in number of days
            today = datetime.now(tz=timezone.get_default_timezone()).replace(hour=0, minute=0, second=0, microsecond=0)
            days = (custom_expiry - today).days
            new_expiry = _calculate_expiry(days)
            return EnrollmentDecision(
                status=Status.SUCCESS,
                expiry_to_store=new_expiry,
                expiry_to_send=new_expiry,
                should_enroll=True,
            )
        else:
            # raise some kind of error about not having a new expiration date in the session
            ...

    # flow does not support expiration
    if not flow.supports_expiration:
        if not already_enrolled:
            # not yet enrolled
            return EnrollmentDecision(status=Status.SUCCESS, should_enroll=True)

        if existing_expiry is not None:
            # already enrolled with existing expiry: remove
            return EnrollmentDecision(status=Status.SUCCESS, should_remove_expiry=True)

        # already enrolled without existing expiry: no-op
        return EnrollmentDecision(status=Status.SUCCESS)

    # flow supports expiration
    new_expiry = _calculate_expiry(flow.expiration_days)

    # not yet enrolled and/or no existing expiry
    if not already_enrolled or existing_expiry is None:
        return EnrollmentDecision(
            status=Status.SUCCESS,
            expiry_to_store=new_expiry,
            expiry_to_send=new_expiry,
            should_enroll=True,
        )

    # already enrolled, with expired enrollment or within reenrollment window
    reenrollment_start = _calculate_reenrollment_start(existing_expiry, flow.expiration_reenrollment_days)
    if _is_expired(existing_expiry) or _is_within_reenrollment_window(existing_expiry, reenrollment_start):
        return EnrollmentDecision(
            status=Status.SUCCESS,
            expiry_to_store=new_expiry,
            expiry_to_send=new_expiry,
            should_enroll=True,
        )

    # already enrolled, not expired and not within reenrollment window
    return EnrollmentDecision(status=Status.REENROLLMENT_ERROR, expiry_to_store=existing_expiry)


def handle_enrollment_results(
    request,
    status: Status,
    verified_by: str,
    exception: Exception = None,
    enrollment_method: str = models.EnrollmentMethods.SELF_SERVICE,
    route_reenrollment_error=routes.ENROLLMENT_REENROLLMENT_ERROR,
    route_success=routes.ENROLLMENT_SUCCESS,
    route_system_error=routes.ENROLLMENT_SYSTEM_ERROR,
    card_category: str = None,
    card_scheme: str = None,
):
    """
    Handle the results of a provider enrollment call by sending the appropriate analytics events,
    and redirecting the user to the correct route.
    """
    flow = session.flow(request)
    agency = session.agency(request)
    group_id = str(session.group(request).group_id)  # needs to be a string for the API call
    match (status):
        case Status.SUCCESS:
            expiry = session.enrollment_expiry(request)
            oauth_extra_claims = session.oauth_extra_claims(request)
            # EnrollmentEvent expects a string value for extra_claims
            if oauth_extra_claims:
                str_extra_claims = ", ".join(oauth_extra_claims)
            else:
                str_extra_claims = ""

            agencies_to_report = [agency]
            agencies_to_report.extend(agency.group_agencies())

            for agency in agencies_to_report:
                event = models.EnrollmentEvent.objects.create(
                    transit_agency=agency,
                    enrollment_flow=flow,
                    enrollment_method=enrollment_method,
                    verified_by=verified_by,
                    expiration_datetime=expiry,
                    extra_claims=str_extra_claims,
                )
                event.save()

                analytics.returned_success(
                    request,
                    agency=agency,
                    enrollment_group=group_id,
                    transit_processor=agency.transit_processor_system_name,
                    enrollment_method=enrollment_method,
                    extra_claims=oauth_extra_claims,
                    card_scheme=card_scheme,
                    card_category=card_category,
                )

            return redirect(route_success)

        case Status.SYSTEM_ERROR:
            analytics.returned_error(
                request,
                str(exception),
                agency=agency,
                enrollment_group=group_id,
                transit_processor=agency.transit_processor_system_name,
                enrollment_method=enrollment_method,
            )
            sentry_sdk.capture_exception(exception)
            return redirect(route_system_error)

        case Status.EXCEPTION:
            analytics.returned_error(
                request,
                str(exception),
                agency=agency,
                enrollment_group=group_id,
                transit_processor=agency.transit_processor_system_name,
                enrollment_method=enrollment_method,
            )
            raise exception

        case Status.REENROLLMENT_ERROR:
            analytics.returned_error(
                request,
                "Re-enrollment error.",
                agency=agency,
                enrollment_group=group_id,
                transit_processor=agency.transit_processor_system_name,
                enrollment_method=enrollment_method,
            )
            return redirect(route_reenrollment_error)
