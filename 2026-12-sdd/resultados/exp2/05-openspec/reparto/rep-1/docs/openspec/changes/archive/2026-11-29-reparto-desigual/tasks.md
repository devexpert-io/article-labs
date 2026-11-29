# Tareas

## 1. Reparto ponderado en el dominio

- [x] 1.1 Añadir `repartirPorPesos(importeCentimos, participantes, pesos)` en `src/dominio/gasto.ts` (suelo y resto con `BigInt`, sobrantes a quien más perdió al redondear con desempate alfabético, partes en orden alfabético) y verificar con tests en `tests/gasto.test.ts`: 1,00 € con `Ana=1,Bea=2` da Ana 0,33 € y Bea 0,67 €; 10,00 € con `Bea=2,Ana=1` da Ana 3,33 € y Bea 6,67 €; 0,99 € con 50/30/20 da 49, 30 y 20 céntimos; 0,01 € con `Bea=50,Ana=50` da el céntimo a Ana; pesos iguales dan lo mismo que `repartirIgual`; las partes suman el importe para varios importes y pesos; un importe cercano a `MAX_SAFE_INTEGER` con pesos grandes no pierde precisión.
- [x] 1.2 Añadir `RepartoDesigual`, el campo opcional `reparto` de `Gasto` y `partesDelGasto(gasto)`, y verificar con tests que un gasto sin `reparto` da `repartirIgual` y uno con `reparto` da `repartirPorPesos`.
- [x] 1.3 Documentar en `docs/domain-model.md` el reparto por porcentajes y por partes (reglas nuevas: sobrantes a quien más perdió al redondear y empates por orden alfabético, con el ejemplo de 1,00 € con `Ana=1,Bea=2`; porcentajes que suman 100; valores enteros > 0) y verificar que cada regla nueva tiene su test en `tests/gasto.test.ts`.

## 2. Anotar un gasto desigual en el dominio

- [x] 2.1 Ampliar `DatosDelGasto` con `reparto?: { tipo, entradas: { nombre, valor }[] }` y hacer que `anotarGasto` resuelva los nombres reutilizando la lógica de `resolverParticipantes`, valide cada valor como entero > 0 y la suma 100 de los porcentajes, y guarde `participantes` en el orden escrito y `reparto.pesos` paralelos. Verificar con tests en `tests/gasto.test.ts`: caso correcto, nombres con otra grafía, no miembro, repetido, valor 0 / negativo / no entero, porcentajes `Ana=60,Bea=30` con el mensaje exacto `Los porcentajes suman 90 % y tienen que sumar 100 %.`, y el resto de mensajes de design.md; y que sin `reparto` el gasto resultante sigue sin ese campo.

## 3. Fichero del grupo

- [x] 3.1 Validar `reparto` en `problemaDelGasto` (`src/almacen.ts`) según design.md, aceptando su ausencia, y verificar con tests en `tests/gasto-anotar.test.ts` que un fichero con un gasto antiguo sin `reparto` se amplía sin cambiarlo y que `tipo` desconocido, pesos de otra longitud, peso no entero o porcentajes que no suman 100 dan "no se puede leer" y no tocan el fichero.
- [x] 3.2 Actualizar la sección «Datos» de `ARCHITECTURE.md` (campo `reparto`, que las partes se recalculan con `partesDelGasto`) y verificar que describe lo que escribe `guardarGrupo`.

## 4. Orden `gasto anotar`

- [x] 4.1 En `src/ordenes/gasto-anotar.ts`, aceptar `--porcentajes` y `--partes`, rechazar con el uso cuando se combinan dos de `--participantes`/`--porcentajes`/`--partes`, separar los elementos `Nombre=número` (error de uso si falta `=`) y pasarlos a `anotarGasto`. Verificar con tests a través de `ejecutar` en `tests/gasto-anotar.test.ts` todos los escenarios de `specs/reparto-de-gastos/spec.md` (salidas exactas, código 1 y fichero sin cambios en los errores, y el contenido JSON guardado con `reparto`).
- [x] 4.2 Redactar la confirmación con `partesDelGasto` en lugar de `repartirIgual` y verificar con el test de la lista en otro orden (`Carlos=20,Ana=50,Bea=30` → `Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`) y con los tests existentes del reparto a partes iguales sin cambios.
- [x] 4.3 Actualizar `USO_GASTO_ANOTAR` y la descripción de la orden en `src/cli.ts` según design.md, y verificar con `tests/cli.test.ts` (ajustando lo que compruebe la ayuda) y con `pnpm cuentas ayuda`.

## 5. Verificación de conjunto

- [x] 5.1 Ejecutar `pnpm typecheck` y `pnpm test` sin errores.
- [x] 5.2 Probar a mano con `CUENTAS_DIR` en una carpeta temporal: crear un grupo, anotar un gasto por porcentajes, otro por partes y otro a partes iguales, y comprobar las confirmaciones y el JSON guardado.
