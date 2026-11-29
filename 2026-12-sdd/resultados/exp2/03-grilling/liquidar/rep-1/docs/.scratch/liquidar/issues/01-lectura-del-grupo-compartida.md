Status: resolved

# 01: Prefactor: lectura del grupo compartida por las órdenes

**What to build:** las órdenes que trabajan sobre un grupo que ya existe lo leen de una sola forma común, con los mismos mensajes de error. Hoy esa lectura vive dentro de `gasto anotar`; se saca a una función de la capa de órdenes para que `liquidar` la reutilice. Para el miembro no cambia nada.

**Blocked by:** None (can start immediately).

**Status:** resolved

Especificación: `.scratch/liquidar/spec.md`.

- [ ] Hay una función común en la capa de órdenes que, a partir de la carpeta de datos y el nombre del grupo, devuelve el grupo con sus gastos o el `Resultado` de error ya redactado.
- [ ] Los mensajes no cambian: `No existe un grupo con el nombre "X".` (nombre normalizado), el de grupo ilegible con su motivo y el de error al leer.
- [ ] `gasto anotar` usa la función común y ya no tiene su propia copia de esa lógica.
- [ ] La función no contiene reglas de dominio (`ARCHITECTURE.md`).
- [ ] Los tests actuales pasan sin modificarlos; `pnpm typecheck` y `pnpm test` en verde.
