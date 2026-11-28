---
name: sdd-propose
description: Crea la spec de una feature nueva en specs/<nombre-feature>/ con spec.md (qué), design.md (cómo) y tasks.md (checklist de tareas), sin escribir código. Úsala cuando el usuario pida crear, proponer o definir una spec o iniciar el flujo SDD de una feature, por ejemplo "Crea una spec para...", "Propón la spec de...", "Define la feature...", "Inicia el SDD de..." o "Ejecuta sdd-propose para...".
---

# sdd-propose: proponer una spec nueva

Esta skill es el primer paso del flujo SDD (Spec Driven Development) manual: `sdd-propose` → `sdd-apply` → `sdd-archive`. Su único resultado son tres documentos que describen una feature. **No se escribe código.**

Por qué: la spec es la fuente de verdad del resto del flujo. Si se mezcla con la implementación, nadie revisa el alcance antes de invertir trabajo en él.

## Cuándo activarla

Frases habituales del usuario:

- "Crea una spec para..."
- "Propón la spec de..."
- "Define la feature..."
- "Inicia el SDD de..."
- "Ejecuta sdd-propose para..."

Si el usuario pide implementar una feature que ya tiene spec, usa `sdd-apply`. Si pide cerrarla, usa `sdd-archive`.

## Archivos

- **Leer:** `AGENTS.md`, `CONTEXT.md`, `docs/domain-model.md`, `ARCHITECTURE.md`, `package.json` y el código de `src/` y `tests/` relacionado con la feature. Lee también `specs/` y `specs/_archive/` para conocer specs anteriores.
- **Crear:** `specs/<nombre-feature>/spec.md`, `specs/<nombre-feature>/design.md` y `specs/<nombre-feature>/tasks.md`. Exactamente estos tres archivos.
- **No modificar:** nada fuera de `specs/<nombre-feature>/`. Ni `src/`, ni `tests/`, ni documentos del repositorio.

## Procedimiento

1. **Identifica el nombre de la feature** a partir de la petición y normalízalo a kebab-case: minúsculas, sin tildes ni signos, palabras separadas por guiones. Ejemplo: "Registrar pagos entre miembros" → `registrar-pagos`. Si el nombre no está claro, propón uno y confírmalo en la entrevista del paso 4.
   - Por qué: el nombre es la ruta de la carpeta y lo usarán `sdd-apply` y `sdd-archive` para encontrarla.
2. **Comprueba que no exista ya** `specs/<nombre-feature>/` ni `specs/_archive/<nombre-feature>/`. Si existe alguna, detente, díselo al usuario y pregúntale si quiere otro nombre o trabajar sobre la spec existente. No sobrescribas nada.
   - Por qué: sobrescribir una spec destruye decisiones ya aprobadas.
3. **Revisa el contexto del repositorio**: lee los archivos de la sección "Archivos". Anota los términos del glosario (`CONTEXT.md`), las reglas numeradas de dominio, las capas de `ARCHITECTURE.md`, las convenciones de `AGENTS.md` y las comprobaciones técnicas disponibles (scripts de `package.json`, por ejemplo `pnpm typecheck` y `pnpm test`).
   - Por qué: una spec que contradice las reglas del repositorio fallará en el apply.
4. **Entrevista breve si falta información esencial.** Antes de crear archivos, comprueba que conoces:
   - el **motivo** (qué problema resuelve y para quién),
   - el **alcance** (qué entra y qué queda fuera),
   - las **restricciones** (técnicas, de datos, de seguridad, de compatibilidad).

   Si falta alguno, haz como máximo 3–5 preguntas concretas, agrupadas en un solo mensaje.
   **CHECKPOINT: detente y espera las respuestas del usuario.** No rellenes los huecos con suposiciones.
   - Por qué: inventar el alcance o las decisiones técnicas es el error más caro del flujo.
5. **Valida que cada requisito sea verificable.** Para cada requisito que vayas a escribir, redacta al menos un escenario con resultado observable (salida de la CLI, código de salida, contenido de un fichero, valor devuelto). Si alguno no se puede expresar así (por ejemplo "debe ser rápido" o "debe ser fácil de usar"), no lo escribas: explica el problema, propón una reformulación concreta y **detente hasta que el usuario la acepte o la reformule.**
   - Por qué: un requisito sin escenario no se puede comprobar, así que no se puede dar por cumplido.
