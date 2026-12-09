from django.urls import reverse
from django.views.generic import TemplateView

from benefits.core import session
from benefits.metro_mobility_wallet.mixins import MMWErrorHandlerMixin
from benefits.metro_mobility_wallet.session import Session


class IndexView(MMWErrorHandlerMixin, TemplateView):
    """View for the Metro Mobility Wallet landing page."""

    template_name = "metro_mobility_wallet/index.html"

    def get(self, request, *args, **kwargs):
        session.reset(request)
        session.update(request, origin=reverse("metro_mobility_wallet:index"))
        mmw_session = Session(self.request)
        mmw_session.accepted_terms = False
        return super().get(request, *args, **kwargs)
