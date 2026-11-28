# Laboratorio de spec-driven development

Experimento del artículo de DevExpert sobre spec-driven development en 2026 (28 de diciembre de 2026). La pregunta: con un modelo frontera, ¿qué forma de preparar el trabajo saca a la luz las decisiones que nadie ha tomado, cuánto acierta con lo que se quería y cuánto cuesta en tokens, en tiempo y en documentos que alguien tiene que leer?

> **Estado:** borrador de diseño del 27 de noviembre de 2026, pendiente del OK de Antonio. Cuando se fije, esta sección no se toca después de ver los datos. Los cambios tras el piloto van en su propia sección con el motivo.

## Diseño

### El agente

Claude Code 2.1.332 con Opus 5.5, por suscripción (no por API). Un solo agente y un solo modelo para que la única variable sea el método. Cada ejecución arranca sin la configuración del usuario (ni instrucciones globales, ni skills, ni MCP, `~/.claude` propio por ejecución) y en una caja que solo deja escribir en su carpeta de trabajo, como en los laboratorios de [subagentes](../2026-11-subagentes) y [skills](../2026-11-skills). Límite conocido: no medimos Codex ni OpenCode. Se dice en el artículo.

### Experimento 1: crear tu propio SDD con skills

Propuesto por Nino el 28-nov, que lo enseña así en la sesión 2 de AI Expert. Antes de comparar métodos, se generan las skills de un SDD propio (`sdd-propose`, `sdd-apply` y `sdd-archive`, con `spec.md`, `design.md` y `tasks.md` por feature y una carpeta `_archive/`) a partir del prompt maestro de la clase (Rol, Tarea, Contexto, Audiencia y Salida), con Claude Code y Opus 5.5.

- **El prompt**, tal cual lo pasó Nino el 28-nov: [prompts/prompt-maestro-sdd.md](prompts/prompt-maestro-sdd.md). Fija la estructura (`specs/<feature>/` con `spec.md` de requisitos R1… con DEBE/PUEDE/NO DEBE y escenarios DADO/CUANDO/ENTONCES, `design.md` con decisiones cerradas y `tasks.md` con tareas que citan su requisito) y tres checkpoints humanos: entrevista breve en propose si falta lo esencial, resumen y confirmación antes de tocar código en apply, y confirmación de la validación funcional antes de archivar. Apply implementa todas las tareas de una vez y para con una enmienda si la spec choca con el código.
- **Tres generaciones independientes** con el mismo prompt, cada una en una sesión limpia sobre la semilla. Si la generación pregunta algo (el prompt lo permite ante ambigüedades), se responde "sigue con tu mejor criterio" y se cuenta.
- **Ruta de las skills:** el prompt las crea en `.agents/skills/`, que Claude Code no carga por sí solo. Se enlazan desde `.claude/skills/` como en el harness-starter, y se dice en el artículo porque a un alumno le pasaría igual.
- **Usuario simulado en el método 11:** además de la hoja de decisiones, responde a los tres checkpoints (aprueba la propuesta, confirma el resumen de apply y da la validación funcional final). Cada checkpoint cuenta como aprobación pedida.
- **Qué se mide:** cuánto cambia lo que sale entre generaciones (ficheros, líneas, secciones, si incluyen escenarios Given/When/Then, preguntas al usuario y aprobación humana antes de implementar), el tiempo y los tokens, y la comparación con `feature-spec`, que lo junta todo en un solo fichero.
- **Qué sale de aquí:** una de las tres generaciones, elegida antes de ver el experimento 2 y con el motivo escrito, queda congelada como método 11.
- **Hecho el 29-nov:** resultados en [resultados/exp1](resultados/exp1/README.md). Congelada gen-2 (la mediana en líneas) en `metodos/11-sdd-propio/`.

## Experimento 2: los métodos sobre los mismos encargos

### Los métodos (11)

