"""
Reto de Defectos - Exploración de problemas de UI en modo responsive
======================================================================
El enunciado pide EXPLORAR el sitio en modo responsive para ENCONTRAR
problemas de UI (el caso del botón "Comprar" saliéndose de pantalla es
solo un EJEMPLO de lo que un probador Beta podría reportar, no un
resultado garantizado). El formato de bug report dado por el profesor
es la plantilla a usar SI se encuentra un defecto real.

Esta prueba recorre el flujo de compra completo en varios anchos de
pantalla típicos de dispositivos de gama baja/media, revisando en cada
página:
  1. Desbordamiento horizontal (overflow) - el usuario tendría que
     hacer scroll lateral, señal de un layout roto.
  2. Que los botones/elementos clave (Add to cart, Checkout, Continue,
     Finish) estén completamente visibles y dentro del viewport.

Si se encuentra un defecto real, se genera automáticamente:
  - Un screenshot como evidencia (debug_evidence/)
  - Un reporte de bug en Markdown con el formato del profesor (bug_reports/)
Si NO se encuentra ningún defecto, la prueba también lo documenta
explícitamente (que un sitio pase la prueba responsive es un resultado
válido y esperado para reportar).
"""
from selenium.webdriver.common.by import By
import pytest
from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage
from pages.cart_page import CartPage
from pages.checkout_step_one_page import CheckoutStepOnePage
from pages.checkout_step_two_page import CheckoutStepTwoPage
from pages.checkout_complete_page import CheckoutCompletePage
from pages.utils import (
    check_horizontal_overflow,
    check_element_in_viewport,
    generate_bug_report,
    DEBUG_DIR,
)
import os

# Anchos de pantalla a explorar. No solo el ejemplo del Galaxy A10:
# se cubren varios breakpoints típicos de gama baja/media para
# aumentar la probabilidad de encontrar un defecto real de layout.
VIEWPORTS = [
    {"id": "320px_gama_baja", "width": 320, "height": 568,
     "device": "Genérico gama baja (ej. Android Go)", "resolucion": "640x1136", "so": "Android 8-11"},
    {"id": "360px_galaxy_a10", "width": 360, "height": 760,
     "device": "Samsung Galaxy A10 (Gama Baja)", "resolucion": "720x1520", "so": "Android 11"},
    {"id": "375px_iphone_se", "width": 375, "height": 667,
     "device": "iPhone SE", "resolucion": "750x1334", "so": "iOS 15"},
]

PRODUCTS_TO_BUY = ["Sauce Labs Backpack", "Sauce Labs Bike Light"]


def _revisar_pagina(driver, nombre_pagina, viewport, botones_a_revisar, hallazgos):
    """
    Revisa una página cargada: overflow horizontal + botones clave dentro
    del viewport. Agrega cualquier problema encontrado a la lista `hallazgos`.
    """
    overflow, scroll_width, viewport_width = check_horizontal_overflow(driver)
    if overflow:
        hallazgos.append({
            "pagina": nombre_pagina,
            "viewport": viewport,
            "tipo": "Overflow horizontal",
            "detalle": f"scrollWidth={scroll_width}px > viewport={viewport_width}px",
        })

    for nombre_boton, locator in botones_a_revisar:
        info = check_element_in_viewport(driver, locator)
        if info is None:
            continue  # el elemento no aplica a esta página, se ignora
        if not info["visible"] or not info["dentro_horizontal"]:
            hallazgos.append({
                "pagina": nombre_pagina,
                "viewport": viewport,
                "tipo": f"Botón fuera de alcance: {nombre_boton}",
                "detalle": (
                    f"visible={info['visible']}, dentro_horizontal={info['dentro_horizontal']}, "
                    f"location={info['location']}, size={info['size']}, "
                    f"viewport_width={info['viewport_width']}"
                ),
            })


