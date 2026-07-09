"""
Configuración compartida de pytest: fixture del WebDriver.
Usa Chrome en modo headless por defecto (funciona en cualquier PC/CI sin
tener que ver la ventana del navegador). Si quieres ver el navegador,
comenta la línea de "--headless=new".

IMPORTANTE - Fix del popup "Cambia tu contraseña":
Como secret_sauce (la contraseña de SauceDemo) es pública y aparece en
bases de datos de brechas conocidas, el Gestor de Contraseñas de Google
integrado en Chrome muestra un popup nativo de advertencia ENCIMA de la
página. Ese popup interceptaba el clic en "Continue", haciendo que
pareciera que el checkout se congelaba (sin lanzar ninguna excepción,
porque el clic sí ocurría, solo que sobre el popup y no sobre el botón).
Se desactiva con las preferencias/flags de abajo.
"""
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


def _build_options():
    options = Options()
    #options.add_argument("--headless=new")   # <- comentar esta línea para ver el navegador
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    # --- Fix: desactivar el gestor de contraseñas y su detección de
    #     "contraseña filtrada" (leak detection), que muestra un popup
    #     nativo capaz de bloquear clics sobre la página.
    options.add_argument("--disable-features=PasswordLeakDetection,AutofillServerCommunication")
    options.add_experimental_option(
        "prefs",
        {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        },
    )
    return options


@pytest.fixture
def driver():
    options = _build_options()

    service = Service(ChromeDriverManager().install())
    drv = webdriver.Chrome(service=service, options=options)
    drv.implicitly_wait(5)

    yield drv

    drv.quit()


@pytest.fixture
def mobile_driver():
    """
    Driver configurado con emulación móvil (Samsung Galaxy A10 aprox.
    720x1520) para el 'Reto de Defectos' de la vista responsive.
    """
    mobile_emulation = {
        "deviceMetrics": {"width": 360, "height": 760, "pixelRatio": 3.0},
        "userAgent": (
            "Mozilla/5.0 (Linux; Android 11; SM-A105M) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Mobile Safari/537.36"
        ),
    }
    options = _build_options()
    options.add_experimental_option("mobileEmulation", mobile_emulation)

    service = Service(ChromeDriverManager().install())
    drv = webdriver.Chrome(service=service, options=options)
    drv.implicitly_wait(5)

    yield drv

    drv.quit()


@pytest.fixture
def mobile_driver_factory():
    """
    Factory para crear varios WebDrivers con emulación móvil de distintos
    tamaños dentro de UNA misma prueba (útil para explorar varios
    breakpoints responsive: 320px, 360px, 375px, 414px, etc.)
    Todos los drivers creados se cierran automáticamente al final.
    """
    drivers_creados = []

    def _create(width, height, pixel_ratio=3.0, user_agent=None):
        mobile_emulation = {
            "deviceMetrics": {"width": width, "height": height, "pixelRatio": pixel_ratio},
        }
        if user_agent:
            mobile_emulation["userAgent"] = user_agent

        options = _build_options()
        options.add_experimental_option("mobileEmulation", mobile_emulation)

        service = Service(ChromeDriverManager().install())
        drv = webdriver.Chrome(service=service, options=options)
        drv.implicitly_wait(5)
        drivers_creados.append(drv)
        return drv

    yield _create

    for drv in drivers_creados:
        drv.quit()
