import pytest
from littlepay.api.funding_sources import FundingSourceResponse
from littlepay.api.groups import GroupFundingSourceResponse
from requests import HTTPError

import benefits.in_person.views as views
from benefits.core import session
from benefits.enrollment.enrollment import Status
from benefits.enrollment_littlepay.routes import routes as littlepay_routes
from benefits.in_person.views.enrollment import _calculate_expiry_from_dt
from benefits.in_person.views.enrollment_littlepay import enroll


@pytest.fixture
def mocked_api_base_url(mocker):
    return mocker.patch(
        "benefits.enrollment_littlepay.models.get_secret_by_name", return_value="https://example.com/backend-api"
    )


@pytest.fixture
def mocked_funding_source():
    return FundingSourceResponse(
        id="0",
        card_first_digits="0000",
        card_last_digits="0000",
        card_expiry_month="12",
        card_expiry_year="2024",
        card_scheme="visa",
        form_factor="physical",
        participant_id="cst",
        is_fpan=False,
        related_funding_sources=[],
    )


@pytest.fixture
def mocked_group_funding_source_future_expiry(mocked_funding_source):
    return GroupFundingSourceResponse(
        id=mocked_funding_source.id,
        created_date="2023-01-01T00:00:00Z",
        updated_date="2023-01-01T00:00:00Z",
        expiry_date="2099-01-01T00:00:00Z",
    )


@pytest.fixture
def mocked_group_funding_source_no_expiry(mocked_funding_source):
    return GroupFundingSourceResponse(
        id=mocked_funding_source.id,
        created_date=None,
        updated_date=None,
        expiry_date=None,
    )


@pytest.fixture
def card_token():
    return "card_token_1234"


@pytest.mark.django_db
@pytest.mark.usefixtures(
    "mocked_api_base_url",
    "mocked_session_agency",
    "mocked_session_flow",
    "mocked_session_group",
    "mocked_session_enrollment_expiry",
    "model_EnrollmentFlow_supports_custom_expiration",
    "model_LittlepayGroup",
    "model_LittlepayConfig",
)
@pytest.mark.parametrize("status_code", [500, 501, 502, 503, 504])
def test_enroll_system_error(mocker, status_code, app_request, card_token):
    mock_client_cls = mocker.patch("benefits.in_person.views.enrollment_littlepay.Client")
    mock_client = mock_client_cls.return_value

    mock_error = {"message": "Mock error message"}
    mock_error_response = mocker.Mock(status_code=status_code, **mock_error)
    mock_error_response.json.return_value = mock_error
    http_error = HTTPError(response=mock_error_response)
    mock_client.link_concession_group_funding_source.side_effect = http_error

    status, exception, funding_source = enroll(app_request, card_token)

    assert status is Status.SYSTEM_ERROR
    assert exception == http_error


@pytest.mark.django_db
@pytest.mark.usefixtures(
    "mocked_api_base_url",
    "mocked_session_agency",
    "mocked_session_flow",
    "mocked_session_group",
    "mocked_session_enrollment_expiry",
    "model_EnrollmentFlow_supports_custom_expiration",
    "model_LittlepayGroup",
    "model_LittlepayConfig",
)
def test_enroll_exception_http_error_400(mocker, app_request, card_token):
    mock_client_cls = mocker.patch("benefits.in_person.views.enrollment_littlepay.Client")
    mock_client = mock_client_cls.return_value

    mock_error = {"message": "Mock error message"}
    mock_error_response = mocker.Mock(status_code=400, **mock_error)
    mock_error_response.json.return_value = mock_error
    http_error = HTTPError(
        response=mock_error_response,
    )
    mock_client.link_concession_group_funding_source.side_effect = http_error

    status, exception, funding_source = enroll(app_request, card_token)

    assert status is Status.EXCEPTION
    assert isinstance(exception, Exception)
    assert exception.args[0] == f"{http_error}: {http_error.response.json()}"


@pytest.mark.django_db
@pytest.mark.usefixtures(
    "mocked_api_base_url",
    "mocked_session_agency",
    "mocked_session_flow",
    "mocked_session_group",
    "mocked_session_enrollment_expiry",
    "model_EnrollmentFlow_supports_custom_expiration",
    "model_LittlepayGroup",
    "model_LittlepayConfig",
)
def test_enroll_exception_http_error_409(mocker, app_request, card_token):
    """Test for when the Littlepay API seemingly returns incorrect response when checking for an existing enrollment.

    See: https://github.com/cal-itp/benefits/issues/3292
    """
    mock_client_cls = mocker.patch("benefits.in_person.views.enrollment_littlepay.Client")
    mock_client = mock_client_cls.return_value

    mock_error = {"detail": "Funding source <uuid> for participant cst already in group <uuid>"}
    mock_error_response = mocker.Mock(status_code=409, **mock_error)
    mock_error_response.text = str(mock_error)
    http_error = HTTPError(
        response=mock_error_response,
    )
    mock_client.link_concession_group_funding_source.side_effect = http_error

    status, exception, funding_source = enroll(app_request, card_token)

    assert status is Status.SUCCESS


