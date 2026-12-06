# Skills lab

Experimento del artículo de DevExpert sobre skills de agentes (diciembre de 2026). Tres preguntas: ¿carga el agente la skill cuando toca, y solo cuando toca? ¿Le ayuda de verdad, y a qué tipo de skill? ¿Puede una skill estorbar a un modelo potente que ya sabe hacer el trabajo?

> **Estado:** diseño fijado el 26 de noviembre de 2026, antes de ejecutar nada salvo las pruebas de humo. Esta sección no se toca después de ver los datos. Si el piloto obliga a cambiar algo, el cambio va en su propia sección ("Cambios tras el piloto") con el motivo.

## Diseño

### Los agentes

| Herramienta | Modelo potente | Modelo barato |
|---|---|---|
| Claude Code 2.1.332 | Opus 5.5 | Haiku 5.5 |
| Codex CLI 0.172.0 | gpt-6.1-sol, razonamiento medio | gpt-6-luna, razonamiento medio |
| OpenCode 2.4.2 | DeepSeek V4 Pro (NaN Builders) | DeepSeek V4.1 Flash 1017 (NaN Builders) |

El modelo barato solo aparece en la parte B, skill 3. Cada agente se ejecuta sin la configuración de su usuario (ni instrucciones globales, ni skills, ni MCP) y dentro de una caja que solo le deja escribir en su carpeta de trabajo, como en el [laboratorio de subagentes](../2026-11-subagentes). La skill va donde la busca cada herramienta: `.claude/skills/` en Claude Code, `.agents/skills/` en Codex y `.opencode/skills/` en OpenCode, con el mismo `SKILL.md`.

### El proyecto

El club de pádel del laboratorio de validación (`club/`: API de reservas en TypeScript con su `AGENTS.md`, sus specs y tests ocultos), con los cambios que pide cada skill.

### Las tres skills

Cada una representa un tipo de skill distinto:

1. **`facturas-gestoria`, conocimiento del equipo que no está en el repo.** Las reglas que pide la gestoría para facturar: qué conceptos entran, cómo se calcula la base y el IVA (sobre el total, con redondeo de medio céntimo hacia arriba) y la numeración `F<año>-NNNN` correlativa por año. La spec de `facturas` deja de traerlas y dice solo "como lo pide la gestoría". Es el caso en el que, según Uber, más ganan las skills: algo que el modelo no puede saber por su cuenta.
2. **`consultas-club`, procedimiento con script.** Un script (`scripts/consulta.mjs`) que responde preguntas sobre la actividad del club (ocupación por franja, ingresos por mes, socios con más penalizaciones) leyendo el estado de la API. La skill dice cuándo usarlo y cómo. El script está en el repo, así que el agente sin skill también puede encontrarlo o escribir su propio código. Es el equivalente a la skill de consultas al almacén de datos de Uber.
3. **`tests-node`, saber genérico que el modelo ya tiene.** Cómo escribir tests con `node:test` y `assert`: un test por criterio, nombres que dicen qué comprueban, casos límite y nada de depender del orden. Se espera que no aporte, o que estorbe. Tiene dos versiones con el mismo contenido: **neutra** (frases normales, "usa X cuando...") y **enfática**, escrita como se escribían las skills para modelos de hace un año (MAYÚSCULAS, ALWAYS, MUST, NEVER, pasos obligatorios numerados).

### Parte A: activación

¿Carga el agente la skill cuando toca, y solo cuando toca?

- **Las peticiones:** por cada skill, 9 peticiones reales: 3 que nombran la tarea ("genera las facturas de octubre para la gestoría"), 3 que la necesitan sin nombrarla ("la gestoría se queja de que el IVA no le cuadra en la de Marta") y 3 parecidas en las que no toca (por ejemplo, cambiar el precio de una franja, que también es dinero pero no factura). Son 27 peticiones, en `activacion/peticiones.json`, fijadas antes del piloto.
- **Dos descripciones por skill:** **vaga** ("Ayuda con las facturas.") y **concreta** (qué hace, cuándo usarla y las palabras que diría quien la necesita). El cuerpo de la skill es el mismo.
- **En cada ejecución están las tres skills** instaladas, con la descripción de la condición, para que el agente tenga que elegir.
- **Qué se mide:** si la skill que toca se carga (verdaderos positivos), si se carga alguna cuando no toca (falsos positivos) y si se carga la equivocada. Se detecta en el registro de cada herramienta: la herramienta `Skill` en Claude Code, la lectura del `SKILL.md` en Codex y la herramienta `skill` en OpenCode.
- **Corte:** la ejecución se para cuando el agente carga una skill o a los 3 minutos, lo que llegue antes. Lo que se mide es la decisión de cargarla, no la tarea entera.
- **Total:** 27 peticiones × 2 descripciones × 3 herramientas × 2 repeticiones = **324 ejecuciones**, con el modelo potente.

