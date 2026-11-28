---
name: sdd-apply
description: Implementa en una sola ejecución todas las tareas pendientes de una spec existente en specs/<feature>/, siguiendo spec.md, design.md y tasks.md, ejecutando las comprobaciones técnicas del repositorio y marcando como [x] solo las tareas verificadas. Antes de tocar código resume la spec y espera confirmación; al terminar muestra diff y resultados y pide la validación funcional final. Úsala con frases como "Implementa la feature X", "Aplica la spec de...", "Implementa todas las tareas de..." o "Ejecuta sdd-apply para...".
---

# sdd-apply: implementar una spec

Esta skill es el segundo paso del flujo SDD manual (`sdd-propose` → `sdd-apply` → `sdd-archive`). Convierte una spec aprobada en código, sin añadir ni quitar nada de lo que dice.

Por qué: la spec es la fuente de verdad. El código no puede desviarse de ella en silencio; si hace falta cambiarla, se propone una enmienda y el usuario decide.

## Cuándo usarla

Frases habituales del usuario:

- "Implementa la feature registrar-pagos."
- "Aplica la spec de la liquidación."
- "Implementa todas las tareas de borrar gastos."
- "Ejecuta sdd-apply para saldos."

Si la spec no existe, usa `sdd-propose`. Si ya está implementada y validada, usa `sdd-archive`.

## Archivos

| Acción | Archivos |
| --- | --- |
| Leer completos | `specs/<feature>/spec.md`, `specs/<feature>/design.md`, `specs/<feature>/tasks.md` |
| Leer como contexto | `AGENTS.md`, `CONTEXT.md`, `docs/domain-model.md`, `ARCHITECTURE.md`, `package.json` y el código y los tests de `src/` y `tests/` que toque la feature |
| Modificar | Los archivos de código y tests que indiquen `design.md` y `tasks.md`; las casillas de `specs/<feature>/tasks.md` |
| No modificar sin enmienda aprobada | `spec.md`, `design.md`, y cualquier archivo que la spec no justifique |

## Procedimiento

### Fase 1: comprobar la spec

1. **Localiza `specs/<feature>/`.** Normaliza el nombre que da el usuario a kebab-case y búscalo en `specs/`. Si hay varias carpetas parecidas o ninguna, lista las que existen y pregunta cuál es. No busques en `specs/_archive/`: una spec archivada ya está cerrada.

2. **Comprueba que existan `spec.md`, `design.md` y `tasks.md`.**

3. **Si falta alguno, detente.** Di qué archivo falta y sugiere usar `sdd-propose` para completar la spec. No implementes nada.
   - Por qué: implementar con una spec incompleta obliga a inventar lo que falta.

4. **Lee completos los tres archivos**, de principio a fin, sin resumirlos a partir de fragmentos.

5. **Valida los requisitos.** Cada `R<n>` de `spec.md` debe usar `DEBE`, `PUEDE` o `NO DEBE` y tener al menos un `**Escenario:**` con `DADO`, `CUANDO` y `ENTONCES` y un resultado observable. Si alguno no lo cumple, **CHECKPOINT: detente**, lista los requisitos afectados y pide al usuario que los reformule (puedes proponer una redacción). No sigas hasta que estén corregidos.
   - Por qué: sin escenario no hay forma de saber cuándo el requisito está cumplido.

6. **Valida las tareas.** Cada tarea de `tasks.md` debe estar numerada y referenciar al menos un requisito existente, por ejemplo `(R2)`. Comprueba también que cada requisito aparezca en alguna tarea. Si hay tareas sin requisito, requisitos sin tarea o referencias a requisitos que no existen, **CHECKPOINT: detente** y propón la corrección concreta de `tasks.md`.

7. **Revisa las reglas y patrones reales del repositorio.** Lee los archivos de contexto de la tabla y el código que vas a tocar. Identifica:
   - Las capas y la dirección de dependencias (`ARCHITECTURE.md`).
   - Las convenciones de `AGENTS.md` (importes en céntimos enteros, TypeScript estricto, sin dependencias de ejecución, dominio en funciones puras, CLI probada con `ejecutar`, tests con `CUENTAS_DIR` en una carpeta temporal, todo en español).
   - Las comprobaciones técnicas disponibles: la sección "Verificación" de `AGENTS.md` y los scripts de `package.json` (en este repositorio, `pnpm typecheck` y `pnpm test`). No supongas comprobaciones que no existen, como un lint sin script.
   - Cualquier conflicto entre la spec y el código actual (ver paso 12).

8. **Resume tu comprensión de la spec** al usuario:
   - **Objetivo** de la feature, en una o dos frases.
   - **Requisitos**: cada `R<n>` con su palabra (DEBE/PUEDE/NO DEBE) y un resumen.
   - **Decisiones técnicas** de `design.md` que vas a seguir.
   - **Tareas pendientes** (`[ ]`), en orden, con sus requisitos. Indica también las que ya estén en `[x]`.
   - **Comprobaciones previstas**: qué comandos vas a ejecutar y cuándo.
   - Dudas o posibles conflictos detectados en el paso 7.

9. **CHECKPOINT: espera la confirmación explícita del usuario antes de modificar código.** Vale un "sí", "adelante" o "confirmo". Un silencio, una pregunta o un comentario no son confirmación. Si el usuario corrige algo, ajusta el resumen y vuelve a pedir confirmación.
   - Por qué: es la última ocasión barata de detectar que el agente ha entendido mal la spec.

### Fase 2: implementar

