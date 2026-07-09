"""
CheckoutCompletePage - Page Object Model
Representa la página de confirmación final de la compra.
"""
from selenium.webdriver.common.by import By
from .utils import wait_for_presence


class CheckoutCompletePage:
    CONFIRMATION_HEADER = (By.CSS_SELECTOR, ".complete-header")

    def __init__(self, driver):
        self.driver = driver

    def wait_until_loaded(self, timeout=15):
        wait_for_presence(self.driver, self.CONFIRMATION_HEADER, timeout, "checkout_complete")
        return self

    def get_confirmation_message(self):
        return self.driver.find_element(*self.CONFIRMATION_HEADER).text
