import pytest
from littlepay.api.funding_sources import FundingSourceResponse
from littlepay.api.groups import GroupFundingSourceResponse
from requests import HTTPError

from benefits.enrollment.enrollment import EnrollmentDecision, Status, _calculate_expiry
from benefits.enrollment_littlepay.enrollment import _get_group_funding_source, enroll, request_card_tokenization_access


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
def mocked_group_funding_source_past_expiry(mocked_funding_source):
    return GroupFundingSourceResponse(
        id=mocked_funding_source.id,
        created_date="2023-01-01T00:00:00Z",
        updated_date="2021-01-01T00:00:00Z",
        expiry_date="2021-01-01T00:00:00Z",
    )


@pytest.fixture
def card_token():
    return "card_token_1234"


@pytest.mark.django_db
@pytest.mark.usefixtures("model_EnrollmentFlow")
def test_get_group_funding_sources_funding_source_not_enrolled_yet(mocker, mocked_funding_source):
    mock_client = mocker.Mock()
    mock_client.get_concession_group_linked_funding_sources.return_value = []

    matching_group_funding_source = _get_group_funding_source(mock_client, "group123", mocked_funding_source.id)

    assert matching_group_funding_source is None


@pytest.mark.django_db
@pytest.mark.usefixtures("model_EnrollmentFlow")
def test_get_group_funding_sources_funding_source_already_enrolled(
    mocker, mocked_funding_source, mocked_group_funding_source_no_expiry
):
    mock_client = mocker.Mock()
    mock_client.get_concession_group_linked_funding_sources.return_value = [mocked_group_funding_source_no_expiry]

    matching_group_funding_source = _get_group_funding_source(mock_client, "group123", mocked_funding_source.id)

    assert matching_group_funding_source == mocked_group_funding_source_no_expiry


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
@pytest.mark.parametrize("status_code", [500, 501, 502, 503, 504])
def test_enroll_system_error(
    mocker,
    status_code,
    app_request,
    card_token,
):
    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value

    mock_error = {"message": "Mock error message"}
    mock_error_response = mocker.Mock(status_code=status_code, **mock_error)
    mock_error_response.json.return_value = mock_error
    http_error = HTTPError(response=mock_error_response)
    mock_client.link_concession_group_funding_source.side_effect = http_error

    status, exception, funding_source = enroll(None, app_request, card_token)

    assert status is Status.SYSTEM_ERROR
    assert exception == http_error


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
def test_enroll_exception_http_error_400(
    mocker,
    app_request,
    card_token,
):
    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value

    mock_error = {"message": "Mock error message"}
    mock_error_response = mocker.Mock(status_code=400, **mock_error)
    mock_error_response.json.return_value = mock_error
    http_error = HTTPError(
        response=mock_error_response,
    )
    mock_client.link_concession_group_funding_source.side_effect = http_error

    status, exception, funding_source = enroll(None, app_request, card_token)

    assert status is Status.EXCEPTION
    assert isinstance(exception, Exception)
    assert exception.args[0] == f"{http_error}: {http_error.response.json()}"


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
def test_enroll_exception_http_error_409(
    mocker,
    app_request,
    card_token,
):
    """Test for when the Littlepay API seemingly returns incorrect response when checking for an existing enrollment.

    See: https://github.com/cal-itp/benefits/issues/3292
    """
    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value

    mock_error = {"detail": "Funding source <uuid> for participant cst already in group <uuid>"}
    mock_error_response = mocker.Mock(status_code=409, **mock_error)
    mock_error_response.text = str(mock_error)
    http_error = HTTPError(
        response=mock_error_response,
    )
    mock_client.link_concession_group_funding_source.side_effect = http_error

    status, exception, funding_source = enroll(None, app_request, card_token)

    assert status is Status.SUCCESS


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
def test_enroll_exception_non_http_error(
    mocker,
    app_request,
    card_token,
):
    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value

    mock_client.link_concession_group_funding_source.side_effect = Exception("some other exception")

    status, exception, funding_source = enroll(None, app_request, card_token)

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
def test_enroll_success_flow_does_not_support_expiration_customer_already_enrolled_no_expiry(
    mocker,
    app_request,
    card_token,
    mocked_funding_source,
    mocked_group_funding_source_no_expiry,
):
    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value
    mock_client.get_funding_source_by_token.return_value = mocked_funding_source

    mocker.patch(
        "benefits.enrollment_littlepay.enrollment._get_group_funding_source",
        return_value=mocked_group_funding_source_no_expiry,
    )

    status, exception, funding_source = enroll(None, app_request, card_token)

    mock_client.link_concession_group_funding_source.assert_not_called()

    assert status is Status.SUCCESS
    assert exception is None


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
def test_enroll_success_flow_does_not_support_expiration_no_expiry(
    mocker,
    app_request,
    card_token,
    mocked_funding_source,
    mocked_session_group,
    mocked_session_update,
):
    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value
    mock_client.get_funding_source_by_token.return_value = mocked_funding_source

    status, exception, funding_source = enroll(None, app_request, card_token)

    mock_client.link_concession_group_funding_source.assert_called_once_with(
        funding_source_id=mocked_funding_source.id, group_id=str(mocked_session_group(app_request).group_id)
    )
    mocked_session_update.assert_not_called()
    assert status is Status.SUCCESS
    assert exception is None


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
def test_enroll_success_flow_supports_expiration(
    mocker,
    app_request,
    card_token,
    mocked_funding_source,
    mocked_session_flow,
    mocked_session_group,
    mocked_session_update,
):
    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value
    mock_client.get_funding_source_by_token.return_value = mocked_funding_source

    new_expiry = _calculate_expiry(mocked_session_flow(app_request).expiration_days)

    status, exception, _ = enroll(None, app_request, card_token)

    mocked_session_update.assert_called_once_with(app_request, enrollment_expiry=new_expiry)
    mock_client.link_concession_group_funding_source.assert_called_once_with(
        group_id=str(mocked_session_group(app_request).group_id), funding_source_id=mocked_funding_source.id, expiry=new_expiry
    )
    assert status == Status.SUCCESS
    assert exception is None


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
def test_enroll_success_flow_supports_expiration_no_expiry(
    mocker,
    app_request,
    card_token,
    mocked_funding_source,
    mocked_group_funding_source_no_expiry,
    mocked_session_flow,
    mocked_session_group,
    mocked_session_update,
):
    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value
    mock_client.get_funding_source_by_token.return_value = mocked_funding_source

    mocker.patch(
        "benefits.enrollment_littlepay.enrollment._get_group_funding_source",
        return_value=mocked_group_funding_source_no_expiry,
    )

    new_expiry = _calculate_expiry(mocked_session_flow(app_request).expiration_days)

    status, exception, _ = enroll(None, app_request, card_token)

    mocked_session_update.assert_called_once_with(app_request, enrollment_expiry=new_expiry)
    mock_client.update_concession_group_funding_source_expiry.assert_called_once_with(
        group_id=str(mocked_session_group(app_request).group_id), funding_source_id=mocked_funding_source.id, expiry=new_expiry
    )
    assert status == Status.SUCCESS
    assert exception is None