6. **Crea los tres archivos** en `specs/<nombre-feature>/` con las plantillas de la sección "Formato de los archivos". Usa los términos del glosario del repositorio. Escribe solo decisiones técnicas que salgan del usuario, de la documentación o del código existente; si una decisión técnica necesaria no está cerrada, pregúntala en lugar de inventarla.
7. **Revisa `tasks.md`:**
   - cada tarea es pequeña (una unidad de trabajo que se puede comprobar por sí sola),
   - está numerada y ordenada por dependencia (ninguna tarea depende de otra posterior),
   - referencia uno o varios requisitos `(R1)`, `(R1, R3)`,
   - todos los requisitos `R*` aparecen en al menos una tarea,
   - incluye las tareas de tests que prueban los escenarios.

   Corrige lo que no cumpla antes de seguir.
8. **Muestra un resumen de la propuesta**: nombre y ruta de la carpeta, el "Por qué" en una o dos frases, la lista de requisitos con su palabra clave (`DEBE`, `PUEDE`, `NO DEBE`), las decisiones técnicas principales, el número de tareas y cualquier punto abierto.
9. **Pide revisión y aprobación.** Pregunta si quiere cambiar algo.
   **CHECKPOINT: detente y espera.** Si pide cambios, edita los tres archivos para que sigan siendo coherentes entre sí y vuelve al paso 7.
10. **No implementes código.** Cuando la spec esté aprobada, indica que el siguiente paso es `sdd-apply` (por ejemplo: "Implementa todas las tareas de la spec de <feature>").

## Formato de los archivos

### `spec.md` (el QUÉ)

```markdown
# <Nombre legible de la feature>

## Por qué

<Problema que resuelve, para quién y qué valor aporta. Sin detalles de implementación.>

## Alcance

- Incluye: ...
- Fuera de alcance: ...

## Requisitos

### R1. <Título corto>

El sistema DEBE <comportamiento observable>.

**Escenario:** DADO <situación inicial> / CUANDO <acción> / ENTONCES <resultado>

### R2. <Título corto>

El sistema NO DEBE <comportamiento prohibido>.

**Escenario:** DADO ... / CUANDO ... / ENTONCES ...
```

Reglas:

- Las secciones `## Por qué` y `## Requisitos` son obligatorias.
- Requisitos numerados `R1`, `R2`, ... sin saltos.
- Cada requisito usa exactamente una de `DEBE`, `PUEDE` o `NO DEBE`, en mayúsculas.
- Cada requisito tiene al menos un `**Escenario:**` con `DADO / CUANDO / ENTONCES` y un resultado comprobable.

### `design.md` (el CÓMO)

```markdown
# Diseño: <Nombre legible de la feature>

## Arquitectura

<Qué capas y módulos se tocan o se crean, según ARCHITECTURE.md.>

## Librerías

<Dependencias permitidas. Si no se añade ninguna, dilo explícitamente.>

## Datos

<Cambios en el formato de los datos guardados y compatibilidad con los existentes. "Sin cambios" si no hay.>

## Seguridad

<Restricciones de seguridad aplicables. "Sin restricciones nuevas" si no hay.>

## Decisiones de implementación

- D1. <Decisión cerrada> — Motivo: <por qué>.
- D2. ...
```

Reglas: solo decisiones **cerradas**. Nada de "quizá" ni "se podría". `sdd-apply` no puede reinventar lo que está aquí, así que lo que quede abierto debe resolverse ahora con el usuario.

### `tasks.md` (la checklist)

```markdown
# Tareas: <Nombre legible de la feature>

- [ ] 1. <Tarea pequeña y concreta> (R1)
- [ ] 2. <Tarea que depende de la 1> (R1, R2)
- [ ] 3. Añadir tests de los escenarios de R2 (R2)
```

Reglas: todas las tareas empiezan en `[ ]`, numeradas desde 1, ordenadas por dependencia y con al menos un requisito entre paréntesis.

## Errores comunes

- **Escribir código o tests durante la propuesta.** Esta skill solo crea documentos. Motivo: el usuario aún no ha aprobado el alcance.
- **Aceptar requisitos sin escenario verificable** ("DEBE ser intuitivo"). Motivo: no hay forma de comprobarlo en el apply ni en el archivado; pide una reformulación.
- **Inventar decisiones técnicas** (una librería, un formato de fichero, una capa nueva) que nadie ha pedido ni aparecen en el repositorio. Motivo: `design.md` obliga al apply; una decisión inventada se convierte en una obligación falsa. Pregunta.
- **Saltarse la entrevista cuando falta el motivo o el alcance** y rellenarlos con suposiciones. Motivo: la spec parecerá completa pero describirá otra feature.
- **Tareas grandes, desordenadas o sin requisito** ("- [ ] 1. Hacer toda la feature"). Motivo: el apply necesita un orden claro y saber qué requisito cubre cada tarea.
- **Sobrescribir una spec existente** con el mismo nombre. Motivo: se pierden decisiones aprobadas.
- **Dar la spec por aprobada sin preguntar.** Motivo: la aprobación explícita es lo que permite pasar a `sdd-apply`.
