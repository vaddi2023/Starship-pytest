import pytest
import requests

@pytest.mark.api
def test_get_planet_live(base_url):
    resp = requests.get(f"{base_url}/planets/1", timeout=5)
    assert resp.status_code in (200, 404)
    if resp.status_code == 200:
        data = resp.json()
        assert "name" in data

@pytest.mark.api
@pytest.mark.offline
def test_get_planet_mocked(requests_mock, base_url, sample_planet_data):
    url = f"{base_url}/planets/1"
    requests_mock.get(url, json=sample_planet_data, status_code=200)
    resp = requests.get(url)
    assert resp.status_code == 200
    assert resp.json()["name"] == "Tatooine"

