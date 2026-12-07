import pytest
from django.urls import reverse

import benefits.in_person.views as views
from benefits.core import models
from benefits.enrollment_switchio.routes import routes as switchio_routes
from benefits.in_person import forms
from benefits.routes import routes


@pytest.mark.django_db
class TestSwitchioGatewayUrlView:
    @pytest.fixture
    def view(self, app_request, model_TransitAgency, model_SwitchioConfig):
        v = views.SwitchioGatewayUrlView()
        v.setup(app_request)
        v.agency = model_TransitAgency
        return v

    def test_view(self, view: views.SwitchioGatewayUrlView):
        assert view.enrollment_method == models.EnrollmentMethods.IN_PERSON
        assert view.route_redirect == switchio_routes.IN_PERSON_ENROLLMENT_SWITCHIO_INDEX
        assert view.route_system_error == routes.IN_PERSON_ENROLLMENT_SYSTEM_ERROR
        assert view.route_server_error == routes.IN_PERSON_SERVER_ERROR


@pytest.mark.django_db
class TestSwitchioEnrollmentIndexView:
    @pytest.fixture
    def view(self, app_request, model_TransitAgency, model_SwitchioConfig, model_EnrollmentFlow, model_User):
        app_request.user = model_User
        v = views.SwitchioEnrollmentIndexView()
        v.setup(app_request)
        v.agency = model_TransitAgency
        v.flow = model_EnrollmentFlow
        return v

    def test_view(self, view: views.SwitchioEnrollmentIndexView):
        assert view.enrollment_method == models.EnrollmentMethods.IN_PERSON
        assert view.form_class == forms.CardTokenizeSuccessForm
        assert view.route_enrollment_success == routes.IN_PERSON_ENROLLMENT_SUCCESS
        assert view.route_reenrollment_error == routes.IN_PERSON_ENROLLMENT_REENROLLMENT_ERROR
        assert view.route_retry == routes.IN_PERSON_ENROLLMENT_RETRY
        assert view.route_server_error == routes.IN_PERSON_SERVER_ERROR
        assert view.route_system_error == routes.IN_PERSON_ENROLLMENT_SYSTEM_ERROR
        assert view.route_tokenize_success == switchio_routes.IN_PERSON_ENROLLMENT_SWITCHIO_INDEX
        assert view.template_name == "in_person/enrollment/index_switchio.html"

    def test_get_verified_by(self, mocker, app_request, view: views.SwitchioEnrollmentIndexView):
        app_request.user = mocker.Mock(first_name="First", last_name="Last")

        assert view._get_verified_by() == "First Last"

    def test_get_context_data(self, view: views.SwitchioEnrollmentIndexView):
        context = view.get_context_data()

        assert "title" in context
        assert "routes" in context
        routes_context = context["routes"]
        assert (
            routes_context["IN_PERSON_ENROLLMENT_SWITCHIO_GATEWAY_URL"]
            == switchio_routes.IN_PERSON_ENROLLMENT_SWITCHIO_GATEWAY_URL
        )

    def test_get_context_data__pre_tokenize(self, view: views.SwitchioEnrollmentIndexView):
        context = view.get_context_data()

        assert context["loading_message"] == "Connecting with payment processor..."

    def test_get_context_data__post_tokenize(self, view: views.SwitchioEnrollmentIndexView, app_request):
        app_request.GET = {"state": "tokenize"}

        context = view.get_context_data()

        assert context["loading_message"] == "Registering this contactless card for reduced fares..."

    def test_get__cancel_tokenize(self, view: views.SwitchioEnrollmentIndexView, app_request):
        app_request.GET = {"error": "canceled"}

        response = view.get(app_request)

        assert response.status_code == 302
        assert response.url == reverse(routes.ADMIN_INDEX)
