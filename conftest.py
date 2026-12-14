from typing import Iterator

import allure
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.webdriver import WebDriver

from api.client import ApiClient
from config.settings import BASE_URL, TOKEN


@pytest.fixture
def driver() -> Iterator[WebDriver]:
    """Фикстура браузера: создаёт Chrome и закрывает его после теста."""
    options = Options()
    options.page_load_strategy = "none"
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-blink-features=AutomationControlled")
    web_driver: WebDriver = webdriver.Chrome(options=options)
    web_driver.set_page_load_timeout(120)
    yield web_driver
    web_driver.quit()


@pytest.fixture
def client() -> ApiClient:
    """Фикстура API-клиента для kinopoisk.dev."""
    api_client: ApiClient = ApiClient(base_url=BASE_URL, token=TOKEN)
    yield api_client
    api_client.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo) -> None:
    """Прикладывает скриншот к отчёту Allure при падении теста."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        web_driver: WebDriver | None = item.funcargs.get("driver")
        if web_driver is not None:
            allure.attach(
                web_driver.get_screenshot_as_png(),
                name="screenshot_on_failure",
                attachment_type=allure.attachment_type.PNG,
            )
