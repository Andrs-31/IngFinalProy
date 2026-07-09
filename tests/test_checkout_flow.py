"""
Test 1 - Flujo de compra completo (parametrizado)
==================================================
Según el enunciado del Escenario 1, la única prueba pedida es:
  "Simular el flujo de compra y validar si el precio final en el
   carrito coincide con lo esperado."

La tabla de credenciales de SauceDemo (standard_user, problem_user,
error_user, performance_glitch_user) no es una tarea aparte: es la
oportunidad de demostrar el VALOR REAL del Page Object Model —
el mismo test corre contra distintos usuarios sin duplicar código,
solo cambiando el dato de entrada (parametrize).

Nota sobre problem_user y error_user:
Estos usuarios tienen bugs conocidos y documentados públicamente en
SauceDemo (ej. el campo "Last Name" de problem_user no siempre acepta
texto correctamente). Se marcan con `xfail` para que, si el defecto
se manifiesta, quede documentado como evidencia en el reporte en vez
de romper la suite completa. Si en tu ejecución SÍ completan el flujo
sin problema, pytest lo marcará como "XPASS" (fallo esperado que no
ocurrió) — eso también es información útil para tu reporte.
"""
import pytest
from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage
from pages.cart_page import CartPage
from pages.checkout_step_one_page import CheckoutStepOnePage
from pages.checkout_step_two_page import CheckoutStepTwoPage
from pages.checkout_complete_page import CheckoutCompletePage

PRODUCTS_TO_BUY = ["Sauce Labs Backpack", "Sauce Labs Bike Light"]

# Tabla de credenciales del caso de estudio (Propósito pedagógico)
USUARIOS = [
    pytest.param("standard_user", "secret_sauce", id="standard_user-happy_path"),
    pytest.param(
        "problem_user", "secret_sauce", id="problem_user-bug_testing",
        marks=pytest.mark.xfail(
            reason="Bug conocido de SauceDemo: el campo Last Name en "
                   "problem_user puede no aceptar texto correctamente, "
                   "bloqueando el checkout.",
            strict=False,
        ),
    ),
    pytest.param(
        "error_user", "secret_sauce", id="error_user-excepciones",
        marks=pytest.mark.xfail(
            reason="Bug conocido de SauceDemo: error_user puede lanzar "
                   "excepciones al interactuar con ciertos botones del flujo.",
            strict=False,
        ),
    ),
    pytest.param(
        "performance_glitch_user", "secret_sauce", id="performance_glitch_user-latencia",
    ),
]


@pytest.mark.parametrize("username, password", USUARIOS)
def test_flujo_compra_y_validacion_precio_final(driver, username, password):
    # 1. Login
    login_page = LoginPage(driver)
    login_page.load()
    login_page.login(username, password)

    # 2. Agregar productos y capturar precios individuales (precio original)
    inventory_page = InventoryPage(driver)
    inventory_page.wait_until_loaded(timeout=15)  # generoso por performance_glitch_user

    precio_original = 0.0
    for product in PRODUCTS_TO_BUY:
        precio_original += inventory_page.get_product_price(product)
        inventory_page.add_product_to_cart(product)

    inventory_page.go_to_cart()

    # 3. Verificar que el carrito tiene los items esperados
    cart_page = CartPage(driver)
    assert cart_page.get_item_count() == len(PRODUCTS_TO_BUY), (
        "La cantidad de items en el carrito no coincide con lo agregado"
    )
    cart_page.start_checkout()

    # 4. Llenar datos del comprador (aquí puede fallar con problem_user)
    checkout1 = CheckoutStepOnePage(driver)
    checkout1.wait_until_loaded()
    checkout1.fill_info("Andres", "Perez", "0801")

    # 5. Validar precio final (Assertion clave del enunciado)
    checkout2 = CheckoutStepTwoPage(driver)
    checkout2.wait_until_loaded()
    subtotal = checkout2.get_subtotal()
    total_esperado = checkout2.get_expected_total()   # subtotal + tax
    total_mostrado = checkout2.get_total()

    assert round(subtotal, 2) == round(precio_original, 2), (
        f"El subtotal ({subtotal}) no coincide con la suma de precios "
        f"individuales ({precio_original})"
    )

    # Precio Final (Total) == Subtotal + Impuestos
    assert total_mostrado == total_esperado, (
        f"El precio final ({total_mostrado}) no coincide con "
        f"Subtotal + Impuestos ({total_esperado})"
    )

    # Precio Final nunca debe ser menor al precio original de los productos
    assert total_mostrado >= precio_original, (
        "El precio final es menor al precio original de los productos, "
        "posible error de cálculo de descuento"
    )

    # 6. Finalizar compra
    checkout2.finish_purchase()

    # 7. Validar mensaje de confirmación
    complete_page = CheckoutCompletePage(driver)
    complete_page.wait_until_loaded()
    mensaje = complete_page.get_confirmation_message()
    assert mensaje == "Thank you for your order!", (
        f"Mensaje de confirmación inesperado: '{mensaje}'"
    )
