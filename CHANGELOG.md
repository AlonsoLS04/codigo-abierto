# Changelog

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y versionado [SemVer](https://semver.org/lang/es/).
Cada sprint cerrado genera una versión.

## [Sin publicar] — Sprint 1
### Añadido
- [HU-0.1] Kit ágil de Vuelto: `CLAUDE.md`, backlog, Definición de Hecho, sprint actual, ADR-001 y este changelog. La gestión vive en `gestion/`, fuera del sitio publicado.
- [DT-4] Tests con pytest (Gemini simulado, sin red ni clave) y CI en cada PR.
- [BUG-2] Reintento del martes que solo publica si la semana no tiene edición, y issue automático "Edición no publicada" si el workflow falla.
- [DT-3] Modelos de Gemini configurables con la variable `GEMINI_MODEL`.
### Cambiado
- [DT-5] README al día con el sitio actual, el horario real y el flujo de trabajo.
- [DT-3] Un 429 de cuota salta de inmediato al modelo de respaldo.
### Corregido
- [BUG-2] Ante un 503 o timeout de Gemini se reintenta con esperas de 30, 60 y 120 s (antes 5 s); un modelo con 404 se salta y `gemini-3-flash` sale de la lista; se pide JSON con 8192 tokens para que la edición no llegue cortada.

## [1.0.0] - 2026-12-01 — Estado inicial (registrado de forma retroactiva)
### Añadido
- Sitio estático en GitHub Pages: portada, una página por edición (`docs/ediciones/NNN.html` y `.json`) e historial en `docs/index.json`.
- Edición semanal automática con feeds RSS y Gemini (`generar.py`), lanzada cada lunes por GitHub Actions.
- Validación de enlaces: se borran los inventados y la sección de automatización solo admite casos reales.
- Tips de SQL, DAX y Python con resaltado de sintaxis.
- 15 ediciones publicadas (#001 del 2026-08-09 a #015 del 2026-11-30). Faltan las del 5, 19 y 26 de octubre (BUG-2).
