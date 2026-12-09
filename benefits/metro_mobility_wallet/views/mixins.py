import logging

from django.core.exceptions import BadRequest, PermissionDenied
from django.http import Http404
from django.shortcuts import redirect

from benefits.metro_mobility_wallet.session import Session
from benefits.metro_mobility_wallet.views.errors import BadRequestView, ForbiddenView, NotFoundView, ServerErrorView

logger = logging.getLogger(__name__)


class TermsAcceptanceRequiredMixin:
    """Mixin intended for use with a class-based view as the first in the MRO.

    If the user has not accepted the Mobility Wallet Program Terms, redirect them to the Terms page
    """

    def dispatch(self, request, *args, **kwargs):
        session = Session(self.request)
        if session.accepted_terms:
            return super().dispatch(request, *args, **kwargs)
        else:
            logger.warning("User has not accepted Mobility Wallet Program Terms")
            return redirect("metro_mobility_wallet:terms")


class MMWErrorHandlerMixin:
    """Catches HTTP errors in MMW views and renders MMW-specific error pages."""

    def dispatch(self, request, *args, **kwargs):
        try:
            return super().dispatch(request, *args, **kwargs)
        except BadRequest:
            return BadRequestView.as_view()(request)
        except PermissionDenied:
            return ForbiddenView.as_view()(request)
        except Http404:
            return NotFoundView.as_view()(request)
        except Exception:
            return ServerErrorView.as_view()(request)
