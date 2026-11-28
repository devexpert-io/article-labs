---
name: sdd-apply
description: Implementa en una sola ejecución todas las tareas pendientes de specs/<feature>/tasks.md siguiendo spec.md y design.md, ejecuta las comprobaciones técnicas, marca las tareas superadas y pide la validación funcional final. Úsala cuando el usuario pida implementar o aplicar una spec ya propuesta, por ejemplo "Implementa la feature X", "Aplica la spec de...", "Implementa todas las tareas de..." o "Ejecuta sdd-apply para...".
---

# sdd-apply: implementar una spec

Esta skill es el segundo paso del flujo SDD manual: `sdd-propose` → `sdd-apply` → `sdd-archive`. Convierte una spec aprobada en código, sin salirse de ella.

Regla de oro: **la spec es la fuente de verdad.** El código no puede desviarse de ella en silencio. Si hace falta cambiar el alcance o el diseño, te detienes y propones una enmienda.

## Cuándo activarla

Frases habituales del usuario:

- "Implementa la feature X."
- "Aplica la spec de..."
- "Implementa todas las tareas de..."
- "Ejecuta sdd-apply para..."

Si la feature no tiene spec, usa primero `sdd-propose`.

## Archivos

- **Leer:** `specs/<feature>/spec.md`, `specs/<feature>/design.md`, `specs/<feature>/tasks.md`, y además `AGENTS.md`, `CONTEXT.md`, `docs/domain-model.md`, `ARCHITECTURE.md`, `package.json` y el código y los tests existentes que toquen las tareas.
- **Modificar:** los archivos de código y tests que exijan las tareas, y `specs/<feature>/tasks.md` solo para marcar `[x]`.
- **No modificar:** `spec.md` ni `design.md` sin una enmienda aprobada por el usuario. Ningún archivo que las tareas no necesiten.

## Procedimiento

1. **Localiza `specs/<feature>/`.** Normaliza el nombre que da el usuario a kebab-case y búscalo en `specs/`. Si hay varias carpetas parecidas o ninguna, lista las que existen y pregunta cuál es. No busques en `specs/_archive/`: esas specs ya están cerradas.
2. **Comprueba que existen** `spec.md`, `design.md` y `tasks.md` dentro de la carpeta.
3. **Si falta alguno, detente.** Di cuál falta y sugiere usar `sdd-propose` para completar la spec. No implementes nada.
   - Por qué: sin el QUÉ, el CÓMO y las tareas no hay contra qué comprobar el código.
4. **Lee completos los tres archivos.** No los resumas a partir de un vistazo.
5. **Valida los requisitos de `spec.md`:** cada `R<n>` usa `DEBE`, `PUEDE` o `NO DEBE` y tiene al menos un `**Escenario:**` con `DADO / CUANDO / ENTONCES` y un resultado comprobable. Si alguno no lo cumple, **detente**, señálalo y pide al usuario que lo reformule (o que use `sdd-propose` para corregir la spec).
   - Por qué: no se puede implementar ni verificar un requisito que no dice cómo se comprueba.
6. **Valida `tasks.md`:** cada tarea referencia al menos un requisito que existe en `spec.md`, y cada requisito aparece en al menos una tarea. Si no es así, **detente** y propón la corrección concreta.
7. **Revisa las reglas y patrones reales del repositorio**: convenciones de `AGENTS.md`, capas de `ARCHITECTURE.md`, reglas de `docs/domain-model.md`, glosario de `CONTEXT.md` y cómo están hechos el código y los tests parecidos. Identifica las comprobaciones técnicas disponibles en `package.json` (en este repositorio, `pnpm typecheck` y `pnpm test`; si existe un script de lint, también). Ejecútalas una vez antes de empezar para conocer el estado inicial.
   - Por qué: si los tests ya fallaban antes, tienes que saberlo para no atribuir el fallo a tu cambio ni ocultarlo.
8. **Resume tu comprensión de la spec** en un único mensaje:
   - el objetivo de la feature (del `## Por qué`),
   - los requisitos (`R1`, `R2`, ... en una línea cada uno),
   - las decisiones técnicas de `design.md`,
   - las tareas pendientes `[ ]`, en orden,
   - las comprobaciones previstas y el estado inicial del paso 7,
   - cualquier duda o posible conflicto que hayas visto.
9. **CHECKPOINT: espera la confirmación explícita del usuario** ("sí", "adelante", "confirmo") antes de modificar ningún archivo. Si corrige tu comprensión, ajusta el resumen y vuelve a pedir confirmación.
   - Por qué: un malentendido detectado aquí cuesta un mensaje; detectado al final, cuesta rehacer la feature.
