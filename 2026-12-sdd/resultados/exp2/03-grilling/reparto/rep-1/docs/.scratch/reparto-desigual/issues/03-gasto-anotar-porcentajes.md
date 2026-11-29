Status: resolved

# 03: `gasto anotar --porcentajes`

**What to build:** un miembro puede anotar un gasto repartido por porcentajes con `--porcentajes Ana=50,Bea=30,Carlos=20`. Los participantes son los de la lista y cada uno tiene un porcentaje entero mayor que 0; entre todos suman exactamente 100 %. Reutiliza la lectura de la lista, el reparto guardado y el mensaje de confirmación del ticket 02. Contrato completo en `.scratch/reparto-desigual/spec.md`.

**Blocked by:** 02 (`gasto anotar --partes`)

**Status:** resolved

- [x] `--porcentajes Ana=50,Bea=30,Carlos=20` con 10,00 € termina con código 0 y la salida `... Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`
- [x] Los céntimos sobrantes van al mayor resto y, si hay empate, por orden alfabético, igual que en el reparto por partes.
- [x] Los errores de formato, valor, nombre vacío, no miembro y repetido son los mismos del ticket 02, pero nombrando `--porcentajes`. Por ejemplo: `En --porcentajes, el valor de Ana tiene que ser un número entero mayor que 0.`
- [x] Si no suman 100: `Los porcentajes suman 90 % y tienen que sumar 100 %.`, con código 1 y sin guardar nada. Se comprueba después de validar cada elemento y los nombres.
- [x] Una lista de un solo participante con `Ana=100` se admite.
- [x] Combinar dos o tres de `--participantes`, `--porcentajes` y `--partes` es un error de uso con código 1: `Indica solo una de las opciones --participantes, --porcentajes y --partes.`
- [x] El gasto se guarda con `reparto` (`tipo: "porcentajes"` y `valores`). Al leer, un `reparto` de porcentajes que no suma 100, o que es inválido por cualquier otro motivo, hace el fichero ilegible con su motivo.
- [x] El uso muestra `[--participantes Ana,Bea | --porcentajes Ana=50,Bea=50 | --partes Ana=2,Bea=1]` y la descripción de la orden es "anota un gasto repartido a partes iguales, por porcentajes o por partes".
- [x] Todos los tests van por `ejecutar` con una carpeta temporal en `CUENTAS_DIR`. `pnpm typecheck` y `pnpm test` pasan.

## Comments

Resuelto en la rama `reparto-desigual`: commit 3ebbc99, con las correcciones de la revisión de código en 7b232cb.
