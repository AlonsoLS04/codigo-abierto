"""Tests de generar.py. Sin red ni clave: Gemini y los feeds se simulan."""
import json
from pathlib import Path

import pytest

import generar

RAIZ = Path(__file__).resolve().parent.parent


# ------------------------------------------------------------ utilidades ---

def test_normalizar_url_quita_tracking_y_barra_final():
    assert generar._normalizar_url("https://A.com/nota/?utm=x#y") == "https://a.com/nota"
    assert generar._normalizar_url(None) == ""


def test_siguiente_numero():
    assert generar.siguiente_numero([]) == 1
    assert generar.siguiente_numero([{"numero": "003"}, {"numero": "015"}]) == 16


def test_fecha_legible():
    assert generar.fecha_legible("2026-11-30") == "30 de noviembre, 2026"
    assert generar.fecha_legible("no-es-fecha") == "no-es-fecha"


def test_resumen_corto_corta_en_palabra():
    texto = "palabra " * 50
    corto = generar.resumen_corto(texto, limite=30)
    assert corto.endswith("…")
    assert len(corto) <= 31


# ---------------------------------------------------- validar_enlaces ---

def _noticias():
    return [{"enlace": "https://real.com/a"}, {"enlace": "https://real.com/b?utm_source=x"}]


def test_validar_enlaces_vacia_enlace_inventado_en_secciones_tolerantes():
    contenido = {
        "portada": {"titulo": "T", "enlace": "https://inventado.com", "fuente": "X"},
        "ia": [{"titulo": "ok", "enlace": "https://real.com/a/", "fuente": "R"},
               {"titulo": "falso", "enlace": "https://inventado.com/z", "fuente": "Z"}],
        "marketing": [], "datos": [], "automatizacion": [],
    }
    out = generar.validar_enlaces(contenido, _noticias())
    assert out["ia"][0]["enlace"] == "https://real.com/a/"
    assert out["ia"][1]["enlace"] == "" and out["ia"][1]["fuente"] == ""
    assert out["portada"]["enlace"] == ""


def test_validar_enlaces_descarta_automatizacion_sin_noticia_real():
    contenido = {
        "portada": {}, "ia": [], "marketing": [], "datos": [],
        "automatizacion": [
            {"titulo": "real", "enlace": "https://real.com/b"},
            {"titulo": "inventada", "enlace": "https://otra.com"},
            {"titulo": "sin enlace", "enlace": ""},
        ],
    }
    out = generar.validar_enlaces(contenido, _noticias())
    assert [h["titulo"] for h in out["automatizacion"]] == ["real"]


# ------------------------------------------------------------ render ---

def _edicion_publicada():
    ruta = sorted((RAIZ / "docs" / "ediciones").glob("*.json"))[-1]
    return json.loads(ruta.read_text(encoding="utf-8"))


def test_render_edicion_con_una_edicion_real():
    e = _edicion_publicada()
    indice = json.loads((RAIZ / "docs" / "index.json").read_text(encoding="utf-8"))
    html = generar.render_edicion(e, e["numero"], e["fecha"], indice)
    assert html.startswith("<!DOCTYPE html>")
    assert generar.esc(e["titulo"]) in html


def test_render_landing_lista_las_ediciones():
    indice = json.loads((RAIZ / "docs" / "index.json").read_text(encoding="utf-8"))
    html = generar.render_landing(indice)
    assert html.startswith("<!DOCTYPE html>")
    assert f'{indice[0]["numero"]}.html' in html


# ---------------------------------------------- generar_contenido (Gemini) ---

class Resp:
    def __init__(self, status, payload=None):
        self.status_code = status
        self._payload = payload or {}

    def raise_for_status(self):
        if self.status_code >= 400:
            import requests
            raise requests.HTTPError(f"{self.status_code} error")

    def json(self):
        return self._payload


def _ok(contenido):
    texto = "```json\n" + json.dumps(contenido) + "\n```"
    return Resp(200, {"candidates": [{"content": {"parts": [{"text": texto}]}}]})