@pytest.mark.django_db
@pytest.mark.usefixtures(
    "mocked_api_base_url",
    "mocked_session_agency",
    "mocked_session_group",
    "model_EnrollmentFlow_supports_expiration",
    "model_LittlepayGroup",
    "model_LittlepayConfig",
)
def test_enroll_success_flow_supports_expiration_is_expired(
    mocker,
    app_request,
    card_token,
    mocked_funding_source,
    mocked_group_funding_source_past_expiry,
    mocked_session_flow,
    mocked_session_group,
    mocked_session_update,
):
    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value
    mock_client.get_funding_source_by_token.return_value = mocked_funding_source

    # mock that a funding source already exists with an expiry in the past
    mocker.patch(
        "benefits.enrollment_littlepay.enrollment._get_group_funding_source",
        return_value=mocked_group_funding_source_past_expiry,
    )

    new_expiry = _calculate_expiry(mocked_session_flow(app_request).expiration_days)
    decision = EnrollmentDecision(
        status=Status.SUCCESS, expiry_to_store=new_expiry, expiry_to_send=new_expiry, should_enroll=True
    )
    mocker.patch("benefits.enrollment_littlepay.enrollment.resolve_enrollment_decision", return_value=decision)

    status, exception, _ = enroll(None, app_request, card_token)

    mock_client.update_concession_group_funding_source_expiry.assert_called_once_with(
        group_id=str(mocked_session_group(app_request).group_id),
        funding_source_id=mocked_funding_source.id,
        expiry=decision.expiry_to_send,
    )

    mocked_session_update.assert_called_once_with(app_request, enrollment_expiry=decision.expiry_to_store)
    assert status is decision.status
    assert exception is None


