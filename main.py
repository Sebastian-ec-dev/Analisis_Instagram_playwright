from flask import Flask, render_template, request, jsonify
from playwright.sync_api import sync_playwright
import json
import time
from pathlib import Path
import google.generativeai as genai


app = Flask(__name__)
cookies = None

model = genai.GenerativeModel('gemini-3.1-flash-lite-preview')

def configurar_cookies():
    global cookies
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, args=['--start-maximized'])
            context = browser.new_context(
                viewport={"width": 1000, "height": 700},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )

            if Path("instagram_cookies.json").exists():
                cookies = json.loads(Path("instagram_cookies.json").read_text(encoding="utf-8"))
                browser.close()
                return {"status": True, "message": "✅ Sesión activa con cookies guardadas", "type": "cookies"}
            else:
                page = context.new_page()
                page.goto("https://www.instagram.com/", wait_until="networkidle")
                time.sleep(20)
                cookies = context.cookies()
                message = ""
                status = False
                if guardar_cookies():
                    message = "✅ Sesión activa con cookies guardadas"
                    status = True
                else:
                    message = "⚠️ No hay cookies guardadas o son inválidas"
                    status = False

                browser.close()
                return {"status": status, "message": message, "type": "cookies"}

    except Exception as e:
        print(f"Error: {e}")
        return {"status": "Error", "message": "❌ Error al verificar cookies", "type": "cookies"}

