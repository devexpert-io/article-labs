Status: resolved

# 02: Orden `liquidar` de punta a punta, con un solo subgrupo

**Qué construir:** la orden `liquidar "<grupo>"`, que muestra los pagos propuestos para dejar las cuentas a cero. Hay una línea por pago, con el formato `Bea paga 3,33 € a Ana`. La orden no cambia nada del grupo.

En este ticket todos los miembros con saldo distinto de cero se tratan como un solo subgrupo: el que más debe paga al que más le deben, y se repite. La partición en varios subgrupos para llegar al mínimo es el ticket 03. Ver `.scratch/liquidar/spec.md` y las reglas 8, 9, 13 y 15 de `docs/domain-model.md`.

**Bloqueado por:** 01 (Lectura común del grupo).

**Status:** resolved

- [x] **Saldos.** Una función pura del dominio calcula el saldo de cada miembro a partir de los gastos y de una lista de pagos (regla 8). La orden le pasa una lista vacía. El almacén no cambia.
- [x] **Liquidación.** Una función pura del dominio recibe los saldos y devuelve los pagos propuestos, en céntimos enteros:
  - el que más debe paga al que más le deben lo que haga falta para que uno de los dos quede a cero, y se repite;
  - los empates de saldo se deciden por orden alfabético (regla 13).
- [x] **Orden de las líneas (regla 15).** De mayor a menor importe; con el mismo importe, por quien paga, y si también coincide, por quien recibe.
- [x] **Cena.** Ana paga 10,00 € entre Ana, Bea y Carlos. La salida es `Bea paga 3,33 € a Ana` y `Carlos paga 3,33 € a Ana`, con código 0.
- [x] **Mismo importe y mismo pagador.** Ana paga 5,00 € con participante Carlos y Bea paga 5,00 € con participante Carlos. La salida es `Carlos paga 5,00 € a Ana` y luego `Carlos paga 5,00 € a Bea`.
- [x] **Cuentas a cero.** Con un grupo sin gastos, y con gastos que se compensan, sale exactamente `Las cuentas están a cero.` con código 0.
- [x] **No cambia nada.** El fichero del grupo tiene los mismos bytes antes y después de `liquidar`.
- [x] **Nombre del grupo.** El grupo se encuentra aunque se escriba con otras mayúsculas, tildes o espacios, y los miembros salen como están guardados.
- [x] **Errores, todos con código 1.** Los que llevan "Uso:" añaden la línea `Uso: pnpm cuentas liquidar "<grupo>"`.
  - El grupo no existe: `No existe un grupo con el nombre "X".`
  - Grupo ilegible: el mensaje con el motivo.
  - Falta el grupo: `Falta el nombre del grupo.` + "Uso:".
  - Argumento que sobra: `Sobra el argumento "Y". Si el nombre del grupo tiene espacios, escríbelo entre comillas.` + "Uso:".
  - Opción desconocida + "Uso:".
- [x] **Ayuda.** `ayuda` muestra `liquidar "<grupo>"` con la descripción "propone los pagos que dejan las cuentas a cero".
- [x] **Pruebas.** Todo se prueba a través de `ejecutar`, con una carpeta temporal en `CUENTAS_DIR`. `pnpm typecheck` y `pnpm test` pasan.

## Answer

Hecho. `src/dominio/saldo.ts` (`calcularSaldos(grupo, pagos)` y el tipo `Pago`), `src/dominio/liquidacion.ts` (`liquidar(saldos)`) y la orden `src/ordenes/liquidar.ts`, con su fila en `src/cli.ts`. `liquidar` compone tres piezas: `partirEnSubgrupos` (de momento un solo subgrupo con todos los saldos distintos de cero), `pagosDeSubgrupo` (el que más debe paga al que más le deben, con desempate alfabético) y `ordenarPagos` (regla 15). El ticket 03 solo tiene que reescribir `partirEnSubgrupos`. Tests en `tests/liquidar.test.ts`, todos a través de `ejecutar`.
