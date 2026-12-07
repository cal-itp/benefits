import pytest

import benefits.in_person.views as views
from benefits.enrollment_littlepay.routes import routes as littlepay_routes


@pytest.mark.django_db
class TestLittlepayEnrollmentView:
    @pytest.fixture
    def view(self, app_request, model_TransitAgency, model_LittlepayConfig, model_EnrollmentFlow, model_User):
        app_request.user = model_User
        v = views.LittlepayEnrollmentView()
        v.setup(app_request)
        v.agency = model_TransitAgency
        v.flow = model_EnrollmentFlow
        return v

    def test_get_verified_by(self, mocker, app_request, view):
        app_request.user = mocker.Mock(first_name="First", last_name="Last")

        assert view._get_verified_by() == "First Last"

    def test_get_context_data(self, view):
        context = view.get_context_data()

        assert "title" in context
        assert "routes" in context
        routes_context = context["routes"]
        assert routes_context["IN_PERSON_ENROLLMENT_LITTLEPAY_TOKEN"] == littlepay_routes.IN_PERSON_ENROLLMENT_LITTLEPAY_TOKEN
