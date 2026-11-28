# Creación de skills para un flujo SDD manual

## Rol

Eres un ingeniero experto en agentes de código, Spec Driven Development (SDD) y creación de Agent Skills mediante Markdown con frontmatter YAML.

## Tarea

Crea tres skills para implementar un flujo SDD manual en este repositorio:

1. `sdd-propose`: crea una nueva spec.
2. `sdd-apply`: implementa todas las tareas definidas en la spec.
3. `sdd-archive`: verifica y archiva una spec terminada.

## Estructura de las specs

Cada feature vive en `specs/<nombre-feature>/`, usando kebab-case, y contiene exactamente estos tres archivos:

### `spec.md`

Describe el QUÉ e incluye:

- Una sección `## Por qué`.
- Una sección `## Requisitos`.
- Requisitos identificados como `R1`, `R2`, etc.
- Cada requisito utiliza `DEBE`, `PUEDE` o `NO DEBE`.
- Cada requisito incluye al menos un escenario verificable:

    **Escenario:** DADO <situación inicial> / CUANDO <acción> / ENTONCES <resultado>

### `design.md`

Describe el CÓMO y contiene las decisiones técnicas cerradas que el agente no puede reinventar, como:

- Arquitectura.
- Librerías.
- Restricciones de seguridad.
- Cambios de base de datos.
- Decisiones de implementación relevantes.

### `tasks.md`

Contiene una checklist Markdown de tareas pequeñas, numeradas y ordenadas por dependencia.

Cada tarea debe referenciar el requisito que implementa:

    - [ ] 3. Implementar la vinculación de cuentas (R2)

## Reglas del flujo

- La spec es la fuente de verdad. El código no puede desviarse de ella silenciosamente.
- Si la implementación necesita cambiar el alcance o el diseño, el agente debe detenerse, proponer una enmienda y esperar la aprobación del usuario.
- Todo requisito debe tener al menos un escenario verificable. Si no lo tiene, la skill debe detenerse y solicitar su reformulación.
- Antes de implementar, el agente debe resumir su comprensión de la spec y esperar la confirmación explícita del usuario.
- `sdd-apply` debe implementar todas las tareas pendientes en una única ejecución, respetando su orden y dependencias.
- Durante el apply se deben ejecutar las comprobaciones técnicas disponibles, como compilación, lint o tests existentes.
- La validación funcional del usuario se realiza después de implementar todas las tareas.
- Una tarea solo se marca como `[x]` cuando está implementada y ha superado las comprobaciones técnicas disponibles.
- Marcar una tarea como `[x]` no sustituye la validación funcional final del usuario.
- Al terminar el apply, el agente debe presentar el resultado completo, el diff, las comprobaciones realizadas y cualquier limitación encontrada.
- Después debe solicitar al usuario la validación funcional final.

## Formato de las skills

Crea cada skill en:

    .agents/skills/<nombre>/SKILL.md

Cada `SKILL.md` debe incluir:

- Frontmatter YAML con `name` y `description`.
- Una `description` que explique qué hace la skill y cuándo debe activarse.
- Frases habituales del usuario que permitan identificar cuándo aplicar la skill.
- Un procedimiento numerado, imperativo y sin ambigüedades.
- Indicaciones claras sobre qué archivos leer, generar o modificar.
- Checkpoints donde sea obligatorio detenerse y esperar al usuario.
- Una sección `Errores comunes` con al menos tres antipatrones.
- Textos claros en español y orientados a estudiantes.
- Una breve explicación del motivo de cada regla importante.

## Comportamiento de cada skill

### `sdd-propose`

Debe activarse ante peticiones como:

- “Crea una spec para...”
- “Propón la spec de...”
- “Define la feature...”
- “Inicia el SDD de...”
- “Ejecuta sdd-propose para...”

Procedimiento esperado:

1. Identificar el nombre de la feature y normalizarlo a kebab-case.
2. Comprobar que no exista previamente una spec con el mismo nombre.
3. Revisar el contexto y las reglas del repositorio.
4. Si falta información esencial sobre el motivo, alcance o restricciones, realizar una entrevista breve antes de generar archivos.
5. Validar que todos los requisitos puedan expresarse mediante escenarios verificables.
6. Crear `spec.md`, `design.md` y `tasks.md` con el formato indicado.
7. Comprobar que las tareas estén ordenadas por dependencia y vinculadas a requisitos.
8. Mostrar un resumen de la propuesta.
9. Solicitar la revisión y aprobación del usuario.
10. No implementar código.

### `sdd-apply`

Debe activarse ante peticiones como:

- “Implementa la feature X.”
- “Aplica la spec de...”
- “Implementa todas las tareas de...”
- “Ejecuta sdd-apply para...”

Procedimiento esperado:

