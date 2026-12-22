import datetime as dt

import pytest
from django.urls import reverse
from django.utils import timezone

import benefits.in_person.views as views
from benefits.in_person.views.enrollment import _calculate_expiry_from_dt
from benefits.routes import routes


@pytest.fixture
def mocked_session_agency_littlepay(mocker, model_TransitAgency, model_LittlepayConfig):
    model_LittlepayConfig.transit_agency = model_TransitAgency
    model_TransitAgency.save()
    return mocker.patch("benefits.core.session.agency", autospec=True, return_value=model_TransitAgency)


def test__calculate_expiry_from_dt():
    today = dt.datetime.now(tz=timezone.get_default_timezone()).replace(hour=0, minute=0, second=0, microsecond=0)
    a_week_from_now = today + dt.timedelta(days=7)
    assert _calculate_expiry_from_dt(a_week_from_now) - today == dt.timedelta(days=8)


@pytest.mark.django_db
class TestIndexView:
    @pytest.fixture
    def view(self, app_request, mocked_session_agency_littlepay):
        v = views.EnrollmentIndexView()
        v.setup(app_request)
        v.agency = mocked_session_agency_littlepay(app_request)
        return v

    def test_get_redirect_url_for_littlepay(self, view):
        assert view.get_redirect_url() == reverse(view.agency.in_person_enrollment_index_route)


@pytest.mark.django_db
class TestReenrollmentErrorView:
    @pytest.fixture
    def view(self, app_request, model_TransitAgency, model_LittlepayConfig, model_EnrollmentFlow, model_User):
        app_request.user = model_User
        v = views.ReenrollmentErrorView()
        v.setup(app_request)
        v.agency = model_TransitAgency
        v.flow = model_EnrollmentFlow
        return v

    def test_get_context_data(self, view):
        context = view.get_context_data()

        assert "title" in context
        assert context["flow_label"] == view.flow.label


@pytest.mark.django_db
class TestSystemErrorView:
    @pytest.fixture
    def view(self, app_request, model_TransitAgency, model_LittlepayConfig, model_EnrollmentFlow, model_User):
        app_request.user = model_User
        v = views.SystemErrorView()
        v.setup(app_request)
        v.agency = model_TransitAgency
        v.flow = model_EnrollmentFlow
        return v

    def test_get_origin_url(self, view):
        assert view.get_origin_url() == reverse(routes.ADMIN_INDEX)


@pytest.mark.django_db
class TestServerErrorView:
    @pytest.fixture
    def view(self, app_request, model_TransitAgency, model_LittlepayConfig, model_User):
        app_request.user = model_User
        v = views.ServerErrorView()
        v.setup(app_request)
        v.agency = model_TransitAgency
        return v

    def test_post(self, app_request_post, view):
        response = view.post(app_request_post)

        assert response.status_code == 200
        assert response.template_name == ["in_person/enrollment/server_error.html"]


@pytest.mark.django_db
class TestSuccessView:
    @pytest.fixture
    def view(self, app_request, model_User, mocked_session_agency):
        # manually attach a logged-in user to the request
        app_request.user = model_User

        v = views.SuccessView()
        v.setup(app_request)
        v.agency = mocked_session_agency(app_request)
        return v

    def test_view(self, view):
        assert view.template_name == "in_person/enrollment/success.html"

    def test_get_context_data__no_group(self, view):
        context_data = view.get_context_data()

        assert "when they tap-to-ride." in context_data["success_message"]
        assert not context_data["agency_short_names"]

    @pytest.mark.usefixtures("model_TransitAgencyGroup")
    def test_get_context_data__group_agencies(self, view, model_TransitAgency_2):
        context_data = view.get_context_data()

        assert "when they tap-to-ride at the following transit providers:" in context_data["success_message"]
        assert model_TransitAgency_2.short_name in context_data["agency_short_names"]
