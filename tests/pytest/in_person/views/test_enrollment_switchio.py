import pytest
from django.conf import settings
from django.urls import reverse
from requests import HTTPError

import benefits.in_person.views as views
from benefits.core import models, session
from benefits.enrollment.enrollment import Status
from benefits.enrollment_switchio.api import EshopResponseMode, Registration, RegistrationMode, RegistrationStatus
from benefits.enrollment_switchio.routes import routes as switchio_routes
from benefits.in_person import forms
from benefits.in_person.views.enrollment import _calculate_expiry_from_dt
from benefits.in_person.views.enrollment_switchio import enroll
from benefits.routes import routes


@pytest.fixture
def mocked_registration():
    return Registration(regId="1111", gtwUrl="https://example.com/?regId=1111")


@pytest.fixture
def mocked_registration_status():
    return RegistrationStatus(
        regState="created",
        created="2025-06-11T00:00:00",
        mode=RegistrationMode.REGISTER.value,
        tokens=[],
        eshopResponseMode=EshopResponseMode.FORM_POST.value,
    )


@pytest.fixture
def mocked_api_base_url(mocker):
    return mocker.patch(
        "benefits.enrollment_switchio.models.get_secret_by_name", return_value="https://example.com/backend-api"
    )


@pytest.fixture
def card_token():
    return "card token"


@pytest.mark.django_db
@pytest.mark.usefixtures("mocked_api_base_url", "mocked_session_enrollment_expiry", "model_SwitchioGroup")
@pytest.mark.parametrize("status_code", [500, 501, 502, 503, 504])
def test_enroll_system_error(
    mocker,
    status_code,
    app_request,
    model_SwitchioConfig,
    model_EnrollmentFlow_supports_custom_expiration,
    model_SwitchioGroup,
    card_token,
):
    mock_client_cls = mocker.patch("benefits.in_person.views.enrollment_switchio.EnrollmentClient")
    mock_client = mock_client_cls.return_value

    mock_error = {"message": "Mock error message"}
    mock_error_response = mocker.Mock(status_code=status_code, **mock_error)
    mock_error_response.json.return_value = mock_error
    http_error = HTTPError(response=mock_error_response)
    mock_client.add_group_to_token.side_effect = http_error

    status, exception = enroll(
        request=app_request,
        switchio_config=model_SwitchioConfig,
        flow=model_EnrollmentFlow_supports_custom_expiration,
        group=model_SwitchioGroup,
        token=card_token,
    )

    assert status is Status.SYSTEM_ERROR
    assert exception == http_error


@pytest.mark.django_db
@pytest.mark.usefixtures("mocked_api_base_url", "mocked_session_enrollment_expiry", "model_SwitchioGroup")
def test_enroll_exception_http_error_400(
    mocker,
    app_request,
    model_EnrollmentFlow_supports_custom_expiration,
    model_SwitchioConfig,
    model_SwitchioGroup,
    card_token,
):
    mock_client_cls = mocker.patch("benefits.in_person.views.enrollment_switchio.EnrollmentClient")
    mock_client = mock_client_cls.return_value

    mock_error = {"message": "Mock error message"}
    mock_error_response = mocker.Mock(status_code=400, **mock_error)
    mock_error_response.json.return_value = mock_error
    http_error = HTTPError(
        response=mock_error_response,
    )
    mock_client.add_group_to_token.side_effect = http_error

    status, exception = enroll(
        request=app_request,
        switchio_config=model_SwitchioConfig,
        flow=model_EnrollmentFlow_supports_custom_expiration,
        group=model_SwitchioGroup,
        token=card_token,
    )

    assert status is Status.EXCEPTION
    assert isinstance(exception, Exception)
    assert exception.args[0] == f"{http_error}: {http_error.response.text}"


@pytest.mark.django_db
@pytest.mark.usefixtures("mocked_api_base_url", "mocked_session_enrollment_expiry", "model_SwitchioGroup")
def test_enroll_exception_non_http_error(
    mocker,
    app_request,
    model_EnrollmentFlow_supports_custom_expiration,
    model_SwitchioConfig,
    model_SwitchioGroup,
    card_token,
):
    mock_client_cls = mocker.patch("benefits.in_person.views.enrollment_switchio.EnrollmentClient")
    mock_client = mock_client_cls.return_value

    mock_client.add_group_to_token.side_effect = Exception("some other exception")

    status, exception = enroll(
        request=app_request,
        switchio_config=model_SwitchioConfig,
        flow=model_EnrollmentFlow_supports_custom_expiration,
        group=model_SwitchioGroup,
        token=card_token,
    )

    assert status is Status.EXCEPTION
    assert isinstance(exception, Exception)
    assert exception.args[0] == "some other exception"


