# Compound engineering encadenado (29-nov-2026)

Los 4 encargos seguidos sobre el mismo repo (saldos, reparto, liquidar y sobrantes), 3 cadenas, para ver si lo que guarda `/ce-compound` ayuda al encargo siguiente. `python3 runner/exp2.py encadenado 1 2 3`.

| | ejecuciones | todo en verde | precio de lista total | minutos (mediana) |
|---|---|---|---|---|
| Independiente (exp2) | 12 | 12/12 | 83,3 $ | 14,0 |
| Encadenado | 12 | 12/12 | 92,8 $ | 12,6 |

- **`/ce-compound` no guardó ninguna lección en las 12 ejecuciones.** Su criterio es apuntar solo lo que no se puede recuperar del código, los tests o la documentación, y en un repo así de documentado nunca lo superó (sus respuestas están en el `turno-*.json` del paso `/ce-compound` de cada ejecución). Lo que sí se acumula son los planes de `/ce-plan` en `docs/plans/`.
- Sin lecciones, encadenar no cambia el resultado y cuesta algo más (92,8 $ frente a 83,3 $, un 11 %), porque cada encargo parte de un repo con más planes en `docs/plans/` que leer. Coste corregido el 30-nov (ver el README de exp2).

Incidencias (repetidas, las originales en `/var/tmp/lab-sdd/descartadas/`):
- Cadenas 1 y 3: la sesión OAuth de la suscripción caducó en mitad de un turno (`Failed to authenticate: OAuth session expired and could not be refreshed`). La cadena seguía sobre el repo roto, así que se repitieron desde ese encargo. Ahora la cadena se para si un turno acaba con error.
- Cadena 3: el kernel mató la sesión por falta de memoria a las 19:38 (14 GB, compound lanza subagentes y tests a la vez). Se repitió entera, sin nada más en paralelo.
- Cadena 2, reparto: `/ce-work` terminó el trabajo ("Ready to merge") y se quedó esperando un CI inexistente con `ScheduleWakeup`. El runner lo cortó por silencio. El resultado vale tal cual (10/10 tests ocultos).
