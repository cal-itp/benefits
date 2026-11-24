import pytest
from django.conf import settings

from benefits.metro_mobility_wallet.api import Client


class TestClient:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.client = Client(api_url="https://example.com", api_key="1234567890")

    def test_init(self):
        assert self.client.authorization_header_value == "Basic MTIzNDU2Nzg5MDo="

    def test_post_submission(self, mocker):

        mock_response = mocker.Mock()
        mock_post = mocker.patch("benefits.metro_mobility_wallet.api.requests.post", return_value=mock_response)
        expected_body = {
            "email": "jane.doe@example.com",
            "firstName": "Jane",
            "lastName": "Doe",
            "projectId": "<UUID>",
            "fieldData": [
                {
                    "formFieldId": "<UUID>",
                    "fieldType": "name",
                    "firstName": "Jane",
                    "lastName": "Doe",
                },
                {
                    "formFieldId": "<UUID>",
                    "fieldType": "address",
                    "address1": "456 Main St",
                    "address2": "",
                    "city": "Los Angeles",
                    "region": "CA",
                    "postalCode": "90012",
                    "country": "US",
                },
                {
                    "formFieldId": "<UUID>",
                    "fieldType": "email",
                    "value": "jane.doe@example.com",
                },
                {
                    "formFieldId": "<UUID>",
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
            "https://example.com/submissions",
            json=expected_body,
            headers={"Authorization": "Basic MTIzNDU2Nzg5MDo="},
            timeout=settings.REQUESTS_TIMEOUT,
        )

        mock_response.raise_for_status.assert_called_once()
