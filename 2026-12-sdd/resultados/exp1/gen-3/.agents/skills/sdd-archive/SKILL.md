---
name: sdd-archive
description: Verifica que una spec terminada tiene todas sus tareas en [x] y evidencia de cumplimiento de sus escenarios, pide la confirmación de la validación funcional final y la mueve de specs/<feature>/ a specs/_archive/<feature>/ con una cabecera de cierre. Úsala cuando el usuario pida archivar, cerrar o consolidar una spec, por ejemplo "Archiva la spec de...", "Cierra la feature X", "Consolida la spec terminada de..." o "Ejecuta sdd-archive para...".
---

# sdd-archive: verificar y archivar una spec

Esta skill es el último paso del flujo SDD manual: `sdd-propose` → `sdd-apply` → `sdd-archive`. Cierra una feature solo cuando está implementada, comprobada y validada por el usuario.

Por qué: `specs/` contiene el trabajo en curso y `specs/_archive/` el trabajo terminado. Archivar algo a medias confunde a quien lea el repositorio después.

## Cuándo activarla

Frases habituales del usuario:

- "Archiva la spec de..."
- "Cierra la feature X."
- "Consolida la spec terminada de..."
- "Ejecuta sdd-archive para..."

## Archivos

- **Leer:** `specs/<feature>/spec.md`, `specs/<feature>/design.md`, `specs/<feature>/tasks.md`, los tests y el código de la feature, y `package.json` para las comprobaciones.
- **Modificar:** solo `specs/<feature>/spec.md`, para añadir la cabecera de cierre.
- **Mover:** `specs/<feature>/` a `specs/_archive/<feature>/`.
- **No modificar:** código, tests, `design.md` ni `tasks.md`.

## Procedimiento

1. **Localiza `specs/<feature>/`.** Normaliza el nombre a kebab-case. Si no existe, lista las carpetas de `specs/` (sin `_archive/`) y pregunta cuál es. Si ya existe `specs/_archive/<feature>/`, detente y avisa: no sobrescribas un archivado.
2. **Comprueba que existen** `spec.md`, `design.md` y `tasks.md`. Si falta alguno, detente e indica cuál.
3. **Revisa todas las tareas** de `tasks.md`.
4. **Si alguna tarea sigue en `[ ]`:**
   - lista las tareas pendientes con su número y requisito,
   - detén el archivado y sugiere completarlas con `sdd-apply`.
   - Por qué: una spec archivada con tareas pendientes afirma que algo está hecho cuando no lo está.
5. **Revisa los escenarios de todos los requisitos** de `spec.md` (`R1`, `R2`, ...).
6. **Busca evidencia de cumplimiento de cada escenario**, por este orden de preferencia:
   - un test que lo prueba (localízalo en `tests/` y ejecuta las comprobaciones: `pnpm typecheck` y `pnpm test`, y lint si existe),
   - un resultado técnico reproducible (por ejemplo, la salida de una orden de `pnpm cuentas` con `CUENTAS_DIR` en una carpeta temporal),
   - evidencia documentada (el informe del apply o una nota explícita del usuario).

   Si las comprobaciones fallan, detente y muestra el error: no se archiva con tests en rojo.
   - Por qué: `[x]` dice que la tarea está hecha; la evidencia dice que el requisito se cumple. Son cosas distintas.
7. **Muestra un resumen de evidencias**: una tabla con cada requisito, su escenario, la evidencia encontrada (test, resultado o documento) y las limitaciones (escenarios sin evidencia, comprobaciones que no se pudieron ejecutar).
8. **Pide confirmación explícita** de que el usuario realizó y aprobó la validación funcional final de la feature. Pregúntalo de forma directa, por ejemplo: "¿Confirmas que has hecho la validación funcional final de <feature> y que la apruebas?".
   **CHECKPOINT: detente y espera la respuesta.**
9. **No archives sin esa confirmación.** Una respuesta ambigua ("supongo", "creo que sí") o la ausencia de respuesta no cuentan: vuelve a preguntar. Si el usuario dice que no la ha hecho o que no la aprueba, detén el archivado y deja la spec donde está.
   - Por qué: las comprobaciones técnicas no garantizan que la feature haga lo que el usuario esperaba.
10. **Añade la cabecera de cierre** al principio de `spec.md`, antes del título, sin tocar el resto del contenido:

    ```markdown
    > **Fecha de cierre:** AAAA-MM-DD
    > **Estado final:** Completada
    > **Validación funcional:** Confirmada por el usuario el AAAA-MM-DD
    ```

    Usa la fecha actual. Si hubo limitaciones aceptadas por el usuario, añade una línea `> **Limitaciones:** ...`.
11. **Mueve la carpeta** `specs/<feature>/` a `specs/_archive/<feature>/`. Crea `specs/_archive/` si no existe. Si el repositorio usa git, usa `git mv` para conservar el historial.
12. **Comprueba el resultado**: `specs/<feature>/` ya no existe y `specs/_archive/<feature>/` contiene exactamente `spec.md`, `design.md` y `tasks.md`, con la cabecera en `spec.md`. Si algo no cuadra, detente y explícalo.
13. **Muestra un resumen final**: feature archivada, ruta nueva, fecha de cierre, estado, número de requisitos y tareas, evidencias principales y limitaciones registradas.

## Errores comunes

- **Archivar una spec con tareas pendientes `[ ]`.** Motivo: el archivo histórico mentiría sobre lo que se hizo.
- **Archivar sin la confirmación explícita de la validación funcional final**, o dar por buena una respuesta ambigua. Motivo: es la única prueba de que la feature sirve al usuario.
- **Confiar solo en las marcas `[x]`** sin buscar evidencia de cada escenario ni ejecutar los tests. Motivo: una tarea marcada puede no cubrir el requisito completo.
- **Modificar código, tests, `design.md` o `tasks.md` durante el archivado** para "dejarlo bonito". Motivo: el archivado registra lo que se validó; cambiarlo ahora invalida esa validación.
- **Copiar en lugar de mover**, dejando la carpeta original en `specs/`. Motivo: la feature parecería seguir en curso.
- **Sobrescribir un archivado existente** con el mismo nombre. Motivo: se pierde el historial de una feature anterior.
