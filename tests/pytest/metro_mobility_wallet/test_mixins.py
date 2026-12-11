import pytest
from django.core.exceptions import BadRequest, PermissionDenied
from django.http import Http404
from django.views import View

from benefits.metro_mobility_wallet.views import MMWErrorHandlerMixin, TermsAcceptanceRequiredMixin


class TestTermsAcceptanceRequiredMixin:
    class SampleView(TermsAcceptanceRequiredMixin, View):
        def get(self, request, *args, **kwargs):
            return "Success"

    @pytest.fixture
    def view(self, app_request):
        v = self.SampleView()
        v.setup(app_request)
        return v

    def test_dispatch_without_accepted_terms(self, view, app_request, mocker):
        mock_session = mocker.patch("benefits.metro_mobility_wallet.views.mixins.Session")
        mock_session.return_value.accepted_terms = False
        mock_user_error_view = mocker.patch("benefits.metro_mobility_wallet.views.mixins.UserErrorView.as_view")

        response = view.dispatch(app_request)

        assert response == mock_user_error_view.return_value.return_value

    def test_dispatch_with_accepted_terms(self, view, app_request, mocker):
        mock_session = mocker.patch("benefits.metro_mobility_wallet.views.mixins.Session")
        mock_session.return_value.accepted_terms = True

        response = view.dispatch(app_request)

        assert response == "Success"


class TestMMWErrorHandlerMixin:
    class SampleView(MMWErrorHandlerMixin, View):
        def get(self, request, *args, **kwargs):
            return "Success"

    @pytest.fixture
    def view(self, app_request):
        v = self.SampleView()
        v.setup(app_request)
        return v

    @pytest.mark.parametrize(
        "exception, error_view_name",
        [
            (BadRequest, "BadRequestView"),
            (PermissionDenied, "ForbiddenView"),
            (Http404, "NotFoundView"),
            (Exception, "ServerErrorView"),
        ],
    )
    def test_dispatch_handles_exceptions(self, view, app_request, mocker, exception, error_view_name):
        mocker.patch.object(view, "get", side_effect=exception)
        # patch the error view where it is USED
        mock_error_view = mocker.patch(f"benefits.metro_mobility_wallet.views.mixins.{error_view_name}")

        response = view.dispatch(app_request)

        assert response == mock_error_view.as_view.return_value.return_value
