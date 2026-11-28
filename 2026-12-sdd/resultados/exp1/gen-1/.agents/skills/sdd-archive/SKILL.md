---
name: sdd-archive
description: Verifica que una spec de specs/<feature>/ está terminada (todas las tareas en [x], evidencia de cada escenario y validación funcional confirmada por el usuario), le añade una cabecera de cierre y la mueve a specs/_archive/<feature>/. Úsala cuando el usuario quiera cerrar, archivar o consolidar una feature terminada, con frases como "Archiva la spec de...", "Cierra la feature X", "Consolida la spec terminada de..." o "Ejecuta sdd-archive para...".
---

# sdd-archive: verificar y archivar una spec

Esta skill es el último paso del flujo SDD manual del repositorio:

1. `sdd-propose` → escribe la spec.
2. `sdd-apply` → implementa todas sus tareas.
3. **`sdd-archive`** → verifica y archiva la spec terminada (esta skill).

Archivar significa declarar: "esta feature está implementada, comprobada y validada por el usuario". Por eso esta skill **verifica antes de mover** y no archiva nada con dudas.

## Cuándo usarla

Frases habituales del usuario:

- "Archiva la spec de pagos entre miembros."
- "Cierra la feature liquidación."
- "Consolida la spec terminada de borrar gastos."
- "Ejecuta sdd-archive para saldos."

Si quedan tareas por implementar, usa `sdd-apply`. Si no existe la spec, no hay nada que archivar.

## Archivos implicados

| Acción | Archivos |
|---|---|
| Leer | `specs/<feature>/spec.md`, `design.md` y `tasks.md`; los tests de `tests/` y el código de `src/` relacionados; `package.json` |
| Modificar | `specs/<feature>/spec.md` (solo la cabecera de cierre al principio) |
| Mover | `specs/<feature>/` → `specs/_archive/<feature>/` |
| No tocar | `src/`, `tests/`, `design.md`, `tasks.md` y cualquier otro archivo |

## Procedimiento

1. **Localiza `specs/<feature>/`.**
   - Normaliza el nombre a kebab-case y busca la carpeta.
   - Si no existe, **detente** e informa. Si ya existe `specs/_archive/<feature>/`, **detente**: la feature ya está archivada y moverla sobrescribiría el archivo anterior.

2. **Comprueba que existan `spec.md`, `design.md` y `tasks.md`.** Si falta alguno, **detente** e informa de cuál falta.
   - Motivo: el archivo debe conservar el QUÉ, el CÓMO y la checklist; uno incompleto no sirve como registro.

3. **Revisa todas las tareas de `tasks.md`**, una por una.

4. **Si alguna tarea sigue marcada como `- [ ]`:**
   - Lista las tareas pendientes con su número y su requisito.
   - **Detén el archivado** y sugiere terminar con `sdd-apply`.
   - No marques tú las tareas como `[x]` para poder archivar.
   - Motivo: una spec con tareas pendientes no está terminada, y archivarla esconde trabajo sin hacer.

5. **Revisa los escenarios de todos los requisitos** de `spec.md` (`R1`, `R2`…, cada `**Escenario:**`).

6. **Busca evidencia de cumplimiento de cada escenario.**
   - **Tests**: localiza en `tests/` el test que cubre cada escenario (nombre del archivo y del caso).
   - **Resultados técnicos**: ejecuta `pnpm typecheck` y `pnpm test` y anota el resultado. Si fallan, **detén el archivado** y muestra los fallos.
   - **Evidencia documentada**: si un escenario no tiene test automático, busca evidencia escrita (p. ej. el resultado de una prueba a mano que el usuario haya compartido en la conversación).
   - Si un escenario no tiene ninguna evidencia, márcalo como "sin evidencia". No lo des por cumplido.
   - Motivo: `[x]` en `tasks.md` dice que el trabajo se hizo; la evidencia dice que cumple lo que la spec prometía.

7. **Muestra un resumen de las evidencias:**
   - Una tabla con cada requisito, su escenario y la evidencia (test, comprobación o documento), o "sin evidencia".
   - El resultado de `pnpm typecheck` y `pnpm test`.
   - Las limitaciones: escenarios sin evidencia, comprobaciones que no se pudieron ejecutar.
   - Si hay escenarios sin evidencia, pregunta al usuario si quiere completarla antes de seguir.

8. **CHECKPOINT: pide confirmación explícita de la validación funcional final.**
   - Pregunta: "¿Has realizado la validación funcional final de la feature y la apruebas?".
   - Solo vale un "sí" explícito del usuario sobre la validación funcional. Que los tests pasen o que las tareas estén en `[x]` **no** es esa confirmación.

9. **No archives la spec sin esa confirmación.** Si el usuario dice que no, que aún no la ha hecho, o no responde con claridad, detente aquí sin tocar nada.
   - Motivo: solo el usuario puede decir si la feature hace lo que necesitaba; las comprobaciones técnicas no lo garantizan.

10. **Tras la confirmación, añade al principio de `spec.md` esta cabecera**, antes del título y sin cambiar nada más del archivo:

    ```markdown
    > **Spec archivada**
    > - Fecha de cierre: AAAA-MM-DD
    > - Estado final: Completada. <N> de <N> tareas en [x]. Evidencia: <resumen breve, p. ej. "pnpm typecheck y pnpm test sin errores, todos los escenarios con test">.
    > - Validación funcional: confirmada por el usuario el AAAA-MM-DD.

    ```

    - Usa la fecha de hoy en formato `AAAA-MM-DD`.
    - Si se aceptó alguna limitación en el paso 7, añádela en el estado final.

11. **Mueve la carpeta** `specs/<feature>/` a `specs/_archive/<feature>/`.
    - Crea `specs/_archive/` si no existe.
    - Usa `git mv specs/<feature> specs/_archive/<feature>` si los archivos están versionados (conserva el historial); si no, `mv`.

12. **Comprueba el resultado:**
    - `specs/<feature>/` ya no existe.
    - `specs/_archive/<feature>/` contiene `spec.md`, `design.md` y `tasks.md`.
    - `specs/_archive/<feature>/spec.md` empieza con la cabecera de cierre.
    - Si algo falla, informa al usuario y no lo des por archivado.

13. **Muestra un resumen final del archivado:**
    - Ruta de origen y de destino.
    - Archivos conservados.
    - Cabecera añadida.
    - Evidencias y limitaciones registradas.
    - No hagas commit salvo que el usuario lo pida.

## Errores comunes

- **Archivar con tareas pendientes** (`- [ ]`), o marcarlas como `[x]` para poder archivar.
- **Archivar sin la confirmación de la validación funcional final**, o tomar "los tests pasan" como esa confirmación.
- **Dar por cumplidos escenarios sin evidencia** solo porque su tarea está en `[x]`.
- **Archivar con `pnpm test` o `pnpm typecheck` fallando.**
- **Modificar el contenido de la spec al archivarla**: reescribir requisitos o tareas para que "cuadren" con lo implementado. Solo se añade la cabecera.
- **Copiar en lugar de mover**, dejando la carpeta original en `specs/` y dos versiones de la misma spec.
- **Sobrescribir una spec ya archivada** con el mismo nombre en `specs/_archive/`.
- **No comprobar el resultado del movimiento**: perder `design.md` o `tasks.md` por el camino.