10. **Implementa todas las tareas pendientes en una sola ejecución**, una tras otra en el orden de `tasks.md`, respetando sus dependencias. No pares entre tareas para pedir validación al usuario. Las tareas que ya estén en `[x]` no se rehacen.
11. **No inventes nada:** ni requisitos, ni decisiones técnicas que no estén en `design.md` (librerías, formatos de datos, capas, nombres de órdenes), ni trabajo extra (refactors, mejoras, features "de paso"). Si una decisión menor no está en `design.md`, sigue el patrón que ya usa el repositorio; si no hay patrón y la decisión afecta al comportamiento o al diseño, trátala como un conflicto (paso 12).
12. **Si la spec choca con la realidad del código** (una tarea imposible tal como está escrita, un requisito que contradice una regla del dominio, una decisión de `design.md` que no encaja con la arquitectura, un alcance que se queda corto):
    1. Detén la implementación en ese punto. No hagas un apaño silencioso.
    2. Explica el conflicto: qué dice la spec, qué encuentras en el código y por qué no encajan.
    3. Propón una enmienda concreta: el texto exacto que cambiarías en `spec.md`, `design.md` o `tasks.md`.
    4. **CHECKPOINT: espera la aprobación del usuario.** Cuando la apruebe, aplica la enmienda a los documentos de la spec y continúa con las tareas restantes en la misma ejecución.
    - Por qué: si el código cambia y la spec no, la spec deja de ser la fuente de verdad.
13. **Ejecuta las comprobaciones técnicas disponibles** (`pnpm typecheck`, `pnpm test` y lint si existe) después de cada tarea que lo permita y siempre al terminar todas. Añade o actualiza los tests que pidan las tareas, de forma que cada escenario `DADO / CUANDO / ENTONCES` quede probado cuando sea posible. Si una comprobación falla por tu cambio, corrígelo dentro del alcance de la spec.
14. **Marca `[x]` en `tasks.md`** solo las tareas implementadas cuyas comprobaciones han pasado.
15. **No marques** las tareas fallidas, incompletas o que no se han podido verificar: déjalas en `[ ]` y anota el motivo para el informe.
    - Por qué: `[x]` significa "hecho y comprobado"; `sdd-archive` se fía de esa marca.
16. **Presenta el resultado completo** en un solo informe:
    - resumen de la implementación,
    - tareas completadas `[x]` y pendientes `[ ]` (con el motivo),
    - diff de los cambios (`git diff` y `git status` para incluir archivos nuevos),
    - comprobaciones ejecutadas (comando exacto),
    - resultados obtenidos (pasan/fallan, número de tests, errores),
    - qué escenario queda cubierto por qué test,
    - limitaciones, enmiendas aplicadas y validaciones no ejecutadas.
17. **Pide la validación funcional final.** Indica al usuario cómo probar la feature a mano (por ejemplo, órdenes de `pnpm cuentas` con `CUENTAS_DIR` apuntando a una carpeta temporal, nunca a `.cuentas/` del repo) y qué escenarios revisar.
    **CHECKPOINT: espera su respuesta.** Marcar tareas `[x]` no sustituye esta validación. Cuando la apruebe, el siguiente paso es `sdd-archive`.

## Errores comunes

- **Implementar sin una spec completa** (falta `design.md` o `tasks.md`, o hay requisitos sin escenario). Motivo: no hay criterio para saber si el código es correcto. Detente y sugiere `sdd-propose`.
- **Empezar a modificar código antes de la confirmación inicial** del paso 9. Motivo: el usuario no ha comprobado que entendiste la spec.
- **Inventar decisiones técnicas** que no están en `design.md` (añadir una dependencia, cambiar el formato de los datos). Motivo: el diseño ya está cerrado; cambiarlo requiere enmienda.
- **Desviarse de la spec sin proponer una enmienda** ("lo he hecho de otra forma porque era mejor"). Motivo: la spec deja de describir el código y el archivado pierde su valor.
- **Ignorar el orden o las dependencias de `tasks.md`.** Motivo: una tarea puede apoyarse en algo que aún no existe y las comprobaciones intermedias pierden sentido.
- **Marcar `[x]` sin ejecutar las comprobaciones** o con tests en rojo. Motivo: la marca se convierte en una promesa falsa.
- **Pedir al usuario que valide cada tarea por separado.** Motivo: el apply se hace en una sola ejecución; la validación funcional es una sola, al final.
- **Añadir trabajo extra** (refactors, mejoras no pedidas). Motivo: amplía el diff, mezcla cambios y nadie lo ha aprobado.
- **Ocultar fallos o limitaciones** en el informe final. Motivo: el usuario valida sobre información falsa.
