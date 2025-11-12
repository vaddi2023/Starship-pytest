import pytest
import requests

@pytest.mark.api
@pytest.mark.offline
@pytest.mark.parametrize(
    "person_id,expected_name",
    [
        (1, "Luke Skywalker"),
        (2, "C-3PO"),
        (3, "R2-D2"),
    ],
)
def test_get_people_mocked(requests_mock, base_url, person_id, expected_name):
    url = f"{base_url}/people/{person_id}"
    requests_mock.get(url, status_code=200, json={"name": expected_name})
    resp = requests.get(url)
    assert resp.status_code == 200
    assert resp.json()["name"] == expected_name


@pytest.mark.negative
@pytest.mark.offline
@pytest.mark.parametrize("person_id", [0, 9999, -1])
def test_get_people_invalid_ids_mocked(requests_mock, base_url, person_id):
    url = f"{base_url}/people/{person_id}"
    requests_mock.get(url, status_code=404, json={"detail": "Not found"})
    resp = requests.get(url)
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Not found"


@pytest.mark.api
@pytest.mark.offline
@pytest.mark.parametrize(
    "query,first_expected",
    [
        ("Luke", "Luke Skywalker"),
        ("R2", "R2-D2"),
    ],
)
def test_people_search_filter_mocked(requests_mock, base_url, query, first_expected):
    # simulate /people?search=<query>
    url = f"{base_url}/people?search={query}"
    payload = {"count": 1, "results": [{"name": first_expected}]}
    requests_mock.get(url, status_code=200, json=payload)

    resp = requests.get(url)
    assert resp.status_code == 200
    data = resp.json()
    assert data["count"] >= 1
    assert data["results"][0]["name"] == first_expected
