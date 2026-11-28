---
name: sdd-archive
description: Verifica que una spec de specs/<feature>/ está terminada (todas las tareas en [x], evidencia de cumplimiento de cada escenario y validación funcional final confirmada por el usuario), añade una cabecera de cierre a spec.md y mueve la carpeta a specs/_archive/<feature>/. Úsala con frases como "Archiva la spec de...", "Cierra la feature X", "Consolida la spec terminada de..." o "Ejecuta sdd-archive para...".
---

# sdd-archive: verificar y archivar una spec

Esta skill es el último paso del flujo SDD manual (`sdd-propose` → `sdd-apply` → `sdd-archive`). Solo archiva una spec cuando hay pruebas de que está cumplida y el usuario ha confirmado su validación funcional.

Por qué: una spec archivada dice "esto está hecho y aprobado". Si se archiva sin comprobarlo, el histórico de `specs/_archive/` deja de ser fiable.

## Cuándo usarla

Frases habituales del usuario:

- "Archiva la spec de registrar-pagos."
- "Cierra la feature liquidación."
- "Consolida la spec terminada de borrar gastos."
- "Ejecuta sdd-archive para saldos."

Si quedan tareas por implementar, usa `sdd-apply`. Si la spec no existe, usa `sdd-propose`.

## Archivos

| Acción | Archivos |
| --- | --- |
| Leer | `specs/<feature>/spec.md`, `specs/<feature>/design.md`, `specs/<feature>/tasks.md`; los tests de `tests/` y el código de `src/` que cubren la feature |
| Modificar | `specs/<feature>/spec.md` (solo para añadir la cabecera de cierre) |
| Mover | `specs/<feature>/` → `specs/_archive/<feature>/` |
| No tocar | Código, tests y cualquier otro archivo del repositorio |

## Procedimiento

1. **Localiza `specs/<feature>/`.** Normaliza el nombre a kebab-case y búscalo en `specs/`. Si no existe, lista las carpetas disponibles y pregunta. Si ya existe `specs/_archive/<feature>/`, **detente** e informa: la spec ya se archivó o hay un conflicto de nombres. No sobrescribas nada.

2. **Comprueba que existan `spec.md`, `design.md` y `tasks.md`.** Si falta alguno, **detente** e informa de cuál falta. Una spec incompleta no se archiva.

3. **Revisa todas las tareas de `tasks.md`.** Cuenta las marcadas `[x]` y las marcadas `[ ]`.

4. **Si alguna tarea sigue en `[ ]`:**
   - Lista las tareas pendientes con su número, texto y requisitos.
   - **Detén el archivado** y sugiere terminarlas con `sdd-apply`.
   - No marques tareas como `[x]` tú mismo para poder archivar.
   - Por qué: archivar con tareas pendientes declara terminada una feature que no lo está.

5. **Revisa los escenarios de todos los requisitos** de `spec.md`. Haz una lista `R<n>` → escenarios.

6. **Busca evidencia de cumplimiento de cada escenario**:
   - **Tests**: localiza en `tests/` el test que cubre cada escenario y ejecuta las comprobaciones del repositorio (`pnpm typecheck` y `pnpm test`, según `AGENTS.md`). Anota el resultado.
   - **Resultados técnicos**: salidas de comandos que demuestren el comportamiento, ejecutados con `CUENTAS_DIR` en una carpeta temporal, nunca la `.cuentas/` del repo.
   - **Evidencia documentada**: notas del informe de `sdd-apply` o de la validación del usuario que cubran escenarios sin test automático.

   Clasifica cada escenario como **cubierto por test**, **cubierto por otra evidencia** o **sin evidencia**. Si las comprobaciones fallan, **detente**: una feature con tests en rojo no se archiva.
   - Por qué: `[x]` solo dice que la tarea se implementó; la evidencia demuestra que el escenario se cumple.

7. **Muestra un resumen** al usuario:
   - Tareas: total y todas en `[x]`.
   - Tabla de requisitos y escenarios con su evidencia.
   - Resultado de las comprobaciones ejecutadas (comandos y números).
   - Limitaciones: escenarios sin evidencia, comprobaciones que no se pudieron ejecutar.

   Si hay escenarios **sin evidencia**, dilo claramente y pregunta al usuario si quiere completarla antes de archivar.

8. **CHECKPOINT: solicita confirmación explícita** de que el usuario realizó la validación funcional final y la aprobó. Pregunta de forma directa, por ejemplo: "¿Confirmas que has probado la feature completa y que la apruebas?". Pide también, si quiere añadirla, una nota breve sobre la validación.

9. **No archives sin esa confirmación.** Una respuesta ambigua ("supongo", "creo que sí", "luego lo miro") o la mera ausencia de quejas no vale: vuelve a preguntar. Si el usuario dice que no la ha hecho o que no la aprueba, detén el archivado e indica que los cambios deben resolverse con `sdd-apply` (o con una enmienda si cambia el alcance).
   - Por qué: los tests comprueban lo que alguien pensó en probar; la validación funcional comprueba que la feature resuelve el problema del `## Por qué`.

10. **Añade al principio de `spec.md` una cabecera de cierre**, antes del título, sin cambiar el resto del archivo:

    ```markdown
    > **Fecha de cierre:** AAAA-MM-DD
    > **Estado final:** Completada y archivada
    > **Validación funcional:** Confirmada por el usuario el AAAA-MM-DD. <Nota del usuario, si la dio.>
    > **Evidencia:** <Resumen: comandos ejecutados y resultado, p. ej. "pnpm typecheck OK; pnpm test: 42 tests aprobados">
    ```

    Usa la fecha actual real. No modifiques requisitos, escenarios, `design.md` ni `tasks.md`.

11. **Mueve la carpeta** `specs/<feature>/` a `specs/_archive/<feature>/`. Crea `specs/_archive/` si no existe. Usa `git mv specs/<feature> specs/_archive/<feature>` si los archivos están bajo control de versiones; si no, `mv`.
    - Por qué: mover (y no copiar) evita que queden dos versiones de la misma spec.

12. **Comprueba el resultado:**
    - `specs/<feature>/` ya no existe.
    - `specs/_archive/<feature>/` contiene exactamente `spec.md`, `design.md` y `tasks.md`.
    - `spec.md` archivado empieza por la cabecera de cierre.

    Si algo falla, informa del problema y no lo des por archivado.

13. **Muestra un resumen final del archivado**: ruta nueva, fecha de cierre, estado final, evidencia registrada y limitaciones que quedaron documentadas.

## Errores comunes

- **Archivar una spec con tareas pendientes en `[ ]`**, o marcarlas como `[x]` durante el archivado para poder cerrarla.
- **Archivar sin la confirmación explícita de la validación funcional final**, o dar por buena una respuesta ambigua.
- **Confundir `[x]` con evidencia.** Que todas las tareas estén marcadas no prueba que cada escenario se cumpla: hay que buscar el test o la evidencia y ejecutar las comprobaciones.
- **Archivar con tests en rojo** o sin haber ejecutado `pnpm typecheck` y `pnpm test`.
- **Reescribir la spec al archivar** para que encaje con lo implementado. Solo se añade la cabecera; los cambios de alcance se hacen con una enmienda durante `sdd-apply`.
- **Copiar en lugar de mover**, dejando la spec en `specs/<feature>/` y en `specs/_archive/<feature>/` a la vez, o perder alguno de los tres archivos en el movimiento.
- **Tocar código o tests durante el archivado.** Si falta algo por arreglar, se vuelve a `sdd-apply`.
