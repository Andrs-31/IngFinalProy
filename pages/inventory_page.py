"""
InventoryPage - Page Object Model
Representa la página de listado de productos.
"""
from selenium.webdriver.common.by import By
from .utils import wait_for_presence


class InventoryPage:
    ICON_CART = (By.CSS_SELECTOR, ".shopping_cart_link")
    INVENTORY_LIST = (By.CSS_SELECTOR, ".inventory_list")
    ITEM_PRICE = (By.CSS_SELECTOR, ".inventory_item_price")

    def __init__(self, driver):
        self.driver = driver

    def wait_until_loaded(self, timeout=15):
        wait_for_presence(self.driver, self.INVENTORY_LIST, timeout, "inventory_page")
        return self

    def add_product_to_cart(self, product_name):
        slug = product_name.lower().replace(" ", "-")
        locator = (By.ID, f"add-to-cart-{slug}")
        self.driver.find_element(*locator).click()

    def get_product_price(self, product_name):
        items = self.driver.find_elements(By.CSS_SELECTOR, ".inventory_item")
        for item in items:
            name = item.find_element(By.CSS_SELECTOR, ".inventory_item_name").text
            if name.strip() == product_name:
                price_text = item.find_element(By.CSS_SELECTOR, ".inventory_item_price").text
                return float(price_text.replace("$", ""))
        raise ValueError(f"Producto '{product_name}' no encontrado en el inventario")

    def go_to_cart(self):
        self.driver.find_element(*self.ICON_CART).click()