@pytest.mark.django_db
@pytest.mark.usefixtures(
    "mocked_api_base_url",
    "mocked_session_agency",
    "mocked_session_group",
    "model_EnrollmentFlow_supports_expiration",
    "model_LittlepayGroup",
    "model_LittlepayConfig",
)
def test_enroll_success_flow_supports_expiration_is_within_reenrollment_window(
    mocker,
    app_request,
    card_token,
    mocked_funding_source,
    mocked_group_funding_source_future_expiry,
    mocked_session_flow,
    mocked_session_group,
    mocked_session_update,
):
    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value
    mock_client.get_funding_source_by_token.return_value = mocked_funding_source

    # mock that a funding source already exists with a future expiry
    mocker.patch(
        "benefits.enrollment_littlepay.enrollment._get_group_funding_source",
        return_value=mocked_group_funding_source_future_expiry,
    )

    new_expiry = _calculate_expiry(mocked_session_flow(app_request).expiration_days)
    decision = EnrollmentDecision(
        status=Status.SUCCESS, expiry_to_store=new_expiry, expiry_to_send=new_expiry, should_enroll=True
    )
    mocker.patch("benefits.enrollment_littlepay.enrollment.resolve_enrollment_decision", return_value=decision)

    status, exception, _ = enroll(None, app_request, card_token)

    mock_client.update_concession_group_funding_source_expiry.assert_called_once_with(
        group_id=str(mocked_session_group(app_request).group_id),
        funding_source_id=mocked_funding_source.id,
        expiry=decision.expiry_to_send,
    )
    mocked_session_update.assert_called_once_with(app_request, enrollment_expiry=decision.expiry_to_store)
    assert status is decision.status
    assert exception is None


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
def test_enroll_reenrollment_error(
    mocker,
    app_request,
    card_token,
    mocked_funding_source,
    mocked_group_funding_source_future_expiry,
    mocked_session_update,
):
    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value
    mock_client.get_funding_source_by_token.return_value = mocked_funding_source

    # mock that a funding source already exists with a future expiry
    mocker.patch(
        "benefits.enrollment_littlepay.enrollment._get_group_funding_source",
        return_value=mocked_group_funding_source_future_expiry,
    )

    decision = EnrollmentDecision(
        status=Status.REENROLLMENT_ERROR, expiry_to_store=mocked_group_funding_source_future_expiry.expiry_date
    )
    mocker.patch("benefits.enrollment_littlepay.enrollment.resolve_enrollment_decision", return_value=decision)

    status, exception, _ = enroll(None, app_request, card_token)

    mock_client.link_concession_group_funding_source.assert_not_called()
    mock_client.update_concession_group_funding_source_expiry.assert_not_called()
    mocked_session_update.assert_called_once_with(app_request, enrollment_expiry=decision.expiry_to_store)
    assert status is decision.status
    assert exception is None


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
def test_enroll_does_not_support_expiration_has_expiration_date(
    mocker,
    app_request,
    card_token,
    mocked_funding_source,
    mocked_group_funding_source_past_expiry,
):
    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value
    mock_client.get_funding_source_by_token.return_value = mocked_funding_source

    # mock that a funding source already exists, doesn't matter what expiry_date is
    mocker.patch(
        "benefits.enrollment_littlepay.enrollment._get_group_funding_source",
        return_value=mocked_group_funding_source_past_expiry,
    )

    status, exception, funding_source = enroll(None, app_request, card_token)

    assert status is Status.EXCEPTION
    assert isinstance(exception, NotImplementedError)

    # this is what we would assert if removing expiration were supported
    # mock_client.link_concession_group_funding_source.assert_called_once_with(
    #     funding_source_id=mocked_funding_source.id,
    #     group_id=model_EnrollmentFlow_does_not_support_expiration.group_id,
    #     expiry_date=None,
    # )


