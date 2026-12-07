import pytest
from django.urls import reverse

import benefits.in_person.views as views
from benefits.routes import routes


@pytest.fixture
def card_tokenize_form_data():
    return {"card_token": "tokenized_card"}


@pytest.fixture
def invalid_form_data():
    return {"invalid": "data"}


@pytest.fixture
def mocked_enrollment_analytics_module(mocker):
    return mocker.patch.object(views, "enrollment_analytics")


@pytest.fixture
def mocked_sentry_sdk_module(mocker):
    return mocker.patch.object(views, "sentry_sdk")


@pytest.mark.django_db
@pytest.mark.parametrize("viewname", [routes.IN_PERSON_ELIGIBILITY, routes.IN_PERSON_ENROLLMENT])
def test_view_not_logged_in(client, viewname):
    path = reverse(viewname)

    response = client.get(path)
    assert response.status_code == 302
    assert response.url == "/admin/login/?next=" + path