def guardar_cookies():
    try:
        global cookies

        # Convertimos a diccionario para verificar más fácil
        cookie_dict = {cookie['name']: cookie['value'] for cookie in cookies}

        # Cookies esenciales que DEBEN existir
        required_cookies = ['sessionid', 'ds_user_id', 'csrftoken']

        missing = [c for c in required_cookies if c not in cookie_dict]

        if missing:
            return False  # No guarda

        # Verificación extra: sessionid no debe estar vacío
        if not cookie_dict.get('sessionid') or len(cookie_dict['sessionid']) < 10:
            return False

        # Guardamos si todo esta bien
        Path("instagram_cookies.json").write_text(
            json.dumps(cookies, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

        return True

    except Exception as e:
        return False

def analizar_perfil(username, limit, filterPost, filterReel, abrirVentana, apikey):
    global cookies
    configuracion_post_reel = ""
    respuesta = []


    if(filterPost and filterReel):
        configuracion_post_reel = 'a[href*="/p/"], a[href*="/reel/"]'
    elif(filterReel):
        configuracion_post_reel = 'a[href*="/reel/"]'
    elif (filterPost):
        configuracion_post_reel = 'a[href*="/p/"]'

    for user in username:

        try:
            with sync_playwright() as p:

                browser = None

                if(abrirVentana):
                    browser = p.chromium.launch(headless=False, args=['--start-maximized'])

                else: 
                    browser = p.chromium.launch(headless=True)
                    
                context = browser.new_context(
                    viewport={"width": 1200, "height": 1080},
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                )
                
                context.add_cookies(cookies)
                page = context.new_page()
                
                page.goto(f"https://www.instagram.com/{user}/", wait_until="domcontentloaded")
                time.sleep(8)


                # ==================== SCROLL PARA CARGAR PUBLICACIONES ====================
                loaded_posts = 0

                for i in range(limit):
                    # Scroll hacia abajo
                    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    time.sleep(3)
                    
                    # Contar cuántos posts se han cargado
                    current_posts = page.locator(configuracion_post_reel).count()
                    
                    if current_posts >= limit:
                        break
                        
                    # Scroll adicional hacia arriba y abajo para forzar carga
                    page.evaluate("window.scrollBy(0, -400)")
                    time.sleep(1)


                # ==================== EXTRAEMOS LA INFORMACIÓN DEL PERFIL ====================

                profile_data = {
                    "total_posts": "N/A",
                    "followers": "N/A",
                    "following": "N/A",
                }

                selectors = {
                    "total_posts": {
                        "Lista": [
                            'span:has-text("publicaciones") span span', # No tiene enlace asi que buscamos el texto "publicaciones" y luego el span dentro
                            'span:has-text("posts") span span',
                        ],

                        "Type": "span"                 
                    },
                    
                    
                    "followers":{

                        "Lista": [
                            'a[href*="followers"] span[title]', # Tiene titulo para buscar
                        ],

                        "Type": "title"   
                    },
                    
                    "following": {
                        "Lista": [
                            'a[href*="following"] span span', # No tiene titulo entonces se saca por el span
                        ],
                        "Type": "span"
                    },

                }


                for key, sel_info in selectors.items():
                    for sel_list in sel_info["Lista"]:
                        try:
                            lectura_pagina = page.locator(sel_list).all() # Extrae todo lo que coincida con el selector
                            for elemento in lectura_pagina: # Leemos todas las coincidencias del selector (a veces hay más de uno)
                                if(sel_info["Type"] == "title"):
                                    title = elemento.get_attribute("title")
                                    if title:
                                        profile_data[key] = title
                                        break
                                if(sel_info["Type"] == "span"):
                                    text = elemento.inner_text().strip()
                                    if text:
                                        profile_data[key] = text
                                        break
                                

                        except Exception as e:
                            print(f"Error con selector {sel_list}: {e}")




                # ==================== EXTRAER PUBLICACIONES ====================
                post_links = page.locator(configuracion_post_reel).all()[:limit]
                
                posts_data = []
                for i, post in enumerate(post_links, 1):
                    try:
                        href = post.get_attribute('href')
                        post_url = f"https://www.instagram.com{href}" if href else ""
                        
                        # Obtener imagen
                        img = post.locator('img').first
                        image_url = img.get_attribute('src') if img.count() > 0 else ""

                        # Obtenemos la descripcion de la imagen
                        descripcion = img.get_attribute('alt') if img.count() > 0 else ""


                        post.hover()
                        page.wait_for_timeout(1000)

                        likes = "0"
                        comments = "0"

                        try:
                            overlay = post.locator('ul li')
                            items = overlay.all()

                            if len(items) >= 2:
                                likes = items[0].inner_text()
                                comments = items[1].inner_text()

                        except:
                            pass

                        posts_data.append({
                            "post_url": post_url,
                            "image_url": image_url,
                            "descripcion": descripcion,
                            "likes": likes,
                            "comments": comments,
                            "type": "reel" if "/reel/" in post_url else "post"
                        })
                    except:
                        continue

                browser.close()

                respuesta.append( {
                    "username": user,
                    "total_posts": profile_data["total_posts"],
                    "followers": profile_data["followers"],
                    "following": profile_data["following"],
                    "posts": posts_data
                })

        except Exception as e:
            print(f"Error grave en analizar_perfil: {e}")
            return jsonify({"status": "error", "message": f"Error: {str(e)}"})

    if(len(apikey) > 0):
        return analisis_ia(respuesta, apikey)
    else:
        return jsonify(respuesta)

def analisis_ia(analisis_perfil, apikey):

    genai.configure(api_key=apikey)


    for perfil in analisis_perfil:

        filtro_post = []
        for post in perfil["posts"]:
            filtro_post.append({
                "descripcion": post["descripcion"],
                "likes": post["likes"],
                "comments": post["comments"],
                "type": post["type"]
            })
          
        prompt = f"""
            Eres un experto analista de redes sociales especializado en Instagram. 
            Analiza el siguiente perfil y sus publicaciones recientes y responde de forma clara y concisa:

            Usuario: {perfil['username']}
            Total de posts: {perfil['total_posts']}
            Seguidores: {perfil['followers']}
            Siguiendo: {perfil['following']}

            Publicaciones:
            {json.dumps(filtro_post, indent=2, ensure_ascii=False)}
            """

        try:
            # Uso de la librería oficial (mucho más limpio que requests)
            response = model.generate_content(prompt)
            
            # Guardamos el análisis dentro del perfil para devolverlo
            perfil["analisis"] = response.text
            
        except Exception as e:
            perfil["analisis"] = "Error en el análisis"
    
    return jsonify(analisis_perfil) 

    



@app.route('/')
def home():
    config = configurar_cookies()
    return render_template('index.html', **config)


@app.route('/action', methods=['POST'])
def action():
    data = request.json
    action_type = data.get('action')
    username = data.get('usernames')
    limit = int(data.get('limit'))
    filterPost = data.get('filterPost')
    filterReel = data.get('filterReel')
    abrirVentana = data.get("abrirVentana");
    apikey = data.get("apiKey")

    if(action_type == "cookies"):
        cookie_file = Path("instagram_cookies.json")
       
        if cookie_file.exists():
            cookie_file.unlink()        # Eliminamos el archivo de cookies para forzar nuevo login
        
        config = configurar_cookies()
        return jsonify(config)

    if(action_type == "analizar_perfil"):
       return analizar_perfil(username, limit, filterPost, filterReel, abrirVentana, apikey)
  

if __name__ == '__main__':
    app.run(debug=True, port=5000)