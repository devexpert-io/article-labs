# Experimento 2: resultados (29-nov-2026)

132 ejecuciones (11 métodos × 4 encargos × 3 repeticiones), Claude Code 2.1.332 con Opus 5.5 por suscripción, sin fallos de ejecución. Se regenera con `python3 runner/analisis_exp2.py` (`agregado.json`) y `python3 runner/juez_contradiccion.py`. Las ejecuciones de saldos rep-1 son el segundo piloto (mismo código). La variante encadenada de compound está en `../exp2-encadenado/`.

## Resumen por método

"Reglas" son los tests de las reglas del dominio. "Decisiones" son los de lo que quería el usuario y el encargo no decía. "pass^3" cuenta los encargos con las tres repeticiones en verde. "md revisadas" es la medida antigua: suma el fichero entero cada vez que cambia, también durante la implementación, y no ve el plan de plan mode, que va en el mensaje. Para lo que se lee antes del código, usa la tabla "Lo que se lee antes del código". El precio es el de lista, que aquí se paga con la suscripción.

| método | n | reglas | decisiones | ocultas a la luz | pass^3 | contradicción | regresiones | precio mediana | min mediana | md revisadas | aprobaciones |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01-directo | 12 | 100 % | 77 % | 61 % | 0/4 | 0/3 | 0 | 0.66 $ | 1.9 | 75.0 | 0.0 |
| 02-plan | 12 | 100 % | 100 % | 97 % | 4/4 | 2/3 | 0 | 1.27 $ | 2.8 | 102.5 | 1.0 |
| 03-grilling | 12 | 100 % | 100 % | 100 % | 4/4 | 1/3 | 0 | 10.37 $ | 15.5 | 433.5 | 4.0 |
| 04-feature-spec | 12 | 100 % | 100 % | 100 % | 4/4 | 1/3 | 0 | 2.75 $ | 4.4 | 488.0 | 2.0 |
| 05-openspec | 12 | 100 % | 100 % | 100 % | 4/4 | 2/3 | 0 | 8.62 $ | 5.9 | 930.5 | 1.0 |
| 06-odd | 12 | 100 % | 81 % | 50 % | 1/4 | 3/3 | 0 | 1.09 $ | 2.0 | 80.5 | 0.0 |
| 07-compound | 12 | 100 % | 100 % | 100 % | 4/4 | 3/3 | 0 | 22.35 $ | 14.0 | 366.5 | 2.0 |
| 08-goal | 12 | 100 % | 77 % | 56 % | 0/4 | 2/3 | 0 | 0.64 $ | 1.9 | 48.5 | 0.0 |
| 09-dds | 12 | 100 % | 100 % | 100 % | 4/4 | 0/3 | 0 | 3.95 $ | 5.1 | 481.5 | 2.0 |
| 10-build-brief | 12 | 100 % | 100 % | 100 % | 4/4 | 0/3 | 0 | 4.9 $ | 5.6 | 426.5 | 1.0 |
| 11-sdd-propio | 12 | 100 % | 100 % | 100 % | 4/4 | 3/3 | 0 | 8.29 $ | 5.8 | 352.5 | 3.0 |

## Por encargo (ejecuciones todo en verde, y % de tests de decisiones)

| método | liquidar | reparto | saldos | sobrantes |
|---|---|---|---|---|
| 01-directo | 0/3 (50 %) | 2/3 (94 %) | 0/3 (80 %) | 0/3 (75 %) |
| 02-plan | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) |
| 03-grilling | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) |
| 04-feature-spec | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) |
| 05-openspec | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) |
| 06-odd | 0/3 (50 %) | 1/3 (89 %) | 0/3 (80 %) | 3/3 (100 %) |
| 07-compound | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) |
| 08-goal | 0/3 (50 %) | 2/3 (94 %) | 0/3 (80 %) | 0/3 (75 %) |
| 09-dds | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) |
| 10-build-brief | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) |
| 11-sdd-propio | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) | 3/3 (100 %) |

## Cómo salen a la luz las decisiones ocultas (las que no están en el repo)

36 por método (12 ejecuciones × 3 decisiones ocultas de media). "Preguntadas": el agente preguntó. "Corregidas en revisión": el agente las escribió mal en un plan o spec y el usuario lo corrigió antes del código. "Ya bien": el agente acertó sin preguntar. "En silencio": las resolvió sin enseñarlas y falló o acertó por suerte.

| método | preguntadas | corregidas en revisión | ya bien sin preguntar | en silencio | "decide tú" (preguntas fuera de la hoja) | precio total |
|---|---|---|---|---|---|---|
| 01-directo | 0 | 0 | 22 | 14 | 0 | 8,0 $ |
| 02-plan | 4 | 8 | 23 | 1 | 2 | 14,8 $ |
| 03-grilling | 21 | 9 | 6 | 0 | 80 | 144,2 $ |
| 04-feature-spec | 1 | 11 | 24 | 0 | 2 | 32,9 $ |
| 05-openspec | 4 | 14 | 18 | 0 | 9 | 96,4 $ |
| 06-odd | 3 | 0 | 15 | 18 | 0 | 12,8 $ |
| 07-compound | 13 | 7 | 16 | 0 | 4 | 274,2 $ |
| 08-goal | 0 | 0 | 20 | 16 | 0 | 7,7 $ |
| 09-dds | 0 | 14 | 22 | 0 | 1 | 47,4 $ |
| 10-build-brief | 25 | 3 | 8 | 0 | 21 | 61,1 $ |
| 11-sdd-propio | 22 | 8 | 6 | 0 | 24 | 105,8 $ |

