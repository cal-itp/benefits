import pytest
from django.urls import reverse

import benefits.enrollment.enrollment
import benefits.enrollment.views as views
from benefits.core import models
from benefits.routes import routes


@pytest.fixture
def invalid_form_data():
    return {"invalid": "data"}


@pytest.fixture
def mocked_analytics_module(mocked_analytics_module):
    return mocked_analytics_module(benefits.enrollment.views)


@pytest.fixture
def mocked_sentry_sdk_module(mocker):
    return mocker.patch.object(benefits.enrollment.enrollment, "sentry_sdk")


@pytest.fixture
def mock_system_error_view_session(mocker, mocked_session_agency):
    mock_session = mocker.patch("benefits.enrollment.views.session")
    mock_session.agency.return_value = mocked_session_agency.return_value
    return mock_session


@pytest.mark.django_db
class TestIndexContextMixin:

    @pytest.mark.parametrize(
        "system_name,expected_ctx",
        [
            (models.SystemName.CALFRESH, views.CalFreshEnrollmentIndex()),
            (models.SystemName.COURTESY_CARD, views.EnrollmentIndex()),
            (models.SystemName.OLDER_ADULT, views.EnrollmentIndex()),
            (models.SystemName.REDUCED_FARE_MOBILITY_ID, views.EnrollmentIndex()),
        ],
    )
    def test_get_context_data(self, model_EnrollmentFlow, system_name, expected_ctx):
        mixin = views.IndexContextMixin()
        mixin.flow = model_EnrollmentFlow
        mixin.flow.system_name = system_name

        ctx = mixin.get_context_data()

        assert ctx["alert_include"] == expected_ctx.alert_include


@pytest.mark.django_db
class TestIndexView:

    @pytest.fixture
    def view(self, app_request, model_TransitAgency, model_LittlepayConfig):
        v = views.IndexView()
        v.setup(app_request)
        v.agency = model_TransitAgency
        return v

    def test_get_redirect_url(self, view):
        assert view.get_redirect_url() == reverse(view.agency.enrollment_index_route)

    def test_get(self, mocker, view, app_request, mocked_session_update, mocked_session_flow, model_LittlepayGroup):
        mocker.patch.object(models.EnrollmentGroup.objects, "get", return_value=model_LittlepayGroup)

        response = view.get(app_request)

        assert response.status_code == 302
        mocked_session_flow.assert_called_once_with(app_request)
        mocked_session_update.assert_called_once_with(
            app_request, origin=reverse(view.route_origin), group=model_LittlepayGroup
        )


@pytest.mark.django_db
class TestSystemErrorView:
    @pytest.fixture
    def view(self, app_request, model_TransitAgency, model_LittlepayConfig, model_LittlepayGroup):
        v = views.SystemErrorView()
        v.setup(app_request)
        v.agency = model_TransitAgency
        v.flow = model_LittlepayGroup.enrollment_flow
        return v

    def test_get_origin_url(self, view):
        assert view.get_origin_url() == view.agency.index_url

    def test_get(self, app_request, view, mocked_session_agency, mock_system_error_view_session):
        response = view.get(app_request)

        assert response.status_code == 200
        assert response.template_name == ["enrollment/system_error.html"]
        assert {"origin": mocked_session_agency.return_value.index_url} in mock_system_error_view_session.update.call_args

    def test_post(self, app_request_post, view, mocked_session_agency, mock_system_error_view_session):
        response = view.post(app_request_post)

        assert response.status_code == 200
        assert response.template_name == ["enrollment/system_error.html"]
        assert {"origin": mocked_session_agency.return_value.index_url} in mock_system_error_view_session.update.call_args


