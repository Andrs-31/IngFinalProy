"""
CartPage - Page Object Model
Representa la página del carrito de compras.
"""
from selenium.webdriver.common.by import By


class CartPage:
    BTN_CHECKOUT = (By.ID, "checkout")
    CART_ITEMS = (By.CSS_SELECTOR, ".cart_item")

    def __init__(self, driver):
        self.driver = driver

    def get_item_count(self):
        return len(self.driver.find_elements(*self.CART_ITEMS))

    def start_checkout(self):
        self.driver.find_element(*self.BTN_CHECKOUT).click()
