import logging
from abc import ABC

from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait

logger = logging.getLogger(__name__)


class BasePage(ABC):
    """Базовый класс Page Object: общий URL и ожидания."""

    BASE_URL: str = "https://www.kinopoisk.ru"

    def __init__(self, driver: WebDriver, timeout: int = 15) -> None:
        self.driver: WebDriver = driver
        self.wait: WebDriverWait = WebDriverWait(driver, timeout)

    def open(self, path: str = "") -> "BasePage":
        self.driver.get(f"{self.BASE_URL}{path}")
        return self
