import pytest
import requests

@pytest.mark.api
@pytest.mark.offline
def test_starships_pagination_page_1(requests_mock, base_url):
    url = f"{base_url}/starships?page=1"
    payload = {
        "count": 3,
        "next": f"{base_url}/starships?page=2",
        "previous": None,
        "results": [{"name": "Death Star"}],
    }
    requests_mock.get(url, status_code=200, json=payload)

    resp = requests.get(url)
    assert resp.status_code == 200
    body = resp.json()
    assert body["next"].endswith("page=2")
    assert body["results"][0]["name"] == "Death Star"


@pytest.mark.api
@pytest.mark.offline
def test_starships_pagination_page_2(requests_mock, base_url):
    url = f"{base_url}/starships?page=2"
    payload = {
        "count": 3,
        "next": None,
        "previous": f"{base_url}/starships?page=1",
        "results": [{"name": "Millennium Falcon"}],
    }
    requests_mock.get(url, status_code=200, json=payload)

    resp = requests.get(url)
    assert resp.status_code == 200
    body = resp.json()
    assert body["previous"].endswith("page=1")
    assert body["results"][0]["name"] == "Millennium Falcon"


@pytest.mark.negative
@pytest.mark.offline
def test_invalid_query_param_returns_400(requests_mock, base_url):
    url = f"{base_url}/starships?search="
    requests_mock.get(url, status_code=400, json={"detail": "Invalid query"})
    resp = requests.get(url)
    assert resp.status_code == 400
    assert resp.json()["detail"] == "Invalid query"
