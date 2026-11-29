# Feature Implementation Spec: Céntimos sobrantes al pagador

## Source Feature

- `id`: sobrantes-al-pagador
- `area`: dominio (reparto de gastos)
- `depends_on`: []
- `status`: not_started (al planificar)
- `source`: `feature_list.json`

## Goal

Cambiar la regla de reparto a partes iguales (regla 4 de `docs/domain-model.md`) para que el pagador, que es quien ha adelantado el dinero, sea el primero en llevarse un céntimo sobrante. Si el pagador participa y sobran céntimos, se lleva uno solo. Los demás sobrantes se reparten de uno en uno por orden alfabético (regla 13) entre el resto de participantes. Nadie recibe más de un céntimo de más, las partes suman exactamente el importe (regla 5) y todo se calcula en céntimos enteros.

## Decisiones de planificación

1. **El pagador se lleva solo un céntimo** de los sobrantes, nunca más (confirmado por el responsable del producto). El caso límite "nadie recibe más de un céntimo de más" se mantiene.
2. **Si el pagador no está entre los participantes**, no se le puede dar parte. Los sobrantes se reparten como hasta ahora: de uno en uno por orden alfabético entre todos los participantes.

## Non-Goals

- No cambiar el orden en que se devuelven ni se muestran las partes: siguen saliendo por orden alfabético (`compararNombres`), también la del pagador.
- No guardar las partes en el fichero del grupo ni cambiar su formato (`ARCHITECTURE.md`, sección Datos).
- No añadir opciones a la CLI (por ejemplo, elegir a quién van los sobrantes).
- No implementar saldos, pagos ni liquidación.
- No migrar datos: los gastos ya guardados no cambian en disco (ver Riesgos).

## Job Story

Cuando anoto un gasto que no se divide exacto entre los participantes,
quiero que el primer céntimo sobrante vaya al pagador,
para que quien adelantó el dinero cargue antes que nadie con ese céntimo y el resto se reparta igual que siempre.

## Users And Permissions

- Cualquier persona que use la CLI. No hay cuentas ni permisos (`CONTEXT.md`: un Miembro es solo un nombre).

## Acceptance Scenarios

Las partes se muestran siempre por orden alfabético, sin distinguir mayúsculas ni tildes.

### Escenario 1: un sobrante, el pagador participa

Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos
When se anota "Cena" de 10,00 € pagada por Carlos, sin indicar participantes
Then la salida es `Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Carlos. Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.`

### Escenario 2: varios sobrantes, uno al pagador y el resto por orden alfabético

Given el grupo "Viaje a Oporto" con Bea, carlos, Ángel y Dani
When se anota "Peaje" de 10,02 € pagado por Dani
Then Dani tiene 2,51 €, Ángel 2,51 €, Bea 2,50 € y carlos 2,50 €
And la salida dice `Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.`

### Escenario 3: el pagador es el primero por orden alfabético

Given el mismo grupo "Viaje a Oporto"
When se anota un gasto de 10,02 € pagado por Ángel
Then Ángel tiene 2,51 € (su céntimo de pagador), Bea 2,51 € (el siguiente sobrante por orden alfabético), carlos 2,50 € y Dani 2,50 €
And Ángel no recibe un segundo céntimo.

### Escenario 4: el pagador no participa

Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos
When se anota "Taxi" de 10,01 € pagado por Ana entre Bea y Carlos
Then las partes son `Bea 5,01 € y Carlos 5,00 €` (reparto alfabético, como antes) y Ana no tiene parte

### Escenario 5: importe exacto

Given 9,00 € entre Ana, Bea y Carlos pagado por Bea
Then cada parte es 3,00 € y nadie recibe céntimos de más

### Escenario 6: un solo participante

Given 9,99 € con Bea como única participante (pague quien pague)
Then Bea tiene 9,99 €

### Escenario 7: el pagador se reconoce por su clave

Given `repartirIgual(1000, ["Ana", "Bea", "Ángel"], "angel")`
Then el céntimo sobrante va a "Ángel": el pagador se busca entre los participantes con `claveDeNombre`, igual que en el resto del dominio. (Desde la CLI el pagador ya llega resuelto al nombre guardado, pero la función no debe depender de eso.)

### Propiedades (para todo importe y número de participantes, con el pagador dentro y fuera)

- Las partes suman exactamente el importe.
- Cada parte es `floor(importe / n)` o `floor(importe / n) + 1`: nadie recibe más de un céntimo de más.
- Exactamente `importe % n` participantes reciben el céntimo de más.
- Si el pagador participa y `importe % n > 0`, el pagador está entre ellos. Los demás que lo reciben son los `importe % n - 1` primeros por orden alfabético, sin contar al pagador.
- Si el pagador no participa, lo reciben los `importe % n` primeros participantes por orden alfabético.

