import re

from littlepay.api.client import Client
from littlepay.api.funding_sources import FundingSourceResponse
from requests.exceptions import HTTPError

from benefits.core import models, session
from benefits.enrollment.enrollment import Status
from benefits.enrollment_littlepay.enrollment import _get_group_funding_source, enroll as core_enroll
from benefits.enrollment_littlepay.routes import routes as littlepay_routes
from benefits.enrollment_littlepay.views import IndexView as SelfServiceIndexView, TokenView as SelfServiceTokenView
from benefits.in_person import mixins
from benefits.in_person.views.enrollment import _calculate_expiry_from_dt
from benefits.routes import routes


def enroll(self, request, card_token) -> tuple[Status, Exception, FundingSourceResponse]:
    """Override the core enroll method if we're handling a flow that does manual expiration when in-person.

    `self` must be passed because of how this function is now invoked from an overridable attribute on the IndexView class,
    which is needed to support it being overriden here, but it does not get used.
    """

    flow = session.flow(request)

    # If it's not a flow that uses manual expiration entry, kick it back to the core enroll method.
    if not flow.supports_custom_expiration:
        return core_enroll(self, request, card_token)

    # Otherwise, continue with a simpler enrollment for custom expirations only

    agency = session.agency(request)

    littlepay_config = agency.transit_processor
    client = Client(
        base_url=littlepay_config.api_base_url,
        client_id=littlepay_config.client_id,
        client_secret=littlepay_config.client_secret,
        audience=littlepay_config.audience,
    )
    client.oauth.ensure_active_token(client.token)
    funding_source = client.get_funding_source_by_token(card_token)
    group_id = str(session.group(request).group_id)  # needs to be a string for the API call

    expiration_date = _calculate_expiry_from_dt(session.enrollment_expiry(request))

    exception = None
    try:
        group_funding_source = _get_group_funding_source(client=client, group_id=group_id, funding_source_id=funding_source.id)
        already_enrolled = group_funding_source is not None
        if not already_enrolled:
            client.link_concession_group_funding_source(
                group_id=group_id, funding_source_id=funding_source.id, expiry=expiration_date
            )
        else:
            client.update_concession_group_funding_source_expiry(
                group_id=group_id, funding_source_id=funding_source.id, expiry=expiration_date
            )
        session.update(request, enrollment_expiry=expiration_date)  # update for display on success page
        status = Status.SUCCESS
    except HTTPError as e:
        if e.response.status_code >= 500:
            status = Status.SYSTEM_ERROR
            exception = e
        elif e.response.status_code == 409 and re.search(r"Funding source .+ already in group", e.response.text):
            # Handle situations where we errantly tried to link an already-enrolled funding source.
            # See: https://github.com/cal-itp/benefits/issues/3292
            status = Status.SUCCESS
        else:
            status = Status.EXCEPTION
            exception = Exception(f"{e}: {e.response.json()}")
    except Exception as e:
        status = Status.EXCEPTION
        exception = e

    return status, exception, funding_source


class TokenView(SelfServiceTokenView):
    """View handler for the enrollment auth token."""

    enrollment_method = models.EnrollmentMethods.IN_PERSON
    route_system_error = routes.IN_PERSON_ENROLLMENT_SYSTEM_ERROR
    route_server_error = routes.IN_PERSON_SERVER_ERROR


class IndexView(mixins.CommonContextMixin, SelfServiceIndexView):
    """View handler for the Littlepay in-person enrollment page."""

    enrollment_method = models.EnrollmentMethods.IN_PERSON
    route_enrollment_success = routes.IN_PERSON_ENROLLMENT_SUCCESS
    route_enrollment_retry = routes.IN_PERSON_ENROLLMENT_RETRY
    route_reenrollment_error = routes.IN_PERSON_ENROLLMENT_REENROLLMENT_ERROR
    route_server_error = routes.IN_PERSON_SERVER_ERROR
    route_system_error = routes.IN_PERSON_ENROLLMENT_SYSTEM_ERROR
    route_tokenize_success = littlepay_routes.IN_PERSON_ENROLLMENT_LITTLEPAY_INDEX
    template_name = "in_person/enrollment/index_littlepay.html"
    _enroll = enroll

    def _get_verified_by(self):
        return f"{self.request.user.first_name} {self.request.user.last_name}"
