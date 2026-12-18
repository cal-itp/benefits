from django.shortcuts import redirect
from django.views.generic import FormView, TemplateView

from benefits.core.context_processors import formatted_gettext_lazy as _
from benefits.core.mixins import RecaptchaEnabledMixin
from benefits.eligibility.views import CTAButton
from benefits.metro_mobility_wallet.forms import TermsAcceptanceForm
from benefits.metro_mobility_wallet.models import EligibilityClaims
from benefits.metro_mobility_wallet.session import Session

from .mixins import MMWErrorHandlerMixin, TermsAcceptanceRequiredMixin


class TermsView(MMWErrorHandlerMixin, RecaptchaEnabledMixin, FormView):
    template_name = "metro_mobility_wallet/terms.html"
    form_class = TermsAcceptanceForm

    def form_valid(self, form):
        """If the form is valid, user agreed to terms."""
        mmw_session = Session(self.request)
        mmw_session.accepted_terms = True
        return redirect("metro_mobility_wallet:apply")


class ApplyView(MMWErrorHandlerMixin, TermsAcceptanceRequiredMixin, TemplateView):
    template_name = "metro_mobility_wallet/apply.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        apply_context = {
            "call_to_action_button": CTAButton(
                text=_("Get started with"),
                fallback_text="Login.gov",
                route="metro_mobility_wallet:cdt:login",
                extra_classes="login",
            ),
        }

        context.update(apply_context)
        return context


class EligibilityUnverifiedView(TemplateView):
    template_name = "metro_mobility_wallet/eligibility_unverified.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        session = Session(self.request)
        eligibility_claims = session.claims_request.eligibility_claim_list
        missing_claims = eligibility_claims - session.claims_result.verified.keys()

        claim_names = EligibilityClaims.objects.first()

        # this dict is ordered according to the order that the items should be displayed in.
        not_eligible_details_dict = {
            claim_names.age_claim: _("You're not 18 or older."),
            claim_names.resident_claim: _("Your home address isn't in Los Angeles County."),
            claim_names.low_income_claim: _("You didn't receive CalFresh (SNAP) benefits in the past three months."),
        }

        not_eligible_details = [copy for claim, copy in not_eligible_details_dict.items() if claim in missing_claims]

        if claim_names.age_claim in missing_claims:
            alternative_option_paragraph = _("You may be able to pay less for public transit with a reduced fare program.")
            primary_button_text = _("Get reduced fares at Metro")
            primary_button_link = "#TODO"
        elif claim_names.resident_claim in missing_claims:
            alternative_option_paragraph = _(
                "If your address has changed and you have an updated ID, you may be able to apply a different way."
            )
            primary_button_text = _("See other ways to apply")
            primary_button_link = "#TODO"
        else:
            alternative_option_paragraph = _("You may be able to apply a different way.")
            primary_button_text = _("See other ways to apply")
            primary_button_link = "#TODO"

        context.update(
            {
                "not_eligible_details": not_eligible_details,
                "alternative_option_paragraph": alternative_option_paragraph,
                "primary_button_text": primary_button_text,
                "primary_button_link": primary_button_link,
            }
        )

        return context
