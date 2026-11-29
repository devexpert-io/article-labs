Status: resolved

# 02: `saldos` muestra el saldo de cada miembro, ordenado

**What to build:** `pnpm cuentas saldos "<grupo>"` muestra una cabecera con el nombre del grupo y una línea por miembro con su nombre y su saldo. Por ahora el saldo solo cuenta los gastos: lo que el miembro ha pagado en gastos menos sus partes (regla 8, sin la parte de los pagos). Las líneas van de mayor a menor saldo y, si dos son iguales, por orden alfabético (regla 14). Es el camino completo, de una función pura del dominio a la salida de la CLI. Especificación: `.scratch/saldos/spec.md`.

**Blocked by:** 01 (Compartir la lectura del grupo entre órdenes)

**Status:** resolved

- [x] Una función pura del dominio recibe un grupo con sus gastos y devuelve una entrada por miembro (nombre y saldo en céntimos enteros), ya ordenada según la regla 14. Reutiliza el reparto a partes iguales y la comparación de nombres. Queda preparada para sumar los pagos cuando existan.
- [x] Tests del dominio:
  - la cena de 10,00 € que paga Ana entre Ana, Bea y Carlos: Ana +666, Bea -333 y Carlos -333;
  - el taxi que paga Bea solo entre Bea y Carlos: el saldo de Ana no cambia;
  - el pagador que no participa;
  - el gasto de un solo participante que es el propio pagador;
  - el grupo sin gastos, con todos a cero;
  - los saldos suman cero (regla 9) con céntimos sobrantes;
  - un empate en el orden que solo se deshace sin mayúsculas ni tildes.
- [x] La orden `saldos` es una sola palabra con un argumento posicional. Usa la lectura del grupo común del ticket 01 y no escribe nada en la carpeta de datos.
- [x] La salida es `Saldos de "<nombre guardado del grupo>":` y después una línea por miembro:
  - el nombre tal como se guardó, rellenado con espacios hasta el más largo, dos espacios y el importe alineado a la derecha;
  - `+` delante de los positivos, `-` delante de los negativos y `0,00 €` sin signo.
- [x] Un grupo sin gastos (también uno guardado antes de que existieran los gastos) muestra a todos los miembros con `0,00 €`, por orden alfabético.
- [x] El nombre del grupo se encuentra aunque se escriba con otras mayúsculas, sin tildes o con espacios de sobra.
- [x] La ayuda muestra `saldos "<grupo>"` con la descripción "muestra el saldo de cada miembro".
- [x] Tests a través de `ejecutar`, con `CUENTAS_DIR` temporal y datos preparados con `grupo crear` y `gasto anotar`:
  - la salida exacta del ejemplo de la cena;
  - un caso en que el orden por saldo no coincide con el alfabético;
  - el grupo sin gastos;
  - el nombre del grupo escrito de otra manera;
  - la línea en la ayuda;
  - el fichero del grupo sin cambios después de consultar.
- [x] La regla 14 de `docs/domain-model.md` coincide con lo implementado.
- [x] `pnpm typecheck` y `pnpm test` pasan.
