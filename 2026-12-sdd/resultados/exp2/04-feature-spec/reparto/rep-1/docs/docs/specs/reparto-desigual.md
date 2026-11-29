# Spec de implementación: Repartir un gasto por partes o porcentajes

## Feature de origen

- `id`: reparto-desigual
- `area`: dominio del gasto + orden `gasto anotar`
- `depends_on`: []
- `status`: not_started (al planificar)
- `source`: `feature_list.json`

## Objetivo

`gasto anotar` acepta dos formas nuevas de reparto, además del reparto a partes iguales que ya existe:

- `--porcentajes Ana=50,Bea=30,Carlos=20`: cada participante paga su porcentaje del importe.
- `--partes Ana=2,Bea=1`: cada participante paga en proporción a su número (Ana paga el doble que Bea).

Los participantes del gasto son exactamente los que aparecen en la lista. El mensaje de confirmación es el mismo que hoy (`Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`). El reparto elegido se guarda en el fichero del grupo para que cualquier feature futura (saldos, listar gastos) obtenga las mismas partes.

## Fuera de alcance

- Porcentajes o partes con decimales (`33,33`, `1,5`): solo enteros positivos.
- Repartir por importes fijos (`--importes Ana=12,50`).
- Saldos, liquidación, listar o borrar gastos: no existen todavía y no se añaden.
- Editar el reparto de un gasto ya anotado.
- Cambiar el comportamiento del reparto a partes iguales ni el formato de los ficheros ya guardados.

## Job story

Cuando un miembro adelanta un gasto que no se reparte por igual (una habitación más grande, alguien que solo tomó la mitad),
quiero anotarlo indicando los porcentajes o las partes de cada participante,
para que a cada uno le toque lo que de verdad le corresponde.

## Usuarios y permisos

- No hay cuentas ni permisos: quien ejecuta la CLI puede anotar en cualquier grupo de la carpeta de datos.

## Reglas de dominio nuevas (decisiones de esta spec)

Se añaden a `docs/domain-model.md` como reglas nuevas y la regla 4 pasa a ser el caso particular:

- **R-A (forma del reparto)**: un gasto se reparte a partes iguales, por porcentajes o por partes. Por porcentajes y por partes, cada participante tiene un **peso** entero mayor que cero. Los porcentajes tienen que sumar exactamente 100. Las partes no tienen suma fija.
- **R-B (cálculo)**: la parte de cada participante es `importe × peso / suma de pesos`, redondeada hacia abajo en céntimos. Los céntimos sobrantes (siempre menos que participantes) se reparten de uno en uno a los participantes con mayor resto; si empatan, por el orden alfabético de la regla 13. Con todos los pesos iguales da exactamente lo mismo que la regla 4.
- Las partes siguen sumando el importe (regla 5) y nadie recibe más de un céntimo de más sobre su parte exacta.

Ejemplos que deben estar en tests:

| Importe | Reparto | Partes |
|---|---|---|
| 100,00 € | porcentajes Ana=50, Bea=30, Carlos=20 | Ana 50,00 €, Bea 30,00 €, Carlos 20,00 € |
| 10,00 € | partes Ana=2, Bea=1 | Ana 6,67 €, Bea 3,33 € (restos 0,67 y 0,33) |
| 0,01 € | porcentajes Ana=1, Bea=99 | Ana 0,00 €, Bea 0,01 € (mayor resto, no alfabético) |
| 10,00 € | partes Ana=1, Bea=1, Carlos=1 | igual que `repartirIgual`: 3,34 / 3,33 / 3,33 |
| 0,01 € | porcentajes Bea=50, Ana=50 | Ana 0,01 €, Bea 0,00 € (restos empatados: gana el orden alfabético) |

Una parte de 0,00 € es válida (importe muy pequeño); el participante sigue en el gasto.

## Escenarios de aceptación

### 1: reparto por porcentajes
Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos
When `gasto anotar "Piso Lavapiés" "Alquiler" --importe 1000 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20`
Then código 0 y salida `Gasto 1 anotado en "Piso Lavapiés": "Alquiler", 1000,00 €, pagado por Ana. Partes: Ana 500,00 €, Bea 300,00 € y Carlos 200,00 €.`
And el gasto guardado tiene `participantes: ["Ana","Bea","Carlos"]` y `reparto: { "tipo": "porcentajes", "pesos": [50, 30, 20] }`.

