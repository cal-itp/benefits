from django.urls import reverse
from django.views.generic import TemplateView

from benefits.core import models
from benefits.core.mixins import AgencySessionRequiredMixin
from benefits.enrollment.views import (
    IndexView as SelfServiceEnrollmentIndexView,
    ReenrollmentErrorView as SelfServiceReenrollmentErrorView,
    RetryView as SelfServiceRetryView,
    SuccessView as SelfServiceSuccessView,
    SystemErrorView as SelfServiceSystemErrorView,
)
from benefits.in_person import mixins
from benefits.routes import routes


class IndexView(SelfServiceEnrollmentIndexView):
    """View that simply redirects to transit-processor-specific enrollment index route."""

    route_origin = routes.IN_PERSON_ENROLLMENT

    def get_redirect_url(self, *args, **kwargs):
        route_name = self.agency.in_person_enrollment_index_route
        return reverse(route_name)


class ReenrollmentErrorView(mixins.CommonContextMixin, AgencySessionRequiredMixin, SelfServiceReenrollmentErrorView):
    """View handler for a re-enrollment attempt that is not yet within the re-enrollment window."""

    template_name = "in_person/enrollment/reenrollment_error.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["flow_label"] = self.flow.label
        return context


class RetryView(mixins.CommonContextMixin, SelfServiceRetryView):
    """View handler for card verification failure."""

    template_name = "in_person/enrollment/retry.html"
    enrollment_method = models.EnrollmentMethods.IN_PERSON


class SystemErrorView(mixins.CommonContextMixin, SelfServiceSystemErrorView):
    """View handler for an enrollment system error."""

    template_name = "in_person/enrollment/system_error.html"

    def get_origin_url(self):
        return reverse(routes.ADMIN_INDEX)


class ServerErrorView(mixins.CommonContextMixin, AgencySessionRequiredMixin, TemplateView):
    """View handler for errors caused by a misconfiguration or bad request."""

    template_name = "in_person/enrollment/server_error.html"

    def post(self, request, *args, **kwargs):
        # the Javascript in in_person/index_littlepay.html sends a form POST to this view
        # rather than implementing this view as a FormView, which requires instantiating the
        # enrollment.forms.CardTokenizeFailForm, we implement post() to simply return the template via get()
        # we thus avoid interfering with the view's lifecycle and dispatch() method
        return super().get(request, *args, **kwargs)


class SuccessView(mixins.CommonContextMixin, AgencySessionRequiredMixin, SelfServiceSuccessView):
    """View handler for the final success page."""

    template_name = "in_person/enrollment/success.html"
    only_active_agencies = False

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Check SelfServiceSuccessView's agency_short_names to see if we have a group situation
        if context["agency_short_names"]:
            context["success_message"] = (
                "This rider can now use their contactless card to automatically receive a reduced fare "
                "when they tap-to-ride at the following transit providers:"
            )
        else:
            context["success_message"] = (
                "This rider can now use their contactless card to automatically receive a reduced fare "
                "when they tap-to-ride."
            )

        return context
