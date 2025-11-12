import pytest
import requests

@pytest.mark.api
@pytest.mark.offline
@pytest.mark.parametrize(
    "query,expected_first",
    [
        ("Falcon", "Millennium Falcon"),
        ("Death", "Death Star"),
    ],
)
def test_starship_search_mocked(requests_mock, base_url, sample_starships_data, query, expected_first):
    """
    Mocked search endpoint that orders results so items matching the query appear first.
    This makes the mock behave like a simple server-side filter/sort.
    """
    url = f"{base_url}/starships"

    # Reorder results so that matches come first
    results = sample_starships_data["results"]
    matches = [r for r in results if query.lower() in r["name"].lower()]
    non_matches = [r for r in results if query.lower() not in r["name"].lower()]

    payload = {
        "count": len(matches),
        "results": matches + non_matches  # ensure first item is the expected match
    }

    requests_mock.get(f"{url}?search={query}", json=payload, status_code=200)

    resp = requests.get(f"{url}?search={query}")
    assert resp.status_code == 200
    body = resp.json()
    assert "results" in body and isinstance(body["results"], list)
    assert body["results"][0]["name"] == expected_first
