import pytest

import benefits.in_person.views as views


@pytest.mark.django_db
class TestAdditionalAgenciesView:
    @pytest.fixture
    def view(self, model_User, app_request, mocked_session_agency):
        # manually attach a logged-in user to the request
        app_request.user = model_User

        v = views.AdditionalAgenciesView()
        v.setup(app_request)
        v.agency = mocked_session_agency(app_request)
        return v

    @pytest.mark.usefixtures("model_TransitAgencyGroup")
    def test_get_context_data(self, view, model_TransitAgency_2):
        """Confirimg that it's inherited correctly from the self-service AdditionalAgenciesView."""
        context_data = view.get_context_data()
        assert model_TransitAgency_2.short_name in context_data["agencies"]
