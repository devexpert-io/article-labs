Status: ready-for-agent

# Spec: orden `liquidar`

## Problem Statement

Un grupo anota sus gastos y cada miembro acaba con un saldo: positivo si le deben y negativo si debe. Para dejar las cuentas a cero, los miembros tienen que decidir a mano quién le paga a quién y cuánto. Hacerlo de cabeza es pesado, se equivoca uno fácilmente y suele acabar en más pagos de los necesarios: Bea le paga a Carlos, que a su vez le paga a Ana, cuando bastaba con que Bea le pagara a Ana.

## Solution

Una orden nueva, `liquidar "<grupo>"`, que muestra la liquidación del grupo: la lista más corta de pagos propuestos que deja todos los saldos a cero (regla 10). Cada pago propuesto ocupa una línea, del tipo `Bea paga 3,33 € a Ana`. Las líneas van de mayor a menor importe. Si las cuentas ya están a cero, la orden lo dice. Calcular la liquidación no guarda ni cambia nada: los pagos solo cuentan cuando se registran.

## User Stories

1. Como miembro de un grupo, quiero ejecutar `liquidar "<grupo>"` para saber qué pagos dejan las cuentas a cero.
2. Como miembro, quiero que la liquidación tenga el menor número posible de pagos propuestos, para que haya que hacer el menor número de transferencias.
3. Como miembro, quiero ver una línea por pago propuesto con el formato `Bea paga 3,33 € a Ana`, para leer de un vistazo quién paga, a quién y cuánto.
4. Como miembro, quiero que los importes salgan en euros con dos decimales y coma decimal, igual que en el resto de la CLI.
5. Como miembro, quiero que los pagos propuestos salgan de mayor a menor importe, para atender primero los más grandes.
6. Como miembro, quiero que, a igual importe, los pagos propuestos salgan por orden alfabético de quien paga y después de quien recibe, para que la lista siempre salga en el mismo orden.
7. Como miembro, quiero que el orden alfabético no distinga mayúsculas ni tildes (regla 13), para que "Ángel" vaya antes que "Bea".
8. Como miembro que debe dinero, quiero que solo me propongan pagar si mi saldo es negativo, para no pagar cuando me deben (regla 14).
9. Como miembro al que le deben, quiero que solo me propongan recibir dinero y nunca pagarlo.
10. Como miembro con saldo cero, quiero no aparecer en ningún pago propuesto.
11. Como miembro, quiero que, si registro todos los pagos propuestos, todos los saldos queden a cero.
12. Como miembro, quiero que liquidar dos veces un grupo que no ha cambiado dé exactamente la misma lista.
13. Como miembro de un grupo sin gastos, quiero ver `Las cuentas están a cero.`, para saber que no hay nada que pagar.
14. Como miembro de un grupo cuyos gastos se compensan, quiero ver `Las cuentas están a cero.`
15. Como miembro, quiero que "cuentas a cero" no se trate como un error (código 0), para poder usarlo en scripts.
16. Como miembro, quiero que liquidar no modifique los datos del grupo, para poder consultarla sin miedo.
17. Como miembro que se equivoca al escribir el nombre del grupo, quiero ver `No existe un grupo con el nombre "X".` (código 1), igual que en las demás órdenes.
18. Como miembro, quiero que el nombre del grupo se reconozca aunque cambien las mayúsculas, las tildes o los espacios, igual que en las demás órdenes.
19. Como miembro que olvida el nombre del grupo, quiero ver `Falta el nombre del grupo.` junto con el uso de la orden.
20. Como miembro que escribe un nombre de grupo con espacios sin comillas, quiero un aviso de que sobra un argumento y de que lo escriba entre comillas.
21. Como miembro que pasa una opción que la orden no conoce, quiero que se rechace con un mensaje claro.
22. Como miembro cuyo fichero de grupo está dañado, quiero ver que el grupo no se puede leer y el motivo, en lugar de un fallo sin explicación.
23. Como miembro, quiero ver `liquidar` en `pnpm cuentas ayuda` con su uso y una descripción corta.
24. Como miembro de un grupo con varios deudores y acreedores cuyos saldos se compensan por bloques, quiero que la liquidación aproveche esos bloques y no proponga pagos de más. Por ejemplo, con saldos −6, −4, +4, +3 y +3 salen 3 pagos y no 4.
25. Como miembro de un grupo de unos diez o quince miembros, quiero que la liquidación salga al instante.
26. Como miembro que borra un gasto (cuando exista esa orden), quiero que la liquidación se recalcule con los gastos que quedan.
27. Como desarrollador, quiero que los saldos se calculen en un único sitio, para que el registro de pagos se pueda añadir más tarde sin tocar la liquidación.

