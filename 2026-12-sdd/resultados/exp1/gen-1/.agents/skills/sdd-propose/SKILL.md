---
name: sdd-propose
description: Crea la spec de una feature nueva en specs/<nombre-feature>/ con spec.md (el QUÉ), design.md (el CÓMO) y tasks.md (la checklist), sin escribir código. Úsala cuando el usuario quiera definir, proponer o iniciar el SDD de una feature, con frases como "Crea una spec para...", "Propón la spec de...", "Define la feature...", "Inicia el SDD de..." o "Ejecuta sdd-propose para...".
---

# sdd-propose: proponer una spec nueva

Esta skill es el primer paso del flujo SDD (Spec Driven Development) manual del repositorio:

1. **`sdd-propose`** → escribe la spec (esta skill).
2. `sdd-apply` → implementa todas sus tareas.
3. `sdd-archive` → verifica y archiva la spec terminada.

El resultado de esta skill son tres archivos de texto. **No se escribe ni una línea de código del proyecto.** Motivo: la spec es la fuente de verdad; si se mezcla con la implementación, deja de ser un acuerdo revisable y pasa a ser una justificación a posteriori.

## Cuándo usarla

Frases habituales del usuario:

- "Crea una spec para añadir pagos entre miembros."
- "Propón la spec de la liquidación."
- "Define la feature de borrar gastos."
- "Inicia el SDD de exportar a CSV."
- "Ejecuta sdd-propose para saldos."

Si el usuario pide **implementar** una spec que ya existe, usa `sdd-apply`. Si pide **cerrarla o archivarla**, usa `sdd-archive`.

## Archivos implicados

| Acción | Archivos |
|---|---|
| Leer | `AGENTS.md`, `CONTEXT.md`, `docs/domain-model.md`, `ARCHITECTURE.md`, `package.json`, el código de `src/` y `tests/` relacionado con la feature, y las specs de `specs/` y `specs/_archive/` |
| Generar | `specs/<nombre-feature>/spec.md`, `specs/<nombre-feature>/design.md`, `specs/<nombre-feature>/tasks.md` |
| Modificar | Ninguno. No se toca `src/`, `tests/`, `docs/` ni ningún otro archivo |

## Procedimiento

1. **Identifica el nombre de la feature y normalízalo a kebab-case.**
   - Pasa a minúsculas, quita tildes y signos, y separa las palabras con guiones: "Pagos entre miembros" → `pagos-entre-miembros`.
   - Usa términos de `CONTEXT.md` (`miembro`, nunca `usuario`).
   - Si la petición no deja claro qué feature es, pregunta al usuario antes de seguir.

2. **Comprueba que la spec no exista ya.**
   - Busca `specs/<nombre-feature>/` y `specs/_archive/<nombre-feature>/`.
   - Si existe alguna de las dos, **detente**: informa al usuario y pregúntale si quiere otro nombre o trabajar sobre la existente. No sobrescribas nada.
   - Motivo: sobrescribir una spec borra un acuerdo ya revisado, y una spec archivada es el registro de algo ya entregado.

3. **Revisa el contexto y las reglas del repositorio.**
   - Lee `AGENTS.md`, `CONTEXT.md`, `docs/domain-model.md` y `ARCHITECTURE.md` completos.
   - Lee el código de `src/` y los tests de `tests/` que toque la feature, y `package.json` para saber qué comprobaciones existen (en este repo: `pnpm typecheck` y `pnpm test`).
   - Anota qué reglas numeradas de `docs/domain-model.md` y qué restricciones de `ARCHITECTURE.md` afectan a la feature.
   - Motivo: el diseño tiene que encajar con las capas y convenciones reales, no con unas imaginadas.

4. **Si falta información esencial, haz una entrevista breve antes de generar archivos.**
   - Es esencial saber: **por qué** se quiere la feature, **qué entra y qué no** (alcance) y **qué restricciones** hay.
   - Haz como máximo 3–5 preguntas concretas, agrupadas en un solo mensaje.
   - **CHECKPOINT: detente y espera las respuestas del usuario.** No generes ningún archivo hasta tenerlas.
   - Si el contexto del repositorio ya responde a una pregunta, no la hagas: cita la fuente.
   - Motivo: rellenar huecos con suposiciones produce specs que parecen completas pero describen otra feature.

5. **Valida que todos los requisitos se puedan expresar con escenarios verificables.**
   - Redacta cada requisito con `DEBE`, `PUEDE` o `NO DEBE`.
   - Escribe para cada uno al menos un escenario `DADO / CUANDO / ENTONCES` con datos concretos (nombres, importes en euros, mensajes) que un test o una prueba a mano puedan comprobar.
   - Si un requisito no se puede convertir en un escenario verificable ("debe ser rápido", "debe ser fácil de usar"), **detente** y pide al usuario que lo reformule con un resultado observable. No lo incluyas tal cual.
   - Motivo: un requisito sin escenario no se puede probar, y lo que no se puede probar no se puede dar por cumplido.

