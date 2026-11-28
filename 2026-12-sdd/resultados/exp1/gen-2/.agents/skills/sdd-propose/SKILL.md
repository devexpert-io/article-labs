---
name: sdd-propose
description: Crea la spec de una feature nueva en specs/<nombre-feature>/ con spec.md (el QUÉ), design.md (el CÓMO) y tasks.md (la checklist), y la deja lista para que el usuario la revise y la apruebe. No implementa código. Úsala cuando el usuario quiera definir, proponer o arrancar una feature con Spec Driven Development, con frases como "Crea una spec para...", "Propón la spec de...", "Define la feature...", "Inicia el SDD de..." o "Ejecuta sdd-propose para...".
---

# sdd-propose: proponer una spec nueva

Esta skill es el primer paso del flujo SDD manual (`sdd-propose` → `sdd-apply` → `sdd-archive`). Su único resultado son tres documentos en `specs/<nombre-feature>/`. **No escribe ni modifica código.**

Por qué: la spec es la fuente de verdad del flujo. Si se escribe a la vez que el código, deja de ser un contrato y pasa a ser una descripción de lo que salió.

## Cuándo usarla

Frases habituales del usuario:

- "Crea una spec para añadir pagos entre miembros."
- "Propón la spec de la liquidación."
- "Define la feature de borrar gastos."
- "Inicia el SDD de los saldos."
- "Ejecuta sdd-propose para exportar a CSV."

Si el usuario pide implementar una spec que ya existe, usa `sdd-apply`. Si pide cerrarla, usa `sdd-archive`.

## Archivos

| Acción | Archivos |
| --- | --- |
| Leer | `AGENTS.md`, `CONTEXT.md`, `docs/domain-model.md`, `ARCHITECTURE.md`, `README.md`, `package.json` y el código de `src/` y `tests/` relacionado con la feature. Lista `specs/` y `specs/_archive/`. |
| Crear | `specs/<nombre-feature>/spec.md`, `specs/<nombre-feature>/design.md`, `specs/<nombre-feature>/tasks.md` |
| No tocar | Cualquier otro archivo del repositorio (código, tests, docs, configuración). |

## Procedimiento

1. **Identifica el nombre de la feature y normalízalo a kebab-case.** Usa minúsculas, sin tildes ni signos, con palabras separadas por guiones. Ejemplo: "Registrar pagos entre miembros" → `registrar-pagos`. Si el nombre no está claro, propón uno y pide confirmación junto con la entrevista del paso 4.
   - Por qué: el nombre de la carpeta es el identificador con el que las otras dos skills localizan la spec.

2. **Comprueba que no exista una spec con el mismo nombre.** Busca `specs/<nombre-feature>/` y `specs/_archive/<nombre-feature>/`. Si existe cualquiera de las dos, **detente**: informa al usuario y pregúntale si quiere otro nombre o si en realidad quiere trabajar sobre la spec existente. No sobrescribas nada.
   - Por qué: sobrescribir una spec borra decisiones ya aprobadas sin que nadie lo note.

3. **Revisa el contexto y las reglas del repositorio.** Lee los archivos de la tabla anterior. Anota:
   - Los términos del glosario (`CONTEXT.md`) que vas a usar. Usa `Miembro`, nunca "usuario"; `Saldo`, nunca "deuda".
   - Las reglas numeradas de `docs/domain-model.md` que afectan a la feature.
   - Las capas y restricciones de `ARCHITECTURE.md` y las convenciones de `AGENTS.md` (por ejemplo: importes en céntimos enteros, sin dependencias de ejecución, CLI probada a través de `ejecutar`).
   - Las comprobaciones técnicas disponibles (scripts de `package.json`, sección "Verificación" de `AGENTS.md`).
   - Por qué: una spec que contradice el glosario o la arquitectura obliga a enmendarla en mitad del apply.

4. **Si falta información esencial, haz una entrevista breve antes de crear archivos.** Es información esencial:
   - El **motivo**: qué problema resuelve y para quién.
   - El **alcance**: qué entra y, sobre todo, qué queda fuera.
   - Las **restricciones**: técnicas, de datos, de seguridad o de compatibilidad con datos existentes.
   - Cualquier decisión técnica que el repositorio no deje cerrada.

   Haz como máximo 3–5 preguntas concretas, agrupadas en un solo mensaje. **CHECKPOINT: detente y espera las respuestas.** No rellenes los huecos con suposiciones.
   - Por qué: lo que inventes aquí lo implementará después `sdd-apply` como si el usuario lo hubiera pedido.

5. **Valida que cada requisito se pueda expresar con escenarios verificables.** Antes de escribir, redacta mentalmente los requisitos y, para cada uno, al menos un escenario `DADO / CUANDO / ENTONCES` con un resultado observable (una salida de la CLI, un código de salida, un dato guardado, un error con su mensaje). Si algún requisito es vago ("debe ser rápido", "debe ser fácil de usar") y no puedes convertirlo en un escenario comprobable, **CHECKPOINT: detente** y pide al usuario que lo reformule, proponiéndole una versión verificable.
   - Por qué: un requisito sin escenario no se puede probar, y lo que no se puede probar no se puede dar por terminado en `sdd-archive`.

