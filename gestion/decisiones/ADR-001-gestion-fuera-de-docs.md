# ADR-001: La gestión ágil vive en `gestion/`, no en `docs/`

- **Fecha:** 2026-12-06
- **Estado:** Aceptada
- **Sprint / HU:** Sprint 1 · HU-0.1

## Contexto
El PO retoma Código Abierto con el mismo kit ágil de Vuelto. En Vuelto el backlog, los sprints y los ADR viven en `docs/`, pero en este repo `docs/` es la carpeta que GitHub Pages publica como sitio web.

## Decisión
La documentación de proceso (backlog, DoD, sprints, ADR) vive en `gestion/`. `docs/` queda reservado para el sitio que genera `generar.py`.

## Alternativas consideradas
- Usar `docs/` como en Vuelto — descartada porque publicaría el backlog y los ADR como páginas del newsletter.
- Mover el sitio a otra carpeta o rama — descartada porque obliga a cambiar la configuración de Pages y el generador sin beneficio para el lector.

## Consecuencias
- ✅ El sitio publicado no cambia y la gestión no se expone en la web.
- ⚠️ Las rutas difieren de Vuelto: `gestion/` en lugar de `docs/`.