## Repository Research

### Files Inspected

- `AGENTS.md`, `CONTEXT.md`, `ARCHITECTURE.md`, `docs/domain-model.md`: convenciones, glosario, capas y reglas 4, 5 y 13.
- `feature_list.json`: una sola feature. No existen `PROGRESS.md` ni specs anteriores en `docs/specs/`.
- `src/dominio/gasto.ts`: `repartirIgual(importeCentimos, participantes)` ordena con `compararNombres` y da +1 a los `importe % n` primeros. Es el único sitio donde vive la regla.
- `src/ordenes/gasto-anotar.ts`: el único sitio de `src/` que llama a `repartirIgual`. Muestra las partes después de anotar.
- `tests/gasto.test.ts`: tests de `repartirIgual` que fijan la regla alfabética.
- `tests/gasto-anotar.test.ts`: escenarios 1 y 2 de la CLI, con las partes alfabéticas en la salida.
- `package.json`: `pnpm typecheck` (tsc) y `pnpm test` (vitest). No hay un comando E2E aparte.
- `README.md`: no menciona el reparto de los sobrantes.
- No existen y no se inspeccionaron: `PROGRESS.md`, `CONSTRAINTS.md`, `DESIGN.md`, `docs/adr/`.

### Existing Patterns To Follow

- Cada regla de dominio va en una función pura de `src/dominio/`, sin módulos de Node.
- Los nombres se comparan siempre con `claveDeNombre` / `compararNombres` (`src/dominio/grupo.ts`, `src/dominio/gasto.ts`).
- La CLI se prueba con `ejecutar` y una carpeta temporal en `CUENTAS_DIR`.
- Cada función de dominio lleva un comentario de cabecera en español con la regla que aplica.

### Current Gaps

- No hay `PROGRESS.md`. La evidencia se apunta en `feature_list.json` (y en `PROGRESS.md` si el flujo del arnés lo crea).

## Technical Approach

Cambiar la firma a `repartirIgual(importeCentimos: number, participantes: readonly string[], pagador: string): Parte[]`.

1. Ordenar los participantes con `compararNombres` (como ahora).
2. Calcular `base = Math.floor(importe / n)` y `sobrantes = importe % n`.
3. Buscar al pagador entre los participantes ordenados comparando con `claveDeNombre`.
4. Formar la lista de quienes reciben un céntimo de más:
   - si el pagador está: `[pagador, ...resto de participantes en orden alfabético].slice(0, sobrantes)`;
   - si no está: `ordenados.slice(0, sobrantes)`.
5. Devolver las partes en orden alfabético: `base + 1` para quien esté en esa lista y `base` para los demás.

En `gasto-anotar.ts`, pasar `gasto.pagador` como tercer argumento. El parámetro es obligatorio, así el compilador avisa de cualquier llamada que se quede sin él.

## Expected File Changes

- `src/dominio/gasto.ts`: modificar. Nueva firma y nueva regla en `repartirIgual`, y su comentario actualizado.
- `src/ordenes/gasto-anotar.ts`: modificar. Pasar `gasto.pagador`.
- `tests/gasto.test.ts`: modificar. Reescribir los tests de `repartirIgual` con los escenarios 1 a 7 y las propiedades.
- `tests/gasto-anotar.test.ts`: modificar. Escenario 1: la salida nueva y el título (ya no "es para Ana aunque pague Carlos"). Escenario 2: la salida nueva, `Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €`. Añadir el escenario 4 (pagador que no participa con 10,01 €).
- `docs/domain-model.md`: modificar. Ver la sección siguiente.

## Visual Design Impact

- UI involved: no. Solo cambian los importes de las partes en la salida de texto de `gasto anotar`.
- Design source: no aplica. New design artifact required: no.

## Durable Documentation Impact

- `docs/domain-model.md`: actualizar, porque es la fuente de verdad de la regla.
  - Regla 4: si sobran céntimos y el pagador participa, el pagador se lleva uno. Los demás se reparten de uno en uno por orden alfabético entre el resto de participantes. Si el pagador no participa, todos se reparten por orden alfabético. Ejemplo: 10,02 € entre Ángel, Bea, carlos y Dani que paga Dani son 2,51 € para Dani y Ángel, y 2,50 € para Bea y carlos.
  - Regla 13: sin cambios de fondo. El orden alfabético sigue valiendo para los sobrantes que no van al pagador.
  - Caso límite "Importe que no se divide exacto": se mantiene ("nadie recibe más de un céntimo de más").
  - Escenario "Cena de 10,00 € que paga Ana": sigue siendo correcto (Ana es la pagadora y además la primera por orden alfabético).
