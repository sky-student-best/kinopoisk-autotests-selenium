import allure
import pytest
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC

from ui.pages.search_page import SearchPage

pytestmark = [pytest.mark.ui, pytest.mark.regress]


@allure.epic("Поиск Кинопоиска")
@allure.feature("Поиск фильмов")
class TestSearch:
    """Поиск фильмов через пользовательский интерфейс Кинопоиска."""

    @allure.title("Поиск находит фильм по запросу: {query}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("query", ["Интерстеллар", "Interstellar"])
    def test_search_finds_movie(self, driver: WebDriver, query: str) -> None:
        page = SearchPage(driver).search(query)
        page.wait_for_results_page()
        assert page.is_on_results_page(), \
            f"Ожидалась страница результатов, URL: {driver.current_url}"
        assert page.get_results_count() >= 1, \
            f"По запросу '{query}' должен найтись хотя бы один фильм"

    @allure.title("Верхний результат содержит название фильма")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_search_shows_movie_title(self, driver: WebDriver) -> None:
        query = "Интерстеллар"
        page = SearchPage(driver).search(query)
        page.wait_for_results_page()
        top_text = page.get_top_result_text()
        assert query in top_text, \
            f"В верхнем результате нет '{query}': '{top_text[:100]}'"

    @allure.title("Из результатов открывается карточка фильма")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_search_opens_movie_card(self, driver: WebDriver) -> None:
        page = SearchPage(driver).search("Интерстеллар")
        page.wait_for_results_page()
        page.open_first_result()
        page.wait.until(
            EC.url_contains("/film/"),
            message="После клика не открылась карточка фильма",
        )
        assert "/film/" in driver.current_url, \
            f"Должна открыться карточка фильма, URL: {driver.current_url}"

    @allure.title("Бессмысленный запрос не возвращает результатов")
    @allure.severity(allure.severity_level.MINOR)
    def test_search_unknown_name(self, driver: WebDriver) -> None:
        page = SearchPage(driver).search("zxqфывзщ ЫЫЫЫ несуществующий 12345")
        page.wait_for_results_page()
        assert page.get_results_count() == 0, \
            f"Для бессмысленного запроса не должно быть результатов, " \
            f"найдено: {page.get_results_count()}"

    @allure.title("Пустой запрос не возвращает результатов")
    @allure.severity(allure.severity_level.MINOR)
    def test_search_empty_query(self, driver: WebDriver) -> None:
        page = SearchPage(driver).search("   ")
        page.wait_for_results_page(timeout=5)
        assert page.get_results_count() == 0, \
            f"При пустом запросе не должно быть результатов, " \
            f"найдено: {page.get_results_count()}"
