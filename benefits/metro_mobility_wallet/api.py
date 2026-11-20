import base64


class Client:
    def __init__(self, api_url, api_key):
        self.api_url = api_url.strip("/")

        encoded_bytes = base64.b64encode(bytes(f"{api_key}:", "utf-8"))
        self.authorization_header_value = f"Basic {encoded_bytes.decode()}"
