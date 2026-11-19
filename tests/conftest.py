import os

import pytest
from dotenv import load_dotenv

from support.api_client import KoelApi


load_dotenv()


def required_env(name):
    value = os.getenv(name)
    if not value:
        raise pytest.UsageError(f"Required environment variable missing: {name}")
    return value


def pytest_runtest_setup(item):
    if item.get_closest_marker("mutating"):
        if os.getenv("ALLOW_MUTATIONS") != "1":
            pytest.skip("Mutating tests require ALLOW_MUTATIONS=1")


@pytest.fixture
def base_url():
    return required_env("KOEL_BASE_URL")


@pytest.fixture
def anonymous_api(base_url):
    client = KoelApi(base_url)
    yield client
    client.close()


@pytest.fixture
def api(base_url):
    client = KoelApi(base_url)
    try:
        client.login(
            required_env("KOEL_EMAIL"),
            required_env("KOEL_PASSWORD"),
        )
        yield client
    finally:
        client.close()


@pytest.fixture
def api_b(base_url):
    client = KoelApi(base_url)
    try:
        client.login(
            required_env("KOEL_USER_B_EMAIL"),
            required_env("KOEL_USER_B_PASSWORD"),
        )
        yield client
    finally:
        client.close()


@pytest.fixture
def song_ids():
    return [
        required_env("KOEL_SONG_ID_1"),
        required_env("KOEL_SONG_ID_2"),
    ]
