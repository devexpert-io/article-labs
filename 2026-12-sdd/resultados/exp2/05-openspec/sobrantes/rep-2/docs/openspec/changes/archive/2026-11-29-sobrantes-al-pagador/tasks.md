# Tasks

## 1. Regla de reparto en el dominio

- [x] 1.1 Cambiar `repartirIgual` en `src/dominio/gasto.ts` para que reciba `pagador` como tercer parámetro obligatorio y aplique la regla de design.md (Decisión 2): un sobrante al pagador si participa y el resto por orden alfabético entre los demás, o por orden alfabético entre todos si no participa. Actualizar su comentario y el de la cabecera. Se verifica con `pnpm typecheck`, que solo debe fallar en `src/ordenes/gasto-anotar.ts` hasta la tarea 2.1.
- [x] 1.2 Actualizar `tests/gasto.test.ts` con los escenarios de `specs/reparto-de-gastos/spec.md`: Carlos paga 10,00 €; carlos paga 10,02 €; Ángel paga 10,03 €; Bea paga 0,01 €; Ana invita con 10,01 € a Bea y Carlos; orden sin tildes con un pagador que no participa; división exacta; un solo participante. Ampliar la prueba exhaustiva (suma igual al importe y diferencia ≤ 1) para que pruebe cada pagador posible, participe o no. Se verifica con `pnpm test tests/gasto.test.ts`.
- [x] 1.3 Reescribir la regla 4 de `docs/domain-model.md` con la regla nueva, con un ejemplo en el que paga un participante que no es el primero por orden alfabético. Añadir a "Important Scenarios" la cena de 10,00 € que paga Carlos (Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €; saldos Ana -3,33 €, Bea -3,33 € y Carlos +6,66 €). Mantener la regla 13 y el caso límite de un céntimo de más. Se verifica leyendo que los ejemplos del documento cuadran con los tests de la 1.2.

## 2. Orden `gasto anotar`

- [x] 2.1 Pasar `gasto.pagador` a `repartirIgual` en `src/ordenes/gasto-anotar.ts`. Se verifica con `pnpm typecheck` sin errores.
- [x] 2.2 Actualizar `tests/gasto-anotar.test.ts`. En el escenario 1, Carlos paga 10,00 € y la salida pasa a "Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €". En el escenario 2, Dani paga 10,02 € y la salida pasa a "Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €". Cambiar los títulos de los tests para que digan la regla nueva. Añadir un escenario en el que un fichero de grupo escrito a mano con un gasto anterior se lee sin errores y, al anotar otro gasto, el fichero conserva los gastos anteriores sin cambios. Se verifica con `pnpm test tests/gasto-anotar.test.ts`.

## 3. Verificación de conjunto

- [x] 3.1 Ejecutar `pnpm typecheck` y `pnpm test`, que deben pasar enteros. Probar a mano con `CUENTAS_DIR` en una carpeta temporal: `pnpm cuentas grupo crear "Piso" --miembros Ana,Bea,Carlos` y después `pnpm cuentas gasto anotar Piso Cena --importe 10,00 --pagador Carlos`. Comprobar que la salida dice "Carlos 3,34 €".

## Workflow follow-up

- Archivar el cambio cuando se haya revisado, para que se cree `openspec/specs/reparto-de-gastos/spec.md`.
