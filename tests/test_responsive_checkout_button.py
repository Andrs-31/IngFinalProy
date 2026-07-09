"""
Test 3 - Reto de Defectos (Responsive)
Simula un dispositivo de gama baja (Samsung Galaxy A10, 720x1520 -> 360x760 CSS px)
y valida si el botón de checkout queda dentro del viewport visible y es clickeable.

Este test es la versión automatizada del Bug Report [SD-001] documentado
en el reporte de defectos del Escenario 1.
"""
from selenium.webdriver.common.by import By
from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage
from pages.cart_page import CartPage


def test_boton_checkout_visible_en_movil(mobile_driver):
    driver = mobile_driver

    login_page = LoginPage(driver)
    login_page.load()
    login_page.login("standard_user", "secret_sauce")

    inventory_page = InventoryPage(driver)
    inventory_page.wait_until_loaded()
    inventory_page.add_product_to_cart("Sauce Labs Backpack")
    inventory_page.go_to_cart()

    cart_page = CartPage(driver)
    boton_checkout = driver.find_element(*cart_page.BTN_CHECKOUT)

    viewport_width = driver.execute_script("return window.innerWidth")
    viewport_height = driver.execute_script("return window.innerHeight")

    location = boton_checkout.location  # posición x, y del elemento
    size = boton_checkout.size          # ancho, alto del elemento

    boton_dentro_horizontal = (location["x"] + size["width"]) <= viewport_width
    boton_visible = boton_checkout.is_displayed()

    print(f"Viewport: {viewport_width}x{viewport_height}")
    print(f"Botón checkout -> posición: {location}, tamaño: {size}")
    print(f"¿Botón dentro del ancho visible?: {boton_dentro_horizontal}")
    print(f"¿Botón is_displayed()?: {boton_visible}")

    # Esta assertion documenta el defecto: si falla, confirma el bug
    # reportado (botón fuera de pantalla / no interactuable en gama baja).
    assert boton_dentro_horizontal and boton_visible, (
        "BUG CONFIRMADO [SD-001]: el botón 'Checkout' se desborda o no es "
        f"visible en viewport móvil ({viewport_width}x{viewport_height}). "
        f"Posición: {location}, Tamaño: {size}"
    )