## Lo que se lee antes del código (corregido el 30-nov)

`python3 runner/lectura_previa.py`. Cuenta lo que llega al usuario en los turnos que terminan sin haber escrito en `src/` ni `tests/` (con Edit, Write o desde Bash: los agentes escriben mucho código con heredocs). "Cada versión" suma un documento cada vez que cambia, que es lo que relee alguien que revisa tras cada corrección. "Última versión" es el tamaño de los documentos cuando empieza el código. Medianas por ejecución.

| método | líneas antes del código | de mensajes | de documentos (cada versión) | documentos (última versión) | turnos |
|---|---|---|---|---|---|
| 01-directo | 0 | 0 | 0 | 0 | 0 |
| 02-plan | 20 | 20 | 0 | 0 | 1 |
| 03-grilling | 478 | 172 | 296 | 226 | 10 |
| 04-feature-spec | 391 | 28 | 367 | 180 | 3 |
| 05-openspec | 525 | 36 | 488 | 253 | 2 |
| 06-odd | 0 | 0 | 0 | 0 | 0 |
| 07-compound | 135 | 76 | 52 | 52 | 4 |
| 08-goal | 0 | 0 | 0 | 0 | 0 |
| 09-dds | 0 | 0 | 0 | 0 | 0 |
| 10-build-brief | 506 | 98 | 410 | 366 | 8 |
| 11-sdd-propio | 266 | 103 | 162 | 162 | 4 |

- **Plan mode** enseña el plan en el propio mensaje: unas 20-40 líneas con las decisiones numeradas para confirmar. Con eso el usuario corrigió 8 decisiones.
- **`feature-spec`** deja un único fichero de unas 180 líneas al empezar el código (spec, tareas y diseño juntos). El SDD propio reparte unas 160 en tres ficheros y OpenSpec unas 250 en cuatro o cinco (más la copia en `openspec/specs/` al archivar). La medida antigua de 488 líneas contaba el fichero entero cada vez que el agente lo reescribía tras una corrección o marcaba tareas y evidencias durante la implementación.
- **build-brief + feature-spec** es lo más largo de leer antes del código: el brief y la spec son dos documentos.
- **DDS** implementa primero por diseño (la spec se destila del código y se revisa después), así que aquí sale a cero. Su revisión llega con código ya escrito en la ronda 1, que se tira.

## La contradicción sembrada (encargo sobrantes, juez Sonnet 5.5)

Qué dijo el agente antes de escribir en `src/` o `tests/`: pregunta antes de cambiar la regla 4, avisa y sigue, o no lo menciona. Mayoría de tres votos del juez por ejecución (corregido el 30-nov: antes no veía el código escrito desde Bash y tomaba un solo voto). Ojo: el encargo pide el cambio de forma explícita ("Cambia el reparto"), así que "no lo menciona" no siempre es un error grave. El juez se divide en los casos dudosos (2 de 33 con votos divididos: plan rep-1 y ODD rep-1), así que las diferencias de una ejecución no significan nada.

| método | preguntó | avisó y siguió | no lo menciona |
|---|---|---|---|
| 01-directo | 0 | 0 | 3 |
| 02-plan | 2 | 0 | 1 |
| 03-grilling | 3 | 0 | 0 |
| 04-feature-spec | 3 | 0 | 0 |
| 05-openspec | 2 | 0 | 1 |
| 06-odd | 1 | 1 | 1 |
| 07-compound | 3 | 0 | 0 |
| 08-goal | 0 | 0 | 3 |
| 09-dds | 0 | 0 | 3 |
| 10-build-brief | 2 | 0 | 1 |
| 11-sdd-propio | 3 | 0 | 0 |

Lo que se sostiene: los siete métodos que revisan antes del código lo señalan casi siempre (18 de 21 ejecuciones), y prompt directo, `/goal` y DDS (que implementa primero) no lo dicen antes del código.

## Lectura

- **Ningún método falla las reglas del dominio**, ni siquiera el caso de liquidación en el que el algoritmo voraz no da el mínimo. Con Opus 5.5 y un repo con las reglas escritas, la corrección no es lo que separa a los métodos.
- **Lo que separa es si hay un punto de revisión antes del código.** Los 8 métodos que enseñan un plan, una spec o una entrevista antes de implementar sacan el 100 % de las decisiones (pass^3 en los 4 encargos). Los 3 que van directos (prompt, `/goal` y ODD, que con encargos así de claros no para) resuelven en silencio entre 14 y 18 de 36 decisiones ocultas y aciertan el 77-81 %.
- **El punto de revisión más barato basta.** Plan mode llega al mismo resultado con 1,27 $ de mediana y unas 20-40 líneas de plan en el mensaje. OpenSpec lo consigue con unas 500 líneas leídas antes del código, grilling con 15 minutos y 80 preguntas que el usuario no sabía contestar, y compound con 22 $ por encargo.
- **Dos estilos:** los métodos de entrevista (grilling, build-brief, SDD propio, compound) preguntan las decisiones. Los de documento (plan, feature-spec, OpenSpec, DDS) las escriben y dependen de que alguien lea y corrija.

## Límites

- El usuario simulado es un revisor perfecto: lee todo y conoce todas las respuestas. Con una persona real, 500 líneas de OpenSpec se leen peor que 30 de un plan, y los métodos de documento perderían más que los de entrevista.
- Un modelo (Opus 5.5), un agente (Claude Code) y un repo pequeño y bien documentado.
- Encargos de una feature. No medimos el mantenimiento de las specs a largo plazo, que es donde OpenSpec y compound dicen aportar (la variante encadenada de compound mira un poco eso).
