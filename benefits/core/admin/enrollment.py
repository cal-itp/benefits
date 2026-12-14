from adminsortable2.admin import SortableAdminMixin
from django import forms
from django.contrib import admin
from django.core.exceptions import ValidationError

from benefits.core import models
from benefits.core.models.common import template_path
from benefits.core.models.enrollment import EnrollmentFlow

from .mixins import ProdReadOnlyPermissionMixin, StaffPermissionMixin, SuperuserPermissionMixin


@admin.register(models.EnrollmentEvent)
class EnrollmentEventAdmin(ProdReadOnlyPermissionMixin, admin.ModelAdmin):
    list_display = ("enrollment_datetime", "transit_agency", "enrollment_flow", "enrollment_method", "verified_by")
    ordering = ("-enrollment_datetime",)


@admin.register(models.EligibilityApiVerificationRequest)
class EligibilityApiVerificationRequestAdmin(SuperuserPermissionMixin, admin.ModelAdmin):
    list_display = ("label", "api_url")


class EnrollmentFlowForm(forms.ModelForm):
    def has_field(self, field_name):
        return self.fields.get(field_name) is not None

    def get(self, cleaned_data, field_name):
        """
        If the field is present on the form, simply get the value from the cleaned_data.

        If the field is not present on the form, that means the user doesn't have access to the field,
        so get the value from the form's instance of the object.
        """
        return cleaned_data.get(field_name) if self.has_field(field_name) else getattr(self.instance, field_name)

    def clean(self):
        cleaned_data = super().clean()

        field_errors = {}
        non_field_errors = []

        supports_expiration = cleaned_data.get("supports_expiration")

        if supports_expiration:
            expiration_days = cleaned_data.get("expiration_days")
            expiration_reenrollment_days = cleaned_data.get("expiration_reenrollment_days")

            message = "When support_expiration is True, this value must be greater than 0."
            if expiration_days is None or expiration_days <= 0:
                field_errors.update(expiration_days=ValidationError(message))
            if expiration_reenrollment_days is None or expiration_reenrollment_days <= 0:
                field_errors.update(expiration_reenrollment_days=ValidationError(message))

        # these fields might not be on the form, so use helper method to correctly get the value
        eligibility_api_request = self.get(cleaned_data, "api_request")
        claims_request = self.get(cleaned_data, "claims_request")

        supported_enrollment_methods = self.get(cleaned_data, "supported_enrollment_methods")
        supports_self_service = (
            supported_enrollment_methods and models.EnrollmentMethods.SELF_SERVICE in supported_enrollment_methods
        )

        if supports_self_service and not (claims_request or eligibility_api_request):
            message = "Must configure either claims verification or Eligibility API verification."
            non_field_errors.append(ValidationError(message))

        system_name = self.get(cleaned_data, "system_name")
        selection_label_template_path = EnrollmentFlow.get_selection_label_template(system_name)
        if supports_self_service and not template_path(selection_label_template_path):
            # we can't add a field-level validation error
            # because the actual template for the self-service flow is derived from a pattern
            non_field_errors.append(ValidationError(f"Template not found: {selection_label_template_path}"))

        supports_in_person = (
            supported_enrollment_methods and models.EnrollmentMethods.IN_PERSON in supported_enrollment_methods
        )
        in_person_policy = self.get(cleaned_data, "in_person_policy")
        if supports_in_person and not in_person_policy:
            field_errors.update(
                in_person_policy=ValidationError(
                    "If the flow intends to support In-person Enrollment, it must be configured with associated policy language."  # noqa: E501
                )
            )

        for field_name, validation_error in field_errors.items():
            self.add_error(field_name, validation_error)
        for validation_error in non_field_errors:
            self.add_error(None, validation_error)


@admin.register(models.EnrollmentFlow)
class SortableEnrollmentFlowAdmin(StaffPermissionMixin, SortableAdminMixin, admin.ModelAdmin):
    list_display = ("system_name", "label")
    form = EnrollmentFlowForm


class EnrollmentFlowChoiceField(forms.ModelMultipleChoiceField):
    def label_from_instance(self, obj: EnrollmentFlow) -> str:
        return obj.system_name