@pytest.fixture
def gemini(monkeypatch):
    """Simula Gemini: devuelve las respuestas en orden y anota el modelo pedido."""
    monkeypatch.setenv("GEMINI_API_KEY", "clave-falsa")
    monkeypatch.setattr(generar.time, "sleep", lambda s: None)
    llamadas = []

    def preparar(respuestas):
        cola = list(respuestas)

        def post(url, json=None, timeout=None):
            modelo = url.split("/models/")[1].split(":")[0]
            llamadas.append(modelo)
            r = cola.pop(0)
            if isinstance(r, Exception):
                raise r
            return r

        monkeypatch.setattr(generar.requests, "post", post)
        return llamadas

    return preparar


NOTICIAS = [{"fuente": "F", "titulo": "T", "resumen": "R", "enlace": "https://x.com", "automatizacion": False}]


def test_generar_contenido_ok_quita_cercos_de_codigo(gemini):
    llamadas = gemini([_ok({"portada": {"titulo": "Hola"}})])
    out = generar.generar_contenido(NOTICIAS)
    assert out["portada"]["titulo"] == "Hola"
    assert len(llamadas) == 1


def test_503_reintenta_el_mismo_modelo_con_esperas_crecientes(gemini, monkeypatch):
    esperas = []
    monkeypatch.setattr(generar.time, "sleep", esperas.append)
    llamadas = gemini([Resp(503), Resp(503), _ok({"portada": {"titulo": "Al tercer intento"}})])
    out = generar.generar_contenido(NOTICIAS)
    assert out["portada"]["titulo"] == "Al tercer intento"
    assert llamadas == [generar.modelos_configurados()[0]] * 3
    assert esperas == generar.ESPERAS_SEG[:2]


def test_timeout_se_trata_como_saturacion(gemini):
    import requests
    llamadas = gemini([requests.Timeout("lento"), _ok({"portada": {"titulo": "ok"}})])
    generar.generar_contenido(NOTICIAS)
    assert len(llamadas) == 2 and llamadas[0] == llamadas[1]


def test_429_salta_de_inmediato_al_respaldo(gemini, monkeypatch):
    esperas = []
    monkeypatch.setattr(generar.time, "sleep", esperas.append)
    llamadas = gemini([Resp(429), _ok({"portada": {"titulo": "Respaldo"}})])
    out = generar.generar_contenido(NOTICIAS)
    modelos = generar.modelos_configurados()
    assert out["portada"]["titulo"] == "Respaldo"
    assert llamadas == [modelos[0], modelos[1]]
    assert esperas == []


def test_404_salta_el_modelo_sin_reintentar(gemini):
    llamadas = gemini([Resp(404), _ok({"portada": {"titulo": "ok"}})])
    generar.generar_contenido(NOTICIAS)
    modelos = generar.modelos_configurados()
    assert llamadas == [modelos[0], modelos[1]]


def test_json_cortado_reintenta(gemini):
    cortado = Resp(200, {"candidates": [{"finishReason": "MAX_TOKENS",
                                         "content": {"parts": [{"text": '{"portada": {"tit'}]}}]})
    llamadas = gemini([cortado, _ok({"portada": {"titulo": "completo"}})])
    out = generar.generar_contenido(NOTICIAS)
    assert out["portada"]["titulo"] == "completo"
    assert len(llamadas) == 2


def test_se_rinde_si_ningun_modelo_responde(gemini):
    n = generar.REINTENTOS * len(generar.modelos_configurados())
    gemini([Resp(503)] * n)
    with pytest.raises(SystemExit) as ex:
        generar.generar_contenido(NOTICIAS)
    assert "clave-falsa" not in str(ex.value)


def test_pide_json_y_suficientes_tokens(gemini, monkeypatch):
    enviado = {}

    def post(url, json=None, timeout=None):
        enviado.update(json)
        return _ok({"portada": {"titulo": "ok"}})

    monkeypatch.setenv("GEMINI_API_KEY", "x")
    monkeypatch.setattr(generar.requests, "post", post)
    generar.generar_contenido(NOTICIAS)
    cfg = enviado["generationConfig"]
    assert cfg["responseMimeType"] == "application/json"
    assert cfg["maxOutputTokens"] >= 8192


# ------------------------------------------------------ modelos por variable ---

def test_modelos_por_defecto_no_incluyen_el_retirado(monkeypatch):
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    modelos = generar.modelos_configurados()
    assert "gemini-3-flash" not in modelos
    assert len(modelos) >= 2


