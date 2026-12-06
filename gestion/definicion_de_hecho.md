# Definición de Hecho (DoD) — Código Abierto

Una historia está **Hecha** cuando cumple todo esto:

- [ ] Cumple todos sus criterios de aceptación.
- [ ] Tests nuevos o actualizados y CI en verde.
- [ ] El PO revisó el cambio en el PR (capturas o una edición de prueba generada en la rama, si cambia la web).
- [ ] La web publicada se ve bien en el celular y en la computadora después del merge.
- [ ] El flujo principal sigue funcionando: feeds → Gemini → edición nueva en `docs/` → GitHub Pages.
- [ ] No hay secretos ni claves en el código, en el commit ni en los logs.
- [ ] No se editaron a mano archivos generados de `docs/`.
- [ ] Documentación al día (README, `CHANGELOG.md` y, si aplica, un ADR).
- [ ] Commit con Conventional Commits y referencia `[HU-x.y]`.
- [ ] Issue cerrado y en la columna Done del tablero.
