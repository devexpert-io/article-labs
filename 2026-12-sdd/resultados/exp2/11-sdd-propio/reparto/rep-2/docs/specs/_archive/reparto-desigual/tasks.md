# Tareas: Reparto desigual de un gasto

- [x] 1. Añadir `repartirProporcional` en `src/dominio/gasto.ts`. Usa mayor resto con desempate alfabético y `BigInt` para los productos (D1, D2). (R1, R2, R3)
- [x] 2. Añadir tests de `repartirProporcional` en `tests/gasto.test.ts` con los casos de R3. Se incluye la propiedad "las partes suman el importe" con importes de 1 a 2000 céntimos, de 1 a 6 participantes y partes de 1 a 10, y un importe grande que no se desborda. (R3)
- [x] 3. Añadir el tipo `Reparto`, el campo opcional `reparto` en `Gasto` y la función `partesDelGasto`, con tests para un gasto con y sin `reparto` (D7, D8). (R5, R10, R11)
- [x] 4. Ampliar `DatosDelGasto` y `anotarGasto` con `porcentajes` y `partes`: leer `Nombre=valor`, resolver nombres, validar en el orden de D5 y construir `participantes` y `reparto`. Rechaza dos formas de reparto a la vez (D4, D5). (R1, R2, R4, R6, R7, R8, R9, R10)
- [x] 5. Añadir tests de dominio de `anotarGasto` para cada mensaje de error de R6, R7 y R8, y para un pagador que no está en la lista. Comprueban también que no cambia el grupo que recibe. (R4, R6, R7, R8)
- [x] 6. Validar el campo `reparto` en `problemaDelGasto` de `src/almacen.ts`: tipo, claves iguales a los participantes, enteros seguros mayores que cero y porcentajes que suman 100. (R11)
- [x] 7. Actualizar `src/ordenes/gasto-anotar.ts` y la tabla de `src/cli.ts`, en estos puntos:
  - Opciones `porcentajes` y `partes`.
  - Exclusividad como error de uso (D6).
  - Partir las listas por `,`.
  - Confirmación con `partesDelGasto`.
  - Nuevo `USO_GASTO_ANOTAR` y nueva descripción.
  (R1, R2, R5, R9, R12)
- [x] 8. Añadir tests de CLI en `tests/gasto-anotar.test.ts`, a través de `ejecutar` y con `CUENTAS_DIR` temporal, para los escenarios de R1, R2, R3, R4 y R5, con la salida exacta y el gasto guardado. (R1, R2, R3, R4, R5)
- [x] 9. Añadir tests de CLI para los errores de R6, R7, R8 y R9. Comprueban el código 1, el mensaje exacto (o su comienzo y la línea `Uso:` en R9) y que el fichero del grupo no cambia. (R6, R7, R8, R9)
- [x] 10. Añadir tests de CLI del formato guardado y la compatibilidad:
  - El JSON exacto de R10, con un gasto desigual y otro a partes iguales.
  - Un fichero con un gasto anterior sin `reparto`.
  - Ficheros con un `reparto` imposible, que se tratan como ilegibles.
  (R10, R11)
- [x] 11. Actualizar en `tests/cli.test.ts` la prueba de la ayuda con el nuevo uso y la nueva descripción. (R12)
- [x] 12. Actualizar la documentación (D9):
  - `docs/domain-model.md`: regla 4, reglas 14 y 15 y un escenario nuevo.
  - `CONTEXT.md`: término `Reparto` y la aclaración sobre `--partes`.
  - `ARCHITECTURE.md`: campo `reparto` y `partesDelGasto`.
  (R13)
- [x] 13. Ejecutar `pnpm typecheck` y `pnpm test`, y probar a mano con `CUENTAS_DIR` temporal los escenarios de R1, R2 y R9 y `pnpm cuentas ayuda`. (R1, R2, R9, R12)