def test_modelos_desde_variable(monkeypatch):
    monkeypatch.setenv("GEMINI_MODEL", " gemini-a , gemini-b,,")
    assert generar.modelos_configurados() == ["gemini-a", "gemini-b"]


def test_variable_vacia_usa_los_de_defecto(monkeypatch):
    monkeypatch.setenv("GEMINI_MODEL", "  ")
    assert generar.modelos_configurados() == generar.MODELOS_POR_DEFECTO.split(",")


# ------------------------------------------------ semana ya publicada ---

def test_semana_ya_publicada():
    import datetime as dt
    indice = [{"fecha": "2026-11-30"}]  # lunes
    assert generar.semana_ya_publicada(indice, dt.date(2026, 12, 1))       # martes, misma semana
    assert generar.semana_ya_publicada(indice, dt.date(2026, 12, 6))       # domingo, misma semana
    assert not generar.semana_ya_publicada(indice, dt.date(2026, 12, 7))   # lunes siguiente
    assert not generar.semana_ya_publicada([{"fecha": "mal"}], dt.date(2026, 12, 7))


def test_main_no_duplica_si_la_semana_ya_tiene_edicion(monkeypatch):
    import datetime as dt
    monkeypatch.delenv("FORZAR", raising=False)
    monkeypatch.setattr(generar, "cargar_indice", lambda: [{"fecha": "2026-11-30", "numero": "015"}])

    class Reloj(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return dt.datetime(2026, 12, 1, 8, 0, tzinfo=tz)

    monkeypatch.setattr(generar.datetime, "datetime", Reloj)
    monkeypatch.setattr(generar, "recolectar_noticias",
                        lambda: pytest.fail("no debía leer feeds"))
    monkeypatch.setattr(generar.Path, "mkdir", lambda *a, **k: None)
    generar.main()


# ------------------------------------------------ suscripción (épica 5) ---

def test_formulario_inactivo_sin_usuario(monkeypatch):
    monkeypatch.setattr(generar, "URL_SUSCRIPCION", "")
    html = generar.formulario("x")
    assert 'data-activo="0"' in html and "action=" not in html


def test_formulario_activo_con_consentimiento_sin_marcar(monkeypatch):
    monkeypatch.setattr(generar, "URL_SUSCRIPCION",
                        "https://buttondown.com/api/emails/embed-subscribe/prueba")
    html = generar.formulario("x")
    assert 'data-activo="1"' in html
    assert 'action="https://buttondown.com/api/emails/embed-subscribe/prueba" method="post"' in html
    casilla = html.split('name="acepto"')[0].rsplit("<input", 1)[1] + 'name="acepto"'
    assert 'type="checkbox"' in casilla and "checked" not in casilla


def _edicion():
    historia = {"titulo": "Título <con> signos", "cuerpo": "Texto.", "enlace": "https://a.com"}
    return {
        "portada": {"titulo": "Gran noticia", "cuerpo": "Primer párrafo.\n\nSegundo.", "angulo_latam": "Ojo."},
        "ia": [historia, historia, historia], "datos": [historia], "automatizacion": [], "marketing": [historia],
        "dato": {"cifra": "62%", "contexto": "de las agencias"},
        "tip_analista": {"titulo": "Un tip", "codigo": "print(1)"},
        "para_llevar": "Una idea para cerrar.",
    }


def test_render_correo_compacto_y_seguro():
    html = generar.render_correo(_edicion(), "016", "2026-12-07")
    assert "Gran noticia" in html and "Edición <span" in html
    assert "&lt;con&gt;" in html and "<con>" not in html          # escapa el texto de Gemini
    assert html.count("Título &lt;con&gt; signos") == 3            # una por sección con noticias
    assert "Hay 2 noticias más en la web." in html                 # el resto, en la web
    assert 'href="https://a.com"' not in html                      # todo lleva a nuestra web
    assert 'href="https://alonsols04.github.io/codigo-abierto/ediciones/016.html"' in html
    assert "print(1)" not in html                                  # el código queda en la web
    assert "{{ unsubscribe_url }}" in html
    assert "<script" not in html and "<style" not in html


def _indice_temporal(tmp_path, monkeypatch, entrada):
    ed = tmp_path / "ediciones"
    ed.mkdir()
    (ed / "016.json").write_text(json.dumps(_edicion()), encoding="utf-8")
    indice = tmp_path / "index.json"
    indice.write_text(json.dumps([entrada]), encoding="utf-8")
    monkeypatch.setattr(generar, "DIR_EDICIONES", ed)
    monkeypatch.setattr(generar, "ARCHIVO_INDEX", indice)
    return indice


class _Respuesta:
    def __init__(self, codigo=201):
        self.status_code, self.text = codigo, "{}"


def test_enviar_sin_clave_no_hace_nada(monkeypatch):
    monkeypatch.delenv("BUTTONDOWN_API_KEY", raising=False)
    monkeypatch.setattr(generar.requests, "post", lambda *a, **k: pytest.fail("no debe llamar"))
    assert generar.enviar_correo() is None


@pytest.mark.parametrize("modo,estado,marca", [("", "draft", "borrador"), ("enviar", "about_to_send", "enviado")])
def test_enviar_borrador_por_defecto_y_envio_real(tmp_path, monkeypatch, modo, estado, marca):
    import datetime
    from zoneinfo import ZoneInfo
    lunes_tarde = datetime.datetime(2026, 12, 7, 18, 0, tzinfo=ZoneInfo("America/Lima"))
    indice = _indice_temporal(tmp_path, monkeypatch, {"numero": "016", "fecha": "2026-12-07", "titulo": "Gran noticia"})
    monkeypatch.setenv("BUTTONDOWN_API_KEY", "clave-falsa")
    monkeypatch.setenv("BUTTONDOWN_MODO", modo)
    llamadas = []
    monkeypatch.setattr(generar.requests, "post",
                        lambda url, json, headers, timeout: llamadas.append((json, headers)) or _Respuesta())
    assert generar.enviar_correo(ahora=lunes_tarde) == marca
    datos, cabeceras = llamadas[0]
    assert datos["status"] == estado and datos["subject"] == "Edición #16: Gran noticia"
    assert cabeceras["Authorization"] == "Token clave-falsa"
    assert ("X-Buttondown-Live-Dangerously" in cabeceras) == (modo == "enviar")
    assert json.loads(indice.read_text())[0]["correo"] == marca
    # segunda vez: no se repite
    assert generar.enviar_correo(ahora=lunes_tarde) is None and len(llamadas) == 1


def test_enviar_no_manda_ediciones_viejas(tmp_path, monkeypatch):
    import datetime
    _indice_temporal(tmp_path, monkeypatch, {"numero": "016", "fecha": "2026-12-07", "titulo": "x"})
    monkeypatch.setenv("BUTTONDOWN_API_KEY", "clave-falsa")
    monkeypatch.setattr(generar.requests, "post", lambda *a, **k: pytest.fail("no debe llamar"))
    assert generar.enviar_correo(hoy=datetime.date(2026, 12, 20)) is None


def test_enviar_error_no_muestra_la_clave(tmp_path, monkeypatch):
    import datetime
    _indice_temporal(tmp_path, monkeypatch, {"numero": "016", "fecha": "2026-12-07", "titulo": "x"})
    monkeypatch.setenv("BUTTONDOWN_API_KEY", "clave-secreta")
    monkeypatch.setattr(generar.requests, "post", lambda *a, **k: _Respuesta(401))
    with pytest.raises(SystemExit) as error:
        generar.enviar_correo(hoy=datetime.date(2026, 12, 7))
    assert "401" in str(error.value) and "clave-secreta" not in str(error.value)


def test_pagina_gracias_no_se_indexa_y_enlaza_la_ultima_edicion():
    indice = [{"numero": "015", "fecha": "2026-11-30", "titulo": "Gran noticia", "resumen": "r"}]
    html = generar.render_gracias(indice)
    assert '<meta name="robots" content="noindex">' in html
    assert 'href="ediciones/015.html"' in html and "Ya estás" in html


def test_num_visible_sin_ceros():
    assert generar.num("015") == "#15"
    assert generar.num("100") == "#100"

def test_fecha_de_edicion_domingo_es_el_lunes_siguiente():
    import datetime as dt
    assert generar.fecha_de_edicion(dt.date(2026, 12, 6)) == dt.date(2026, 12, 7)   # domingo
    assert generar.fecha_de_edicion(dt.date(2026, 12, 7)) == dt.date(2026, 12, 7)   # lunes
    assert generar.fecha_de_edicion(dt.date(2026, 12, 8)) == dt.date(2026, 12, 8)   # martes


def test_enviar_antes_de_las_7_programa_para_el_lunes(tmp_path, monkeypatch):
    import datetime
    from zoneinfo import ZoneInfo
    _indice_temporal(tmp_path, monkeypatch, {"numero": "016", "fecha": "2026-12-07", "titulo": "x"})
    monkeypatch.setenv("BUTTONDOWN_API_KEY", "clave-falsa")
    monkeypatch.setenv("BUTTONDOWN_MODO", "enviar")
    llamadas = []
    monkeypatch.setattr(generar.requests, "post",
                        lambda url, json, headers, timeout: llamadas.append(json) or _Respuesta())
    domingo = datetime.datetime(2026, 12, 6, 13, 0, tzinfo=ZoneInfo("America/Lima"))
    assert generar.enviar_correo(ahora=domingo) == "programado"
    assert llamadas[0]["status"] == "scheduled"
    assert llamadas[0]["publish_date"] == "2026-12-07T12:00:00Z"      # 7:00 de Lima


def test_correo_especial_lleva_a_su_pagina():
    html = generar.render_correo(_edicion(), "especial", "2026-12-06", especial=True)
    assert "Edición especial" in html
    assert 'href="https://alonsols04.github.io/codigo-abierto/ediciones/especial-2026-12-06.html"' in html


def test_publicar_especial_aparece_en_portada_y_archivo_sin_tocar_el_indice(tmp_path, monkeypatch):
    ed = tmp_path / "ediciones"
    ed.mkdir()
    indice = [{"numero": "015", "fecha": "2026-11-30", "titulo": "Lunes normal", "resumen": "r"}]
    (tmp_path / "index.json").write_text(json.dumps(indice), encoding="utf-8")
    monkeypatch.setattr(generar, "DIR_DOCS", tmp_path)
    monkeypatch.setattr(generar, "DIR_EDICIONES", ed)
    monkeypatch.setattr(generar, "ARCHIVO_INDEX", tmp_path / "index.json")
    monkeypatch.setattr(generar, "ARCHIVO_ESPECIALES", tmp_path / "especiales.json")
    assert generar.publicar_especial(_edicion(), "2026-12-06") == "especial-2026-12-06"
    pagina = (ed / "especial-2026-12-06.html").read_text(encoding="utf-8")
    assert "Edición especial, 6 de diciembre, 2026" in pagina and "Gran noticia" in pagina
    portada = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert 'href="ediciones/especial-2026-12-06.html"' in portada and "Edición especial" in portada
    assert portada.index("especial-2026-12-06") < portada.index("ediciones/015.html")   # la más reciente arriba
    assert 'href="ediciones/especial-2026-12-06.html"' in (tmp_path / "archivo.html").read_text(encoding="utf-8")
    # index.json no cambia: la numeración y el envío del lunes siguen igual
    assert json.loads((tmp_path / "index.json").read_text()) == indice
    assert generar.siguiente_numero(generar.cargar_indice()) == 16


def test_redes_solo_con_url_real(monkeypatch):
    """HU-4.2: X y YouTube fuera; una red con "#" no se muestra."""
    nombres = [l for l, _ in generar.REDES]
    assert "X / Twitter" not in nombres and "YouTube" not in nombres
    monkeypatch.setattr(generar, "REDES", [("LinkedIn", "#"), ("GitHub", "https://github.com/x")])
    assert generar.redes_visibles() == [("GitHub", "https://github.com/x")]


def test_privacidad_cubre_lo_que_pide_la_ley(monkeypatch):
    """HU-7.2: responsable, dato, finalidad, dónde (transferencia), plazo y derechos ARCO."""
    monkeypatch.setattr(generar, "CONTACTO_PRIVACIDAD", "")
    html = generar.render_privacidad()
    for texto in ("Quién es el responsable", generar.RESPONSABLE, "correo electrónico",
                  "edición semanal", "Buttondown", "Estados Unidos", "transferencia internacional",
                  "Mientras sigas suscrito", "Acceso", "Rectificación", "Cancelación", "Oposición",
                  "Ley 29733", "016-2024-JUS", "ANPD"):
        assert texto in html, texto
    assert "linkedin.com/in/alonsollaja" in html   # sin correo definido, el contacto es LinkedIn
    assert "@" not in html.split("<main")[1].split("</main>")[0]   # ningún correo publicado


def test_privacidad_usa_el_correo_de_contacto_si_existe(monkeypatch):
    monkeypatch.setattr(generar, "CONTACTO_PRIVACIDAD", "hola@ejemplo.com")
    assert 'href="mailto:hola@ejemplo.com"' in generar.render_privacidad()


def test_privacidad_enlazada_desde_el_pie_y_el_formulario():
    indice = [{"numero": "015", "fecha": "2026-11-30", "titulo": "t", "resumen": "r"}]
    for html in (generar.render_landing(indice), generar.render_archivo(indice),
                 generar.render_gracias(indice)):
        assert 'href="privacidad.html">Privacidad</a>' in html
    assert 'href="privacidad.html">política de privacidad</a>' in generar.formulario("x")
    edicion = generar.render_edicion(_edicion_publicada(), "015", "2026-11-30", indice)
    assert 'href="../privacidad.html">Privacidad</a>' in edicion
    assert 'href="../privacidad.html">política de privacidad</a>' in edicion


# ------------------------------------------------------- HU-8.1 fuentes LATAM ---

from types import SimpleNamespace


def _feed_falso(monkeypatch, por_url):
    """feedparser simulado: por_url = {fragmento de URL: (título del feed, [entradas])}."""
    pedidos = []

    def parse(url, agent=None):
        pedidos.append((url, agent))
        for fragmento, (titulo, entradas) in por_url.items():
            if fragmento in url:
                return SimpleNamespace(feed={"title": titulo}, entries=entradas)
        return SimpleNamespace(feed={}, entries=[])

    monkeypatch.setattr(generar.feedparser, "parse", parse)
    return pedidos


def test_fuentes_latam_marcadas_con_tope_y_medio_real(monkeypatch, capsys):
    monkeypatch.setattr(generar, "FEEDS", [])
    monkeypatch.setattr(generar, "FEEDS_AUTOMATIZACION", [])
    gn = [{"title": f"Banco {i} usa IA - Gestión", "link": f"https://news.google.com/rss/articles/A{i}?oc=5",
           "summary": "s", "source": {"title": "Gestión"}} for i in range(10)]
    pedidos = _feed_falso(monkeypatch, {
        "gl=PE": ("Google News", gn),
        "gl=CO": ("Google News", gn[:2]),            # la misma noticia en otro país
        "iupana": ("iupana", [{"title": "Fintech chilena", "link": "https://iupana.com/x", "summary": ""}]),
    })
    items = generar.recolectar_noticias()
    peru = [i for i in items if i["enlace"].startswith("https://news.google.com")]
    assert len(peru) == generar.MAX_ITEMS_LATAM                  # tope por feed
    assert all(i["latam"] and not i["automatizacion"] for i in items)
    assert peru[0]["fuente"] == "Gestión" and peru[0]["titulo"] == "Banco 0 usa IA"
    assert [i["titulo"] for i in items].count("Banco 0 usa IA") == 1   # sin repetidos entre países
    assert all(agente == generar.AGENTE_FEEDS for _, agente in pedidos)
    log = capsys.readouterr().out
    assert "de Latinoamérica: 5" in log
    assert "Feeds sin resultados" in log and "gl=EC" in log         # avisa los que quedan en 0


def test_lista_latam_cubre_sudamerica_y_centroamerica():
    for pais in ("PE", "EC", "CO", "CL", "MX", "AR", "GT", "CR", "PA", "SV", "HN", "DO"):
        assert any(f"gl={pais}&" in u for u in generar.FEEDS_LATAM), pais
    assert not any("venturebeat" in u for u in generar.FEEDS_AUTOMATIZACION)   # vacío varias semanas


def test_prompt_marca_las_noticias_latam(monkeypatch):
    enviado = {}

    def post(url, json=None, timeout=None):
        enviado.update(json)
        return _ok({"portada": {"titulo": "ok"}})

    monkeypatch.setenv("GEMINI_API_KEY", "x")
    monkeypatch.setattr(generar.requests, "post", post)
    generar.generar_contenido([{"fuente": "Gestión", "titulo": "Banco usa IA", "resumen": "R",
                                "enlace": "https://news.google.com/rss/articles/A?oc=5",
                                "automatizacion": False, "latam": True}])
    texto = enviado["contents"][0]["parts"][0]["text"]
    assert "- [LATAM] [Gestión] Banco usa IA" in texto


def test_enlace_de_google_news_pasa_la_validacion():
    noticias = [{"enlace": "https://news.google.com/rss/articles/CBMiABC?oc=5"}]
    contenido = {"ia": [{"titulo": "t", "enlace": "https://news.google.com/rss/articles/CBMiABC?oc=5",
                         "fuente": "Gestión"}], "marketing": [], "datos": [], "automatizacion": []}
    out = generar.validar_enlaces(contenido, noticias)
    assert out["ia"][0]["enlace"].startswith("https://news.google.com")


# ------------------------------------------------------ HU-8.2 LATAM en acción ---

def _noticias_latam():
    return [{"enlace": "https://news.google.com/rss/articles/PE1?oc=5", "latam": True},
            {"enlace": "https://iupana.com/caso-cl", "latam": True},
            {"enlace": "https://techcrunch.com/no-latam", "latam": False}]


def _caso(enlace, pais="Perú", empresa="Interbank"):
    return {"empresa": empresa, "pais": pais, "titulo": f"{empresa} usa IA", "que_hizo": "Atiende con un agente.",
            "que_mejoro": "Responde más rápido.", "enlace": enlace, "fuente": "Gestión"}


def test_latam_acepta_solo_casos_de_noticias_latam_reales():
    casos = [_caso("https://news.google.com/rss/articles/PE1?oc=5"),
             _caso("https://inventado.com/caso", empresa="Falsa"),
             _caso("https://techcrunch.com/no-latam", empresa="Gringa"),     # existe, pero no es [LATAM]
             _caso("", empresa="SinEnlace")]
    out = generar.validar_latam(casos, _noticias_latam())
    assert [c["empresa"] for c in out] == ["Interbank"]


def test_latam_maximo_dos_por_pais_y_tres_en_total():
    url = "https://news.google.com/rss/articles/PE1?oc=5"
    casos = [_caso(url, empresa=f"E{i}") for i in range(3)] + [
        _caso("https://iupana.com/caso-cl", pais="Chile", empresa="C1"),
        _caso("https://iupana.com/caso-cl", pais="Chile", empresa="C2")]
    out = generar.validar_latam(casos, _noticias_latam())
    assert [c["empresa"] for c in out] == ["E0", "E1", "C1"]


def test_validar_enlaces_filtra_la_seccion_latam():
    contenido = {"ia": [], "marketing": [], "datos": [], "automatizacion": [],
                 "latam_en_accion": [_caso("https://inventado.com/x")]}
    assert generar.validar_enlaces(contenido, _noticias_latam())["latam_en_accion"] == []


def test_seccion_latam_en_la_web_y_el_correo_y_vacia_no_aparece():
    e = _edicion_publicada()
    indice = [{"numero": e["numero"], "fecha": e["fecha"], "titulo": e["titulo"], "resumen": "r"}]
    sin = generar.render_edicion({**e, "latam_en_accion": []}, e["numero"], e["fecha"], indice)
    assert "LATAM en acción" not in sin
    caso = _caso("https://news.google.com/rss/articles/PE1?oc=5")
    con = generar.render_edicion({**e, "latam_en_accion": [caso]}, e["numero"], e["fecha"], indice)
    assert "LATAM en acción" in con and "Interbank · Perú" in con and "Qué mejoró" in con
    assert 'href="https://news.google.com/rss/articles/PE1?oc=5"' in con
    correo = generar.render_correo({**e, "latam_en_accion": [caso]}, e["numero"], e["fecha"])
    assert "LATAM en acción" in correo and "Interbank usa IA" in correo


def test_prompt_pide_latam_en_accion_sin_inventar():
    assert '"latam_en_accion"' in generar.PROMPT and "prohibido inventar" in generar.PROMPT