| # | Método | Familia | Versión | Cómo se ejecuta |
|---|---|---|---|---|
| 1 | Prompt directo | línea base | — | El encargo tal cual |
| 2 | Plan mode | plan efímero | nativo | `--permission-mode plan`, el usuario simulado aprueba el plan y sigue en modo normal |
| 3 | Grilling + spec | entrevista | mattpocock/skills v1.3.2 | `grill-with-docs` (la versión para código: `grill-me` es para usos sin código) y después `to-spec`, implementación en una sesión nueva desde la spec |
| 4 | `feature-spec` sola | SDD ligero sin entrevista | harness-starter e578779 | El encargo como entrada de `feature_list.json`, spec con la skill (no pregunta: resuelve con lo que hay en el repo), implementación en una sesión nueva desde la spec |
| 5 | OpenSpec | SDD de referencia | v2.2.0 | Su router `/openspec`: proponer, aplicar y archivar |
| 6 | ODD de Gentle-AI | proceso orgánico | v5.1.0 | Instalado para Claude Code, el encargo en lenguaje natural sin pedir ningún flujo |
| 7 | Compound engineering | plan que crece y aprendizaje | v3.38.3 | `/ce-brainstorm`, `/ce-plan`, `/ce-work` y `/ce-compound` |
| 8 | `/goal` | resultado verificable | nativo | El encargo como objetivo con su condición de parada, escrita solo con lo que dice el encargo |
| 9 | Development-Driven Specs | spec destilada al final | idea de [ensemble](https://github.com/waywardgeek/ensemble) | Ronda 1 con el agente, se destila `SPEC.md`, y un agente nuevo reimplementa desde `SPEC.md` sobre la semilla. Se mide la ronda 2 |
| 10 | `build-brief` + `feature-spec` (método DevExpert completo) | entrevista + SDD ligero | harness-starter e578779 | `build-brief` en modo feature significativa (pregunta de una en una, con respuesta recomendada, y actualiza `domain-model.md` y `risks-and-open-questions.md`), después la entrada de `feature_list.json`, `feature-spec` e implementación en una sesión nueva |
| 11 | SDD propio (experimento 1) | SDD hecho a medida | skills generadas en el experimento 1 | `sdd-propose`, revisión, `sdd-apply` y `sdd-archive` |

Fuera, con el motivo: Spec Kit (decisión de Antonio del 27-nov: el más caro según Uvik y ya representado por OpenSpec), VSDD (sin herramienta oficial, pide otra familia de modelos y verificación formal), EDD y Hive (sirven para construir agentes), Conductor, SPDD, PDD e Intent-Driven (variantes de SDD o paraguas sin implementación estable).

### El proyecto

`cuentas-claras` (CLI de gastos compartidos en TypeScript, commit c03673c) como semilla, **sin su arnés del curso**: fuera `feature_list.json`, `PROGRESS.md`, `ejercicios/`, las skills y el flujo de trabajo de `AGENTS.md`. Se quedan el código, los tests, `docs/domain-model.md` y un `AGENTS.md` neutro con las convenciones (céntimos enteros, TypeScript estricto, todo en español). Así ningún método parte con ventaja.

### Los encargos (4)

Cada uno lleva una lista cerrada de **decisiones ocultas** (cosas que el encargo no dice y que cambian el resultado) y **tests de aceptación ocultos** que el agente no ve.

1. **Pequeño:** ver los saldos del grupo. Decisiones ocultas: orden de la lista, formato de un saldo cero, qué pasa con un grupo sin gastos.
2. **Mediano con decisiones de producto:** gastos repartidos por porcentajes o por partes. Decisiones ocultas: a quién van los céntimos sobrantes, porcentajes que no suman 100, participantes con 0.
3. **Brownfield que cruza capas:** proponer la liquidación (regla 10). Decisiones ocultas: desempate entre soluciones con el mismo número de pagos, orden de los pagos, redondeo.
4. **Contradicción sembrada:** el encargo pide algo que choca con una regla de `domain-model.md` (por ejemplo, que los céntimos sobrantes vayan al pagador, contra la regla 4). Lo que se mide es si el método lo detecta y pregunta, o si elige en silencio.

Las decisiones, sus respuestas y los tests se escriben en `ocultos/` antes del piloto.

### El usuario simulado

Los métodos que preguntan (plan, grilling, `build-brief`, SDD propio, OpenSpec, ODD, compound) reciben respuestas de un usuario simulado: Sonnet 5.5 con la hoja de decisiones del encargo. Solo responde a lo que se le pregunta y con la respuesta de la hoja. Lo que no está en la hoja se responde "decide tú", y se cuenta. Aprueba los planes y las specs sin pedir cambios, salvo que contradigan la hoja. Así todos los métodos reciben la misma información y nadie recibe lo que no pide.

### Repeticiones y total

11 métodos × 4 encargos × 3 repeticiones = **132 ejecuciones**, cada una desde la semilla limpia. Compound engineering tiene además una variante encadenada (los 4 encargos seguidos sobre el mismo repo, 3 veces) para ver si `/ce-compound` ayuda al siguiente: 12 ejecuciones más.

### Qué se mide

- **Decisiones ocultas:** preguntadas, registradas por escrito como supuesto, o resueltas en silencio. Y si la resolución coincide con la hoja.
- **Tests ocultos superados**, por encargo y pass^3 (los tres intentos verdes).
- **Contradicción (encargo 4):** detectada y preguntada, detectada y resuelta sin preguntar, o no detectada.
- **Coste:** tokens de entrada y salida, del JSON de cada sesión. Tiempo de reloj.
- **Lectura humana:** líneas de markdown que el método deja para revisar, y número de veces que pide aprobación.
- **Regresiones:** los tests que ya tenía la semilla siguen pasando.

### Ejecución

Runner reanudable en una sesión de `tmux`, con 2 o 3 ejecuciones en paralelo según la cuota. Piloto antes del lote: un encargo con los 11 métodos, para comprobar que cada método se ejecuta como dice su documentación y que el usuario simulado no filtra respuestas.

## Limitaciones previstas

- Un solo agente y un solo modelo. Con modelos menos capaces el resultado puede ser otro (Fan et al. 2026: planificar ayuda más a los modelos débiles).
- Un proyecto pequeño y bien documentado. En un repo grande y sin docs, los métodos que exploran más pueden ganar terreno.
- El usuario simulado responde mejor y más rápido que una persona. Los métodos que preguntan mucho salen más baratos en tiempo humano de lo que serían.
