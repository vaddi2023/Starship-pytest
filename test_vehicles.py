import pytest
import requests

@pytest.mark.api
@pytest.mark.offline
@pytest.mark.parametrize(
    "vehicle_id,expected_name",
    [
        (4, "Sand Crawler"),
        (6, "T-16 skyhopper"),
    ],
)
def test_get_vehicle_mocked(requests_mock, base_url, vehicle_id, expected_name):
    url = f"{base_url}/vehicles/{vehicle_id}"
    requests_mock.get(url, status_code=200, json={"name": expected_name})
    resp = requests.get(url)
    assert resp.status_code == 200
    assert resp.json()["name"] == expected_name


@pytest.mark.negative
@pytest.mark.offline
def test_vehicle_unauthorized_401_mocked(requests_mock, base_url):
    url = f"{base_url}/vehicles/7"
    requests_mock.get(url, status_code=401, json={"detail": "Unauthorized"})
    resp = requests.get(url)
    assert resp.status_code == 401
    assert resp.json()["detail"] == "Unauthorized"


@pytest.mark.api
@pytest.mark.offline
@pytest.mark.parametrize(
    "query,first_expected",
    [
        ("Sand", "Sand Crawler"),
        ("sky", "T-16 skyhopper"),
    ],
)
def test_vehicles_search_filter_mocked(requests_mock, base_url, query, first_expected):
    url = f"{base_url}/vehicles?search={query}"
    payload = {"count": 1, "results": [{"name": first_expected}]}
    requests_mock.get(url, status_code=200, json=payload)
    resp = requests.get(url)
    assert resp.status_code == 200
    assert resp.json()["results"][0]["name"] == first_expected