6. **Crea los tres archivos** en `specs/<nombre-feature>/` con este formato. No crees ningún otro archivo.

   **`spec.md`** (el QUÉ, sin detalles de implementación):

   ```markdown
   # <Nombre legible de la feature>

   ## Por qué

   <Problema que resuelve, para quién y qué pasa hoy sin la feature.>

   ## Alcance

   - Incluye: <...>
   - No incluye: <...>

   ## Requisitos

   ### R1. <Título corto>

   El sistema DEBE <comportamiento>.

   **Escenario:** DADO <situación inicial> / CUANDO <acción> / ENTONCES <resultado>

   ### R2. <Título corto>

   El sistema NO DEBE <comportamiento>.

   **Escenario:** DADO <...> / CUANDO <...> / ENTONCES <...>
   ```

   Reglas de `spec.md`:
   - Las secciones `## Por qué` y `## Requisitos` son obligatorias.
   - Numera los requisitos `R1`, `R2`, `R3`… sin saltos.
   - Cada requisito usa exactamente una de las palabras `DEBE`, `PUEDE` o `NO DEBE`, en mayúsculas.
   - Cada requisito tiene al menos un `**Escenario:**` con `DADO`, `CUANDO` y `ENTONCES`. Usa valores concretos (nombres, importes, mensajes), no genéricos.
   - Usa los términos de `CONTEXT.md`.

   **`design.md`** (el CÓMO, con decisiones cerradas):

   ```markdown
   # Diseño: <Nombre legible de la feature>

   ## Arquitectura

   <Qué capas y módulos se crean o se modifican, siguiendo ARCHITECTURE.md.>

   ## Librerías

   <Librerías que se usan. Si no se añade ninguna, dilo explícitamente.>

   ## Datos

   <Cambios en el formato de los datos guardados y compatibilidad con datos anteriores. Si no hay, dilo.>

   ## Seguridad y restricciones

   <Validaciones, límites y restricciones que hay que respetar.>

   ## Decisiones de implementación

   - D1. <Decisión cerrada> — Motivo: <...> — Afecta a: R<n>
   ```

   Reglas de `design.md`:
   - Cada decisión es cerrada: dice qué se hace, no "se podría hacer X o Y".
   - Solo incluye decisiones que salen del repositorio (`ARCHITECTURE.md`, `AGENTS.md`, código existente) o de las respuestas del usuario. Si una decisión necesaria no tiene origen, vuelve al paso 4.
   - Por qué: `sdd-apply` tiene prohibido inventar decisiones técnicas; si no están aquí, se detendrá.

   **`tasks.md`** (la checklist):

   ```markdown
   # Tareas: <Nombre legible de la feature>

   - [ ] 1. <Tarea pequeña y concreta> (R1)
   - [ ] 2. <Tarea que depende de la 1> (R1, R2)
   - [ ] 3. Añadir tests de los escenarios de R2 (R2)
   ```

   Reglas de `tasks.md`:
   - Todas las tareas empiezan en `[ ]`.
   - Numera las tareas `1.`, `2.`, `3.`… en orden de dependencia: una tarea solo depende de tareas con número menor.
   - Cada tarea termina con los requisitos que implementa entre paréntesis: `(R2)` o `(R1, R3)`.
   - Cada tarea es pequeña: un cambio que se puede implementar y comprobar por separado.
   - Incluye tareas para los tests que cubren los escenarios. Siguiendo `AGENTS.md`, las reglas de dominio se prueban con tests y la CLI se prueba a través de `ejecutar`.

7. **Revisa la coherencia de los tres archivos** antes de enseñarlos:
   - Cada requisito `R<n>` aparece en al menos una tarea.
   - Cada tarea referencia al menos un requisito que existe en `spec.md`.
   - Ninguna tarea depende de otra con número mayor.
   - Cada requisito tiene al menos un escenario con `DADO`, `CUANDO` y `ENTONCES`.
   - Ninguna tarea introduce trabajo que no pida un requisito.

   Si algo falla, corrige el archivo y repite esta comprobación.

8. **Muestra un resumen de la propuesta** al usuario:
   - Nombre de la carpeta creada.
   - Objetivo en una o dos frases.
   - Lista de requisitos (`R<n>` + título + palabra DEBE/PUEDE/NO DEBE).
   - Decisiones técnicas principales.
   - Número de tareas y su orden.
   - Dudas abiertas o supuestos que el usuario debe revisar.

9. **CHECKPOINT: solicita la revisión y aprobación del usuario.** Pregunta explícitamente si aprueba la spec o qué quiere cambiar. Si pide cambios, edita solo los tres archivos de la spec y vuelve al paso 7.

10. **No implementes código.** Cuando el usuario apruebe, indícale que el siguiente paso es `sdd-apply` (por ejemplo: "Implementa todas las tareas de la spec de <feature>"). No lo lances tú.
    - Por qué: separar proponer de implementar da al usuario un momento para corregir el QUÉ antes de que cueste código.

## Errores comunes

- **Implementar código mientras se escribe la spec.** Esta skill solo crea los tres documentos. Tocar `src/` o `tests/` aquí salta la revisión del usuario.
- **Aceptar requisitos sin escenarios verificables.** "El listado DEBE ser claro" no se puede probar. Reformúlalo ("DADO un grupo con 2 gastos / CUANDO ejecuto `gasto listar` / ENTONCES aparecen 2 líneas con concepto e importe") o pide al usuario que lo haga.
- **Inventar decisiones técnicas para rellenar `design.md`.** Si el repositorio no lo decide y el usuario no lo ha dicho, pregunta. Una librería o un formato de datos inventado acaba implementado.
- **Generar los archivos sin entrevistar cuando falta el motivo o el alcance.** Sin un "No incluye" claro, el apply tiende a crecer.
- **Tareas grandes, desordenadas o sin requisito.** "Implementar toda la feature (R1–R5)" no se puede verificar por partes; una tarea sin `(R<n>)` es trabajo que nadie ha pedido.
- **Sobrescribir una spec existente** o reutilizar el nombre de una ya archivada en `specs/_archive/`.
- **Usar términos rechazados por el glosario**, como "usuario" o "deuda", en lugar de `Miembro` y `Saldo`.
