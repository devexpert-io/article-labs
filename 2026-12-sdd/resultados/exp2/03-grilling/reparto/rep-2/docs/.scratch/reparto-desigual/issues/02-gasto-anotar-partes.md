Status: resolved

# 02: `gasto anotar --partes`, de principio a fin

**What to build:** un miembro anota un gasto repartido por partes con `--partes Ana=2,Bea=1`. En el dominio, el número de cada participante se llama Peso. Los participantes son los de la lista, en el orden escrito. La confirmación es la misma que con el reparto a partes iguales. El gasto se guarda con un campo `reparto: { "tipo": "partes", "pesos": { "Ana": 2, "Bea": 1 } }`, y los gastos sin `reparto` se siguen repartiendo a partes iguales entre sus `participantes`. Ver `.scratch/reparto-desigual/spec.md` (Implementation Decisions) para la lectura de la lista y los textos exactos.

**Blocked by:** 01 (Reparto por pesos en el dominio)

**Status:** resolved

- [x] `--partes Ana=1,Bea=2` con 1,00 € anota el gasto, sale con código 0 y el mensaje `... Partes: Ana 0,33 € y Bea 0,67 €.`
- [x] El JSON guardado tiene `participantes` en el orden escrito y `reparto` con `tipo: "partes"` y los pesos.
- [x] Los nombres se resuelven sin mayúsculas ni tildes y se guardan como están en el grupo. Se permiten espacios alrededor de los nombres y de los números. `050` vale 50.
- [x] Quien no está en la lista no participa. El pagador puede no estar en la lista. Un solo participante se lleva todo el importe.
- [x] Errores con código 1, sin cambiar el fichero:
  - [x] `"Ana" no tiene el formato Nombre=valor en --partes.`, para un elemento sin `=` o con el nombre o el valor vacíos.
  - [x] `La parte de Ana tiene que ser un número entero, sin decimales: "1,5".`
  - [x] `La parte de Ana tiene que ser mayor que cero. Si no participa, quítalo de la lista.`
  - [x] Un nombre que no es miembro o repetido da los mismos mensajes que `--participantes`.
  - [x] `Las partes son demasiado grandes. Usa números más pequeños con la misma proporción.`, si `importe × suma de pesos` no es un entero seguro.
  - [x] `Usa solo una de --participantes, --porcentajes o --partes.`, con la línea `Uso:`, si `--partes` viene junto con `--participantes`.
- [x] `leerGrupo` acepta un gasto con `reparto` y da el grupo por `ilegible` si `reparto` no es un objeto con `tipo` válido, si los nombres de `pesos` no coinciden exactamente con `participantes` o si algún peso no es un entero mayor que cero.
- [x] Un fichero de antes, sin `reparto`, se sigue leyendo y anotando como siempre.
- [x] La ayuda muestra `--partes` en el uso de `gasto anotar`.
- [x] `ARCHITECTURE.md` describe el campo `reparto` del gasto.
- [x] `pnpm typecheck` y `pnpm test` pasan.
