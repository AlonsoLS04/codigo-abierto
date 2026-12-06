# Changelog

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y versionado [SemVer](https://semver.org/lang/es/).
Cada sprint cerrado genera una versión.

## [Sin publicar] — Sprint 1
### Añadido
- [HU-0.1] Kit ágil de Vuelto: `CLAUDE.md`, backlog, Definición de Hecho, sprint actual, ADR-001 y este changelog. La gestión vive en `gestion/`, fuera del sitio publicado.
### Cambiado
- [DT-5] README al día con el sitio actual, el horario real y el flujo de trabajo.

## [1.0.0] - 2026-12-01 — Estado inicial (registrado de forma retroactiva)
### Añadido
- Sitio estático en GitHub Pages: portada, una página por edición (`docs/ediciones/NNN.html` y `.json`) e historial en `docs/index.json`.
- Edición semanal automática con feeds RSS y Gemini (`generar.py`), lanzada cada lunes por GitHub Actions.
- Validación de enlaces: se borran los inventados y la sección de automatización solo admite casos reales.
- Tips de SQL, DAX y Python con resaltado de sintaxis.
- 15 ediciones publicadas (#001 del 2026-08-09 a #015 del 2026-11-30). Faltan las del 5, 19 y 26 de octubre (BUG-2).
