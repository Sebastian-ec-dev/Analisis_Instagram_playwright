# Estrategia Anti-Bloqueo y Documentación del Proceso de Scraping en Instagram

## 1. Objetivo del Proyecto

Desarrollar un script de web scraping sobre perfiles públicos de Instagram, permitiendo extraer información del perfil y publicaciones recientes.

Instagram es una aplicación basada en **renderizado dinámico con JavaScript**, por lo que el contenido no está disponible inmediatamente en el HTML inicial.

---

## 2. Estrategia para Minimizar Bloqueos

### 2.1 Persistencia de Sesión

Se implementa un mecanismo de autenticación basado en cookies:

- Login manual inicial
- Almacenamiento en archivo (`instagram_cookies.json`)
- Reutilización en futuras ejecuciones

Esto permite:

- Evitar múltiples inicios de sesión
- Mantener una identidad consistente
- Reducir alertas de comportamiento sospechoso

---

### 2.2 Emulación de Navegador Real

Se utiliza Playwright con Chromium para:

- Ejecutar JavaScript real
- Simular un navegador completo
- Acceder al DOM renderizado

Configuraciones clave:

- User-Agent realista
- Tamaño de ventana estándar
- Posibilidad de ejecución no headless

---

### 2.3 Simulación de Comportamiento Humano

Se implementan acciones que imitan el uso real:

- Scroll progresivo
- Interacción con elementos (`hover`)
- Extracción tras eventos visibles

Esto evita:

- Patrones repetitivos
- Acceso instantáneo a datos
- Comportamientos típicos de bots

---

## 3. Gestión de Tiempos y Sincronización

La correcta sincronización es uno de los elementos más críticos del sistema, debido a que Instagram carga contenido de forma asíncrona.

Se utilizan tres mecanismos principales:

---

### 3.1 `wait_until="domcontentloaded"`

```python
page.goto(url, wait_until="domcontentloaded")
```

**¿Qué hace?**

Este método espera a que el navegador haya cargado y parseado completamente el HTML inicial del documento (DOM), sin esperar a recursos adicionales como imágenes, scripts secundarios o peticiones.

**¿Por qué se utiliza?**

- Permite iniciar el scraping tan pronto como la estructura base está disponible
- Reduce tiempos de espera innecesarios
- Es suficiente cuando los elementos principales ya existen en el DOM

**Limitación:**

- No garantiza que los datos dinámicos estén cargados

---

### 3.2 `time.sleep(...)`

```python
time.sleep(...)
```

**¿Qué hace?**

Detiene la ejecución del script durante un periodo de tiempo definido, independientemente del estado del navegador.

**¿Por qué se utiliza?**

- Permitir que el contenido dinámico termine de renderizarse
- Dar tiempo a que se carguen publicaciones tras el scroll
- Simular pausas naturales de un usuario

**Ventajas:**

- Simple de implementar
- Útil cuando no hay eventos claros a esperar

**Desventajas:**

- No es inteligente: no detecta si el contenido ya ha sido cargado
- Puede introducir demoras innecesarias

---

### 3.3 `wait_for_timeout(...)`

```python
page.wait_for_timeout(...)
```

**¿Qué hace?**

Pausa la ejecución dentro del contexto del navegador, permitiendo que eventos internos del DOM se completen.

**¿Por qué es importante?**

A diferencia de `time.sleep`, este método:

- Está sincronizado con el navegador
- Permite que animaciones y eventos JavaScript se ejecuten correctamente
- Es más adecuado tras interacciones como `hover()`

Esto permite que:

- Aparezcan overlays dinámicos
- Se muestren likes y comentarios
- El DOM refleje la información visible al usuario

---

### 3.4 Integración de los Métodos

La estrategia no usa un solo tipo de espera, sino una combinación:

- `domcontentloaded` → disponibilidad estructural
- `time.sleep` → estabilización general
- `wait_for_timeout` → sincronización de eventos

Esto permite:

- Mayor estabilidad en la extracción
- Menor probabilidad de errores
- Comportamiento más natural

---

### 3.5 Justificación de la Estrategia de Espera

No se utiliza `networkidle` como condición de espera principal debido a que Instagram mantiene solicitudes activas constantes en segundo plano (tracking, analytics, polling), lo que puede provocar bloqueos innecesarios en la ejecución.

Por ello, se opta por:

- `domcontentloaded` para iniciar rápidamente
- Esperas controladas para contenido dinámico
- Sincronización basada en interacción (hover, scroll)

Este enfoque es más eficiente y adaptable a aplicaciones SPA modernas.