### 2: reparto por partes con sobrante
Given el mismo grupo
When `gasto anotar "Piso Lavapiés" "Cena" --importe 10 --pagador Carlos --partes Ana=2,Bea=1`
Then salida `... pagado por Carlos. Partes: Ana 6,67 € y Bea 3,33 €.`; Carlos no es participante.

### 3: nombres resueltos como en el grupo
When `--partes " bea =1,ANA=2"`
Then los nombres se guardan como en el grupo (`Bea`, `Ana`), en el orden escrito, y la salida lista las partes por orden alfabético (como hoy).

### 4: errores de la lista (código 1, no se guarda nada)
- Porcentajes que no suman 100: `Los porcentajes suman 90 y tienen que sumar 100.`
- Elemento sin `=` o sin valor: `"Ana" no tiene valor: escríbelo como Ana=50.` (análogo para `--partes`, con `Ana=2`).
- Valor no entero o ≤ 0 (`Ana=0`, `Ana=-1`, `Ana=1,5` partido por comas, `Ana=x`): `El porcentaje de Ana tiene que ser un número entero mayor que cero.` / `La parte de Ana tiene que ser ...`.
- Miembro desconocido: `"Dani" no es miembro del grupo "Piso Lavapiés".` (mismo texto que hoy).
- Miembro repetido (también `Ana` y `ana`): `Ana aparece más de una vez entre los participantes.` (mismo texto que hoy).
- Nombre vacío (`=50`, `Ana=50,,Bea=50`): `Hay un nombre vacío en la lista de participantes.`

Los textos exactos pueden ajustarse si son claros y en español, pero cada caso devuelve código 1 y el fichero queda intacto.

### 5: opciones incompatibles
When se pasan dos de `--participantes`, `--porcentajes`, `--partes`
Then código 1: `Usa solo una de --participantes, --porcentajes o --partes.` seguido de la línea `Uso:`.

### 6: compatibilidad hacia atrás
Given un fichero con gastos sin campo `reparto`
When se lee y se anota un gasto nuevo a partes iguales
Then los gastos anteriores no cambian y el nuevo tampoco lleva `reparto` (el reparto a partes iguales sigue guardándose como hoy; los tests actuales de `gasto-anotar` siguen pasando sin cambios).

### 7: fichero con reparto inválido
Given un gasto guardado con `reparto` mal formado (tipo desconocido, `pesos` de distinta longitud que `participantes`, peso no entero ≥ 1, porcentajes que no suman 100)
When se ejecuta `gasto anotar` sobre ese grupo
Then código 1 con `El grupo "..." no se puede leer: el reparto del gasto N no es válido.`

### 8: ayuda
`pnpm cuentas ayuda` muestra el uso con las tres opciones y una descripción que ya no dice solo "a partes iguales".

## Investigación del repositorio

### Ficheros inspeccionados

- `AGENTS.md`, `CONTEXT.md`, `ARCHITECTURE.md`, `docs/domain-model.md`, `README.md`, `package.json`.
- `src/dominio/gasto.ts` — `Gasto`, `repartirIgual`, `anotarGasto`, `resolverParticipantes`, `buscarMiembro`, `compararNombres`.
- `src/ordenes/gasto-anotar.ts` — lectura de opciones, mensaje de confirmación con `repartirIgual`.
- `src/almacen.ts` — `validarGrupo` / `problemaDelGasto` validan cada gasto al leer.
- `src/argumentos.ts`, `src/cli.ts`, `src/ordenes/texto.ts`, `src/dominio/dinero.ts`, `src/dominio/grupo.ts`.
- `tests/gasto-anotar.test.ts`, `tests/gasto.test.ts` (nombres de escenarios y helpers `cuentas`, `leer`, `crearPiso`).
- No existen `PROGRESS.md`, `CONSTRAINTS.md`, `DESIGN.md` ni otras specs.

### Patrones a seguir

- Dominio puro que devuelve `{ ok: true, ... } | { ok: false, error }`; la orden traduce a `codigo: 1`.
- Nombres resueltos con `buscarMiembro` y `normalizarNombre`; orden alfabético con `compararNombres`.
- `leerArgumentos(args, permitidas)` rechaza opciones desconocidas y repetidas.
- Tests de CLI vía `ejecutar` con `CUENTAS_DIR` temporal; tests de dominio sobre funciones puras.

