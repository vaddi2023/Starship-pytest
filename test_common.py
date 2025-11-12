import pytest
import requests
from requests.exceptions import Timeout, ConnectionError

from swapi_client import SwapiClient

# -------------------------
# Parametrized "happy path" across endpoints
# -------------------------
@pytest.mark.api
@pytest.mark.parametrize(
    "endpoint,key",
    [
        ("people/1", "name"),
        ("planets/1", "name"),
        ("starships/9", "name"),
    ],
)
def test_valid_response_live(endpoint, key, base_url):
    """
    Live call (internet required). Kept minimal.
    For full offline reliability, see mocked tests below.
    """
    resp = requests.get(f"{base_url}/{endpoint}", timeout=5)
    assert resp.status_code == 200
    assert key in resp.json()

# -------------------------
# Negative (invalid id)
# -------------------------
@pytest.mark.negative
@pytest.mark.parametrize(
    "endpoint",
    ["people/99999", "planets/99999", "starships/99999"],
)
def test_invalid_id_live(endpoint, base_url):
    resp = requests.get(f"{base_url}/{endpoint}", timeout=5)
    # Many public APIs return 404 or 200 with {"detail":"Not found"}
    # We accept either but assert clearly.
    assert resp.status_code in (200, 404)

# -------------------------
# OFFLINE: Mocked tests using requests-mock
# -------------------------
@pytest.mark.api
@pytest.mark.offline
def test_mocked_valid_response_people(requests_mock, base_url, sample_people_data):
    url = f"{base_url}/people/1"
    requests_mock.get(url, json=sample_people_data, status_code=200)

    resp = requests.get(url)
    assert resp.status_code == 200
    assert resp.json()["name"] == "Luke Skywalker"

@pytest.mark.negative
@pytest.mark.offline
def test_mocked_404_not_found(requests_mock, base_url):
    url = f"{base_url}/people/99999"
    requests_mock.get(url, status_code=404, json={"detail": "Not found"})

    resp = requests.get(url)
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Not found"

# -------------------------
# Timeout + Retry logic (offline)
# -------------------------
@pytest.mark.api
@pytest.mark.offline
def test_retry_on_timeout_with_client(requests_mock, base_url):
    """
    First 2 attempts -> Timeout, 3rd attempt -> 200
    """
    client = SwapiClient(base_url=base_url)

    url = f"{base_url}/planets/1"

    # Configure side effects across calls
    requests_mock.get(url, [
        {"exc": Timeout()},
        {"exc": Timeout()},
        {"json": {"name": "Tatooine"}, "status_code": 200}
    ])

    resp = client.get_with_retry("planets/1", retries=3, backoff=0.01, timeout=0.01)
    assert resp.status_code == 200
    assert resp.json()["name"] == "Tatooine"

@pytest.mark.negative
@pytest.mark.offline
def test_retry_exhaustion_on_timeout(requests_mock, base_url):
    client = SwapiClient(base_url=base_url)
    url = f"{base_url}/people/1"

    # Always timeout
    requests_mock.get(url, exc=Timeout())

    with pytest.raises(Timeout):
        client.get_with_retry("people/1", retries=2, backoff=0.01, timeout=0.01)

@pytest.mark.api
@pytest.mark.offline
def test_retry_on_5xx_then_success(requests_mock, base_url):
    client = SwapiClient(base_url=base_url)
    url = f"{base_url}/starships/9"

    requests_mock.get(url, [
        {"status_code": 503, "json": {"detail": "service unavailable"}},
        {"status_code": 500, "json": {"detail": "server error"}},
        {"status_code": 200, "json": {"name": "Death Star"}}
    ])

    resp = client.get_with_retry("starships/9", retries=3, backoff=0.01)
    assert resp.status_code == 200
    assert resp.json()["name"] == "Death Star"

# -------------------------
# Unauthorized (401) mock
# -------------------------
@pytest.mark.negative
@pytest.mark.offline
def test_unauthorized_401_mock(requests_mock, base_url):
    url = f"{base_url}/people/2"
    requests_mock.get(url, status_code=401, json={"detail": "Unauthorized"})
    resp = requests.get(url)
    assert resp.status_code == 401
    assert resp.json()["detail"] == "Unauthorized"
