import pytest
from django.forms import ValidationError

from benefits.core.models import SecretNameField
from benefits.enrollment_init.models import InitConfig, InitGroup
from benefits.enrollment_init.routes import routes


@pytest.mark.django_db
def test_InitConfig_defaults():
    init_config = InitConfig.objects.create(environment="dev")

    assert init_config.environment == "dev"
    assert init_config.tokenization_api_key == ""
    assert init_config.registration_api_base_url == ""
    assert init_config.registration_api_username == ""
    assert init_config.registration_api_password_secret_name == ""

    # test fails if save fails
    init_config.save()


@pytest.mark.django_db
def test_InitConfig_clean_first_time_instance():
    # Simulate how Django Admin would call clean() on a new instance
    # first create a InitConfig instance without saving it to the database
    init_config = InitConfig(environment="dev")
    init_config.tokenization_api_key = "apikey"
    # then call clean() on it, which is what Django Admin does before saving
    # test fails if clean() fails
    init_config.clean()


@pytest.mark.django_db
def test_InitConfig_clean(model_TransitAgency):
    init_config = InitConfig.objects.create(environment="dev")
    init_config.transit_agency = model_TransitAgency
    model_TransitAgency.transit_processor_config = init_config
    model_TransitAgency.save()

    with pytest.raises(ValidationError) as e:
        model_TransitAgency.clean()

    errors = e.value.error_dict

    assert len(errors) == 1

    # the error_dict contains 1 item with key None to value of list of ValidationErrors
    item = list(errors.items())[0]
    key, validation_errors = item
    error_message = validation_errors[0].message
    assert (
        error_message
        == "INIT configuration is missing fields that are required when this agency is active. Missing fields: tokenization_api_key, registration_api_base_url, registration_api_username, registration_api_password_secret_name"  # noqa
    )


@pytest.mark.django_db
def test_InitConfig_registration_api_password(mocker, model_InitConfig):
    pw = "P@ssword123"
    mocked_secret_value = mocker.patch.object(SecretNameField, "secret_value", return_value=pw)

    result = model_InitConfig.registration_api_password

    assert result == pw
    mocked_secret_value.assert_called_once_with(model_InitConfig)


@pytest.mark.django_db
def test_InitConfig_system_name(model_InitConfig):
    assert model_InitConfig.system_name == "init"


@pytest.mark.django_db
def test_InitConfig_system_name_for_display(model_InitConfig):
    assert model_InitConfig.system_name_for_display == "INIT"


@pytest.mark.django_db
def test_InitConfig_info_url(model_InitConfig):
    assert model_InitConfig.info_url.startswith("https://")


@pytest.mark.django_db
def test_InitConfig_enrollment_index_route(model_InitConfig):
    assert model_InitConfig.enrollment_index_route == routes.ENROLLMENT_INIT_INDEX


@pytest.mark.django_db
def test_InitConfig_in_person_enrollment_index_route(model_InitConfig):
    assert model_InitConfig.in_person_enrollment_index_route == routes.IN_PERSON_ENROLLMENT_INIT_INDEX


@pytest.mark.django_db
def test_InitGroup_by_id_matching(model_InitGroup):
    flow = InitGroup.by_id(model_InitGroup.id)

    assert flow == model_InitGroup


@pytest.mark.django_db
def test_InitGroup_by_id_nonmatching():
    with pytest.raises(InitGroup.DoesNotExist):
        InitGroup.by_id(99999)
