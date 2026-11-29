Status: resolved

# 01: Lectura común del grupo

**Qué construir:** un helper de la capa de órdenes que lee un grupo por su nombre y devuelve el grupo, o el resultado de error listo para devolver con código 1. `gasto anotar` pasa a usarlo y la orden `liquidar` lo usará después. Desde fuera no cambia nada: es un prefactor para que `liquidar` no copie la lectura del grupo y sus mensajes.

**Bloqueado por:** nada, puede empezar ya.

**Status:** resolved

- [x] El helper devuelve el grupo leído, o un error de código 1 con estos mensajes:
  - si no existe, `No existe un grupo con el nombre "X".`, con el nombre normalizado;
  - si es ilegible, `El grupo "X" no se puede leer: <motivo>.`;
  - si hay un error del sistema al leer, `El grupo "X" no se puede leer: <detalle>.`, como ahora.
- [x] `gasto anotar` usa el helper y conserva exactamente sus mensajes y códigos.
- [x] Los tests de `gasto anotar` pasan sin cambios.
- [x] `pnpm typecheck` y `pnpm test` pasan.

## Answer

Nuevo helper `leerGrupoDeOrden(contexto, nombre)` en `src/ordenes/leer-grupo.ts`: devuelve `{ ok: true, grupo }` o `{ ok: false, resultado }` con código 1 y los tres mensajes de antes (no existe y ilegible con el nombre normalizado; error del sistema con el nombre tal cual, como ya hacía `gasto anotar`). `gasto anotar` lo usa y su `detalle` local pasa a `detalleDeError` en `src/ordenes/texto.ts` para que lo compartan. Los tests de `gasto anotar` pasan sin tocarlos.
