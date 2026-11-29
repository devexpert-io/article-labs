# Tasks

## 1. Reparto ponderado en el dominio

- [x] 1.1 Añadir `repartirPorPesos(importeCentimos, participantes, pesos)` en `src/dominio/gasto.ts` (cociente y resto enteros con `BigInt`, sobrantes de uno en uno por mayor resto y, si empatan, por `compararNombres`; partes devueltas por orden alfabético) y reescribir `repartirIgual` sobre ella; verificar con tests en `tests/gasto.test.ts`: 10,00 € con pesos 2/1 da Ana 6,67 € y Bea 3,33 €, 1,00 € con Ana=1, Bea=2 da Ana 0,33 € y Bea 0,67 €, 10,01 € con Carlos=50, Bea=25, Ana=25 da Carlos 5,01 €, 10,01 € con 50/50 da Ana 5,01 € (empate), las partes suman el importe y nadie recibe más de un céntimo sobre su proporción, y un importe cercano a `MAX_SAFE_INTEGER` con pesos grandes no pierde céntimos. Los tests actuales de `repartirIgual` siguen pasando.
- [x] 1.2 Añadir el tipo `Reparto` (`forma: "porcentajes" | "partes"`, `pesos: number[]`), el campo opcional `reparto` en `Gasto` y `partesDelGasto(gasto)`; verificar con tests que un gasto sin `reparto` da las mismas partes que `repartirIgual` y uno con `reparto` las de `repartirPorPesos`.
- [x] 1.3 Añadir en el dominio una función pura que valide unos pesos para una forma (enteros seguros > 0; con porcentajes, suma 100) y devuelva el mensaje de error; verificar con tests los mensajes `El porcentaje de Ana tiene que ser un número entero mayor que cero: "33,5".`, `El número de partes de Bea tiene que ser un número entero mayor que cero: "0".` y `Los porcentajes suman 90 % y tienen que sumar 100 %.`
- [x] 1.4 Ampliar `DatosDelGasto` con `reparto?: { forma, entradas: { nombre, valor }[] }` y hacer que `anotarGasto` resuelva los nombres (mismos mensajes que con participantes: vacío, no miembro, repetido), valide los valores y guarde `participantes` y `reparto.pesos` en el orden de la lista; verificar con tests en `tests/gasto.test.ts` (nombres escritos con otras mayúsculas o espacios, `Dani` no miembro, `Ana`/`ana` repetido, grupo recibido sin cambios, sin `reparto` no se escribe el campo).
- [x] 1.5 Actualizar `docs/domain-model.md` (regla 4, reglas nuevas de porcentajes, número de partes y reparto ponderado, escenario "Ana paga el doble que Bea" y caso del mayor resto con su desempate alfabético) y `CONTEXT.md` (Reparto, Porcentaje, Número de partes y la nota frente a Parte); verificar que cada regla nueva tiene al menos un test de las tareas 1.1–1.4 y que `pnpm typecheck` y `pnpm test` pasan.

## 2. Guardar y leer el reparto

- [x] 2.1 Ampliar `problemaDelGasto` en `src/almacen.ts` para aceptar `reparto` ausente y, si está, exigir `forma` válida y `pesos` válidos de la misma longitud que `participantes` (reutilizando la validación de la tarea 1.3), devolviendo `ilegible` con motivo; verificar con tests a través de `ejecutar` que un fichero con un reparto incoherente hace fallar `gasto anotar` con `no se puede leer` y el motivo, y que un fichero antiguo sin `reparto` se amplía sin cambiar sus gastos.
- [x] 2.2 Actualizar la sección "Datos" de `ARCHITECTURE.md` (campo `reparto`, `partesDelGasto`, qué importa el almacén del dominio); verificar que describe el JSON que escribe la tarea 3.2.

## 3. Opciones de `gasto anotar`

- [x] 3.1 Añadir `porcentajes` y `partes` a las opciones de `gasto-anotar.ts` y rechazar con uso cualquier combinación de dos o más de `--participantes`, `--porcentajes` y `--partes` (`Usa solo una de las opciones --participantes, --porcentajes y --partes.`), sin leer ni tocar el grupo; verificar con tests en `tests/gasto-anotar.test.ts` que el fichero no cambia y la salida incluye `Uso: pnpm cuentas gasto anotar`.
- [x] 3.2 Trocear `--porcentajes`/`--partes` en entradas `Nombre=valor` (por comas y el primer `=`, con error `"Bea" tiene que escribirse como Nombre=valor en --partes.` si falta), pasar el reparto a `anotarGasto` y redactar la confirmación con `partesDelGasto`; verificar con tests a través de `ejecutar` todos los escenarios de `specs/reparto-de-gastos/spec.md`: mensajes exactos de 50/30/20 y de Ana=2,Bea=1 con 30,00 €, solo participan los de la lista, `Bea=100`, orden alfabético en la confirmación, errores sin guardar nada y JSON guardado con `reparto`.
- [x] 3.3 Actualizar `USO_GASTO_ANOTAR` y la descripción de la orden en `src/cli.ts`; verificar con el test de ayuda de `tests/cli.test.ts` (ajustado si compara el texto) y con `pnpm cuentas ayuda`.

## 4. Verificación final

- [x] 4.1 Ejecutar `pnpm typecheck` y `pnpm test` sin errores.
- [x] 4.2 Probar a mano con `CUENTAS_DIR` en una carpeta temporal: crear un grupo con Ana, Bea y Carlos, anotar un gasto con `--porcentajes Ana=50,Bea=30,Carlos=20` y otro con `--partes Ana=2,Bea=1`, y comprobar los mensajes y el JSON guardado.
