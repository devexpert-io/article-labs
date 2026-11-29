---
title: Reparto desigual de gastos - Plan
type: feat
date: 2026-11-29
topic: reparto-desigual
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
---

# Reparto desigual de gastos - Plan

## Goal Capsule

- **Objetivo:** un grupo puede anotar en un solo paso un gasto que no se reparte a partes iguales, con la proporción real de cada participante, y las partes resultantes suman exactamente el importe.
- **Autoridad de producto:** este Product Contract. Las decisiones de la sesión están en Key Decisions. Las reglas de `docs/domain-model.md` siguen valiendo salvo lo que amplía R11.
- **Medio:** un único reparto por pesos en el dominio, del que el reparto a partes iguales es el caso con todos los pesos a 1, y un peso por participante guardado en cada gasto desigual (KTD1, KTD2).
- **Bloqueos abiertos:** ninguno.
- **Perfil de ejecución:** un solo PR, con las unidades U1–U5 en orden. Las reglas nuevas se prueban primero en el dominio y después a través de `ejecutar`.
- **Condiciones de parada:** parar y preguntar si un cambio exige cambiar el comportamiento de un gasto a partes iguales ya anotado o el formato de los ficheros existentes, más allá de añadir un campo opcional.
- **Quién termina:** `ce-work` implementa y verifica. Abrir el PR requiere que el usuario lo pida.
- **Preservación del Product Contract:** sin cambios de alcance. Las preguntas que el brainstorm dejó para la planificación (cómo se guarda el reparto, el límite de los números, el término del glosario y el texto de los errores) quedan resueltas en KTD1–KTD6, y se ha quitado su sección.

---

## Product Contract

### Summary

`gasto anotar` acepta `--porcentajes Ana=50,Bea=30,Carlos=20` o `--partes Ana=2,Bea=1`. La lista dice a la vez quién participa y cuánto le toca. Los céntimos se reparten de forma que nadie se aleja más de un céntimo de su proporción exacta, y el mensaje de confirmación es igual que el del reparto a partes iguales.

### Problem Frame

Hoy todos los gastos se reparten a partes iguales entre sus participantes (regla 4). Cuando un gasto no es igual para todos, el grupo tiene dos salidas: partirlo a mano en varios gastos o aceptar un reparto que no refleja lo que consumió cada uno. Como los saldos y la liquidación se calculan a partir de las partes, ese error llega a todo lo que viene después.

### Key Decisions

- **Los céntimos sobrantes van al que más perdió al redondear hacia abajo, y los empates se deshacen por orden alfabético.** Con pesos iguales coincide con la regla 4 actual. Governs R6. (session-settled: user-directed — chosen over repartir los sobrantes de uno en uno por orden alfabético como en la regla 4: deja cada parte a menos de un céntimo de su proporción exacta)
- **Validación estricta: porcentajes enteros que suman exactamente 100, partes enteras y todos los pesos mayores que cero.** Un tercio exacto se escribe con `--partes`, no con `33,33`. Governs R2, R3. (session-settled: user-approved — chosen over admitir porcentajes con decimales o pesos a cero: una sola forma clara de escribir cada reparto)
- **`--porcentajes`, `--partes` y `--participantes` se excluyen entre sí.** La lista con pesos ya dice quién participa. Governs R4. (session-settled: user-approved — chosen over combinar `--participantes` con una lista de pesos: evita dos fuentes de verdad sobre los participantes)

### Requirements

**Forma de escribir el reparto**

- R1. `gasto anotar` acepta `--porcentajes` y `--partes` con una lista `Nombre=número` separada por comas. Los participantes del gasto son exactamente los que aparecen en la lista.
- R2. En `--porcentajes`, cada valor es un entero mayor que cero y la suma es exactamente 100. Si no, hay un error que dice qué falla y no se guarda nada.
- R3. En `--partes`, cada valor es un entero mayor que cero y la suma no tiene límite. Si no, hay un error y no se guarda nada.
- R4. Usar a la vez dos de estas opciones (`--porcentajes`, `--partes`, `--participantes`) es un error de uso y no se guarda nada.
- R5. Los nombres de la lista se resuelven como los de `--participantes`: sin distinguir mayúsculas ni tildes, tienen que ser miembros del grupo y no pueden repetirse. Un elemento que no tenga la forma `Nombre=número` es un error de formato.