### Huecos actuales

- `ARCHITECTURE.md` dice que las partes "se recalculan con `repartirIgual`": deja de ser cierto.
- El glosario usa **Parte** para "lo que le toca pagar", pero la opción `--partes` usa "partes" como proporciones. En código esas proporciones se llaman **pesos** para no mezclar los dos sentidos.

## Enfoque técnico

1. **Modelo** (`src/dominio/gasto.ts`): añadir
   `export interface Reparto { tipo: "porcentajes" | "partes"; pesos: number[] }` y `reparto?: Reparto` en `Gasto`. `pesos[i]` es el peso de `participantes[i]`. Sin `reparto` = partes iguales.
2. **Cálculo**: `repartirPorPesos(importeCentimos, participantes, pesos): Parte[]` según R-B, devolviendo las partes en orden alfabético (como `repartirIgual`). Usar `BigInt` para `importe × peso` (los pesos de `--partes` no tienen tope y el producto puede pasar de `Number.MAX_SAFE_INTEGER`). `repartirIgual` puede quedarse como está o delegar con pesos 1; el resultado debe ser idéntico.
   `partesDelGasto(gasto: Gasto): Parte[]` elige entre los dos: es la única función que la orden (y futuras features de saldo) debe usar.
3. **Anotación**: `DatosDelGasto` gana `reparto?: { tipo; pesos escritos: readonly { nombre: string; peso: string }[] }` o similar; `anotarGasto` resuelve nombres con la lógica de `resolverParticipantes` (mismos mensajes), valida pesos (entero `/^\d+$/`, > 0, seguro) y la suma 100 en porcentajes, y guarda `participantes` + `reparto`. Rechazar `participantes` y `reparto` a la vez también aquí, por si otro llamador lo hace.
4. **Lectura de `Nombre=peso`**: en la orden (es sintaxis de CLI, no dominio): `split(",")`, cada elemento se parte por el **último** `=`; sin `=` → error de valor. El nombre y el texto del peso pasan al dominio.
5. **Orden** (`src/ordenes/gasto-anotar.ts`): permitir `porcentajes` y `partes`; error de uso si hay más de una de las tres; mensaje con `partesDelGasto(gasto)`. Nuevo uso:
   `gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]`.
6. **Almacén** (`src/almacen.ts`): en `problemaDelGasto`, si hay `reparto`, validar objeto, `tipo`, `pesos` array de enteros seguros ≥ 1 con la misma longitud que `participantes`, y suma 100 si es `porcentajes`. `JSON.stringify` ya omite `reparto` cuando es `undefined`; no escribir `reparto` para el reparto igual.
7. **Ayuda** (`src/cli.ts`): descripción `anota un gasto, a partes iguales, por porcentajes o por partes`.

## Cambios esperados en ficheros

- `src/dominio/gasto.ts` — modificar; `Reparto`, `repartirPorPesos`, `partesDelGasto`, validación en `anotarGasto`.
- `src/ordenes/gasto-anotar.ts` — modificar; opciones nuevas, exclusión, lectura `Nombre=peso`, uso, mensaje.
- `src/almacen.ts` — modificar; validar `reparto` al leer.
- `src/cli.ts` — modificar; descripción de la orden.
- `tests/gasto.test.ts` — modificar; tabla de ejemplos de R-B, suma = importe, equivalencia con `repartirIgual`, pesos enormes, validaciones de `anotarGasto`.
- `tests/gasto-anotar.test.ts` — modificar; escenarios 1–7.
- `tests/cli.test.ts` — modificar solo si comprueba el texto de la ayuda.
- `docs/domain-model.md`, `CONTEXT.md`, `ARCHITECTURE.md` — modificar (ver abajo).

## Impacto visual

- UI: solo texto de CLI. Sin `DESIGN.md`; no se necesita artefacto de diseño.

## Impacto en documentación duradera

