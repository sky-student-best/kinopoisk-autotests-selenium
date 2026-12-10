import logging

import allure
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from ui.pages.base_page import BasePage

logger = logging.getLogger(__name__)

SEARCH_INPUT = (By.CSS_SELECTOR, "input[placeholder*='Фильмы']")
TOP_RESULT = (By.CSS_SELECTOR, "[data-testid='search-top-result']")
FILM_LINK_IN_SECTION = (
    By.CSS_SELECTOR,
    "[data-testid='search-films'] a[href*='kinopoisk.ru/film/']",
)
TOP_RESULT_FILM_LINK = (
    By.CSS_SELECTOR,
    "[data-testid='search-top-result'] a[href*='/film/']",
)
RESULTS_PAGE_MARK: str = "/new-search/"

POPUP_CLOSE_SELECTORS = [
    (By.XPATH, "//button[contains(., 'Не сейчас')]"),
    (By.CSS_SELECTOR, "button[aria-label*='закрыть' i]"),
    (By.CSS_SELECTOR, "[data-testid='close-popup']"),
]


class SearchPage(BasePage):
    """Страница поиска Кинопоиска: главная и страница результатов."""

    def __init__(self, driver: WebDriver, timeout: int = 15) -> None:
        super().__init__(driver, timeout)

    @allure.step("Открыть главную страницу Кинопоиска")
    def open_home(self) -> "SearchPage":
        self.driver.get(self.BASE_URL)
        return self

    @allure.step("Закрыть рекламные попапы, если появились")
    def _close_popups(self) -> None:
        """Закрывает рекламные попапы, если они появились."""
        for selector in POPUP_CLOSE_SELECTORS:
            short_wait = WebDriverWait(self.driver, 2)
            try:
                button = short_wait.until(EC.element_to_be_clickable(selector))
            except TimeoutException as exc:
                logger.info("Попап %s не появился (это нормально): %s",
                            selector[1], exc)
                continue
            button.click()
            logger.info("Закрыт попап: %s", selector[1])

    @allure.step("Ввести запрос '{query}' и нажать Enter")
    def search(self, query: str) -> "SearchPage":
        """Открывает главную, закрывает попапы, вводит запрос и жмёт Enter."""
        self.open_home()
        self._close_popups()
        search_input = self.wait.until(
            EC.element_to_be_clickable(SEARCH_INPUT),
            message="Не дождались поисковой строки на главной странице",
        )
        search_input.clear()
        search_input.send_keys(query)
        search_input.send_keys(Keys.ENTER)
        return self

    @allure.step("Дождаться страницы результатов поиска")
    def wait_for_results_page(self, timeout: int = 15) -> "SearchPage":
        """Ждёт переход на страницу результатов; таймаут = пустой результат."""
        short_wait = WebDriverWait(self.driver, timeout)
        try:
            short_wait.until(EC.url_contains(RESULTS_PAGE_MARK))
        except TimeoutException as exc:
            logger.info("Перехода на страницу результатов не было: %s", exc)
        return self

    @allure.step("Проверить, что открыта страница результатов")
    def is_on_results_page(self) -> bool:
        return RESULTS_PAGE_MARK in self.driver.current_url

    @allure.step("Получить текст верхнего результата")
    def get_top_result_text(self) -> str:
        top = self.wait.until(
            EC.presence_of_element_located(TOP_RESULT),
            message="Не дождались блока 'Возможно, вы искали'",
        )
        return top.text

    @allure.step("Получить количество найденных фильмов")
    def get_results_count(self, timeout: int = 10) -> int:
        """Ждёт появления карточек и возвращает их количество.

        Отсутствие карточек за timeout трактуется как нулевой результат
        (ожидаемое поведение для пустых и мусорных запросов).
        """
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(FILM_LINK_IN_SECTION)
            )
        except TimeoutException as exc:
            logger.info("Карточки фильмов не появились за %s с: %s", timeout, exc)
        return len(self.driver.find_elements(*FILM_LINK_IN_SECTION))

    @allure.step("Открыть первый результат поиска")
    def open_first_result(self) -> None:
        """Открывает первый результат поиска (верхний блок)."""
        self._close_popups()
        link = self.wait.until(
            EC.element_to_be_clickable(TOP_RESULT_FILM_LINK),
            message="Не дождались ссылки на фильм в верхнем результате",
        )
        link.click()
