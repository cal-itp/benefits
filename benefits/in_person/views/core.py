from benefits.core.views import AdditionalAgenciesView as SelfServiceAdditionalAgenciesView
from benefits.in_person import mixins


class AdditionalAgenciesView(mixins.CommonContextMixin, SelfServiceAdditionalAgenciesView):
    """View handler for showing the list of agencies the customer will be enrolled at (if more than one)."""

    template_name = "in_person/additional-agencies.html"
    only_active_agencies = False
