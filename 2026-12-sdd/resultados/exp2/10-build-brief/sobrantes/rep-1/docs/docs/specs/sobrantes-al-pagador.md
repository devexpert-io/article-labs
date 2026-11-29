# Feature Implementation Spec: Céntimos sobrantes al pagador

## Source Feature

- `id`: sobrantes-al-pagador
- `area`: dominio (reparto de gastos)
- `depends_on`: []
- `status`: not_started
- `source`: `feature_list.json`

## Goal

Cambiar el reparto a partes iguales (regla 4 de `docs/domain-model.md`) para que, cuando sobran céntimos y el pagador es uno de los participantes, el pagador se lleve **uno** de esos céntimos. Los demás céntimos sobrantes van de uno en uno, por orden alfabético (regla 13), al resto de participantes. Si el pagador no participa, no se lleva nada y todos los sobrantes van por orden alfabético, como hasta ahora. Nadie recibe más de un céntimo de más.

La regla vale para todos los gastos, también para los ya anotados (regla 14): las partes no se guardan, se recalculan siempre.

## Non-Goals

- Cambiar el formato de los ficheros del grupo o guardar las partes.
- Conservar la regla antigua para los gastos ya anotados.
- Cambiar el formato o el orden de la salida de `gasto anotar`: las partes se siguen listando por orden alfabético y solo cambian los importes.
- Añadir órdenes nuevas (por ejemplo, listar gastos o ver saldos) para enseñar las partes de gastos antiguos.
- Otros modos de reparto o elegir quién se lleva los sobrantes.

## Job Story

Cuando anoto un gasto que no se divide exacto entre los participantes,
quiero que el céntimo de más le toque a quien adelantó el dinero, si participa,
para que no pague de más un miembro que no ha puesto nada.

## Users And Permissions

- Miembro que usa la CLI: anota gastos como hasta ahora. No hay roles ni permisos, y el cambio no afecta al acceso.

## Acceptance Scenarios

Todos los nombres de los ejemplos están ya resueltos a los del grupo.

### Scenario 1: el pagador participa y no es el primero por orden alfabético

Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos
When se anota "Cena" de 10,00 € que paga Carlos, sin indicar participantes
Then la salida es `Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Carlos. Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.`

### Scenario 2: sobran varios céntimos y el pagador se lleva solo uno

Given el grupo "Viaje a Oporto" con Bea, carlos, Ángel y Dani
When se anota "Peaje" de 10,02 € que paga Dani
Then la salida es `... Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.`

### Scenario 3: sobran tres céntimos entre cuatro

Given los participantes Ángel, Bea, carlos y Dani, y Dani como pagador
When se reparten 10,03 €
Then las partes son Ángel 2,51 €, Bea 2,51 €, carlos 2,50 € y Dani 2,51 €

### Scenario 4: el pagador participa y ya era el primero por orden alfabético

Given los participantes Ángel, Bea, carlos y Dani, y Ángel como pagador
When se reparten 10,02 €
Then las partes son Ángel 2,51 €, Bea 2,51 €, carlos 2,50 € y Dani 2,50 €, igual que con la regla antigua

### Scenario 5: el pagador no participa

Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos
When se anota "Taxi" de 10,01 € que paga Ana, con `--participantes "Bea, Carlos"`
Then la salida termina en `pagado por Ana. Partes: Bea 5,01 € y Carlos 5,00 €.`

### Scenario 6: la división es exacta

Given los participantes Ana, Bea y Carlos, y Carlos como pagador
When se reparten 9,00 €
Then cada uno tiene 3,00 € y el pagador no se lleva nada de más

### Scenario 7: un solo céntimo

Given los participantes Ana, Bea y Carlos, y Carlos como pagador
When se reparte 0,01 €
Then las partes son Ana 0,00 €, Bea 0,00 € y Carlos 0,01 €

### Scenario 8: invariantes

