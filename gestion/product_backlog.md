# Product Backlog — Código Abierto

**Product Owner:** Alonso
**Producto:** Código Abierto (newsletter semanal en GitHub Pages)
**Última actualización:** 2026-12-06

## Visión
Para profesionales de LATAM que quieren estar al día en IA, datos, automatización y marketing sin perder horas leyendo,
**Código Abierto** es un briefing semanal en español que llega cada lunes con lo importante, casos reales verificables
y un tip práctico. A diferencia de los newsletters de "gurús", cada historia enlaza a su fuente real y no tiene costo.

**Fuera de alcance (por ahora):** contenido de pago en el newsletter, publicidad, otro proveedor de IA que no sea Gemini.

**Desde 2026-12-06 (épica 9):** el sitio también ofrece los servicios de Alonso (análisis de datos, automatización y
programas) con cobro por link de pago. El newsletter sigue gratis y sus URLs no cambian.

## Convenciones
- ID: `HU-<épica>.<n>` · Spike: `SP-<n>` · Deuda técnica: `DT-<n>` · Bug: `BUG-<n>`
- Prioridad MoSCoW: **M**ust · **S**hould · **C**ould · **W**on't (por ahora)
- Puntos (solo en pendientes): 1, 2, 3, 5, 8
- Estado: Propuesta · Pendiente · En sprint N · Hecha (Sprint N)
- Issue en GitHub junto al ID (`#N`).
- Etiqueta `seguridad` para todo lo que toca secretos, datos personales o la superficie del sitio. Tablero: GitHub Projects con Backlog, Todo, In Progress y Done.

## Cadencia *(propuesta, pendiente de aprobación del PO)*
- **Duración del sprint:** 2 semanas, de lunes a domingo. Planificación el lunes de inicio; revisión, retro y cierre el domingo final.
- **Capacidad:** 20 puntos por sprint (la misma de Vuelto desde su Sprint 10).
- **Compromiso mínimo:** 12 puntos. Por debajo, el sprint no justifica la ceremonia.
- **Compromiso máximo:** 20 puntos. Más que eso es una excepción que el PO aprueba y queda escrita en el sprint (el Sprint 1 cerró en 30 por esa vía).
- **Tamaño máximo de una historia:** 8 puntos. Si pesa más, se divide antes de entrar al sprint.
- Puntos permitidos: 1, 2, 3, 5 y 8.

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

