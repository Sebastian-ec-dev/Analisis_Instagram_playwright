# Instagram Profile Scraper con Flask + Playwright

Herramienta web para analizar perfiles de Instagram: extrae datos del perfil (publicaciones, seguidores, seguidos) y publicaciones/reels recientes usando **Flask** y **Playwright**.

---

## 🚀 Características

- Login persistente con cookies guardadas en `instagram_cookies.json`
- Análisis de múltiples usuarios en una sola ejecución
- Filtros: solo Posts, solo Reels o ambos
- Extracción detallada: URL, imagen, descripción (alt), likes y comentarios
- Modo visible (para depuración) o headless (para automatización)

---

## 📋 Requisitos

```bash
pip install flask playwright
playwright install chromium
```

---

## ⚙️ Cómo Usar

Al iniciar la aplicación se configura automáticamente las cookies. En el primer uso se abre el navegador visible para que inicies sesión manualmente en Instagram.

---

## 🎮 Configuración Completa de Playwright

### 1. Lanzamiento del Navegador

```python
# Configuración de cookies (login)
browser = p.chromium.launch(
    headless=False,
    args=['--start-maximized']
)

# Análisis de perfiles
if abrirVentana:
    browser = p.chromium.launch(headless=False, args=['--start-maximized'])
else:
    browser = p.chromium.launch(headless=True)
```

**Explicación de parámetros:**

- **`headless=False`**: Abre el navegador con interfaz gráfica (visible). Ideal para login manual y depuración.
- **`headless=True`**: Ejecuta en segundo plano (sin ventana). Más rápido y eficiente para producción o ejecuciones automáticas.
- **`--start-maximized`**: Abre el navegador maximizado (pantalla completa).  
  **¿Para qué sirve?** Instagram carga más contenido según el tamaño de la ventana. Maximizarla simula mejor un usuario real, mejora el lazy-loading y facilita la visualización durante la depuración.

### 2. Creación del BrowserContext y Página

```python
context = browser.new_context(
    viewport={"width": 1200, "height": 1080},
    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
)

page = context.new_page()
```

- **`viewport`**: Define el tamaño visible de la página (1200×1080 px). Un tamaño grande ayuda a que Instagram cargue más publicaciones por scroll.
- **`user_agent`**: Simula un navegador Chrome real en Windows para reducir detección.
- **`page = context.new_page()`**: Crea una nueva página (pestaña) dentro del contexto.

### 3. Navegación a Instagram (Login)

```python
page.goto("https://www.instagram.com/", wait_until="networkidle")
time.sleep(20)  # Tiempo adicional para login manual
```

**`wait_until="networkidle"`**: Espera hasta que la red esté inactiva (no más de 2 conexiones durante 500 ms).  
Es la opción más estable para el login porque Instagram carga muchos recursos dinámicos, scripts y solicitudes AJAX.

### 4. Configuración Dinámica de Selectores para Posts y Reels

```python
if (filterPost and filterReel):
    configuracion_post_reel = 'a[href*="/p/"], a[href*="/reel/"]'
elif (filterReel):
    configuracion_post_reel = 'a[href*="/reel/"]'
elif (filterPost):
    configuracion_post_reel = 'a[href*="/p/"]'
```

Este bloque genera el selector CSS según los filtros del usuario:

- Ambos → Posts (`/p/`) y Reels (`/reel/`)
- Solo Reels
- Solo Posts

### 5. Extracción de Datos del Perfil

```python
selectors = {
    "total_posts": {
        "Lista": [
            'span:has-text("publicaciones") span span'   # Busca por texto porque no tiene enlace directo
        ],
        "Type": "span"
    },
    "followers": {
        "Lista": [
            'a[href*="followers"] span[title]'           # Extrae del atributo title
        ],
        "Type": "title"
    },
    "following": {
        "Lista": [
            'a[href*="following"] span span'             # Extrae del span interno
        ],
        "Type": "span"
    },
}
```

Cada clave tiene una lista de selectores alternativos y un `"Type"` que indica cómo extraer el valor (`inner_text()` o `get_attribute("title")`).

### 6. Estrategia de Scroll (Infinite Scroll)

```python
for i in range(limit):
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    time.sleep(3)

    # Scroll adicional para forzar carga de lazy-loading
    page.evaluate("window.scrollBy(0, -400)")
    time.sleep(1)
```

Esta técnica simula el comportamiento humano para cargar más publicaciones en perfiles con scroll infinito.

**Carga del perfil principal:**

```python
page.goto(f"https://www.instagram.com/{user}/", wait_until="domcontentloaded")
```

**`wait_until="domcontentloaded"`**: Espera solo a que el DOM principal esté cargado. Es más rápido que `networkidle` y suficiente cuando luego se hace scroll manual.

---

## 📁 Estructura del Proyecto

```
/
├── app.py                    # Código principal (Flask + Playwright)
├── instagram_cookies.json    # Cookies de sesión (¡NO subir a Git!)
├── templates/
│   └── index.html
└── README.md
```

---

## ⚠️ Advertencias y Mejores Prácticas con Playwright

- Instagram cambia frecuentemente su HTML y selectores → el scraper puede romperse.
- Evita ejecuciones muy rápidas o masivas para prevenir bloqueos o shadowban.
- Combina `wait_until` con `time.sleep()` y scrolls manuales para mayor estabilidad.
- Usa `headless=False` + `--start-maximized` solo durante pruebas.
- En producción prefiere `headless=True`.

---

## 🚀 Cómo Ejecutar

```bash
python app.py
```

Abre tu navegador en: **http://127.0.0.1:5000**
