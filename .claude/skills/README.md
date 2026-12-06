# Skills de diseño UX/UI del proyecto

Claude Code carga estas skills automáticamente al abrir el repo. Úsalas en todo cambio visual de `docs/` o de las plantillas de `generar.py`.

| Skill | Cómo llega | Para qué sirve |
|---|---|---|
| `frontend-design` (Anthropic) | Copiada aquí (Apache 2.0) y también como plugin | Dirección visual con intención y lista de rasgos "genéricos" que hay que evitar |
| `frontend-design-anclas` (Ilm-Alan) | Copiada aquí (MIT) | 8 anclas estéticas con tokens cerrados (Swiss, Industrial, Brutalist...) |
| `ui-ux-pro-max` | Plugin (`.claude/settings.json`) | Generador de sistema de diseño y 141 reglas UX: `--design-system` |
| `sumi` | Plugin (`.claude/settings.json`) | Equipo de diseño: `/sumi:inspo`, `/sumi:fix`, `/sumi:grade`, `/sumi:audit` |
| `awesome-ux-skills` | Instalación manual (el repo no publica licencia) | Heurísticas de Nielsen, accesibilidad, `craft`, carga cognitiva |

Al abrir el repo con Claude Code, acepta instalar los plugins que propone. Para `awesome-ux-skills`:

```bash
git clone https://github.com/tommyjepsen/awesome-ux-skills && cd awesome-ux-skills && ./install.sh
```
