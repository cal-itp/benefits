from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView

from benefits.core import session
from benefits.core.middleware import pageview_decorator
from benefits.views import BaseErrorView as BenefitsBaseErrorView


class BaseErrorView(BenefitsBaseErrorView):
    """Base view class for MMW HTTP error handlers."""

    @method_decorator(pageview_decorator)
    def dispatch(self, request, *args, **kwargs):
        return super(BenefitsBaseErrorView, self).dispatch(request, *args, **kwargs)


class SystemErrorView(TemplateView):
    pass


class BadRequestView(BaseErrorView):
    status_code = 400
    template_name = "metro_mobility_wallet/400.html"


class ForbiddenView(BaseErrorView):
    status_code = 403
    template_name = "metro_mobility_wallet/400.html"


class NotFoundView(BaseErrorView):
    status_code = 404
    template_name = "metro_mobility_wallet/404.html"


class ServerErrorView(BaseErrorView):
    status_code = 500
    template_name = "metro_mobility_wallet/500.html"


class UserErrorView(BaseErrorView):
    status_code = 200
    template_name = "metro_mobility_wallet/200-user-error.html"

    def dispatch(self, request, *args, **kwargs):
        session.update(request, origin=reverse("metro_mobility_wallet:index"))
        return super().dispatch(request, *args, **kwargs)
