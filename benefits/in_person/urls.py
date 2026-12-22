from django.contrib import admin
from django.urls import path

from benefits.enrollment_init.routes import routes as init_routes
from benefits.enrollment_littlepay.routes import routes as littlepay_routes
from benefits.enrollment_switchio.routes import routes as switchio_routes
from benefits.routes import routes

from . import views

app_name = "in_person"
urlpatterns = [
    path(
        "providers/",
        admin.site.admin_view(views.AdditionalAgenciesView.as_view()),
        name=routes.name(routes.IN_PERSON_ADDITIONAL_AGENCIES),
    ),
    path(
        "eligibility/",
        admin.site.admin_view(views.EligibilityIndexView.as_view()),
        name=routes.name(routes.IN_PERSON_ELIGIBILITY_SELECTION),
    ),
    path(
        "eligibility/verification",
        admin.site.admin_view(views.VerificationView.as_view()),
        name=routes.name(routes.IN_PERSON_ELIGIBILITY_VERIFICATION),
    ),
    path(
        "eligibility/expiration",
        admin.site.admin_view(views.ExpirationView.as_view()),
        name=routes.name(routes.IN_PERSON_ENTER_EXPIRATION),
    ),
    path(
        "enrollment/",
        admin.site.admin_view(views.EnrollmentIndexView.as_view()),
        name=routes.name(routes.IN_PERSON_ENROLLMENT),
    ),
    path(
        "enrollment/error",
        admin.site.admin_view(views.SystemErrorView.as_view()),
        name=routes.name(routes.IN_PERSON_ENROLLMENT_SYSTEM_ERROR),
    ),
    path(
        "enrollment/error/reenrollment",
        admin.site.admin_view(views.ReenrollmentErrorView.as_view()),
        name=routes.name(routes.IN_PERSON_ENROLLMENT_REENROLLMENT_ERROR),
    ),
    path(
        "enrollment/init",
        admin.site.admin_view(views.InitIndexView.as_view()),
        name=routes.name(init_routes.IN_PERSON_ENROLLMENT_INIT),
    ),
    path(
        "enrollment/littlepay",
        admin.site.admin_view(views.LittlepayIndexView.as_view()),
        name=routes.name(littlepay_routes.IN_PERSON_ENROLLMENT_LITTLEPAY_INDEX),
    ),
    path(
        "enrollment/littlepay/token/",
        admin.site.admin_view(views.LittlepayTokenView.as_view()),
        name=routes.name(littlepay_routes.IN_PERSON_ENROLLMENT_LITTLEPAY_TOKEN),
    ),
    path(
        "enrollment/retry",
        admin.site.admin_view(views.RetryView.as_view()),
        name=routes.name(routes.IN_PERSON_ENROLLMENT_RETRY),
    ),
    path(
        "enrollment/success",
        admin.site.admin_view(views.SuccessView.as_view()),
        name=routes.name(routes.IN_PERSON_ENROLLMENT_SUCCESS),
    ),
    path(
        "enrollment/switchio",
        admin.site.admin_view(views.SwitchioEnrollmentIndexView.as_view()),
        name=routes.name(switchio_routes.IN_PERSON_ENROLLMENT_SWITCHIO_INDEX),
    ),
    path(
        "enrollment/switchio/gateway_url",
        admin.site.admin_view(views.SwitchioGatewayUrlView.as_view()),
        name=routes.name(switchio_routes.IN_PERSON_ENROLLMENT_SWITCHIO_GATEWAY_URL),
    ),
    path("error/", admin.site.admin_view(views.ServerErrorView.as_view()), name=routes.name(routes.IN_PERSON_SERVER_ERROR)),
]
