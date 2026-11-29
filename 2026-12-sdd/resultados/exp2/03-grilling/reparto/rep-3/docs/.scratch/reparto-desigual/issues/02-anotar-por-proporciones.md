Status: resolved
Blocked by: 01

# 02: Anotar un gasto por proporciones (`--partes`)

**What to build:** un miembro puede anotar `gasto anotar "<grupo>" "<concepto>" --importe 10,00 --pagador Ana --partes Ana=2,Bea=1`. Los participantes son los miembros de la lista, cada uno con su **proporción** (término del glosario; la opción de la CLI se sigue llamando `--partes`). La confirmación muestra las partes en euros con el mismo formato y orden alfabético que hoy. El gasto guarda su `reparto` en el fichero, y las partes se recalculan siempre a partir de él. Spec: `.scratch/reparto-desigual/spec.md`.

**Blocked by:** 01 (Regla general de reparto por el mayor resto).

- [x] `--partes Ana=2,Bea=1` con 10,00 € anota el gasto y confirma «… Partes: Ana 6,67 € y Bea 3,33 €.» con código 0.
- [x] Los nombres se resuelven sin distinguir mayúsculas ni tildes (`ana=2`). Un nombre que no es miembro, uno repetido o uno vacío dan los mismos errores que `--participantes`.
- [x] El pagador puede no estar en la lista. Vale un solo participante (`Ana=3`).
- [x] Errores, todos con código 1 y sin cambiar el fichero:
  - [x] Entrada sin `=` o sin valor: «Falta la proporción de "Ana" en --partes. Escríbelo así: Ana=2.»
  - [x] Entrada que es solo un número (`Ana=2,5`): «Las proporciones tienen que ser números enteros, sin decimales.»
  - [x] Valor 0, negativo, decimal, que no es un número o que pasa de 1000: «La proporción de Ana tiene que ser un número entero entre 1 y 1000: "0".»
  - [x] `--partes` junto con `--participantes`: error de uso, con la línea de uso: «Usa solo una de estas opciones: --participantes, --porcentajes o --partes.»
- [x] En el fichero, el gasto guarda `participantes` y `reparto` (`tipo: "partes"` y `valores` como lista de `miembro`/`valor`). Un gasto a partes iguales no guarda `reparto`.
- [x] Un fichero antiguo cuyos gastos no tienen `reparto` se sigue leyendo como reparto a partes iguales.
- [x] La lectura del grupo lo marca como ilegible, con el motivo, si el `reparto` tiene un tipo desconocido, valores no enteros o fuera de rango, o miembros que no coinciden con `participantes`.
- [x] El uso y la ayuda de `gasto anotar` mencionan `--partes`.
- [x] `ARCHITECTURE.md` documenta el campo `reparto` en el formato del fichero y que las partes se recalculan con la función general de reparto.
- [x] Tests a través de `ejecutar`, con una carpeta temporal en `CUENTAS_DIR`. `pnpm typecheck` y `pnpm test` pasan.
