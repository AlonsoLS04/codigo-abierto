# -*- coding: utf-8 -*-
"""
CÓDIGO ABIERTO — Generador semanal (sitio estático completo)

Publica en docs/ un sitio autónomo en GitHub Pages:
  docs/index.html            -> LANDING (hero, temas, tips, últimas ediciones, sobre mí)
  docs/archivo.html          -> archivo de todas las ediciones agrupado por mes
  docs/ediciones/NNN.html    -> cada edición, archivada para siempre
  docs/ediciones/NNN.json    -> contenido completo en JSON
  docs/index.json            -> historial ligero de todas las ediciones

Sin frameworks, sin build, sin dependencias de terceros para servir.
"""

import os
import re
import sys
import time
import json
import html
import datetime
import requests
import feedparser
from pathlib import Path
from zoneinfo import ZoneInfo

# ---------------------------------------------------------------- CONFIG ----

RAIZ = Path(__file__).parent
DIR_DOCS = RAIZ / "docs"
DIR_EDICIONES = DIR_DOCS / "ediciones"
ARCHIVO_INDEX = DIR_DOCS / "index.json"
ARCHIVO_ESPECIALES = DIR_DOCS / "especiales.json"   # ediciones fuera del calendario

URL_BASE = "https://alonsols04.github.io/codigo-abierto"

# Suscripción por correo con Buttondown (épica 5). El username es público (va en la URL del
# formulario); la clave de la API NO va aquí: es el secreto BUTTONDOWN_API_KEY de Actions.
# Mientras el username esté vacío, el formulario avisa que las suscripciones abren pronto.
BUTTONDOWN_USUARIO = "codigo-abierto"
URL_SUSCRIPCION = (f"https://buttondown.com/api/emails/embed-subscribe/{BUTTONDOWN_USUARIO}"
                   if BUTTONDOWN_USUARIO else "")
API_BUTTONDOWN = "https://api.buttondown.com/v1/emails"

# Política de privacidad (HU-7.2, Ley 29733 y DS 016-2024-JUS). El correo de contacto lo decide
# el PO: mientras esté vacío, la página indica escribir por LinkedIn para ejercer los derechos.
RESPONSABLE = "Alonso Llaja"
CONTACTO_PRIVACIDAD = ""
PRIVACIDAD_VIGENTE = "2026-12-08"

# Tus redes (HU-4.2: solo LinkedIn y GitHub; una red con "#" no se muestra)
REDES = [
    ("LinkedIn", "https://www.linkedin.com/in/alonsollaja"),
    ("GitHub", "https://github.com/alonsols04"),
]

FEEDS = [
    "https://techcrunch.com/feed/",
    "https://www.theverge.com/rss/index.xml",
    "https://www.xataka.com/feedburner.xml",
    "https://hipertextual.com/feed",
    "https://www.marketingdirecto.com/feed",
    # --- Análisis de datos ---
    "https://www.kdnuggets.com/feed",
    "https://towardsdatascience.com/feed",
    "https://www.analyticsvidhya.com/feed/",
]

# Fuentes centradas en automatizacion, RPA y transformacion de procesos.
# La seccion de automatizacion solo admite casos reales, asi que necesita mas
# material: de estos feeds se leen mas titulares que del resto.
# Si alguno aparece con 0 entradas en el log dos semanas seguidas, quitalo.
FEEDS_AUTOMATIZACION = [
    "https://zapier.com/blog/feeds/latest/",
    "https://blog.n8n.io/rss/",
    "https://www.uipath.com/blog/rss.xml",
    "https://devblogs.microsoft.com/powerplatform/feed/",
    "https://www.cio.com/feed/",
    "https://www.computerweekly.com/rss/IT-management.xml",
]

MAX_ITEMS_AUTOMATIZACION = 12

# Fuentes de Latinoamérica y Centroamérica (HU-8.1), probadas desde GitHub Actions el
# 2026-12-06 (PR #46). Google News trae hasta 100 entradas por país: se leen pocas de cada
# una para no inflar el prompt. Sus noticias llegan a Gemini marcadas con [LATAM].
_GOOGLE_NEWS = ("https://news.google.com/rss/search?hl=es-419&gl={pais}&ceid={pais}:es-419&q="
                "(%22inteligencia+artificial%22+OR+IA)+(empresa+OR+banco+OR+implementa+OR+startup)"
                "+when:7d")
PAISES_LATAM = ["PE", "EC", "CO", "CL", "MX", "AR",      # Sudamérica y México
                "GT", "CR", "PA", "SV", "HN", "DO"]      # Centroamérica y el Caribe
FEEDS_LATAM = [_GOOGLE_NEWS.format(pais=p) for p in PAISES_LATAM] + [
    "https://www.bloomberglinea.com/arc/outboundfeeds/rss/category/tecnologia/?outputType=xml",
    "https://www.infobae.com/arc/outboundfeeds/rss/category/tecno/?outputType=xml",
    "https://expansion.mx/rss/tecnologia",
    "https://www.xataka.com.mx/feedburner.xml",
    "https://elcomercio.pe/arc/outboundfeeds/rss/category/tecnologia/?outputType=xml",
    "https://dplnews.com/feed/",
    "https://iupana.com/feed/",
    "https://latamlist.com/feed/",
    "https://ecosistemastartup.com/feed/",
    "https://www.portafolio.co/rss/innovacion",
]
MAX_ITEMS_LATAM = 4
# Algunos medios (Google News, Arc) responden vacío sin un User-Agent de navegador
AGENTE_FEEDS = "Mozilla/5.0 (CodigoAbierto feed check)"

MAX_ITEMS_POR_FEED = 8
# Cuántas ediciones se muestran en la portada; el resto vive en archivo.html
EDICIONES_EN_PORTADA = 4
# Modelos de Gemini en orden; el resto son respaldo. Se pueden cambiar sin tocar
# el código con la variable GEMINI_MODEL (lista separada por comas, como en el
# bot de Vuelto). "gemini-3-flash" salió de la lista: Gemini responde 404 (BUG-2).
MODELOS_POR_DEFECTO = "gemini-3.5-flash,gemini-3.1-flash-lite"
# Esperas ante Gemini saturado (503, 500, timeout). Antes eran 5 s y el script se
# rendía en menos de un minuto (ediciones perdidas del 5, 19 y 26 de oct, BUG-2).
ESPERAS_SEG = [30, 60, 120]
REINTENTOS = len(ESPERAS_SEG) + 1
ESPERA_JSON_SEG = 5        # respuesta con JSON inválido: reintento corto
MAX_TOKENS_SALIDA = 8192   # con 4000 la respuesta llegaba cortada (JSON inválido)

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

# ------------------------------------------------------------ 1. NOTICIAS ---

def recolectar_noticias():
    """Lee todos los feeds e informa en el log cuántas entradas dio cada uno.
    Si un feed aparece con 0 durante varias semanas, quítalo de FEEDS."""
    items, mudos, vistos = [], [], set()
    plan = ([(u, MAX_ITEMS_POR_FEED, "") for u in FEEDS]
            + [(u, MAX_ITEMS_AUTOMATIZACION, "auto") for u in FEEDS_AUTOMATIZACION]
            + [(u, MAX_ITEMS_LATAM, "latam") for u in FEEDS_LATAM])
    for url, tope, tipo in plan:
        try:
            feed = feedparser.parse(url, agent=AGENTE_FEEDS)
            entradas = feed.entries[:tope]
            for e in entradas:
                titulo = e.get("title", "").strip()
                fuente = feed.feed.get("title", url)
                if tipo == "latam" and "news.google." in url:
                    # Google News: el medio real viene en <source> y al final del título
                    medio = (e.get("source") or {}).get("title", "")
                    if medio:
                        fuente = medio
                        if titulo.endswith(f" - {medio}"):
                            titulo = titulo[: -len(medio) - 3].strip()
                clave = titulo.lower()
                if tipo == "latam" and clave in vistos:
                    continue   # la misma noticia aparece en varios países
                vistos.add(clave)
                resumen = re.sub(r"<[^>]+>", "", e.get("summary", ""))[:300]
                items.append({
                    "titulo": titulo,
                    "resumen": resumen.strip(),
                    "enlace": e.get("link", ""),
                    "fuente": fuente,
                    "automatizacion": tipo == "auto",
                    "latam": tipo == "latam",
                })
            etq = f" [{tipo}]" if tipo else ""
            print(f"  {len(entradas):2} entradas ·{etq} {url}")
            if not entradas:
                mudos.append(url)
        except Exception as ex:
            print(f"  [aviso] feed falló {url}: {ex}")
            mudos.append(url)
    n_auto = sum(1 for i in items if i.get("automatizacion"))
    n_latam = sum(1 for i in items if i.get("latam"))
    print(f"Noticias recolectadas: {len(items)} (de fuentes de automatización: {n_auto}; "
          f"de Latinoamérica: {n_latam})")
    if mudos:
        print("Feeds sin resultados (revísalos si se repite):")
        for u in mudos:
            print(f"  - {u}")
    return items

# -------------------------------------------------------------- 2. GEMINI ---

PROMPT = """Eres el editor de CÓDIGO ABIERTO, un briefing semanal en español sobre
tecnología, inteligencia artificial y marketing, escrito para profesionales de
Latinoamérica. Tono: directo, inteligente, sin humo, con criterio editorial.

A partir de las noticias listadas abajo, redacta la edición de esta semana.
Selecciona solo lo más relevante. Cada historia debe incluir un "Ángulo LATAM":
qué significa esto para el mercado latinoamericano.

Responde ÚNICAMENTE con un JSON válido, sin markdown, sin ```, con esta forma:
{
  "portada": {"titulo": "...", "cuerpo": "2-3 párrafos", "angulo_latam": "...", "enlace": "url", "fuente": "..."},
  "ia": [{"titulo": "...", "cuerpo": "1-2 párrafos", "angulo_latam": "...", "enlace": "url", "fuente": "..."}],
  "marketing": [{"titulo": "...", "cuerpo": "...", "angulo_latam": "...", "enlace": "url", "fuente": "..."}],
  "datos": [{"titulo": "...", "cuerpo": "1-2 párrafos", "angulo_latam": "...", "enlace": "url", "fuente": "..."}],
  "automatizacion": [{"titulo": "...", "cuerpo": "1-2 párrafos", "antes_despues": "el proceso manual que se reemplaza y con qué queda reemplazado", "ahorro": "estimación corta del tiempo o esfuerzo que se recupera, ej: 6 horas al mes", "angulo_latam": "...", "enlace": "url", "fuente": "..."}],
  "latam_en_accion": [{"empresa": "nombre de la empresa o proyecto", "pais": "país", "titulo": "...", "que_hizo": "1-2 frases: qué hizo con IA, datos o automatización", "que_mejoro": "1 frase: qué mejoró, según la noticia", "enlace": "url", "fuente": "..."}],
  "tip_analista": {"titulo": "nombre corto del tip", "codigo": "el snippet de codigo real, con saltos de linea reales, max 8 lineas", "cuerpo": "explicación práctica en 1-2 frases", "herramienta": "Oracle SQL | DAX | Python | Power Query | Excel"},
  "dato": {"cifra": "ej: 73%", "contexto": "una frase que explica la cifra"},
  "para_llevar": "una reflexión final de 2-3 frases, accionable"
}
Reglas: "ia" con 2 historias, "marketing" con 2 historias, "datos" con 2 historias
sobre análisis de datos, ciencia de datos, BI o herramientas de datos (elígelas de
las fuentes tipo KDnuggets, Towards Data Science o Analytics Vidhya si están en la
lista).

"automatizacion" lleva hasta 2 historias, SIEMPRE basadas en noticias de la lista
de abajo. Las noticias marcadas con [AUTO] vienen de fuentes especializadas en
automatización: revísalas primero, aunque también puedes usar cualquier otra de la
lista si califica. Busca noticias sobre:
herramientas de automatización de flujos, RPA, integraciones entre sistemas, agentes
que ejecutan tareas, o casos donde una empresa o equipo real implementó tecnología
para dejar de hacer un proceso a mano. El foco no es la novedad tecnológica sino el
efecto operativo: qué tarea repetitiva desaparece y qué error humano se evita.

REGLA CRÍTICA de esta sección: prohibido inventar casos. Cada historia debe
corresponder a una noticia concreta de la lista, con su "enlace" y "fuente" reales
copiados textualmente. Si en la lista solo hay UNA noticia que califique, devuelve
un array de UNA sola historia. Si no hay NINGUNA, devuelve un array vacío: []. Es
mejor una sección vacía que un caso fabricado.

El campo "antes_despues" describe en una frase el proceso manual y con qué queda
reemplazado, según lo que dice la noticia (ej: "consolidar siete Excel a mano cada
mes → una consulta programada que deja el archivo listo"). El campo "ahorro" solo
se llena si la noticia menciona una cifra de tiempo, costo o volumen de trabajo
ahorrado; si la noticia no la da, deja "ahorro" como cadena vacía. No estimes ni
inventes cifras.

El "tip_analista" es un truco práctico de análisis de datos que un analista pueda
aplicar hoy mismo; puede ser de tu conocimiento, no necesita venir de las noticias.
Es OBLIGATORIO que traiga un snippet de código real y funcional en el campo
"codigo": entre 3 y 8 líneas, con saltos de línea reales (\\n en el JSON), sin
markdown y sin backticks. Puede incluir un comentario corto explicativo dentro del
código. El campo "herramienta" debe coincidir con el lenguaje del snippet. El campo
"cuerpo" es una nota breve (1-2 frases) sobre cuándo o por qué usarlo, no repite el
código. Varía la herramienta entre semanas: no uses siempre la misma.

"latam_en_accion" lleva hasta 3 casos de empresas, bancos, gobiernos o startups de
Latinoamérica o Centroamérica que estén usando IA, datos o automatización. Misma
REGLA CRÍTICA que automatización: prohibido inventar. Cada caso sale de UNA noticia
marcada con [LATAM], con su "enlace" y "fuente" copiados textualmente, y "que_mejoro"
solo dice lo que dice la noticia (sin cifras inventadas). Varía los países: como
máximo 2 casos del mismo país. Si no hay ningún caso real, devuelve [].

Las noticias marcadas con [LATAM] vienen de medios de Latinoamérica y Centroamérica:
cuando califiquen, prefiérelas para cualquier sección, y úsalas para escribir el
"angulo_latam" con hechos reales de la región en lugar de suposiciones.

Usa los enlaces reales
de las noticias dadas. No inventes noticias que no estén en la lista.

NOTICIAS DE LA SEMANA:
"""