**Cálculo de las partes**

- R6. A cada participante le toca la parte proporcional a su peso, redondeada hacia abajo al céntimo. Los céntimos que sobran van de uno en uno a los participantes con el resto decimal más alto y, si empatan, por orden alfabético (regla 13).
- R7. Las partes suman exactamente el importe (regla 5) y se calculan solo con números enteros (regla 1), sin pasar por decimales.
- R8. Sin `--porcentajes` ni `--partes`, el comportamiento es el de ahora: a partes iguales entre los `--participantes` o, si no se indican, entre todos los miembros.

**Confirmación y datos guardados**

- R9. El mensaje de confirmación tiene el mismo formato que el del reparto a partes iguales: las partes en euros, en orden alfabético, sin mostrar porcentajes ni pesos.
- R10. Cada gasto guarda lo necesario para recalcular más tarde las mismas partes. Un gasto de un fichero anterior, sin ese dato, se sigue leyendo como reparto a partes iguales.

**Documentación del dominio**

- R11. `docs/domain-model.md` recoge el reparto por porcentajes y por partes: la regla 4 se amplía con R6, la regla 6 con R1 y R8, y se añaden escenarios y casos límite como los de Acceptance Examples.
- R12. `CONTEXT.md` distingue la **Parte** (el importe que le toca a un participante) del número que se escribe en `--partes` y en `--porcentajes`.

### Acceptance Examples

Grupo "Piso Lavapiés" con Ana, Bea y Carlos; paga Ana salvo que se diga otra cosa.

- AE1. **Covers R1, R6, R9.** Con `--importe 100,00 --porcentajes Ana=50,Bea=30,Carlos=20`, la salida es `Gasto 1 anotado en "Piso Lavapiés": "Compra", 100,00 €, pagado por Ana. Partes: Ana 50,00 €, Bea 30,00 € y Carlos 20,00 €.`
- AE2. **Covers R6.** Con `--importe 1,00 --partes Ana=1,Bea=2`, las partes son Ana 0,33 € y Bea 0,67 €. El reparto exacto es 33,33 y 66,67 céntimos, y el céntimo sobrante va a Bea, que tiene el resto más alto.
- AE3. **Covers R6.** Con `--importe 10,00 --partes Ana=1,Bea=1,Carlos=4`, las partes son Ana 1,67 €, Bea 1,67 € y Carlos 6,66 €. Los tres restos empatan y los dos céntimos sobrantes van a Ana y a Bea por orden alfabético.
- AE4. **Covers R6, R8.** Con `--importe 10,00 --partes Ana=1,Bea=1,Carlos=1`, las partes son Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €, igual que sin la opción.
- AE5. **Covers R6.** Con `--importe 1,01 --porcentajes Ana=50,Bea=30,Carlos=20`, las partes son Ana 0,51 €, Bea 0,30 € y Carlos 0,20 €.
- AE6. **Covers R1.** Con `--partes Bea=2,Carlos=1`, el pagador Ana no es participante y no le toca parte.
- AE7. **Covers R2.** Con `--porcentajes Ana=50,Bea=40`, la suma es 90 y hay error. Con `Ana=50,Bea=50,Carlos=0` también hay error. En ningún caso se guarda nada.
- AE8. **Covers R4.** `--participantes Ana,Bea --partes Ana=2,Bea=1` es un error de uso y no se guarda nada.
- AE9. **Covers R5.** `--partes ana=2,ÁNA=1` es un error porque Ana se repite, y `--partes Ana2,Bea=1` es un error de formato.
- AE10. **Covers R10.** Un grupo guardado antes de esta feature, con gastos sin forma de reparto, se lee sin error y sus partes salen a partes iguales.

### Scope Boundaries

- Porcentajes con decimales (`Ana=33,33`).
- Importes fijos por persona (`Ana=12,50`).
- Mezclar participantes sin peso con otros con peso en un mismo gasto.
- Cambiar el reparto de un gasto ya anotado: en el MVP un gasto no se edita, se borra y se anota de nuevo.
- Mostrar porcentajes o pesos en el mensaje de confirmación o en otras salidas.

### Sources / Research