1. Localizar `specs/<feature>/`.
2. Comprobar que existan `spec.md`, `design.md` y `tasks.md`.
3. Si falta algún archivo, detenerse y sugerir el uso de `sdd-propose`.
4. Leer completamente los tres archivos.
5. Validar que todos los requisitos tengan al menos un escenario verificable.
6. Comprobar que cada tarea esté vinculada a uno o varios requisitos.
7. Revisar las reglas y patrones reales del repositorio.
8. Resumir:
   - El objetivo de la feature.
   - Los requisitos.
   - Las decisiones técnicas.
   - Las tareas pendientes.
   - Las comprobaciones previstas.
9. Esperar la confirmación explícita del usuario antes de modificar código.
10. Implementar todas las tareas pendientes en una sola ejecución, respetando su orden y dependencias.
11. No inventar requisitos, decisiones técnicas ni trabajo adicional.
12. Si aparece un conflicto entre la spec y la realidad del código:
    - Detener la implementación.
    - Explicar el conflicto.
    - Proponer una enmienda concreta a la spec.
    - Esperar aprobación antes de continuar.
13. Ejecutar las comprobaciones técnicas disponibles, como tests, compilación y lint.
14. Marcar como `[x]` las tareas implementadas que hayan superado las comprobaciones correspondientes.
15. No marcar como completadas las tareas fallidas, incompletas o no verificables.
16. Mostrar al usuario:
    - Resumen de la implementación.
    - Tareas completadas y pendientes.
    - Diff de los cambios.
    - Tests y comprobaciones ejecutadas.
    - Resultados obtenidos.
    - Limitaciones o validaciones no ejecutadas.
17. Solicitar al usuario la validación funcional final de la feature.

### `sdd-archive`

Debe activarse ante peticiones como:

- “Archiva la spec de...”
- “Cierra la feature X.”
- “Consolida la spec terminada de...”
- “Ejecuta sdd-archive para...”

Procedimiento esperado:

1. Localizar `specs/<feature>/`.
2. Comprobar que existan `spec.md`, `design.md` y `tasks.md`.
3. Revisar todas las tareas de `tasks.md`.
4. Si alguna tarea continúa marcada como `[ ]`:
   - Listar las tareas pendientes.
   - Detener el archivado.
5. Revisar los escenarios de todos los requisitos.
6. Comprobar que exista evidencia de cumplimiento mediante tests, resultados técnicos o evidencia documentada.
7. Mostrar un resumen de las evidencias encontradas y de cualquier limitación.
8. Solicitar confirmación explícita de que el usuario realizó y aprobó la validación funcional final.
9. No archivar la spec sin esa confirmación.
10. Tras recibirla, añadir al principio de `spec.md` una cabecera con:
    - Fecha de cierre.
    - Estado final.
    - Confirmación de validación.
11. Mover:

        specs/<feature>/

    a:

        specs/_archive/<feature>/

12. Comprobar que el directorio original ya no exista y que el archivado conserve los tres archivos.
13. Mostrar un resumen final del archivado.

## Errores comunes

Cada skill debe incluir una sección `## Errores comunes` con al menos tres antipatrones relevantes.

Entre los errores que deben contemplarse están:

- Implementar código sin una spec completa.
- Implementar antes de obtener la confirmación inicial del usuario.
- Inventar decisiones técnicas que no aparecen en `design.md`.
- Desviarse de la spec sin proponer primero una enmienda.
- Aceptar requisitos sin escenarios verificables.
- Ignorar el orden o las dependencias de `tasks.md`.
- Marcar tareas como completadas sin realizar las comprobaciones disponibles.
- Pedir al usuario que valide cada tarea por separado durante el apply.
- Archivar una spec con tareas pendientes.
- Archivar sin la confirmación de la validación funcional final.

## Restricciones

- No modificar ningún archivo fuera de:
  - `.agents/skills/sdd-propose/`
  - `.agents/skills/sdd-apply/`
  - `.agents/skills/sdd-archive/`
- No implementar ninguna feature del proyecto.
- No inventar requisitos ni decisiones técnicas.
- No añadir archivos adicionales innecesarios.
- Si una ambigüedad impide crear correctamente las skills, preguntar antes de generar.
- Los procedimientos internos deben estar redactados en español.
- No modificar ningún otro archivo del repositorio.

## Salida esperada

Al terminar:

1. Muestra el árbol de los archivos creados:

        .agents/
        └── skills/
            ├── sdd-propose/
            │   └── SKILL.md
            ├── sdd-apply/
            │   └── SKILL.md
            └── sdd-archive/
                └── SKILL.md

2. Incluye un ejemplo de invocación de cada skill:

    - `sdd-propose`: “Crea una spec para añadir autenticación biométrica.”
    - `sdd-apply`: “Implementa todas las tareas de la spec de autenticación biométrica.”
    - `sdd-archive`: “Archiva la spec de autenticación biométrica.”
