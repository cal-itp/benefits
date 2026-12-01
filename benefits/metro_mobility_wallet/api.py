import base64

import requests
from django.conf import settings


class Client:
    def __init__(self, submittable_config):
        self.api_url = "https://submittable-api.submittable.com/v4"

        encoded_bytes = base64.b64encode(bytes(f"{submittable_config.api_key}:", "utf-8"))
        self.authorization_header_value = f"Basic {encoded_bytes.decode()}"

        # Need to cast from UUID to string to serialize to JSON when POSTing
        self.project_id = str(submittable_config.project_id)
        self.name_field_id = str(submittable_config.name_field_id)
        self.address_field_id = str(submittable_config.address_field_id)
        self.email_field_id = str(submittable_config.email_field_id)
        self.phone_field_id = str(submittable_config.phone_field_id)

    def _endpoint_url(self, endpoint):
        return f"{self.api_url}/{endpoint}"

    def _authorization_header(self):
        return {"Authorization": self.authorization_header_value}

    def post_submission(self, first_name, last_name, email, phone, timeout=settings.REQUESTS_TIMEOUT):
        """
        Creates a new Submittable submission.
        """

        url = self._endpoint_url("submissions")

        request_body = {
            "email": email,
            "firstName": first_name,
            "lastName": last_name,
            "projectId": self.project_id,
            "fieldData": [
                {
                    "formFieldId": self.name_field_id,
                    "fieldType": "name",
                    "firstName": first_name,
                    "lastName": last_name,
                },
                {
                    "formFieldId": self.address_field_id,
                    "fieldType": "address",
                    "address1": "456 Main St",
                    "address2": "",
                    "city": "Los Angeles",
                    "region": "CA",
                    "postalCode": "90012",
                    "country": "US",
                },
                {"formFieldId": self.email_field_id, "fieldType": "email", "value": email},
                {"formFieldId": self.phone_field_id, "fieldType": "phone", "value": phone},
            ],
        }

        response = requests.post(
            url,
            json=request_body,
            headers=self._authorization_header(),
            timeout=timeout,
        )
        response.raise_for_status()
