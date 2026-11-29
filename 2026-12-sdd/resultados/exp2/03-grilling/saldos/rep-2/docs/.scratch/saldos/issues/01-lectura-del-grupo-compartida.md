Status: resolved

# 01: Sacar a un módulo compartido la lectura del grupo y sus errores

**What to build:** refactor previo para que la orden `saldos` lea el grupo y dé los mismos errores que `gasto anotar`. La parte de `gasto anotar` que lee un grupo, o devuelve su error, pasa a un módulo compartido de la capa de órdenes. Esos errores son: el grupo no existe, el fichero no se puede leer y falla la lectura. Para el usuario, `gasto anotar` se comporta exactamente igual que ahora. Ver `.scratch/saldos/spec.md`.

**Blocked by:** None (can start immediately)

**Status:** resolved

- [x] Hay un módulo compartido en la capa de órdenes que recibe la carpeta de datos y el nombre escrito del grupo, y devuelve el grupo leído o un `Resultado` de error con código 1.
- [x] Si el grupo no existe, el error es `No existe un grupo con el nombre "X".`, con el nombre normalizado.
- [x] Si el fichero es ilegible o falla la lectura, el error es `El grupo "X" no se puede leer: <motivo>.`
- [x] `gasto anotar` usa ese módulo y ya no repite esa lógica.
- [x] Los tests de `gasto anotar` siguen pasando sin cambios.
- [x] El módulo no contiene reglas de dominio y respeta la dirección de dependencias de `ARCHITECTURE.md`.
- [x] `pnpm typecheck` y `pnpm test` pasan.

## Comments

Resuelto en la rama `saldos`: commit cd0aad7. Los ajustes de la revisión van en 98c06ab: nombre normalizado en el error de lectura, `detalle` movido a `texto.ts` y la comprobación de posicionales en `uso.ts`.
