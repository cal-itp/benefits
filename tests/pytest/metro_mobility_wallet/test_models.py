import pytest

from benefits.core.models import SecretNameField
from benefits.metro_mobility_wallet.models import SubmittableConfig


@pytest.fixture
def model_SubmittableConfig():
    submittable_config = SubmittableConfig.objects.create(
        label="mmw_pilot_program",
        api_key_secret_name="submittable-api-key",
    )

    return submittable_config


@pytest.mark.django_db
def test_SubmittableConfig_api_key(mocker, model_SubmittableConfig):
    api_key = "abcd1234"
    mocked_secret_value = mocker.patch.object(SecretNameField, "secret_value", return_value=api_key)

    result = model_SubmittableConfig.api_key

    assert result == api_key
    mocked_secret_value.assert_called_once_with(model_SubmittableConfig)


@pytest.mark.django_db
def test_SubmittableConfig_str(model_SubmittableConfig):
    assert str(model_SubmittableConfig) == model_SubmittableConfig.label
