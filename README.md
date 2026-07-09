# Escenario 1 — Automatización (Selenium) y Defectos, SauceDemo

Pruebas automatizadas para `https://www.saucedemo.com/`, hechas con Page Object Model
(POM) en Python + Selenium + pytest, siguiendo el caso de estudio "QuickApps".

## Estructura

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
│   ├── conftest.py                  # fixtures del WebDriver (normal, móvil y factory multi-viewport)
│   ├── test_checkout_flow.py        # flujo de compra parametrizado (4 usuarios) + validación de precio final
│   └── test_responsive_defects_exploration.py  # exploración responsive en 3 anchos de pantalla
├── requirements.txt
├── pytest.ini
└── README.md
```

## Antes de correr esto necesitas

- Python 3.9+
- Chrome instalado
- Internet (la primera vez descarga el ChromeDriver solo, con webdriver-manager)

## Instalación

```bash
# entorno virtual (recomendado, pero si ya tienes uno tuyo no hay drama)
python -m venv venv

# activarlo
venv\Scripts\activate

# dependencias
pip install -r requirements.txt
```

## Cómo correr las pruebas

Todo junto:

```bash
pytest
```

Un archivo puntual:

```bash
# el flujo de compra, corre con los 4 usuarios de una
pytest tests/test_checkout_flow.py

# si solo quiero ver un usuario en particular
pytest tests/test_checkout_flow.py -k "standard_user"

# la parte de exploración responsive
pytest tests/test_responsive_defects_exploration.py

# un viewport nada más
pytest tests/test_responsive_defects_exploration.py -k "320px_gama_baja"
```

Con más detalle en pantalla:

```bash
pytest -v -s
```

Al terminar se genera `report.html` en la raíz del proyecto (ya está configurado
en el pytest.ini), ábrelo en el navegador y ahí queda todo bonito y visual.

## Qué prueba cada archivo

**`test_checkout_flow.py`** — hace login, agrega productos, pasa por el checkout
completo y al final valida que Precio Final == Subtotal + Impuestos. Lo parametricé
con los 4 usuarios de la tabla de abajo para no repetir el mismo test cuatro veces
y de paso demostrar que el mismo POM sirve para todos.

**`test_responsive_defects_exploration.py`** — esto es la parte del Reto de Defectos.
Ojo, este test no asume que el bug de "el botón queda tapado" existe, lo va a buscar
de verdad recorriendo cada pantalla del flujo en 3 anchos distintos (320px, 360px,
375px) y revisando si hay overflow horizontal o botones que quedan fuera del viewport.
El bug del enunciado es solo un ejemplo de lo que podría aparecer, no el resultado
obligado.

### Sobre los usuarios y qué esperar de cada uno

- `standard_user` → tiene que pasar sin drama, es el happy path.
- `problem_user` y `error_user` → los marqué como `xfail` (falla esperada) porque
  tienen bugs ya documentados en SauceDemo que a veces trancan el checkout. Si en tu
  corrida sí logran completar el flujo, pytest lo va a mostrar como `XPASS`, y eso
  también sirve como dato: significa que en esa corrida particular el bug no se
  manifestó.
- `performance_glitch_user` → pasa igual, nada más que tarda más en cargar (por eso
  el `wait_until_loaded` le puse timeout de 15s en vez del que usan los demás).

### Sobre la exploración responsive

Este test de verdad explora, no da por hecho que el defecto está ahí. En cada
viewport:

- Si no encuentra nada raro → pasa (`PASSED`) e imprime "Sitio responsive OK".
  También es un resultado válido, quiere decir que ese breakpoint está bien en
  SauceDemo.
- Si encuentra algo (overflow horizontal, botón fuera del viewport) → el test
  falla a propósito y de una vez genera:
  - screenshot en `debug_evidence/defecto_responsive_<viewport>.png`
  - un reporte del bug en `bug_reports/SD-<VIEWPORT>.md`, con el mismo formato que
    usó el profesor de ejemplo (Clasificación, Descripción, Entorno, Pasos,
    Resultado Esperado/Actual, Evidencias, Sugerencia de Corrección), pero con
    datos reales sacados por Selenium, nada inventado.

## Notas sueltas

- Por default los navegadores corren en modo headless (sin ventana), para que
  corra en cualquier máquina sin configurar nada extra. Si quieres ver el
  navegador mientras corre, abre `tests/conftest.py` y comenta esta línea:
  ```python
  options.add_argument("--headless=new")
  ```
- `test_boton_checkout_visible_en_movil` está pensado para fallar si el bug del
  botón sigue ahí — es la evidencia automatizada del defecto que documenté en
  `[SD-001]` (está en el doc de resultados).
- webdriver-manager se encarga del ChromeDriver la primera vez que corres algo,
  no hay que instalar nada a mano.

## Usuarios de prueba (SauceDemo)

| Usuario | Contraseña | Para qué lo uso |
|---|---|---|
| `standard_user` | `secret_sauce` | happy path, flujo completo |
| `problem_user` | `secret_sauce` | detectar imágenes rotas |
| `error_user` | `secret_sauce` | detectar errores al interactuar con botones |
| `performance_glitch_user` | `secret_sauce` | medir latencia de carga |
