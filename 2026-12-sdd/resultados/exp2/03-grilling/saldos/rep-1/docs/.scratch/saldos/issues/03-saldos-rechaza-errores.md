Status: resolved

# 03: `saldos` rechaza un uso incorrecto y los grupos que no puede leer

**What to build:** cuando `saldos` se usa mal o el grupo no se puede leer, la orden termina con código 1 y un mensaje claro en español, sin lanzar excepciones. Especificación: `.scratch/saldos/spec.md`.

**Blocked by:** 02 (`saldos` muestra el saldo de cada miembro, ordenado)

**Status:** resolved

- [x] Sin grupo: `Falta el nombre del grupo.` y en la línea siguiente `Uso: pnpm cuentas saldos "<grupo>"`.
- [x] Con un argumento de más: `Sobra el argumento "X". Si el nombre del grupo tiene espacios, escríbelo entre comillas.` y el uso.
- [x] Con cualquier opción (por ejemplo `--importe 3`): el mensaje de la lectura de argumentos común y el uso.
- [x] Un grupo que no existe: `No existe un grupo con el nombre "<nombre normalizado>".`
- [x] Un fichero de grupo ilegible: `El grupo "<nombre normalizado>" no se puede leer: <motivo>.`
- [x] Todos los casos devuelven código 1 y se prueban a través de `ejecutar`, con `CUENTAS_DIR` temporal.
- [x] `pnpm typecheck` y `pnpm test` pasan.
