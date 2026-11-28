---
name: sdd-apply
description: Implementa en una sola ejecución todas las tareas pendientes de una spec de specs/<feature>/, siguiendo spec.md, design.md y tasks.md, ejecutando las comprobaciones técnicas y pidiendo al final la validación funcional del usuario. Úsala cuando el usuario quiera implementar o aplicar una spec ya propuesta, con frases como "Implementa la feature X", "Aplica la spec de...", "Implementa todas las tareas de..." o "Ejecuta sdd-apply para...".
---

# sdd-apply: implementar una spec

Esta skill es el segundo paso del flujo SDD manual del repositorio:

1. `sdd-propose` → escribe la spec.
2. **`sdd-apply`** → implementa todas sus tareas (esta skill).
3. `sdd-archive` → verifica y archiva la spec terminada.

Idea clave: **la spec es la fuente de verdad.** El código hace lo que dice la spec, ni más ni menos. Si la realidad obliga a cambiar algo, primero se cambia la spec (con aprobación del usuario) y después el código.

## Cuándo usarla

Frases habituales del usuario:

- "Implementa la feature pagos-entre-miembros."
- "Aplica la spec de la liquidación."
- "Implementa todas las tareas de borrar gastos."
- "Ejecuta sdd-apply para saldos."

Si todavía no hay spec, usa `sdd-propose`. Si la feature ya está implementada y validada, usa `sdd-archive`.

## Archivos implicados

| Acción | Archivos |
|---|---|
| Leer | `specs/<feature>/spec.md`, `design.md` y `tasks.md`; `AGENTS.md`, `CONTEXT.md`, `docs/domain-model.md`, `ARCHITECTURE.md`, `package.json` y el código y los tests relacionados |
| Modificar | Los archivos de `src/` y `tests/` que indiquen `design.md` y `tasks.md`; las casillas de `specs/<feature>/tasks.md` |
| Modificar solo con enmienda aprobada | `specs/<feature>/spec.md` y `specs/<feature>/design.md` |
| No tocar | Cualquier otro archivo que la spec no justifique, la `.cuentas/` del repo y `specs/_archive/` |

## Procedimiento

1. **Localiza `specs/<feature>/`.**
   - Normaliza el nombre que da el usuario a kebab-case y busca la carpeta.
   - Si hay varias candidatas o ninguna coincide claramente, pregunta al usuario cuál es.
   - Si solo existe en `specs/_archive/`, **detente**: esa feature ya está cerrada; pregunta si quiere una spec nueva con `sdd-propose`.

2. **Comprueba que existan `spec.md`, `design.md` y `tasks.md`.**

3. **Si falta alguno, detente** y sugiere completar la spec con `sdd-propose`. No implementes nada.
   - Motivo: sin el QUÉ, el CÓMO y la checklist, cualquier implementación es una suposición.

4. **Lee completos los tres archivos**, de principio a fin, sin quedarte en los títulos.

5. **Valida que cada requisito tenga al menos un escenario verificable.**
   - Cada `R<n>` usa `DEBE`, `PUEDE` o `NO DEBE` y tiene al menos un `**Escenario:**` con `DADO`, `CUANDO` y `ENTONCES` y un resultado comprobable.
   - Si alguno no lo cumple, **detente**: indica qué requisito falla y pide al usuario que lo reformule (o que use `sdd-propose` para corregir la spec). No implementes nada.
   - Motivo: si un requisito no se puede verificar, no hay forma honesta de marcar su tarea como hecha.

6. **Comprueba que cada tarea esté vinculada a uno o varios requisitos** (`(R1)`, `(R1, R2)`) que existan en `spec.md`.
   - Si una tarea no tiene requisito, referencia uno inexistente, o un requisito no tiene ninguna tarea, **detente** y propón la corrección de `tasks.md` al usuario.

7. **Revisa las reglas y patrones reales del repositorio.**
   - Lee `AGENTS.md`, `CONTEXT.md`, `docs/domain-model.md` y `ARCHITECTURE.md`.
   - Lee el código y los tests que vas a tocar y otro ejemplo parecido ya existente (p. ej. otra orden de `src/ordenes/` y su test).
   - Mira `package.json` para saber qué comprobaciones existen. En este repo: `pnpm typecheck` y `pnpm test` (no hay lint configurado).
   - Motivo: el diseño se escribió antes de tocar el código; aquí detectas pronto los conflictos con la realidad.

8. **Resume tu comprensión de la spec** en un solo mensaje:
   - **Objetivo** de la feature (de `## Por qué`).
   - **Requisitos**: cada `R<n>` en una línea.
   - **Decisiones técnicas** de `design.md` que vas a seguir.
   - **Tareas pendientes** (`- [ ]`), en su orden.
   - **Comprobaciones previstas**: comandos exactos que ejecutarás.
   - **Dudas o conflictos** detectados en los pasos 5–7, si los hay.

9. **CHECKPOINT: espera la confirmación explícita del usuario antes de modificar código.**
   - Pregunta: "¿Confirmas que este es el alcance y empiezo a implementar?".
   - Solo cuenta como confirmación un "sí", "adelante", "confirmo" o similar. El silencio, una pregunta o un "vale, pero…" con cambios no son confirmación.
   - Motivo: si has entendido mal la spec, es mucho más barato corregirlo ahora que después de escribir el código.