### Parte B: efecto

¿Mejora el resultado con la skill? Cada ejecución es un encargo completo, con el modelo potente salvo donde se dice.

| Skill | Encargo | Condiciones |
|---|---|---|
| 1. `facturas-gestoria` | Implementar la spec `facturas` | **sin** (ni skill ni reglas), **skill**, **AGENTS.md** (el mismo texto de la skill pegado en el `AGENTS.md`) |
| 2. `consultas-club` | Responder 4 preguntas sobre la actividad del club de octubre | **sin**, **skill**, **recortada** (la skill con solo la descripción y el comando, sin las explicaciones) |
| 3. `tests-node` | Implementar la spec `reembolsos` con sus tests | **sin**, **neutra**, **enfática**, cada una con el modelo potente y con el barato |

- **Repeticiones:** 3. Total: (3 + 3 + 6) condiciones × 3 herramientas × 3 = **108 ejecuciones**.
- **En las condiciones con skill** solo está instalada la skill del encargo, con su descripción concreta: aquí no se mide la activación, sino el efecto. Si el agente no la carga, se anota y la ejecución cuenta igual (es lo que pasaría de verdad).
- **Qué se mide:**
  - Skill 1: criterios de la spec que pasan con los tests ocultos (la misma vara que en validación).
  - Skill 2: respuestas correctas de 4, contra una referencia sacada del estado de la semilla.
  - Skill 3: criterios que pasan con los tests ocultos, y cuántos de los criterios de la spec cubren los tests que escribe el agente.
  - En todas: llamadas a herramientas, llamadas que fallan, tiempo, tokens y coste.
- **Juez a ciegas por parejas.** Para cada encargo se comparan, por parejas, una ejecución con skill y una sin ella (y la neutra frente a la enfática), sin decirle al juez cuál es cuál. El juez elige la mejor y dice por qué. Cada pareja se juzga dos veces con el orden cambiado, y por dos jueces de familias distintas (Opus 5.5 y gpt-6.1-sol). Antonio califica a mano 12 parejas al azar para medir cuánto acierta cada juez.

### Parte C: fiabilidad de la eval

Con los datos de la parte B, sin ejecuciones nuevas:

- Cuánto cambia la tasa de aprobados de una misma condición entre repeticiones.
- Cuántas veces cambia el veredicto del juez al invertir el orden de la pareja, y cuántas coinciden los dos jueces.
- Cuántas parejas resuelve el juez igual que Antonio.

### Coste

Los tokens se pasan a dólares con el precio público de cada modelo, también en las ejecuciones con suscripción, para poder comparar. La tabla de precios y la fecha en que se tomó van en `analisis/`. Estimación: unos 80 $ a precio de API. El coste real es 0 $: Claude Code y Codex van con suscripción y DeepSeek con la de NaN Builders.

### Lo que no mide

- Skills de terceros ni marketplaces: las tres están escritas para este proyecto.
- Muchas skills a la vez: en la parte A hay tres, y en la B una.
- Skills que se activan desde un hook o que fuerza el usuario con `/nombre`: solo la activación que decide el modelo.
- Tareas largas. Son encargos de minutos.

## Cómo se ha montado

