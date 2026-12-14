from typing import Any

import allure
import pytest

from api.client import ApiClient

pytestmark = [pytest.mark.api, pytest.mark.regress]

SEARCH_PATH: str = "/v1.4/movie/search"
MOVIE_PATH: str = "/v1.4/movie"


@allure.epic("API kinopoisk.dev")
@allure.feature("Поиск и карточки фильмов")
class TestMovieApi:
    """Автотесты по кейсам АК-1..АК-6."""

    @allure.title("АК-1: поиск по названию находит фильм '{query}'")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_search_by_name(self, client: ApiClient) -> None:
        query = "Интерстеллар"
        response = client.get(SEARCH_PATH, params={"query": query, "limit": 1})
        body: dict[str, Any] = response.json()

        assert response.status_code == 200, \
            f"Ожидался 200, получен {response.status_code}: {response.text[:200]}"
        docs: list[dict[str, Any]] = body["docs"]
        assert len(docs) == 1, f"Ожидался один результат, получено: {len(docs)}"
        names: list[str] = [
            (docs[0].get("name") or "") + (docs[0].get("alternativeName") or "")
        ]
        assert any(query in n for n in names), \
            f"В выдаче нет '{query}': {docs[0].get('name')}"
        assert docs[0].get("year") is not None, "У фильма не заполнен год"

    @allure.title("АК-2: несуществующее название — пустой результат")
    @allure.severity(allure.severity_level.MINOR)
    def test_search_unknown_name(self, client: ApiClient) -> None:
        response = client.get(
            SEARCH_PATH, params={"query": "qwertyzxc123456789", "limit": 10}
        )
        body: dict[str, Any] = response.json()

        assert response.status_code == 200, \
            f"Ожидался 200, получен {response.status_code}"
        assert body["docs"] == [], \
            f"Ожидался пустой список, получено: {len(body['docs'])} документов"

    @allure.title("АК-3: фильм по валидному ID возвращает полные данные")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_get_by_valid_id(self, client: ApiClient) -> None:
        response = client.get(f"{MOVIE_PATH}/258687")
        movie: dict[str, Any] = response.json()

        assert response.status_code == 200, \
            f"Ожидался 200, получен {response.status_code}"
        assert isinstance(movie.get("name"), str) and movie["name"], \
            f"Имя фильма не строка или пустое: {movie.get('name')}"
        assert movie.get("year") is not None, "Год не заполнен"
        assert movie.get("id") == 258687, \
            f"Вернулся другой фильм: id={movie.get('id')}"

    @allure.title("АК-4: несуществующий ID — {status_code}, а не падение сервиса")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize(
        ("invalid_id", "status_code"),
        [
            pytest.param(999999999999, 400, id="несуществующий id"),
            pytest.param(-1, 400, id="отрицательный id"),
        ],
    )
    def test_get_by_invalid_id(
        self, client: ApiClient, invalid_id: int, status_code: int
    ) -> None:
        response = client.get(f"{MOVIE_PATH}/{invalid_id}")
        assert response.status_code == status_code, \
            f"Ожидался {status_code}, получен {response.status_code}"
        body: dict[str, Any] = response.json()
        assert body, f"Тело ошибки пустое: {response.text[:200]}"

    @allure.title("АК-5: фильтр по жанру возвращает только этот жанр")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_filter_by_genre(self, client: ApiClient) -> None:
        genre = "комедия"
        response = client.get(
            MOVIE_PATH, params={"genres.name": genre, "limit": 10}
        )
        body: dict[str, Any] = response.json()
        docs: list[dict[str, Any]] = body["docs"]

        assert response.status_code == 200, \
            f"Ожидался 200, получен {response.status_code}"
        assert 0 < len(docs) <= 10, \
            f"Ожидалось от 1 до 10 фильмов, получено: {len(docs)}"
        for movie in docs:
            movie_genres: list[str] = [g["name"] for g in movie["genres"]]
            assert genre in movie_genres, \
                f"Фильм id={movie.get('id')} без жанра '{genre}': {movie_genres}"

    @allure.title("АК-6: запрос без ключа — 401/403")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_no_auth_key(self, client: ApiClient) -> None:
        response = client.get_without_auth(f"{MOVIE_PATH}/258687")
        assert response.status_code in (401, 403), \
            f"Без ключа ожидался 401/403, получен {response.status_code}"
