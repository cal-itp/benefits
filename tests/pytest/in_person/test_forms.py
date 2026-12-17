import datetime as dt
import zoneinfo

import pytest

from benefits.core import models
from benefits.in_person.forms import EligibilitySelectionForm, ExpirationForm


@pytest.mark.django_db
def test_eligibility_logged_in_filtering_flows(model_TransitAgency):
    self_service = models.EnrollmentFlow.objects.create(
        supported_enrollment_methods=[models.EnrollmentMethods.SELF_SERVICE], label="Self-Service"
    )
    in_person = models.EnrollmentFlow.objects.create(
        supported_enrollment_methods=[models.EnrollmentMethods.IN_PERSON],
        label="In-Person",
    )
    both = models.EnrollmentFlow.objects.create(
        supported_enrollment_methods=[models.EnrollmentMethods.SELF_SERVICE, models.EnrollmentMethods.IN_PERSON],
        label="Both",
    )
    model_TransitAgency.enrollment_flows.set([self_service, in_person, both])
    model_TransitAgency.save()
    form = EligibilitySelectionForm(agency=model_TransitAgency)

    filtered_flow_ids = [choice[0] for choice in form.fields["flow"].choices]

    assert in_person.id, both.id in filtered_flow_ids
    assert self_service.id not in filtered_flow_ids


@pytest.mark.django_db
def test_expiration_form_clean():
    form = ExpirationForm({"month": 1, "year": "2099"})

    assert form.is_valid()  # calls custom clean()
    assert form.cleaned_data["expiration_datetime"] == dt.datetime(
        2099, 1, 31, tzinfo=zoneinfo.ZoneInfo(key="America/Los_Angeles")
    )


@pytest.mark.django_db
@pytest.mark.parametrize(
    "year, expected_last_day",
    [
        ("2027", 28),
        ("2028", 29),
    ],
)
def test_expiration_form_clean_leap_year(year, expected_last_day):
    form = ExpirationForm({"month": 2, "year": year})

    assert form.is_valid()  # calls custom clean()
    assert form.cleaned_data["expiration_datetime"] == dt.datetime(
        year, 2, expected_last_day, tzinfo=zoneinfo.ZoneInfo(key="America/Los_Angeles")
    )


@pytest.mark.django_db
def test_expiration_form_clean_past_date():
    form = ExpirationForm({"month": 3, "year": "1999"})

    assert not form.is_valid()
    assert form.non_field_errors()[0] == "Please add an expiration date in the future."


@pytest.mark.django_db
def test_expiration_form_clean_combined_error():
    form = ExpirationForm({"month": None, "year": ""})

    assert not form.is_valid()
    assert form.non_field_errors()[0] == "Please enter an expiration date."
