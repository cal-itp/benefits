import uuid

import pytest
from django.conf import settings

from benefits.metro_mobility_wallet.api import Client
from benefits.metro_mobility_wallet.models import SubmittableConfig


@pytest.mark.django_db
class TestClient:
    @pytest.fixture(autouse=True)
    def setup(self, mocker):
        self.config = SubmittableConfig.objects.create(
            label="Test Config",
            project_id=uuid.UUID("a0fe23fd-61d6-455f-8e19-808058603171"),
            name_field_id=uuid.UUID("b0fe23fd-61d6-455f-8e19-808058603171"),
            address_field_id=uuid.UUID("c0fe23fd-61d6-455f-8e19-808058603171"),
            email_field_id=uuid.UUID("d0fe23fd-61d6-455f-8e19-808058603171"),
            phone_field_id=uuid.UUID("e0fe23fd-61d6-455f-8e19-808058603171"),
        )
        mocker.patch(
            "benefits.metro_mobility_wallet.models.SubmittableConfig.api_key",
            "1234567890",
        )
        self.client = Client(self.config)

    def test_init(self):
        assert self.client.api_url == "https://submittable-api.submittable.com/v4"
        assert self.client.authorization_header_value == "Basic MTIzNDU2Nzg5MDo="
        assert self.client.project_id == str(self.config.project_id)
        assert self.client.name_field_id == str(self.config.name_field_id)
        assert self.client.address_field_id == str(self.config.address_field_id)
        assert self.client.email_field_id == str(self.config.email_field_id)
        assert self.client.phone_field_id == str(self.config.phone_field_id)

    def test_post_submission(self, mocker):
        mock_response = mocker.Mock()
        mock_post = mocker.patch("benefits.metro_mobility_wallet.api.requests.post", return_value=mock_response)
        expected_body = {
            "email": "jane.doe@example.com",
            "firstName": "Jane",
            "lastName": "Doe",
            "projectId": str(self.config.project_id),
            "fieldData": [
                {
                    "formFieldId": str(self.config.name_field_id),
                    "fieldType": "name",
                    "firstName": "Jane",
                    "lastName": "Doe",
                },
                {
                    "formFieldId": str(self.config.address_field_id),
                    "fieldType": "address",
                    "address1": "456 Main St",
                    "address2": "",
                    "city": "Los Angeles",
                    "region": "CA",
                    "postalCode": "90012",
                    "country": "US",
                },
                {
                    "formFieldId": str(self.config.email_field_id),
                    "fieldType": "email",
                    "value": "jane.doe@example.com",
                },
                {
                    "formFieldId": str(self.config.phone_field_id),
                    "fieldType": "phone",
                    "value": "213-123-4567",
                },
            ],
        }

        self.client.post_submission(
            first_name="Jane",
            last_name="Doe",
            email="jane.doe@example.com",
            phone="213-123-4567",
        )

        mock_post.assert_called_once_with(
            "https://submittable-api.submittable.com/v4/submissions",
            json=expected_body,
            headers={"Authorization": "Basic MTIzNDU2Nzg5MDo="},
            timeout=settings.REQUESTS_TIMEOUT,
        )

        mock_response.raise_for_status.assert_called_once()
