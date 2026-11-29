Status: resolved

# 01: Compartir la lectura del grupo entre órdenes

**What to build:** un prefactor sin cambios de comportamiento. Hoy `gasto anotar` lee el grupo del almacén y redacta por su cuenta los errores de lectura. Esa parte pasa a un sitio común de la capa de órdenes, para que `saldos` (y las órdenes futuras) la reutilicen en lugar de copiarla. La salida y los códigos de `gasto anotar` no cambian en ningún caso. Especificación: `.scratch/saldos/spec.md`.

**Blocked by:** None (can start immediately)

**Status:** resolved

- [x] Hay una única pieza común en la capa de órdenes que, dado el nombre que escribió el usuario, devuelve el grupo con sus gastos o un fallo con su mensaje. Cubre tres errores:
  - el grupo no existe: `No existe un grupo con el nombre "<nombre normalizado>".`;
  - el fichero es ilegible: `El grupo "<nombre normalizado>" no se puede leer: <motivo>.`;
  - un error inesperado al leer: `El grupo "<nombre normalizado>" no se puede leer: <detalle>.`
- [x] `gasto anotar` usa esa pieza y ya no tiene su propia copia de esa lógica.
- [x] Los tests de `gasto anotar` pasan sin modificarlos.
- [x] La pieza no contiene reglas de dominio y no lanza excepciones por errores del usuario.
- [x] `pnpm typecheck` y `pnpm test` pasan.
