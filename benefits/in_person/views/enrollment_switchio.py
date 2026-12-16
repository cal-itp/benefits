from django.conf import settings
from django.shortcuts import redirect
from requests import HTTPError

from benefits.core import models, session
from benefits.core.models.enrollment import EnrollmentFlow
from benefits.enrollment.enrollment import Status
from benefits.enrollment_switchio.api import EnrollmentClient
from benefits.enrollment_switchio.enrollment import enroll as core_enroll
from benefits.enrollment_switchio.models import SwitchioConfig, SwitchioGroup
from benefits.enrollment_switchio.routes import routes as switchio_routes
from benefits.enrollment_switchio.views import GatewayUrlView as SelfServiceGatewayUrlView, IndexView as SelfServiceIndexView
from benefits.in_person import forms, mixins
from benefits.in_person.views.enrollment import _calculate_expiry_from_dt
from benefits.routes import routes


def enroll(
    self, request, switchio_config: SwitchioConfig, flow: EnrollmentFlow, group: SwitchioGroup, token: str
) -> tuple[Status, Exception]:
    """Override the core enroll method if we're handling a flow that does manual expiration when in-person.

    `self` must be passed because of how this function is now invoked from an overridable attribute on the IndexView class,
    which is needed to support it being overriden here, but it does not get used.
    """

    # If it's not a flow that uses manual expiration entry, kick it back to the core enroll method.
    if not flow.supports_custom_expiration:
        return core_enroll(self, request, switchio_config, flow, group, token)

    # Otherwise, continue with a simpler enrollment for custom expirations only

    client = EnrollmentClient(
        api_url=switchio_config.enrollment_api_base_url,
        authorization_header_value=switchio_config.enrollment_api_authorization_header,
        private_key=switchio_config.private_key_data,
        client_certificate=switchio_config.client_certificate_data,
        ca_certificate=switchio_config.ca_certificate_data,
    )
    pto_id = switchio_config.pto_id
    group_id = group.group_id

    expiration_date = _calculate_expiry_from_dt(session.enrollment_expiry(request))

    exception = None
    try:
        client.add_group_to_token(
            pto_id=pto_id,
            group_id=group_id,
            token=token,
            expiry=expiration_date,
            timeout=settings.REQUESTS_TIMEOUT,
        )
        session.update(request, enrollment_expiry=expiration_date)  # update for display on success page
        status = Status.SUCCESS
    except HTTPError as e:
        if e.response.status_code >= 500:
            status = Status.SYSTEM_ERROR
            exception = e
        else:
            status = Status.EXCEPTION
            exception = Exception(f"{e}: {e.response.text}")
    except Exception as e:
        status = Status.EXCEPTION
        exception = e

    return status, exception


class GatewayUrlView(SelfServiceGatewayUrlView):
    """View handler for requesting a tokenization gateway registration from Switchio."""

    enrollment_method = models.EnrollmentMethods.IN_PERSON
    route_redirect = switchio_routes.IN_PERSON_ENROLLMENT_SWITCHIO_INDEX
    route_server_error = routes.IN_PERSON_SERVER_ERROR
    route_system_error = routes.IN_PERSON_ENROLLMENT_SYSTEM_ERROR


class IndexView(mixins.CommonContextMixin, SelfServiceIndexView):
    """View handler for the Switchio in-person enrollment page."""

    enrollment_method = models.EnrollmentMethods.IN_PERSON
    form_class = forms.CardTokenizeSuccessForm
    route_enrollment_success = routes.IN_PERSON_ENROLLMENT_SUCCESS
    route_reenrollment_error = routes.IN_PERSON_ENROLLMENT_REENROLLMENT_ERROR
    route_retry = routes.IN_PERSON_ENROLLMENT_RETRY
    route_server_error = routes.IN_PERSON_SERVER_ERROR
    route_system_error = routes.IN_PERSON_ENROLLMENT_SYSTEM_ERROR
    route_tokenize_success = switchio_routes.IN_PERSON_ENROLLMENT_SWITCHIO_INDEX
    template_name = "in_person/enrollment/index_switchio.html"
    _enroll = enroll

    def _get_verified_by(self):
        return f"{self.request.user.first_name} {self.request.user.last_name}"

    def get_context_data(self, **kwargs):
        """Add in-person specific context data."""
        context = super().get_context_data(**kwargs)

        if self.request.GET.get("state") == "tokenize":
            message = "Registering this contactless card for reduced fares…"
        else:
            message = "Connecting with payment processor..."

        context.update({"loading_message": message})
        return context

    def get(self, request, *args, **kwargs):
        if request.GET.get("error") == "canceled":
            # the user clicked the "Back" button on the Switchio tokenization gateway
            # send them back to the Admin index, similar to the Littlepay cancel button
            return redirect(routes.ADMIN_INDEX)

        return super().get(request, *args, **kwargs)