def modelos_configurados():
    """Lista de modelos desde GEMINI_MODEL (separados por comas) o la de defecto."""
    crudo = os.environ.get("GEMINI_MODEL", "").strip() or MODELOS_POR_DEFECTO
    modelos = [m.strip() for m in crudo.split(",") if m.strip()]
    return modelos or [m.strip() for m in MODELOS_POR_DEFECTO.split(",")]

# Códigos que indican saturación pasajera de Gemini: se reintenta con espera.
TRANSITORIOS = {500, 502, 503, 504}

def _texto_de_respuesta(datos):
    """Extrae el texto del primer candidato y su finishReason."""
    cand = (datos.get("candidates") or [{}])[0]
    partes = (cand.get("content") or {}).get("parts") or [{}]
    texto = "".join(p.get("text", "") for p in partes)
    return texto, cand.get("finishReason", "")

def generar_contenido(noticias):
    """Pide la edición a Gemini, probando los modelos en orden.

    - 503/500/502/504 o timeout: Gemini saturado. Reintenta el mismo modelo con
      esperas crecientes (ESPERAS_SEG).
    - 429: cuota agotada. Salta de inmediato al siguiente modelo, que tiene su
      propia cuota (DT-3, igual que DT-20 de Vuelto).
    - 404: el modelo ya no existe. Se salta sin reintentar (BUG-2).
    - Otro 4xx: error de configuración (clave, petición). Se salta el modelo.
    - JSON inválido o cortado: reintento corto con el mismo modelo.
    """
    api_key = os.environ["GEMINI_API_KEY"]
    # El marcador [AUTO] señala noticias de fuentes de automatización, para que
    # el modelo sepa dónde buscar casos de la sección "automatizacion".
    cuerpo_noticias = "\n".join(
        f"- {'[AUTO] ' if n.get('automatizacion') else ''}{'[LATAM] ' if n.get('latam') else ''}"
        f"[{n['fuente']}] {n['titulo']} :: {n['resumen']} :: {n['enlace']}"
        for n in noticias
    )
    payload = {
        "contents": [{"parts": [{"text": PROMPT + cuerpo_noticias}]}],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": MAX_TOKENS_SALIDA,
            "responseMimeType": "application/json",
        },
    }
    modelos = modelos_configurados()
    print(f"Modelos de Gemini: {' → '.join(modelos)}")
    ultimo_error = None
    for modelo in modelos:
        url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
               f"{modelo}:generateContent?key={api_key}")
        for intento in range(1, REINTENTOS + 1):
            ultimo = intento == REINTENTOS
            espera = ESPERAS_SEG[min(intento, len(ESPERAS_SEG)) - 1]
            print(f"Intentando con {modelo} (intento {intento}/{REINTENTOS})...")
            try:
                r = requests.post(url, json=payload, timeout=120)
            except (requests.Timeout, requests.ConnectionError) as ex:
                ultimo_error = f"{modelo}: red o timeout ({type(ex).__name__})"
                print(f"  -> {ultimo_error}")
                if not ultimo:
                    print(f"     Esperando {espera}s...")
                    time.sleep(espera)
                continue

            codigo = r.status_code
            if codigo == 429:
                ultimo_error = f"{modelo}: 429 cuota agotada"
                print(f"  -> {ultimo_error}. Salto de inmediato al siguiente modelo.")
                break
            if codigo == 404:
                ultimo_error = f"{modelo}: 404 el modelo no existe"
                print(f"  -> {ultimo_error}. [aviso] Quítalo de GEMINI_MODEL / MODELOS_POR_DEFECTO.")
                break
            if codigo in TRANSITORIOS:
                ultimo_error = f"{modelo}: {codigo} Gemini saturado"
                print(f"  -> {ultimo_error}")
                if not ultimo:
                    print(f"     Esperando {espera}s...")
                    time.sleep(espera)
                continue
            if codigo >= 400:
                ultimo_error = f"{modelo}: {codigo} error de configuración o de petición"
                print(f"  -> {ultimo_error}. Salto al siguiente modelo.")
                break

            texto, motivo = _texto_de_respuesta(r.json())
            texto = re.sub(r"^```(json)?|```$", "", texto.strip(),
                           flags=re.MULTILINE).strip()
            try:
                contenido = json.loads(texto)
            except ValueError as ex:
                ultimo_error = f"{modelo}: JSON inválido ({ex}; finishReason={motivo or '?'})"
                print(f"  -> {ultimo_error}")
                if not ultimo:
                    time.sleep(ESPERA_JSON_SEG)
                continue
            print(f"  -> OK con {modelo}")
            return contenido
        print(f"{modelo} sin respuesta útil, probando siguiente modelo...")
    raise SystemExit(f"Ningún modelo de Gemini respondió. Último error: {ultimo_error}")

# ------------------------------------------------------------- 3. UTILES ----

def esc(t):
    return html.escape(str(t) if t is not None else "")

def parrafos(texto):
    """Convierte saltos de linea en <p> separados."""
    bloques = [b.strip() for b in re.split(r"\n\s*\n|\n", str(texto or "")) if b.strip()]
    return "".join(f'<p class="prosa">{esc(b)}</p>' for b in bloques)

def fecha_legible(fecha_iso):
    try:
        d = datetime.date.fromisoformat(fecha_iso)
        return f"{d.day} de {MESES[d.month-1]}, {d.year}"
    except Exception:
        return fecha_iso

def resumen_corto(texto, limite=170):
    texto = re.sub(r"\s+", " ", str(texto or "")).strip()
    if len(texto) <= limite:
        return texto
    return texto[:limite].rsplit(" ", 1)[0] + "…"

