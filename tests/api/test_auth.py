import os

import pytest


pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_authenticated_profile_matches_account(api):
    response = api.request("GET", "/api/me")

    assert response.status_code == 200
    assert "application/json" in response.headers.get("Content-Type", "")
    assert response.json()["email"] == os.environ["KOEL_EMAIL"]


@pytest.mark.smoke
def test_anonymous_profile_is_rejected(anonymous_api):
    expected = int(os.getenv("EXPECTED_UNAUTH_STATUS", "401"))

    response = anonymous_api.request("GET", "/api/me")

    assert response.status_code == expected