- `CONTEXT.md`: actualizar si se quiere. En "Céntimos sobrantes" se puede añadir "El primero va al pagador". No cambia ningún término.
- `ARCHITECTURE.md`: no hace falta. No cambian las capas, los datos ni las dependencias (las partes se siguen recalculando con `repartirIgual`).
- `CONSTRAINTS.md`: no hace falta. No hay ninguna regla nueva de tipo MUST para agentes.
- `AGENTS.md`: no hace falta. No cambia el flujo de trabajo.

## Riesgos

- **El cambio afecta a los gastos ya anotados.** Las partes no se guardan, así que esos gastos se recalcularán con la regla nueva cada vez que se muestren (y en los saldos futuros). Hoy solo `gasto anotar` muestra partes, y solo las del gasto recién anotado, así que no se nota. Queda apuntado para cuando haya saldos.
- **Hay que leer bien el escenario 3.** Cuando el pagador también es el primero por orden alfabético, el siguiente céntimo va al siguiente participante por orden alfabético, no otra vez al pagador.

## Implementation Plan

1. Actualizar la regla 4 de `docs/domain-model.md`.
2. Escribir los tests nuevos de `repartirIgual` y de la CLI (al principio fallan).
3. Cambiar `repartirIgual` y su llamada en `gasto-anotar.ts`.
4. Ejecutar `pnpm typecheck` y `pnpm test`, y probar a mano.

## Implementation Tasks

- [ ] Reescribir la regla 4 (y su ejemplo) en `docs/domain-model.md`.
- [ ] Tests de `repartirIgual`: escenarios 1 a 7 y las propiedades, con un bucle de importe × n en el que el pagador participa (en cada posición) y no participa.
- [ ] Ajustar los escenarios 1 y 2 de `tests/gasto-anotar.test.ts` y añadir el del pagador que no participa con 10,01 €.
- [ ] Añadir el parámetro `pagador` a `repartirIgual` e implementar la regla.
- [ ] Pasar `gasto.pagador` en `src/ordenes/gasto-anotar.ts`.
- [ ] (Opcional) Añadir "El primero va al pagador" a `CONTEXT.md`.
- [ ] Actualizar `feature_list.json` (estado y evidencia).

## Verification Plan

- `pnpm typecheck`: sin errores.
- `pnpm test`: todo en verde, también los tests nuevos.
- A mano, con una carpeta temporal:
  ```sh
  export CUENTAS_DIR=$(mktemp -d)
  pnpm cuentas grupo crear "Viaje a Oporto" --miembros Bea,carlos,Ángel,Dani
  pnpm cuentas gasto anotar "Viaje a Oporto" Peaje --importe 10,02 --pagador Dani
  # → ... Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.
  pnpm cuentas gasto anotar "Viaje a Oporto" Gasolina --importe 10,02 --pagador Ángel
  # → ... Partes: Ángel 2,51 €, Bea 2,51 €, carlos 2,50 € y Dani 2,50 €.
  pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos
  pnpm cuentas gasto anotar "Piso Lavapiés" Taxi --importe 10,01 --pagador Ana --participantes Bea,Carlos
  # → ... Partes: Bea 5,01 € y Carlos 5,00 €.
  ```
- E2E: no hay un comando E2E aparte. Los tests de la CLI a través de `ejecutar` cubren el flujo visible.

Comandos de calidad (de `AGENTS.md`): `pnpm typecheck` y `pnpm test`.

## Evidence To Capture

- La salida de `pnpm typecheck` y de `pnpm test` (número de tests que pasan).
- La salida de las órdenes manuales de arriba.
- Los nombres de los tests nuevos de `tests/gasto.test.ts` y `tests/gasto-anotar.test.ts`.

## Validator Checklist

- [ ] Si el pagador participa y sobran céntimos, se lleva exactamente uno y nunca más.
- [ ] Los demás sobrantes van de uno en uno por orden alfabético entre los otros participantes.
- [ ] Si el pagador no participa, el reparto es el alfabético de antes.
- [ ] Nadie recibe más de un céntimo de más y las partes suman el importe (test de propiedades).
- [ ] Las partes se siguen mostrando por orden alfabético.
- [ ] El fichero JSON del grupo no cambia de formato.
- [ ] `docs/domain-model.md` describe la regla nueva y no queda texto que la contradiga.
- [ ] No hay dependencias nuevas, el dominio no usa módulos de Node y todo está en español.
- [ ] `pnpm typecheck` y `pnpm test` pasan.
- [ ] `feature_list.json` está actualizado y no hay trabajo fuera de esta feature.