@pytest.mark.django_db
@pytest.mark.usefixtures(
    "mocked_api_base_url",
    "mocked_session_agency",
    "mocked_session_flow",
    "mocked_session_group",
    "mocked_session_enrollment_expiry",
    "model_EnrollmentFlow_supports_custom_expiration",
    "model_LittlepayGroup",
    "model_LittlepayConfig",
)
def test_enroll_exception_non_http_error(mocker, app_request, card_token):
    mock_client_cls = mocker.patch("benefits.in_person.views.enrollment_littlepay.Client")
    mock_client = mock_client_cls.return_value

    mock_client.link_concession_group_funding_source.side_effect = Exception("some other exception")

    status, exception, funding_source = enroll(app_request, card_token)

    assert status is Status.EXCEPTION
    assert isinstance(exception, Exception)
    assert exception.args[0] == "some other exception"


@pytest.mark.django_db
@pytest.mark.usefixtures(
    "mocked_api_base_url",
    "mocked_session_agency",
    "mocked_session_flow",
    "mocked_session_group",
    "model_EnrollmentFlow_does_not_support_expiration",
    "model_LittlepayGroup",
    "model_LittlepayConfig",
)
def test_enroll_flow_does_not_support_expiration_calls_core_enroll(mocker, app_request, card_token):
    mock_core_enroll = mocker.patch("benefits.in_person.views.enrollment_littlepay.core_enroll", return_value=(1, 2, 3))

    status, exception, funding_source = enroll(app_request, card_token)

    mock_core_enroll.assert_called()


@pytest.mark.django_db
@pytest.mark.usefixtures(
    "mocked_api_base_url",
    "mocked_session_agency",
    "mocked_session_flow",
    "mocked_session_group",
    "model_EnrollmentFlow_supports_expiration",
    "model_LittlepayGroup",
    "model_LittlepayConfig",
)
def test_enroll_flow_supports_auto_expiration_calls_core_enroll(mocker, app_request, card_token):
    mock_core_enroll = mocker.patch("benefits.in_person.views.enrollment_littlepay.core_enroll", return_value=(1, 2, 3))

    status, exception, funding_source = enroll(app_request, card_token)

    mock_core_enroll.assert_called()


@pytest.mark.django_db
@pytest.mark.usefixtures(
    "mocked_api_base_url",
    "mocked_session_agency",
    "mocked_session_enrollment_expiry",
    "mocked_session_flow",
    "mocked_session_group",
    "model_EnrollmentFlow_supports_custom_expiration",
    "model_LittlepayGroup",
    "model_LittlepayConfig",
)
def test_enroll_success_flow_supports_custom_expiration(
    mocker,
    app_request,
    card_token,
    mocked_funding_source,
    mocked_session_group,
):
    mock_client_cls = mocker.patch("benefits.in_person.views.enrollment_littlepay.Client")
    mock_client = mock_client_cls.return_value
    mock_client.get_funding_source_by_token.return_value = mocked_funding_source

    mock_core_enroll = mocker.patch("benefits.in_person.views.enrollment_littlepay.core_enroll", return_value=(1, 2, 3))

    new_expiry = _calculate_expiry_from_dt(session.enrollment_expiry(app_request))

    status, exception, funding_source = enroll(app_request, card_token)

    mock_client.link_concession_group_funding_source.assert_called_once_with(
        funding_source_id=mocked_funding_source.id, group_id=str(mocked_session_group(app_request).group_id), expiry=new_expiry
    )
    mock_core_enroll.assert_not_called()
    assert status is Status.SUCCESS
    assert exception is None


@pytest.mark.django_db
@pytest.mark.usefixtures(
    "mocked_api_base_url",
    "mocked_session_agency",
    "mocked_session_enrollment_expiry",
    "mocked_session_flow",
    "mocked_session_group",
    "model_EnrollmentFlow_supports_auto_and_custom_expiration",
    "model_LittlepayGroup",
    "model_LittlepayConfig",
)
def test_enroll_success_flow_supports_auto_and_custom_expiration(
    mocker,
    app_request,
    card_token,
    mocked_funding_source,
    mocked_session_group,
):
    mock_client_cls = mocker.patch("benefits.in_person.views.enrollment_littlepay.Client")
    mock_client = mock_client_cls.return_value
    mock_client.get_funding_source_by_token.return_value = mocked_funding_source

    mock_core_enroll = mocker.patch("benefits.in_person.views.enrollment_littlepay.core_enroll", return_value=(1, 2, 3))

    new_expiry = _calculate_expiry_from_dt(session.enrollment_expiry(app_request))

    status, exception, funding_source = enroll(app_request, card_token)

    mock_client.link_concession_group_funding_source.assert_called_once_with(
        funding_source_id=mocked_funding_source.id, group_id=str(mocked_session_group(app_request).group_id), expiry=new_expiry
    )
    mock_core_enroll.assert_not_called()
    assert status is Status.SUCCESS
    assert exception is None


@pytest.mark.django_db
class TestIndexView:
    @pytest.fixture
    def view(self, app_request, model_TransitAgency, model_LittlepayConfig, model_EnrollmentFlow, model_User):
        app_request.user = model_User
        v = views.LittlepayIndexView()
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
