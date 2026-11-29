Status: resolved

# 03: `gasto anotar --porcentajes`, de principio a fin

**What to build:** un miembro anota un gasto repartido por porcentajes con `--porcentajes Ana=50,Bea=30,Carlos=20`. Un porcentaje es un peso cuyos valores suman 100: se usan la misma lectura de la lista, el mismo reparto y el mismo campo `reparto` que con `--partes`, con `tipo: "porcentajes"`. Las tres formas de indicar participantes son excluyentes entre sí. La ayuda queda en su forma definitiva. Ver `.scratch/reparto-desigual/spec.md`.

**Blocked by:** 02 (`gasto anotar --partes`, de principio a fin)

**Status:** resolved

- [x] `--porcentajes Ana=50,Bea=30,Carlos=20` con 10,00 € sale con código 0 y el mensaje `... Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`
- [x] El JSON guardado tiene `reparto` con `tipo: "porcentajes"` y los porcentajes escritos.
- [x] `--porcentajes Ana=100` reparte todo el importe a Ana.
- [x] Errores con código 1, sin cambiar el fichero:
  - [x] `Los porcentajes suman 90 % y tienen que sumar 100 %.`, con la suma real.
  - [x] `El porcentaje de Ana tiene que ser un número entero, sin decimales: "33,5".`
  - [x] `El porcentaje de Ana tiene que ser mayor que cero. Si no participa, quítalo de la lista.`
  - [x] `"Ana" no tiene el formato Nombre=valor en --porcentajes.`
  - [x] Un nombre que no es miembro o repetido da los mismos mensajes que `--participantes`.
  - [x] `Usa solo una de --participantes, --porcentajes o --partes.`, con la línea `Uso:`, para cualquier combinación de dos o tres de ellas.
- [x] `leerGrupo` da el grupo por `ilegible` si un `reparto` de tipo `porcentajes` no suma 100.
- [x] En la ayuda, la descripción dice "anota un gasto y lo reparte entre sus participantes" y el uso es `gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]`.
- [x] `pnpm typecheck` y `pnpm test` pasan.
