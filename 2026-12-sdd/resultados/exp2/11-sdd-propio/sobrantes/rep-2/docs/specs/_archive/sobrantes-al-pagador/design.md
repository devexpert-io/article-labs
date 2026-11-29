# Diseño: Céntimos sobrantes al pagador

## Arquitectura

- `src/dominio/gasto.ts`: cambia `repartirIgual` para que reciba también el pagador. Sigue siendo una función pura y sigue en la capa de dominio.
- `src/ordenes/gasto-anotar.ts`: pasa `gasto.pagador` a `repartirIgual`. No cambia nada más de la orden ni sus mensajes.
- No se crean módulos ni órdenes nuevas. `src/almacen.ts` no cambia.

## Librerías

No se añade ninguna. Solo TypeScript y la biblioteca estándar de Node, como pide `AGENTS.md`.

## Datos

El formato del fichero no cambia: las partes no se guardan y se recalculan con `repartirIgual` (ver `ARCHITECTURE.md`). Por eso los gastos ya anotados pasan a repartirse con la regla nueva sin migración (R5). No se reescribe ningún fichero.

## Seguridad y restricciones

- Todo el cálculo se hace en céntimos enteros (regla 1). Nada de decimales.
- Las partes suman exactamente el importe (regla 5) y se diferencian como mucho en un céntimo (R4).
- `leerGrupo` ya garantiza que pagador y participantes son miembros, así que `repartirIgual` no valida nombres.

## Decisiones de implementación

- D1. "Los céntimos sobrantes van al pagador" significa que se suman a la **parte** del pagador, igual que hoy se suman a la parte de quien va primero en el alfabeto: el pagador asume el céntimo que no cuadra y los demás pagan la parte exacta. — Motivo: el usuario delegó esta decisión; es la lectura coherente con la definición de `Parte` y de "céntimos sobrantes" en `CONTEXT.md` y con su respuesta "el pagador se lleva uno… nadie recibe más de un céntimo de más". — Afecta a: R1, R2, R6.
- D2. La firma pasa a ser `repartirIgual(importeCentimos: number, participantes: readonly string[], pagador: string): Parte[]`. El pagador es obligatorio para que ningún sitio se quede con el reparto antiguo sin que lo avise `pnpm typecheck`. — Motivo: el reparto depende ahora del pagador. — Afecta a: R1, R2, R3, R5.
- D3. Algoritmo: se ordenan los participantes con `compararNombres`; `base = floor(importe / n)`, `sobrantes = importe % n`. Si `sobrantes > 0` y el pagador está entre los participantes, el pagador recibe `base + 1` y los `sobrantes - 1` restantes van de uno en uno a los demás participantes en orden alfabético. Si no, los `sobrantes` van de uno en uno a todos en orden alfabético, como hasta ahora. — Motivo: respuestas 2 y 3 del usuario. — Afecta a: R1, R2, R3, R4.
- D4. El pagador se reconoce entre los participantes comparando con `claveDeNombre`, no con igualdad exacta de texto. — Motivo: es como el dominio compara nombres (regla 3) y protege frente a ficheros con el mismo nombre escrito distinto. — Afecta a: R1, R5.
- D5. Las partes se devuelven en orden alfabético, como hoy, sea quien sea el pagador. — Motivo: la salida de `gasto anotar` las enumera en ese orden y no se pide cambiarlo. — Afecta a: R1, R2, R3.
- D6. Se actualizan en `docs/domain-model.md` la regla 4 (texto y ejemplo con la cena que paga Carlos: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €) y el comentario de `repartirIgual`. El escenario "Cena de 10,00 € que paga Ana" ya da a Ana 3,34 € y sigue igual, pero se revisa para que la explicación cite al pagador y no el orden alfabético. El caso límite "nadie recibe más de un céntimo de más" sigue siendo cierto y se mantiene. — Motivo: respuesta 5 del usuario. — Afecta a: R6.
- D7. Los tests existentes de la regla 4 se actualizan: los de `repartirIgual` en `tests/gasto.test.ts` y los escenarios 1 y 2 de `tests/gasto-anotar.test.ts`. R5 se prueba en `tests/gasto.test.ts` con los datos del gasto tal como se guardan, y a través de `ejecutar` escribiendo antes un fichero antiguo en una carpeta temporal de `CUENTAS_DIR`, anotando un gasto nuevo y comprobando que el gasto antiguo del fichero no cambia. — Motivo: `AGENTS.md` pide probar las reglas de dominio con tests y la CLI a través de `ejecutar`. — Afecta a: R1–R5.