@pytest.mark.django_db
@pytest.mark.usefixtures("mocked_api_base_url", "mocked_session_agency", "mocked_session_flow")
def test_enroll_flow_does_not_support_expiration_calls_core_enroll(
    mocker,
    app_request,
    card_token,
    model_EnrollmentFlow_does_not_support_expiration,
    model_SwitchioConfig,
    model_SwitchioGroup,
):
    mock_core_enroll = mocker.patch("benefits.in_person.views.enrollment_switchio.core_enroll", return_value=(1, 2))

    status, exception = enroll(
        request=app_request,
        switchio_config=model_SwitchioConfig,
        flow=model_EnrollmentFlow_does_not_support_expiration,
        group=model_SwitchioGroup,
        token=card_token,
    )

    mock_core_enroll.assert_called()


@pytest.mark.django_db
@pytest.mark.usefixtures("mocked_api_base_url", "mocked_session_agency", "mocked_session_flow")
def test_enroll_flow_supports_auto_expiration_calls_core_enroll(
    mocker,
    app_request,
    card_token,
    model_EnrollmentFlow_supports_expiration,
    model_SwitchioConfig,
    model_SwitchioGroup,
):
    mock_core_enroll = mocker.patch("benefits.in_person.views.enrollment_switchio.core_enroll", return_value=(1, 2))

    status, exception = enroll(
        request=app_request,
        switchio_config=model_SwitchioConfig,
        flow=model_EnrollmentFlow_supports_expiration,
        group=model_SwitchioGroup,
        token=card_token,
    )

    mock_core_enroll.assert_called()


@pytest.mark.django_db
@pytest.mark.usefixtures("mocked_api_base_url", "mocked_session_enrollment_expiry")
def test_enroll_success_flow_supports_custom_expiration(
    mocker,
    app_request,
    model_EnrollmentFlow_supports_custom_expiration,
    model_SwitchioConfig,
    model_SwitchioGroup,
    card_token,
    mocked_session_update,
):
    """
    Tests successful enrollment when flow supports expiration for new card.
    """
    mock_client_cls = mocker.patch("benefits.in_person.views.enrollment_switchio.EnrollmentClient")
    mock_client = mock_client_cls.return_value

    mock_core_enroll = mocker.patch("benefits.in_person.views.enrollment_switchio.core_enroll", return_value=(1, 2, 3))

    new_expiry = _calculate_expiry_from_dt(session.enrollment_expiry(app_request))

    status, exception = enroll(
        request=app_request,
        switchio_config=model_SwitchioConfig,
        flow=model_EnrollmentFlow_supports_custom_expiration,
        group=model_SwitchioGroup,
        token=card_token,
    )

    mocked_session_update.assert_called_once_with(app_request, enrollment_expiry=new_expiry)
    mock_client.add_group_to_token.assert_called_once_with(
        pto_id=model_SwitchioConfig.pto_id,
        group_id=model_SwitchioGroup.group_id,
        token=card_token,
        expiry=new_expiry,
        timeout=settings.REQUESTS_TIMEOUT,
    )
    mock_core_enroll.assert_not_called()
    assert status is Status.SUCCESS
    assert exception is None


@pytest.mark.django_db
@pytest.mark.usefixtures("mocked_api_base_url", "mocked_session_enrollment_expiry")
def test_enroll_success_flow_supports_auto_and_custom_expiration(
    mocker,
    app_request,
    model_EnrollmentFlow_supports_auto_and_custom_expiration,
    model_SwitchioConfig,
    model_SwitchioGroup,
    card_token,
    mocked_session_update,
):
    """
    Tests successful enrollment when flow supports expiration for new card.
    """
    mock_client_cls = mocker.patch("benefits.in_person.views.enrollment_switchio.EnrollmentClient")
    mock_client = mock_client_cls.return_value

    mock_core_enroll = mocker.patch("benefits.in_person.views.enrollment_switchio.core_enroll", return_value=(1, 2, 3))

    new_expiry = _calculate_expiry_from_dt(session.enrollment_expiry(app_request))

    status, exception = enroll(
        request=app_request,
        switchio_config=model_SwitchioConfig,
        flow=model_EnrollmentFlow_supports_auto_and_custom_expiration,
        group=model_SwitchioGroup,
        token=card_token,
    )

    mocked_session_update.assert_called_once_with(app_request, enrollment_expiry=new_expiry)
    mock_client.add_group_to_token.assert_called_once_with(
        pto_id=model_SwitchioConfig.pto_id,
        group_id=model_SwitchioGroup.group_id,
        token=card_token,
        expiry=new_expiry,
        timeout=settings.REQUESTS_TIMEOUT,
    )
    mock_core_enroll.assert_not_called()
    assert status is Status.SUCCESS
    assert exception is None


@pytest.mark.django_db
class TestGatewayUrlView:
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
class TestIndexView:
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

        assert context["loading_message"] == "Registering this contactless card for reduced fares…"

    def test_get__cancel_tokenize(self, view: views.SwitchioEnrollmentIndexView, app_request):
        app_request.GET = {"error": "canceled"}

        response = view.get(app_request)

        assert response.status_code == 302
        assert response.url == reverse(routes.ADMIN_INDEX)