- `src/ordenes/gasto-anotar.ts`: hoy solo acepta `--importe`, `--pagador` y `--participantes`, y calcula las partes del mensaje con `repartirIgual`.
- `src/dominio/gasto.ts`: `repartirIgual`, `resolverParticipantes` (la resolución de nombres que reutiliza R5) y la interfaz `Gasto`, que guarda `id`, `concepto`, `importeCentimos`, `pagador` y `participantes`, sin las partes.
- `src/argumentos.ts`: rechaza las opciones que la orden no conoce y las repetidas.
- `src/almacen.ts`: `problemaDelGasto` no rechaza campos extra de un gasto; `validarGrupo` los conserva dentro de cada gasto al leer.
- `src/ordenes/texto.ts`: `enumerar` pone "e" en lugar de "y" delante de un nombre que empieza por sonido "i"; el mensaje de R9 lo hereda.
- `ARCHITECTURE.md`, sección Datos: las features que añaden datos a un grupo tienen que aceptar los ficheros creados antes (R10).
- `docs/domain-model.md`, reglas 1, 4, 5, 6 y 13.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Cada gasto desigual guarda un campo opcional `pesos`: una lista de enteros positivos con la misma longitud y el mismo orden que `participantes`.** Un gasto a partes iguales no lleva el campo, así que el fichero de un gasto anotado sin `--porcentajes` ni `--partes` sigue siendo exactamente como hoy. Un porcentaje se guarda como un peso más: el fichero no distingue porcentajes de partes, porque las partes salen idénticas (R6) y ninguna salida muestra esa diferencia (R9). Se descarta guardar los céntimos de cada parte porque duplicaría la regla de reparto en los datos, en contra de `ARCHITECTURE.md`, donde las partes se recalculan. Cubre R10.
- KTD2. **Un solo algoritmo de reparto por pesos, con el método del resto mayor, en `src/dominio/gasto.ts`.** `repartirIgual` pasa a ser ese reparto con todos los pesos a 1, así que AE4 se cumple por construcción. Una función nueva da las partes de cualquier `Gasto` guardado, con o sin `pesos`. La usa el mensaje de confirmación y la usarán los saldos cuando existan. Cubre R6, R7, R8. Desarrolla la decisión de producto sobre los céntimos sobrantes (Key Decisions, Governs R6).
- KTD3. **El cálculo se hace con `BigInt` y los restos se comparan como enteros.** `importe × peso` puede pasar de `Number.MAX_SAFE_INTEGER` con importes y pesos válidos. Con `BigInt` el resultado es exacto sin poner un límite conjunto. Cada parte resultante es como mucho el importe, así que vuelve a `number` sin pérdida. El único límite es que cada peso escrito sea un entero seguro: si no lo es, se rechaza como "demasiado grande", igual que hace `parsearImporte`. Cubre R7.
- KTD4. **La orden solo separa la lista por comas y comprueba qué opción se usó. Leer `Nombre=número`, resolver los nombres y validar los pesos es dominio.** Es el mismo reparto de trabajo que tienen hoy `--participantes` y `resolverParticipantes`. La exclusividad entre opciones (R4) es un error de uso, así que la comprueba la orden con `falloDeUso`. Los datos de entrada de `anotarGasto` admiten o bien participantes o bien una lista con pesos y su tipo (`porcentajes` o `partes`). El tipo de datos debería impedir pasar las dos cosas a la vez. Cubre R1–R5.
- KTD5. **Textos de los errores nuevos.** Cuando falla más de un elemento, se informa del primero en el orden de la lista. Los nombres aparecen como se escribieron, sin espacios de sobra. `--<opción>` es la opción usada.
  - Opciones combinadas: `Usa solo una de las opciones --participantes, --porcentajes y --partes.`, más la línea de uso.
  - Elemento vacío (`Ana=2,,Bea=1`): `Hay un elemento vacío en --<opción>.`
  - Sin `=` o sin nombre o sin número (`Ana2`, `=2`, `Ana=`): `"<elemento>" no tiene la forma Nombre=número, por ejemplo Ana=2.`
  - Porcentaje que no es un entero mayor que cero (`0`, `-5`, `2.5`, `dos`): `El porcentaje de <nombre> tiene que ser un número entero mayor que cero.`
  - Peso de `--partes` que no es un entero mayor que cero: `El peso de <nombre> tiene que ser un número entero mayor que cero.`
  - Entero que no es seguro: `El peso de <nombre> es demasiado grande.`
  - Suma distinta de 100: `Los porcentajes suman <suma> y tienen que sumar 100.`
  - Nombre que no es miembro y nombre repetido: los mensajes de hoy de `resolverParticipantes`.
