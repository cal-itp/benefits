import pytest
from cdt_identity.claims import ClaimsResult
from cdt_identity.session import Session as OAuthSession
from django.urls import reverse

import benefits.metro_mobility_wallet.views as views
from benefits.core.models.enrollment import EnrollmentFlow, SystemName
from benefits.metro_mobility_wallet.session import Session
from benefits.routes import routes


@pytest.fixture
def mocked_session_terms(mocker):
    session = mocker.Mock(spec=Session)
    mocker.patch("benefits.metro_mobility_wallet.views.eligibility.Session", return_value=session)
    return session


@pytest.fixture
def model_ClaimsVerificationRequest_with_extra_claims(model_ClaimsVerificationRequest):
    model_ClaimsVerificationRequest.extra_claims = "given_name family_name email phone_number"
    model_ClaimsVerificationRequest.save()

    return model_ClaimsVerificationRequest


@pytest.fixture
def form_data():
    return {"email": "mail@example.com", "phone_number": "987-654-3210"}


@pytest.fixture
def invalid_form_data():
    return {"email": "mail@example", "phone_number": "abc-123-@#$%"}


@pytest.mark.django_db
class TestIndexView:

    @pytest.fixture
    def model_metro_EnrollmentFlow(self, model_IdentityGatewayConfig):
        return EnrollmentFlow.objects.create(
            system_name=SystemName.METRO_MOBILITY_WALLET, oauth_config=model_IdentityGatewayConfig
        )

    @pytest.fixture
    def view(self, app_request):
        v = views.IndexView()
        v.setup(app_request)
        return v

    def test_template_name(self, view):
        assert view.template_name == "metro_mobility_wallet/index.html"

    @pytest.mark.usefixtures("model_metro_EnrollmentFlow")
    def test_get(self, view, app_request, mocker, mocked_session_reset):
        mock_session = mocker.patch("benefits.metro_mobility_wallet.views.index.Session")

        response = view.get(app_request)

        assert response.status_code == 200
        mock_session.assert_called_once_with(app_request)
        mocked_session_reset.assert_called_once_with(app_request)


class TestTermsView:
    @pytest.fixture
    def view(self, app_request):
        v = views.TermsView()
        v.setup(app_request)
        return v

    def test_template_name(self, view):
        assert view.template_name == "metro_mobility_wallet/terms.html"

    def test_form_valid(self, view, mocked_session_terms):
        form = view.form_class(data={"accepted_terms": True})

        assert form.is_valid()
        response = view.form_valid(form)

        assert mocked_session_terms.accepted_terms is True
        assert response.url == reverse("metro_mobility_wallet:apply")


class TestApplyView:
    @pytest.fixture
    def view(self, app_request):
        v = views.ApplyView()
        v.setup(app_request)
        return v

    def test_template_name(self, view):
        assert view.template_name == "metro_mobility_wallet/apply.html"

    def test_get_context_data(self, view):
        context_data = view.get_context_data()
        cta_button = context_data["call_to_action_button"]

        assert cta_button.text == "Get started with"
        assert cta_button.fallback_text == "Login.gov"
        assert cta_button.route == "metro_mobility_wallet:cdt:login"
        assert cta_button.extra_classes == "login"