10. **Implementa todas las tareas pendientes en una sola ejecución**, en el orden de `tasks.md`. Para cada tarea:
    1. Haz solo el cambio que pide la tarea, siguiendo `design.md` y los patrones del repositorio.
    2. Ejecuta las comprobaciones técnicas que apliquen (por ejemplo `pnpm typecheck`, y `pnpm test` cuando la tarea añada o cambie comportamiento o tests).
    3. Si pasan, marca la tarea como `[x]` en `tasks.md` (paso 14). Si fallan, corrige el código y vuelve a comprobar.
    4. Pasa a la siguiente tarea **sin pedir validación al usuario**.

    Si una tarea no puede completarse (falla de forma persistente o depende de algo que no existe), déjala en `[ ]` y no empieces las tareas que dependen de ella. Sigue con las que sean independientes.
    - Por qué: el orden de `tasks.md` refleja dependencias; saltárselo produce código que compila por casualidad o no compila. Pedir validación por tarea rompe el flujo: la validación funcional se hace al final, sobre la feature completa.

11. **No inventes requisitos, decisiones técnicas ni trabajo adicional.** Nada de refactors no pedidos, librerías nuevas, opciones extra de la CLI o "mejoras" fuera de las tareas. Si `design.md` no decide algo necesario, es un conflicto (paso 12), no una oportunidad para elegir tú.

12. **Si aparece un conflicto entre la spec y la realidad del código** (un requisito imposible con la arquitectura actual, una decisión de `design.md` que choca con `ARCHITECTURE.md`, una tarea que exige cambiar el alcance, una decisión que falta):
    1. **Detén la implementación** en ese punto. No apliques un arreglo "provisional".
    2. **Explica el conflicto**: qué dice la spec, qué hay en el código y por qué no encajan, citando archivos y líneas.
    3. **Propón una enmienda concreta**: el texto exacto que cambiarías en `spec.md`, `design.md` o `tasks.md`.
    4. **CHECKPOINT: espera la aprobación del usuario.** Cuando la apruebe, edita la spec con la enmienda y continúa desde la tarea en la que te detuviste. Si la rechaza, sigue sus instrucciones.
    - Por qué: si el código se desvía sin que la spec cambie, la spec deja de ser la fuente de verdad y el archivado certificaría algo falso.

13. **Ejecuta todas las comprobaciones técnicas disponibles al final**, aunque ya las hayas ejecutado por tarea: en este repositorio, `pnpm typecheck` y `pnpm test`. Guarda la salida relevante (número de tests, fallos, errores) para el informe.

14. **Marca como `[x]` solo las tareas implementadas que han superado sus comprobaciones.** Cambia únicamente la casilla: no reescribas el texto ni el número de la tarea.

15. **No marques como completadas las tareas fallidas, incompletas o no verificables.** Si una tarea no se puede comprobar con ninguna herramienta disponible, déjala en `[ ]` y explícalo en las limitaciones.
    - Por qué: `[x]` significa "implementada y comprobada técnicamente". No significa "validada por el usuario"; eso llega después.

### Fase 3: informar

16. **Muestra al usuario un informe completo**:
    - **Resumen de la implementación**: qué se ha hecho, por requisito.
    - **Tareas completadas y pendientes**: lista de `[x]` y de `[ ]`, con el motivo de cada pendiente.
    - **Diff de los cambios**: la salida de `git diff` (y `git status` para los archivos nuevos, mostrando su contenido).
    - **Tests y comprobaciones ejecutadas**: los comandos exactos.
    - **Resultados obtenidos**: aprobados, fallidos y errores, sin maquillar.
    - **Limitaciones o validaciones no ejecutadas**: lo que no se ha podido comprobar, escenarios sin test automático, enmiendas aplicadas.

17. **CHECKPOINT: solicita la validación funcional final.** Pide al usuario que pruebe la feature completa contra los escenarios de `spec.md`. Dale los comandos concretos para hacerlo a mano usando una carpeta temporal, por ejemplo `CUENTAS_DIR=$(mktemp -d) pnpm cuentas ayuda`, nunca la `.cuentas/` del repo. Recuérdale que, cuando la apruebe, el siguiente paso es `sdd-archive`.

## Errores comunes

- **Implementar con una spec incompleta.** Si falta `spec.md`, `design.md` o `tasks.md`, la respuesta correcta es detenerse y sugerir `sdd-propose`, no rellenar el hueco.
- **Empezar a escribir código antes de la confirmación del paso 9.** El resumen inicial existe para que el usuario corrija malentendidos antes de que cuesten código.
- **Inventar decisiones técnicas que no están en `design.md`.** Elegir una librería, un formato de fichero o una estructura nueva "porque parece mejor" es desviarse de la spec.
- **Desviarse de la spec sin proponer una enmienda.** Cambiar el comportamiento en el código y dejar la spec igual hace que la spec mienta.
- **Ignorar el orden o las dependencias de `tasks.md`.** Implementar la tarea 4 antes que la 2 de la que depende, o seguir con dependientes de una tarea fallida.
- **Marcar tareas como `[x]` sin ejecutar las comprobaciones**, o marcarlas aunque los tests fallen.
- **Pedir al usuario que valide cada tarea por separado.** El apply implementa todas las tareas de una vez; la validación funcional es una sola, al final.
- **Aceptar requisitos sin escenarios verificables** y "interpretar" lo que querían decir.
- **Ocultar fallos o limitaciones** en el informe final, o presentar `[x]` como si fuera la validación del usuario.
