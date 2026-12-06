# Sprint 1: Retomar con orden y ediciones confiables

- **Objetivo del sprint:** que Código Abierto se gestione con el kit ágil de Vuelto y que no se pierda ninguna edición
  semanal aunque Gemini falle un rato.
- **Fechas:** 2026-12-07 → **2026-12-20** · **Versión objetivo:** v1.1.0
- **Capacidad:** por definir en la retro (primer sprint) · **Compromiso:** 10 puntos
- **Milestone:** [Sprint 1](https://github.com/AlonsoLS04/codigo-abierto/milestone/1)

## Regla del sprint
- Cada push a `main` cambia la web: ramas por historia, PR con CI en verde (desde DT-4) y OK del PO antes del merge.
- Las historias de la auditoría UX/UI entran solo si el PO las aprueba en una planificación o como cambio de alcance.

## Historias comprometidas
| ID | Historia | Puntos | Estado |
|----|----------|--------|--------|
| HU-0.1 ([#1](https://github.com/AlonsoLS04/codigo-abierto/issues/1)) | Kit ágil de Vuelto en el repo | 2 | 🔄 En curso |
| BUG-2 ([#2](https://github.com/AlonsoLS04/codigo-abierto/issues/2)) | Faltan ediciones cuando Gemini está saturado | 3 | ⏳ Pendiente |
| DT-3 ([#3](https://github.com/AlonsoLS04/codigo-abierto/issues/3)) | 429 de cuota: saltar de inmediato al respaldo | 2 | ⏳ Pendiente |
| DT-4 ([#4](https://github.com/AlonsoLS04/codigo-abierto/issues/4)) | Tests de `generar.py` y CI | 2 | ⏳ Pendiente |
| DT-5 ([#5](https://github.com/AlonsoLS04/codigo-abierto/issues/5)) | README al día | 1 | 🔄 En curso |
| | **Total** | **10** | |

Orden: HU-0.1 y DT-5 primero (documentación); luego DT-4, para que BUG-2 y DT-3 lleguen con tests.

## Tareas
| ID | Tarea | HU | Estado | Notas |
|----|-------|----|--------|-------|
| T1 | `CLAUDE.md`, backlog, DoD, sprint actual, ADR-001 y `CHANGELOG.md` en `gestion/` | HU-0.1 | ✅ | PR de la rama `feature/HU-0.1-kit-agil` |
| T2 | Etiquetas, milestone "Sprint 1" e issues #1 a #5 en GitHub | HU-0.1 | ✅ | Hecho el 2026-12-06 |
| T3 | Tablero de GitHub Projects (Backlog, Todo, In Progress, Done) con los issues | HU-0.1 | ⏳ | Lo crea el PO: la API disponible no permite crear tableros |
| T4 | README al día | DT-5 | ✅ | Mismo PR que T1 |
| T5 | `requirements*.txt`, tests con pytest y workflow de CI | DT-4 | ⏳ | |
| T6 | Reintentos de Gemini: 503 con espera larga, 404 se salta, 429 salta de inmediato, `GEMINI_MODEL` | BUG-2, DT-3 | ⏳ | |
| T7 | Segundo cron el martes que solo publica si la semana no tiene edición, e issue automático si falla | BUG-2 | ⏳ | |

Estados: ⏳ Pendiente · 🔄 En curso · ✅ Hecha · ⛔ Bloqueada

## Descubierto durante el sprint
- **2026-12-06 · Diagnóstico de Actions:** el cron del lunes sí corre, pero GitHub lo arranca con 1 a 14 horas de
  retraso, así que la edición sale el lunes por la tarde o noche (Lima). Las ediciones del 5, 19 y 26 de octubre
  fallaron por 503 de Gemini en dos modelos y 404 en `gemini-3-flash` (ya no existe), con reintentos cada 5 s.

## Registro diario
| Fecha | Hecho | Siguiente | Bloqueos |
|-------|-------|-----------|----------|
| 2026-12-06 | Revisión del proyecto, diagnóstico de Actions y backlog inicial aprobado por el PO. Issues #1 a #5 y milestone "Sprint 1" creados. PR del kit ágil | DT-4 (tests y CI) | El PO crea el tablero de GitHub Projects (T3) |

## Riesgos
- **Gemini gratuito saturado o con modelos retirados:** BUG-2 y DT-3 lo mitigan; se revisa Actions al cerrar.
- **Conflictos en `generar.py`:** la auditoría UX/UI también lo cambia (plantillas y CSS). Se coordina el orden de los PR.