Given cualquier importe de 1 a 2000 céntimos, entre 1 y 6 participantes y cualquier pagador, participe o no
When se reparte
Then las partes suman el importe, la diferencia entre la mayor y la menor es como mucho 1 céntimo y, si sobran céntimos y el pagador participa, la parte del pagador es la mayor

## Repository Research

### Files Inspected

- `AGENTS.md`, `ARCHITECTURE.md`, `CONTEXT.md` — convenciones, capas y glosario.
- `docs/domain-model.md` — reglas 4, 5, 13 y 14 (ya actualizadas en la discovery).
- `docs/build-brief.md`, `docs/risks-and-open-questions.md` — alcance y riesgo aceptado.
- `feature_list.json` — feature y su verificación.
- `src/dominio/gasto.ts` — `repartirIgual(importeCentimos, participantes)` y `compararNombres`.
- `src/ordenes/gasto-anotar.ts` — el único sitio que llama a `repartirIgual` (línea 65) para redactar la salida.
- `tests/gasto.test.ts`, `tests/gasto-anotar.test.ts` — tests que hoy suponen la regla antigua.
- `README.md` — no menciona los sobrantes.
- `PROGRESS.md` no existe.

### Existing Patterns To Follow

- Las reglas de dominio van en funciones puras dentro de `src/dominio/`, sin importar Node.
- Importes en céntimos enteros.
- Orden alfabético con `compararNombres` (usa `claveDeNombre`: no distingue mayúsculas ni tildes).
- La CLI se prueba con `ejecutar` y una carpeta temporal en `CUENTAS_DIR` (ver `tests/gasto-anotar.test.ts`).
- El comentario de cabecera de `src/dominio/gasto.ts` lista las reglas que implementa.

### Current Gaps

- No hay ninguna orden que muestre las partes de un gasto ya guardado, así que la regla 14 no se puede comprobar por la CLI. Basta con que `repartirIgual` dependa solo de los datos guardados del gasto (`importeCentimos`, `participantes`, `pagador`). No hay que añadir ninguna orden para esto.

## Technical Approach

Cambiar la firma a `repartirIgual(importeCentimos: number, participantes: readonly string[], pagador: string): Parte[]`. Es la opción de un parámetro más que quedó abierta en los riesgos. Así la función sigue sin depender del tipo `Gasto` y las pruebas son directas.

Algoritmo:

1. Ordenar a los participantes con `compararNombres`, como ahora.
2. `base = Math.floor(importe / n)` y `sobrantes = importe % n`.
3. El pagador participa si hay un participante con la misma `claveDeNombre` que el pagador. Hoy los nombres ya llegan resueltos, pero así la comparación es robusta.
4. Si `sobrantes > 0` y el pagador participa, el pagador recibe `base + 1`. Los primeros `sobrantes - 1` del resto de participantes, en orden alfabético, reciben `base + 1`, y los demás `base`.
5. Si no, se reparte igual que ahora: los primeros `sobrantes` en orden alfabético reciben `base + 1`.
6. Devolver las partes en orden alfabético, como ahora.

En `src/ordenes/gasto-anotar.ts`, pasar `gasto.pagador` en la llamada. No cambia nada más de la orden.

## Expected File Changes

- `src/dominio/gasto.ts` — modificar `repartirIgual` y su comentario. Añadir la regla 14 al comentario de cabecera.
- `src/ordenes/gasto-anotar.ts` — modificar; pasar `gasto.pagador` a `repartirIgual`.
- `tests/gasto.test.ts` — modificar los tests de `repartirIgual` para la firma y la regla nuevas. Añadir los escenarios 3, 4, 6 y 7 y la propiedad del escenario 8.
- `tests/gasto-anotar.test.ts` — actualizar:
  - el escenario 1: nombre y salida, porque el céntimo pasa a Carlos;
  - el escenario 2: la salida del escenario 2 de esta spec.

  Añadir el escenario 5 de esta spec (pagador que no participa, con sobrante).

