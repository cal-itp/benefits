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


class InPersonEligibilityForm(forms.Form):
    """Form to capture eligibility for in-person verification flow selection."""

    action_url = routes.IN_PERSON_ELIGIBILITY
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
