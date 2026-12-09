from django.shortcuts import redirect

from benefits.core import models
from benefits.enrollment_switchio.routes import routes as switchio_routes
from benefits.enrollment_switchio.views import GatewayUrlView as SelfServiceGatewayUrlView, IndexView as SelfServiceIndexView
from benefits.in_person import forms, mixins
from benefits.routes import routes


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

    def _get_verified_by(self):
        return f"{self.request.user.first_name} {self.request.user.last_name}"

    def get_context_data(self, **kwargs):
        """Add in-person specific context data."""
        context = super().get_context_data(**kwargs)

        if self.request.GET.get("state") == "tokenize":
            message = "Registering this contactless card for reduced fares..."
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
