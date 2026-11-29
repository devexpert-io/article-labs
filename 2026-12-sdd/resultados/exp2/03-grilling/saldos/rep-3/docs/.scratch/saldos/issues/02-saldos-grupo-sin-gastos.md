# 02: `saldos` de punta a punta para un grupo sin gastos

**What to build:** la orden `pnpm cuentas saldos "<grupo>"` existe, aparece en la ayuda y muestra una línea por miembro con su nombre y su saldo. En este ticket solo se cubren grupos sin gastos, así que todos los saldos son `0,00 €`. Los errores ya funcionan como se acordó. Spec: `.scratch/saldos/spec.md`.

**Blocked by:** 01 (Compartir la lectura del grupo entre órdenes)

**Status:** resolved

- [x] `pnpm cuentas ayuda` muestra `saldos "<grupo>"` con la descripción "muestra el saldo de cada miembro".
- [x] En un grupo sin gastos salen todos los miembros con `0,00 €`, sin signo y con código 0.
- [x] Las líneas van por orden alfabético según la regla 13, sin distinguir mayúsculas ni tildes: "Ángel" va antes que "Bea" y "carlos" después.
- [x] Cada nombre se muestra tal como está guardado en el grupo y se rellena con espacios hasta el más largo. Detrás van dos espacios y el importe, para que los importes queden en columna.
- [x] La salida no tiene cabecera ni total.
- [x] Un fichero de grupo antiguo sin `gastos` se muestra con todos los saldos a cero, sin error.
- [x] El grupo se encuentra aunque el nombre se escriba con otras mayúsculas, tildes o espacios de sobra.
- [x] Errores, todos con código 1:
  - Falta el nombre: `Falta el nombre del grupo.` y la línea `Uso: pnpm cuentas saldos "<grupo>"`.
  - Sobra un argumento: `Sobra el argumento "…". Si el nombre del grupo tiene espacios, escríbelo entre comillas.` y la línea de uso.
  - Opción desconocida: el mensaje de la lectura de opciones y la línea de uso.
  - El grupo no existe: `No existe un grupo con el nombre "X".`
  - El fichero es ilegible: `El grupo "X" no se puede leer: <motivo>.`
- [x] Consultar los saldos no modifica el fichero del grupo.
- [x] Los tests pasan por `ejecutar`, con una carpeta temporal en `CUENTAS_DIR`, y comparan la salida completa.
- [x] `pnpm typecheck` y `pnpm test` pasan.

## Comments

Resuelto en la rama de integración `saldos` (punta 899f8e8).
