# 📰 Código Abierto — Newsletter semanal automático

Briefing de tecnología, IA, datos, automatización y marketing con mirada LATAM, publicado como
**sitio web** en GitHub Pages: <https://alonsols04.github.io/codigo-abierto/>

Cada lunes un workflow de GitHub Actions lee las noticias de la semana, Gemini redacta la edición
y el sitio se actualiza solo. **Costo total: S/ 0.00.**

## Qué publica

| Ruta | Qué es |
|---|---|
| `docs/index.html` | Portada: temas, tips de analista, listado de ediciones y suscripción |
| `docs/ediciones/NNN.html` | Cada edición, archivada para siempre |
| `docs/ediciones/NNN.json` | El contenido completo de cada edición |
| `docs/index.json` | Historial ligero de todas las ediciones |

Todo lo de `docs/` lo genera `generar.py`: no se edita a mano.

## Web de asesorías (`sitio/`)

`sitio/` es la web de asesorías **«Alonso Llaja.»** (HTML, CSS y JS sin dependencias). No la genera
`generar.py` y no se publica en GitHub Pages: la publica **Netlify** según `netlify.toml`. Netlify solo
vuelve a publicar cuando un commit toca `sitio/` o `netlify.toml`, así las ediciones semanales no gastan
créditos. Datos editables en `sitio/app.js`: `WHATSAPP`, `PRECIOS` y `LINKS_PAGO`. Si cambias el script
del `<head>` de `sitio/index.html`, recalcula su hash en la CSP de `sitio/_headers` y `sitio/vercel.json`.

## Cómo funciona

1. `generar.py` lee los feeds de `FEEDS` y `FEEDS_AUTOMATIZACION`.
2. Envía los titulares a Gemini con el `PROMPT` editorial y recibe la edición en JSON.
3. Valida los enlaces: borra los inventados y la sección de automatización solo admite casos reales.
4. Escribe la edición nueva, actualiza el historial y la portada, y regenera las ediciones anteriores
   para que su listado "Otras ediciones" incluya la nueva.
5. El workflow hace commit en `main` y GitHub Pages publica en 1 a 2 minutos.

## Horario real

El cron está programado para el **lunes 12:30 UTC (7:30 AM en Lima)**, pero GitHub arranca los crons
gratuitos con retraso: en la práctica la edición sale el lunes entre la tarde y la noche (hora de Lima).
Para lanzarla a mano: **Actions → Código Abierto Semanal → Run workflow**.

## Configuración

| Qué | Dónde |
|---|---|
| Clave de Gemini (gratis en <https://aistudio.google.com>) | Secreto de Actions `GEMINI_API_KEY` |
| Fuentes de noticias | `FEEDS` y `FEEDS_AUTOMATIZACION` en `generar.py` |
| Modelos de Gemini y reintentos | `MODELOS`, `REINTENTOS` y `ESPERA_SEG` en `generar.py` |
| Tono y estructura editorial | `PROMPT` en `generar.py` |
| Formulario de suscripción | `URL_SUSCRIPCION` en `generar.py` (vacío = el formulario solo muestra "abren pronto") |
| Redes sociales | `REDES` en `generar.py` |
| Horario | `cron` en `.github/workflows/newsletter.yml` (en UTC; Lima = UTC-5) |

GitHub Pages: **Settings → Pages → Deploy from a branch → `main` / `docs`**.

## Cómo se trabaja (kit ágil)

El proyecto se gestiona con Scrum, igual que Vuelto. Alonso es el Product Owner.

- Backlog: [`gestion/product_backlog.md`](gestion/product_backlog.md)
- Sprint actual: [`gestion/sprint_actual.md`](gestion/sprint_actual.md)
- Definición de Hecho: [`gestion/definicion_de_hecho.md`](gestion/definicion_de_hecho.md)
- Decisiones técnicas: [`gestion/decisiones/`](gestion/decisiones/)
- Cambios por versión: [`CHANGELOG.md`](CHANGELOG.md)
- Instrucciones para Claude: [`CLAUDE.md`](CLAUDE.md)

Cada historia es un issue con etiqueta y milestone. Se trabaja en ramas `feature/HU-x.y-...` con PR,
porque cada push a `main` cambia la web publicada.

## Solución de problemas

- **Falla el paso "Generar edición"** → abre el log del run. `503` es Gemini saturado; `404` es un modelo
  que ya no existe (quítalo de `MODELOS`); `429` es cuota agotada. Vuelve a lanzar el workflow más tarde.
- **La página no cambia** → GitHub Pages tarda 1 a 2 minutos tras cada commit; recarga con Ctrl+F5.
- **El cron no corrió un lunes** → GitHub puede retrasarlo varias horas. Si el repo pasa 60 días sin
  actividad, GitHub desactiva el cron; el commit semanal lo mantiene activo.
