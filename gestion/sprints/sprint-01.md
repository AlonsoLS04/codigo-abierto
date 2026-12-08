# Sprint 1: Retomar con orden y ediciones confiables (cerrado)

> Archivado el 2026-12-08. Cerrado antes de la fecha prevista (2026-12-20) por decisión del PO: todo estaba hecho y validado.

- **Objetivo del sprint:** que Código Abierto se gestione con el kit ágil de Vuelto, que no se pierda ninguna edición
  semanal aunque Gemini falle un rato, y que la portada se lea cómoda en el celular.
- **Fechas:** 2026-12-07 → **2026-12-20** · **Versión objetivo:** v1.1.0
- **Capacidad:** por definir en la retro (primer sprint) · **Compromiso:** 50 puntos (22 al planificar + 28 por cambios de alcance aprobados por el PO el 2026-12-06)
- **Milestone:** [Sprint 1](https://github.com/AlonsoLS04/codigo-abierto/milestone/1)

## Regla del sprint
- Cada push a `main` cambia la web: ramas por historia, PR con CI en verde (desde DT-4) y OK del PO antes del merge.
- Las historias de la auditoría UX/UI que entran (HU-1.1, 1.2, 2.1 y 2.3) las aprobó el PO el 2026-12-06; el resto queda en el backlog.

## Historias comprometidas
| ID | Historia | Puntos | Estado |
|----|----------|--------|--------|
| HU-0.1 ([#1](https://github.com/AlonsoLS04/codigo-abierto/issues/1)) | Kit ágil de Vuelto en el repo | 2 | ✅ Hecha (PR #6; tablero creado) |
| BUG-2 ([#2](https://github.com/AlonsoLS04/codigo-abierto/issues/2)) | Faltan ediciones cuando Gemini está saturado | 3 | ✅ Hecha (PR #9; validada en Actions el 2026-12-08: #016 publicada y el lunes se saltó sin duplicar) |
| DT-3 ([#3](https://github.com/AlonsoLS04/codigo-abierto/issues/3)) | 429 de cuota: saltar de inmediato al respaldo | 2 | ✅ Hecha (PR #9; no hubo 429 en producción, cubierto por los tests) |
| DT-4 ([#4](https://github.com/AlonsoLS04/codigo-abierto/issues/4)) | Tests de `generar.py` y CI | 2 | ✅ Hecha (PR #7, CI en verde en `main`) |
| DT-5 ([#5](https://github.com/AlonsoLS04/codigo-abierto/issues/5)) | README al día | 1 | ✅ Hecha (PR #6) |
| HU-1.1 ([#10](https://github.com/AlonsoLS04/codigo-abierto/issues/10)) | Solo las últimas ediciones en la portada | 3 | ✅ Hecha (PR #8) |
| HU-1.2 ([#11](https://github.com/AlonsoLS04/codigo-abierto/issues/11)) | Archivo agrupado por mes | 5 | ✅ Hecha (PR #8) |
| HU-2.1 ([#12](https://github.com/AlonsoLS04/codigo-abierto/issues/12)) | Listado compacto en móvil | 2 | ✅ Hecha (PR #8) |
| HU-2.3 ([#13](https://github.com/AlonsoLS04/codigo-abierto/issues/13)) | Verificación responsive en 3 anchos | 2 | ✅ Hecha (PR #8) |
| HU-6.1 ([#28](https://github.com/AlonsoLS04/codigo-abierto/issues/28)) | Estilo actual sin rasgos genéricos y CSS compartido | 5 | ✅ Hecha (PR #27) |
| DT-7 ([#29](https://github.com/AlonsoLS04/codigo-abierto/issues/29)) | Skills de UX/UI instaladas en el repo | 1 | ✅ Hecha (PR #25) |
| DT-8 ([#30](https://github.com/AlonsoLS04/codigo-abierto/issues/30)) | El tablero de GitHub Projects se ordena solo | 2 | ✅ Hecha (PR #31; primera ordenada en verde el 2026-12-06) |
| DT-9 ([#34](https://github.com/AlonsoLS04/codigo-abierto/issues/34)) | Token del tablero con permisos mínimos y sin ejecutar código de ramas | 2 | ✅ Hecha (PR #45; token viejo borrado por el PO) |
| HU-5.2 ([#55](https://github.com/AlonsoLS04/codigo-abierto/issues/55)) | Formulario de suscripción conectado a Buttondown, con casilla de consentimiento | 2 | ✅ Hecha (PR #50) |
| HU-5.4 ([#56](https://github.com/AlonsoLS04/codigo-abierto/issues/56)) | Enviar cada edición por correo automáticamente | 5 | ✅ Hecha (PR #50 y #53; el PO confirmó que la #016 llegó el lunes 7 a las 7:00) |
| HU-5.5 ([#57](https://github.com/AlonsoLS04/codigo-abierto/issues/57)) | Plantilla de correo compacta, legible en Gmail y Outlook | 3 | ✅ Hecha (PR #50 y #52; el PO recibió la edición especial) |
| HU-5.6 ([#58](https://github.com/AlonsoLS04/codigo-abierto/issues/58)) | Modo prueba: la edición queda como borrador en Buttondown hasta que el PO active el envío | 2 | ✅ Hecha (PR #50) |
| HU-6.2 ([#59](https://github.com/AlonsoLS04/codigo-abierto/issues/59)) | Portada con «Últimas ediciones» y número #15 | 1 | ✅ Hecha (PR #54) |
| HU-4.2 ([#21](https://github.com/AlonsoLS04/codigo-abierto/issues/21)) | Redes sociales reales o fuera (solo LinkedIn y GitHub) | 1 | ✅ Hecha (PR #61) |
| HU-9.9 ([#78](https://github.com/AlonsoLS04/codigo-abierto/issues/78)) | Web «Alonso Llaja.» en `sitio/` publicada en Netlify desde GitHub | 3 | ✅ Hecha (PR #79 y #80; Netlify conectado a GitHub: comenta en cada PR y salta los que no tocan `sitio/`) |
| DT-15 ([#82](https://github.com/AlonsoLS04/codigo-abierto/issues/82)) | Una sola edición del newsletter a la vez (`concurrency`) | 1 | ✅ Hecha (PR #83) |
| | **Total** | **50** · **hechos 50** | |

Orden: HU-0.1 y DT-5 primero (documentación); luego DT-4, para que BUG-2 y DT-3 lleguen con tests.

## Tareas
| ID | Tarea | HU | Estado | Notas |
|----|-------|----|--------|-------|
| T1 | `CLAUDE.md`, backlog, DoD, sprint actual, ADR-001 y `CHANGELOG.md` en `gestion/` | HU-0.1 | ✅ | PR de la rama `feature/HU-0.1-kit-agil` |
| T2 | Etiquetas, milestone "Sprint 1" e issues #1 a #5 en GitHub | HU-0.1 | ✅ | Hecho el 2026-12-06 |
| T3 | Tablero de GitHub Projects (Backlog, Todo, In Progress, Done) con los issues | HU-0.1 | ✅ | El PO creó el tablero (projects/4); lo ordena el workflow de DT-8 |
| T4 | README al día | DT-5 | ✅ | Mismo PR que T1 |
| T5 | `requirements*.txt`, tests con pytest y workflow de CI | DT-4 | ✅ | PR #7 en `main` |
| T6 | Reintentos de Gemini: 503 con espera larga, 404 se salta, 429 salta de inmediato, `GEMINI_MODEL`, JSON con 8192 tokens | BUG-2, DT-3 | ✅ | PR #9 en `main` |
| T8 | Portada corta, archivo por mes, listado compacto y capturas en 3 anchos | HU-1.1, 1.2, 2.1, 2.3 | ✅ | PR #8 en `main` |
| T7 | Segundo cron el martes que solo publica si la semana no tiene edición, e issue automático si falla | BUG-2 | ✅ | PR #9 en `main`. Validar en Actions el lunes 7 (y que el martes 8 termine sin publicar) |

| T9 | Validar en Actions la edición del lunes 7 (Gemini, reintento del martes) y el envío de Buttondown a las 7:00 | BUG-2, DT-3, HU-5.4 | ✅ | Revisado el 2026-12-08: ver registro diario. El PO confirmó el correo |
| T10 | Merge del PR #54 con OK del PO | HU-6.2 | ✅ | En `main` |
| T12 | Web «Alonso Llaja.» en `sitio/`, `netlify.toml` con `ignore` y cabeceras de seguridad; el PO conecta Netlify a GitHub | HU-9.9 | ✅ | PR #79 en `main`; Netlify conectado (#78 cerrado) |
| T11 | Cierre del sprint: revisión, retro, CHANGELOG v1.1.0, `sprints/sprint-01.md`, cerrar milestone | Todas | ✅ | 2026-12-08, cerrado antes por decisión del PO |

Estados: ⏳ Pendiente · 🔄 En curso · 🧪 En `main`, falta validar · ✅ Hecha · ⛔ Bloqueada

## Descubierto durante el sprint
- **2026-12-06 · Diagnóstico de Actions:** el cron del lunes sí corre, pero GitHub lo arranca con 1 a 14 horas de
  retraso, así que la edición sale el lunes por la tarde o noche (Lima). Las ediciones del 5, 19 y 26 de octubre
  fallaron por 503 de Gemini en dos modelos y 404 en `gemini-3-flash` (ya no existe), con reintentos cada 5 s.
- **2026-12-06 · Descubierto en el diagnóstico (entra en BUG-2, sin cambio de puntos):** en la edición del 1 de diciembre
  `gemini-3.5-flash` devolvió tres veces un JSON cortado o inválido (tope de 4000 tokens) y salió con el respaldo.
  Se pide JSON con 8192 tokens. Además, el feed de VentureBeat (automatización) vino vacío: se vigila al cerrar.
- **2026-12-06 · Tablero:** la API disponible para Claude no llega a GitHub Projects. Decisión del PO: un workflow
  (`tablero.yml`, DT-8) lo ordena en cada cambio con el secreto `PROJECT_TOKEN` (token classic **solo con `project`**
  desde DT-9; creado por el PO). Cerrado → Done, con PR abierto → In Progress, sprint actual → Todo, resto → Backlog.
  El token vence según lo que eligió el PO: al renovarlo, se actualiza el secreto.
- **2026-12-06 · Cambio de alcance aprobado por el PO:** entran HU-6.1 (#28, 5 pts), DT-7 (#29, 1 pt) y DT-8 (#30, 2 pts).
  El sprint pasa de 22 a **30 puntos**.
- **2026-12-06 · Cambio de alcance aprobado por el PO (urgente, de la auditoría de seguridad):** DT-9 (#34, 2 pts) entra
  al sprint: el token tenía `repo` (control de todos los repos del PO). Pasa a solo `project` y el workflow solo corre el
  script de `main`. El sprint queda en **32 puntos**.
- **2026-12-06 · Cambio de alcance aprobado por el PO (épica 5, suscripción por correo):** el PO pidió la landing con
  suscripción y el envío de cada edición, eligió la maqueta "Línea de lunes" y creó su cuenta de Buttondown (HU-5.1,
  hecha por él). Entran HU-5.2 (2), HU-5.4 (5), HU-5.5 (3) y HU-5.6 (2): el sprint pasa a **44 puntos**. La clave
  vive solo en el secreto `BUTTONDOWN_API_KEY`; los correos de los suscriptores quedan en Buttondown, nunca en el repo.
  Se enlaza con HU-7.3 (#40: consentimiento, double opt-in y clave solo como secreto).
- **2026-12-06 · Pedido del PO (dentro de HU-5.4, sin cambio de puntos):** el correo llega **siempre el lunes a las
  7:00 (Lima)**. La edición se arma el domingo a las 12:00 y Buttondown la programa para el lunes a las 7:00; el cron
  del lunes queda como respaldo. El envío automático está activo (`BUTTONDOWN_MODO=enviar`, creada por el PO).
- **2026-12-06 · Cambio de alcance aprobado por el PO (ajustes de portada, HU-6.2 #59, PR #54, 1 pt; sprint en 45):** "Últimas ediciones",
  número visible "Edición #15", sin rótulo "Newsletter semanal", logo con "Abierto" en lila y favicon "CA_".
- **2026-12-06 · Nota del Scrum Master:** el sprint empezaba el lunes 7, pero casi todo el trabajo se hizo el 6.
  El PO decide si se cierra antes (martes 8, tras validar la edición del lunes) y el Sprint 2 se adelanta.
- **2026-12-06 · Pedido del PO tras recibir la edición especial (dentro de HU-5.5, sin cambio de puntos):** el correo
  muestra una sola noticia por sección, en una columna alineada a la izquierda, y todos sus enlaces llevan a la web.
  Las ediciones especiales se publican en el sitio (`docs/ediciones/especial-AAAA-MM-DD.html`, listadas en
  `docs/especiales.json`, aparte de `index.json` para no mover la numeración) y aparecen en la portada y el archivo.
  La del 6 de diciembre se publica con sus textos completos recuperados desde Actions.

- **2026-12-06 · Cambio de alcance aprobado por el PO:** HU-4.2 (#21, 1 pt) entra al sprint: el PO pidió dejar solo
  LinkedIn y GitHub y ocultar X y YouTube. Las redes sin URL real ya no se muestran. Sprint: **46 puntos**.
- **2026-12-06 · Cambio de alcance aprobado por el PO:** HU-9.9 (#78, 3 pts) entra al sprint. El PO eligió la web de
  asesorías «Alonso Llaja.» (propuesta C con Poppins), la probó en Netlify con zips y pidió actualizarla sin zips: vive en
  `sitio/` y Netlify publica desde GitHub. `netlify.toml` ignora los commits que no tocan `sitio/`, así las ediciones
  semanales no gastan créditos (plan gratis: 300 al mes, 15 por publicación). El newsletter sigue en GitHub Pages
  desde `docs/`. Vercel queda solo para pruebas (su plan gratis no permite uso comercial). Sprint: **49 puntos**.

- **2026-12-08 · Validación de BUG-2, DT-3 y HU-5.4 (T9):** el cron del domingo arrancó a las 23:01 UTC (6 h tarde) y
  publicó la #016 con `gemini-3.5-flash` al primer intento; Buttondown la dejó programada para el lunes 7 a las 7:00.
  El cron del lunes arrancó el martes 8 a las 02:26 UTC (14 h tarde) y terminó sin publicar ("la semana ya tiene
  edición"), como se esperaba. No hubo 503, 404, 429 ni JSON cortado.
- **2026-12-08 · Descubierto en T9 (sin cambio de alcance todavía):** a la misma hora del cron del domingo se lanzó la
  edición a mano. Las dos corrieron a la vez: la manual tuvo un timeout de Gemini (el reintento funcionó), pero falló al
  hacer push porque la otra ya había publicado, y abrió el issue #77 "Edición no publicada" (falsa alarma, ya cerrado).
  Arreglo: `concurrency` en `newsletter.yml` para que dos ejecuciones nunca corran juntas.
- **2026-12-08 · Cambio de alcance aprobado por el PO:** DT-15 (#82, 1 pt) entra al sprint. Sprint: **50 puntos**.

## Registro diario
| Fecha | Hecho | Siguiente | Bloqueos |
|-------|-------|-----------|----------|
| 2026-12-06 | Revisión del proyecto, diagnóstico de Actions y backlog aprobado por el PO. Issues #1 a #5 y #10 a #24, milestone "Sprint 1". PR #6 (kit), #7 (tests y CI), #8 (UX/UI) y #9 (Gemini) abiertos | Merge de los PR con OK del PO | El PO crea el tablero de GitHub Projects (T3) |
| 2026-12-06 | Merge de PR #6, #7 y #9 con OK del PO; CI en verde en `main`; issues #1 a #5 cerrados | Validar BUG-2 y DT-3 con la edición del lunes 7 en Actions; rebase y revisión del PR #8 | Tablero (T3) |
| 2026-12-06 | Tablero creado por el PO y ordenado por el workflow de DT-8 (PR #31); PR #26 en `main`. Cambio de alcance: HU-6.1, DT-7 y DT-8 entran al sprint (30 pts) | Validar la edición del lunes 7; PR #8, #27 y #25 | — |

| 2026-12-06 | PR #8, #27, #25, #44, #45, #50, #52 y #53 en `main`. DT-9 hecha y token viejo borrado. Suscripción activa con Buttondown; el PO recibió la edición especial. Issues #55 a #59 para la épica 5 y HU-6.2. Épica 8 (LATAM) aprobada para el Sprint 2 | T9 (validar el lunes), T10 (PR #54) | — |
| 2026-12-06 | Web «Alonso Llaja.» elegida, auditada y probada en Netlify con zips. Cambio de alcance: HU-9.9 (#78) entra (49 pts); PR con `sitio/` | El PO conecta Netlify a GitHub; T9 y T11 | — |
| 2026-12-06 | PR #60 (sprint al día y ceremonias de Vuelto en `CLAUDE.md`), PR #61 (HU-4.2: LinkedIn y GitHub) y PR #54 (HU-6.2) en `main` con OK del PO; #21 cerrado | T9 (martes 8) y T11 (cierre) | — |
| 2026-12-06 | PR #62 (favicon CA_), #63 (correo con una noticia por sección y especiales en la web) y #65 (un solo formulario en la portada, sin "Hecho desde LATAM") en `main` con OK del PO, dentro de HU-6.2 y sin cambio de puntos | T9 | — |
| 2026-12-08 | T9: edición #016 publicada el domingo y programada en Buttondown; el respaldo del lunes no duplicó. BUG-2, DT-3 y HU-5.4 hechas (el PO confirmó el correo de las 7:00). Descubierto: dos ejecuciones a la vez generaron el issue #77 (falsa alarma). DT-15 en `main` (PR #83) con OK del PO | T11: cierre del sprint con el PO | — |
| 2026-12-08 | T11: sprint cerrado con 50 de 50 puntos; retro aprobada por el PO; v1.1.0 en el `CHANGELOG.md`; milestone cerrado. HU-7.2 entra al Sprint 2 (PO) | Sprint 2 | Cuota de Gemini en AI Studio (la pasa el PO) |

## Riesgos
- **Gemini gratuito saturado o con modelos retirados:** BUG-2 y DT-3 lo mitigan; se revisa Actions al cerrar.
- **Conflictos en `generar.py`:** la auditoría UX/UI también lo cambia (plantillas y CSS). Se coordina el orden de los PR.

## Revisión del sprint (2026-12-08)
- **Resultado:** 50 de 50 puntos hechos, 21 issues cerrados. Versión **v1.1.0**.
- **Actions:** la #016 salió el domingo 6 con `gemini-3.5-flash` al primer intento y Buttondown la entregó el lunes 7 a
  las 7:00 (confirmado por el PO). El respaldo del lunes no duplicó. Única ejecución en rojo: la manual del 6 que chocó con
  el cron (issue #77, falsa alarma), resuelta con DT-15. Sin 503, 404, 429 ni «probando siguiente modelo». El cron de
  GitHub se atrasa entre 6 y 14 horas: por eso Buttondown programa el envío y la hora del correo no depende de Actions.
- **Pendiente de vigilar:** el feed de VentureBeat (automatización) vino vacío el 1 de diciembre; se revisa con HU-8.1.

## Retrospectiva (aprobada por el PO: «todo ok»)
**Qué funcionó**
- Ramas por historia, PR con CI en verde y OK del PO antes de cada merge: ningún cambio rompió la web.
- Validar en producción con fecha fija (edición y correo del lunes) y revisar Actions antes de cerrar.
- El robot del tablero (DT-8) y la auditoría de seguridad (token con permisos mínimos, DT-9) sin depender de la laptop del PO.

**Qué no funcionó**
- El compromiso pasó de 22 a 50 puntos por siete cambios de alcance: todos aprobados, pero el sprint dejó de medir capacidad.
- `sprint_actual.md` quedó atrasado respecto a `main` varias veces, con varios hilos trabajando a la vez.
- Una ejecución manual chocó con el cron y abrió un issue de falsa alarma (#77).

**Qué cambiamos en el Sprint 2**
- Capacidad de **20 puntos**; un pedido nuevo va al backlog salvo que sea urgente, y si entra, sale algo de igual tamaño.
- Cada PR de una historia actualiza `sprint_actual.md` en el mismo PR (o en el siguiente, si lo abre otro hilo).
- Dos ediciones nunca corren a la vez (DT-15, ya en `main`).

**Capacidad para el Sprint 2:** 20 puntos (la del kit de Vuelto). El Sprint 1 no sirve para medir velocidad: casi todo se hizo
en un día con alcance abierto.