- KTD6. **`leerGrupo` valida `pesos` cuando aparece.** Tiene que ser una lista de enteros positivos seguros con la misma longitud que `participantes`. Si no, el grupo es `ilegible` con el motivo `los pesos del gasto <id> no son válidos`. Un gasto sin `pesos` sigue siendo válido (R10). Sin esta comprobación, un fichero editado a mano daría partes que no suman el importe o un error sin capturar.

### High-Level Technical Design

Reparto por pesos (KTD2, KTD3). Es una guía de cómo funciona; el texto de R6 y de los KTD manda si hay diferencias.

```text
repartirPorPesos(importe, participantes, pesos):
  total ← suma(pesos)                                     # BigInt
  para cada participante i:
    exacto_i ← importe × peso_i
    parte_i  ← exacto_i div total                          # redondeo hacia abajo
    resto_i  ← exacto_i mod total                          # mismo denominador para todos: se comparan como enteros
  sobrantes ← importe − suma(parte_i)                      # siempre menor que el número de participantes
  orden ← participantes ordenados por resto_i descendente y, si empatan, por compararNombres
  los `sobrantes` primeros de `orden` reciben +1 céntimo
  devolver las partes en orden alfabético (compararNombres), como repartirIgual hoy
```

Orden de las comprobaciones en `gasto anotar`:

```mermaid
flowchart TB
  A[leerArgumentos con importe, pagador, participantes, porcentajes y partes] --> B{¿más de una de las tres opciones de reparto?}
  B -->|sí| E1[error de uso, nada se guarda]
  B -->|no| C[leer el grupo]
  C --> D[anotarGasto: concepto, importe, pagador]
  D --> F{¿lista con pesos?}
  F -->|no| G[participantes indicados o todos, sin pesos]
  F -->|sí| H[leer Nombre=número, resolver nombres, validar pesos y, si son porcentajes, la suma]
  H -->|error| E2[error, nada se guarda]
  G --> I[guardar el grupo]
  H --> I
  I --> J[mensaje con las partes de la función común de KTD2]
```

### Assumptions

- Las órdenes de saldos y liquidación todavía no existen (`src/cli.ts` solo tiene `grupo crear` y `gasto anotar`). Cuando lleguen, tienen que calcular las partes con la función común de KTD2, no con `repartirIgual`.

---

## Implementation Units

### U1. Reparto por pesos en el dominio

- **Goal:** calcular las partes de un importe según unos pesos, con el resto mayor y desempate alfabético, y dar las partes de cualquier gasto guardado.
- **Requirements:** R6, R7, R8. KTD2, KTD3.
- **Dependencies:** ninguna.
- **Files:** `src/dominio/gasto.ts`, `tests/gasto.test.ts`.
- **Approach:**
  1. Añadir el reparto por pesos según la High-Level Technical Design, con aritmética `BigInt` (KTD3).
  2. Reescribir `repartirIgual` como ese reparto con todos los pesos a 1, sin cambiar su firma ni su resultado.
  3. Añadir `pesos?: number[]` a `Gasto` y una función que dé las partes de un `Gasto`: por pesos si tiene `pesos`, a partes iguales si no.
  4. Actualizar el comentario de cabecera del módulo con las reglas que cubre.