## Implementation Decisions

- **Saldos (módulo nuevo del dominio, función pura).**
  - Recibe un grupo con sus gastos y devuelve el saldo de cada miembro en céntimos: lo que pagó en gastos menos sus partes, que salen del reparto igual que ya existe.
  - Todavía no hay pagos registrados, así que se aplica la regla 8 sin el término de pagos. Cuando existan, se añaden aquí.
  - Los saldos siempre suman cero (regla 9).
- **Liquidación (módulo nuevo del dominio, función pura).**
  - Recibe los saldos (miembro → céntimos enteros) y devuelve los pagos propuestos, ya ordenados, con la forma `{ paga, recibe, centimos }`, o un error, con el estilo de resultado del resto del dominio.
  - No sabe nada de gastos ni de ficheros.
- **Algoritmo: mínimo exacto (ADR 0001), con un tope de 24 miembros con saldo distinto de cero.**
  - Se quedan los miembros con saldo distinto de cero, en orden alfabético.
  - Con programación dinámica sobre subconjuntos se busca el mayor número de subgrupos disjuntos cuyos saldos suman cero.
  - Dentro de cada subgrupo, el que más debe paga al que más le deben, y los empates se deshacen por orden alfabético. Un subgrupo de k miembros da k − 1 pagos propuestos.
  - El total de pagos es el número de miembros con saldo distinto de cero menos el número de subgrupos.
  - El coste es 2ⁿ en tiempo y memoria, así que admite como mucho 24 miembros con saldo distinto de cero. Por encima, la función de liquidación devuelve un error en lugar de pagos propuestos.
  - No se debe sustituir por el algoritmo voraz para ganar velocidad.
- **Determinismo:** con los mismos saldos, siempre el mismo resultado.
- **Orden de salida (regla 15):**
  - de mayor a menor importe;
  - a igual importe, por quien paga;
  - después, por quien recibe;
  - los nombres se comparan con la misma comparación alfabética del reparto (regla 13).
- **Regla 14:** quien paga siempre tiene saldo negativo y quien recibe, saldo positivo.
- **Importes:** todo en céntimos enteros. Se muestran con el formateo de importes que ya existe.
- **Vocabulario:** los campos se llaman `paga` y `recibe`, nunca `pagador`, porque en el glosario `Pagador` es solo de gastos.
- **Orden `liquidar` (capa de órdenes).**
  - Admite un único argumento posicional, el nombre del grupo, y ninguna opción.
  - Lee el grupo, calcula los saldos y la liquidación, y redacta las líneas `<paga> paga <importe> a <recibe>`, separadas por saltos de línea.
  - Si la lista está vacía, sale exactamente `Las cuentas están a cero.` con código 0.
  - Nunca escribe en el almacén.
- **Errores (código 1):**
  - Falta el grupo: `Falta el nombre del grupo.` más el uso.
  - Sobra un argumento: `Sobra el argumento "X". Si el nombre del grupo tiene espacios, escríbelo entre comillas.` más el uso.
  - Opción desconocida: la rechaza la lectura común de argumentos.
  - El grupo no existe: `No existe un grupo con el nombre "X".`, con el nombre normalizado.
  - El grupo es ilegible: `El grupo "X" no se puede leer: <motivo>.`
  - Más de 24 miembros con saldo distinto de cero: `No se puede liquidar un grupo con más de 24 miembros con saldo distinto de cero.`
- **Lectura común del grupo.** La lectura con sus tres resultados de error (no existe, ilegible, excepción) y los textos auxiliares de error (fallo de uso, detalle de una excepción) salen de la orden `gasto anotar` a un módulo común de la capa de órdenes. Así las dos órdenes usan los mismos mensajes. `gasto anotar` no cambia de comportamiento.
- **Registro en la CLI:**
  - Una fila nueva en la tabla de órdenes, con palabras `liquidar`, uso `liquidar "<grupo>"` y descripción "propone los pagos que dejan las cuentas a cero".
  - La ayuda sale de esa tabla.
