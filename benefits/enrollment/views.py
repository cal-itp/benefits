"""
The enrollment application: view definitions for the benefits enrollment flow.
"""

import logging
from dataclasses import asdict, dataclass
from typing import Any, Optional

from django.template.defaultfilters import date
from django.urls import reverse
from django.views.generic import RedirectView, TemplateView

from benefits.core import models, session
from benefits.core.context_processors import formatted_gettext_lazy as _
from benefits.core.mixins import (
    AgencySessionRequiredMixin,
    EligibleSessionRequiredMixin,
    FlowSessionRequiredMixin,
    PageViewMixin,
)
from benefits.core.models import SystemName
from benefits.enrollment_init.routes import routes as init_routes
from benefits.routes import routes

from . import analytics

logger = logging.getLogger(__name__)


@dataclass
class EnrollmentIndex:
    alert_include: Optional[str] = ""

    def dict(self):
        return asdict(self)


@dataclass
class CalFreshEnrollmentIndex(EnrollmentIndex):
    def __init__(self):
        super().__init__(
            alert_include="enrollment/includes/alert-box--warning--calfresh.html",
        )


class IndexContextMixin(FlowSessionRequiredMixin):
    def get_context_data(self, **kwargs) -> dict[str, Any]:
        enrollment_index = {
            SystemName.COURTESY_CARD: EnrollmentIndex(),
            SystemName.REDUCED_FARE_MOBILITY_ID: EnrollmentIndex(),
            SystemName.CALFRESH: CalFreshEnrollmentIndex(),
        }
        context = enrollment_index.get(self.flow.system_name, EnrollmentIndex())
        return context.dict()


class IndexView(AgencySessionRequiredMixin, EligibleSessionRequiredMixin, RedirectView):
    """CBV for the enrollment landing page."""

    route_origin = routes.ENROLLMENT_INDEX

    def get_redirect_url(self, *args, **kwargs):
        route_name = self.agency.enrollment_index_route
        return reverse(route_name)

    def get(self, request, *args, **kwargs):
        flow = session.flow(request)
        group = models.EnrollmentGroup.objects.get(transit_agency=self.agency, enrollment_flow=flow)
        session.update(request, origin=reverse(self.route_origin), group=group)
        return super().get(request, *args, **kwargs)


class ReenrollmentErrorView(FlowSessionRequiredMixin, EligibleSessionRequiredMixin, TemplateView):
    """View handler for a re-enrollment attempt that is not yet within the re-enrollment window."""

    template_name = "enrollment/reenrollment-error.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        request = self.request

        flow = self.flow
        expiry = session.enrollment_expiry(request)
        reenrollment = session.enrollment_reenrollment(request)

        if flow.system_name == SystemName.CALFRESH:
            does_not_expire_until = _("Your CalFresh Cardholder transit benefit does not expire until")
            reenroll_on = _("You can re-enroll for this benefit beginning on")
            try_again = _("Please try again then.")

            context["paragraphs"] = [
                f"{does_not_expire_until} {date(expiry)}. {reenroll_on} {date(reenrollment)}. {try_again}"
            ]

        return context

    def get(self, request, *args, **kwargs):
        flow = self.flow

        if session.logged_in(request) and flow.supports_sign_out:
            # overwrite origin for a logged in user
            # if they click the logout button, they are taken to the new route
            session.update(request, origin=reverse(routes.LOGGED_OUT))

        return super().get(request, *args, **kwargs)


class NoTransitAccountErrorView(FlowSessionRequiredMixin, EligibleSessionRequiredMixin, TemplateView):
    """View handler for registration failure due to the tokenized card not being associated with an existing TransitAccount."""

    template_name = "enrollment/no_transit_account_error.html"
    route_origin = init_routes.ENROLLMENT_INIT_REGISTER_CARD

    def get(self, request, *args, **kwargs):
        # overwrite origin so that CTA takes user back to re-enter card details
        session.update(request, origin=reverse(self.route_origin))
        return super().get(request, *args, **kwargs)