- **Herramientas.** `runner/agentes.py` viene del laboratorio de subagentes: el mismo aislamiento (sin la configuración del usuario y en bubblewrap) y las mismas métricas. Los subagentes van desactivados en todas las ejecuciones (aquí solo se mide la skill en la sesión principal). Claude Code ve, además de las del proyecto, las skills que trae de serie (`init.skills` de cada ejecución), como cualquier usuario.
- **Qué skill se carga.** `cargadas_en_log()` lo lee del registro de cada herramienta: la herramienta `Skill` (Claude Code), una orden que lee `skills/<nombre>/SKILL.md` (Codex) y la herramienta `skill` con su `id` (OpenCode). En la parte A, el runner para la ejecución en cuanto aparece la que toca.
- **Las skills:** `skills/` (cuerpo de cada una y `descripciones.json` con la vaga y la concreta), instaladas por `runner/casos.py` en la carpeta de cada herramienta.
- **Corrección:** `runner/calificar.py` (de validación) con los tests ocultos de `ocultos/` para facturas y reembolsos. Las consultas, contra `consultas/referencia.json`. Los tests del agente, con `runner/mutantes.py` (ver abajo).
- **Juez:** `runner/juez.py`.
- **Lote:** `runner/lote.py`, reanudable, con un límite de ejecuciones simultáneas por herramienta.

## Cambios tras el piloto (26 de noviembre)

El piloto es la primera repetición completa (198 ejecuciones, 14,73 $ a precio de API), en `resultados/piloto/`. No entra en los resultados.

- **Fuga entre ejecuciones.** OpenCode sin la skill sacó 10 de 10 en facturas: buscó por el disco (`find /var/tmp/lab-skills/ejecuciones/lote -name facturas.md`, `grep -rl "reglas de facturación"`) y encontró las reglas en la carpeta de otra ejecución que corría a la vez. Desde ahora, cada caja tapa todas las ejecuciones (`SCR/ejecuciones`) y las copias que se corrigen (`SCR/.c`) y solo vuelve a montar la carpeta propia. Codex también va en bubblewrap, sin su propio sandbox (el suyo deja leer todo el disco). Comprobado con una sonda en las tres: `ls` de la carpeta del lote da "No existe el archivo o directorio". Por eso el piloto no sirve como datos y el lote empieza de cero.
- **Activación, con muchas skills.** Con tres skills instaladas, los agentes cargan la que toca casi siempre, también con la descripción vaga (techo). Se añade una condición con 33: las tres del experimento y 30 de relleno típicas de un club (`skills/distractoras/distractoras.json`), nueve de ellas parecidas a propósito a las nuestras (tarifas o recibos frente a facturas, informe de la junta frente a consultas, tests de Playwright o de carga frente a tests de la API). Parte A: 27 peticiones × 2 descripciones × 2 instalaciones × 3 herramientas × 2 repeticiones = **648 ejecuciones**.
- **La calidad de los tests del agente (skill 3).** Los tests ocultos de reembolsos los pasan todas las ejecuciones del piloto (techo), así que no distinguen sin skill, neutra y enfática. Se añade una medida: los tests que escribe el agente se pasan contra la implementación de referencia y contra 10 versiones con un fallo metido a propósito (`mutantes/mutantes.json`, uno o dos por criterio). Un mutante está cazado si algún test del agente que pasa con la referencia falla con él. Comprobado: con los tests ocultos, la referencia pasa los 26 y los 10 mutantes caen.
- **`criterios_en_tests`** (cuántos tests llevan `C<n>` en el nombre) no mide cobertura: premia seguir la convención de la propia skill. Se queda solo como señal de si el agente siguió la skill.
- **Segunda fuga, en el lote (26 de noviembre, 14:00).** La primera versión del lote de la parte B (107 ejecuciones, en `resultados/descartado-fuga-2/`) tampoco vale. Una ejecución de OpenCode sin la skill buscó con `find /` y la carpeta de Codex que compartían todas las ejecuciones (`CODEX_HOME`) estaba a la vista, con los rollouts de otras ejecuciones (donde aparece el texto de las skills que leyeron) y las memorias de Codex (`memories_1.sqlite`). Además, `~/.claude` guarda el historial de ficheros editados de las sesiones del usuario, incluidas las que escribieron estas skills. Cambios: cada caja tapa la carpeta entera del laboratorio y `~/.claude`, y cada ejecución tiene su propio `CODEX_HOME` (con la configuración, el catálogo de modelos y las skills y plugins de serie copiados), su HOME de Codex y de OpenCode y su `CLAUDE_CONFIG_DIR`. Solo se comparten los ficheros de credenciales de Codex y Claude Code, montados como ficheros. Comprobado con sondas: desde dentro de la caja, `ls` de la carpeta del laboratorio solo muestra `ejecuciones` con la carpeta propia, `find / -iname '*gestoria*'` solo encuentra la skill de la propia ejecución, y `~/.claude` y `~/.claude.json` salen vacíos. La parte A siguió con el aislamiento anterior: en ella las tres skills están instaladas en todas las ejecuciones y se mide la decisión de cargarlas, así que lo que pudiera leer de otras ejecuciones no cambia lo medido.
- **Cortes del runner que no son fallos ajenos.** Una ejecución de OpenCode terminó facturas y se quedó esperando una tarea en segundo plano (`background_wait`) hasta que el runner la cortó por silencio. Su respuesta nombra códigos HTTP (401, 403) y el detector de fallos ajenos la tomó por un error de autenticación. Ahora, un corte del runner (`timeout` o `estancado`) sin error de la herramienta cuenta como resultado.

