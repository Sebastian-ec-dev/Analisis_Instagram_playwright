# Instagram Profile Scraper con Flask + Playwright

Herramienta web para analizar perfiles públicos de Instagram: extrae datos del perfil (publicaciones, seguidores, seguidos) y publicaciones/reels recientes mediante automatización de navegador con **Playwright** y una interfaz sencilla con **Flask**.

---

## 🚀 Características

- Login persistente mediante cookies (`instagram_cookies.json`)
- Soporte para análisis de **múltiples usuarios** en una sola ejecución
- Filtros flexibles: solo Posts, solo Reels o ambos
- Extracción rica: URL del post/reel, imagen, descripción (`alt`), likes y comentarios
- Modo visible (`headless=False`) para depuración o modo headless para automatización
- Análisis opcional con **Google Gemini AI** (gemini-3.1-flash-lite-preview)

---

## 🏗️ Arquitectura del Proyecto

```mermaid
flowchart TB
    subgraph Frontend["Frontend"]
        UI["Web UI<br/>(Flask + Tailwind CSS)"]
    end

    subgraph Backend["Backend"]
        Flask["Flask App"]
        PW["Playwright Automation"]
    end

    subgraph Storage["Storage"]
        Cookies["instagram_cookies.json"]
    end

    subgraph External["External Services"]
        IG["Instagram.com"]
        Gemini["Google Gemini AI<br/>(opcional)"]
    end

    UI --> Flask
    Flask --> PW
    PW --> IG
    Flask --> Cookies
    Flask --> Gemini
```

## 🔄 Flujo General del Proceso

```mermaid
flowchart TD
    A[Inicio de la aplicación] --> B{¿Cookies válidas?}

    B -->|Sí| C[Análisis de Perfil]
    B -->|No| D[Login Manual + Guardar Cookies]

    D --> C
    C --> E[Scroll para cargar publicaciones]
    E --> F[Extraer datos del perfil como seguidores, siguiendo, posts]
    F --> G[Extraer posts y reels]
    G --> H{¿API Key de Gemini proporcionada?}

    H -->|Sí| I[Análisis con IA Gemini]
    H -->|No| J[Devolver datos en JSON]

    I --> J
    J --> K[Mostrar resultados en la interfaz web]
```

## 🔄 Flujo de Login (Cookies)

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant App as Flask App
    participant File as instagram_cookies.json

    User->>App: Accede a http://127.0.0.1:5000
    App->>File: Verificar cookies
    alt Cookies válidas
        File-->>App: Sesión activa
    else Cookies no existen o inválidas
        App->>Browser: Abrir navegador visible
        Browser->>Instagram: Ir a instagram.com
        Note over User,Browser: Usuario inicia sesión manualmente
        Browser-->>App: Obtener cookies
        App->>File: Guardar cookies (sessionid, ds_user_id, csrftoken)
    end
```

## 🧩 Lógica de Scraping (Desarrollo Individual)

El scraper está diseñado para lidiar con la naturaleza dinámica y cambiante de Instagram:

1. Configuración dinámica de selectores según filtros (Posts/Reels)
2. Scroll inteligente con combinación de scrollTo + scrollBy para forzar lazy-loading
3. Múltiples selectores fallback para extraer métricas del perfil (followers, following, posts)
4. Hover + espera para revelar stats de likes/comentarios en la cuadrícula
5. Manejo robusto de errores por post y por usuario

```mermaid
flowchart LR
    A[Página del perfil]
    --> B[Loop de Scroll hasta el límite configurado]

    B --> C[Seleccionar posts/reels con locator CSS]
    C --> D[Extraer: URL, imagen, texto alt]
    D --> E[Hover sobre cada publicación]
    E --> F[Extraer likes y comentarios del overlay]
    F --> G[Guardar en lista de posts]
    G --> H[Extraer métricas del perfil]
```

## 📋 Requisitos

```bash
pip install flask playwright google-generativeai
playwright install chromium
```

## ⚙️ Cómo Usar

1. Clona el repositorio
2. Instala las dependencias: pip install -r requirements.txt
3. playwright install chromium
4. Ejecuta la aplicación: python main.py
5. Abre tu navegador en: http://127.0.0.1:5000
6. En la primera ejecución se abrirá el navegador para que inicies sesión manualmente en Instagram y se guarden las cookies.
7. Una vez guardadas las cookies, podrás analizar perfiles directamente.

## Funcionalidades de la interfaz:

1. Agrega múltiples usuarios (presiona Enter)
2. Selecciona filtros (Posts / Reels)
3. Opción de abrir ventana visible
4. Campo para pegar tu API Key de Google Gemini (opcional)

## 📁 Estructura del Proyecto

```bash
/
├── main.py # Aplicación principal (Flask + Playwright)
├── instagram_cookies.json # Cookies de sesión (¡NO subir a Git!)
├── templates/
│ └── index.html # Interfaz web
├── README.md
└── requirements.txt
└── documentacion.md  # Documentación técnica detallada
```

## ⚠️ Advertencias Importantes

1. Instagram cambia frecuentemente su estructura HTML → los selectores pueden dejar de funcionar.
2. Usa la herramienta con moderación para evitar bloqueos.
3. No compartas el archivo instagram_cookies.json.

## 📄 Documentación Técnica

Para una explicación detallada de:

- Estrategia anti-bloqueo
- Gestión de tiempos y sincronización
- Lógica completa del scraping
- Desafíos encontrados y soluciones aplicadas

Revisar el archivo:

➡️ `documentacion.md`
