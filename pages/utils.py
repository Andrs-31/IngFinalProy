"""
Utilidades compartidas para diagnóstico de fallos en las pruebas y para
la exploración de defectos de UI en modo responsive.
"""
import os
from datetime import datetime
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DEBUG_DIR = os.path.join(BASE_DIR, "debug_evidence")
BUG_REPORTS_DIR = os.path.join(BASE_DIR, "bug_reports")


def wait_for_presence(driver, locator, timeout, page_name):
    """
    Espera a que un elemento esté presente. Si falla, guarda un screenshot
    y la URL/título actuales en debug_evidence/ para poder diagnosticar
    qué estaba mostrando realmente el navegador en ese momento
    (banner de cookies, popup, página distinta a la esperada, etc.)
    """
    try:
        return WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located(locator)
        )
    except TimeoutException:
        os.makedirs(DEBUG_DIR, exist_ok=True)
        screenshot_path = os.path.join(DEBUG_DIR, f"timeout_{page_name}.png")
        driver.save_screenshot(screenshot_path)

        current_url = driver.current_url
        title = driver.title
        html_snippet = driver.page_source[:500]

        mensaje = (
            f"\n{'='*70}\n"
            f"TIMEOUT esperando elemento en '{page_name}'\n"
            f"Locator buscado: {locator}\n"
            f"URL actual: {current_url}\n"
            f"Título de la página: {title}\n"
            f"Screenshot guardado en: {screenshot_path}\n"
            f"Primeros 500 caracteres del HTML:\n{html_snippet}\n"
            f"{'='*70}\n"
        )
        print(mensaje)
        raise TimeoutException(mensaje)


# ---------------------------------------------------------------------------
# Exploración de defectos responsive (Reto de Defectos)
# ---------------------------------------------------------------------------

def check_horizontal_overflow(driver):
    """
    Detecta si la página se desborda horizontalmente (el usuario tendría
    que hacer scroll lateral, o elementos quedan cortados/fuera de pantalla).
    Devuelve (hay_overflow: bool, scroll_width: int, viewport_width: int).
    """
    scroll_width = driver.execute_script("return document.documentElement.scrollWidth")
    viewport_width = driver.execute_script("return window.innerWidth")
    # Tolerancia de 2px por redondeos de subpíxel entre navegadores
    hay_overflow = scroll_width > viewport_width + 2
    return hay_overflow, scroll_width, viewport_width


def check_element_in_viewport(driver, locator):
    """
    Verifica si un elemento existe, está visible y cabe completamente
    dentro del ancho del viewport (ni se corta a la derecha ni queda
    fuera de pantalla).

    Devuelve un dict con el diagnóstico, o None si el elemento no existe
    en esta página (no todos los elementos aplican a todas las páginas).
    """
    try:
        el = driver.find_element(*locator)
    except NoSuchElementException:
        return None

    viewport_width = driver.execute_script("return window.innerWidth")
    location = el.location
    size = el.size
    is_displayed = el.is_displayed()
    dentro_horizontal = (location["x"] + size["width"]) <= viewport_width and location["x"] >= 0

    return {
        "existe": True,
        "visible": is_displayed,
        "dentro_horizontal": dentro_horizontal,
        "location": location,
        "size": size,
        "viewport_width": viewport_width,
    }


def generate_bug_report(bug_id, titulo, descripcion, entorno, pasos,
                         resultado_esperado, resultado_actual, evidencias,
                         sugerencia, severidad="Alta", prioridad="Alta"):
    """
    Genera un archivo Markdown con el reporte de defecto, siguiendo el
    formato profesional entregado por el profesor (ID, Clasificación,
    Descripción, Entorno de Prueba, Pasos para Reproducir, Resultado
    Esperado/Actual, Evidencias, Sugerencia de Corrección).
    """
    os.makedirs(BUG_REPORTS_DIR, exist_ok=True)
    filepath = os.path.join(BUG_REPORTS_DIR, f"{bug_id}.md")

    pasos_md = "\n".join(f"{i}. {p}" for i, p in enumerate(pasos, start=1))
    evidencias_md = "\n".join(f"- {e}" for e in evidencias)

    contenido = f"""# ID: [{bug_id}] – {titulo}

- **Proyecto:** OficiosPro / QuickApps Panamá — SauceDemo (Escenario 1)
- **Versión:** 1.0.0-Beta
- **Estado:** Nuevo
- **Asignado a:** Equipo de Frontend
- **Reportado por:** Suite automatizada (pytest + Selenium)
- **Fecha:** {datetime.now().strftime("%Y-%m-%d %H:%M")}

## 1. Clasificación
- **Severidad:** {severidad}
- **Prioridad:** {prioridad}

## 2. Descripción
{descripcion}

## 3. Entorno de Prueba
{entorno}

## 4. Pasos para Reproducir
{pasos_md}

## 5. Resultado Esperado
{resultado_esperado}

## 6. Resultado Actual
{resultado_actual}

## 7. Evidencias
{evidencias_md}

## 8. Sugerencia de Corrección
{sugerencia}
"""
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(contenido)

    return filepath
