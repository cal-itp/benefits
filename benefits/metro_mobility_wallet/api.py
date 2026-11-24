import base64

import requests
from django.conf import settings


class Client:
    def __init__(self, api_url, api_key):
        self.api_url = api_url.strip("/")

        encoded_bytes = base64.b64encode(bytes(f"{api_key}:", "utf-8"))
        self.authorization_header_value = f"Basic {encoded_bytes.decode()}"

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
            "projectId": "<UUID>",
            "fieldData": [
                {
                    "formFieldId": "<UUID>",
                    "fieldType": "name",
                    "firstName": first_name,
                    "lastName": last_name,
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
                {"formFieldId": "<UUID>", "fieldType": "email", "value": email},
                {"formFieldId": "<UUID>", "fieldType": "phone", "value": phone},
            ],
        }

        response = requests.post(
            url,
            json=request_body,
            headers=self._authorization_header(),
            timeout=timeout,
        )
        response.raise_for_status()
