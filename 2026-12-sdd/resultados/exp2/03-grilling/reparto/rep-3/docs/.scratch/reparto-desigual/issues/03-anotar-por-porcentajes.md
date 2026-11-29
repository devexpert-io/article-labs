Status: resolved
Blocked by: 02

# 03: Anotar un gasto por porcentajes (`--porcentajes`)

**What to build:** un miembro puede anotar `gasto anotar "<grupo>" "<concepto>" --importe 10,00 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20`. Los participantes son los miembros de la lista. Los porcentajes se reparten con la misma regla del mayor resto, como proporciones que suman 100. La confirmación muestra las partes en euros igual que hoy. Solo se puede usar una de `--participantes`, `--porcentajes` y `--partes`. Spec: `.scratch/reparto-desigual/spec.md`.

**Blocked by:** 02 (Anotar un gasto por proporciones), porque reutiliza la lectura de las entradas, el campo `reparto` y su validación.

- [x] `--porcentajes Ana=50,Bea=30,Carlos=20` con 10,00 € confirma «… Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.» con código 0.
- [x] Nombres, pagador fuera de la lista y un solo participante (`Ana=100`) funcionan igual que con `--partes`.
- [x] Errores, todos con código 1 y sin cambiar el fichero:
  - [x] Suma distinta de 100: «Los porcentajes suman 90 % y tienen que sumar 100 %.»
  - [x] `Ana=33,5`: «Los porcentajes tienen que ser números enteros, sin decimales.»
  - [x] Valor 0, negativo, decimal, con `%` o que no es un número: «El porcentaje de Ana tiene que ser un número entero mayor que cero: "0".»
  - [x] Entrada sin `=` o sin valor: «Falta el porcentaje de "Ana" en --porcentajes. Escríbelo así: Ana=50.»
  - [x] Dos o más de `--participantes`, `--porcentajes` y `--partes`, en cualquier combinación: error de uso, con la línea de uso: «Usa solo una de estas opciones: --participantes, --porcentajes o --partes.»
- [x] En el fichero, el gasto guarda `reparto` con `tipo: "porcentajes"`. La lectura marca como ilegible un `reparto` de porcentajes que no suma 100 o que tiene valores no válidos.
- [x] Uso y ayuda definitivos:
  - [x] Uso: `gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]`.
  - [x] Descripción: «anota un gasto, repartido a partes iguales, por porcentajes o por partes».
- [x] `docs/domain-model.md` recoge:
  - [x] Las reglas de porcentajes (enteros mayores que cero que suman 100) y de proporciones (enteros del 1 al 1000).
  - [x] Que los participantes son los de la lista.
  - [x] Los escenarios y casos límite de la especificación.
- [x] Tests a través de `ejecutar`, con una carpeta temporal en `CUENTAS_DIR`. `pnpm typecheck` y `pnpm test` pasan.
