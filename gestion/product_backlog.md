# Product Backlog — Código Abierto

**Product Owner:** Alonso
**Producto:** Código Abierto (newsletter semanal en GitHub Pages)
**Última actualización:** 2026-12-06

## Visión
Para profesionales de LATAM que quieren estar al día en IA, datos, automatización y marketing sin perder horas leyendo,
**Código Abierto** es un briefing semanal en español que llega cada lunes con lo importante, casos reales verificables
y un tip práctico. A diferencia de los newsletters de "gurús", cada historia enlaza a su fuente real y no tiene costo.

**Fuera de alcance (por ahora):** contenido de pago, publicidad, otro proveedor de IA que no sea Gemini.

## Convenciones
- ID: `HU-<épica>.<n>` · Spike: `SP-<n>` · Deuda técnica: `DT-<n>` · Bug: `BUG-<n>`
- Prioridad MoSCoW: **M**ust · **S**hould · **C**ould · **W**on't (por ahora)
- Puntos (solo en pendientes): 1, 2, 3, 5, 8
- Estado: Propuesta · Pendiente · En sprint N · Hecha (Sprint N)
- Issue en GitHub junto al ID (`#N`). Tablero: GitHub Projects con Backlog, Todo, In Progress y Done.

---

# 📋 Pendiente

## Épica 0 — Proceso ágil
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| HU-0.1 ([#1](https://github.com/AlonsoLS04/codigo-abierto/issues/1)) | Como PO, quiero gestionar Código Abierto con el kit ágil de Vuelto, para retomarlo con orden. | M | 2 | En sprint 1 |

## Operación (ediciones confiables)
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| BUG-2 ([#2](https://github.com/AlonsoLS04/codigo-abierto/issues/2)) | Faltan ediciones cuando Gemini está saturado (5, 19 y 26 de octubre): esperas más largas ante 503, saltar modelos que dan 404, reintento el martes si la semana no tiene edición y aviso por issue. | M | 3 | En sprint 1 |
| DT-3 ([#3](https://github.com/AlonsoLS04/codigo-abierto/issues/3)) | Un 429 de cuota salta de inmediato al modelo de respaldo; modelos configurables con `GEMINI_MODEL` (como DT-20 de Vuelto). | S | 2 | En sprint 1 |
| DT-4 ([#4](https://github.com/AlonsoLS04/codigo-abierto/issues/4)) | Tests de `generar.py` con pytest (Gemini simulado) y CI en cada PR. | C | 2 | En sprint 1 |
| DT-5 ([#5](https://github.com/AlonsoLS04/codigo-abierto/issues/5)) | README al día con el sitio actual, el horario real y el flujo de trabajo. | C | 1 | En sprint 1 |

## Épica 1 — Archivo y navegación de ediciones *(propuesta por la auditoría UX/UI, pendiente de aprobación del PO)*
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| HU-1.1 | Como lector, quiero ver solo las últimas ediciones en la portada, para no hacer scroll por todo el historial. | M | 3 | Propuesta |
| HU-1.2 | Como lector, quiero un archivo agrupado por mes, para encontrar una edición vieja sin recorrer todas. | M | 5 | Propuesta |
| HU-1.3 | Como lector de una edición, quiero ir a la anterior o la siguiente sin volver a la portada. | S | 3 | Propuesta |
| HU-1.4 | Como lector, quiero filtrar el archivo por tema. | C | 5 | Propuesta |

## Épica 2 — Experiencia móvil *(propuesta)*
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| HU-2.1 | Como lector en el celular, quiero filas más cortas en el listado. | M | 2 | Propuesta |
| HU-2.2 | Como lector en el celular, quiero llegar rápido al contenido de una edición. | S | 2 | Propuesta |
| HU-2.3 | Como PO, quiero evidencia de que la página funciona en 360, 768 y 1280 px. | M | 2 | Propuesta |
| HU-2.4 | Botón "volver arriba" en móvil. | C | 1 | Propuesta |

## Épica 3 — Accesibilidad *(propuesta)*
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| HU-3.1 | Foco visible y "Saltar al contenido". | S | 1 | Propuesta |
| BUG-1 | El contenido queda invisible si el JavaScript no carga. | S | 1 | Propuesta |

## Épica 4 — Confianza y conversión
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| HU-4.1 | Como visitante, quiero suscribirme por correo de verdad (hoy el formulario solo dice "abren pronto"). Se trabaja en el hilo de la landing de suscripción. | S | 3 | En definición |
| HU-4.2 | Las redes (LinkedIn, X, YouTube) apuntan a URLs reales o se quitan. *Faltan las URLs del PO.* | S | 1 | Bloqueada (URLs) |
| HU-4.3 | Imagen al compartir (`og:image`). | C | 2 | Propuesta |

## Deuda técnica *(propuesta por la auditoría UX/UI)*
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| DT-1 | Extraer el CSS a un archivo compartido. | S | 3 | Propuesta |
| DT-2 | Reducir de 3 a 2 familias de fuentes. | C | 1 | Propuesta |

---

# ✅ Completado
*(Se llena al cerrar cada sprint.)*