---

## 4. Lógica del Proceso de Scraping

El sistema sigue una secuencia estructurada:

### Paso 1: Autenticación

- Cargar cookies si existen
- En caso contrario, realizar login manual

### Paso 2: Acceso al perfil

- Navegar a la URL del usuario
- Esperar carga del DOM

### Paso 3: Preparación del contenido

- Realizar scroll progresivo
- Forzar carga de publicaciones

### Paso 4: Extracción del perfil

- Nombre de usuario
- Seguidores
- Seguidos
- Número de publicaciones

Se utilizan múltiples selectores para cada dato, debido a la variabilidad del DOM.

---

### Paso 5: Extracción de publicaciones

Para cada publicación:

1. Localizar elemento en el DOM
2. Extraer:
   - URL
   - Imagen (`src`)
   - Descripción (`alt`)

3. Ejecutar `hover()`
4. Esperar aparición del overlay
5. Extraer:
   - Likes
   - Comentarios

---

### Paso 6: Manejo de errores

- Cada publicación se procesa individualmente
- Uso de `try/except`
- Fallos parciales no detienen el proceso

---

### Paso 7: Salida de datos

- Estructura en formato JSON
- Posible integración con sistemas externos (ej. IA)

---

## 5. Interfaz Web (templates/index.html)

- **Tecnologías:** Tailwind CSS para UI moderna, Marked.js para renderizar Markdown del análisis IA.
- **Funcionalidades:**
  - Botón para gestionar cookies (login manual).
  - Sistema de "chips" para agregar múltiples usernames.
  - Controles: Filtros (Posts/Reels), límite de posts (1-20), checkbox para abrir navegador visible.
  - Campo para Google Gemini API Key.
  - Visualización de estado, resultados en tarjetas, y análisis IA formateado.
- **Flujo:** JavaScript envía POST con los parámetros; actualiza UI dinámicamente.

## 6. Análisis con Inteligencia Artificial (Google Gemini)

**Implementación en `analisis_ia()`:**

- Modelo utilizado: `gemini-3.1-flash-lite-preview` (rápido y económico).
- **Proceso:**
  1. Tras scraping exitoso, si se proporciona `apikey`, se filtra la data (descripciones, likes, comments, tipo).
  2. Se construye un prompt detallado y contextualizado como experto en redes sociales.
  3. `model.generate_content(prompt)` genera el análisis.
  4. El resultado se añade al objeto JSON bajo la clave `"analisis"`.
- **Ventajas:** Proporciona insights automáticos sobre engagement, patrones de contenido, audiencia, sugerencias de mejora, etc.
- **Configuración:** Obtén tu API Key gratuita en [Google AI Studio](https://aistudio.google.com/app/apikey).

**Ejemplo de Prompt (simplificado):**

```python
prompt = f"""
Eres un experto analista de redes sociales especializado en Instagram.
Analiza el siguiente perfil y sus publicaciones recientes...
"""
```

## 7. Desafíos Encontrados

### 7.1 Renderizado dinámico (SPA)

**Problema:**
El contenido no está en el HTML inicial.

**Solución:**
Uso de Playwright para ejecutar JavaScript y esperar el DOM.

---

### 7.2 Lazy Loading

**Problema:**
Las publicaciones se cargan al hacer scroll.

**Solución:**
Scroll progresivo controlado + pausas.

---

### 7.3 Datos ocultos (likes/comentarios)

**Problema:**
Solo visibles mediante interacción.

**Solución:**
Uso de `hover()` + espera sincronizada.

---

### 7.4 Cambios en el DOM

**Problema:**
Instagram modifica frecuentemente sus selectores.

**Solución:**
Uso de múltiples selectores.

---

### 7.5 Sincronización de eventos

**Problema:**
Los datos pueden ser leídos antes de que el DOM esté completamente actualizado.

**Solución:**
Uso combinado de `domcontentloaded`, `time.sleep` y `wait_for_timeout` para garantizar consistencia en la extracción.

---

## 8. Conclusión

El sistema desarrollado demuestra un enfoque práctico y adaptado al scraping moderno en aplicaciones web dinámicas.

Se implementa:

- Automatización mediante navegador real
- Control preciso de tiempos y sincronización
- Simulación de comportamiento humano
- Estrategias para reducir detección

Además, se identifican y resuelven desafíos reales como el renderizado dinámico, lazy loading y cambios en el DOM.

El resultado es una solución funcional, robusta y alineada con los requisitos del proyecto, evidenciando comprensión tanto técnica como práctica del proceso de web scraping en entornos protegidos.