- **Execution note:** escribir primero los tests del reparto por pesos. Los tests actuales de `repartirIgual` tienen que seguir pasando sin tocarlos.
- **Patterns to follow:** `repartirIgual` y `compararNombres` en `src/dominio/gasto.ts`. La prueba de propiedades de "las partes suman siempre el importe" en `tests/gasto.test.ts`.
- **Test scenarios:**
  - Covers AE2. Pesos Ana 1 y Bea 2 sobre 100 céntimos dan Ana 33 y Bea 67.
  - Covers AE3. Pesos Ana 1, Bea 1 y Carlos 4 sobre 1000 céntimos dan Ana 167, Bea 167 y Carlos 666.
  - Covers AE5. Pesos 50, 30 y 20 sobre 101 céntimos dan Ana 51, Bea 30 y Carlos 20.
  - Covers AE1. Pesos 50, 30 y 20 sobre 10000 céntimos dan 5000, 3000 y 2000, sin sobrantes.
  - Covers AE4. Con pesos 1, 1 y 1, las partes coinciden con `repartirIgual` para una serie de importes, incluidos 1000 y 1002 con los nombres `Bea`, `carlos`, `Ángel` y `Dani`.
  - El empate de restos se deshace sin mayúsculas ni tildes: con pesos iguales para `Ángel` y `Bea` y un céntimo sobrante, el céntimo va a `Ángel`.
  - Las partes salen en orden alfabético aunque los participantes lleguen en otro orden.
  - Propiedad: para muchos importes y combinaciones de pesos, las partes suman exactamente el importe y cada parte está a menos de un céntimo de `importe × peso / total`.
  - Un importe cerca del máximo seguro (9 000 000 000 000 000 céntimos) con pesos 3 y 7 da 2 700 000 000 000 000 y 6 300 000 000 000 000 exactos, aunque `importe × 7` no sea un entero seguro. Es la prueba de KTD3.
  - Un participante con peso muy pequeño frente a los demás puede tener parte 0 (por ejemplo, 1 céntimo con pesos 1 y 99 da 0 y 1).
  - Las partes de un `Gasto` sin `pesos` son las de `repartirIgual`, y las de uno con `pesos` son las del reparto por pesos.
- **Verification:** los tests nuevos y los de `repartirIgual` pasan, y `pnpm typecheck` no da errores.

### U2. Leer la lista de pesos al anotar un gasto

- **Goal:** que `anotarGasto` acepte una lista `Nombre=número` de porcentajes o de partes, la valide y devuelva el gasto con sus participantes y sus pesos.
- **Requirements:** R1, R2, R3, R5. KTD1, KTD4, KTD5. Desarrolla las decisiones de producto sobre validación (Key Decisions, Governs R2, R3).
- **Dependencies:** U1.
- **Files:** `src/dominio/gasto.ts`, `tests/gasto.test.ts`.
- **Approach:**
  1. Ampliar los datos de entrada de `anotarGasto` con la lista con pesos y su tipo, sin poder pasar participantes y pesos a la vez (KTD4).
  2. Leer cada elemento: separar por el primer `=` y quitar espacios en el nombre y en el número. Un número es válido si son solo dígitos, representa un entero seguro y es mayor que cero.
  3. Resolver los nombres reutilizando la resolución de `resolverParticipantes`, para que los mensajes de "no es miembro" y "aparece más de una vez" sean los mismos.
  4. Para porcentajes, comprobar que la suma es 100 después de validar cada valor.
  5. Devolver el gasto con `participantes` en el orden de la lista y `pesos` en el mismo orden. Sin lista con pesos, el gasto no lleva `pesos` (KTD1).
- **Patterns to follow:** `resolverParticipantes` y `buscarMiembro` en `src/dominio/gasto.ts`. El estilo de resultados `{ ok: true } | { ok: false; error }`.
- **Test scenarios:**
  - `porcentajes` con `Ana=50`, `Bea=30` y `Carlos=20` da un gasto con participantes `[Ana, Bea, Carlos]` y pesos `[50, 30, 20]`.
  - `partes` con `Bea=2` y `Carlos=1` y pagador Ana da participantes `[Bea, Carlos]`: Ana no participa (Covers AE6).
  - Los nombres se resuelven como los del grupo: `béa=1` y `CARLOS=1` dan `Bea` y `Carlos`.
  - Se aceptan espacios alrededor del nombre y del número: ` Ana = 2 `.
  - Covers AE7. Porcentajes `Ana=50` y `Bea=40` dan "Los porcentajes suman 90 y tienen que sumar 100."
  - Covers AE7. Porcentaje `Carlos=0` da el error de porcentaje mayor que cero, aunque el resto sume 100.
  - Porcentajes `Ana=60` y `Bea=60` dan el error de suma 120.
  - `partes` con `Ana=0`, `Ana=-1`, `Ana=2.5` o `Ana=dos` dan "El peso de Ana tiene que ser un número entero mayor que cero."
  - `partes` con `Ana=99999999999999999999` da "El peso de Ana es demasiado grande."
  - Covers AE9. `ana=2` y `ÁNA=1` dan "Ana aparece más de una vez entre los participantes."
  - Covers AE9. Los elementos `Ana2`, `=2` y `Ana=` dan el error de formato con el elemento escrito.
  - Un elemento vacío da "Hay un elemento vacío en --partes."
  - Un nombre que no es miembro da el mensaje actual "… no es miembro del grupo …".
  - Sin lista con pesos, `anotarGasto` se comporta como hoy y el gasto no tiene `pesos`.
  - Con varios errores, se informa del primer elemento que falla.
