import pytest

import benefits.in_person.views as views


@pytest.mark.django_db
class TestInitEnrollmentView:
    @pytest.fixture
    def view(self, app_request, model_TransitAgency, model_InitConfig, model_EnrollmentFlow, model_User):
        app_request.user = model_User
        v = views.InitEnrollmentView()
        v.setup(app_request)
        v.agency = model_TransitAgency
        v.flow = model_EnrollmentFlow
        return v

    def test_get_verified_by(self, mocker, app_request, view):
        app_request.user = mocker.Mock(first_name="First", last_name="Last")

        assert view._get_verified_by() == "First Last"