def cargar_indice():
    if ARCHIVO_INDEX.exists():
        try:
            return json.loads(ARCHIVO_INDEX.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print("[aviso] index.json ilegible; se reinicia el historial.")
    return []

def cargar_especiales():
    if ARCHIVO_ESPECIALES.exists():
        try:
            return json.loads(ARCHIVO_ESPECIALES.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print("[aviso] especiales.json ilegible; se ignora.")
    return []

def indice_publico(indice):
    """Ediciones de los lunes + especiales, de la más reciente a la más antigua, para la
    portada y el archivo. Las especiales van aparte de index.json para no mover la
    numeración, la regla de una edición por semana ni el envío del lunes."""
    especiales = [dict(e, especial=True) for e in cargar_especiales()]
    return sorted(indice + especiales, key=lambda e: e.get("fecha", ""), reverse=True)

def etiqueta_corta(e):
    return "Especial" if e.get("especial") else num(e["numero"])

def semana_ya_publicada(indice, hoy):
    """True si el historial ya tiene una edición en la misma semana ISO que hoy.

    Evita duplicar cuando el reintento del martes corre después de un lunes que
    sí publicó (BUG-2)."""
    semana = hoy.isocalendar()[:2]
    for e in indice:
        try:
            if datetime.date.fromisoformat(e["fecha"]).isocalendar()[:2] == semana:
                return True
        except (KeyError, ValueError, TypeError):
            continue
    return False

def num(numero):
    """Número visible de una edición: "015" -> "#15". Los archivos siguen con 3 dígitos."""
    try:
        return f"#{int(numero)}"
    except (TypeError, ValueError):
        return str(numero)

HORA_ENVIO = datetime.time(7, 0)   # el correo llega los lunes a esta hora de Lima (pedido del PO)

def fecha_de_edicion(hoy):
    """La edición siempre lleva la fecha del lunes. Si se genera el domingo (cron de la
    víspera), es la edición del lunes siguiente."""
    return hoy + datetime.timedelta(days=1) if hoy.weekday() == 6 else hoy

def siguiente_numero(indice):
    if not indice:
        return 1
    return max(int(e["numero"]) for e in indice) + 1

# ----------------------------------------------- VALIDACION DE ENLACES ------

def _normalizar_url(u):
    """Quita parametros de tracking y barras finales para comparar."""
    u = (u or "").strip()
    u = re.sub(r"[?#].*$", "", u)
    u = re.sub(r"/+$", "", u)
    return u.lower()

def validar_enlaces(contenido, noticias):
    """Comprueba que cada historia apunte a una noticia realmente recolectada.

    - En "automatizacion" la historia se DESCARTA si el enlace no existe: esa
      seccion solo admite casos reales verificables.
    - En las demas secciones se vacian "enlace" y "fuente" en lugar de borrar la
      historia, para no dejar la edicion incompleta por un enlace mal copiado.
    Devuelve (contenido, informe) con el detalle de lo corregido.
    """
    validos = {_normalizar_url(n["enlace"]) for n in noticias if n.get("enlace")}
    informe = []

    # Portada y secciones tolerantes
    for clave in ("ia", "marketing", "datos"):
        for h in contenido.get(clave, []) or []:
            if h.get("enlace") and _normalizar_url(h["enlace"]) not in validos:
                informe.append(f"  [enlace inventado] {clave}: {h.get('titulo','')[:60]}")
                h["enlace"] = ""
                h["fuente"] = ""

    portada = contenido.get("portada") or {}
    if portada.get("enlace") and _normalizar_url(portada["enlace"]) not in validos:
        informe.append("  [enlace inventado] portada")
        portada["enlace"] = ""
        portada["fuente"] = ""

    # Automatizacion: exige noticia real, sin excepciones
    originales = contenido.get("automatizacion", []) or []
    filtradas = []
    for h in originales:
        url = _normalizar_url(h.get("enlace", ""))
        if not url:
            informe.append(f"  [descartada, sin enlace] automatizacion: {h.get('titulo','')[:60]}")
            continue
        if url not in validos:
            informe.append(f"  [descartada, enlace inventado] automatizacion: {h.get('titulo','')[:60]}")
            continue
        filtradas.append(h)
    contenido["automatizacion"] = filtradas

    if informe:
        print("Validación de enlaces:")
        for linea in informe:
            print(linea)
    if originales and not filtradas:
        print("  Aviso: ninguna historia de automatización superó la validación; "
              "la sección no aparecerá en esta edición.")
    else:
        print(f"Automatización: {len(filtradas)} de {len(originales)} historias verificadas.")

    contenido["latam_en_accion"] = validar_latam(contenido.get("latam_en_accion"), noticias)
    return contenido

MAX_CASOS_LATAM = 3
MAX_CASOS_POR_PAIS = 2

def validar_latam(casos, noticias):
    """«LATAM en acción» (HU-8.2): solo casos de una noticia [LATAM] real de la lista.
    Descarta enlaces inventados o de otras fuentes, más de 2 casos por país y más de 3 en total."""
    validos = {_normalizar_url(n["enlace"]) for n in noticias if n.get("latam") and n.get("enlace")}
    aceptados, por_pais = [], {}
    for caso in casos or []:
        nombre = (caso.get("empresa") or caso.get("titulo") or "")[:60]
        url = _normalizar_url(caso.get("enlace", ""))
        if not url or url not in validos:
            print(f"  [descartado, sin noticia LATAM real] latam_en_accion: {nombre}")
            continue
        pais = (caso.get("pais") or "").strip().lower()
        if por_pais.get(pais, 0) >= MAX_CASOS_POR_PAIS:
            print(f"  [descartado, ya hay {MAX_CASOS_POR_PAIS} de {pais}] latam_en_accion: {nombre}")
            continue
        if len(aceptados) >= MAX_CASOS_LATAM:
            break
        por_pais[pais] = por_pais.get(pais, 0) + 1
        aceptados.append(caso)
    print(f"LATAM en acción: {len(aceptados)} de {len(casos or [])} casos verificados.")
    return aceptados

# ------------------------------------------------- RESALTADO DE SINTAXIS ----
KW_SQL = {
    "select","from","where","group","by","order","having","join","left","right",
    "inner","outer","on","as","and","or","not","in","is","null","case","when",
    "then","else","end","over","partition","asc","desc","with","union","all",
    "distinct","between","exists","insert","update","delete","create","table",
    "view","limit","fetch","first","rows","only","ignore","nulls","respect",
}
KW_DAX = {
    "var","return","not","in","true","false","and","or",
}
KW_PY = {
    "import","from","as","def","return","if","elif","else","for","while","in",
    "not","and","or","none","true","false","lambda","with","try","except",
    "class","yield","pass","break","continue","is","del","global","assert",
}

def _keywords(lenguaje):
    l = (lenguaje or "").lower()
    if "python" in l or "pandas" in l:
        return KW_PY, "#"
    if "dax" in l:
        return KW_DAX | KW_SQL, "//"
    if "power query" in l or "m " == l[:2]:
        return KW_DAX, "//"
    if "sql" in l:
        return KW_SQL, "--"
    return KW_SQL | KW_PY, "#"

def resaltar(codigo, lenguaje=""):
    """Colorea un snippet corto. Tokeniza en una sola pasada para no
    inyectar spans dentro de spans."""
    codigo = str(codigo or "").replace("\r\n", "\n").replace("\r", "\n").strip("\n")
    if not codigo:
        return ""
    kws, marca = _keywords(lenguaje)

    patron = re.compile(
        r"(?P<com>--[^\n]*|//[^\n]*|\#[^\n]*)"
        r"|(?P<txt>\"[^\"\n]*\"|'[^'\n]*')"
        r"|(?P<num>\b\d+(?:\.\d+)?\b)"
        r"|(?P<fun>[A-Za-z_][A-Za-z_0-9\.]*)(?=\s*\()"
        r"|(?P<cor>\[[^\]\n]*\])"
        r"|(?P<pal>[A-Za-z_][A-Za-z_0-9]*)"
    )

    salida, pos = [], 0
    for m in patron.finditer(codigo):
        if m.start() > pos:
            salida.append(esc(codigo[pos:m.start()]))
        tipo = m.lastgroup
        bruto = m.group()
        if tipo == "com":
            salida.append(f'<span class="cm">{esc(bruto)}</span>')
        elif tipo == "txt":
            salida.append(f'<span class="str">{esc(bruto)}</span>')
        elif tipo == "num":
            salida.append(f'<span class="nm">{esc(bruto)}</span>')
        elif tipo == "fun":
            # "df.isna" -> "df." en texto normal, "isna" en color
            if "." in bruto:
                prefijo, base = bruto.rsplit(".", 1)
                salida.append(esc(prefijo + "."))
            else:
                base = bruto
            clase = "kw" if base.lower() in kws else "fn"
            salida.append(f'<span class="{clase}">{esc(base)}</span>')
        elif tipo == "cor":
            salida.append(f'<span class="str">{esc(bruto)}</span>')
        else:
            if bruto.lower() in kws:
                salida.append(f'<span class="kw">{esc(bruto)}</span>')
            else:
                salida.append(esc(bruto))
        pos = m.end()
    if pos < len(codigo):
        salida.append(esc(codigo[pos:]))
    return "".join(salida)

# ------------------------------------------------------------------ CSS -----

CSS = """
:root{
  /* Paleta "Línea de lunes": ciruela de fondo, mostaza para actuar, lila para datos */
  --bg:#1C1322; --fg:#F5EEF7; --card:#281B30; --card2:#33233D;
  --muted:#BBA8C6; --line:#3D2B48; --terminal:#150E1A;
  --acento:#F2B33D;   /* mostaza: botones, enlaces, el lunes actual */
  --violeta:#C9A6E8;  /* lila: números de edición y rótulos */
  --azul:#F2B33D;     /* los enlaces usan el mismo acento */
  --kw:#D9B8F5; --str:#9FE3B8; --fn:#F6CB72; --cm:#9A87A6;
  /* Escala tipográfica fluida: crece con la pantalla entre 360 y 1280 px */
  --t-xs:clamp(.8125rem,.78rem + .15vw,.875rem);     /* 13-14: notas */
  --t-sm:clamp(.875rem,.84rem + .2vw,.9375rem);      /* 14-15: rótulos, metadatos */
  --t-base:clamp(1rem,.95rem + .25vw,1.0625rem);     /* 16-17: interfaz */
  --t-lg:clamp(1.0625rem,.98rem + .45vw,1.25rem);    /* 17-20: lectura */
  --t-xl:clamp(1.1875rem,1.05rem + .6vw,1.375rem);   /* 19-22: títulos de fila */
  --t-2xl:clamp(1.25rem,1.05rem + .9vw,1.625rem);    /* 20-26 */
  --t-lede:clamp(1.0625rem,.95rem + .7vw,1.375rem);  /* 17-22: entradilla */
  --t-3xl:clamp(1.375rem,1.1rem + 1.3vw,1.875rem);   /* 22-30: citas, tarjetas */
  --t-4xl:clamp(1.5rem,1.1rem + 1.8vw,2.25rem);      /* 24-36: títulos de sección */
  --t-5xl:clamp(1.75rem,1.1rem + 2.9vw,3rem);        /* 28-48: H2 */
  --t-6xl:clamp(2rem,1.1rem + 4vw,3.75rem);          /* 32-60: H1 de edición */
  --t-display:clamp(2.875rem,1.2rem + 7.4vw,6rem);   /* 46-96: marca en portada */
  --t-cifra:clamp(3rem,1.8rem + 5.3vw,5rem);         /* 48-80: el dato */
  /* Tres voces y una herramienta */
  --f-titulo:'Space Grotesk',system-ui,sans-serif;          /* titulares y rótulos */
  --f-ui:'DM Sans',system-ui,-apple-system,Arial,sans-serif; /* interfaz y textos cortos */
  --f-lectura:'Newsreader',Georgia,'Times New Roman',serif;  /* lectura larga en ediciones */
  --f-codigo:'JetBrains Mono',ui-monospace,Menlo,monospace;  /* solo código */
  --radio:12px; --radio-control:10px;
  --rotulo:var(--f-titulo);
}
*{box-sizing:border-box;border-color:var(--line);}
html{scroll-behavior:smooth;}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto;}*{transition:none !important;}}
:focus-visible{outline:2px solid var(--acento);outline-offset:3px;border-radius:4px;}
.saltar{position:absolute;left:12px;top:-64px;z-index:10;background:var(--acento);
  color:#21160A;padding:10px 16px;border-radius:var(--radio-control);font-weight:600;
  text-decoration:none;}
.saltar:focus{top:12px;}
.oculto{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;}
body{margin:0;background:var(--bg);color:var(--fg);
  font-family:var(--f-ui);font-size:var(--t-base);
  -webkit-font-smoothing:antialiased;line-height:1.6;
  overflow-x:hidden;max-width:100%;}
/* Evita que un hijo ancho (codigo largo) estire toda la pagina:
   los items de grid traen min-width:auto por defecto. */
.rejilla-2>*,.rejilla-3>*,.rejilla-tip>*,.dos-col>*,.pie-grid>*{min-width:0;}
h1,h2,h3,p,a,span{overflow-wrap:break-word;}
h1,h2,h3{font-family:var(--f-titulo);text-wrap:balance;letter-spacing:-.03em;
  line-height:1.12;margin:0;}
a{color:inherit;}
.mono{font-family:var(--f-codigo);}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px;}
.wrap-sm{max-width:760px;margin:0 auto;padding:0 20px;}
/* Rótulos: Space Grotesk en tipo oración, nunca mayúsculas espaciadas */
.rotulo{font-family:var(--rotulo);font-size:var(--t-sm);font-weight:600;color:var(--muted);
  letter-spacing:0;margin:0;}
/* Marca: cursor de código violeta tras el nombre */
.cursor::after{content:"";display:inline-block;width:.42em;height:.11em;margin-left:.08em;
  background:var(--acento);vertical-align:baseline;}
.muted{color:var(--muted);}

/* Encabezado */
.top{display:flex;align-items:center;justify-content:space-between;
  max-width:1120px;margin:0 auto;padding:22px 20px;}
.marca{font-family:var(--f-titulo);font-size:var(--t-xl);font-weight:700;
  letter-spacing:-.02em;text-decoration:none;}
.btn-borde{display:inline-block;border:1px solid var(--line);border-radius:var(--radio-control);
  padding:9px 16px;font-size:var(--t-sm);font-weight:500;color:var(--fg);
  text-decoration:none;transition:border-color .2s,color .2s;}
.btn-borde:hover{border-color:var(--violeta);}
/* Areas tactiles de al menos 44px */
.btn-borde{display:inline-flex;align-items:center;min-height:44px;}
.marca{display:inline-flex;align-items:center;min-height:44px;}
.nav-top>a:not(.btn-borde){display:inline-flex;align-items:center;min-height:44px;padding:0;}
.redes a{display:inline-flex;align-items:center;min-height:44px;}
.leer{display:inline-flex !important;align-items:center;min-height:44px;}
.nav-top{display:flex;align-items:center;gap:18px;}
.nav-top>a:not(.btn-borde){font-size:var(--t-sm);font-weight:500;color:var(--muted);text-decoration:none;padding:10px 0;}
.nav-top>a:not(.btn-borde):hover{color:var(--fg);}

/* Hero */
.hero{position:relative;overflow:hidden;border-bottom:1px solid var(--line);}
.hero-in{position:relative;max-width:1120px;margin:0 auto;padding:80px 20px 88px;
  display:grid;gap:48px;align-items:end;}
@media(min-width:960px){.hero-in{grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:64px;}}
.kicker{font-family:var(--rotulo);font-size:var(--t-sm);font-weight:600;color:var(--azul);margin:0;}
.hero h1{font-size:var(--t-display);font-weight:700;margin:0;line-height:.98;letter-spacing:-.04em;max-width:12ch;}
.lede{font-size:var(--t-lede);color:var(--muted);margin:0;max-width:32rem;}
.hero .form{margin-top:22px;max-width:30rem;}
/* La edición de esta semana, en el hero */
.semana{display:block;background:var(--card);border:1px solid var(--line);
  border-left:3px solid var(--violeta);border-radius:var(--radio);padding:26px;
  text-decoration:none;transition:border-color .2s;}
.semana:hover{border-color:var(--violeta);}
.semana .meta{display:flex;justify-content:space-between;gap:12px;font-family:var(--rotulo);font-size:var(--t-sm);}
.semana h2{font-size:var(--t-3xl);font-weight:700;line-height:1.2;margin:14px 0 0;letter-spacing:-.02em;}
.semana p{font-size:var(--t-sm);color:var(--muted);margin:12px 0 0;}
.semana .ir{display:inline-block;margin-top:18px;font-weight:600;color:var(--azul);
  text-decoration:underline;text-underline-offset:3px;}

/* Secciones */
section{scroll-margin-top:24px;}
.bloque{padding:88px 0;}
.bloque-alt{border-top:1px solid var(--line);border-bottom:1px solid var(--line);
  background:rgba(38,35,56,.35);}
.h2{font-size:var(--t-5xl);font-weight:700;}
.sub{color:var(--muted);margin:14px 0 0;max-width:34rem;}

/* Tarjetas de temas */
.rejilla-2{display:grid;gap:8px 48px;margin-top:36px;}
@media(min-width:640px){.rejilla-2{grid-template-columns:1fr 1fr;}}
.tarjeta{height:100%;border-top:1px solid var(--line);padding:22px 0 4px;}
.tarjeta h3{font-size:var(--t-xl);font-weight:600;margin:0;}
.tarjeta p{font-size:var(--t-base);color:var(--muted);margin:10px 0 0;max-width:34rem;}

/* Snippets */
.rejilla-3{display:grid;gap:18px;margin-top:44px;}
@media(min-width:1000px){.rejilla-3{grid-template-columns:repeat(3,1fr);}}
.snip{display:flex;flex-direction:column;height:100%;overflow:hidden;
  min-width:0;max-width:100%;
  border:1px solid var(--line);background:var(--card);border-radius:var(--radio);}
.snip-top{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:12px;
  align-items:center;padding:15px 18px;border-bottom:1px solid var(--line);}
.snip-lbl{font-family:var(--rotulo);font-size:var(--t-xs);font-weight:600;color:var(--violeta);margin:0;}
.snip-top h3{font-size:var(--t-base);font-weight:600;margin:5px 0 0;}
.chip{flex-shrink:0;border:1px solid var(--line);border-radius:6px;padding:3px 10px;
  font-family:var(--rotulo);font-size:var(--t-xs);font-weight:500;color:var(--muted);white-space:nowrap;}
.snip pre{flex:1;margin:0;padding:18px;background:var(--terminal);
  overflow-x:auto;-webkit-overflow-scrolling:touch;
  max-width:100%;min-width:0;
  font-family:var(--f-codigo);font-size:12.5px;line-height:1.75;}
.snip pre code{display:block;min-width:0;}
.snip-pie{border-top:1px solid var(--line);padding:15px 18px;font-size:var(--t-sm);color:var(--muted);margin:0;}
.snip-pie a{color:var(--azul);}
.kw{color:var(--kw);} .str{color:var(--str);} .fn{color:var(--fn);}
.cm{color:var(--cm);font-style:italic;} .nm{color:var(--azul);}

/* Listado de ediciones */
.lista{list-style:none;margin:44px 0 0;padding:0;border-top:1px solid var(--line);}
.lista li{border-bottom:1px solid var(--line);}
.lista a{display:grid;gap:10px;padding:26px 10px;text-decoration:none;transition:background .3s;}
@media(min-width:640px){.lista a{grid-template-columns:9.5rem minmax(0,1fr);gap:32px;}}
.lista a:hover{background:rgba(38,35,56,.5);}
.meta{font-family:var(--rotulo);font-size:var(--t-sm);color:var(--muted);font-variant-numeric:tabular-nums;}
.meta .n{color:var(--violeta);font-weight:700;}
.meta .f{margin-left:10px;}
@media(min-width:640px){.meta .f{display:block;margin:4px 0 0;}}
.lista h3{font-size:var(--t-xl);font-weight:600;}
.lista p{font-size:var(--t-sm);color:var(--muted);margin:9px 0 0;}
.flecha{display:inline-block;margin-top:12px;font-size:var(--t-sm);font-weight:500;color:var(--azul);}
/* Movil: resumen a 2 lineas para que cada fila sea corta */
@media(max-width:639px){
  .lista h3{font-size:var(--t-lg);line-height:1.25;}
  .lista p{font-size:var(--t-sm);margin-top:6px;}
  .lista p{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;}
}
.ver-todas{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;
  gap:12px;margin-top:28px;}
.ver-todas p{margin:0;font-size:var(--t-sm);color:var(--muted);}
.btn-borde.grande{padding:12px 22px;min-height:44px;color:var(--fg);}

/* Archivo por mes */
.archivo{margin-top:40px;border-top:1px solid var(--line);}
.mes{border-bottom:1px solid var(--line);}
.mes summary{display:flex;align-items:center;justify-content:space-between;gap:12px;
  min-height:56px;padding:14px 4px;cursor:pointer;list-style:none;
  font-family:var(--f-titulo);font-size:var(--t-xl);font-weight:600;}
.mes summary::-webkit-details-marker{display:none;}
.mes summary::after{content:"+";font-family:var(--rotulo);font-size:var(--t-2xl);
  color:var(--violeta);}
.mes[open] summary::after{content:"−";}
.mes summary .cuenta{margin-left:auto;font-family:var(--rotulo);font-size:var(--t-sm);
  font-weight:400;color:var(--muted);}
.mes summary:hover{color:var(--violeta);}
.lista.compacta{margin:0 0 18px;border-top:0;}
.lista.compacta li:last-child{border-bottom:0;}
.lista.compacta a{padding:14px 4px;gap:4px;}
@media(min-width:640px){.lista.compacta a{grid-template-columns:9.5rem minmax(0,1fr);gap:32px;padding:16px 10px;}}
.lista.compacta h3{font-size:var(--t-base);font-weight:500;line-height:1.35;}
@media(min-width:640px){.lista.compacta .meta .f{display:inline;margin:0 0 0 8px;}}
.vacio{margin-top:40px;border:1px solid var(--line);background:var(--card);
  border-radius:var(--radio);padding:30px;text-align:center;color:var(--muted);}

/* Sobre mí */
.dos-col{display:grid;gap:36px;}
@media(min-width:1000px){.dos-col{grid-template-columns:minmax(0,1fr) minmax(0,1.4fr);}}
.dos-col .prosa{font-size:var(--t-lg);color:var(--muted);margin:0 0 18px;}
.dos-col .prosa strong{color:var(--fg);font-weight:500;}

/* Formulario */
.form{width:100%;}
.form-fila{display:grid;gap:12px;}
@media(min-width:520px){.form-fila{grid-template-columns:minmax(0,1fr) auto;}}
.form input{height:50px;width:100%;min-width:0;border:1px solid var(--line);
  background:var(--card);border-radius:var(--radio-control);padding:0 16px;font-size:var(--t-base);
  color:var(--fg);font-family:inherit;}
.form input::placeholder{color:var(--muted);}
.form input:focus{outline:none;border-color:var(--violeta);
  box-shadow:0 0 0 3px rgba(155,108,245,.25);}
.form button{height:50px;flex-shrink:0;border:0;border-radius:var(--radio-control);padding:0 24px;
  background:var(--acento);color:#21160A;font-size:var(--t-base);font-weight:700;
  font-family:inherit;cursor:pointer;transition:background .2s;}
.form button:hover{background:#F6C565;}
.form-nota{margin:12px 0 0;font-size:var(--t-xs);color:var(--muted);}
.form-nota.err{color:#f87171;} .form-nota.ok{color:var(--muted);}
.form-nota.listo{color:#9FE3B8;font-weight:600;}
.form-acepto{display:flex;gap:10px;align-items:flex-start;margin:12px 0 0;min-height:44px;
  font-size:var(--t-xs);color:var(--muted);cursor:pointer;text-align:left;}
.form-acepto input{width:18px;height:18px;margin:2px 0 0;flex:none;accent-color:var(--acento);}

/* Pie */
footer{border-top:1px solid var(--line);}
.pie-grid{display:grid;gap:44px;padding-top:72px;padding-bottom:72px;}
@media(min-width:1000px){.pie-grid{grid-template-columns:1fr 1fr;}}
.redes{list-style:none;margin:18px 0 0;padding:0;}
.redes li{margin-bottom:11px;}
.redes a{font-size:var(--t-lg);font-weight:500;text-decoration:none;transition:color .25s;}
.redes a:hover{color:var(--violeta);}
.copy{border-top:1px solid var(--line);}
.copy p{max-width:1120px;margin:0 auto;padding:22px 20px;font-size:var(--t-xs);color:var(--muted);}
.copy a,.form-acepto a{color:var(--fg);text-underline-offset:3px;}
.legal h2{font-size:var(--t-2xl);margin:40px 0 0;}
.legal p,.legal li{font-family:var(--f-lectura);font-size:var(--t-base);line-height:1.65;color:var(--muted);}
.legal p{margin:12px 0 0;max-width:68ch;}
.legal ul{margin:12px 0 0;padding-left:1.2em;max-width:68ch;}
.legal li{margin-bottom:8px;}
.legal strong{color:var(--fg);font-weight:500;}

/* Edición: portada y historias */
.destacada{border-left:3px solid var(--violeta);padding:4px 0 4px 24px;}
.et{font-family:var(--rotulo);font-size:var(--t-sm);font-weight:600;color:var(--violeta);}
.destacada h2{font-size:var(--t-4xl);font-weight:700;margin:12px 0 0;}
.destacada .prosa{color:rgba(243,242,247,.86);font-size:var(--t-lg);margin:16px 0 0;max-width:68ch;}
.latam{margin-top:22px;background:var(--card2);border-radius:var(--radio);padding:16px 18px;}
.latam .t{font-family:var(--rotulo);font-size:var(--t-sm);font-weight:600;color:var(--azul);margin:0;}
.latam p{margin:8px 0 0;font-size:var(--t-sm);color:rgba(243,242,247,.88);line-height:1.65;}
.leer{display:inline-block;margin-top:22px;font-size:var(--t-sm);font-weight:500;
  color:var(--azul);text-decoration:none;}
.leer:hover{color:var(--violeta);}
.historia{display:flex;flex-direction:column;height:100%;border:1px solid var(--line);
  background:var(--card);border-radius:var(--radio);padding:26px;}
.historia h3{font-size:var(--t-xl);font-weight:600;margin:12px 0 0;}
.historia .prosa{font-size:var(--t-base);color:var(--muted);margin:12px 0 0;}
.cifra{display:flex;flex-direction:column;justify-content:center;height:100%;
  border:1px solid var(--line);background:var(--card);border-radius:var(--radio);
  padding:34px;}
.cifra .n{font-family:var(--f-titulo);font-size:var(--t-cifra);font-weight:700;
  color:var(--violeta);line-height:1;margin:0;letter-spacing:-.03em;}
.cifra p{font-size:var(--t-sm);color:var(--muted);margin:16px 0 0;}
.llevar{font-size:var(--t-3xl);font-style:italic;line-height:1.55;
  color:rgba(243,242,247,.92);margin:20px 0 0;}
.rejilla-tip{display:grid;gap:18px;}
@media(min-width:1000px){.rejilla-tip{grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);}}

/* Automatizacion: antes/despues y ahorro */
.flujo{margin-top:18px;border-left:2px solid #7fe0a8;background:rgba(20,50,38,.35);
  border-radius:var(--radio);padding:14px 16px;}
.flujo .t{font-family:var(--rotulo);font-size:var(--t-sm);font-weight:600;color:#7fe0a8;margin:0;}
.flujo p{margin:8px 0 0;font-size:var(--t-sm);color:rgba(243,242,247,.88);line-height:1.6;}
.ahorro{display:inline-flex;align-items:center;gap:7px;margin-top:14px;
  border:1px solid rgba(127,224,168,.4);background:rgba(20,50,38,.3);
  border-radius:999px;padding:6px 14px;font-size:var(--t-xs);color:#a8ebc4;}
.ahorro .et2{font-family:var(--rotulo);font-size:var(--t-xs);font-weight:600;color:#7fe0a8;}
/* Movil: codigo mas compacto y menos padding lateral */
@media(max-width:520px){
  .snip pre{font-size:11.5px;padding:14px;line-height:1.7;}
  .wrap,.wrap-sm{padding:0 16px;}
  .copy p{padding:22px 16px;}
  .historia,.snip-top,.snip-pie{padding-left:20px;padding-right:20px;}
  .destacada{padding:24px 20px;}
  .cifra{padding:28px 20px;}
  .bloque{padding:64px 0;}
  .hero-in{padding:48px 16px 56px;gap:36px;}
  .semana{padding:20px;}
  .lista a{padding:14px 4px;gap:4px;}
  .lista.compacta a{padding:8px 4px;gap:2px;}
  .lista.compacta h3{font-size:var(--t-base);}
  .top{padding:16px 16px;}
}

/* Lectura: la serif editorial solo en el texto largo de las ediciones */
.destacada .prosa,.historia .prosa,.latam p,.flujo p{font-family:var(--f-lectura);
  font-optical-sizing:auto;letter-spacing:0;}
.destacada .prosa{font-size:var(--t-lg);line-height:1.65;}
.historia .prosa,.latam p,.flujo p{font-size:var(--t-base);line-height:1.6;}
.llevar{font-family:var(--f-lectura);font-weight:500;}
.lede{text-wrap:pretty;}
p{text-wrap:pretty;}

/* Línea de lunes: las ediciones como semanas en una línea de tiempo */
.lunes{list-style:none;margin:36px 0 0;padding:0;position:relative;--col:5.5rem;}
.lunes::before{content:"";position:absolute;left:var(--col);top:8px;bottom:8px;width:2px;background:var(--line);}
.lunes li{position:relative;}
.lunes a{display:grid;grid-template-columns:var(--col) minmax(0,1fr);column-gap:28px;
  padding:0 0 30px;text-decoration:none;}
.lunes li::before{content:"";position:absolute;left:calc(var(--col) - 5px);top:7px;width:12px;height:12px;
  border-radius:50%;background:var(--bg);border:2px solid var(--violeta);}
.lunes li.hoy::before{background:var(--acento);border-color:var(--acento);
  box-shadow:0 0 0 5px rgba(242,179,61,.18);}
.lunes time{font-family:var(--f-titulo);font-weight:600;font-size:var(--t-sm);color:var(--muted);
  text-align:right;padding-right:16px;font-variant-numeric:tabular-nums;}
.lunes .n{font-family:var(--f-titulo);font-size:var(--t-sm);font-weight:600;color:var(--violeta);}
.lunes h3{font-size:var(--t-xl);line-height:1.2;margin-top:2px;transition:color .2s;}
.lunes li.hoy h3{font-size:var(--t-4xl);line-height:1.1;}
.lunes p{font-family:var(--f-lectura);font-size:var(--t-base);color:#DCCFE3;margin-top:8px;max-width:62ch;
  display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;}
.lunes a:hover h3{color:var(--acento);}
.lunes-pie{margin:0 0 0 calc(5.5rem + 30px);display:flex;flex-wrap:wrap;gap:12px;align-items:center;}
.lunes-pie p{color:var(--muted);font-size:var(--t-sm);}
@media(max-width:600px){
  .lunes{--col:4rem;}
  .lunes a{column-gap:20px;padding-bottom:24px;}
  .lunes time{padding-right:12px;}
  .lunes-pie{margin-left:calc(4rem + 22px);}
}

/* Hero de marca centrado (propuesta del PO): nombre grande, sin degradados */
.hero-marca{background-color:var(--bg);
  background-image:radial-gradient(ellipse 60% 70% at 50% 0%,rgba(201,166,232,.16),transparent 70%),
    linear-gradient(rgba(255,255,255,.03) 1px,transparent 1px),
    linear-gradient(90deg,rgba(255,255,255,.03) 1px,transparent 1px);
  background-size:auto,56px 56px,56px 56px;}
.hero-marca .hero-in{display:block;max-width:820px;text-align:center;padding:88px 20px 96px;}
.hero-marca .kicker{color:var(--violeta);}
.hero-marca h1{max-width:none;margin:18px auto 0;font-size:var(--t-display);letter-spacing:-.045em;}
.hero-marca h1 .lila,.marca .lila{color:var(--violeta);}
.hero-marca h1::after{content:"";display:inline-block;width:.36em;height:.09em;margin-left:.06em;background:var(--acento);}
.hero-marca .lede{margin:22px auto 0;max-width:34rem;}
.hero-marca .form{margin:32px auto 0;max-width:30rem;text-align:left;}
@media(max-width:520px){.hero-marca .hero-in{padding:56px 16px 64px;}}
"""

# Cambia cuando cambie CSS para que el navegador no use una copia vieja
VERSION_CSS = "6.6"

JS_REVEAL = """
(function(){
  var els=document.querySelectorAll('.rev');
  if(!('IntersectionObserver' in window)){
    els.forEach(function(e){e.classList.add('vis');});return;
  }
  var io=new IntersectionObserver(function(en){
    en.forEach(function(x){
      if(x.isIntersecting){x.target.classList.add('vis');io.unobserve(x.target);}
    });
  },{threshold:.12,rootMargin:'0px 0px -60px 0px'});
  els.forEach(function(e){io.observe(e);});
})();
"""

JS_FORM = """
(function(){
  var RE=/^[^\\s@]+@[^\\s@]+\\.[a-zA-Z]{2,}$/;
  document.querySelectorAll('form.form').forEach(function(f){
    var input=f.querySelector('input[type=email]'), acepto=f.querySelector('input[name=acepto]');
    var nota=f.querySelector('.form-nota'), boton=f.querySelector('button');
    var base=nota.textContent, activo=f.getAttribute('data-activo')==='1';
    function avisa(clase,texto){ nota.className='form-nota '+clase; nota.textContent=texto; }
    f.addEventListener('submit',function(ev){
      ev.preventDefault();
      if(!RE.test((input.value||'').trim())){
        input.setAttribute('aria-invalid','true');
        avisa('err','Ingresa un correo válido, por ejemplo: nombre@dominio.com'); input.focus(); return;
      }
      input.removeAttribute('aria-invalid');
      if(acepto && !acepto.checked){
        avisa('err','Marca la casilla para aceptar recibir el boletín.'); acepto.focus(); return;
      }
      if(!activo){
        avisa('ok','Las suscripciones por correo abren pronto. Por ahora, guarda esta página: cada lunes hay edición nueva.');
        input.value=''; return;
      }
      boton.disabled=true; avisa('ok','Enviando…');
      // Buttondown no permite leer su respuesta desde otro dominio (no-cors): si la red responde, la
      // suscripción quedó registrada y Buttondown manda el correo de confirmación (double opt-in).
      fetch(f.action,{method:'POST',body:new FormData(f),mode:'no-cors'})
        .then(function(){ avisa('listo','✓ ¡Listo! Revisa tu correo y confirma tu suscripción.'); f.reset(); })
        .catch(function(){ avisa('err','No pudimos conectar. Revisa tu internet e inténtalo de nuevo.'); })
        .then(function(){ boton.disabled=false; });
    });
    input.addEventListener('input',function(){ input.removeAttribute('aria-invalid'); avisa('',base); });
  });
})();
"""

FUENTES_LINK = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
    'family=Space+Grotesk:wght@500;600;700&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600&'
    'family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,500&'
    'family=JetBrains+Mono:wght@400;500&display=swap">'
)

def cabeza(titulo, descripcion, url_canonica, raiz=""):
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(descripcion)}">
<meta name="author" content="Código Abierto">
<link rel="canonical" href="{esc(url_canonica)}">
<meta property="og:title" content="{esc(titulo)}">
<meta property="og:description" content="{esc(descripcion)}">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
{FUENTES_LINK}
<link rel="icon" href="{raiz}assets/favicon.svg?v={VERSION_CSS}" type="image/svg+xml">
<link rel="stylesheet" href="{raiz}assets/estilos.css?v={VERSION_CSS}">
</head>
<body>
<a class="saltar" href="#contenido">Saltar al contenido</a>"""

# Favicon "CA_" (HU-6.2): C y A en Space Grotesk Bold convertidas a trazos (un favicon SVG no
# carga fuentes web) y barra mostaza en la línea base, como el cursor del logo. Centrado por la
# tinta: 71/512 px a cada lado y 170/512 arriba y abajo.
FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="14" fill="#1C1322"/>
<g transform="translate(7.492 42.273) scale(0.02935)">
<path fill="#F5EEF7" d="M332 14Q202 14 126.0 -58.5Q50 -131 50 -266V-434Q50 -569 126.0 -641.5Q202 -714 332 -714Q461 -714 531.5 -643.5Q602 -573 602 -450V-444H472V-454Q472 -516 437.5 -556.0Q403 -596 332 -596Q262 -596 222.0 -553.0Q182 -510 182 -436V-264Q182 -191 222.0 -147.5Q262 -104 332 -104Q403 -104 437.5 -144.5Q472 -185 472 -246V-264H602V-250Q602 -127 531.5 -56.5Q461 14 332 14Z"/>
<path fill="#C9A6E8" d="M652.0 0 836.0 -700H1066.0L1250.0 0H1114.0L1076.0 -154H826.0L788.0 0ZM857.0 -276H1045.0L960.0 -617H942.0Z"/>
<rect fill="#F2B33D" x="1340.0" y="-100.0" width="280.0" height="100.0"/>
</g>
</svg>
"""

