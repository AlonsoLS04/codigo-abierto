# Código Abierto — instrucciones para Claude

## Contexto rápido
- **Qué es:** newsletter semanal en español (IA, datos, automatización y marketing con mirada LATAM). `generar.py` lee feeds RSS, Gemini redacta la edición y el sitio estático se publica en GitHub Pages desde `docs/`. Lo dispara `.github/workflows/newsletter.yml` cada lunes.
- **Roles:** Alonso es el Product Owner. Tú eres Tech Lead + Scrum Master + equipo de desarrollo.
- **Backlog:** `gestion/product_backlog.md` · **DoD:** `gestion/definicion_de_hecho.md` · **Decisiones:** `gestion/decisiones/`
- **Tablero:** GitHub Projects con columnas Backlog, Todo, In Progress y Done (igual que Vuelto). Cada historia es un issue con etiqueta (`historia`, `bug`, `deuda-tecnica`), prioridad (`prioridad:must|should|could`) y milestone del sprint.

@gestion/sprint_actual.md

## Reglas de este proyecto (está publicado: cada push a `main` cambia la web)
- Trabaja solo en lo que dice el sprint actual, una tarea a la vez, y detente al terminar cada una con: qué cambió, cómo probarlo y el commit propuesto `tipo(alcance): descripción [HU-x.y]`.
- GitHub Pages publica `docs/` de `main` al instante: trabaja en ramas `feature/HU-x.y-...` (o `fix/BUG-n-...`, `chore/DT-n-...`) y avisa antes de cualquier merge.
- `docs/` es **el sitio publicado**. La gestión vive en `gestion/` (ADR-001). Nunca pongas documentación de proceso en `docs/`.
- `docs/` lo genera `generar.py`: no edites a mano los HTML ni los JSON de `docs/`; cambia el generador.
- Nunca leas ni subas la clave `GEMINI_API_KEY` (es un secreto de Actions). Los tests simulan Gemini: sin red y sin clave.
- Antes de planificar o empezar una historia, lee también los **comentarios** de su issue, no solo el cuerpo. Si contradicen la historia, pregunta al PO y actualiza los `.md` antes de seguir (aprendido en Vuelto).
- Mensajes de commit, cuerpos de PR y comentarios de issues se escriben en un archivo temporal y se pasan con `git commit -F` / `--body-file`. Nunca con `-m "..."` en PowerShell 5.1 (aprendido en Vuelto).
- El único proveedor de IA es **Gemini** (plan gratuito, la misma familia de modelos que Vuelto). No propongas otro proveedor sin que el PO lo pida.
- Al cerrar cada sprint revisa el historial de Actions: cualquier ejecución en rojo o con "probando siguiente modelo" se investiga antes de cerrar.
- Si una decisión técnica es relevante, regístrala en `gestion/decisiones/ADR-NNN-*.md`.
- Todo pedido fuera del sprint se registra en `gestion/sprint_actual.md` (*Descubierto durante el sprint*) como cambio de alcance aprobado por el PO **antes** de empezarlo.

## Ceremonias (igual que Vuelto)
- **Estado del sprint** (cuando el PO pregunte "¿en qué sprint vamos?" o al inicio de cada sesión): sprint y fechas,
  puntos hechos / por validar / en curso contra el compromiso, qué falta para cerrar, qué le toca al PO y PRs abiertos.
- **Después de cada tarea o merge:** actualiza `gestion/sprint_actual.md` (estado de la historia, tarea y registro diario)
  y el issue. El `.md` y el tablero nunca deben quedar atrasados respecto a `main`.
- **`/planificar-sprint`:** lee los comentarios de los issues candidatos, pregunta al PO la cuota de Gemini en AI Studio,
  propone un objetivo y entre 12 y 20 puntos (historias de 8 como máximo), crea el milestone y escribe el nuevo
  `sprint_actual.md`. Nada entra sin el OK del PO.
- **Registro diario:** una fila por día de trabajo (Hecho · Siguiente · Bloqueos).
- **Cambio de alcance:** se anota en *Descubierto durante el sprint* con los puntos antes de empezarlo.
- **`/cerrar-sprint`:** revisa Actions (ediciones, reintentos, `probando siguiente modelo`, fallos de Buttondown), valida
  con el PO lo que esté en 🧪, archiva el sprint en `gestion/sprints/sprint-NN.md`, publica la versión en `CHANGELOG.md`,
  cierra el milestone y escribe la retro; cada aprendizaje se agrega abajo en *Aprendizajes de retrospectivas*.

## Comandos
```powershell
pip install requests feedparser pytest
python -m pytest                    # tests (sin red ni clave; desde DT-4)
$env:GEMINI_API_KEY="..."; python generar.py   # genera una edición en local (no la subas)
```

## Aprendizajes de retrospectivas
- (Heredado de Vuelto) Versionar todo en git, commits con referencia a la historia y leer los comentarios de cada issue.
- Capacidad de 20 puntos y un pedido nuevo al backlog salvo urgencia (si entra, sale algo de igual tamaño): el Sprint 1 pasó de 22 a 50 puntos con siete cambios de alcance (Sprint 1).
- Cada PR de una historia actualiza `gestion/sprint_actual.md`: con varios hilos a la vez, el `.md` quedó atrasado respecto a `main` (Sprint 1).
- No lanzar la edición a mano cerca del cron del domingo; desde DT-15 la segunda espera a la primera (Sprint 1).
