"""
Thin client with simple retry/backoff so we can unit-test timeout/retry behavior.
"""

from time import sleep
from typing import Optional
import requests

BASE_URL = "https://swapi.info/api"

class SwapiClient:
    def __init__(self, base_url: str = BASE_URL, session: Optional[requests.Session] = None):
        self.base_url = base_url.rstrip("/")
        self.session = session or requests.Session()

    def get_with_retry(self, endpoint: str, retries: int = 3, backoff: float = 0.2, timeout: float = 3.0, **kwargs) -> requests.Response:
        """
        GET with naive retry on Timeout/ConnectionError and 5xx.
        """
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        last_exc = None
        for attempt in range(1, retries + 1):
            try:
                resp = self.session.get(url, timeout=timeout, **kwargs)
                # Retry on transient server errors
                if resp.status_code >= 500:
                    if attempt == retries:
                        return resp
                    sleep(backoff * attempt)
                    continue
                return resp
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as exc:
                last_exc = exc
                if attempt == retries:
                    raise
                sleep(backoff * attempt)
        # If we somehow exit loop without return/raise
        if last_exc:
            raise last_exc
        raise RuntimeError("Unexpected retry loop exit")
