# Feature Implementation Spec: Liquidar con la lista más corta de pagos

## Source Feature

- `id`: liquidar
- `area`: dominio + CLI
- `depends_on`: []
- `status`: not_started
- `source`: `feature_list.json`

## Goal

Añadir la orden `liquidar "<grupo>"`, que muestra la liquidación del grupo: el menor número exacto de pagos propuestos que deja todos los saldos a cero (regla 10 de `docs/domain-model.md`). Escribe una línea por pago propuesto con el formato `Bea paga 3,33 € a Ana`, en el orden determinista de las reglas 14 y 15. Calcularla no cambia ningún fichero.

## Non-Goals

- Registrar pagos u otra orden de saldos. Los saldos de esta feature salen solo de los gastos, porque los pagos aún no existen.
- Usar una heurística o el método voraz global. Ya está decidido que la liquidación es el mínimo exacto.
- Poner un límite de miembros o un aviso de rendimiento (riesgo `Later` en `docs/risks-and-open-questions.md`).
- Guardar la liquidación o tocar el formato del fichero del grupo.
- Añadir opciones a la orden: solo acepta el nombre del grupo.

## Job Story

Cuando mi grupo ya tiene gastos anotados,
quiero ver qué pagos hacer, los menos posibles,
para dejar las cuentas a cero sin echar cuentas a mano.

## Users And Permissions

- Cualquier persona con acceso a la carpeta de datos puede liquidar cualquier grupo. No hay roles.

## Acceptance Scenarios

Todos se ejecutan con `ejecutar([...], { CUENTAS_DIR: <tmp> })`. La salida no lleva salto de línea final, igual que las demás órdenes.

### Scenario 1: cena entre tres

Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos y un gasto "Cena" de 10,00 € que paga Ana entre todos
When `liquidar "Piso Lavapiés"`
Then `codigo` 0 y la salida es `Bea paga 3,33 € a Ana\nCarlos paga 3,33 € a Ana`

### Scenario 2: el mínimo exacto gana al voraz

Given un grupo con Ana, Bea, Carlos y Dani, un gasto de 10,00 € que paga Ana entre Ana y Carlos, y otro de 6,00 € que paga Bea entre Bea y Dani (saldos +5 / +3 / −5 / −3)
When `liquidar`
Then salen 2 líneas: `Carlos paga 5,00 € a Ana\nDani paga 3,00 € a Bea`

### Scenario 3: desempate entre liquidaciones mínimas (regla 14)

Given saldos Ana +2,00, Bea +2,00, Carlos −2,00 y Dani −2,00
When `liquidar`
Then `Carlos paga 2,00 € a Ana\nDani paga 2,00 € a Bea`. El subgrupo de Ana es {Ana, Carlos}, no {Ana, Dani}, y con el mismo importe va primero quien paga antes en el alfabeto.

### Scenario 4: cadena dentro de un subgrupo

Given saldos Ana +5,00, Bea +1,00 y Carlos −6,00
When `liquidar`
Then `Carlos paga 5,00 € a Ana\nCarlos paga 1,00 € a Bea`

### Scenario 5: cuentas a cero

Given un grupo sin gastos, o con un único gasto que paga el único participante
When `liquidar`
Then `codigo` 0 y la salida es exactamente `Las cuentas están a cero.`

### Scenario 6: errores

Todos dan `codigo` 1. Los errores de uso (a, b y c) terminan en `\nUso: pnpm cuentas liquidar "<grupo>"`, con el mismo patrón que `gasto anotar`:
- a) sin argumentos → `Falta el nombre del grupo.`;
- b) dos posicionales → `Sobra el argumento "<x>". Si el nombre tiene espacios, escríbelo entre comillas.`;
- c) `--importe 3` → `Opción desconocida: --importe`;
- d) un grupo que no existe → `No existe un grupo con el nombre "<nombre normalizado>".`;
- e) un fichero ilegible → `El grupo "<nombre>" no se puede leer: <detalle>.`

### Scenario 7: no escribe nada

Given cualquier grupo con gastos
When `liquidar`
Then el fichero del grupo queda byte a byte igual

### Scenario 8: ayuda

When `ayuda`
Then aparece la fila `liquidar "<grupo>"` con la descripción `propone los pagos mínimos para dejar las cuentas a cero`

## Repository Research

### Files Inspected

