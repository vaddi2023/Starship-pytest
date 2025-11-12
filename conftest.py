import logging
import pytest
import requests

# ---------- Logging ----------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("pytest-starwars")

# ---------- Constants ----------
BASE_URL = "https://swapi.info/api"

# ---------- Fixtures ----------
@pytest.fixture(scope="session")
def base_url():
    """Base URL for the Star Wars API."""
    return BASE_URL

@pytest.fixture(scope="session")
def http_session():
    """Shared requests Session (can be extended for headers/auth)."""
    sess = requests.Session()
    yield sess
    sess.close()

@pytest.fixture
def api_client(base_url, http_session):
    """
    Simple client for LIVE calls (not used in offline mocked tests).
    Prefer swapi_client.get_with_retry for retry behavior.
    """
    def _get(endpoint: str, **kwargs):
        url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        return http_session.get(url, timeout=kwargs.pop("timeout", 5), **kwargs)
    return _get

@pytest.fixture(scope="session")
def sample_starships_data():
    """Common mock payload usable across tests."""
    return {
        "count": 2,
        "results": [
            {"name": "Millennium Falcon", "model": "YT-1300f light freighter", "manufacturer": "Corellian Engineering Corporation"},
            {"name": "Death Star", "model": "DS-1 Orbital Battle Station", "manufacturer": "Imperial Department of Military Research"}
        ]
    }

@pytest.fixture(scope="session")
def sample_planet_data():
    return {"name": "Tatooine", "climate": "arid", "terrain": "desert"}

@pytest.fixture(scope="session")
def sample_people_data():
    return {"name": "Luke Skywalker", "gender": "male"}
