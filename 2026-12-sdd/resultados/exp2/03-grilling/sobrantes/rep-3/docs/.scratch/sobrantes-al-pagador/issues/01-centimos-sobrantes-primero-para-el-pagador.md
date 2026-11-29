Status: resolved

# 01: Los céntimos sobrantes, primero para el pagador

Spec: `.scratch/sobrantes-al-pagador/spec.md`. Regla 4 de `docs/domain-model.md`, que ya está actualizada.

**What to build:** cuando un miembro anota un gasto cuyo importe no se divide exacto entre los participantes, los céntimos sobrantes se reparten así:

- Si el pagador es participante, su parte lleva un céntimo sobrante. Los que quedan van de uno en uno, por orden alfabético (sin distinguir mayúsculas ni tildes), al resto de participantes.
- Si el pagador no es participante, no se lleva nada. Todos los sobrantes van de uno en uno por orden alfabético, como hasta ahora.

La salida de `gasto anotar` muestra las partes calculadas así, en orden alfabético y con el mismo formato que ahora. Como las partes se recalculan cada vez, la regla vale también para los gastos ya anotados.

**Blocked by:** None (can start immediately).


- [x] `gasto anotar` muestra estas partes, comprobadas a través de `ejecutar` con una carpeta temporal en `CUENTAS_DIR`:
  - [x] 10,00 € entre Ana, Bea y Carlos que paga Ana: Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €.
  - [x] 10,00 € entre Ana, Bea y Carlos que paga Carlos: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.
  - [x] 10,02 € entre Ángel, Bea, carlos y Dani que paga Dani: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €. Sustituye al resultado actual del escenario 2.
  - [x] 10,00 € entre Bea, Carlos y Dani que paga Ana (no participa): Bea 3,34 €, Carlos 3,33 € y Dani 3,33 €.
  - [x] 0,01 € entre Ana, Bea y Carlos que paga Bea: Ana 0,00 €, Bea 0,01 € y Carlos 0,00 €.
- [x] La función pura de reparto recibe el pagador y tiene tests para estos casos:
  - [x] el pagador participa y no va primero por orden alfabético;
  - [x] sobran varios céntimos;
  - [x] el pagador no participa;
  - [x] el pagador escrito con otras mayúsculas o tildes;
  - [x] el pagador es el único participante;
  - [x] un importe que se divide exacto.
- [x] El test de propiedad cubre el pagador dentro y fuera de los participantes y comprueba:
  - [x] que las partes suman el importe;
  - [x] que nadie recibe más de un céntimo de más;
  - [x] que, si el pagador participa y sobran céntimos, su parte es la mayor.
- [x] No cambian el formato de los datos guardados, la salida de `gasto anotar` ni los mensajes de error.
- [x] `pnpm typecheck` y `pnpm test` pasan.

## Comments

Resuelto en la rama `sobrantes-al-pagador`: 5c34614 (implementación con TDD) y d141a8b (correcciones de la revisión de código: salida exacta en los tests de la CLI, test de `--pagador` con otras mayúsculas o tildes, test de propiedad hasta 6 participantes y reparto más declarativo). `pnpm typecheck` y `pnpm test` (123 tests) pasan.
