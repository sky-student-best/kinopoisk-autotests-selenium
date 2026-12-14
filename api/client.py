from typing import Any

import requests

from config.settings import BASE_URL, DEFAULT_TIMEOUT, TOKEN


class ApiClient:
    """Клиент API kinopoisk.dev: базовый URL, заголовки и типовые запросы."""

    def __init__(self, base_url: str = BASE_URL, token: str = TOKEN) -> None:
        self.base_url: str = base_url
        self._session: requests.Session = requests.Session()
        self._session.headers.update(
            {"X-API-KEY": token, "Accept": "application/json"}
        )

    def get(
        self, path: str, params: dict[str, Any] | None = None
    ) -> requests.Response:
        return self._session.get(
            f"{self.base_url}{path}",
            params=params,
            timeout=DEFAULT_TIMEOUT,
        )

    def get_without_auth(self, path: str) -> requests.Response:
        """Запрос без заголовка X-API-KEY (для негативного сценария)."""
        return requests.get(
            f"{self.base_url}{path}",
            timeout=DEFAULT_TIMEOUT,
        )

    def close(self) -> None:
        self._session.close()
