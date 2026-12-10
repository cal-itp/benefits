from django.shortcuts import redirect
from django.views.generic import FormView

from benefits.core import models, session
from benefits.core.models.transit import TransitAgency
from benefits.eligibility import analytics as eligibility_analytics
from benefits.enrollment_littlepay.session import Session as LittlepaySession
from benefits.enrollment_switchio.session import Session as SwitchioSession
from benefits.in_person import forms, mixins
from benefits.routes import routes


class IndexView(mixins.CommonContextMixin, FormView):
    """CBV for the in-person eligibility flow selection form."""

    template_name = "in_person/eligibility.html"
    form_class = forms.InPersonEligibilityForm

    def dispatch(self, request, *args, **kwargs):
        """Initialize session state before handling the request."""

        LittlepaySession(request, reset=True)
        SwitchioSession(request, reset=True)

        agency = session.agency(request)
        if not agency:
            agency = TransitAgency.for_user(request.user)
            session.update(request, agency=agency)
        self.agency = agency
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        """Return the keyword arguments for instantiating the form."""

        kwargs = super().get_form_kwargs()
        kwargs["agency"] = self.agency
        return kwargs

    def form_valid(self, form):
        """If the form is valid, set enrollment flow, eligible session, and redirect."""

        flow_id = form.cleaned_data.get("flow")
        flow = models.EnrollmentFlow.objects.get(id=flow_id)
        session.update(self.request, flow=flow, eligible=True)
        eligibility_analytics.selected_flow(self.request, flow, enrollment_method=models.EnrollmentMethods.IN_PERSON)
        eligibility_analytics.started_eligibility(self.request, flow, enrollment_method=models.EnrollmentMethods.IN_PERSON)
        eligibility_analytics.returned_success(self.request, flow, enrollment_method=models.EnrollmentMethods.IN_PERSON)

        if flow.supports_custom_expiration:
            return redirect(routes.IN_PERSON_ENTER_EXPIRATION)

        return redirect(routes.IN_PERSON_ENROLLMENT)


class ExpirationView(mixins.CommonContextMixin, FormView):
    """CBV for entering a custom expiration date during in-person enrollment."""

    template_name = "in_person/expiration.html"
    form_class = forms.ExpirationForm

    def dispatch(self, request, *args, **kwargs):
        """Initialize session state before handling the request."""

        agency = session.agency(request)
        if not agency:
            agency = TransitAgency.for_user(request.user)
            session.update(request, agency=agency)
        self.agency = agency

        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        """If the form is valid, set the expiration date in the session and redirect."""

        # expiration_datetime was added to cleaned_data in form.clean()
        expiration_datetime = form.cleaned_data.get("expiration_datetime")
        session.update(self.request, enrollment_expiry=expiration_datetime)

        return redirect(routes.IN_PERSON_ENROLLMENT)
