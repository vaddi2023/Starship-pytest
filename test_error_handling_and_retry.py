import pytest
import requests
from requests.exceptions import Timeout, ConnectionError
from swapi_client import SwapiClient

@pytest.mark.api
@pytest.mark.offline
def test_retry_on_connection_error_then_success(requests_mock, base_url):
    client = SwapiClient(base_url=base_url)
    url = f"{base_url}/people/1"

    # First call -> ConnectionError, second -> success
    requests_mock.get(url, [
        {"exc": ConnectionError("conn reset")},
        {"status_code": 200, "json": {"name": "Luke Skywalker"}}
    ])

    resp = client.get_with_retry("people/1", retries=2, backoff=0.01, timeout=0.05)
    assert resp.status_code == 200
    assert resp.json()["name"] == "Luke Skywalker"


@pytest.mark.negative
@pytest.mark.offline
def test_retry_stops_on_4xx_without_looping(requests_mock, base_url):
    """
    4xx client errors should not be retried (they're not transient).
    Our client returns the 4xx on first hit.
    """
    client = SwapiClient(base_url=base_url)
    url = f"{base_url}/people/9999"
    requests_mock.get(url, status_code=404, json={"detail": "Not found"})

    resp = client.get_with_retry("people/9999", retries=3, backoff=0.01, timeout=0.05)
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Not found"


@pytest.mark.api
@pytest.mark.offline
def test_logging_capture_with_caplog(requests_mock, base_url, caplog):
    """
    Demonstrates logging capture; you can assert messages are emitted during the test.
    """
    url = f"{base_url}/planets/1"
    requests_mock.get(url, status_code=200, json={"name": "Tatooine"})

    import logging
    logger = logging.getLogger("pytest-starwars")
    logger.info("Fetching planet details for id=1")

    resp = requests.get(url)
    logger.info("Received status=%s", resp.status_code)

    # Assert log entries recorded
    msgs = " ".join([r.message for r in caplog.records])
    assert "Fetching planet details for id=1" in msgs
    assert "Received status=200" in msgs