10. **Implementa todas las tareas pendientes en una sola ejecución**, en el orden de `tasks.md`.
    - No te detengas entre tareas para pedir validación: la validación funcional se hace al final (paso 17).
    - Salta las tareas que ya estén marcadas `[x]`, pero comprueba que su código existe; si no existe, trátalo como un conflicto (paso 12).
    - Sigue las convenciones del repo: céntimos enteros, TypeScript estricto, sin dependencias de ejecución, reglas de dominio en funciones puras, CLI probada a través de `ejecutar`, `CUENTAS_DIR` temporal en tests, todo en español.

11. **No inventes requisitos, decisiones técnicas ni trabajo adicional.**
    - Nada de refactors, órdenes extra, opciones nuevas o librerías que no estén en la spec o en `design.md`.
    - Si ves una mejora útil fuera de alcance, apúntala en las limitaciones del paso 16; no la implementes.
    - Motivo: el trabajo extra no está revisado ni tiene escenarios, así que nadie puede verificar que es correcto.

12. **Si aparece un conflicto entre la spec y la realidad del código:**
    1. **Detén la implementación** en ese punto (no sigas con las tareas siguientes).
    2. **Explica el conflicto**: qué dice la spec, qué hay en el código y por qué no encajan.
    3. **Propón una enmienda concreta**: el texto exacto que cambiaría en `spec.md`, `design.md` y/o `tasks.md`.
    4. **CHECKPOINT: espera la aprobación del usuario** antes de continuar.
    5. Si la aprueba, aplica la enmienda en los archivos de la spec y retoma desde la tarea afectada. Si la rechaza, sigue la alternativa que indique.
    - Son conflictos, por ejemplo: una función que el diseño da por existente y no existe, una decisión de `design.md` que rompe una regla de `ARCHITECTURE.md`, un requisito que contradice otro o una regla de `docs/domain-model.md`.
    - Motivo: desviarse en silencio hace que la spec deje de describir el sistema real.

13. **Ejecuta las comprobaciones técnicas disponibles.**
    - Ejecuta `pnpm typecheck` y `pnpm test` (y cualquier otra que indique `design.md` o `package.json`) al terminar cada tarea o grupo pequeño de tareas relacionadas, y otra vez al final.
    - Si una comprobación falla por tu cambio, corrígelo dentro del alcance de la spec y repítela.
    - Si falla por algo ajeno a la feature (ya fallaba antes), no lo arregles por tu cuenta: anótalo como limitación.
    - Para pruebas a mano de la CLI, usa una carpeta temporal en `CUENTAS_DIR`, nunca la `.cuentas/` del repo.

14. **Marca como `[x]` en `tasks.md` solo las tareas implementadas que hayan superado sus comprobaciones.**
    - Cambia únicamente `- [ ]` por `- [x]`; no reescribas el texto de la tarea.

15. **No marques como completadas las tareas fallidas, incompletas o no verificables.**
    - Déjalas en `- [ ]` y explica por qué en el paso 16.
    - Motivo: `[x]` significa "hecho y comprobado"; usarlo para "casi hecho" hace que `sdd-archive` archive trabajo roto.

16. **Muestra al usuario el resultado completo:**
    - **Resumen de la implementación**: qué se hizo, archivo por archivo.
    - **Tareas completadas y pendientes**, con el motivo de cada pendiente.
    - **Diff de los cambios** (`git diff` y los archivos nuevos con `git status`).
    - **Tests y comprobaciones ejecutadas**, con el comando exacto.
    - **Resultados obtenidos**: número de tests, fallos y errores de compilación, si los hay.
    - **Limitaciones o validaciones no ejecutadas**: qué escenarios no tienen test automático, comprobaciones que no se pudieron ejecutar, mejoras detectadas fuera de alcance.

17. **CHECKPOINT: solicita al usuario la validación funcional final de la feature.**
    - Propón cómo validarla: los escenarios de `spec.md` traducidos a comandos concretos (p. ej. `CUENTAS_DIR=$(mktemp -d) pnpm cuentas ...`).
    - Recuerda que las casillas `[x]` indican comprobaciones técnicas superadas, **no** que el usuario haya validado la feature.
    - Indica que, cuando la valide, el siguiente paso es `sdd-archive`.
    - No hagas commits ni archives la spec en esta skill.

## Errores comunes

- **Implementar con una spec incompleta**: falta `design.md` o `tasks.md`, o hay requisitos sin escenario. Detente y manda a `sdd-propose`.
- **Empezar a programar antes de la confirmación del paso 9.** Resumir y seguir en el mismo mensaje no es esperar.
- **Inventar decisiones técnicas** que no aparecen en `design.md`: otra estructura de datos, otra capa, una librería "que va mejor".
- **Desviarse de la spec sin proponer una enmienda**: cambiar un mensaje, un nombre de opción o un comportamiento porque "así queda mejor".
- **Ignorar el orden de `tasks.md`**: hacer primero la orden de la CLI y después la función de dominio de la que depende.
- **Marcar `[x]` sin ejecutar `pnpm typecheck` y `pnpm test`**, o marcar tareas cuyos tests fallan.
- **Pedir al usuario que valide cada tarea por separado.** El apply es una sola ejecución; la validación funcional es una sola, al final.
- **Hacer trabajo extra**: refactors, tests de cosas que no están en la spec u órdenes no pedidas.
- **Ocultar fallos o limitaciones** en el resumen final, o presentar el resultado sin el diff.
- **Probar la CLI con la `.cuentas/` del repo** en lugar de una carpeta temporal en `CUENTAS_DIR`.
