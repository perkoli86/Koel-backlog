from urllib.parse import urlsplit

import requests


class KoelApi:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def request(self, method, path, **kwargs):
        if not path.startswith("/") or path.startswith("//"):
            raise ValueError("Use an application-relative API path")

        target = self.base_url + path
        if urlsplit(target).netloc != urlsplit(self.base_url).netloc:
            raise ValueError("Unexpected API origin")

        return self.session.request(
            method,
            target,
            timeout=(5, 30),
            allow_redirects=False,
            **kwargs,
        )

    def login(self, email, password):
        response = self.request(
            "POST",
            "/api/me",
            json={"email": email, "password": password},
        )
        assert response.status_code == 200, (
            f"Login failed: HTTP {response.status_code}"
        )
        token = response.json().get("token")
        assert isinstance(token, str) and token, "Missing login token"

        self.session.headers["Authorization"] = f"Bearer {token}"

    def close(self):
        self.session.close()
