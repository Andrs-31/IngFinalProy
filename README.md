# Escenario 1 — Automatización (Selenium) y Defectos — SauceDemo

Proyecto de pruebas automatizadas para `https://www.saucedemo.com/`, usando
**Page Object Model (POM)** con Python + Selenium + pytest, según el caso
de estudio "QuickApps".

## 📁 Estructura del proyecto

```
escenario1_saucedemo/
├── pages/                          # Page Objects (POM)
│   ├── login_page.py
│   ├── inventory_page.py
│   ├── cart_page.py
│   ├── checkout_step_one_page.py
│   ├── checkout_step_two_page.py
│   └── checkout_complete_page.py
├── tests/
│   ├── conftest.py                  # Fixtures del WebDriver (normal, móvil y factory multi-viewport)
│   ├── test_checkout_flow.py        # Flujo de compra parametrizado (4 usuarios) + validación de precio final
│   └── test_responsive_defects_exploration.py  # Reto de Defectos: exploración real de UI en 3 anchos de pantalla
├── requirements.txt
├── pytest.ini
└── README.md
```

## ⚙️ Requisitos previos

- Python 3.9 o superior
- Google Chrome instalado
- Conexión a internet (para descargar el ChromeDriver automáticamente
  la primera vez, vía `webdriver-manager`)

## 🚀 Instalación

```bash
# 1. Crear entorno virtual (recomendado)
python -m venv venv

# 2. Activar entorno virtual
# En Windows:
venv\Scripts\activate
# En Mac/Linux:
source venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt
```

## ▶️ Ejecución de las pruebas

Ejecutar **todas** las pruebas:

```bash
pytest
```

Ejecutar un archivo específico:

```bash
# Flujo de compra parametrizado (corre con los 4 usuarios de la tabla)
pytest tests/test_checkout_flow.py

# Solo con un usuario específico (usando el id del parametrize)
pytest tests/test_checkout_flow.py -k "standard_user"

# Reto de Defectos: exploración responsive en los 3 anchos de pantalla
pytest tests/test_responsive_defects_exploration.py

# Solo un viewport específico
pytest tests/test_responsive_defects_exploration.py -k "320px_gama_baja"
```

Ejecutar con más detalle en consola:

```bash
pytest -v -s
```

Al finalizar, se genera automáticamente **`report.html`** en la raíz del
proyecto (configurado en `pytest.ini`) con el resultado detallado de cada
prueba — ábrelo en el navegador para ver el reporte visual.

## 🧪 ¿Qué valida cada test?

| Archivo | Qué prueba | Relación con el caso de estudio |
|---|---|---|
| `test_checkout_flow.py` | Login → agregar productos → checkout → **Precio Final == Subtotal + Impuestos**, **parametrizado con los 4 usuarios** de la tabla de credenciales (`standard_user`, `problem_user`, `error_user`, `performance_glitch_user`) | "Punto clave" del enunciado (validar precio final) + demuestra la reutilización del mismo POM con distintos usuarios |
| `test_responsive_defects_exploration.py` | **Explora** (no asume) el sitio completo en modo responsive, en 3 anchos de pantalla distintos (320px, 360px, 375px), buscando overflow horizontal y botones fuera del viewport en cada página del flujo de compra | "Reto de Defectos": *"probar el sitio en modo responsive para **encontrar** problemas de UI"* — el bug del botón es solo el ejemplo del enunciado, no el resultado garantizado |

### Sobre los resultados esperados por usuario

- **`standard_user`** → debe pasar sin problema (happy path).
- **`problem_user`** y **`error_user`** → marcados con `xfail` (fallo esperado, no rompe la suite) porque tienen bugs públicamente documentados en SauceDemo que pueden bloquear el checkout. Si en tu ejecución **sí completan el flujo**, pytest los reporta como `XPASS` — es información válida igual, documenta que el defecto no se manifestó en esa corrida.
- **`performance_glitch_user`** → debe pasar, solo que más lento (por eso el `wait_until_loaded` usa timeout de 15s en vez del default).

### Sobre el Reto de Defectos (exploración responsive)

Esta prueba es **exploratoria de verdad**: no asume que el bug del enunciado existe, lo busca. Por cada viewport:

- Si **no encuentra nada** → el test pasa (`PASSED`) e imprime "Sitio responsive OK". Eso también es un resultado válido para el reporte: significa que el sitio real de SauceDemo maneja bien ese breakpoint.
- Si **encuentra un defecto real** (overflow horizontal o un botón fuera del viewport) → el test falla (`FAILED`) a propósito, y automáticamente genera:
  - Un screenshot en `debug_evidence/defecto_responsive_<viewport>.png`
  - Un reporte de bug completo en `bug_reports/SD-<VIEWPORT>.md`, con el mismo formato profesional que usó el profesor de ejemplo (Clasificación, Descripción, Entorno, Pasos, Resultado Esperado/Actual, Evidencias, Sugerencia de Corrección) — pero con datos reales capturados por Selenium, no inventados.

Esto es justo lo que pide el enunciado: **explorar y documentar lo que se encuentre**, sea lo que sea.

## 📝 Notas importantes

- Por defecto, los navegadores corren en **modo headless** (sin ventana
  visible), para que funcione en cualquier computadora sin configuración
  extra. Si quieres **ver el navegador mientras corre**, abre
  `tests/conftest.py` y comenta la línea:
  ```python
  options.add_argument("--headless=new")
  ```
- El test `test_boton_checkout_visible_en_movil` está diseñado para
  **fallar si el bug del botón sigue presente** — esa es la evidencia
  automatizada del defecto documentado en el reporte de bug `[SD-001]`
  (ver documento de reporte de resultados).
- `webdriver-manager` descarga el ChromeDriver correcto automáticamente
  la primera vez que corres las pruebas — no necesitas instalarlo a mano.

## 👤 Usuarios de prueba usados (SauceDemo)

| Usuario | Contraseña | Uso en este proyecto |
|---|---|---|
| `standard_user` | `secret_sauce` | Happy path — flujo de compra completo |
| `problem_user` | `secret_sauce` | Detección de imágenes rotas |
| `error_user` | `secret_sauce` | Detección de errores al interactuar con botones |
| `performance_glitch_user` | `secret_sauce` | Medición de latencia de carga |