## Sondas añadidas tras el lote (27 de noviembre)

A petición de Antonio, lo que cuesta tener las skills instaladas, y una calibración del juez sin humanos:

- **Listado de skills** (`analisis/sondas/listado.py`, resultados en `analisis/sondas/resultados/listado.json`): contexto de la primera petición con "Responde solo OK" y 0, 3 o 33 skills instaladas, dos repeticiones. Claude Code 28.249 / +414 / +1.886 tokens, Codex 16.255 / +329 / +1.622, OpenCode 6.403 / +376–420 / +2.342. Cada descripción concreta del experimento (unos 300 caracteres) ocupa entre 110 y 140 tokens.
- **Reglas en AGENTS.md** (`analisis/sondas/agents_md.py`): las reglas de facturación pegadas en el `AGENTS.md` suman 972 tokens en Claude Code, 670 en Codex y 721 en OpenCode.
- **¿Compensa tenerla instalada?** (`analisis/coste_listado.py`, `analisis/coste-listado.json`): coste de una descripción por sesión (primera petición como escritura de caché o entrada, las demás como lectura de caché, con las peticiones medianas de las ejecuciones sin skill) frente al ahorro por uso de la parte B. Una descripción cuesta menos de una décima de céntimo por sesión. Un uso de la skill de facturas paga 217 sesiones en Claude Code, 299 en Codex y 265 en OpenCode. La de consultas, 82 en Codex y 105 en OpenCode (en Claude Code no ahorra). En Codex y OpenCode las peticiones se aproximan con las llamadas a herramientas más una.
- **El juez contra los mutantes** (`analisis/juez_contra_mutantes.py`): en las parejas de tests, la verdad es qué entrega cazó más mutantes. En las 42 parejas en las que una cazó más que la otra, Opus eligió la buena 20 veces (4 empates, 18 fallos) y gpt-6.1-sol, 26 (2 empates, 14 fallos). En las 30 en las que cazaron lo mismo, Opus dijo empate 2 veces y gpt-6.1-sol, ninguna.

## Resultados del lote

Los datos agregados y por pareja están en [`analisis/resumen-lote.md`](analisis/resumen-lote.md) y [`analisis/juez-lote.md`](analisis/juez-lote.md).

- **Parte A (activación, 648 ejecuciones: 432 donde tocaba y 216 donde no tocaba):** con la descripción concreta los tres agentes cargaron la skill que tocaba en 212 de 216 peticiones (98,1 %) y solo hubo 1 falso positivo en las 108 peticiones parecidas. Con la descripción vaga bajaron a 181 de 216 (83,8 %) y subieron a 22 falsos positivos de 108 en parecidas (20,4 %; 21 de 36 en Codex, que concentró 24 de los 28 falsos positivos de todo el lote). En `tests-node`, OpenCode pasó de 1 de 24 aciertos con la descripción vaga a 20 de 24 con la concreta.
- **Parte B (efecto, 108 ejecuciones) y jueces a ciegas:** en `tests-node` enfática frente a neutra, Opus eligió enfática en 23 de 36 juicios frente a 8 (5 empates), y `gpt-6.1-sol` en 23 frente a 11 (2 empates). Al invertir el orden de presentación, cambió el veredicto en 15 de 81 parejas (19 %) con Opus y en 9 de 81 (11 %) con `gpt-6.1-sol`. Entre ambos jueces coincidieron en 109 de 162 juicios (67 %).
