"""DT-14: protege las URLs del newsletter frente a los cambios de la web de servicios (sitio/).

Falla si desaparece o cambia una URL ya publicada (ediciones, archivo, gracias, privacidad),
si la portada pierde el formulario de suscripción o si index.json deja de traer los campos
que lee sitio/app.js.
"""
import json
import re
import shutil
from pathlib import Path

import pytest

import generar

RAIZ = Path(__file__).resolve().parent.parent
DOCS = RAIZ / "docs"
LISTA = Path(__file__).with_name("urls_newsletter.txt")


def _publicadas():
    return [l.strip() for l in LISTA.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")]


def test_las_urls_publicadas_siguen_existiendo():
    faltan = [u for u in _publicadas() if not (DOCS / u).is_file()]
    assert faltan == [], f"URLs del newsletter que desaparecieron: {faltan}"


def test_cada_edicion_del_indice_tiene_su_pagina_y_la_url_esperada():
    indice = json.loads((DOCS / "index.json").read_text(encoding="utf-8"))
    assert indice, "index.json está vacío"
    for e in indice:
        n = e["numero"]
        assert re.fullmatch(r"\d{3}", n), n
        assert (DOCS / "ediciones" / f"{n}.html").is_file(), n
        assert e["url_html"] == f"{generar.URL_BASE}/ediciones/{n}.html"


def test_index_json_trae_los_campos_que_lee_sitio():
    """sitio/app.js usa numero, titulo y url_html de cada edición."""
    app = (RAIZ / "sitio" / "app.js").read_text(encoding="utf-8")
    usados = {"numero", "titulo", "url_html"}
    for campo in usados:
        assert f"ultima.{campo}" in app or f"e.{campo}" in app, campo
    for e in json.loads((DOCS / "index.json").read_text(encoding="utf-8")):
        assert all(e.get(c) for c in usados), e.get("numero")


def test_portada_y_ediciones_tienen_el_formulario_de_suscripcion():
    accion = f'action="{generar.URL_SUSCRIPCION}"'
    for pagina in [DOCS / "index.html", *sorted((DOCS / "ediciones").glob("[0-9][0-9][0-9].html"))]:
        html = pagina.read_text(encoding="utf-8")
        assert accion in html and 'name="email"' in html, pagina.name


def test_los_enlaces_de_sitio_al_newsletter_existen():
    base = generar.URL_BASE + "/"
    for archivo in ("index.html", "app.js"):
        texto = (RAIZ / "sitio" / archivo).read_text(encoding="utf-8")
        for ruta in re.findall(re.escape(base) + r"([\w./-]*)", texto):
            destino = DOCS / (ruta or "index.html")
            assert destino.is_file(), f"sitio/{archivo} enlaza {base}{ruta}, que no existe"


def test_regenerar_no_borra_ninguna_url(tmp_path, monkeypatch):
    """Regenerar el HTML (como hace cada edición) mantiene todas las URLs publicadas."""
    copia = tmp_path / "docs"
    shutil.copytree(DOCS, copia)
    for u in _publicadas():
        if u.endswith(".html") or u.startswith("assets/"):
            (copia / u).unlink()
    monkeypatch.setattr(generar, "DIR_DOCS", copia)
    monkeypatch.setattr(generar, "DIR_EDICIONES", copia / "ediciones")
    monkeypatch.setattr(generar, "ARCHIVO_INDEX", copia / "index.json")
    monkeypatch.setattr(generar, "ARCHIVO_ESPECIALES", copia / "especiales.json")
    generar.regenerar_html()
    faltan = [u for u in _publicadas() if not (copia / u).is_file()]
    assert faltan == [], f"El generador ya no escribe: {faltan}"
