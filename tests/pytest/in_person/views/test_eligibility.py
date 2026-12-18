import datetime as dt

import pytest
from django.urls import reverse

import benefits.in_person.views as views
from benefits.core import models
from benefits.routes import routes


@pytest.fixture
def mocked_eligibility_analytics_module(mocker):
    return mocker.patch.object(views.eligibility, "eligibility_analytics")


@pytest.fixture
def mocked_session_module(mocker):
    return mocker.patch.object(views.eligibility, "session")


@pytest.fixture
def mocked_transit_agency_class(mocker):
    return mocker.patch.object(views.eligibility, "TransitAgency")


@pytest.mark.django_db
class TestIndexView:
    @pytest.fixture
    def view(self, model_User, app_request, mocked_session_agency):
        # manually attach a logged-in user to the request
        app_request.user = model_User

        v = views.EligibilityIndexView()
        v.setup(app_request)
        v.agency = mocked_session_agency(app_request)
        return v

    def test_get_form_kwargs(self, view):
        kwargs = view.get_form_kwargs()
        assert kwargs["agency"] == view.agency

    def test_get_context_data(self, view):
        context_data = view.get_context_data()
        assert "title" in context_data

    def test_dispatch(self, view, mocker):
        littlepay_session = mocker.patch.object(views.eligibility, "LittlepaySession")
        switchio_session = mocker.patch.object(views.eligibility, "SwitchioSession")

        view.dispatch(view.request)

        littlepay_session.assert_called_once_with(view.request, reset=True)
        switchio_session.assert_called_once_with(view.request, reset=True)

    def test_dispatch_no_agency_in_session(
        self, view, mocked_session_module, mocked_transit_agency_class, model_TransitAgency
    ):
        view.agency = None
        mocked_session_module.agency.return_value = None
        mocked_transit_agency_class.for_user.return_value = model_TransitAgency

        view.dispatch(view.request)

        mocked_session_module.update.assert_called_once()
        assert view.agency == model_TransitAgency

    def test_form_valid(
        self,
        view,
        mocker,
        model_EnrollmentFlow,
        mocked_session_module,
        mocked_eligibility_analytics_module,
    ):
        mock_enrollment_flow_model = mocker.patch.object(models.EnrollmentFlow.objects, "get")
        mock_enrollment_flow_model.return_value = model_EnrollmentFlow

        mock_form = mocker.Mock()
        mock_form.cleaned_data = {"flow": model_EnrollmentFlow.id}

        response = view.form_valid(mock_form)

        mock_enrollment_flow_model.assert_called_once_with(id=model_EnrollmentFlow.id)
        mocked_session_module.update.assert_called_once_with(view.request, flow=model_EnrollmentFlow)
        mocked_eligibility_analytics_module.selected_flow.assert_called_once_with(
            view.request, model_EnrollmentFlow, enrollment_method=models.EnrollmentMethods.IN_PERSON
        )

        assert response.status_code == 302
        assert response.url == reverse(routes.IN_PERSON_ELIGIBILITY_VERIFICATION)


@pytest.mark.django_db
class TestVerificationView:
    @pytest.fixture
    def view(self, model_User, app_request, mocked_session_agency, mocked_session_flow):
        # manually attach a logged-in user to the request
        app_request.user = model_User

        v = views.VerificationView()
        v.setup(app_request)
        v.agency = mocked_session_agency(app_request)
        v.flow = mocked_session_flow(app_request)
        return v

    def test_dispatch_no_agency_in_session(
        self, view, mocked_session_module, mocked_transit_agency_class, model_TransitAgency
    ):
        view.agency = None
        mocked_session_module.agency.return_value = None
        mocked_transit_agency_class.for_user.return_value = model_TransitAgency

        view.dispatch(view.request)

        mocked_session_module.update.assert_called_once()
        assert view.agency == model_TransitAgency

    def test_dispatch_no_flow_in_session(self, view, mocked_session_module):
        view.flow = None
        mocked_session_module.flow.return_value = None

        response = view.dispatch(view.request)

        assert response.status_code == 302
        assert response.url == reverse(routes.IN_PERSON_ELIGIBILITY_SELECTION)

    def test_get_form_kwargs(self, view):
        kwargs = view.get_form_kwargs()
        assert kwargs["flow"] == view.flow

    def test_get_context_data(self, view):
        context_data = view.get_context_data()
        assert "title" in context_data

    def test_form_valid(
        self,
        view,
        mocker,
        mocked_session_module,
        mocked_eligibility_analytics_module,
    ):
        mock_form = mocker.Mock()
        mock_form.cleaned_data = {"verified": True}

        response = view.form_valid(mock_form)

        mocked_session_module.update.assert_called_once_with(view.request, eligible=True)
        mocked_eligibility_analytics_module.started_eligibility.assert_called_once_with(
            view.request, view.flow, enrollment_method=models.EnrollmentMethods.IN_PERSON
        )
        mocked_eligibility_analytics_module.returned_success.assert_called_once_with(
            view.request, view.flow, enrollment_method=models.EnrollmentMethods.IN_PERSON
        )

        assert response.status_code == 302
        assert response.url == reverse(routes.IN_PERSON_ENROLLMENT)

    def test_form_valid_redirects_to_manual_expiration_entry(
        self, view, mocker, model_EnrollmentFlow_supports_custom_expiration
    ):
        mock_form = mocker.Mock()
        mock_form.cleaned_data = {"flow": model_EnrollmentFlow_supports_custom_expiration.id}

        response = view.form_valid(mock_form)

        assert response.status_code == 302
        assert response.url == reverse(routes.IN_PERSON_ENTER_EXPIRATION)


@pytest.mark.django_db
class TestExpirationView:
    @pytest.fixture
    def view(self, model_User, app_request, mocked_session_agency):
        # manually attach a logged-in user to the request
        app_request.user = model_User

        v = views.ExpirationView()
        v.setup(app_request)
        v.agency = mocked_session_agency(app_request)
        return v

    def test_form_valid(
        self,
        view,
        mocker,
        model_EnrollmentFlow_supports_custom_expiration,
        mocked_session_module,
    ):
        mock_enrollment_flow_model = mocker.patch.object(models.EnrollmentFlow.objects, "get")
        mock_enrollment_flow_model.return_value = model_EnrollmentFlow_supports_custom_expiration

        mock_form = mocker.Mock()
        mock_form.cleaned_data = {"expiration_datetime": dt.datetime.now()}

        response = view.form_valid(mock_form)

        mocked_session_module.update.assert_called_once_with(
            view.request, enrollment_expiry=mock_form.cleaned_data.get("expiration_datetime")
        )
        assert response.status_code == 302
        assert response.url == reverse(routes.IN_PERSON_ENROLLMENT)