class RetryView(AgencySessionRequiredMixin, FlowSessionRequiredMixin, EligibleSessionRequiredMixin, TemplateView):
    """View handler for a recoverable failure condition."""

    template_name = "enrollment/retry.html"
    enrollment_method = models.EnrollmentMethods.SELF_SERVICE

    def dispatch(self, request, *args, **kwargs):
        # for Littlepay, the Javascript in enrollment_littlepay/index.html sends a form POST to this view
        # to simplify, we check the method here and process POSTs rather than implementing as a FormView, which requires
        # instantiating the enrollment.forms.CardTokenizeFailForm, needing additional parameters such as a form id and
        # action_url, that are already specified in the enrollment_littlepay/views.IndexView
        #
        # Switchio doesn't use this view at all

        # call super().dispatch() first to ensure all mixins are processed (i.e. so we have a self.flow and self.agency)
        response = super().dispatch(request, *args, **kwargs)
        if request.method == "POST":
            agency = self.agency
            enrollment_group = str(self.group.group_id)  # needs to be a string for the API call
            transit_processor = agency.transit_processor_system_name
            analytics.returned_retry(
                request,
                agency=agency,
                enrollment_group=enrollment_group,
                transit_processor=transit_processor,
                enrollment_method=self.enrollment_method,
            )
            # TemplateView doesn't implement POST, just return the template via GET
            return super().get(request, *args, **kwargs)
        # for other request methods, we don't want/need to serve the retry template since users should only arrive via the form
        # POST, returning super().dispatch() results in a 200 User Error response
        return response


class SystemErrorView(AgencySessionRequiredMixin, FlowSessionRequiredMixin, EligibleSessionRequiredMixin, TemplateView):
    """View handler for an enrollment system error."""

    template_name = "enrollment/system_error.html"

    def get_origin_url(self):
        return self.agency.index_url

    def get(self, request, *args, **kwargs):
        # overwrite origin so that CTA takes user to agency index
        origin_url = self.get_origin_url()
        session.update(request, origin=origin_url)
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        # the Javascript in enrollment_littlepay/index.html and enrollment_switchio/index.html sends a form POST to this view
        # rather than implementing this view as a FormView, which requires instantiating the
        # enrollment.forms.CardTokenizeFailForm, we implement post() to simply return the template via get()
        # we thus avoid interfering with the view's lifecycle and dispatch() method
        return self.get(request, *args, **kwargs)


class SuccessView(PageViewMixin, FlowSessionRequiredMixin, EligibleSessionRequiredMixin, TemplateView):
    """View handler for the final success page."""

    template_name = "enrollment/success.html"
    only_active_agencies = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        agency = self.agency
        group_agencies = agency.group_agencies(only_active=self.only_active_agencies)

        if group_agencies:
            success_message = _(
                "You were not charged anything today. When boarding public transit at the following providers, tap this card "
                "and you will be charged a reduced fare:"
            )
            agency_short_names = agency.group_agency_short_names(only_active=self.only_active_agencies)
        else:
            success_message = _(
                "You were not charged anything today. When boarding public transit provided by {short_name}, tap this "
                "card and you will be charged a reduced fare.",
                short_name=self.agency.short_name,
            )
            agency_short_names = None

        context |= {
            "redirect_to": self.request.path,
            "success_message": success_message,
            "agency_short_names": agency_short_names,
        }
        return context

    def get(self, request, *args, **kwargs):
        session.update(request, origin=reverse(routes.ENROLLMENT_SUCCESS))

        flow = self.flow

        if session.logged_in(request) and flow.supports_sign_out:
            # overwrite origin for a logged in user
            # if they click the logout button, they are taken to the new route
            session.update(request, origin=reverse(routes.LOGGED_OUT))

        return super().get(request, *args, **kwargs)
