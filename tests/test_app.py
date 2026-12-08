import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

APP_URL = os.getenv("APP_URL", "http://todo-app:5000")


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    for arg in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage"):
        options.add_argument(arg)
    browser = webdriver.Chrome(service=Service("/usr/bin/chromedriver"), options=options)
    browser.get(APP_URL)
    yield browser
    browser.quit()


def row(title):
    return (By.XPATH, f"//li[span[text()='{title}']]")


def add_task(driver):
    title = f"task-{uuid.uuid4().hex[:8]}"
    driver.find_element(By.ID, "title").send_keys(title)
    driver.find_element(By.ID, "add").click()
    WebDriverWait(driver, 10).until(EC.presence_of_element_located(row(title)))
    return title


def test_home_page_loads(driver):
    assert driver.title == "To-Do List"
    assert driver.find_element(By.TAG_NAME, "h1").text == "To-Do List"


def test_added_task_is_stored(driver):
    title = add_task(driver)
    driver.refresh()
    assert driver.find_elements(*row(title))


def test_task_can_be_deleted(driver):
    title = add_task(driver)
    driver.find_element(*row(title)).find_element(By.CLASS_NAME, "delete").click()
    WebDriverWait(driver, 10).until(EC.invisibility_of_element_located(row(title)))
    driver.refresh()
    assert not driver.find_elements(*row(title))
