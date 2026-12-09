from benefits.core import models
from benefits.enrollment_littlepay.routes import routes as littlepay_routes
from benefits.enrollment_littlepay.views import IndexView as SelfServiceIndexView, TokenView as SelfServiceTokenView
from benefits.in_person import mixins
from benefits.routes import routes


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

    def _get_verified_by(self):
        return f"{self.request.user.first_name} {self.request.user.last_name}"
