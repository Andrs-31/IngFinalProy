"""
LoginPage - Page Object Model
Representa la página de login de SauceDemo (https://www.saucedemo.com/)
"""
from selenium.webdriver.common.by import By


class LoginPage:
    # Locators
    INPUT_USERNAME = (By.ID, "user-name")
    INPUT_PASSWORD = (By.ID, "password")
    BTN_LOGIN = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    def __init__(self, driver):
        self.driver = driver

    def load(self, url="https://www.saucedemo.com/"):
        self.driver.get(url)
        return self

    def login(self, username, password):
        self.driver.find_element(*self.INPUT_USERNAME).clear()
        self.driver.find_element(*self.INPUT_USERNAME).send_keys(username)
        self.driver.find_element(*self.INPUT_PASSWORD).clear()
        self.driver.find_element(*self.INPUT_PASSWORD).send_keys(password)
        self.driver.find_element(*self.BTN_LOGIN).click()

    def get_error_message(self):
        try:
            return self.driver.find_element(*self.ERROR_MESSAGE).text
        except Exception:
            return None
