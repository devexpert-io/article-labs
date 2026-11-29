Status: resolved

# 01: Llevar la lectura del grupo a código común de las órdenes

**What to build:** Prefactor sin cambios de comportamiento. Leer un grupo para una orden (con sus tres errores: el grupo no existe, el grupo no se puede leer con su motivo, y una excepción al leer) y los textos de error auxiliares (fallo de uso con el uso de la orden, detalle de una excepción) salen de la orden `gasto anotar` a un módulo común de la capa de órdenes. `gasto anotar` los usa desde ahí. Así `liquidar` (ticket 02) da exactamente los mismos mensajes sin duplicar código. Spec: `.scratch/liquidar/spec.md`.

**Blocked by:** None (can start immediately)

**Status:** resolved

- [x] Existe un módulo común en la capa de órdenes que, a partir del nombre del grupo y la carpeta de datos, devuelve el grupo leído o el resultado de error (código 1) con el mensaje de siempre: `No existe un grupo con el nombre "X".` o `El grupo "X" no se puede leer: <motivo>.`
- [x] `gasto anotar` usa ese módulo y ya no tiene copias propias de esa lógica ni de los textos auxiliares de error.
- [x] Los tests de `gasto anotar` pasan sin modificarlos.
- [x] Se respetan las capas de `ARCHITECTURE.md`: el módulo común no contiene reglas de dominio.
- [x] `pnpm typecheck` y `pnpm test` pasan.

## Comments

- Hecho en la rama `liquidar-01`. Nuevo módulo `src/ordenes/lectura-de-grupo.ts` con `leerGrupoParaOrden(carpetaDeDatos, nombreDelGrupo)` (devuelve `{ ok: true, grupo }` o `{ ok: false, resultado }` con código 1 y los mensajes de siempre), `falloDeUso(mensaje, uso)` y `detalle(error)`. `gasto anotar` los usa y ya no tiene copias propias. Sin tests nuevos (el spec dice que no tiene costura propia): los 114 tests pasan sin cambios y `pnpm typecheck` está en verde. Añadido el módulo al diagrama de capas de `ARCHITECTURE.md`. `grupo crear` no se ha tocado.