@pytest.mark.django_db
@pytest.mark.usefixtures("mocked_api_base_url", "mocked_session_agency", "model_LittlepayConfig")
def test_request_card_tokenization_access(mocker, app_request):
    mock_response = {}
    mock_response["access_token"] = "123"
    mock_response["expires_at"] = "2024-01-01T00:00:00"

    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value
    mock_client.request_card_tokenization_access.return_value = mock_response

    response = request_card_tokenization_access(app_request)

    assert response.status is Status.SUCCESS
    assert response.access_token == "123"
    assert response.expires_at == "2024-01-01T00:00:00"
    assert response.exception is None
    assert response.status_code is None
    mock_client.oauth.ensure_active_token.assert_called_once()


@pytest.mark.django_db
@pytest.mark.usefixtures("mocked_api_base_url", "mocked_session_agency", "model_LittlepayConfig")
def test_request_card_tokenization_access_system_error(mocker, app_request):
    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value

    mock_error = {"message": "Mock error message"}
    mock_error_response = mocker.Mock(status_code=500, **mock_error)
    mock_error_response.json.return_value = mock_error
    http_error = HTTPError(response=mock_error_response)

    mock_client.request_card_tokenization_access.side_effect = http_error

    response = request_card_tokenization_access(app_request)

    assert response.status is Status.SYSTEM_ERROR
    assert response.access_token is None
    assert response.expires_at is None
    assert response.exception == http_error
    assert response.status_code == 500


@pytest.mark.django_db
@pytest.mark.usefixtures("mocked_api_base_url", "mocked_session_agency", "model_LittlepayConfig")
def test_request_card_tokenization_access_http_400_error(mocker, app_request):
    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value

    mock_error = {"message": "Mock error message"}
    mock_error_response = mocker.Mock(status_code=400, **mock_error)
    mock_error_response.json.return_value = mock_error
    http_error = HTTPError(response=mock_error_response)

    mock_client.request_card_tokenization_access.side_effect = http_error

    response = request_card_tokenization_access(app_request)

    assert response.status is Status.EXCEPTION
    assert response.access_token is None
    assert response.expires_at is None
    assert response.exception == http_error
    assert response.status_code == 400


@pytest.mark.django_db
@pytest.mark.usefixtures("mocked_api_base_url", "mocked_session_agency", "model_LittlepayConfig")
def test_request_card_tokenization_access_exception(mocker, app_request):
    mock_client_cls = mocker.patch("benefits.enrollment_littlepay.enrollment.Client")
    mock_client = mock_client_cls.return_value

    exception = Exception("some exception")
    mock_client.request_card_tokenization_access.side_effect = exception

    response = request_card_tokenization_access(app_request)

    assert response.status is Status.EXCEPTION
    assert response.access_token is None
    assert response.expires_at is None
    assert response.exception == exception
    assert response.status_code is None
