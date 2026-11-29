Status: resolved

# 02: `gasto anotar --partes`

**What to build:** un miembro puede anotar un gasto repartido por partes con `--partes Ana=2,Bea=1`. Los participantes son los de la lista y cada uno tiene una proporción entera mayor que 0. El gasto guarda su reparto, el mensaje de confirmación muestra las partes en euros igual que con el reparto a partes iguales, y los ficheros antiguos siguen funcionando. Contrato completo (mensajes exactos, orden de validación, forma guardada) en `.scratch/reparto-desigual/spec.md`.

**Blocked by:** 01 (Reparto con pesos y mayor resto en el dominio)

**Status:** resolved

- [x] `gasto anotar "Piso Lavapiés" "Compra" --importe 1,00 --pagador Ana --partes Ana=1,Bea=2` termina con código 0 y la salida `... Partes: Ana 0,33 € y Bea 0,67 €.`
- [x] Los participantes son exactamente los de la lista, en el orden escrito. El pagador puede no estar entre ellos, y una lista de un solo participante (Ana=3) se admite.
- [x] Cada elemento se separa por el último `=` y se quitan los espacios de alrededor (`Ana = 2, Bea = 1` vale). Los nombres se resuelven sin mayúsculas ni tildes y se guardan como están en el grupo.
- [x] Errores con código 1 y sin guardar nada, en el orden de la spec:
  - [x] Sin `=`: `En --partes, "Ana" tiene que tener la forma Nombre=número.`
  - [x] Nombre vacío: `Hay un nombre vacío en --partes.`
  - [x] Valor vacío, 0, negativo o con decimales (33,5): `En --partes, el valor de Ana tiene que ser un número entero mayor que 0.`
  - [x] No miembro: `"X" no es miembro del grupo "G".`
  - [x] Repetido: `Ana aparece más de una vez en --partes.`
- [x] Combinar `--partes` con `--participantes` es un error de uso con código 1: `Indica solo una de las opciones --participantes, --porcentajes y --partes.`, seguido de la línea de uso.
- [x] El gasto se guarda con `reparto` (`tipo: "partes"` y `valores` por participante). Los gastos a partes iguales se siguen guardando sin `reparto`.
- [x] Hay una única función del dominio que da las partes de un gasto guardado, con o sin `reparto`, y la usa el mensaje de confirmación.
- [x] Al leer un grupo, un `reparto` de tipo partes inválido hace el fichero ilegible con su motivo: valores que no coinciden con los participantes, o que no son enteros mayores que 0. Un fichero antiguo sin `reparto` se lee como antes y admite gastos nuevos.
- [x] El uso y la ayuda muestran `--partes`.
- [x] Todos los tests van por `ejecutar` con una carpeta temporal en `CUENTAS_DIR`. `pnpm typecheck` y `pnpm test` pasan.

## Comments

Resuelto en la rama `reparto-desigual`: commit ed85556, con las correcciones de la revisión de código en 7b232cb.
