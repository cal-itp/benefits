"""
The in-person eligibility application: Form definition for the
in-person eligibility verification flow, in which a
transit agency employee manually verifies a rider's eligibility.
"""

from dataclasses import dataclass

from django import forms

from benefits.core import models
from benefits.enrollment.forms import CardTokenizeFailForm, CardTokenizeSuccessForm  # noqa
from benefits.routes import routes


@dataclass
class EligibilityPolicy:
    details: str


class EligibilitySelectionForm(forms.Form):
    """Form to capture selection for in-person enrollment flow."""

    action_url = routes.IN_PERSON_ELIGIBILITY_SELECTION
    id = "form-flow-selection"
    method = "POST"

    flow = forms.ChoiceField(label="Choose an eligibility type to qualify this rider.", widget=forms.widgets.RadioSelect)

    cancel_url = routes.ADMIN_INDEX

    flow_field_error_message = "Choose an eligibility type"

    def __init__(self, agency: models.TransitAgency, *args, **kwargs):
        super().__init__(*args, **kwargs)
        flows = agency.enrollment_flows.filter(supported_enrollment_methods__contains=models.EnrollmentMethods.IN_PERSON)

        self.classes = "in-person-eligibility-form"
        flow_field = self.fields["flow"]
        flow_field.choices = [(f.id, f.label) for f in flows]
        flow_field.widget.attrs.update({"data-custom-validity": self.flow_field_error_message})

        self.use_custom_validity = True

    def clean(self):
        cleaned_data = super().clean()

        flow_field_name = "flow"
        selected_flow = cleaned_data.get(flow_field_name)

        if not selected_flow:
            self.add_error(flow_field_name, self.flow_field_error_message)


class EligibilityVerificationForm(forms.Form):
    """Form to capture verification of in-person eligibility."""

    action_url = routes.IN_PERSON_ELIGIBILITY_VERIFICATION
    id = "form-flow-verification"
    method = "POST"

    cancel_url = routes.ADMIN_INDEX

    verified_message = "Please confirm that you checked the rider’s ID."
    eligible_message = "Please confirm that you checked the rider’s eligibility."

    def __init__(self, flow: models.EnrollmentFlow, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.classes = "in-person-eligibility-form"

        self.fields["verified"] = forms.BooleanField(
            required=True,
            label="I confirmed the rider’s identity using a government-issued photo ID.",
            widget=forms.widgets.CheckboxInput,
            error_messages={
                "required": self.verified_message,
            },
        )
        self.fields["eligible"] = forms.BooleanField(
            required=True,
            label="I verified the rider is eligible based on the policy above.",
            widget=forms.widgets.CheckboxInput,
            error_messages={
                "required": self.eligible_message,
            },
        )
