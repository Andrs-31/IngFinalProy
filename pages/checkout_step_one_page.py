"""
CheckoutStepOnePage - Page Object Model
Representa el formulario de datos personales del checkout (Paso 1).
"""
from selenium.webdriver.common.by import By
from .utils import wait_for_presence


class CheckoutStepOnePage:
    INPUT_FIRST_NAME = (By.ID, "first-name")
    INPUT_LAST_NAME = (By.ID, "last-name")
    INPUT_ZIP = (By.ID, "postal-code")
    BTN_CONTINUE = (By.ID, "continue")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    def __init__(self, driver):
        self.driver = driver

    def wait_until_loaded(self, timeout=15):
        wait_for_presence(self.driver, self.INPUT_FIRST_NAME, timeout, "checkout_step_one")
        return self

    def fill_info(self, first_name, last_name, zip_code):
        self.driver.find_element(*self.INPUT_FIRST_NAME).send_keys(first_name)
        self.driver.find_element(*self.INPUT_LAST_NAME).send_keys(last_name)
        self.driver.find_element(*self.INPUT_ZIP).send_keys(zip_code)
        self.driver.find_element(*self.BTN_CONTINUE).click()
