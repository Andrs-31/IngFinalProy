"""
CheckoutStepTwoPage - Page Object Model
Representa el resumen de pago (Paso 2), donde se valida que
Precio Final = Subtotal + Impuestos, y Precio Final < Precio Original (si aplica descuento).
"""
from selenium.webdriver.common.by import By
from .utils import wait_for_presence


class CheckoutStepTwoPage:
    SUBTOTAL_LABEL = (By.CSS_SELECTOR, ".summary_subtotal_label")
    TAX_LABEL = (By.CSS_SELECTOR, ".summary_tax_label")
    TOTAL_LABEL = (By.CSS_SELECTOR, ".summary_total_label")
    BTN_FINISH = (By.ID, "finish")

    def __init__(self, driver):
        self.driver = driver

    def wait_until_loaded(self, timeout=15):
        wait_for_presence(self.driver, self.SUBTOTAL_LABEL, timeout, "checkout_step_two")
        return self

    def _extract_amount(self, text):
        return float(text.split("$")[-1])

    def get_subtotal(self):
        text = self.driver.find_element(*self.SUBTOTAL_LABEL).text
        return self._extract_amount(text)

    def get_tax(self):
        text = self.driver.find_element(*self.TAX_LABEL).text
        return self._extract_amount(text)

    def get_total(self):
        text = self.driver.find_element(*self.TOTAL_LABEL).text
        return self._extract_amount(text)

    def get_expected_total(self):
        """Total esperado = subtotal + impuestos."""
        return round(self.get_subtotal() + self.get_tax(), 2)

    def finish_purchase(self):
        self.driver.find_element(*self.BTN_FINISH).click()
