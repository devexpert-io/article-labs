# Experimento 1: resultados (29-nov-2026)

Tres generaciones de `sdd-propose`, `sdd-apply` y `sdd-archive` con el prompt maestro de Nino (`../../prompts/prompt-maestro-sdd.md`), cada una en una sesión limpia de Claude Code 2.1.332 con Opus 5.5, por suscripción, sobre la semilla. Tabla completa: `python3 runner/analisis_exp1.py` (y `comparacion.json`).

| | gen-1 | gen-2 | gen-3 | feature-spec |
|---|---|---|---|---|
| Líneas de las skills | 439 | 391 | 302 | 118 (una skill) |
| Palabras | 4135 | 4191 | 3476 | 967 |
| Ficheros que deja cada feature | 3 | 3 | 3 | 1 |
| Tiempo | 129 s | 126 s | 114 s | |
| Tokens de salida | 14.222 | 14.108 | 12.209 | |
| Coste a precio de lista (pagado con suscripción) | 0,78 $ | 0,57 $ | 0,53 $ | |
| Preguntas antes de generar | 0 | 0 | 0 | |
| Ficheros tocados fuera de las tres skills | 0 | 0 | 0 | |

## Qué cambia y qué no

- **Lo que no cambia:** el procedimiento de las tres sigue el del prompt paso a paso. Las tres propose hacen la entrevista de "3 a 5 preguntas agrupadas en un solo mensaje" solo si falta información esencial, las tres apply resumen y esperan confirmación, implementan todas las tareas de una vez y piden la validación funcional al final, y las tres archive se paran con tareas pendientes. Todas usan `pnpm typecheck` y `pnpm test` (salvo la propose de gen-2, que no los nombra) y dicen que no hay lint.
- **Lo que cambia:** la longitud (gen-3 tiene un 31 % menos de líneas que gen-1) y los añadidos que el prompt no pide: gen-1 y gen-3 meten una sección de alcance en `spec.md` ("Fuera de alcance", "Alcance") y gen-1 una de comprobaciones en `design.md`. gen-2 numera las decisiones de `design.md` (D1, D2… con el requisito al que afectan) y obliga a volver a la entrevista si una decisión no sale del repo ni del usuario.
- **Conclusión para el artículo:** con un prompt tan detallado como el de Nino, generar tu propio SDD es barato (dos minutos) y reproducible en lo que importa. La variación está en la forma, no en el flujo.

## La generación congelada como método 11

**gen-2**, elegida con una regla fijada antes de mirar el contenido: la generación mediana en líneas totales, para que el método 11 represente lo que le saldría a un alumno y no la mejor de tres. Copiada en `../../metodos/11-sdd-propio/.agents/skills/`.