@pytest.mark.django_db
class TestReenrollmentErrorView:

    @pytest.fixture
    def view(self, app_request, model_EnrollmentFlow_supports_expiration):
        v = views.ReenrollmentErrorView()
        v.setup(app_request)
        v.flow = model_EnrollmentFlow_supports_expiration
        v.flow.system_name = models.SystemName.CALFRESH
        return v

    def test_get_context_data(self, view):
        context = view.get_context_data()
        assert "paragraphs" in context

        paragraph = context["paragraphs"][0]
        assert "CalFresh" in paragraph

    @pytest.mark.usefixtures("mocked_session_logged_in")
    def test_get(self, view, app_request):
        response = view.get(app_request)
        assert response.status_code == 200
        assert response.template_name == ["enrollment/reenrollment-error.html"]

    @pytest.mark.usefixtures("mocked_session_logged_in")
    def test_get_flow_supports_signout(self, view, app_request, mocked_session_update):
        # make `supports_sign_out` evaluate to `True`
        view.flow.sign_out_button_template = "core/includes/button--sign-out--senior.html"
        view.flow.sign_out_link_template = "core/includes/link--sign-out--senior.html"
        view.flow.save()

        response = view.get(app_request)
        assert response.status_code == 200
        assert response.template_name == ["enrollment/reenrollment-error.html"]
        mocked_session_update.assert_called_once()


@pytest.mark.django_db
class TestRetryView:
    @pytest.fixture
    def view(self, app_request, model_TransitAgency, model_LittlepayConfig, model_LittlepayGroup):
        v = views.RetryView()
        v.setup(app_request)
        v.agency = model_TransitAgency
        v.flow = model_LittlepayGroup.enrollment_flow
        v.group = model_LittlepayGroup
        return v

    def test_dispatch__get(self, app_request, view, mocked_analytics_module):
        response = view.dispatch(app_request)

        assert response.status_code == 200
        assert response.template_name == "200-user-error.html"
        mocked_analytics_module.returned_retry.assert_not_called()

    def test_dispatch__post(self, app_request_post, view, mocked_analytics_module, model_LittlepayGroup):
        view.setup(app_request_post)
        response = view.dispatch(app_request_post)

        assert response.status_code == 200
        assert response.template_name == ["enrollment/retry.html"]
        mocked_analytics_module.returned_retry.assert_called_once_with(
            app_request_post,
            agency=view.agency,
            enrollment_group=str(model_LittlepayGroup.group_id),
            transit_processor="littlepay",
            enrollment_method=models.EnrollmentMethods.SELF_SERVICE,
        )


@pytest.mark.django_db
class TestSuccessView:

    @pytest.fixture
    def view(self, app_request, model_EnrollmentFlow_supports_sign_out, model_LittlepayGroup):
        v = views.SuccessView()
        v.setup(app_request)
        v.agency = model_LittlepayGroup.transit_agency
        v.flow = model_EnrollmentFlow_supports_sign_out
        v.group = model_LittlepayGroup
        return v

    def test_get_context_data_with_TransitAgencyGroup(self, view, model_TransitAgencyGroup):
        context = view.get_context_data()
        assert "redirect_to" in context
        assert "success_message" in context
        assert context["agency_short_names"]

    def test_get_context_data_without_TransitAgencyGroup(self, view):
        context = view.get_context_data()
        assert "redirect_to" in context
        assert "success_message" in context
        assert not context["agency_short_names"]

    def test_get_logged_in(self, view, app_request, mocker):
        mock_session = mocker.patch("benefits.enrollment.views.session")
        mock_session.logged_in.return_value = True

        response = view.get(app_request)

        assert response.status_code == 200
        assert response.template_name == ["enrollment/success.html"]
        assert {"origin": reverse(routes.LOGGED_OUT)} in mock_session.update.call_args

    def test_get_not_logged_in(self, view, app_request, mocker):
        mock_session = mocker.patch("benefits.enrollment.views.session")
        mock_session.logged_in.return_value = False

        response = view.get(app_request)

        assert response.status_code == 200
        assert response.template_name == ["enrollment/success.html"]
        assert {"origin": reverse(routes.ENROLLMENT_SUCCESS)} in mock_session.update.call_args


@pytest.mark.django_db
class TestNoTransitAccountErrorView:
    @pytest.fixture
    def view(self, app_request, model_TransitAgency, model_InitGroup):
        v = views.NoTransitAccountErrorView()
        v.setup(app_request)
        v.agency = model_TransitAgency
        v.flow = model_InitGroup.enrollment_flow
        return v

    def test_get(self, app_request, view):
        response = view.get(app_request)

        assert response.status_code == 200
        assert response.template_name == ["enrollment/no_transit_account_error.html"]