- `AGENTS.md`, `ARCHITECTURE.md`, `CONTEXT.md`, `docs/domain-model.md` (reglas 8–10, 13–15), `docs/build-brief.md`, `docs/risks-and-open-questions.md`, `feature_list.json`, `package.json`.
- `src/cli.ts`: tabla `ORDENES` y la ayuda que sale de ella.
- `src/ordenes/gasto-anotar.ts`: patrón para leer el grupo, los errores y `falloDeUso`.
- `src/ordenes/orden.ts`, `src/argumentos.ts`, `src/ordenes/texto.ts`.
- `src/almacen.ts`: `leerGrupo` devuelve `leido | no-existe | ilegible`.
- `src/dominio/gasto.ts`: `repartirIgual` y `compararNombres` (regla 13). `src/dominio/dinero.ts`: `formatearImporte`.
- `tests/gasto-anotar.test.ts`: estilo de los tests de CLI con `mkdtempSync` y `CUENTAS_DIR`.
- `PROGRESS.md` no existe.

### Existing Patterns To Follow

- Una orden por fichero en `src/ordenes/` con `export const USO_...` y una función `Orden`.
- Las reglas de dominio son puras, en `src/dominio/`, sin módulos de Node. Los errores de usuario devuelven `codigo: 1` y no lanzan.
- Los importes son enteros en céntimos y se muestran con `formatearImporte`.
- El orden alfabético se hace con `compararNombres`, de `src/dominio/gasto.ts`.

### Current Gaps

- No hay ninguna función de saldos (regla 8). Hay que crearla.
- `detalle(error)` es privada en `gasto-anotar.ts`. Se puede duplicar o mover a `src/ordenes/texto.ts`, lo que resulte más simple.

## Technical Approach

**`src/dominio/saldo.ts`**: `calcularSaldos(grupo: GrupoConGastos): Saldo[]`, donde `Saldo = { miembro: string; centimos: number }`. Hay una entrada por miembro, en el orden de `grupo.miembros`. El pagador suma el importe y cada participante resta su parte de `repartirIgual`. Cuando existan los pagos, se ampliará esta función.

**`src/dominio/liquidacion.ts`**: `liquidar(saldos: readonly Saldo[]): PagoPropuesto[]`, donde `PagoPropuesto = { paga: string; recibe: string; centimos: number }`. Es pura y solo depende de los saldos, no de los gastos. Los pasos:

1. Quitar los saldos que son cero y ordenar a los demás con `compararNombres`. Quedan los índices 0..n−1, y el bit i de una máscara representa al miembro i. Si n = 0, devuelve `[]`.
2. Calcular `suma[mask]` para todas las máscaras y `mejor[mask]`, que es el máximo número de subgrupos de suma cero en que se puede partir `mask`. Se calcula en O(2ⁿ·n) así: `mejor[mask] = max_i mejor[mask sin i] + (suma[mask] === 0 ? 1 : 0)`. El valor solo importa en las máscaras de suma cero. Hay que evitar el algoritmo 3ⁿ de enumerar submáscaras de todas las máscaras.
3. Reconstrucción canónica (regla 14):
   - Se parte de R = todos los miembros. Sea f el primer miembro de R.
   - Entre las submáscaras S ⊆ R que contienen f, con `suma[S] === 0` y `mejor[R ^ S] === mejor[R] − 1` (o R ^ S vacía y `mejor[R] === 1`), se elige la menor en orden lexicográfico de su lista de índices ordenada. Como ninguna candidata contiene a otra, ese orden equivale a esto: entre dos candidatas, va primero la que contiene el bit más bajo en que se diferencian.
   - S es un subgrupo. Se repite con R ^ S hasta vaciar R.
   - Enumerar las submáscaras de R en cada paso cuesta como mucho n/2 · 2ⁿ.
4. Dentro de cada subgrupo:
   - Mientras quede un saldo distinto de cero, el que más debe paga al que más le deben `min(|deuda|, crédito)`.
   - Los empates de importe se rompen con `compararNombres`.
   - Como el subgrupo no se puede partir en otros de suma cero, salen exactamente |S| − 1 pagos.
5. Ordenar todos los pagos por `centimos` de mayor a menor, después por `paga` y después por `recibe`, los dos con `compararNombres` (regla 15).

**`src/ordenes/liquidar.ts`**:
- `USO_LIQUIDAR = 'liquidar "<grupo>"'`.
- Lee los argumentos con `leerArgumentos(args, [])` y exige exactamente un posicional.
- Lee el grupo con el mismo `try/catch` y los mismos mensajes que `gasto-anotar.ts`.
- Calcula `liquidar(calcularSaldos(grupo))`.
- Si sale `[]`, devuelve `exito("Las cuentas están a cero.")`. Si no, une las líneas `${paga} paga ${formatearImporte(centimos)} a ${recibe}` con `\n`.
- Nunca llama a `guardarGrupo`.

**`src/cli.ts`**: añadir la fila `{ palabras: ["liquidar"], uso: USO_LIQUIDAR, descripcion: "propone los pagos mínimos para dejar las cuentas a cero", ejecutar: liquidar }`.

## Expected File Changes