@pytest.mark.parametrize("viewport", VIEWPORTS, ids=[v["id"] for v in VIEWPORTS])
def test_explorar_defectos_responsive(mobile_driver_factory, viewport):
    driver = mobile_driver_factory(viewport["width"], viewport["height"])
    hallazgos = []

    # --- Login ---
    login_page = LoginPage(driver)
    login_page.load()
    login_page.login("standard_user", "secret_sauce")

    # --- Inventario ---
    inventory_page = InventoryPage(driver)
    inventory_page.wait_until_loaded()
    _revisar_pagina(
        driver, "inventory", viewport,
        [("Cart icon", inventory_page.ICON_CART)],
        hallazgos,
    )
    for product in PRODUCTS_TO_BUY:
        inventory_page.add_product_to_cart(product)
    inventory_page.go_to_cart()

    # --- Carrito ---
    cart_page = CartPage(driver)
    _revisar_pagina(
        driver, "cart", viewport,
        [("Checkout", cart_page.BTN_CHECKOUT)],
        hallazgos,
    )
    cart_page.start_checkout()

    # --- Checkout paso 1 ---
    checkout1 = CheckoutStepOnePage(driver)
    checkout1.wait_until_loaded()
    _revisar_pagina(
        driver, "checkout_step_one", viewport,
        [("Continue", checkout1.BTN_CONTINUE), ("First Name", checkout1.INPUT_FIRST_NAME)],
        hallazgos,
    )
    checkout1.fill_info("Andres", "Perez", "0801")

    # --- Checkout paso 2 (resumen) ---
    checkout2 = CheckoutStepTwoPage(driver)
    checkout2.wait_until_loaded()
    _revisar_pagina(
        driver, "checkout_step_two", viewport,
        [("Finish", checkout2.BTN_FINISH)],
        hallazgos,
    )
    checkout2.finish_purchase()

    # --- Confirmación ---
    complete_page = CheckoutCompletePage(driver)
    complete_page.wait_until_loaded()
    _revisar_pagina(driver, "checkout_complete", viewport, [], hallazgos)

    # --- Resultado ---
    if hallazgos:
        os.makedirs(DEBUG_DIR, exist_ok=True)
        screenshot_path = os.path.join(
            DEBUG_DIR, f"defecto_responsive_{viewport['id']}.png"
        )
        driver.save_screenshot(screenshot_path)

        detalle_hallazgos = "\n".join(
            f"  - [{h['pagina']}] {h['tipo']}: {h['detalle']}" for h in hallazgos
        )
        print(f"\n{'='*70}\nDEFECTOS ENCONTRADOS en viewport {viewport['id']}:\n"
              f"{detalle_hallazgos}\n{'='*70}\n")

        # Genera el bug report en el formato del profesor, con la
        # evidencia real encontrada por la exploración.
        primer_hallazgo = hallazgos[0]
        bug_report_path = generate_bug_report(
            bug_id=f"SD-{viewport['id'].upper()}",
            titulo=f"Problema de layout responsive en página '{primer_hallazgo['pagina']}'",
            descripcion=(
                f"Durante la exploración automatizada del flujo de compra en modo "
                f"responsive, se detectaron {len(hallazgos)} problema(s) de UI:\n\n"
                + "\n".join(f"- **{h['pagina']}** — {h['tipo']}: {h['detalle']}" for h in hallazgos)
            ),
            entorno=(
                f"- **Dispositivo:** {viewport['device']}\n"
                f"- **Resolución:** {viewport['resolucion']}\n"
                f"- **Viewport CSS:** {viewport['width']}x{viewport['height']} px\n"
                f"- **Navegador:** Google Chrome (emulación móvil vía Selenium)\n"
                f"- **SO:** {viewport['so']}"
            ),
            pasos=[
                "Ingresar a https://www.saucedemo.com/ con standard_user",
                "Activar emulación móvil con el viewport indicado",
                "Agregar 2 productos y avanzar por el flujo completo de checkout",
                f"Observar la página '{primer_hallazgo['pagina']}'",
            ],
            resultado_esperado="Todos los elementos interactivos deben ser visibles y estar dentro del viewport, sin scroll horizontal.",
            resultado_actual=detalle_hallazgos,
            evidencias=[f"Screenshot: {screenshot_path}"],
            sugerencia=(
                "Revisar el CSS del contenedor afectado (Flexbox/Grid), agregar "
                "Media Queries para el breakpoint reportado y asegurar "
                "width: 100% / max-width: 100vw en los elementos interactivos."
            ),
        )
        print(f"Bug report generado en: {bug_report_path}")

        pytest.fail(
            f"Se encontraron {len(hallazgos)} defecto(s) de UI responsive en "
            f"viewport {viewport['id']}. Ver reporte: {bug_report_path}"
        )
    else:
        print(f"\nNo se encontraron defectos de UI en viewport {viewport['id']} "
              f"({viewport['width']}x{viewport['height']}). Sitio responsive OK.\n")