6. **Crea los tres archivos en `specs/<nombre-feature>/`** con los formatos de la sección [Formato de los archivos](#formato-de-los-archivos). No crees ningún archivo más en esa carpeta.

7. **Comprueba las tareas.**
   - Cada tarea es pequeña (una sola pieza de trabajo comprobable), está numerada y referencia al menos un requisito: `(R1)` o `(R1, R3)`.
   - Ninguna tarea depende de otra que aparezca más abajo.
   - Todo requisito `R<n>` aparece en al menos una tarea.
   - Incluye tareas de tests para los escenarios: el repo exige que las reglas de dominio se prueben con tests.
   - Si algo falla, corrige `tasks.md` antes de seguir.

8. **Muestra un resumen de la propuesta:**
   - Nombre y ruta de la feature.
   - Por qué se hace, en una o dos frases.
   - Lista de requisitos (`R1`… con su `DEBE`/`PUEDE`/`NO DEBE`).
   - Decisiones técnicas principales de `design.md`.
   - Número de tareas y su orden.
   - Dudas abiertas o supuestos que el usuario debe confirmar.

9. **CHECKPOINT: pide al usuario que revise y apruebe la propuesta.**
   - Pregunta explícitamente: "¿Apruebas la spec o quieres cambios?".
   - Si pide cambios, edita los tres archivos para que sigan siendo coherentes entre sí y vuelve al paso 7.
   - Cuando la apruebe, indica que el siguiente paso es `sdd-apply`.

10. **No implementes código.** Esta skill termina con la spec aprobada. Aunque el usuario diga "y ya que estás, impleméntala", cierra la propuesta y continúa con `sdd-apply`, que tiene su propio checkpoint de confirmación.

## Formato de los archivos

### `spec.md` (el QUÉ)

```markdown
# <Nombre legible de la feature>

## Por qué

<Problema que resuelve y para quién. Sin detalles de implementación.>

## Requisitos

### R1. <Título corto>

El sistema DEBE <comportamiento observable>.

**Escenario:** DADO <situación inicial> / CUANDO <acción> / ENTONCES <resultado>

### R2. <Título corto>

El sistema NO DEBE <comportamiento prohibido>.

**Escenario:** DADO ... / CUANDO ... / ENTONCES ...

## Fuera de alcance

- <Lo que expresamente no se hace en esta feature.>
```

Reglas:

- Las secciones `## Por qué` y `## Requisitos` son obligatorias. `## Fuera de alcance` es recomendable para evitar discusiones durante el apply.
- Identificadores `R1`, `R2`… correlativos, sin huecos.
- Cada requisito usa exactamente una de `DEBE`, `PUEDE` o `NO DEBE`, en mayúsculas.
- Cada requisito tiene al menos un `**Escenario:**` con `DADO`, `CUANDO` y `ENTONCES`.
- Nada de cómo se implementa: eso va en `design.md`.

Ejemplo de escenario verificable en este repo:

```markdown
**Escenario:** DADO el grupo "Piso" con Ana, Bea y Carlos / CUANDO se ejecuta `pnpm cuentas gasto anotar "Piso" "Cena" --importe 10,00 --pagador Ana` / ENTONCES Ana tiene una parte de 3,34 € y Bea y Carlos de 3,33 €
```

### `design.md` (el CÓMO)

Contiene **decisiones técnicas cerradas** que `sdd-apply` no puede reinventar. Usa las secciones que apliquen y escribe "No aplica" en las que no:

```markdown
# Diseño: <Nombre legible de la feature>

## Arquitectura
<Qué capas y módulos se tocan o se crean (según ARCHITECTURE.md) y cómo se relacionan.>

## Librerías
<Dependencias nuevas o "Ninguna: solo Node y su biblioteca estándar".>

## Datos
<Cambios en el formato de los ficheros JSON y compatibilidad con los ficheros antiguos.>

## Seguridad
<Restricciones: validación de entradas, rutas construidas con claveDeNombre, no sobrescribir ficheros, etc.>

## Decisiones de implementación
<Nombres de funciones, tipos, órdenes y opciones de la CLI, mensajes de error, reglas de domain-model.md que se aplican.>

## Comprobaciones
<Comandos que se ejecutarán durante el apply, p. ej. `pnpm typecheck` y `pnpm test`.>
```

Reglas:

- Cada decisión se apoya en el repositorio (`ARCHITECTURE.md`, `AGENTS.md`, código existente) o en lo que dijo el usuario. **No inventes** librerías, capas ni restricciones que nadie ha pedido.
- Si una decisión técnica importante no está clara, pregúntala en el paso 4 en lugar de elegirla tú.

### `tasks.md` (la checklist)

```markdown
# Tareas: <Nombre legible de la feature>

- [ ] 1. <Tarea pequeña y concreta> (R1)
- [ ] 2. <Tarea que depende de la 1> (R1, R2)
- [ ] 3. Añadir tests de los escenarios de R2 (R2)
```

Reglas:

- Todas las tareas empiezan sin marcar: `- [ ]`.
- Numeración correlativa desde 1, ordenada por dependencia: primero el dominio, luego el almacén, luego las órdenes de la CLI, con sus tests.
- Cada tarea termina con los requisitos que implementa entre paréntesis.

## Errores comunes

- **Escribir código "para adelantar".** Esta skill solo crea la spec. Implementar aquí se salta la aprobación de la spec y la confirmación inicial de `sdd-apply`.
- **Aceptar requisitos sin escenario verificable.** "DEBE ser intuitivo" no se puede probar. Pide al usuario que lo reformule con un resultado observable.
- **Inventar decisiones técnicas.** Añadir una librería, una base de datos o una capa que no está en el repositorio ni la pidió el usuario. En este repo, además, no se permiten dependencias de ejecución.
- **Rellenar el alcance con suposiciones** en lugar de hacer la entrevista breve cuando falta el porqué, el alcance o las restricciones.
- **Tareas desordenadas o sin requisito.** Una tarea que usa algo que se crea en una tarea posterior, o una tarea sin `(R<n>)`, rompe el apply.
- **Sobrescribir una spec existente** en `specs/` o `specs/_archive/` con el mismo nombre.
- **Mezclar el QUÉ y el CÓMO.** Nombres de funciones en `spec.md` o requisitos nuevos escondidos en `design.md`.
- **Usar términos fuera del glosario**, como "usuario" en lugar de "miembro".