- **Verification:** todos los escenarios pasan y los tests actuales de `anotarGasto` siguen pasando sin cambios.

### U3. Guardar y leer los pesos

- **Goal:** que el almacén acepte gastos con `pesos`, rechace `pesos` mal formados y siga leyendo los ficheros de antes.
- **Requirements:** R10. KTD1, KTD6.
- **Dependencies:** U1.
- **Files:** `src/almacen.ts`, `tests/gasto-anotar.test.ts`.
- **Approach:** ampliar `problemaDelGasto` con la comprobación de KTD6 cuando aparece `pesos`. `guardarGrupo` no cambia: el campo viaja con el gasto.
- **Patterns to follow:** las comprobaciones de `problemaDelGasto` y el escenario 12 ("fichero del grupo ilegible") de `tests/gasto-anotar.test.ts`.
- **Test scenarios:**
  - Covers AE10. Un fichero con un gasto sin `pesos` se lee, y anotar otro gasto lo conserva tal cual.
  - Escenario 12 ampliado: `pesos` con distinta longitud que `participantes`, con un 0, con un decimal y que no es una lista hacen que el grupo sea ilegible, sin tocar el fichero.
  - Un fichero con un gasto con `pesos` válidos se lee y se puede anotar otro gasto después.
- **Verification:** los escenarios de lectura pasan a través de `ejecutar`. Esa vía detecta ficheros mal formados y pérdida de datos al volver a guardar, pero no prueba el cálculo de partes, que es de U1.

### U4. Opciones `--porcentajes` y `--partes` en `gasto anotar`

- **Goal:** que la CLI acepte las dos opciones nuevas, rechace combinarlas, guarde el gasto y confirme con las partes calculadas.
- **Requirements:** R1, R4, R8, R9. KTD2, KTD4, KTD5. Desarrolla la decisión de producto sobre opciones excluyentes (Key Decisions, Governs R4).
- **Dependencies:** U2, U3.
- **Files:** `src/ordenes/gasto-anotar.ts`, `src/cli.ts`, `tests/gasto-anotar.test.ts`, `tests/cli.test.ts`.
- **Approach:**
  1. Añadir `porcentajes` y `partes` a las opciones permitidas de `leerArgumentos`.
  2. Comprobar que se usa como mucho una de `--participantes`, `--porcentajes` y `--partes` antes de leer el grupo, y devolver el error de uso de KTD5.
  3. Separar la lista por comas y pasarla a `anotarGasto` con su tipo.
  4. Calcular las partes del mensaje con la función común de KTD2 en lugar de `repartirIgual`.
  5. Ampliar `USO_GASTO_ANOTAR` con las dos opciones, por ejemplo `[--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]`. Cambiar la descripción de la orden en `src/cli.ts` para que no diga "a partes iguales", por ejemplo "anota un gasto y lo reparte entre sus participantes".
