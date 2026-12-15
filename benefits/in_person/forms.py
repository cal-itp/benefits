"""
The in-person eligibility application: Form definition for the
in-person eligibility verification flow, in which a
transit agency employee manually verifies a rider's eligibility.
"""

import calendar
import datetime as dt
from dataclasses import dataclass

from django import forms
from django.utils import timezone
from django.utils.choices import BlankChoiceIterator
from django.utils.dates import MONTHS

from benefits.core import models, widgets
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

    def __init__(self, flow: models.EnrollmentFlow, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.classes = "in-person-eligibility-form"

        self.fields["verified"] = forms.BooleanField(
            required=True,
            label=flow.in_person_policy,
            widget=forms.widgets.CheckboxInput,
        )


class ExpirationForm(forms.Form):
    """Form to enter a custom expiration date after choosing a flow that supports that."""

    action_url = routes.IN_PERSON_ENTER_EXPIRATION
    cancel_url = routes.ADMIN_INDEX
    method = "POST"  # Why do we do this? Did we at some point have a form that _didn't_ POST?
    use_custom_validity = True

    id = "form-enter-expiration"
    classes = "in-person-expiration-form"
    blurb = "Copy over the expiration date from the <TODO: make dynamic> card."

    months_with_blank = BlankChoiceIterator(list(MONTHS.items()), [("", "– Select –")])
    month_message = "Please select a month"
    year_message = "Please enter 4 digits for the year."
    both_message = "Please enter an expiration date."
    month = forms.ChoiceField(
        choices=months_with_blank,
        error_messages={
            "required": month_message,
            "invalid": month_message,
        },
    )
    year = forms.CharField(
        widget=widgets.FormControlTextInput(placeholder="YYYY"),
        max_length=4,
        error_messages={
            "required": year_message,
            "invalid": year_message,
        },
    )

    def clean(self):
        cleaned_data = super().clean()

        month = cleaned_data.get("month")
        year = cleaned_data.get("year")

        if month and year:
            month = int(month)
            last_day_of_month = calendar.monthrange(year, month)[1]
            dtz = timezone.get_default_timezone()
            expiration_datetime = dt.datetime(year, month, last_day_of_month, tzinfo=dtz)

            if expiration_datetime < dt.datetime.now(tz=dtz):
                self.add_error(None, "Please add an expiration date in the future.")
            else:
                cleaned_data["expiration_datetime"] = expiration_datetime
        elif not month and not year:
            self.add_error(None, "Please enter an expiration date.")

    # guard against non-integers provided to this TextField
    def clean_year(self) -> int | None:
        try:
            return int(self.cleaned_data.get("year"))
        except TypeError, ValueError:
            raise forms.ValidationError("Enter a valid year as a four digit number.")