def escribir_estilos():
    """DT-1: una sola hoja de estilos para todo el sitio (docs/assets/estilos.css)."""
    (DIR_DOCS / "assets").mkdir(parents=True, exist_ok=True)
    (DIR_DOCS / "assets" / "estilos.css").write_text(CSS.strip() + "\n", encoding="utf-8")
    (DIR_DOCS / "assets" / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")

def pie_scripts():
    return f"<script>{JS_FORM}</script>\n</body>\n</html>"

def formulario(idc, compacto=False, raiz=""):
    activo = "1" if URL_SUSCRIPCION else "0"
    accion = f' action="{esc(URL_SUSCRIPCION)}" method="post"' if URL_SUSCRIPCION else ""
    nota = ("Sin spam. Cancela cuando quieras." if compacto
            else "Un correo cada lunes. Sin spam, cancela cuando quieras.")
    return f"""
<form class="form" data-activo="{activo}"{accion} novalidate>
  <input type="hidden" name="embed" value="1">
  <div class="form-fila">
    <label for="{idc}" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);">Correo electrónico</label>
    <input id="{idc}" name="email" type="email" inputmode="email" autocomplete="email" placeholder="tu@correo.com" required aria-describedby="{idc}-nota">
    <button type="submit">Suscribirme</button>
  </div>
  <label class="form-acepto"><input type="checkbox" name="acepto" value="1">
    <span>Acepto recibir el boletín de Código Abierto cada lunes y la <a href="{raiz}privacidad.html">política de privacidad</a>. Puedo darme de baja con un clic.</span></label>
  <p class="form-nota" id="{idc}-nota" role="status" aria-live="polite">{nota}</p>
</form>"""

# --------------------------------------------------------- 4. LANDING HTML --

TEMAS = [
    ("01", "IA aplicada y herramientas",
     "Casos reales, prompts que funcionan y las herramientas que sí vale la pena probar esta semana."),
    ("02", "Análisis de datos y tips prácticos",
     "SQL, Power BI y Python: consultas, modelos y trucos que puedes usar el mismo lunes."),
    ("03", "Automatización y menos trabajo manual",
     "Casos de procesos operativos que dejaron de hacerse a mano: qué se automatizó, con qué y cuántas horas se recuperaron."),
    ("04", "Marketing digital y tendencias LATAM",
     "Qué está funcionando en la región, con datos y sin humo de gurús."),
]

# Tips de respaldo: solo se usan mientras el historial no tenga suficientes
# tips reales (las primeras semanas). Se van reemplazando solos.
SNIPPETS_RESPALDO = [
    {
        "titulo": "Ventas del año anterior en DAX",
        "herramienta": "DAX",
        "codigo": "// Compara periodos sin crear tablas extra\n"
                  "Ventas LY = CALCULATE(\n"
                  "    [Ventas], SAMEPERIODLASTYEAR(Calendario[Fecha])\n"
                  ")",
        "cuerpo": "Úsalo con una tabla de fechas marcada como calendario para evitar contextos raros.",
    },
    {
        "titulo": "Top 3 por categoría en SQL",
        "herramienta": "Oracle SQL",
        "codigo": "SELECT categoria, producto, total\n"
                  "FROM (SELECT c.*,\n"
                  "             ROW_NUMBER() OVER (PARTITION BY categoria\n"
                  "                                ORDER BY total DESC) rn\n"
                  "      FROM ventas c)\n"
                  "WHERE rn <= 3;",
        "cuerpo": "Window functions vencen a las subconsultas correlacionadas: menos lecturas, mismo resultado.",
    },
    {
        "titulo": "Perfilado rápido en Python",
        "herramienta": "Python",
        "codigo": "import pandas as pd\n\n"
                  "# % de nulos por columna, ordenado\n"
                  "nulos = df.isna().mean().sort_values(ascending=False)\n"
                  "print((nulos * 100).round(1))",
        "cuerpo": "Antes de modelar, revisa nulos: ahí empieza la mayoría de los errores.",
    },
]

def tips_para_landing(indice, cantidad=3):
    """Toma los tips reales de las ediciones más recientes. Si aún no hay
    suficientes, completa con los de respaldo."""
    tips = []
    for e in indice:
        t = e.get("tip") or {}
        if t.get("codigo") and t.get("titulo"):
            tips.append({
                "titulo": t["titulo"],
                "herramienta": t.get("herramienta", ""),
                "codigo": t["codigo"],
                "cuerpo": t.get("cuerpo", ""),
                "numero": e["numero"],
            })
        if len(tips) >= cantidad:
            break
    if len(tips) < cantidad:
        tips += SNIPPETS_RESPALDO[: cantidad - len(tips)]
    return tips[:cantidad]

def html_snippets(indice):
    salida = ""
    for i, s in enumerate(tips_para_landing(indice)):
        # Si el tip viene de una edición real, se enlaza a ella
        num = s.get("numero")
        etiqueta = f"Tip de la edición {esc(num)}" if num else "Tip de la semana"
        pie = esc(s.get("cuerpo", ""))
        if num:
            pie += f' <a href="ediciones/{esc(num)}.html">Ver la edición {esc(num)}</a>'
        salida += f"""
      <article class="snip">
        <header class="snip-top">
          <div style="min-width:0">
            <p class="snip-lbl">{etiqueta}</p>
            <h3>{esc(s['titulo'])}</h3>
          </div>
          <span class="chip">{esc(s.get('herramienta',''))}</span>
        </header>
        <pre><code>{resaltar(s['codigo'], s.get('herramienta',''))}</code></pre>
        <p class="snip-pie">{pie}</p>
      </article>"""
    return salida

def fecha_corta(fecha_iso):
    try:
        d = datetime.date.fromisoformat(fecha_iso)
        return f"{d.day} {MESES[d.month-1][:3]}"
    except Exception:
        return fecha_iso

def html_lista_ediciones(indice, limite=EDICIONES_EN_PORTADA):
    """Portada: las últimas ediciones como una línea de lunes."""
    if not indice:
        return ('<div class="vacio">La primera edición se publica el próximo lunes. '
                'Suscríbete para no perdértela.</div>')
    filas = ""
    for i, e in enumerate(indice[:limite]):
        resumen = f"<p>{esc(e['resumen'])}</p>" if i < 2 else ""
        filas += f"""
      <li{' class="hoy"' if i == 0 else ''}>
        <a href="ediciones/{esc(e['numero'])}.html">
          <time datetime="{esc(e['fecha'])}">{esc(fecha_corta(e['fecha']))}</time>
          <div style="min-width:0">
            <span class="n">{"Edición especial" if e.get("especial") else "Edición " + esc(num(e['numero']))}</span>
            <h3>{esc(e['titulo'])}</h3>
            {resumen}
          </div>
        </a>
      </li>"""
    pie = ""
    if len(indice) > limite:
        pie = f"""
      <div class="lunes-pie">
        <a class="btn-borde grande" href="archivo.html">Ver las {len(indice)} ediciones</a>
      </div>"""
    return f'<ol class="lunes">{filas}</ol>{pie}'

def agrupar_por_mes(indice):
    """[(\"Noviembre 2026\", [ediciones...]), ...] del mes más reciente al más antiguo."""
    grupos = []
    for e in sorted(indice, key=lambda x: (x.get("fecha", ""), x["numero"]), reverse=True):
        try:
            d = datetime.date.fromisoformat(e["fecha"])
            nombre = f"{MESES[d.month-1].capitalize()} {d.year}"
        except Exception:
            nombre = "Sin fecha"
        if grupos and grupos[-1][0] == nombre:
            grupos[-1][1].append(e)
        else:
            grupos.append((nombre, [e]))
    return grupos

def pie_copy(raiz="", extra=""):
    """Línea final del pie, con el enlace a la política de privacidad (HU-7.2)."""
    return (f'<div class="copy"><p>© {datetime.date.today().year} Código Abierto.{extra} '
            f'<a href="{raiz}privacidad.html">Privacidad</a></p></div>')

def contacto_privacidad():
    """Canal para ejercer los derechos: el correo si el PO lo definió; si no, LinkedIn."""
    if CONTACTO_PRIVACIDAD:
        c = esc(CONTACTO_PRIVACIDAD)
        return f'escríbeme a <a href="mailto:{c}">{c}</a>'
    linkedin = dict(REDES).get("LinkedIn", "")
    return f'escríbeme por <a href="{esc(linkedin)}" target=_blank rel=noopener>LinkedIn</a>'

def render_privacidad():
    """Política de privacidad y términos de suscripción (HU-7.2)."""
    contacto = contacto_privacidad()
    return (
        cabeza("Política de privacidad | Código Abierto",
               "Qué datos guarda Código Abierto, para qué, dónde y cómo ejercer tus derechos "
               "según la Ley 29733 de Protección de Datos Personales del Perú.",
               f"{URL_BASE}/privacidad.html")
        + f"""
<header class="top">
  <a class="marca" href="./"><span class="cursor">Código <span class="lila">Abierto</span></span></a>
  <a class="btn-borde" href="./">Inicio</a>
</header>

<main id="contenido">
  <section class="bloque" style="padding:48px 0 72px">
    <div class="wrap-sm legal">
      <p class="kicker">Privacidad</p>
      <h1 class="h2" style="margin-top:14px">Política de privacidad y términos de suscripción</h1>
      <p>Última actualización: {esc(fecha_legible(PRIVACIDAD_VIGENTE))}. En corto: solo guardo tu correo, solo lo uso
        para enviarte Código Abierto cada lunes y te puedes ir cuando quieras con un clic.</p>

      <h2>Quién es el responsable</h2>
      <p>El responsable del tratamiento de tus datos es <strong>{esc(RESPONSABLE)}</strong>, autor de Código Abierto,
        en Perú. Para cualquier consulta sobre tus datos, {contacto}.</p>

      <h2>Qué dato guardo</h2>
      <p>Solo tu <strong>correo electrónico</strong>, que tú escribes en el formulario de suscripción. No pido tu nombre,
        teléfono ni ningún dato sensible. El servicio de envío registra además la fecha de suscripción y, como
        cualquier herramienta de correo, si se abre un correo o se hace clic en sus enlaces, para medir los envíos.</p>

      <h2>Para qué lo uso</h2>
      <p>Para enviarte la edición semanal de Código Abierto (cada lunes) y, de vez en cuando, una edición especial del
        mismo boletín. Nunca lo vendo, lo alquilo ni lo comparto para publicidad de terceros.</p>

      <h2>Con qué permiso</h2>
      <p>Con tu <strong>consentimiento</strong>: marcas la casilla del formulario (nunca viene marcada) y confirmas la
        suscripción desde el correo que te llega (doble confirmación). Puedes retirar tu consentimiento cuando quieras.</p>

      <h2>Dónde se guarda</h2>
      <p>Tu correo se guarda en <strong>Buttondown</strong>, el servicio que envía el boletín, con servidores en
        <strong>Estados Unidos</strong>. Eso es una transferencia internacional de datos, que aceptas al suscribirte y
        que se hace solo para enviarte el boletín. Tu correo nunca se guarda en el código ni en las páginas de este sitio.</p>
      <p>El sitio se publica en GitHub Pages y usa las fuentes de Google Fonts: como en cualquier web, esos servicios
        reciben tu dirección IP al cargar la página. Este sitio no usa cookies ni herramientas de analítica.</p>

      <h2>Cuánto tiempo</h2>
      <p>Mientras sigas suscrito. Si te das de baja, dejas de recibir correos de inmediato. Si además me pides
        borrar tu correo, lo elimino de Buttondown y te confirmo cuando esté hecho.</p>

      <h2>Tus derechos</h2>
      <p>Según la Ley 29733 de Protección de Datos Personales y su reglamento (Decreto Supremo 016-2024-JUS),
        tienes derecho a:</p>
      <ul>
        <li><strong>Acceso:</strong> saber qué datos tuyos tengo.</li>
        <li><strong>Rectificación:</strong> corregir tu correo si está mal.</li>
        <li><strong>Cancelación:</strong> pedir que lo borre.</li>
        <li><strong>Oposición:</strong> pedir que deje de usarlo.</li>
      </ul>
      <p>Para darte de baja basta el enlace que trae cada correo. Para los demás derechos, {contacto}
        indicando el correo suscrito, y te respondo dentro de los plazos que fija la ley. Si no quedas conforme,
        puedes reclamar ante la Autoridad Nacional de Protección de Datos Personales (ANPD) del Ministerio de
        Justicia y Derechos Humanos.</p>

      <h2>Términos de la suscripción</h2>
      <ul>
        <li>La suscripción es gratuita y solo para mayores de 18 años.</li>
        <li>El contenido es informativo: no es asesoría profesional, legal ni financiera.</li>
        <li>Los enlaces llevan a sitios de terceros con sus propias políticas.</li>
        <li>Si esta política cambia, actualizo la fecha de arriba y lo aviso en el boletín.</li>
      </ul>
    </div>
  </section>
</main>

<footer>
  {pie_copy()}
</footer>
"""
        + pie_scripts()
    )

def render_archivo(indice):
    bloques = ""
    for i, (mes, eds) in enumerate(agrupar_por_mes(indice)):
        filas = "".join(
            f"""
          <li>
            <a href="ediciones/{esc(e['numero'])}.html">
              <div class="meta"><span class="n">{"Especial" if e.get("especial") else esc(num(e['numero']))}</span><span class="f">{esc(fecha_legible(e['fecha']))}</span></div>
              <div style="min-width:0"><h3>{esc(e['titulo'])}</h3></div>
            </a>
          </li>"""
            for e in eds
        )
        n = len(eds)
        bloques += f"""
      <details class="mes"{" open" if i == 0 else ""}>
        <summary>{esc(mes)}<span class="cuenta">{n} edici{"ón" if n == 1 else "ones"}</span></summary>
        <ul class="lista compacta">{filas}</ul>
      </details>"""
    if not bloques:
        bloques = '<div class="vacio">Todavía no hay ediciones publicadas.</div>'
    return (
        cabeza(
            "Archivo de ediciones | Código Abierto",
            "Todas las ediciones de Código Abierto, la newsletter semanal de IA, datos "
            "y marketing para LATAM, agrupadas por mes.",
            f"{URL_BASE}/archivo.html",
        )
        + f"""
<header class="top">
  <a class="marca" href="./"><span class="cursor">Código <span class="lila">Abierto</span></span></a>
  <a class="btn-borde" href="./">Inicio</a>
</header>

<main id="contenido">
  <section class="bloque" style="padding:48px 0 72px">
    <div class="wrap-sm">
      <p class="kicker">Archivo</p>
      <h1 class="h2" style="margin-top:14px">Todas las ediciones</h1>
      <p class="sub">{len(indice)} ediciones publicadas, agrupadas por mes. Toca un mes para verlo.</p>
      <div class="archivo">{bloques}
      </div>
    </div>
  </section>
</main>

<footer>
  {pie_copy()}
</footer>
"""
        + pie_scripts()
    )

def html_semana(indice):
    """Tarjeta del hero con la edición más reciente."""
    if not indice:
        return ""
    e = indice[0]
    return f"""
      <a class="semana" href="ediciones/{esc(e['numero'])}.html">
        <span class="meta"><span>Esta semana</span><span><span class="n">{esc(etiqueta_corta(e))}</span> {esc(fecha_legible(e['fecha']))}</span></span>
        <h2>{esc(e['titulo'])}</h2>
        <p>{esc(e['resumen'])}</p>
        <span class="ir">Leer la edición</span>
      </a>"""

def redes_visibles():
    """Solo las redes con una URL real; las que tienen "#" se ocultan (HU-4.2)."""
    return [(l, h) for l, h in REDES if h.startswith("https://")]


def render_landing(indice):
    redes = "".join(
        f'<li><a href="{esc(h)}"{" target=_blank rel=noopener" if h.startswith("http") else ""}>{esc(l)}</a></li>'
        for l, h in redes_visibles()
    )
    temas = "".join(
        f"""
      <div>
        <div class="tarjeta">
          <h3>{esc(t)}</h3>
          <p>{esc(b)}</p>
        </div>
      </div>"""
        for i, (n, t, b) in enumerate(TEMAS)
    )
    return (
        cabeza(
            "Código Abierto — Newsletter de IA, datos y marketing",
            "Newsletter semanal en español para LATAM: IA aplicada, análisis de datos, "
            "automatización y marketing digital. Cada lunes, sin filtro.",
            f"{URL_BASE}/",
        )
        + f"""
<header class="top">
  <a class="marca" href="./"><span class="cursor">Código <span class="lila">Abierto</span></span></a>
  <nav class="nav-top" aria-label="Principal">
    <a href="archivo.html">Archivo</a>
    <a class="btn-borde" href="#suscribirse">Suscribirme</a>
  </nav>
</header>

<main id="contenido">
  <section class="hero hero-marca" id="suscribirse">
    <div class="hero-in">
      <h1>Código <span class="lila">Abierto</span></h1>
      <p class="lede">Cada lunes te cuento, en simple, lo que pasó esta semana con la IA, los datos y el marketing digital.</p>
      {formulario("email-hero")}
    </div>
  </section>

  <section class="bloque" id="ediciones">
    <div class="wrap">
      <h2 class="h2">Últimas ediciones</h2>
      {html_lista_ediciones(indice)}
    </div>
  </section>

  <section class="bloque">
    <div class="wrap">
      <div>
        <h2 class="h2">Qué encontrarás</h2>
        <p class="sub">Cuatro frentes, un solo correo. Corto, aplicable y en español.</p>
      </div>
      <div class="rejilla-2">{temas}</div>
    </div>
  </section>

  <section class="bloque bloque-alt">
    <div class="wrap">
      <div>
        <h2 class="h2">Tips rápidos</h2>
        <p class="sub">Los últimos snippets publicados. Cópialos y úsalos hoy mismo.</p>
      </div>
      <div class="rejilla-3">{html_snippets(indice)}</div>
    </div>
  </section>

  <section class="bloque bloque-alt">
    <div class="wrap dos-col">
      <div><h2 class="h2">Sobre mí</h2></div>
      <div>
        <p class="prosa">Soy analista de datos y producto en el sector seguros. Trabajo todos los días con
          <strong>Oracle SQL</strong>, <strong>Power BI</strong> y <strong>Python</strong>,
          y me obsesiona automatizar lo que no debería hacerse a mano.</p>
        <p class="prosa">Escribo <strong>Código Abierto</strong> para compartir lo que aprendo aplicando
          IA y datos a problemas de negocio reales en LATAM: sin teoría inflada, con ejemplos
          que puedes reutilizar.</p>
      </div>
    </div>
  </section>
</main>

<footer>
  <div class="wrap pie-grid">
    <div>
      <h3 class="rotulo">Sígueme</h3>
      <ul class="redes">{redes}</ul>
    </div>
  </div>
  {pie_copy()}
</footer>
"""
        + pie_scripts()
    )

def render_gracias(indice):
    """Página a la que Buttondown redirige tras confirmar la suscripción (HU-5.2).
    En Buttondown: Settings → Subscribing → redirect tras confirmar → URL_BASE/gracias.html"""
    return (
        cabeza("Suscripción confirmada — Código Abierto",
               "Ya estás suscrito a Código Abierto: cada lunes, IA, datos y marketing digital en tu correo.",
               f"{URL_BASE}/gracias.html").replace(
            '<meta name="author"', '<meta name="robots" content="noindex">\n<meta name="author"', 1)
        + f"""
<header class="top">
  <a class="marca" href="./"><span class="cursor">Código <span class="lila">Abierto</span></span></a>
  <nav class="nav-top" aria-label="Principal">
    <a href="archivo.html">Archivo</a>
  </nav>
</header>

<main id="contenido">
  <section class="hero hero-marca">
    <div class="hero-in">
      <p class="kicker">Suscripción confirmada</p>
      <h1>Ya estás <span class="lila">dentro</span></h1>
      <p class="lede">El próximo lunes te llega Código Abierto a tu correo. Si no lo ves, búscalo en Promociones
        y muévelo a Principal para no perderte ninguna edición.</p>
    </div>
  </section>

  <section class="bloque">
    <div class="wrap">
      <h2 class="h2">Mientras tanto, lee la última</h2>
      <div style="margin-top:24px">{html_semana(indice)}</div>
      <p class="sub" style="margin-top:24px"><a href="archivo.html">Ver todas las ediciones</a></p>
    </div>
  </section>
</main>

<footer>
  {pie_copy(extra=" Te das de baja con un clic desde cualquier correo.")}
</footer>
"""
        + pie_scripts()
    )

# --------------------------------------------------------- 5. EDICION HTML --

def html_historia(h, etiqueta, delay):
    # Bloque antes/despues: solo lo traen las historias de automatizacion
    flujo = ""
    if h.get("antes_despues"):
        flujo = f"""
          <div class="flujo">
            <p class="t">De manual a automático</p>
            <p>{esc(h['antes_despues'])}</p>
          </div>"""

    ahorro = ""
    if h.get("ahorro"):
        ahorro = f"""
          <div><span class="ahorro"><span class="et2">Ahorro</span> {esc(h['ahorro'])}</span></div>"""

    # Si la historia no tiene fuente (caso de automatizacion sin noticia), no
    # se muestra un enlace vacio
    enlace = ""
    if h.get("enlace") and h.get("fuente"):
        enlace = f"""
          <a class="leer" href="{esc(h['enlace'])}" target="_blank" rel="noopener">
            Leer más en {esc(h['fuente'])}</a>"""

    return f"""
      <div>
        <article class="historia">
          <span class="et">{esc(etiqueta)}</span>
          <h3>{esc(h.get('titulo'))}</h3>
          {parrafos(h.get('cuerpo'))}
          {flujo}
          {ahorro}
          <div class="latam">
            <p class="t">Ángulo LATAM</p>
            <p>{esc(h.get('angulo_latam'))}</p>
          </div>
          {enlace}
        </article>
      </div>"""

def html_seccion_latam(casos, alt=True):
    """Sección «LATAM en acción» (HU-8.2). Sin casos verificados, no aparece."""
    if not casos:
        return ""
    tarjetas = ""
    for caso in casos:
        quien = " · ".join(x for x in (caso.get("empresa"), caso.get("pais")) if x)
        mejora = ""
        if caso.get("que_mejoro"):
            mejora = f"""
          <div class="flujo">
            <p class="t">Qué mejoró</p>
            <p>{esc(caso['que_mejoro'])}</p>
          </div>"""
        enlace = ""
        if caso.get("enlace") and caso.get("fuente"):
            enlace = f"""
          <a class="leer" href="{esc(caso['enlace'])}" target="_blank" rel="noopener">
            Leer más en {esc(caso['fuente'])}</a>"""
        tarjetas += f"""
      <div>
        <article class="historia">
          <span class="et">{esc(quien or "LATAM")}</span>
          <h3>{esc(caso.get('titulo'))}</h3>
          {parrafos(caso.get('que_hizo'))}
          {mejora}
          {enlace}
        </article>
      </div>"""
    clase = "bloque bloque-alt" if alt else "bloque"
    return f"""
  <section class="{clase}" style="padding:64px 0">
    <div class="wrap">
      <div><h2 class="h2" style="font-size:var(--t-4xl)">LATAM en acción</h2>
        <p class="sub">Empresas de la región que ya usan IA, datos o automatización.</p></div>
      <div class="rejilla-2" style="margin-top:32px">{tarjetas}</div>
    </div>
  </section>"""

def html_seccion_historias(titulo, etiqueta, historias, alt=False):
    if not historias:
        return ""
    tarjetas = "".join(
        html_historia(h, etiqueta, i * 90) for i, h in enumerate(historias)
    )
    clase = "bloque bloque-alt" if alt else "bloque"
    return f"""
  <section class="{clase}" style="padding:64px 0">
    <div class="wrap">
      <div><h2 class="h2" style="font-size:var(--t-4xl)">{esc(titulo)}</h2></div>
      <div class="rejilla-2" style="margin-top:32px">{tarjetas}</div>
    </div>
  </section>"""

def render_edicion(c, numero_str, fecha_iso, indice, especial=False):
    portada = c["portada"]
    tip = c.get("tip_analista", {}) or {}
    dato = c.get("dato", {}) or {}

    # Otras ediciones (para navegar sin volver a la landing)
    otras = [e for e in indice if e["numero"] != numero_str][:3]
    bloque_otras = ""
    if otras:
        filas = "".join(
            f"""
        <li>
          <a href="{esc(e['numero'])}.html">
            <div class="meta"><span class="n">{esc(num(e['numero']))}</span><span class="f">{esc(fecha_legible(e['fecha']))}</span></div>
            <div style="min-width:0"><h3>{esc(e['titulo'])}</h3></div>
          </a>
        </li>"""
            for e in otras
        )
        bloque_otras = f"""
  <section class="bloque" style="padding:64px 0">
    <div class="wrap">
      <div><h2 class="h2" style="font-size:var(--t-3xl)">Otras ediciones</h2></div>
      <ul class="lista compacta" style="margin-top:28px;border-top:1px solid var(--line)">{filas}</ul>
      <p style="margin-top:20px"><a class="btn-borde" href="../archivo.html">Ver las {len(indice)} ediciones</a></p>
    </div>
  </section>"""

    bloque_tip = ""
    if tip.get("titulo") or tip.get("cuerpo") or tip.get("codigo"):
        if tip.get("codigo"):
            cuerpo_pre = resaltar(tip["codigo"], tip.get("herramienta", ""))
            pie_tip = (f'<p class="snip-pie">{esc(tip.get("cuerpo",""))}</p>'
                       if tip.get("cuerpo") else "")
        else:
            # Ediciones antiguas sin campo "codigo": el cuerpo va como texto
            cuerpo_pre = f'<span style="white-space:pre-wrap">{esc(tip.get("cuerpo"))}</span>'
            pie_tip = ""
        bloque_tip = f"""
        <div>
          <article class="snip">
            <header class="snip-top">
              <div style="min-width:0">
                <p class="snip-lbl">Tip del analista</p>
                <h3>{esc(tip.get('titulo'))}</h3>
              </div>
              <span class="chip">{esc(tip.get('herramienta',''))}</span>
            </header>
            <pre><code>{cuerpo_pre}</code></pre>
            {pie_tip}
          </article>
        </div>"""

    bloque_dato = ""
    if dato.get("cifra"):
        bloque_dato = f"""
        <div>
          <div class="cifra">
            <p class="n">{esc(dato.get('cifra'))}</p>
            <p>{esc(dato.get('contexto'))}</p>
          </div>
        </div>"""

    fila_tip = ""
    if bloque_tip or bloque_dato:
        fila_tip = f"""
  <section class="bloque bloque-alt" style="padding:64px 0">
    <div class="wrap rejilla-tip">{bloque_tip}{bloque_dato}</div>
  </section>"""

    bloque_llevar = ""
    if c.get("para_llevar"):
        bloque_llevar = f"""
  <section class="bloque" style="padding:72px 0">
    <div class="wrap-sm" style="text-align:center">
      <div>
        <p class="kicker">Para llevar</p>
        <p class="llevar">{esc(c['para_llevar'])}</p>
      </div>
    </div>
  </section>"""

    titulo_pagina = (f"Edición especial — {portada.get('titulo','')} | Código Abierto" if especial
                     else f"Edición {num(numero_str)} — {portada.get('titulo','')} | Código Abierto")
    descripcion = resumen_corto(portada.get("cuerpo"), 150)

    return (
        cabeza(titulo_pagina, descripcion, f"{URL_BASE}/ediciones/{numero_str}.html", raiz="../")
        + f"""
<header class="top">
  <a class="marca" href="../"><span class="cursor">Código <span class="lila">Abierto</span></span></a>
  <a class="btn-borde" href="../archivo.html">Todas las ediciones</a>
</header>

<main id="contenido">
  <section class="hero">
    <div class="hero-in" style="display:block;max-width:860px;padding:64px 20px">
      <div>
        <p class="kicker">{"Edición especial" if especial else "Edición " + esc(num(numero_str))}, {esc(fecha_legible(fecha_iso))}</p>
        <h1 style="font-size:var(--t-6xl);margin-top:18px;max-width:22ch">{esc(portada.get('titulo'))}</h1>
      </div>
    </div>
  </section>

  <section class="bloque" style="padding:64px 0">
    <div class="wrap-sm" style="max-width:860px">
      <div>
        <article class="destacada">
          <span class="et">Portada</span>
          {parrafos(portada.get('cuerpo'))}
          <div class="latam">
            <p class="t">Ángulo LATAM</p>
            <p>{esc(portada.get('angulo_latam'))}</p>
          </div>
          <a class="leer" href="{esc(portada.get('enlace',''))}" target="_blank" rel="noopener">
            Leer más en {esc(portada.get('fuente',''))}</a>
        </article>
      </div>
    </div>
  </section>
{html_seccion_historias("Inteligencia artificial", "IA", c.get("ia", []), alt=True)}
{html_seccion_historias("Marketing", "Marketing", c.get("marketing", []))}
{html_seccion_historias("Datos", "Datos", c.get("datos", []), alt=True)}
{html_seccion_historias("Automatización", "Automatización", c.get("automatizacion", []))}
{html_seccion_latam(c.get("latam_en_accion", []))}
{fila_tip}
{bloque_llevar}
{bloque_otras}
</main>

<footer>
  <div class="wrap pie-grid" style="padding-top:56px;padding-bottom:56px">
    <div>
      <h2 class="h2" style="font-size:var(--t-3xl)">Únete a Código Abierto</h2>
      <p class="sub">IA, datos y marketing en tu correo cada lunes por la mañana.</p>
      <div style="max-width:28rem;margin-top:24px">{formulario("email-edicion", compacto=True, raiz="../")}</div>
    </div>
  </div>
  {pie_copy("../")}
</footer>
"""
        + pie_scripts()
    )

# ------------------------------------------------- 6. CORREO (épica 5) -----
# HTML de correo: tablas y estilos en línea para que Gmail y Outlook lo respeten (HU-5.5, DT-6).
# Es una plantilla aparte de la web: los cambios del CSS del sitio no la rompen.

C_BG, C_CARD, C_LINEA, C_TEXTO, C_SUAVE, C_CLARO = "#1C1322", "#281B30", "#3D2B48", "#F5EEF7", "#BBA8C6", "#DCCFE3"
C_MOSTAZA, C_SOBRE_MOSTAZA, C_LILA = "#F2B33D", "#21160A", "#C9A6E8"
F_TITULO = "'Space Grotesk',Arial,Helvetica,sans-serif"
F_UI = "'DM Sans',Arial,Helvetica,sans-serif"
F_CITA = "Georgia,'Times New Roman',serif"

SECCIONES_CORREO = [("ia", "IA aplicada"), ("datos", "Datos"),
                    ("automatizacion", "Automatización"), ("latam_en_accion", "LATAM en acción"),
                    ("marketing", "Marketing")]

def _frase(texto, limite):
    """Hasta la primera frase completa si cabe; si no, corta en palabra."""
    texto = (texto or "").strip()
    m = re.match(r"(.+?[.!?])(\s|$)", texto, re.S)
    if m and len(m.group(1)) <= limite:
        return m.group(1)
    return resumen_corto(texto, limite=limite)

def _primer_parrafo(texto, limite=230):
    return resumen_corto((texto or "").split("\n\n")[0], limite=limite)

def id_especial(fecha_iso):
    """Nombre de archivo de una edición especial: ediciones/especial-AAAA-MM-DD.html."""
    return f"especial-{fecha_iso}"

def render_correo(c, numero_str, fecha_iso, especial=False):
    """Correo compacto de la edición, según la maqueta aprobada por el PO.
    Una sola noticia por sección (pedido del PO, 2026-12-06): el resto se lee en la web,
    así que todos los enlaces llevan a la página de la edición.
    especial=True: edición fuera del calendario, con su propia página en la web."""
    url = (f"{URL_BASE}/ediciones/{id_especial(fecha_iso)}.html" if especial
           else f"{URL_BASE}/ediciones/{numero_str}.html")
    portada = c.get("portada", {}) or {}
    titulo = esc(portada.get("titulo") or c.get("titulo", ""))
    filas, total = "", 0
    for clave, nombre in SECCIONES_CORREO:
        historias = c.get(clave) or []
        total += len(historias)
        if not historias:
            continue
        h = historias[0]
        fuente = (f'<p style="margin:4px 0 0;font-family:{F_UI};font-size:12px;color:{C_SUAVE}">{esc(h["fuente"])}</p>'
                  if h.get("fuente") else "")
        filas += f"""
<tr><td style="padding:12px 0;border-bottom:1px solid {C_LINEA};text-align:left">
<p style="margin:0 0 4px;font-family:{F_UI};font-size:12px;font-weight:600;color:{C_LILA}">{esc(nombre)}</p>
<a href="{esc(url)}" style="font-family:{F_TITULO};font-size:16px;font-weight:600;line-height:1.3;color:{C_TEXTO};text-decoration:none">{esc(h.get('titulo', ''))}</a>{fuente}</td></tr>"""
    resto = total - sum(1 for clave, _ in SECCIONES_CORREO if c.get(clave))
    mas = (f'<p style="margin:10px 0 0;font-family:{F_UI};font-size:13px;line-height:1.45;color:{C_CLARO}">'
           f'{"Hay " + str(resto) + (" noticias más" if resto != 1 else " noticia más") + " en la web." if resto > 0 else "La edición completa está en la web."} '
           f'<a href="{esc(url)}" style="color:{C_MOSTAZA}">Leerlas</a></p>') if filas else ""
    dato, tip = c.get("dato") or {}, c.get("tip_analista") or {}
    tarjetas = ""
    tip_texto = (f'<p style="margin:6px 0 0;font-family:{F_UI};font-size:13px;line-height:1.45;color:{C_CLARO}">'
                 f'El código, listo para copiar, está en la web. <a href="{esc(url)}" style="color:{C_MOSTAZA}">Ver el código</a></p>')
    if dato.get("cifra") or tip.get("titulo"):
        celda = (f'style="width:50%;vertical-align:top;background:{C_CARD};border:1px solid {C_LINEA};'
                 f'border-radius:10px;padding:14px 16px"')
        izq = (f"""<td {celda}><p style="margin:0;font-family:{F_UI};font-size:12px;color:{C_SUAVE}">Dato de la semana</p>
<p style="margin:4px 0 0;font-family:{F_TITULO};font-size:34px;font-weight:700;line-height:1;color:{C_LILA}">{esc(dato.get('cifra', ''))}</p>
<p style="margin:6px 0 0;font-family:{F_UI};font-size:13px;line-height:1.45;color:{C_CLARO}">{esc(resumen_corto(dato.get('contexto', ''), 110))}</p></td>"""
               if dato.get("cifra") else "")
        der = (f"""<td {celda}><p style="margin:0;font-family:{F_UI};font-size:12px;color:{C_SUAVE}">Tip del analista</p>
<p style="margin:4px 0 0;font-family:{F_TITULO};font-size:15px;font-weight:600;line-height:1.3;color:{C_TEXTO}">{esc(tip.get('titulo', ''))}</p>
{tip_texto}</td>"""
               if tip.get("titulo") else "")
        hueco = '<td style="width:12px;font-size:0;line-height:0">&nbsp;</td>' if izq and der else ""
        tarjetas = f"""<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:18px;border-collapse:separate"><tr>{izq}{hueco}{der}</tr></table>"""
    latam = ""
    if portada.get("angulo_latam"):
        latam = (f'<p style="margin:8px 0 0;font-family:{F_UI};font-size:15px;line-height:1.5;color:{C_TEXTO}">'
                 f'<strong style="color:{C_LILA}">Qué significa para ti:</strong> {esc(_frase(portada["angulo_latam"], 170))}</p>')
    cita = ""
    if c.get("para_llevar"):
        cita = (f'<p style="margin:18px 0 0;padding-left:14px;border-left:3px solid {C_MOSTAZA};font-family:{F_CITA};'
                f'font-style:italic;font-size:18px;line-height:1.35;color:{C_TEXTO}">{esc(_frase(c["para_llevar"], 170))}</p>')
    previa = esc(_primer_parrafo(portada.get("cuerpo", ""), 120))
    etiqueta = (f'<span style="color:{C_MOSTAZA};font-weight:600">Edición especial</span>' if especial
                else f'Edición <span style="color:{C_LILA}">{esc(num(numero_str))}</span>')
    kicker = (f'<p style="margin:0 0 10px;font-family:{F_TITULO};font-size:13px;font-weight:600;color:{C_MOSTAZA}">'
              f'Fuera de calendario: lo más importante de esta semana, antes del lunes</p>') if especial else ""
    boton = "Leer la edición completa"
    return _fijar_color_enlaces(f"""<div style="display:none;max-height:0;overflow:hidden;opacity:0">{previa}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{C_BG}"><tr><td align="center" style="padding:20px 12px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:{C_BG};border:1px solid {C_LINEA};border-radius:12px">
<tr><td style="padding:16px 28px 12px;border-bottom:1px solid {C_LINEA}">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
<td style="font-family:{F_TITULO};font-size:17px;font-weight:700;color:{C_TEXTO}">Código Abierto<span style="color:{C_MOSTAZA}">_</span></td>
<td align="right" style="font-family:{F_UI};font-size:13px;color:{C_SUAVE}">{etiqueta}, {esc(fecha_legible(fecha_iso))}</td>
</tr></table></td></tr>
<tr><td style="padding:22px 28px 26px">
{kicker}<h1 style="margin:0;font-family:{F_TITULO};font-size:25px;font-weight:700;line-height:1.15;color:{C_TEXTO}">{titulo}</h1>
<p style="margin:10px 0 0;font-family:{F_UI};font-size:15px;line-height:1.5;color:{C_CLARO}">{esc(_frase(portada.get("cuerpo", ""), 240))}</p>
{latam}
<p style="margin:22px 0 6px;font-family:{F_TITULO};font-size:13px;font-weight:600;color:{C_SUAVE}">Una noticia de cada sección</p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:1px solid {C_LINEA}">{filas}</table>
{mas}
{tarjetas}
{cita}
<table role="presentation" cellpadding="0" cellspacing="0" style="margin-top:20px"><tr><td style="background:{C_MOSTAZA};border-radius:10px">
<a href="{esc(url)}" style="display:inline-block;padding:12px 20px;font-family:{F_UI};font-size:15px;font-weight:600;color:{C_SOBRE_MOSTAZA};text-decoration:none">{boton}</a></td></tr></table>
</td></tr>
<tr><td style="padding:12px 28px 16px;border-top:1px solid {C_LINEA};font-family:{F_UI};font-size:12px;line-height:1.5;color:{C_SUAVE}">
Te llega cada lunes porque te suscribiste a Código Abierto. <a href="{{{{ unsubscribe_url }}}}" style="color:{C_MOSTAZA}">Darme de baja</a> o <a href="{esc(url)}" style="color:{C_MOSTAZA}">verla en la web</a>.
</td></tr>
</table></td></tr></table>""")

def _fijar_color_enlaces(html_correo):
    """Buttondown pinta todos los <a> con su color de marca y pisa el estilo en línea.
    Un <span> con el color adentro del enlace sí se respeta en Gmail, Outlook y Apple Mail."""
    return re.sub(
        r'(<a [^>]*?style="[^"]*?(?<![-\w])color:([^;"]+)[^"]*"[^>]*>)(.*?)</a>',
        lambda m: f'{m.group(1)}<span style="color:{m.group(2)}">{m.group(3)}</span></a>',
        html_correo, flags=re.S)

def enviar_correo(hoy=None, ahora=None):
    """HU-5.4 y HU-5.6: manda la última edición a Buttondown.
    - Sin el secreto BUTTONDOWN_API_KEY no hace nada (el workflow sigue en verde).
    - Por defecto la deja como BORRADOR en Buttondown (modo prueba). Solo envía a todos los
      suscriptores si la variable de Actions BUTTONDOWN_MODO vale "enviar".
    - Cada edición se procesa una sola vez: la marca queda en docs/index.json ("correo")."""
    clave = os.environ.get("BUTTONDOWN_API_KEY", "").strip()
    if not clave:
        print("Sin BUTTONDOWN_API_KEY: no se manda la edición por correo.")
        return None
    indice = cargar_indice()
    if not indice:
        print("No hay ediciones para mandar.")
        return None
    e = indice[0]
    if e.get("correo"):
        print(f"La edición {e['numero']} ya se mandó a Buttondown ({e['correo']}): no se repite.")
        return None
    ahora = ahora or datetime.datetime.now(ZoneInfo("America/Lima"))
    hoy = hoy or ahora.date()
    try:
        antiguedad = (hoy - datetime.date.fromisoformat(e["fecha"])).days
    except ValueError:
        antiguedad = 99
    if antiguedad > 6:
        print(f"La última edición ({e['numero']}, {e['fecha']}) tiene más de una semana: no se manda.")
        return None
    c = json.loads((DIR_EDICIONES / f"{e['numero']}.json").read_text(encoding="utf-8"))
    enviar = os.environ.get("BUTTONDOWN_MODO", "").strip().lower() == "enviar"
    cabeceras = {"Authorization": f"Token {clave}", "Content-Type": "application/json"}
    if enviar:
        # Buttondown pide confirmar explícitamente el primer envío real de cada clave.
        cabeceras["X-Buttondown-Live-Dangerously"] = "true"
    datos = {
        "subject": f"Edición {num(e['numero'])}: {e['titulo']}",
        "body": "<!-- buttondown-editor-mode: fancy -->\n" + render_correo(c, e["numero"], e["fecha"]),
        "status": "about_to_send" if enviar else "draft",
    }
    # Hora fija: si aún no son las 7:00 del lunes de la edición, Buttondown la programa para esa hora.
    llegada = datetime.datetime.combine(datetime.date.fromisoformat(e["fecha"]), HORA_ENVIO,
                                        tzinfo=ZoneInfo("America/Lima"))
    programada = enviar and llegada > ahora + datetime.timedelta(minutes=5)
    if programada:
        datos["status"] = "scheduled"
        datos["publish_date"] = llegada.astimezone(datetime.timezone.utc).isoformat().replace("+00:00", "Z")
    r = requests.post(API_BUTTONDOWN, json=datos, headers=cabeceras, timeout=30)
    if r.status_code >= 300:
        # Nunca se imprime la clave: solo el código y el inicio de la respuesta.
        raise SystemExit(f"Buttondown respondió {r.status_code}: {r.text[:300]}")
    e["correo"] = ("programado" if programada else "enviado") if enviar else "borrador"
    ARCHIVO_INDEX.write_text(json.dumps(indice, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Edición {e['numero']} " + (
        f"programada para el {llegada:%Y-%m-%d %H:%M} (Lima)." if programada
        else "enviada a los suscriptores." if enviar
        else "guardada como borrador en Buttondown (modo prueba)."))
    return e["correo"]

def publicar_especial(c, fecha_iso):
    """Publica una edición especial en la web: ediciones/especial-AAAA-MM-DD.json y .html,
    su entrada en especiales.json, y la portada y el archivo de nuevo (pedido del PO:
    el botón del correo debe llevar a la edición). No toca index.json ni la numeración."""
    ide = id_especial(fecha_iso)
    portada = c.get("portada") or {}
    datos = {"numero": ide, "fecha": fecha_iso, "titulo": portada.get("titulo", ""), "especial": True,
             **{k: c.get(k) for k in ("portada", "ia", "marketing", "datos", "automatizacion",
                                       "latam_en_accion", "tip_analista", "dato", "para_llevar")}}
    DIR_EDICIONES.mkdir(parents=True, exist_ok=True)
    (DIR_EDICIONES / f"{ide}.json").write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    especiales = [e for e in cargar_especiales() if e["numero"] != ide]
    especiales.insert(0, {"numero": ide, "fecha": fecha_iso, "titulo": datos["titulo"],
                          "resumen": resumen_corto(portada.get("cuerpo", "")),
                          "url_html": f"{URL_BASE}/ediciones/{ide}.html"})
    ARCHIVO_ESPECIALES.write_text(json.dumps(especiales, ensure_ascii=False, indent=2), encoding="utf-8")
    indice = cargar_indice()
    (DIR_EDICIONES / f"{ide}.html").write_text(
        render_edicion(datos, ide, fecha_iso, indice, especial=True), encoding="utf-8")
    (DIR_DOCS / "index.html").write_text(render_landing(indice_publico(indice)), encoding="utf-8")
    (DIR_DOCS / "archivo.html").write_text(render_archivo(indice_publico(indice)), encoding="utf-8")
    print(f"Edición especial publicada en la web: ediciones/{ide}.html")
    return ide

def enviar_especial(hoy=None):
    """Edición especial fuera del calendario (pedido del PO, 2026-12-06): noticias de esta
    semana con Gemini. La publica en la web (publicar_especial) y la deja SOLO como borrador
    en Buttondown. No toca index.json ni la numeración: la edición del lunes sale como siempre.
    Quien la lance debe hacer commit de docs/ para que se vea en el sitio."""
    clave = os.environ.get("BUTTONDOWN_API_KEY", "").strip()
    if not clave:
        raise SystemExit("Falta el secreto BUTTONDOWN_API_KEY.")
    hoy = hoy or datetime.datetime.now(ZoneInfo("America/Lima")).date()
    noticias = recolectar_noticias()
    if not noticias:
        raise SystemExit("No se pudieron recolectar noticias.")
    c = validar_enlaces(generar_contenido(noticias), noticias)
    publicar_especial(c, hoy.isoformat())
    html_correo = render_correo(c, "especial", hoy.isoformat(), especial=True)
    titulo = (c.get("portada") or {}).get("titulo", "Lo más importante de la semana")
    datos = {"subject": f"Edición especial: {titulo}",
             "body": "<!-- buttondown-editor-mode: fancy -->\n" + html_correo,
             "status": "draft"}
    r = requests.post(API_BUTTONDOWN, json=datos,
                      headers={"Authorization": f"Token {clave}", "Content-Type": "application/json"},
                      timeout=30)
    if r.status_code >= 300:
        raise SystemExit(f"Buttondown respondió {r.status_code}: {r.text[:300]}")
    print(f"Edición especial guardada como BORRADOR en Buttondown: {datos['subject']}")
    return html_correo

# ----------------------------------------------------------------- MAIN -----

def main():
    ahora = datetime.datetime.now(ZoneInfo("America/Lima"))
    DIR_DOCS.mkdir(parents=True, exist_ok=True)
    DIR_EDICIONES.mkdir(parents=True, exist_ok=True)

    forzar = os.environ.get("FORZAR", "").strip().lower() in ("1", "true", "si", "sí")
    fecha_ed = fecha_de_edicion(ahora.date())
    if semana_ya_publicada(cargar_indice(), fecha_ed) and not forzar:
        print(f"La semana del {fecha_ed.isoformat()} ya tiene edición: no se genera otra. "
              "(Para forzarla: Run workflow con 'forzar' marcado.)")
        return

    noticias = recolectar_noticias()
    if not noticias:
        raise SystemExit("No se pudieron recolectar noticias; se aborta.")

    contenido = generar_contenido(noticias)
    contenido = validar_enlaces(contenido, noticias)

    # --- Numeración e historial ---
    indice = cargar_indice()
    numero_str = f"{siguiente_numero(indice):03d}"
    fecha_iso = fecha_ed.isoformat()

    tip = contenido.get("tip_analista", {}) or {}
    indice_actualizado = [{
        "numero": numero_str,
        "fecha": fecha_iso,
        "titulo": contenido["portada"]["titulo"],
        "resumen": resumen_corto(contenido["portada"]["cuerpo"]),
        "tip": {
            "titulo": tip.get("titulo", ""),
            "herramienta": tip.get("herramienta", ""),
            "codigo": tip.get("codigo", ""),
            "cuerpo": tip.get("cuerpo", ""),
        },
        "url_json": f"{URL_BASE}/ediciones/{numero_str}.json",
        "url_html": f"{URL_BASE}/ediciones/{numero_str}.html",
    }] + indice

    # --- a) Landing (raíz del sitio) ---
    (DIR_DOCS / "index.html").write_text(
        render_landing(indice_publico(indice_actualizado)), encoding="utf-8")
    print("Landing publicada: docs/index.html")
    (DIR_DOCS / "archivo.html").write_text(
        render_archivo(indice_publico(indice_actualizado)), encoding="utf-8")
    (DIR_DOCS / "gracias.html").write_text(render_gracias(indice_actualizado), encoding="utf-8")
    (DIR_DOCS / "privacidad.html").write_text(render_privacidad(), encoding="utf-8")
    escribir_estilos()

    # --- b) Página de esta edición ---
    (DIR_EDICIONES / f"{numero_str}.html").write_text(
        render_edicion(contenido, numero_str, fecha_iso, indice_actualizado),
        encoding="utf-8")

    # --- c) JSON completo de la edición ---
    (DIR_EDICIONES / f"{numero_str}.json").write_text(
        json.dumps({
            "numero": numero_str,
            "fecha": fecha_iso,
            "titulo": contenido["portada"]["titulo"],
            "portada": contenido["portada"],
            "ia": contenido.get("ia", []),
            "marketing": contenido.get("marketing", []),
            "datos": contenido.get("datos", []),
            "automatizacion": contenido.get("automatizacion", []),
            "latam_en_accion": contenido.get("latam_en_accion", []),
            "tip_analista": contenido.get("tip_analista", {}),
            "dato": contenido.get("dato", {}),
            "para_llevar": contenido.get("para_llevar", ""),
        }, ensure_ascii=False, indent=2),
        encoding="utf-8")

    # --- d) Historial ---
    ARCHIVO_INDEX.write_text(
        json.dumps(indice_actualizado, ensure_ascii=False, indent=2),
        encoding="utf-8")

    # --- e) Reescribe las páginas anteriores para que su listado
    #        "Otras ediciones" incluya la nueva ---
    for e in indice:
        ruta_json = DIR_EDICIONES / f"{e['numero']}.json"
        if not ruta_json.exists():
            continue
        try:
            viejo = json.loads(ruta_json.read_text(encoding="utf-8"))
            (DIR_EDICIONES / f"{e['numero']}.html").write_text(
                render_edicion(viejo, e["numero"], e["fecha"], indice_actualizado),
                encoding="utf-8")
        except Exception as ex:
            print(f"[aviso] no se pudo regenerar #{e['numero']}: {ex}")

    print(f"Edición #{numero_str} publicada · historial: {len(indice_actualizado)} ediciones")

def regenerar_html():
    """Reconstruye landing, archivo y ediciones desde los JSON existentes,
    sin recolectar noticias ni llamar a Gemini. Uso: python generar.py --solo-html"""
    indice = cargar_indice()
    escribir_estilos()
    (DIR_DOCS / "index.html").write_text(render_landing(indice_publico(indice)), encoding="utf-8")
    (DIR_DOCS / "archivo.html").write_text(render_archivo(indice_publico(indice)), encoding="utf-8")
    (DIR_DOCS / "gracias.html").write_text(render_gracias(indice), encoding="utf-8")
    (DIR_DOCS / "privacidad.html").write_text(render_privacidad(), encoding="utf-8")
    for e in indice:
        ruta_json = DIR_EDICIONES / f"{e['numero']}.json"
        if ruta_json.exists():
            viejo = json.loads(ruta_json.read_text(encoding="utf-8"))
            (DIR_EDICIONES / f"{e['numero']}.html").write_text(
                render_edicion(viejo, e["numero"], e["fecha"], indice), encoding="utf-8")
    for e in cargar_especiales():
        ruta_json = DIR_EDICIONES / f"{e['numero']}.json"
        if ruta_json.exists():
            c = json.loads(ruta_json.read_text(encoding="utf-8"))
            (DIR_EDICIONES / f"{e['numero']}.html").write_text(
                render_edicion(c, e["numero"], e["fecha"], indice, especial=True), encoding="utf-8")
    print(f"HTML regenerado: {len(indice)} ediciones")

if __name__ == "__main__":
    if "--solo-html" in sys.argv:
        regenerar_html()
    elif "--enviar" in sys.argv:
        enviar_correo()
    elif "--especial" in sys.argv:
        print("===CORREO-INICIO===\n" + enviar_especial() + "\n===CORREO-FIN===")
    else:
        main()