## Visual Design Impact

- UI involved: no (CLI de texto; el formato de la salida no cambia)
- Design source: not applicable
- New design artifact required: no

## Durable Documentation Impact

- `ARCHITECTURE.md`: not needed. Las capas y los datos no cambian, y la frase "se recalculan con `repartirIgual`" sigue siendo cierta.
- `CONSTRAINTS.md`: not needed. No existe y la feature no añade reglas MUST.
- `AGENTS.md`: not needed. El flujo de trabajo no cambia.
- `docs/domain-model.md`: not needed. Ya se actualizó en la discovery con las reglas 4 y 14, los ejemplos y el caso límite. El implementador comprueba que el código coincide con lo que dice.
- `CONTEXT.md`, `README.md`: not needed. No describen el destino de los sobrantes.

## Implementation Plan

1. Actualizar primero los tests de dominio con los escenarios de esta spec y comprobar que fallan.
2. Cambiar `repartirIgual` en `src/dominio/gasto.ts`.
3. Pasar el pagador desde `src/ordenes/gasto-anotar.ts`.
4. Actualizar los tests de la CLI y ejecutar la verificación completa.

## Implementation Tasks

- [ ] En `tests/gasto.test.ts`, reescribir los tests de `repartirIgual` con la firma nueva: escenarios 2, 3, 4, 6 y 7, más el caso de un solo participante.
- [ ] En `tests/gasto.test.ts`, sustituir la propiedad actual por la del escenario 8, con varios pagadores, incluido uno que no participa.
- [ ] Cambiar `repartirIgual` según el algoritmo de "Technical Approach" y actualizar los comentarios.
- [ ] Actualizar la llamada en `src/ordenes/gasto-anotar.ts`.
- [ ] En `tests/gasto-anotar.test.ts`, actualizar los escenarios 1 y 2 y añadir el escenario 5 de esta spec.
- [ ] Ejecutar `pnpm typecheck` y `pnpm test`.
- [ ] Prueba a mano con `CUENTAS_DIR` en una carpeta temporal (ver "Verification Plan").

## Verification Plan

- `pnpm typecheck`: sin errores.
- `pnpm test`: todos los tests pasan, incluidos los escenarios 1 a 8.
- A mano:

  ```sh
  export CUENTAS_DIR=$(mktemp -d)
  pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos
  pnpm cuentas gasto anotar "Piso Lavapiés" Cena --importe 10,00 --pagador Carlos
  ```

  Resultado esperado: la salida termina en `Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.`
- E2E: el repo no tiene una orden E2E aparte. Los tests de `tests/gasto-anotar.test.ts` llevan la orden de principio a fin a través de `ejecutar` y bastan.

Code quality commands (de `AGENTS.md`, "Verificación"):

- Tipos: `pnpm typecheck`
- Tests: `pnpm test`
- Lint y formato: ninguno de momento. El proyecto no los tiene configurados (`docs/build-brief.md`).

## Evidence To Capture

- Salida de `pnpm typecheck` y `pnpm test`, con el número de tests.
- La salida de la prueba a mano.
- Actualizar `status` y la evidencia en `feature_list.json`. `PROGRESS.md` no existe: no crearlo salvo que se pida.

## Validator Checklist

- [ ] Si el pagador participa y sobran céntimos, se lleva exactamente uno. El resto va por orden alfabético a los demás participantes.
- [ ] Si el pagador no participa, el reparto es el de antes.
- [ ] Nadie recibe más de un céntimo de más y las partes suman el importe.
- [ ] La salida de `gasto anotar` mantiene el formato y el orden alfabético.
- [ ] El formato de los ficheros no cambia.
- [ ] Los escenarios 1 a 8 están cubiertos por tests que pasan.
- [ ] `pnpm typecheck` y `pnpm test` pasan.
- [ ] `feature_list.json` está actualizado.
- [ ] No hay órdenes nuevas ni cambios fuera de los ficheros listados.
