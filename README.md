# Koel Backlog (koel-sdet)
Directory structure
I would give you a real SDET onboarding backlog centered on the risks that matter most in a music application: users must be able to sign in, find music, play it, manage playlists, and retain their personal data without exposing it to another user.

Below is that backlog, a repository structure, working starter code, and step-by-step execution instructions using your tools.

Two important boundaries before we start:

- I’m adopting the perspective of your SDET manager, not claiming to be employed by Koel or to know its private backlog.
- I retrieved your target URL, but the page requires JavaScript, so the retrieval did not reveal its rendered controls, deployed version, or actual network traffic. I therefore cannot honestly provide “verified live selectors” or claim I executed tests against it. The tasks below are grounded in Koel’s actual documented capabilities and APIs, with an explicit discovery step to confirm what your particular deployment supports. [qa.koel](https://qa.koel.app/#!/home)

Koel’s upstream application uses Laravel and Vue and supports music-library scanning, playback, playlists, and other features. Not every upstream feature necessarily exists in your QA deployment or its edition. [github](https://github.com/koel/koel)

# Part 1 — Your actual SDET task backlog

The task IDs below are proposed work items for your repository, not existing Koel tickets. Priorities are my proposed risk-based ordering, not measured demand from Koel’s internal team.

## Task overview

| ID | Task | Priority | Main tools | Deliverable |
|---|---|---|---|---|
| SDET-001 | Establish the environment, permissions, and application contract | P0 | Browser DevTools, Postman, Docker | Environment inventory and verified endpoint/selector map |
| SDET-002 | Automate authentication and session regression | P0 | Python, pytest, requests, Selenium | API and browser authentication tests |
| SDET-003 | Validate library browsing and search | P1 | Selenium, Postman, Python | Deterministic search and library regression tests |
| SDET-004 | Validate playback, pause, seek, and queue behavior | P0 | Selenium, DevTools, Python | Playback regression with meaningful audio-state assertions |
| SDET-005 | Validate playlist lifecycle and persistence | P0 | Postman, Python, Selenium | Create/read/update/delete and song-membership tests |
| SDET-006 | Validate favorites, play counts, and persistence | P1 | Python, Postman, DBeaver/MySQL Workbench | Interaction tests and targeted database checks |
| SDET-007 | Verify authorization and user-data isolation | P0 | Postman, Python, two test users | Cross-user and role-based access tests |
| SDET-008 | Validate media import and database integrity | P1 | Docker, Python, DBeaver | Controlled import/rescan tests and integrity evidence |
| SDET-009 | Build Jenkins quality gates and actionable failure reports | P0 | Jenkins, Docker, pytest | Repeatable CI pipeline |
| SDET-010 | Reproduce defects, stabilize flaky tests, and assess releases | Daily | All of the above | Reproducible bug reports, regression tests, release evidence |

Authentication, playlist management, song interactions, and application-data APIs are explicitly represented in Koel’s published API reference. The reference also contains older example versions, so it is a starting point to verify—not proof of your deployed contract. [api-docs.koel](https://api-docs.koel.dev/)

## What “done” means for each task

A task is not done just because a script passes once.

For this onboarding backlog, each completed task must have:

1. A written expected behavior.
2. Controlled test data.
3. Positive and negative cases.
4. Assertions about the actual outcome—not just whether a click worked.
5. Cleanup or a documented reason cleanup is unnecessary.
6. Failure evidence that does not expose secrets.
7. An independent test that can run without another test running first.
8. A pull request linking the test to its requirement or defect.
9. A documented result against a named application build.

## Where to execute which tests

Use three distinct execution modes:

| Environment | Appropriate work |
|---|---|
| Shared `qa.koel.app` | Approved, low-volume tests using your own test account and data |
| Private QA/staging | Mutating integration tests, two-user checks, controlled browser regression |
| Disposable localhost/Docker | Imports, database writes, migration checks, destructive cases, fault injection, performance experiments |

Do not infer permission to modify shared data from the fact that a site is publicly reachable. Do not run load tests, repeated invalid logins, user deletion, media deletion, or database changes against the shared site without the owner’s permission.

# Part 2 — GitHub repository and test framework

GitHub is currently disconnected in your available connectors. To create the repository through this interface, connect GitHub through Settings → Connectors, then retry.

For now, here is the repository structure you can create yourself. I have not created a remote repository.

## 2.1 Repository structure

Use a private repository named `koel-sdet`.

```text
koel-sdet/
├── README.md
├── .gitignore
├── .env.example
├── requirements.txt
├── requirements.lock.txt           # Generate after validating dependencies
├── pytest.ini
├── Jenkinsfile
│
├── docs/
│   ├── environment.md
│   ├── deployed-contract.md
│   ├── selector-map.md
│   ├── test-data.md
│   ├── release-checklist.md
│   ├── bug-template.md
│   └── tasks/
│       ├── SDET-001-discovery.md
│       ├── SDET-002-authentication.md
│       ├── SDET-003-library-search.md
│       ├── SDET-004-playback.md
│       ├── SDET-005-playlists.md
│       ├── SDET-006-interactions.md
│       ├── SDET-007-authorization.md
│       ├── SDET-008-import-integrity.md
│       ├── SDET-009-ci.md
│       └── SDET-010-triage-release.md
│
├── support/
│   ├── __init__.py
│   ├── api_client.py
│   └── media_state.py
│
├── pages/
│   ├── __init__.py
│   ├── login_page.py
│   ├── library_page.py
│   ├── player_component.py
│   └── playlist_page.py
│
├── tests/
│   ├── conftest.py
│   ├── api/
│   │   ├── test_auth.py
│   │   ├── test_playlists.py
│   │   ├── test_interactions.py
│   │   └── test_authorization.py
│   ├── ui/
│   │   ├── test_login.py
│   │   ├── test_search.py
│   │   ├── test_playback.py
│   │   └── test_playlist_journey.py
│   ├── integration/
│   │   ├── test_library_import.py
│   │   └── test_database_integrity.py
│   └── performance/
│       └── README.md
│
├── postman/
│   ├── koel.collection.json
│   └── local.environment.example.json
│
├── sql/
│   ├── inspect_schema.sql
│   └── integrity_checks.sql
│
├── testdata/
│   ├── manifest.json
│   └── media/
│       └── README.md
│
└── artifacts/
    └── .gitkeep
```

This is the target structure. The code below supplies the foundational files and executable API examples. The UI, import, and database cases must be implemented after discovering your actual DOM, schema, and deployed behavior; giving you invented selectors or table relationships would undermine the exercise.

## 2.2 Initialize the project

Commands below use a macOS/Linux shell. On Windows, use the equivalent PowerShell activation and environment-variable syntax.

```bash
mkdir koel-sdet
cd koel-sdet

git init

python3 -m venv .venv
source .venv/bin/activate

mkdir -p support pages tests/api tests/ui tests/integration
mkdir -p docs/tasks postman sql testdata/media artifacts

touch support/__init__.py
touch pages/__init__.py
touch artifacts/.gitkeep
```

Create `requirements.txt`:

```text
pytest>=8,<9
requests>=2.32,<3
selenium>=4.20,<5
python-dotenv>=1,<2
PyMySQL>=1.1,<2
```

Install and record the tested dependency set:

```bash
python -m pip install -r requirements.txt
python -m pip freeze > requirements.lock.txt
```

These ranges are a starter choice, not a claim that this exact combination has been validated here. Run the suite locally, review dependency/security compatibility, then commit your tested lock file.

Create `.gitignore`:

```gitignore
.venv/
.env
__pycache__/
.pytest_cache/
artifacts/*
!artifacts/.gitkeep
*.har
```

Create `.env.example`:

```dotenv
# Keep the default local. Use a remote target only with approval.
KOEL_BASE_URL=http://localhost:8000

KOEL_EMAIL=
KOEL_PASSWORD=

# Remain disabled until the target and account are approved.
ALLOW_MUTATIONS=0

# Set only after verifying a normal user's private-playlist policy.
PRIVATE_PLAYLISTS_VERIFIED=0
KOEL_USER_B_EMAIL=
KOEL_USER_B_PASSWORD=

# Discover these in your controlled library; never assume public song IDs.
KOEL_SONG_ID_1=
KOEL_SONG_ID_2=

# Confirm this exact status against the deployed authentication contract.
EXPECTED_UNAUTH_STATUS=401

HEADLESS=1
```

Copy it:

```bash
cp .env.example .env
```

Create `pytest.ini`:

```ini
[pytest]
testpaths = tests
addopts = -ra --strict-markers
markers =
    smoke: Small critical-path suite
    api: HTTP API tests
    ui: Browser tests
    mutating: Creates, updates, or deletes application data
    integration: Requires controlled infrastructure or database access
```

## 2.3 API client

The following examples use the routes in Koel’s published API reference: `POST /api/me`, `GET /api/me`, and the singular `/api/playlist` resource. Verify them through Task SDET-001 before adopting them for your deployment. [api-docs.koel](https://api-docs.koel.dev/)

Create `support/api_client.py`:

```python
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
```

Important design choices:

- No automatic retries of writes.
- No logging of passwords or tokens.
- Explicit network timeouts.
- Redirects do not silently turn an API error into a successful HTML login page.
- Each test receives its own session.

## 2.4 Fixtures and mutation guard

Create `tests/conftest.py`:

```python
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
```

For required CI jobs, configure credentials explicitly and review skip counts. A green job with every important test skipped is not an acceptable quality gate.

## 2.5 Executable authentication tests

Create `tests/api/test_auth.py`:

```python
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
```

These tests establish identity and access behavior. They do not yet cover invalid passwords, logout invalidation, expiry, or browser sessions; those are detailed in Part 3.

## 2.6 Executable playlist lifecycle test

Create `tests/api/test_playlists.py`:

```python
from uuid import uuid4

import pytest


pytestmark = [pytest.mark.api, pytest.mark.mutating]


def test_playlist_lifecycle(api, song_ids):
    name = f"sdet-{uuid4().hex}"
    renamed = f"{name}-renamed"
    playlist_id = None

    try:
        created = api.request(
            "POST",
            "/api/playlist",
            json={"name": name, "rules": []},
        )
        assert created.status_code == 200
        playlist_id = created.json()["id"]
        assert created.json()["name"] == name

        synced = api.request(
            "PUT",
            f"/api/playlist/{playlist_id}/sync",
            json={"songs": song_ids},
        )
        assert synced.status_code == 200

        songs = api.request(
            "GET",
            f"/api/playlist/{playlist_id}/songs",
        )
        assert songs.status_code == 200
        assert songs.json() == song_ids

        updated = api.request(
            "PUT",
            f"/api/playlist/{playlist_id}",
            json={"name": renamed},
        )
        assert updated.status_code == 200
        assert updated.json()["name"] == renamed

        listed = api.request("GET", "/api/playlist")
        assert listed.status_code == 200
        assert any(
            row["id"] == playlist_id and row["name"] == renamed
            for row in listed.json()
        )

    finally:
        if playlist_id is not None:
            deleted = api.request(
                "DELETE",
                f"/api/playlist/{playlist_id}",
            )
            assert deleted.status_code == 200, (
                f"Cleanup failed for test playlist {playlist_id}"
            )

            listed = api.request("GET", "/api/playlist")
            assert listed.status_code == 200
            assert all(
                row["id"] != playlist_id
                for row in listed.json()
            )
```

This deliberately asserts the published reference’s exact response shapes and statuses rather than accepting a broad list of success codes. If your deployed contract differs, verify and document that difference before updating the test. The reference documents playlist synchronization as replacement of the entire song list, not an append operation. [api-docs.koel](https://api-docs.koel.dev/)

The exact song-order assertion is appropriate only after confirming the deployed product’s ordering guarantee.

Run:

```bash
python -m pytest tests/api/test_auth.py -v
```

For an approved local environment, set `ALLOW_MUTATIONS=1` in `.env`, configure two valid song IDs, then run:

```bash
python -m pytest tests/api/test_playlists.py -v
```

## 2.7 Create the remote repository yourself

Create an empty private repository in GitHub, then:

```bash
git add .
git commit -m "Initialize Koel SDET framework and onboarding backlog"
git branch -M main

git remote add origin git@github.com:YOUR_ACCOUNT/koel-sdet.git
git push -u origin main
```

Do not commit `.env`, exported session data, HAR files containing credentials, or real users’ music.

# Part 3 — Execute every task from A to Z

## SDET-001 — Establish environment and discover the real contract

### Assignment

“Document the application version, permitted test scope, authentication flow, critical endpoints, test accounts, media fixtures, and stable UI locators before building regression automation.”

This is the foundation that prevents you from automating assumptions.

### A. Obtain the prerequisites

Ask the environment owner for:

- Authorization to test the shared QA site.
- A dedicated normal-user account.
- A second normal-user account.
- An administrator account for local/private staging only.
- The deployed commit or release identifier.
- Enabled edition/features.
- Allowed test windows and request volume.
- A database connection for a controlled environment, preferably read-only.
- Approved media fixtures.

Do not use an administrator account for all tests. It can hide permission defects.

### B. Inspect the live application

1. Open `https://qa.koel.app/#!/home` in your browser.
2. Open DevTools → Network.
3. Enable Preserve log.
4. Filter to Fetch/XHR.
5. Sign in with your assigned account.
6. Observe the login request.
7. Observe requests that populate the library.
8. Create a uniquely named playlist only if permitted.
9. Rename it, add a song, remove it, and delete the playlist.
10. Observe a playback request and a search interaction.

For each operation record:

```text
Operation:
HTTP method:
Path:
Request content type:
Request body:
Authentication mechanism:
Exact successful status:
Response shape:
Known negative status:
Application build:
Observed date:
```

Avoid assuming search has a server endpoint. Discover whether your deployment searches locally, remotely, or through a combination.

### C. Inspect selectors

For each critical control record:

```text
Screen:
Control purpose:
Preferred locator:
Why stable:
Observed build:
```

Prefer accessible labels or an explicit test attribute agreed with developers. If no stable locator exists, create a small application change request to add one.

Do not invent `data-testid` values and pretend the application already contains them.

### D. Create a controlled local instance

Koel’s official Docker repository provides a MySQL/MariaDB Compose configuration. Its documentation explicitly warns that instructions on `master` may not match a running version. [github](https://github.com/koel/docker)

```bash
git clone https://github.com/koel/docker.git koel-runtime
cd koel-runtime

git tag --list
```

Then:

1. Check out the tag matching your QA version, when available.
2. Inspect `docker-compose.mysql.yml`.
3. Update its database passwords.
4. Review exposed ports and volume mounts.
5. Pin the application image to an approved version or digest.
6. Bind database access to localhost if you need a desktop SQL client.
7. Start it:

```bash
docker compose -f docker-compose.mysql.yml up -d

docker compose -f docker-compose.mysql.yml ps
docker compose -f docker-compose.mysql.yml logs --tail=100
```

Use the actual port mapping in that checked-out Compose file.

Current upstream Docker instructions describe automatic initialization and an optional manual command:

```bash
docker exec --user www-data -it <koel_container> \
  php artisan koel:init --no-assets
```

They also require a separate database and describe preserving `APP_KEY` across container recreation. Follow the version-specific instructions rather than repeatedly regenerating keys. [github](https://github.com/koel/docker)

Change initial administrator credentials immediately.

### E. Decide between Docker and MAMP

For this backlog, use Docker for your primary repeatable environment.

Use MAMP only if your team intentionally supports that local setup. In that case, match the deployed PHP version, required extensions, Composer dependencies, database version, and compiled frontend assets. Koel is not a static application you can run merely by copying frontend files into a web root. Its upstream installation involves application initialization and runtime setup. [github](https://github.com/koel/koel)

### Completion evidence

Commit:

- `docs/environment.md`
- `docs/deployed-contract.md`
- `docs/selector-map.md`

Do not commit live credentials or unredacted network captures.

***

## SDET-002 — Authentication and session regression

### Assignment

“Protect the sign-in and session lifecycle through API tests and a small number of browser journeys.”

### A. Write the case matrix

| Case | Expected outcome |
|---|---|
| Valid credentials | Successful login and correct user identity |
| Wrong password | Contract-specific rejection; no usable token |
| Missing email/password | Validation response; no server error |
| Malformed email | Contract-specific validation response |
| No authentication | Protected data rejected |
| Invalid token | Protected data rejected |
| Logout | Browser session cleared and server behavior matches policy |
| Expired session | Clear recovery path; no exposure of protected data |
| Direct navigation to protected route | Login or documented access response |

Agree on exact statuses and error behavior after discovery.

Do not assume a token’s documented lifetime is the deployed lifetime. The published reference describes a token-based authentication flow, but your build and configuration must determine the assertions. [api-docs.koel](https://api-docs.koel.dev/)

### B. Reproduce in Postman first

Create a collection with:

```text
Authentication/
  Login
  Current profile
  Anonymous profile
  Invalid login
  Logout
```

Use local environment variables:

```text
base_url
email
password
token
```

Login request:

```http
POST {{base_url}}/api/me
Content-Type: application/json
Accept: application/json
```

```json
{
  "email": "{{email}}",
  "password": "{{password}}"
}
```

Post-response script:

```javascript
pm.test("Login succeeds", function () {
    pm.response.to.have.status(200);
});

const body = pm.response.json();

pm.test("Token exists", function () {
    pm.expect(body.token).to.be.a("string").and.not.empty;
});

if (pm.response.code === 200 && typeof body.token === "string") {
    pm.environment.set("token", body.token);
}
```

Set protected requests to Bearer Token `{{token}}`.

Keep passwords and tokens in local secret values. Export only sanitized example environments.

### C. Automate at API level

Use the starter authentication tests, then add separate tests for validation, invalid credentials, and logout.

For logout:

1. Create a fresh session specifically for that test.
2. Verify a protected request works.
3. Log out.
4. Reuse the original token.
5. Compare the response with the agreed revocation policy.
6. Independently verify browser-side session clearing.

Do not conflate “local storage was cleared” with “the server revoked the token.”

### D. Implement one browser login journey

Use actual selectors discovered in SDET-001:

```python
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class LoginPage:
    def __init__(self, driver, email_locator, password_locator, submit_locator):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)
        self.email_locator = email_locator
        self.password_locator = password_locator
        self.submit_locator = submit_locator

    def login(self, email, password):
        email_input = self.wait.until(
            EC.visibility_of_element_located(self.email_locator)
        )
        email_input.clear()
        email_input.send_keys(email)

        password_input = self.wait.until(
            EC.visibility_of_element_located(self.password_locator)
        )
        password_input.clear()
        password_input.send_keys(password)

        self.wait.until(
            EC.element_to_be_clickable(self.submit_locator)
        ).click()
```

After submission, wait for an authenticated landmark and verify identity where available. A URL change alone is insufficient evidence.

### E. Investigate failures by layer

- API login fails: inspect credentials, backend logs, configuration, and response.
- API login succeeds but browser fails: inspect frontend errors, cookies/storage, and routing.
- Works locally but not in Jenkins: compare browser version, network reachability, environment variables, and application build.

### Done when

The suite proves successful identity, rejection of unauthorized requests, and an agreed session lifecycle—not just successful form submission.

***

## SDET-003 — Library browsing and search

### Assignment

“Make music discovery deterministic and verify the UI displays the expected library.”

### A. Prepare a fixture manifest

Use media you own or are licensed to use.

Create `testdata/manifest.json`:

```json
{
  "tracks": [
    {
      "fixture": "track-a",
      "title": "SDET Sunrise",
      "artist": "QA Ensemble",
      "album": "Regression Sessions"
    },
    {
      "fixture": "track-b",
      "title": "SDET Midnight",
      "artist": "QA Ensemble",
      "album": "Regression Sessions"
    }
  ]
}
```

These are proposed fixture metadata values, not claims about songs currently on the shared QA site.

### B. Import into your controlled library

Follow the deployed version’s import workflow. Record the resulting IDs in local configuration.

Do not hardcode IDs copied from a public example.

### C. Verify library presentation

Check:

1. Known track title.
2. Artist and album association.
3. Displayed duration within agreed formatting rules.
4. Album-art fallback when artwork is absent.
5. Navigation between song, artist, and album screens.
6. Sorting according to the product’s actual rules.

### D. Verify search

Cover:

- Exact title.
- Partial title.
- Artist.
- Album.
- No-match query.
- Clearing the query.
- Case and whitespace handling, according to the agreed contract.
- Unicode and punctuation fixtures.

For each search:

1. Navigate to the actual search control.
2. Clear existing input.
3. Enter the query.
4. Wait for a meaningful result condition.
5. Assert expected track identity.
6. Assert unrelated fixture results are absent where the search contract requires it.

Avoid `time.sleep(5)`. Wait for the expected result or explicit empty state.

### E. Handle virtualized lists

If the UI renders only visible rows:

- Do not treat DOM row count as total library size.
- Use filtering or controlled scrolling to reach the intended item.
- Re-find elements after the list updates.
- Verify underlying result identities rather than assuming stable row positions.

### Done when

Search returns the expected controlled results, clearing search restores the expected view, and the test remains stable regardless of unrelated library content.

***

## SDET-004 — Playback, pause, seek, and queue

### Assignment

“Prove that music actually progresses through the media pipeline and player controls affect the intended track.”

A successful Play-button click is not a playback test.

### A. Start with a known playable fixture

Choose a controlled track long enough to test seeking. Confirm it plays manually in the same browser used by automation.

### B. Record the browser media state

If your deployed player uses an accessible HTML `<audio>` element, create `support/media_state.py`:

```python
def read_audio_state(driver):
    return driver.execute_script("""
        const audio = document.querySelector('audio');
        if (!audio) return null;

        return {
            paused: audio.paused,
            currentTime: audio.currentTime,
            duration: Number.isFinite(audio.duration)
                ? audio.duration
                : null,
            readyState: audio.readyState,
            ended: audio.ended,
            errorCode: audio.error ? audio.error.code : null
        };
    """)
```

First confirm that this selects the active player. If the application uses a different playback abstraction or multiple audio elements, adapt it based on observation.

Do not record full media URLs if they contain tokens.

### C. Test playback progression

1. Sign in.
2. Locate the known track.
3. Activate its real UI Play control.
4. Wait for the player title to match the fixture.
5. Wait for `paused == false`.
6. Wait for a usable `readyState`.
7. Capture `currentTime`.
8. Wait until `currentTime` increases.
9. Assert no media error.

Example progression assertion:

```python
from selenium.webdriver.support.ui import WebDriverWait

from support.media_state import read_audio_state


wait = WebDriverWait(driver, 20)

wait.until(
    lambda d: (
        (state := read_audio_state(d)) is not None
        and not state["paused"]
        and state["readyState"] >= 2
    )
)

initial = read_audio_state(driver)["currentTime"]

wait.until(
    lambda d: read_audio_state(d)["currentTime"] > initial + 0.5
)

assert read_audio_state(driver)["errorCode"] is None
```

### D. Test pause and resume

1. Click the actual Pause control.
2. Wait for `paused == true`.
3. Record playback time.
4. Observe a short interval.
5. Verify time remains within a small agreed tolerance.
6. Click Resume.
7. Verify time advances again.

### E. Test seeking

1. Use the actual UI slider.
2. Seek to a safe point within the fixture.
3. Verify `currentTime` moves within an agreed tolerance.
4. Verify playback resumes or remains paused according to the expected interaction.

Setting `audio.currentTime` directly can help diagnose media behavior, but it does not test whether the seek control works.

### F. Test queue behavior

Use two known tracks:

1. Add them to the queue.
2. Verify order.
3. Play the first.
4. Click Next.
5. Verify the second track’s identity.
6. Verify playback time advances for the second track.
7. Check Previous, Repeat, and Shuffle only against their specified behavior.

### G. Separate streaming failures from UI failures

Inspect:

- HTTP status and redirect chain.
- Content type.
- Media decoding errors.
- Authentication on media requests.
- Storage accessibility.
- Transcoding configuration when applicable.

Koel’s API documentation describes direct streaming and optional transcoding, but the exact media path and authorization mechanism must be discovered on your build. [api-docs.koel](https://api-docs.koel.dev/)

Do not assume every successful stream returns `206`; range behavior depends on the actual request and supported serving path.

### Done when

Your test proves track identity, time progression, pause/resume behavior, and queue transitions. It should not claim to prove audible speaker output or subjective audio quality.

***

## SDET-005 — Playlist lifecycle and persistence

### Assignment

“Verify playlist creation, editing, song membership, ordering, deletion, and persistence.”

### A. Start at the API layer

Run the lifecycle example in Part 2.

It creates a unique playlist, assigns known songs, verifies membership, renames it, and cleans up.

### B. Expand the cases

Add:

- Empty playlist.
- Blank-name validation.
- Unicode playlist name.
- Rename persistence.
- Removal of one song.
- Clearing all songs.
- Duplicate-song handling according to the contract.
- Invalid song ID.
- Reorder behavior where supported.

Do not assume duplicate names or duplicate songs are forbidden. Establish the intended behavior first.

### C. Test replacement semantics carefully

The published playlist synchronization endpoint replaces the entire contents. [api-docs.koel](https://api-docs.koel.dev/)

Therefore:

```json
{"songs": ["A", "B"]}
```

followed by:

```json
{"songs": ["B"]}
```

should leave only `B` under that contract.

This is a valuable regression because an append/replace misunderstanding can cause accidental data loss.

### D. Add one end-to-end browser journey

1. Sign in.
2. Create `sdet-<unique-id>`.
3. Verify it appears.
4. Add the controlled track through the UI.
5. Verify its identity inside the playlist.
6. Refresh.
7. Verify the song remains.
8. Rename the playlist.
9. Refresh and verify the new name.
10. Delete it.
11. Verify it disappears.
12. Perform API cleanup in teardown if the UI journey failed halfway.

Use API setup for most UI cases. Keep a small number of genuine UI-creation journeys to test the creation controls themselves.

### E. Handle leftovers

Use an ownership prefix and unique run ID. Any cleanup utility must:

- Default to dry-run.
- Restrict itself to the designated test user.
- List exact candidates before deletion.
- Avoid broad deletion of every playlist beginning with a common word.

### Done when

The browser, API, and persisted state agree, and failed tests do not routinely leave data behind.

***

## SDET-006 — Favorites, play counts, and persistence

### Assignment

“Verify that personal song interactions persist correctly and remain associated with the right user.”

Koel’s reference includes song-like interactions and a play-count increment operation. Its documented like endpoint toggles state, so blindly repeating the request is not an idempotent action. [api-docs.koel](https://api-docs.koel.dev/)

### A. Discover the actual behavior

For one fixture track:

1. Read the initial interaction state.
2. Like it in the UI.
3. Observe the request and response.
4. Refresh.
5. Verify the liked state remains.
6. Unlike it.
7. Refresh and verify removal.

Record whether the deployed operation toggles state or sets an explicit state.

### B. Write a restore-safe test

The test should:

1. Capture the initial state.
2. Apply the intended change once.
3. Read the resulting state independently.
4. Refresh/re-authenticate where appropriate.
5. Verify persistence.
6. Restore the initial state in teardown.

A retry of a toggle operation can undo the desired action. Do not wrap it in generic write retries.

### C. Validate play counts

First establish the counting rule:

- At playback start?
- After a threshold?
- On completion?
- Per explicit API event?

Then:

1. Capture the baseline.
2. Trigger one qualifying event.
3. Wait for the relevant asynchronous processing, if any.
4. Verify the expected increment.
5. Verify pause/resume does not add an unintended increment.
6. Verify the update belongs to the correct user.

Do not invent a counting threshold.

### D. Use database verification selectively

In a controlled environment, use DBeaver or MySQL Workbench:

```sql
SHOW TABLES;
```

Then inspect actual candidate tables:

```sql
SHOW CREATE TABLE actual_table_name;
DESCRIBE actual_table_name;
```

Build parameterized queries using discovered columns.

For example, if your deployment has the corresponding relationship:

```python
cursor.execute(
    """
    SELECT liked, play_count
    FROM interactions
    WHERE user_id = %s AND song_id = %s
    """,
    (user_id, song_id),
)
```

Treat that SQL as conditional on schema discovery, not a verified schema for `qa.koel.app`.

### Done when

UI state, API state, and targeted persistence checks agree. Database access should support diagnosis and integration testing, not replace user-facing assertions.

***

## SDET-007 — Authorization and user-data isolation

### Assignment

“Verify that User B cannot read or modify User A’s private data and that normal users cannot perform administrator-only operations.”

Run this only with approved accounts and controlled objects.

### A. Establish the policy first

Write a matrix:

| Resource | Owner | Other normal user | Administrator |
|---|---|---|---|
| Private playlist | Allowed | Denied | Per product policy |
| Favorite state | Own state | No access to another user’s private state | Per product policy |
| User-management action | Denied | Denied | Allowed where supported |
| Shared/collaborative playlist | Per explicit sharing rules | Per explicit sharing rules | Per product policy |

Do not assume the same rules apply to private and shared playlists or across editions. Upstream Koel distinguishes additional multi-user and collaboration features in its premium offering. [github](https://github.com/koel/koel)

### B. Execute a two-user test

1. Authenticate as User A.
2. Create a unique private playlist.
3. Verify A can read it.
4. Authenticate independently as User B.
5. Attempt to read the playlist’s songs.
6. Assert the agreed denial status.
7. Attempt to rename it.
8. Assert denial.
9. Authenticate as A and verify its name and contents are unchanged.
10. Clean up as A.

The denial may intentionally be `403` or `404`; agree on the exact behavior rather than allowing both casually.

### C. Test write authorization, not just visibility

Hiding a menu item does not prove the backend enforces permission.

For each approved administrator-only operation:

1. Identify the actual route.
2. Use a normal-user token.
3. Make the otherwise valid request.
4. Assert rejection.
5. Verify no side effect occurred.

Perform potentially destructive attempts only against disposable fixtures.

### D. Test anonymous access separately

A valid User B token tests authorization. No token tests authentication. They are different risks and need separate assertions.

### Done when

Forbidden requests fail and the protected resource remains unchanged.

***

## SDET-008 — Media import and database integrity

### Assignment

“Validate that a controlled music library imports correctly and repeated scans do not create unintended duplicates or corrupt metadata.”

The official Docker documentation describes mounting music at `/music` and triggering a manual scan with `php artisan koel:sync`. Follow the documentation for your checked-out version. [github](https://github.com/koel/docker)

### A. Build a small fixture library

Include:

- A valid supported audio file.
- Another track from the same artist/album.
- A Unicode filename and Unicode tags.
- Missing optional tags.
- Missing artwork.
- A deliberately corrupt file in your disposable environment.
- A duplicate fixture handled according to the defined duplicate policy.

Maintain file hashes and expected metadata in your manifest.

### B. Capture a baseline

Before importing, record:

- Fixture files present.
- Application version.
- Relevant song/artist/album state.
- Current import configuration.

Avoid relying on global library counts if other people or background jobs can change them.

### C. Run the import

```bash
docker exec --user www-data <koel_container> \
  php artisan koel:sync
```

Capture:

- Exit status.
- Start/end time.
- Sanitized output.
- Container/application logs.

### D. Verify the result

For each fixture:

1. Locate it through the application.
2. Verify metadata.
3. Verify artist/album associations.
4. Verify duration.
5. Verify playback.
6. Verify corrupt input produces an understandable failure without preventing valid imports.

### E. Run the scan again

Compare against the first result:

- Same intended fixture population.
- Stable identity where the product guarantees it.
- No unintended duplicates.
- No unexplained metadata changes.
- No duplicate relationship rows.

Idempotency must be asserted against the import contract, not guessed solely from total row counts.

### F. Check schema relationships

After discovering actual tables and foreign keys, add checks for:

- Songs referencing missing albums/artists.
- Playlist memberships referencing missing songs.
- Duplicate rows where uniqueness is intended.
- Invalid metadata values under the application’s rules.

Do not delete rows directly to “fix” the test. Reset a disposable environment or use an approved fixture mechanism.

### G. Optional migration validation

For a release that changes schema:

1. Restore a sanitized fixture snapshot into disposable infrastructure.
2. Run the application’s version-specific migration procedure.
3. Verify critical data.
4. Run API and browser smoke.
5. Validate the documented restore strategy.

Do not assume reversing a migration restores lost data.

### Done when

A clean import, repeated import, and malformed-input scenario produce the documented outcomes with no unintended integrity damage.

***

## SDET-009 — Jenkins quality gates and failure reporting

### Assignment

“Make the test suite run reproducibly on each relevant change and publish enough evidence to diagnose failures.”

### A. Begin with a small trusted gate

Initial pipeline:

1. Checkout.
2. Install locked dependencies.
3. Validate configuration.
4. Run authentication smoke.
5. Publish JUnit.
6. Preserve sanitized evidence.

Then add controlled playlist tests and browser smoke.

Do not make an unstable, hour-long browser suite your first merge gate.

### B. Configure Jenkins credentials

Create a username/password credential:

```text
ID: koel-qa-user
Username: dedicated test email
Password: test account password
```

Keep credentials out of source control and command-line arguments.

### C. Starter `Jenkinsfile`

This pipeline requires a Linux agent labeled `python`, with Python and network access to an approved target. Its default URL is only useful if Koel actually runs on that agent.

```groovy
pipeline {
    agent { label 'python' }

    options {
        timestamps()
        timeout(time: 15, unit: 'MINUTES')
        disableConcurrentBuilds()
    }

    parameters {
        string(
            name: 'BASE_URL',
            defaultValue: 'http://localhost:8000',
            description: 'Approved Koel test target'
        )
    }

    environment {
        KOEL_BASE_URL = "${params.BASE_URL}"
        ALLOW_MUTATIONS = '0'
        HEADLESS = '1'
        EXPECTED_UNAUTH_STATUS = '401'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install \
                      -r requirements.lock.txt
                    mkdir -p artifacts
                '''
            }
        }

        stage('API smoke') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'koel-qa-user',
                        usernameVariable: 'KOEL_EMAIL',
                        passwordVariable: 'KOEL_PASSWORD'
                    )
                ]) {
                    sh '''
                        .venv/bin/python -m pytest \
                          tests/api/test_auth.py \
                          -m smoke \
                          --junitxml=artifacts/api-smoke.xml
                    '''
                }
            }
        }
    }

    post {
        always {
            junit(
                testResults: 'artifacts/*.xml',
                allowEmptyResults: false
            )
        }
    }
}
```

Restrict who can change `BASE_URL`, or enforce an approved-host allowlist. Otherwise a parameterized job could send test credentials to an unintended server.

### D. Add browser execution deliberately

Choose one model:

- Browser installed on the agent.
- Remote Selenium service/container.

For a remote browser, `localhost` means the browser container itself, not the application container or your laptop. Put the services on an appropriate network and use a hostname reachable from the browser.

Record:

- Browser version.
- Driver/server version.
- Viewport.
- Headless setting.
- Application build.
- Test commit.

### E. Add artifacts safely

Useful evidence:

- JUnit report.
- Sanitized screenshot.
- Browser console errors.
- Selected sanitized request metadata.
- Application logs from the controlled test environment.
- Test-data IDs.

Do not automatically archive raw HTML, storage dumps, headers, or network captures without a redaction review.

### F. Define gates

Suggested starting policy:

| Suite | Trigger | Gate |
|---|---|---|
| API smoke | Relevant change / deployment | Required |
| Critical browser smoke | Relevant change / deployment | Required once stable |
| Mutating API regression | Dedicated staging run | Required for release |
| Broader browser regression | Nightly | Investigate failures |
| Import/integrity | Relevant backend/media changes | Required for affected releases |
| Performance | Approved isolated run | Compare with agreed budget |

These are proposed team policies, not existing Koel rules.

### Done when

A failed critical assertion fails the job, missing reports fail the job, credentials remain protected, and a teammate can reproduce the failure from its evidence.

***

## SDET-010 — Defect triage, flaky-test investigation, and release assessment

### Assignment

“Turn failures into actionable information and prevent fixed defects from returning.”

This work continues every day; it is not a one-time framework task.

### A. Triage each failure

Classify it as:

1. Product defect.
2. Test defect.
3. Environment failure.
4. Test-data contamination.
5. Requirement ambiguity.
6. External dependency failure.

Do not classify a test as flaky merely because it passes on a rerun.

### B. Reproduce systematically

1. Record application build and test commit.
2. Capture exact test-data IDs.
3. Reproduce using the smallest API request or UI journey.
4. Compare API behavior with browser behavior.
5. Inspect backend logs in the controlled environment.
6. Check database state where relevant.
7. Identify whether another run modified the same data.
8. Compare browser and environment versions.
9. Report the smallest reliable reproduction.

### C. Write a useful bug report

Create `docs/bug-template.md`:

```text
Title:
Environment:
Application build:
Test commit:
Browser/runtime:
Account role:
Fixture IDs:
Preconditions:

Steps:
1.
2.
3.

Expected result:
Actual result:

Reproduction frequency:
User impact:
Suggested severity:
Sanitized evidence:
Related requirement:
Regression test:
Cleanup required:
```

Example title:

```text
Playlist song order changes after refresh following reorder
```

That is an example defect format, not a claim that the live application has that bug.

### D. Fix flaky tests at the cause

| Symptom | Investigate |
|---|---|
| Element not found | Wrong locator, wrong page, delayed rendering |
| Stale element | Re-rendered component or virtualized list |
| Playback timeout | Media readiness, codec, authentication, inaccessible fixture |
| Passes alone, fails in suite | Shared state, order dependence, resource conflict |
| Passes locally, fails in CI | Network, browser version, viewport, environment |
| Intermittent wrong favorites | Shared account, toggle retries, cleanup error |
| Unexpected playlist contents | Whole-list replacement, concurrent writer |

Use retries only as an explicitly tracked diagnostic or temporary mitigation. Preserve the original failure and create a remediation item.

### E. Turn confirmed defects into regression tests

For each fixed defect:

1. Add the smallest reliable reproducer.
2. Demonstrate failure against the affected build when feasible.
3. Demonstrate success against the fixed build.
4. Link the test and defect.
5. Add browser coverage only where the UI is part of the defect.
6. Retain a lower-layer test where it provides faster, clearer protection.

### F. Produce a release assessment

Report:

```text
Application build:
Environment:
Test commit:
Suites executed:
Passed / failed / skipped:
Critical journeys covered:
Open release-blocking defects:
Environment limitations:
Untested or unsupported features:
Recommendation and rationale:
```

Do not report “all tests passed” without counts, scope, and skipped-test information.

# Your first ten working days

This is the order I would assign the work so you produce useful evidence quickly rather than spending two weeks only building framework abstractions.

| Day | Assignment | Concrete output |
|---|---|---|
| 1 | SDET-001: access, permissions, exploratory walkthrough | Environment inventory and approved testing scope |
| 2 | Capture API contract and create Postman authentication folder | Sanitized collection and deployed-contract document |
| 3 | Implement authentication API smoke | First passing pytest tests and negative-access check |
| 4 | Create controlled media fixtures and search cases | Fixture manifest and initial search automation |
| 5 | Implement playlist lifecycle | Isolated mutating API test with cleanup |
| 6 | Implement one browser login and playlist journey | Page objects using verified selectors |
| 7 | Implement playback progression and pause/resume | Actual media-state assertions |
| 8 | Add favorites and two-user authorization checks | Persistence and isolation evidence |
| 9 | Run controlled import/integrity checks and connect Jenkins | Import report and automated smoke job |
| 10 | Run a release-style assessment and review failure quality | Test report, defect reports, prioritized next backlog |

## How your tools fit together

- Python: test orchestration, API checks, data setup, database assertions.
- Selenium: actual browser journeys and player-control behavior.
- Postman: contract discovery and request-level debugging.
- Jenkins: repeatable execution and release evidence.
- DBeaver or MySQL Workbench: schema inspection and targeted persistence investigation; choose one as your primary client.
- Docker: reproducible application/database infrastructure.
- MAMP: optional alternative local runtime, not required alongside Docker.
- VS Code: implementation, debugging, and source control.
- Cursor: assistance generating or refactoring code after you supply verified contracts and selectors. Review its output; never treat generated endpoints, locators, or expected results as evidence.

The central expectation is this: your job is not to create the largest number of Selenium scripts. Your job is to establish trustworthy evidence that the application’s critical behaviors work, detect regressions quickly, and make failures easy for the team to understand.
