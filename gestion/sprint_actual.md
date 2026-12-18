# Sprint 2: LATAM en acción, base de la web de servicios y privacidad

- **Objetivo del sprint:** que el newsletter sume fuentes y casos reales de empresas de Latinoamérica, que la web de
  servicios tenga su portada sin romper ninguna URL del newsletter, que el sitio
  publique su política de privacidad antes de empezar a cobrar.
- **Fechas:** 2026-12-08 → **2026-12-20** (adelantado: el Sprint 1 se cerró el 2026-12-08) · **Versión objetivo:** v1.2.0
- **Capacidad:** 20 puntos (retro del Sprint 1) · **Compromiso:** **18 puntos** (20 al planificar; SP-1, 2 pts, salió el 2026-12-15) (17 del sprint mixto aprobado por el PO el
  2026-12-06 + HU-7.2, 3 pts, aprobada por el PO el 2026-12-08)
- **Milestone:** [Sprint 2](https://github.com/AlonsoLS04/codigo-abierto/milestone/2)

## Regla del sprint
- Cada push a `main` cambia la web: ramas por historia, PR con CI en verde y OK del PO antes del merge.
- **Capacidad llena (retro del Sprint 1):** un pedido nuevo va al backlog salvo que sea urgente; si entra, sale algo de
  igual tamaño (primero en salir: HU-8.2, que pasaría al Sprint 3).
- Cada PR de una historia actualiza este archivo (estado, tarea y registro diario).
- **El newsletter no se toca:** DT-14 va antes que HU-9.1 para que el test de URLs proteja las ediciones ya enviadas.
  Desde el 2026-12-15 las dos se adaptan a `sitio/` (decisión del PO): la portada del newsletter no se mueve.
- **Cuota de Gemini (revisada con el PO el 2026-12-08, AI Studio, 28 días):** 28 solicitudes en total, como máximo 7 en
  un día (el domingo de la edición); ningún modelo se acerca al 80 % del límite diario. Errores: 404 semanales hasta el
  30 de noviembre (`gemini-3-flash`, retirado en BUG-2) y un 503 el 6 de diciembre que el reintento resolvió. Sin 429.
  HU-8.1 puede empezar; se vuelve a mirar al cerrar el sprint porque más fuentes alargan el prompt.

## Historias comprometidas
| ID | Historia | Puntos | Estado |
|----|----------|--------|--------|
| BUG-3 ([#33](https://github.com/AlonsoLS04/codigo-abierto/issues/33)) | Archivos de caché de Python subidos al repositorio | 1 | ✅ Hecha (PR #87, 2026-12-08) |
| DT-14 ([#67](https://github.com/AlonsoLS04/codigo-abierto/issues/67)) | Test que protege las URLs del newsletter (adaptada a `sitio/`) | 3 | ✅ Hecha (PR #92, 2026-12-16) |
| HU-9.1 ([#68](https://github.com/AlonsoLS04/codigo-abierto/issues/68)) | Portada de servicios con el newsletter integrado (adaptada a `sitio/`) | 3 | ✅ Hecha (PR #93, 2026-12-16) |
| HU-7.2 ([#39](https://github.com/AlonsoLS04/codigo-abierto/issues/39)) | Política de privacidad y términos de suscripción | 3 | ✅ Hecha (PR #88, merge con OK del PO el 2026-12-15) |
| HU-8.1 ([#47](https://github.com/AlonsoLS04/codigo-abierto/issues/47)) | Fuentes de noticias de Latinoamérica y Centroamérica | 3 | 🧪 En `main` (PR #90), se valida en la edición 018 |
| HU-8.2 ([#48](https://github.com/AlonsoLS04/codigo-abierto/issues/48)) | Sección «LATAM en acción» con casos reales de empresas de la región | 5 | 🧪 En `main` (PR #91), se valida en la edición 018 |
| | **Total** | **18** | |

Orden: BUG-3 primero (1 punto, limpia el repo); DT-14 antes de HU-9.1 (protege el newsletter); HU-7.2 antes de cualquier cobro; HU-8.1 antes de HU-8.2 (la sección necesita las fuentes).

## Tareas
| ID | Tarea | HU | Estado | Notas |
|----|-------|----|--------|-------|
| T1 | Quitar `__pycache__/` del repo y agregarlo a `.gitignore` | BUG-3 | ✅ | 3 `.pyc` fuera del repo (ya estaban en `.gitignore`); `tests/test_repo.py` hace fallar la CI si vuelve a entrar uno |
| T2 | Test en CI con la lista de URLs ya publicadas del newsletter, el `index.json` que lee `sitio/` y el formulario de suscripción | DT-14 | ✅ | `tests/urls_newsletter.txt` (46 rutas) y `tests/test_urls_newsletter.py` (6 tests): falla si desaparece una URL, si una edición del índice no tiene página, si `index.json` pierde `numero`/`titulo`/`url_html`, si la portada o una edición pierden el formulario, si `sitio/` enlaza una URL que no existe o si regenerar deja de escribir alguna. Las plantillas ya están separadas: `sitio/` es estático y `generar.py` solo escribe `docs/` |
| T3 | Validar la portada de `sitio/` contra los criterios de HU-9.1 (hero, 3 servicios, última edición, contacto, menú) con capturas en 360, 768 y 1280 px | HU-9.1 | ✅ | Cumple: hero con la última edición, «Tres formas de trabajar juntos» (3 servicios), bloque del newsletter con las 3 últimas ediciones en vivo desde `index.json`, contacto por WhatsApp y preguntas frecuentes. Menú: Servicios, Proyectos (= Casos), Asesorías (= Paquetes) y Newsletter. Sin desborde horizontal en 360, 768 y 1280 px. Ajuste: los números de edición se muestran como en el newsletter (#16, no #016). Capturas en `/mnt/project-files/hu-9.1/` |
| T4 | ~~Comparar pasarelas~~ | SP-1 | — | Fuera del sprint el 2026-12-15 (decisión del PO). La comparación queda en el PR #89 (ADR-003, propuesta) |
| T5 | `privacidad.html` generada por `generar.py` (Ley 29733 y DS 016-2024-JUS), enlazada desde el pie y el formulario; el PO la revisa antes de publicar | HU-7.2 | ✅ | `render_privacidad()`, enlace en todos los pies y en la casilla del formulario; 3 tests. Decidido por Claude el 2026-12-14 (el PO pidió avanzar solo): contacto por LinkedIn (`CONTACTO_PRIVACIDAD` vacío; no se publica ningún correo), se mantiene «mayores de 18» y `sitio/` sí la enlaza en la casilla de su formulario de suscripción (también guarda correos en Buttondown; la privacidad de pagos sigue en HU-9.7). El PO puede cambiar cualquiera con una línea |
| T6 | Feeds LATAM probados desde Actions (Google News por país, Bloomberg Línea, Infobae, Expansión, etc.) | HU-8.1 | 🧪 | `FEEDS_LATAM`: Google News de 12 países (6 de Sudamérica y México, 6 de Centroamérica y el Caribe) + 10 medios, 4 entradas por feed, marca `[LATAM]`, medio real de Google News y sin repetidos entre países. VentureBeat fuera (0 entradas en las ediciones 016 y 017). 4 tests. **Probado desde Actions el 2026-12-14:** los 22 feeds LATAM traen entradas; 58 noticias LATAM sin repetidos (192 en total, lista de 85 mil caracteres) |
| T7 | Sección «LATAM en acción» con casos reales y enlace a la fuente | HU-8.2 | 🧪 | `latam_en_accion` en el prompt (hasta 3 casos, solo de noticias `[LATAM]`), `validar_latam` descarta enlaces que no son `[LATAM]` y más de 2 por país; sección en la web y una línea en el correo; vacía no aparece. 5 tests |

Estados: ⏳ Pendiente · 🔄 En curso · 🧪 En `main`, falta validar · ✅ Hecha · ⛔ Bloqueada

## Descubierto durante el sprint
> Todo pedido fuera del sprint se registra aquí como «cambio de alcance aprobado por el PO» **antes** de empezarlo.

- **2026-12-15 · Cambio de alcance aprobado por el PO (sin cambio de puntos):** DT-14 y HU-9.1 se planificaron el 6 de
  diciembre, antes de que la web de servicios «Alonso Llaja.» pasara a `sitio/` (HU-9.9, Vercel). El PO decidió
  adaptarlas: DT-14 queda como el test que protege las URLs del newsletter y el `index.json` que lee `sitio/`; HU-9.1 se
  valida sobre la portada de `sitio/`. La portada del newsletter no pasa a `/newsletter.html` (ADR-002 no se escribe).
- **2026-12-15 · SP-1 sale del sprint (decisión del PO):** preguntó si se puede usar Stripe (no acepta comerciantes con
  empresa en Perú) y decidió sacar la pasarela del Sprint 2 hasta encontrar una que lo convenza. Vuelve al backlog con
  sus 2 puntos; el compromiso queda en 18. La comparación sigue en el PR #89 (ADR-003, propuesta).

## Registro diario
| Fecha | Hecho | Siguiente | Bloqueos |
|-------|-------|-----------|----------|
| 2026-12-08 | Sprint 1 cerrado (50/50, v1.1.0). Sprint 2 planificado: 17 pts del mixto + HU-7.2 = 20 pts, aprobado por el PO | T1 (BUG-3) | — |
| 2026-12-08 | Cuota de Gemini revisada con el PO: bien (máximo 7 solicitudes en un día, sin 429) | T1 (BUG-3) | — |
| 2026-12-08 | T1 ✅ y **BUG-3 Hecha**: PR #87 en `main` con OK del PO, CI en verde, #33 cerrado. T5 (HU-7.2): `privacidad.html` generada y enlazada; PR abierto para revisión del PO | Revisión de la política por el PO → merge | El PO decide el correo de contacto |
| 2026-12-14 | Edición 017 publicada sola el domingo. El PO pidió avanzar el Sprint 2 por cuenta de Claude y avisar solo las decisiones suyas. HU-7.2: decisiones menores tomadas (ver T5) y PR #88 al día con `main` | Merge de HU-7.2 → SP-1 y HU-8.1 | HU-9.1 y DT-14 se planificaron antes de que la web de servicios pasara a `sitio/` (HU-9.9): el PO decide su nuevo alcance |
| 2026-12-15 | Decisiones del PO: merge de #88, #90 y #91; desde ahora cada merge con su OK; DT-14 y HU-9.1 se adaptan a `sitio/`; la pasarela sigue abierta (preguntó por Stripe). **HU-7.2 Hecha** (#88 en `main`) | DT-14 y HU-9.1 adaptadas a `sitio/` | SP-1: el PO elige la pasarela |
| 2026-12-15 | PR #92 (DT-14) y #93 (HU-9.1) abiertos con CI en verde. **SP-1 sale del sprint** por decisión del PO (vuelve al backlog; compromiso 18 pts) | OK del PO para #92 y #93 → edición 018 el domingo 20 (valida HU-8.1 y HU-8.2) → `/cerrar-sprint` | — |
| 2026-12-16 | PR #92 y #93 en `main` con OK del PO; **DT-14 y HU-9.1 Hechas**, #67 y #68 cerrados. Van 10 de 18 puntos hechos y 8 por validar (HU-8.1 y HU-8.2) | Edición 018 el domingo 20 → validar HU-8.1 y HU-8.2 → `/cerrar-sprint` | — |

## Riesgos
- **Gemini gratuito:** más fuentes en HU-8.1 alargan el prompt; se mide la cuota antes de empezar.
- **Varias épicas a la vez (LATAM, servicios, privacidad):** el test de URLs (DT-14) protege el newsletter de los cambios de la web.