class TestConfirmationView:
    @pytest.fixture
    def view(self, app_request):
        v = views.ConfirmationView()
        v.setup(app_request)
        return v

    @pytest.fixture
    def extra_claims_result(self):
        return ClaimsResult(
            verified={
                "given_name": "Marty",
                "family_name": "Ail",
                "email": "mail@example.com",
                "phone_number": "+19876543210",
            }
        )

    def test_template_name(self, view):
        assert view.template_name == "metro_mobility_wallet/confirmation.html"

    @pytest.mark.django_db
    def test_get(self, view, app_request, model_ClaimsVerificationRequest_with_extra_claims, extra_claims_result):
        OAuthSession(
            app_request,
            claims_request=model_ClaimsVerificationRequest_with_extra_claims,
            claims_result=extra_claims_result,
        )

        view.get(app_request)

        assert view.initial == {
            "email": "mail@example.com",
            "phone_number": "987-654-3210",
        }

    @pytest.mark.django_db
    def test_get_context_data(self, view, app_request, model_ClaimsVerificationRequest_with_extra_claims, extra_claims_result):
        OAuthSession(
            app_request,
            claims_request=model_ClaimsVerificationRequest_with_extra_claims,
            claims_result=extra_claims_result,
        )

        view.get(app_request)

        context_data = view.get_context_data()
        first_name = context_data["first_name"]
        last_name = context_data["last_name"]
        cta_button = context_data["call_to_action_button"]

        assert first_name == "Marty"
        assert last_name == "Ail"
        assert cta_button.text == "Submit"
        assert cta_button.route == "metro_mobility_wallet:confirmation"

    def test_form_valid(self, mocker, view, form_data):
        mocker.patch(
            "benefits.core.session.oauth_extra_claims_dict",
            return_value={"given_name": "Marty", "family_name": "Ail"},
        )
        mock_submittable_config = mocker.Mock()
        mocker.patch(
            "benefits.metro_mobility_wallet.views.enrollment.SubmittableConfig.objects.first",
            return_value=mock_submittable_config,
        )
        mock_client_cls = mocker.patch("benefits.metro_mobility_wallet.views.enrollment.Client")
        mock_client = mock_client_cls.return_value

        form_class = view.get_form_class()
        form = form_class(data=form_data)
        form.is_valid()

        response = view.form_valid(form)

        mock_client_cls.assert_called_once_with(mock_submittable_config)
        mock_client.post_submission.assert_called_once_with(
            first_name="Marty",
            last_name="Ail",
            email=form_data["email"],
            phone=form_data["phone_number"],
        )

        assert response.status_code == 302
        assert response.url == reverse("metro_mobility_wallet:success")

    def test_form_invalid(self, mocker, view, invalid_form_data):
        mocker.patch(
            "benefits.core.session.oauth_extra_claims_dict", return_value={"given_name": "Marty", "family_name": "Ail"}
        )

        form_class = view.get_form_class()
        form = form_class(data=invalid_form_data)

        response = view.form_invalid(form)

        assert response.status_code == 200
        assert response.template_name == ["metro_mobility_wallet/confirmation.html"]

    def test_form_invalid_recaptcha_fail(self, mocker, view, invalid_form_data):
        mocker.patch(
            "benefits.core.session.oauth_extra_claims_dict", return_value={"given_name": "Marty", "family_name": "Ail"}
        )
        mocker.patch("benefits.metro_mobility_wallet.views.enrollment.recaptcha.has_error", return_value=True)
        messages = mocker.spy(views.enrollment, "messages")

        form_class = view.get_form_class()
        form = form_class(data=invalid_form_data)

        response = view.form_invalid(form)

        assert response.status_code == 200
        assert response.template_name == ["metro_mobility_wallet/confirmation.html"]
        messages.error.assert_called_once()


class TestSuccessView:
    @pytest.fixture
    def view(self, app_request):
        v = views.SuccessView()
        v.setup(app_request)
        return v

    def test_get_logged_in(self, view, app_request, mocker):
        mock_session = mocker.patch("benefits.metro_mobility_wallet.views.enrollment.session")
        mock_session.logged_in.return_value = True

        response = view.get(app_request)

        assert response.status_code == 200
        assert response.template_name == ["metro_mobility_wallet/success.html"]
        assert {"origin": reverse(routes.LOGGED_OUT)} in mock_session.update.call_args

    def test_get_not_logged_in(self, view, app_request, mocker):
        mock_session = mocker.patch("benefits.metro_mobility_wallet.views.enrollment.session")
        mock_session.logged_in.return_value = False

        response = view.get(app_request)

        assert response.status_code == 200
        assert response.template_name == ["metro_mobility_wallet/success.html"]
        assert {"origin": reverse("metro_mobility_wallet:success")} in mock_session.update.call_args


@pytest.mark.django_db
class TestBaseErrorView:

    @pytest.fixture
    def view(self, app_request):
        v = views.BaseErrorView()
        v.setup(app_request)
        return v

    def test_template_inference(self):
        v = views.BaseErrorView(status_code=420)
        assert v.template_name == "420.html"

    def test_dispatch__pageview_decorator(self, view, app_request, mocker):
        """Verify pageview_decorator triggers analytics event."""
        # patch the analytics module where it is USED (in middleware)
        # to ensure the middleware instance sees the mock
        mock_send = mocker.patch("benefits.core.middleware.analytics.send_event")

        # mock the event creation itself to ensure it doesn't
        # fail silently if app_request is missing analytics context.
        mock_event = mocker.patch("benefits.core.middleware.analytics.ViewedPageEvent").return_value

        # calling dispatch triggers the decorator chain
        response = view.dispatch(app_request)

        # TemplateResponses are lazy; rendering them ensures the
        # decorator's process_response logic is fully realized.
        if hasattr(response, "render"):
            response.render()

        mock_send.assert_called_once_with(mock_event)

    def test_render_to_response__injects_status(self, view):
        """Verifies the status code is correctly passed to the TemplateResponse."""
        view.status_code = 420
        response = view.render_to_response({})
        assert response.status_code == 420

    def test_post_is_get(self, view, app_request_post, mocker):
        spy = mocker.patch.object(view, "get")
        view.post(app_request_post)
        spy.assert_called_once()