- **Capas:** el dominio no importa nada de Node ni de otras capas, y la orden une las piezas sin reglas de dominio, como indica `ARCHITECTURE.md`.
- **Sin cambios de esquema:** el fichero del grupo no cambia.

## Testing Decisions

- **Qué hace bueno a un test:** comprueba comportamiento observable (texto de salida, código de salida, pagos propuestos devueltos y saldos resultantes) y no detalles internos como qué partición eligió la DP o en qué orden recorre los subconjuntos.
- **Costura 1, principal: `ejecutar` (la CLI entera), con una carpeta temporal en `CUENTAS_DIR`.** Los saldos de cada caso se construyen con `grupo crear` y `gasto anotar`, usando gastos de un solo participante cuando hagan falta saldos concretos. Cubre:
  - El escenario de la cena (10,00 € que paga Ana entre Ana, Bea y Carlos): salida exacta `Bea paga 3,33 € a Ana` y `Carlos paga 3,33 € a Ana`, en ese orden.
  - El orden por importe, con un caso de varios importes distintos.
  - Los empates de importe, resueltos por quien paga.
  - `Las cuentas están a cero.`, con código 0, en un grupo sin gastos y en un grupo con gastos que se compensan.
  - El grupo inexistente.
  - El error de más de 24 miembros con saldo distinto de cero.
  - Falta el grupo, sobra un argumento y opción desconocida.
  - Que la ayuda incluye la orden.
  - Que el fichero del grupo no cambia después de liquidar.
  - Que el nombre del grupo se reconoce con otras mayúsculas o tildes.
- **Costura 2, función pura de liquidación (saldos → pagos propuestos).** Solo para lo que sería muy pesado a través de la CLI:
  - **Mínimo exacto:** con muchos grupos pequeños de saldos aleatorios que suman cero, el número de pagos coincide con el mínimo calculado por fuerza bruta, que es independiente de la implementación.
  - **El caso en el que el voraz falla:** con −6, −4, +4, +3 y +3 salen 3 pagos.
  - **Aplicación:** al aplicar los pagos propuestos a los saldos, todos quedan a cero.
  - **Reglas 14 y 15:** sobre saldos construidos a mano, incluido el desempate por quien recibe.
  - **Determinismo:** con los mismos saldos, la misma salida.
  - **Vacía:** si todos los saldos son cero, no hay pagos propuestos.
  - **Tope:** con 25 miembros con saldo distinto de cero, error; con 24, liquida.
- **Costura 3, función pura de saldos (grupo con gastos → saldos):**
  - **Regla 8:** el escenario de la cena, un pagador que no participa y un gasto cuyo único participante es el pagador.
  - **Regla 9:** los saldos suman cero, también con gastos aleatorios.
- **Sin costura propia:** la lectura común del grupo la cubren los tests que ya tiene `gasto anotar`, que tienen que seguir pasando sin cambios.
- **Tests existentes que sirven de modelo:**
  - para la costura 1, los tests de `gasto anotar` y `grupo crear` a través de `ejecutar` con carpeta temporal;
  - para la costura 2, los tests de dominio del reparto y de importes.
- **Verificación:** `pnpm typecheck` y `pnpm test`.

## Out of Scope

- Registrar pagos (`pago registrar`) y que cuenten en los saldos.
- Una orden para mostrar los saldos.
- Borrar gastos.
- Guardar o marcar como hecha una liquidación: se calcula cada vez y no se guarda.
- Un algoritmo aproximado para liquidar grupos con más de 24 miembros con saldo distinto de cero.
- Otras monedas o formatos de importe.

## Further Notes

- Decisiones registradas durante el grilling:
  - `GLOSSARY.md`: términos Quien paga y Quien recibe, y la entrada rechazada "Pagador (en un pago)".
  - `docs/domain-model.md`: reglas 14 y 15.
  - `docs/adr/0001-liquidacion-exacta.md`.
- Tickets de implementación en `.scratch/liquidar/issues/`, del 01 al 03.
- El escenario "Liquidar y pagar" del modelo de dominio solo se podrá probar de punta a punta cuando exista el registro de pagos. Mientras tanto, lo cubre el test de aplicación de la costura 2.
