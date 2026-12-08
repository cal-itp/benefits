from django.views.generic import TemplateView

from benefits.views import BaseErrorView


class SystemErrorView(TemplateView):
    pass


class NotFoundView(BaseErrorView):
    status_code = 404
    template_name = "metro_mobility_wallet/404.html"