- `ARCHITECTURE.md`: actualizar — el gasto puede llevar `reparto`; las partes se recalculan con `partesDelGasto`; los ficheros sin `reparto` son partes iguales.
- `CONSTRAINTS.md`: no necesario — no existe y la regla de fondo (calcular siempre con `partesDelGasto`) cabe en `ARCHITECTURE.md`.
- `AGENTS.md`: no necesario — no cambia el flujo de trabajo.
- `docs/domain-model.md`: actualizar — reglas R-A y R-B, regla 4 como caso particular, `Gasto` con forma de reparto, ejemplos en "Important Scenarios" y caso de parte de 0,00 € en "Edge Cases".
- `CONTEXT.md`: actualizar — añadir **Reparto** (iguales, porcentajes, partes) y **Peso**, y anotar en *Rejected / Ambiguous Terms* que en `--partes` "partes" significa proporciones (peso), no **Parte**.

## Plan de implementación

1. Documentar las reglas en `docs/domain-model.md` y `CONTEXT.md`.
2. Dominio: `Reparto`, `repartirPorPesos`, `partesDelGasto` con tests primero.
3. `anotarGasto` con reparto y sus errores, con tests.
4. Validación en `almacen.ts`.
5. Orden `gasto anotar` y ayuda; tests por `ejecutar`.
6. `ARCHITECTURE.md`; `pnpm typecheck` y `pnpm test`; prueba manual.
7. Actualizar `status` y evidencias en `feature_list.json`.

## Tareas

- [ ] Reglas R-A/R-B en `docs/domain-model.md`; términos en `CONTEXT.md`.
- [ ] `repartirPorPesos` con BigInt, mayor resto y desempate alfabético; tests de la tabla.
- [ ] Test: con pesos iguales coincide con `repartirIgual` para varios importes y nombres.
- [ ] `partesDelGasto` y uso en el mensaje de la orden.
- [ ] `anotarGasto`: resolución de nombres, pesos enteros > 0, suma 100, exclusión con `participantes`.
- [ ] Orden: opciones `porcentajes`/`partes`, exclusión, parseo `Nombre=peso`, nuevo `USO_GASTO_ANOTAR`.
- [ ] `problemaDelGasto` valida `reparto`; test de fichero inválido (escenario 7) y de fichero antiguo (escenario 6).
- [ ] Descripción en `src/cli.ts`; `ARCHITECTURE.md`.
- [ ] `pnpm typecheck`, `pnpm test`, prueba manual.

## Plan de verificación

- `pnpm typecheck` — sin errores.
- `pnpm test` — todo en verde, incluidos los tests de `gasto-anotar` existentes sin modificar sus expectativas.
- No hay E2E persistente (`pnpm test:e2e` no existe); los tests por `ejecutar` cubren el flujo de CLI, como pide `AGENTS.md`.
- Prueba manual con carpeta temporal:
  ```bash
  export CUENTAS_DIR=$(mktemp -d)
  pnpm cuentas grupo crear "Piso" --miembros Ana,Bea,Carlos
  pnpm cuentas gasto anotar "Piso" "Alquiler" --importe 1000 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20
  pnpm cuentas gasto anotar "Piso" "Cena" --importe 10 --pagador Carlos --partes Ana=2,Bea=1
  pnpm cuentas gasto anotar "Piso" "X" --importe 10 --pagador Ana --porcentajes Ana=50,Bea=40   # código 1
  cat "$CUENTAS_DIR/piso.json"
  pnpm cuentas ayuda
  ```

## Evidencias

- Salida de `pnpm typecheck` y `pnpm test` (número de tests).
- Salida de la prueba manual y el JSON resultante con `reparto`.
- Nombres de los tests nuevos de los escenarios 1–7 y de la tabla de R-B.

## Checklist del validador

- [ ] Solo cambia `gasto anotar`, su dominio, el almacén y los documentos listados.
- [ ] Escenarios 1–8 pasan; los ejemplos de R-B están en tests y las partes suman el importe.
- [ ] Con pesos iguales el resultado coincide con `repartirIgual`.
- [ ] Ficheros sin `reparto` se leen igual que antes; el reparto igual no escribe `reparto`.
- [ ] Todo el cálculo en céntimos enteros (BigInt para el producto), sin decimales.
- [ ] `docs/domain-model.md`, `CONTEXT.md` y `ARCHITECTURE.md` actualizados; código usa "peso" y no "usuario".
- [ ] `pnpm typecheck` y `pnpm test` en verde; evidencias en `feature_list.json`.
- [ ] No se añadieron saldos, listados ni otras features.
