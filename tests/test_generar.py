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


def test_generar_contenido_pasa_al_siguiente_modelo_si_el_primero_falla(gemini):
    fallos = [Resp(503)] * generar.REINTENTOS
    llamadas = gemini(fallos + [_ok({"portada": {"titulo": "Respaldo"}})])
    out = generar.generar_contenido(NOTICIAS)
    assert out["portada"]["titulo"] == "Respaldo"
    assert llamadas[-1] == generar.MODELOS[1]


def test_generar_contenido_se_rinde_si_ningun_modelo_responde(gemini):
    gemini([Resp(503)] * (generar.REINTENTOS * len(generar.MODELOS)))
    with pytest.raises(SystemExit):
        generar.generar_contenido(NOTICIAS)