- **Patterns to follow:** el manejo de `--participantes` y `falloDeUso` en `src/ordenes/gasto-anotar.ts`. Los escenarios 3, 7 y 12 de `tests/gasto-anotar.test.ts`.
- **Test scenarios:**
  - Covers AE1. `--importe 100,00 --porcentajes Ana=50,Bea=30,Carlos=20` sale con código 0 y el mensaje exacto de AE1. El fichero guarda `pesos: [50, 30, 20]`.
  - Covers AE2. `--importe 1,00 --partes Ana=1,Bea=2` confirma `Partes: Ana 0,33 € y Bea 0,67 €.`
  - Covers AE3. `--importe 10,00 --partes Ana=1,Bea=1,Carlos=4` confirma `Partes: Ana 1,67 €, Bea 1,67 € y Carlos 6,66 €.`
  - Covers AE6. `--pagador Ana --partes Bea=2,Carlos=1` confirma partes solo para Bea y Carlos.
  - Las partes del mensaje salen en orden alfabético aunque la lista se escriba como `Carlos=1,Ana=1`.
  - `--partes=Ana=2,Bea=1` (forma con `=`) funciona igual que `--partes Ana=2,Bea=1`.
  - Covers AE8. `--participantes Ana,Bea --partes Ana=2,Bea=1` sale con código 1, el error de KTD5 y la línea de uso, y el fichero no cambia. Lo mismo con `--porcentajes` y `--partes` juntas.
  - Covers AE7. Porcentajes que suman 90 salen con código 1 y el fichero no cambia.
  - `--partes` repetida da el error actual "La opción --partes aparece más de una vez."
  - Covers AE4. Sin opción de reparto, los escenarios 1 a 4 actuales siguen dando exactamente la misma salida y el mismo fichero, sin `pesos`.
  - La ayuda incluye la nueva línea de uso de `gasto anotar` (`tests/cli.test.ts`).
- **Verification:** los escenarios pasan a través de `ejecutar` con `CUENTAS_DIR` temporal. Esa vía detecta errores de opciones, de mensaje y de lo que se guarda, pero no aísla el algoritmo, que prueba U1.

### U5. Documentación del dominio y de la arquitectura

- **Goal:** que los documentos describan el reparto desigual con los términos del glosario.
- **Requirements:** R11, R12.
- **Dependencies:** U1–U4. Documentan el comportamiento final.
- **Files:** `docs/domain-model.md`, `CONTEXT.md`, `ARCHITECTURE.md`.
- **Approach:**
  1. En `docs/domain-model.md`:
     - Core Concepts: el gasto puede llevar un peso por participante.
     - Regla 4: reparto por pesos con resto mayor y desempate de la regla 13, en el que el reparto a partes iguales es el caso con pesos iguales.
     - Regla 6: sin participantes ni pesos se reparte entre todos, y con una lista de pesos los participantes son los de la lista.
     - Una regla nueva con las validaciones de R2, R3 y R5 y la exclusividad de R4.
     - Escenarios y casos límite tomados de AE1–AE5 y del de parte 0.
  2. En `CONTEXT.md`, añadir **Peso**: el número que se da a cada participante con `--partes` o `--porcentajes`, que no es dinero. En **Parte**, aclarar que siempre es un importe.
  3. En `ARCHITECTURE.md`, sección Datos: el campo opcional `pesos` de cada gasto y que las partes se recalculan con la función común de KTD2.
- **Test expectation:** none -- solo documentación. Las reglas que describe ya las prueban U1–U4.
- **Verification:** cada regla, cada escenario y cada término nuevo coincide con las R, los AE y los textos de KTD5. Ningún documento sigue diciendo que un gasto siempre se reparte a partes iguales.

---

## Verification Contract

| Comprobación | Cuándo | Qué demuestra |
|---|---|---|
| `pnpm typecheck` | Tras cada unidad | TypeScript estricto sin errores, sin dependencias de ejecución nuevas |
| `pnpm test` | Tras cada unidad | Tests nuevos de U1–U4 y todos los anteriores sin cambios, salvo la línea de uso en `tests/cli.test.ts` |
| Prueba a mano con `CUENTAS_DIR` en una carpeta temporal: `pnpm cuentas grupo crear`, después `pnpm cuentas gasto anotar` con `--porcentajes`, con `--partes` y con una combinación no válida | Al final | Mensajes reales de AE1, AE2 y AE8 en la terminal. Nunca se usa la `.cuentas/` del repo |
| `pnpm cuentas ayuda` | Al final | La línea de uso y la descripción nuevas de `gasto anotar` |

---

## Definition of Done

- Se cumplen R1–R12 y cada AE tiene al menos un test que lo cubre (U1–U4).
- `pnpm typecheck` y `pnpm test` pasan.
- Los tests anteriores al cambio siguen pasando sin modificarlos, salvo la línea de uso en `tests/cli.test.ts`.
- Un gasto a partes iguales se guarda exactamente como antes, sin `pesos`.
- `docs/domain-model.md`, `CONTEXT.md` y `ARCHITECTURE.md` describen el comportamiento final (U5).
- No queda en el diff código de intentos descartados, helpers sin usar ni comentarios obsoletos sobre "siempre a partes iguales".
