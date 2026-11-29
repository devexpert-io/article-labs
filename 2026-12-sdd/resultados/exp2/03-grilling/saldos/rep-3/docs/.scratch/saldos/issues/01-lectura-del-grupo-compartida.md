# 01: Compartir la lectura del grupo entre órdenes

**What to build:** un ajuste previo que no cambia ningún comportamiento. Ahora mismo `gasto anotar` lee el grupo del almacén y convierte cada caso en su mensaje: el grupo no existe, el fichero no se puede leer o falla la lectura. Esa parte pasa a una pieza común de la capa de órdenes, para que `saldos` (y las órdenes que vengan) den los mismos mensajes sin duplicar código. Spec: `.scratch/saldos/spec.md`.

**Blocked by:** None (can start immediately)

**Status:** resolved

- [x] Existe una pieza común en la capa de órdenes que, a partir del nombre escrito, devuelve el grupo con sus gastos o un fallo con código 1. El fallo puede ser:
  - `No existe un grupo con el nombre "X".`, con el nombre normalizado.
  - `El grupo "X" no se puede leer: <motivo>.` cuando el fichero es ilegible o falla la lectura.
- [x] `gasto anotar` usa esa pieza y sus mensajes no cambian.
- [x] Los tests que ya existen pasan sin cambios.
- [x] La pieza no contiene reglas de dominio y no lee ficheros directamente; usa el almacén.
- [x] `pnpm typecheck` y `pnpm test` pasan.

## Comments

Resuelto en la rama de integración `saldos` (punta 899f8e8).
