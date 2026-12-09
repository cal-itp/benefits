from django.views.generic import FormView

from benefits.core import models
from benefits.enrollment import forms as enrollment_forms
from benefits.enrollment_init.routes import routes as init_routes
from benefits.enrollment_init.views import RegisterView as InitRegisterView
from benefits.in_person import mixins
from benefits.routes import routes


class IndexView(mixins.CommonContextMixin, InitRegisterView, FormView):
    """View handler for the INIT in-person enrollment page."""

    enrollment_method = models.EnrollmentMethods.IN_PERSON
    form_class = enrollment_forms.CardTokenizeSuccessForm

    route_enrollment_success = routes.IN_PERSON_ENROLLMENT_SUCCESS
    route_tokenize_success = init_routes.IN_PERSON_ENROLLMENT_INIT
    route_system_error = routes.IN_PERSON_ENROLLMENT_SYSTEM_ERROR

    template_name = "in_person/enrollment/index_init.html"

    def _get_verified_by(self):
        return f"{self.request.user.first_name} {self.request.user.last_name}"
