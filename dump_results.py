"""Диагностика: реальная разметка страницы результатов поиска."""
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

options = Options()
options.page_load_strategy = "none"
options.add_argument("--window-size=1920,1080")
driver = webdriver.Chrome(options=options)
driver.set_page_load_timeout(120)

try:
    driver.get("https://www.kinopoisk.ru/new-search/?text=%D0%98%D0%BD%D1%82%D0%B5%D1%80%D1%81%D1%82%D0%B5%D0%BB%D0%BB%D0%B0%D1%80")
    time.sleep(15)

    print("URL:", driver.current_url)

    # Сохраняем всю страницу для разбора
    with open("results.html", "w", encoding="utf-8") as f:
        f.write(driver.page_source)
    print("HTML сохранён в results.html")

    # Все ссылки на фильмы с их текстом
    print("\n--- Ссылки /film/ ---")
    for a in driver.find_elements("css selector", "a[href*='/film/']")[:15]:
        text = (a.text or "").replace("\n", " / ")[:80]
        print(f"{a.get_attribute('href')} | текст: '{text}'")

    # Все data-testid на странице
    print("\n--- data-testid ---")
    ids = sorted({el.get_attribute("data-testid")
                  for el in driver.find_elements("css selector", "[data-testid]")})
    for i in ids:
        print(i)
finally:
    driver.quit()
