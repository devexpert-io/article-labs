# Tasks

## 1. Reparto ponderado en el dominio

- [x] 1.1 Añadir `repartirPorPesos(importeCentimos, pesos)` en `src/dominio/gasto.ts` (división entera y resto con `BigInt`, sobrantes por mayor resto con empates por `compararNombres`, resultado en orden alfabético) y reescribir `repartirIgual` sobre ella; verificar con tests en `tests/gasto.test.ts` para 10,01 € al 50/30/20 (5,01/3,00/2,00), 10,00 € con Ana=2,Bea=1 (6,67/3,33), 10,00 € con Bea=2,Ana=1 (Ana 3,33/Bea 6,67), 1,00 € con Ana=1,Bea=2 (0,33/0,67), el empate de 10,00 € con 1/1/1 (3,34/3,33/3,33), una prueba de que las partes suman el importe y nadie pasa de un céntimo sobre su parte exacta, y que los tests actuales de `repartirIgual` siguen pasando
- [x] 1.2 Añadir el campo opcional `reparto` a `Gasto` y la función `partesDelGasto(gasto)`; verificar con tests que un gasto sin `reparto` da lo mismo que `repartirIgual` y uno con porcentajes o partes da lo de `repartirPorPesos`
- [x] 1.3 Ampliar `DatosDelGasto` con `reparto` y validar en `anotarGasto` (nombres como en `resolverParticipantes`, enteros > 0, porcentajes que suman 100, suma de partes segura), construyendo el gasto sin la clave `reparto` cuando es a partes iguales; verificar con tests en `tests/gasto.test.ts` de cada mensaje de error del design (decisión 4), con el texto exacto `Los porcentajes suman 80 % y tienen que sumar 100 %.` y de que el grupo recibido no cambia
- [x] 1.4 Actualizar `docs/domain-model.md` (regla 4 "por defecto", reglas nuevas de porcentajes, partes y sobrantes, escenarios y casos límite) y `CONTEXT.md` (Reparto, Porcentaje, nota sobre "partes" frente a "Parte"); verificar que cada regla nueva tiene al menos un test de 1.1–1.3 que la cubre

## 2. Almacén

- [x] 2.1 Ampliar `problemaDelGasto` en `src/almacen.ts` para aceptar `reparto` ausente y validar `tipo`, `pesos` (claves = `participantes`, enteros > 0, suma 100 con porcentajes); verificar con tests de lectura que un fichero antiguo se lee igual, uno con reparto válido se lee con él, y uno con pesos que no casan da `ilegible` con `el reparto del gasto N no es válido`
- [x] 2.2 Documentar el campo `reparto` en la sección Datos de `ARCHITECTURE.md`; verificar que el ejemplo de formato coincide con lo que escribe `guardarGrupo` en el test 3.2

## 3. Orden `gasto anotar`

- [x] 3.1 Admitir `--porcentajes` y `--partes` en `src/ordenes/gasto-anotar.ts`: exclusividad con `--participantes` (error de uso), troceo `Nombre=valor` con el error de formato del design, paso a `anotarGasto`, y mensaje con `partesDelGasto`; verificar con tests en `tests/gasto-anotar.test.ts` de los escenarios de la spec: Luz 50/30/20, solo participan los de la lista, Compra 9,00 € Ana=2,Bea=1, Bea=2,Ana=1 sobre 10,00 € (Ana 3,33 € y Bea 6,67 €), 1,00 € con Ana=1,Bea=2, empate 1/1/1, partes iguales que coinciden con el reparto sin opciones (10,02 € entre cuatro), nombres resueltos y en orden (`carlos=20,béa=30,ana=50`)
- [x] 3.2 Tests de errores a través de `ejecutar` sin cambios en el fichero: no miembro (`Dani`), repetido, suma distinta de 100 (salida exacta `Los porcentajes suman 80 % y tienen que sumar 100 %.`), valores 0 / -1 / 50.5 / `dos`, elemento sin `=`, dos opciones de reparto a la vez (con `Uso:`); y un test de que el JSON guardado lleva `reparto` con `tipo` y `pesos` y que se vuelve a leer anotando un segundo gasto
- [x] 3.3 Test de compatibilidad: escribir a mano un fichero de grupo con un gasto sin `reparto`, anotar uno con `--partes` y comprobar que el primero queda igual en el fichero
- [x] 3.4 Actualizar `USO_GASTO_ANOTAR` y la descripción en `src/cli.ts`; verificar con el test de ayuda de `tests/cli.test.ts` (ajustado si compara el texto) y con `pnpm cuentas ayuda` en una carpeta temporal de `CUENTAS_DIR`

## 4. Verificación final

- [x] 4.1 Ejecutar `pnpm typecheck` y `pnpm test` sin errores
- [x] 4.2 Probar a mano con `CUENTAS_DIR` temporal: crear grupo, anotar un gasto con `--porcentajes` y otro con `--partes`, y comprobar los mensajes y el fichero