- `src/dominio/saldo.ts` — create; regla 8, solo con los gastos.
- `src/dominio/liquidacion.ts` — create; reglas 10, 14 y 15.
- `src/ordenes/liquidar.ts` — create; la orden.
- `src/cli.ts` — modify; una fila en `ORDENES`.
- `src/ordenes/texto.ts` y `src/ordenes/gasto-anotar.ts` — modify solo si se mueve `detalle`; opcional.
- `tests/saldo.test.ts`, `tests/liquidacion.test.ts`, `tests/liquidar.test.ts` — create.
- `tests/cli.test.ts` — modify si comprueba la ayuda completa.
- `ARCHITECTURE.md`, `README.md` — modify (see below).
- `feature_list.json` — modify; actualizar `status` cuando pase la verificación.

## Visual Design Impact

- UI involved: no, es una CLI de texto. `DESIGN.md` no aplica.

## Durable Documentation Impact

- `ARCHITECTURE.md`: update. Hay que añadir `saldo.ts` y `liquidacion.ts` a la lista de `src/dominio/`.
- `CONSTRAINTS.md`: not needed. No hay reglas MUST nuevas fuera del dominio.
- `AGENTS.md`: not needed. No cambia el flujo de trabajo.
- `README.md`: not needed: no enumera las órdenes, solo remite a `pnpm cuentas ayuda`.
- `docs/domain-model.md`: not needed. Las reglas 14 y 15 y los escenarios ya están escritos.

## Implementation Plan

1. Saldos puros y sus tests.
2. Liquidación pura y sus tests: escenarios, desempates y propiedades.
3. La orden y su fila en la CLI, con tests a través de `ejecutar`.
4. Documentación, verificación y estado en `feature_list.json`.

## Implementation Tasks

- [ ] `calcularSaldos`, con tests de la cena de 10,00 €, del taxi donde Ana no participa y de que los saldos suman cero.
- [ ] `liquidar`, con tests de los escenarios 1–5 sobre saldos directos y con un caso de n = 0.
- [ ] Test de propiedades con un PRNG con semilla, sin dependencias, sobre unos 200 casos aleatorios de 2 a 8 miembros. En cada caso:
  - aplicar los pagos deja todos los saldos a cero;
  - cada pago tiene `centimos > 0` y `paga !== recibe`;
  - el número de pagos coincide con el mínimo que da una búsqueda por fuerza bruta en el test, por ejemplo probando todas las particiones;
  - la salida respeta el orden de la regla 15.
- [ ] Test de rendimiento suave: 16 miembros con saldo distinto de cero se liquidan en menos de 1 s.
- [ ] `src/ordenes/liquidar.ts` y la fila en `src/cli.ts`.
- [ ] `tests/liquidar.test.ts`: escenarios 1, 2, 5, 6 (a–e) y 7 a través de `ejecutar`.
- [ ] Ayuda (escenario 8), ajustando `tests/cli.test.ts` si hace falta.
- [ ] Actualizar `ARCHITECTURE.md`.
- [ ] Ejecutar la verificación y actualizar `feature_list.json`.

## Verification Plan

- `pnpm typecheck` termina sin errores.
- `pnpm test` termina con todos los tests en verde, incluidos los nuevos.
- Prueba a mano con `CUENTAS_DIR=$(mktemp -d)`: `pnpm cuentas grupo crear "Piso" --miembros Ana,Bea,Carlos`, después `pnpm cuentas gasto anotar "Piso" "Cena" --importe 10 --pagador Ana` y por último `pnpm cuentas liquidar "Piso"`. Debe salir el escenario 1.
- No hay E2E aparte. Los tests de `ejecutar` son la capa de integración que pide `AGENTS.md` y no se lanzan procesos.
- Calidad (`docs/build-brief.md`): type check `pnpm typecheck`; tests `pnpm test`; lint y formato ninguno por ahora.

## Evidence To Capture

- La salida de `pnpm typecheck` y `pnpm test`, con el número de tests.
- La salida de la prueba a mano del escenario 1.

## Validator Checklist

- [ ] Solo existe la orden `liquidar`. No se registran pagos ni hay más opciones.
- [ ] Los escenarios 1–8 pasan con la salida exacta.
- [ ] El número de pagos es el mínimo exacto, contrastado con la fuerza bruta en los tests.
- [ ] El desempate (regla 14) y el orden (regla 15) son deterministas y están probados.
- [ ] `src/dominio/` no importa módulos de Node y todo se calcula en céntimos enteros.
- [ ] `liquidar` no escribe en la carpeta de datos.
- [ ] `ARCHITECTURE.md` está actualizado y `feature_list.json` tiene el estado correcto.
- [ ] `pnpm typecheck` y `pnpm test` pasan.
