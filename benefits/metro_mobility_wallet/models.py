from django.db import models

from benefits.core.models.common import SecretNameField


class EligibilityClaims(models.Model):
    age_claim = models.CharField(help_text="The claim for the age-based eligibility criteria.")
    resident_claim = models.CharField(help_text="The claim for the residence-based eligibility criteria.")
    low_income_claim = models.CharField(help_text="The claim for the income-based eligibility criteria.")


class SubmittableConfig(models.Model):

    id = models.AutoField(primary_key=True)
    label = models.CharField(help_text="A human readable label, used as the display text in Admin.")

    api_key_secret_name = SecretNameField(
        help_text="The name of the secret containing the key used to access the Submittable API.",
        default="",
        blank=True,
    )

    project_id = models.UUIDField(null=True, blank=True, help_text="The ID of the projectId Submission request field.")

    name_field_id = models.UUIDField(
        null=True, blank=True, help_text="The ID of the formFieldId Submission request name field."
    )

    address_field_id = models.UUIDField(
        null=True, blank=True, help_text="The ID of the formFieldId Submission request address field."
    )

    email_field_id = models.UUIDField(
        null=True, blank=True, help_text="The ID of the formFieldId Submission request email field."
    )

    phone_field_id = models.UUIDField(
        null=True, blank=True, help_text="The ID of the formFieldId Submission request phone field."
    )

    @property
    def api_key(self):
        secret_field = self._meta.get_field("api_key_secret_name")
        return secret_field.secret_value(self)

    def __str__(self):
        return self.label
