Status: resolved

# 02: Orden `liquidar` de punta a punta, con emparejamiento voraz

**What to build:** Un miembro ejecuta `pnpm cuentas liquidar "<grupo>"` y ve los pagos propuestos que dejan las cuentas a cero, una línea por pago con el formato `Bea paga 3,33 € a Ana`, de mayor a menor importe (regla 15). Los saldos se calculan a partir de los gastos del grupo, en una función pura de saldos que es el único sitio donde entrarán los pagos más adelante. La liquidación es una función pura que recibe saldos y devuelve pagos propuestos `{ paga, recibe, centimos }` ya ordenados. En este ticket empareja de forma voraz: el que más debe paga al que más le deben, con empates por orden alfabético. Eso deja los saldos a cero pero en algunos casos propone un pago de más. El mínimo exacto llega en el ticket 03. Si no hay nada que pagar, sale `Las cuentas están a cero.` La orden nunca modifica el grupo. Detalle completo en `.scratch/liquidar/spec.md`. Vocabulario: `paga` y `recibe`, nunca `pagador` (ver `GLOSSARY.md`).

**Blocked by:** 01 (Llevar la lectura del grupo a código común de las órdenes)

**Status:** resolved

- [x] Escenario de la cena (10,00 € que paga Ana entre Ana, Bea y Carlos): la salida es exactamente `Bea paga 3,33 € a Ana` y `Carlos paga 3,33 € a Ana`, en ese orden, con código 0.
- [x] Las líneas van de mayor a menor importe. A igual importe, por quien paga y después por quien recibe, sin distinguir mayúsculas ni tildes (reglas 13 y 15). Se prueba a través de `ejecutar` y sobre la función de liquidación.
- [x] Quien paga siempre tiene saldo negativo, quien recibe siempre tiene saldo positivo, y los miembros con saldo cero no aparecen (regla 14).
- [x] Al aplicar los pagos propuestos a los saldos, todos quedan a cero. Con los mismos saldos, el resultado es siempre el mismo.
- [x] Un grupo sin gastos y un grupo con gastos que se compensan muestran exactamente `Las cuentas están a cero.` con código 0.
- [x] Un grupo inexistente da `No existe un grupo con el nombre "X".` con código 1. El nombre se reconoce aunque cambien las mayúsculas o las tildes.
- [x] Falta el grupo (`Falta el nombre del grupo.` y el uso), sobra un argumento (aviso de las comillas y el uso) y una opción desconocida dan código 1.
- [x] `pnpm cuentas ayuda` muestra `liquidar "<grupo>"` con la descripción "propone los pagos que dejan las cuentas a cero".
- [x] El fichero del grupo no cambia después de liquidar.
- [x] Todos los importes van en céntimos enteros.
- [x] `pnpm typecheck` y `pnpm test` pasan.

## Comments

- liquidar-02: hecho en la rama `liquidar-02`. Saldos en `src/dominio/saldos.ts` (único sitio donde entrarán los pagos), liquidación pura en `src/dominio/liquidacion.ts` y orden en `src/ordenes/liquidar.ts`, que reutiliza `leerGrupoParaOrden` y `falloDeUso`. Para el ticket 03: `liquidar` ya pasa por `dividirEnSubgrupos` (hoy devuelve un único subgrupo con todos los miembros con saldo, en orden alfabético) antes de `emparejar`; basta con sustituir esa función por la DP sobre subconjuntos. Tests: `tests/liquidar.test.ts` (a través de `ejecutar`) y `tests/liquidacion.test.ts` (función pura, con propiedades sobre 300 saldos aleatorios con semilla). El caso −6, −4, +4, +3, +3 queda para el 03.