## Épica 1 — Archivo y navegación de ediciones *(auditoría UX/UI)*
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| HU-1.1 ([#10](https://github.com/AlonsoLS04/codigo-abierto/issues/10)) | Como lector, quiero ver solo las últimas ediciones en la portada, para no hacer scroll por todo el historial. | M | 3 | En sprint 1 (PR #8) |
| HU-1.2 ([#11](https://github.com/AlonsoLS04/codigo-abierto/issues/11)) | Como lector, quiero un archivo agrupado por mes, para encontrar una edición vieja sin recorrer todas. | M | 5 | En sprint 1 (PR #8) |
| HU-1.3 ([#14](https://github.com/AlonsoLS04/codigo-abierto/issues/14)) | Como lector de una edición, quiero ir a la anterior o la siguiente sin volver a la portada. | S | 3 | Propuesta |
| HU-1.4 ([#15](https://github.com/AlonsoLS04/codigo-abierto/issues/15)) | Como lector, quiero filtrar el archivo por tema. | C | 5 | Propuesta |

## Épica 2 — Experiencia móvil *(propuesta)*
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| HU-2.1 ([#12](https://github.com/AlonsoLS04/codigo-abierto/issues/12)) | Como lector en el celular, quiero filas más cortas en el listado. | M | 2 | En sprint 1 (PR #8) |
| HU-2.2 ([#16](https://github.com/AlonsoLS04/codigo-abierto/issues/16)) | Como lector en el celular, quiero llegar rápido al contenido de una edición. | S | 2 | Propuesta |
| HU-2.3 ([#13](https://github.com/AlonsoLS04/codigo-abierto/issues/13)) | Como PO, quiero evidencia de que la página funciona en 360, 768 y 1280 px. | M | 2 | En sprint 1 (PR #8) |
| HU-2.4 ([#17](https://github.com/AlonsoLS04/codigo-abierto/issues/17)) | Botón "volver arriba" en móvil. | C | 1 | Propuesta |

## Épica 3 — Accesibilidad *(propuesta)*
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| HU-3.1 ([#18](https://github.com/AlonsoLS04/codigo-abierto/issues/18)) | Foco visible y "Saltar al contenido". | S | 1 | Propuesta |
| BUG-1 ([#19](https://github.com/AlonsoLS04/codigo-abierto/issues/19)) | El contenido queda invisible si el JavaScript no carga. | S | 1 | Propuesta |

## Épica 4 — Confianza y conversión
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| HU-4.1 ([#20](https://github.com/AlonsoLS04/codigo-abierto/issues/20)) | Como visitante, quiero suscribirme por correo de verdad (hoy el formulario solo dice "abren pronto"). Se trabaja en el hilo de la landing de suscripción. | S | 3 | En definición |
| HU-4.2 ([#21](https://github.com/AlonsoLS04/codigo-abierto/issues/21)) | Las redes (LinkedIn, X, YouTube) apuntan a URLs reales o se quitan. *Faltan las URLs del PO.* | S | 1 | Bloqueada (URLs) |
| HU-4.3 ([#22](https://github.com/AlonsoLS04/codigo-abierto/issues/22)) | Imagen al compartir (`og:image`). | C | 2 | Propuesta |

## Épica 6 — Identidad visual
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| HU-6.1 ([#28](https://github.com/AlonsoLS04/codigo-abierto/issues/28)) | Como lector, quiero que el sitio conserve su estilo oscuro pero sin rasgos genéricos, con el CSS en un archivo compartido. | S | 5 | En sprint 1 (PR #27) |

## Épica 7 — Seguridad y privacidad *(auditoría del 2026-12-06, candidatas al Sprint 2)*
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| BUG-3 ([#33](https://github.com/AlonsoLS04/codigo-abierto/issues/33)) | Archivos de caché de Python (`.pyc`) subidos al repo. | M | 1 | Sprint 2 |
| DT-9 ([#34](https://github.com/AlonsoLS04/codigo-abierto/issues/34)) | Token del tablero con permisos mínimos y sin ejecutar código de ramas. | M | 2 | Pendiente |
| HU-7.1 ([#37](https://github.com/AlonsoLS04/codigo-abierto/issues/37)) | Cabeceras de seguridad (CSP, referrer) en las páginas publicadas. | M | 2 | Pendiente |
| HU-7.2 ([#39](https://github.com/AlonsoLS04/codigo-abierto/issues/39)) | Política de privacidad y términos de suscripción (Ley 29733). | M | 3 | Sprint 2 |
| HU-7.3 ([#40](https://github.com/AlonsoLS04/codigo-abierto/issues/40)) | Suscripción con consentimiento explícito, double opt-in, baja en un clic y sin correos en el repo. | M | 2 | Pendiente |
| DT-10 ([#35](https://github.com/AlonsoLS04/codigo-abierto/issues/35)) | La clave de Gemini viaja en una cabecera, no en la URL. | S | 1 | Pendiente |
| DT-11 ([#36](https://github.com/AlonsoLS04/codigo-abierto/issues/36)) | Solo enlaces http/https en el sitio generado. | S | 2 | Pendiente |
| DT-12 ([#38](https://github.com/AlonsoLS04/codigo-abierto/issues/38)) | Secret scanning, push protection, Dependabot, CodeQL y acciones fijadas por SHA. | S | 2 | Pendiente |
| HU-7.4 ([#41](https://github.com/AlonsoLS04/codigo-abierto/issues/41)) | Inscribir el banco de datos de suscriptores ante la ANPD (lo hace el PO). | S | 1 | Pendiente |
| HU-7.5 ([#42](https://github.com/AlonsoLS04/codigo-abierto/issues/42)) | `SECURITY.md` y criterios de seguridad en la Definición de Hecho. | S | 1 | Pendiente |
| DT-13 ([#43](https://github.com/AlonsoLS04/codigo-abierto/issues/43)) | Fuentes servidas desde el propio sitio (sin Google Fonts). | C | 1 | Pendiente |

## Épica 8 — LATAM en acción
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| HU-8.1 ([#47](https://github.com/AlonsoLS04/codigo-abierto/issues/47)) | Fuentes de noticias de Latinoamérica y Centroamérica. | M | 3 | Sprint 2 |
| HU-8.2 ([#48](https://github.com/AlonsoLS04/codigo-abierto/issues/48)) | Sección «LATAM en acción» con casos reales de empresas de la región. | M | 5 | Sprint 2 |
| HU-8.3 ([#49](https://github.com/AlonsoLS04/codigo-abierto/issues/49)) | La sección de automatización incluye mejora continua y agilidad de procesos. | S | 2 | Pendiente |

## Épica 9 — Web de servicios *(aprobada por el PO el 2026-12-06; mockup: https://claude.ai/artifact/4wJRAHYLoTMsQNZXUuZtZC)*
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| SP-1 ([#66](https://github.com/AlonsoLS04/codigo-abierto/issues/66)) | Elegir la pasarela de pago que funciona desde Perú (Stripe y Link no aceptan comerciantes peruanos). | M | 2 | Backlog (salió del Sprint 2 el 2026-12-15; comparación en ADR-003, PR #89) |
| DT-14 ([#67](https://github.com/AlonsoLS04/codigo-abierto/issues/67)) | Plantillas separadas en `generar.py` y test en CI que protege las URLs del newsletter. | M | 3 | Sprint 2 |
| HU-9.1 ([#68](https://github.com/AlonsoLS04/codigo-abierto/issues/68)) | Portada de servicios con el newsletter integrado; la portada actual pasa a `/newsletter.html` (ADR-002). | M | 3 | Sprint 2 |
| HU-9.2 ([#69](https://github.com/AlonsoLS04/codigo-abierto/issues/69)) | Recomendador «¿Qué necesitas?» que lleva al paquete. | S | 2 | Propuesta (Sprint 3) |
| HU-9.3 ([#70](https://github.com/AlonsoLS04/codigo-abierto/issues/70)) | Paquetes con precio y pago con tarjeta por link de pago. | M | 5 | Propuesta (Sprint 3) |
| HU-9.4 ([#71](https://github.com/AlonsoLS04/codigo-abierto/issues/71)) | Página de gracias tras el pago con enlace para agendar. | M | 2 | Propuesta (Sprint 3) |
| HU-9.5 ([#72](https://github.com/AlonsoLS04/codigo-abierto/issues/72)) | Casos: Código Abierto, Vuelto y casos de cliente con permiso. | S | 3 | Propuesta |
| HU-9.6 ([#73](https://github.com/AlonsoLS04/codigo-abierto/issues/73)) | Contacto y preguntas frecuentes. | S | 2 | Propuesta |
| HU-9.7 ([#74](https://github.com/AlonsoLS04/codigo-abierto/issues/74)) | Términos del servicio, privacidad de pagos y Libro de Reclamaciones (si aplica). | M | 3 | Propuesta (Sprint 3) |
| HU-9.8 ([#75](https://github.com/AlonsoLS04/codigo-abierto/issues/75)) | Medir clics en «Pagar» y «Agendar» sin cookies. | C | 2 | Propuesta |
| HU-9.9 ([#78](https://github.com/AlonsoLS04/codigo-abierto/issues/78)) | Web de asesorías «Alonso Llaja.» en `sitio/`, publicada en Netlify desde GitHub sin gastar créditos con el newsletter. | S | 3 | Sprint 1 (cambio de alcance) |

**Sprint 2 (8 → 20 dic, adelantado), mixto aprobado por el PO el 2026-12-06 (17 pts) + HU-7.2 (3) aprobada el 2026-12-08 = 20 pts (18 desde el 2026-12-15: SP-1 volvió al backlog por decisión del PO):** HU-8.1 (3), HU-8.2 (5), DT-14 (3), HU-9.1 (3), BUG-3 (1), HU-7.2 (3). HU-8.3 vuelve al backlog.

## Deuda técnica
| ID | Historia | Prioridad | Pts | Estado |
|----|----------|-----------|-----|--------|
| DT-1 ([#23](https://github.com/AlonsoLS04/codigo-abierto/issues/23)) | Extraer el CSS a un archivo compartido. | S | 3 | Propuesta |
| DT-7 ([#29](https://github.com/AlonsoLS04/codigo-abierto/issues/29)) | Skills de UX/UI instaladas en el repo. | S | 1 | En sprint 1 |
| DT-8 ([#30](https://github.com/AlonsoLS04/codigo-abierto/issues/30)) | El tablero de GitHub Projects se ordena solo (workflow con `PROJECT_TOKEN`). | S | 2 | Hecha (Sprint 1) |
| DT-2 ([#24](https://github.com/AlonsoLS04/codigo-abierto/issues/24)) | Reducir de 3 a 2 familias de fuentes. | C | 1 | Propuesta |

---

# ✅ Completado
*(Se llena al cerrar cada sprint.)*
