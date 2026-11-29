Status: ready-for-agent

# Orden `liquidar`

## Problem Statement

Los miembros de un grupo anotan gastos y saben que unos han puesto más que otros, pero nada les dice cómo dejar las cuentas a cero. Tienen que calcular a mano quién le paga a quién y cuánto, y suelen acabar con más pagos de los necesarios: Bea le paga a Carlos, Carlos a Ana, cuando bastaba con que Bea le pagara a Ana.

## Solution

Una orden nueva, `pnpm cuentas liquidar "<grupo>"`, que muestra la liquidación del grupo: la lista con el menor número de pagos propuestos que deja todos los saldos a cero (regla 10 de `docs/domain-model.md`). Escribe una línea por pago propuesto, como `Bea paga 3,33 € a Ana`, de mayor a menor importe. Si no hace falta ningún pago, dice `Las cuentas están a cero.`. Calcular la liquidación no guarda nada: es una propuesta.

## User Stories

1. Como miembro de un grupo, quiero pedir la liquidación con `liquidar "<grupo>"`, para saber qué pagos dejan las cuentas a cero.
2. Como miembro, quiero que la liquidación tenga el menor número posible de pagos propuestos, para que haya que hacer el menor número de transferencias.
3. Como miembro, quiero una línea por pago propuesto con el formato `Bea paga 3,33 € a Ana`, para leer de un vistazo quién paga, cuánto y a quién.
4. Como miembro, quiero que los importes salgan en euros con dos decimales y coma decimal, igual que en el resto de la CLI, para no confundirme.
5. Como miembro, quiero que los pagos propuestos salgan de mayor a menor importe, para ver primero los más importantes.
6. Como miembro, quiero que los pagos de igual importe salgan por orden alfabético de quien paga y luego de quien recibe, para que la salida sea siempre igual y fácil de buscar.
7. Como miembro, quiero que el orden alfabético no distinga mayúsculas ni tildes (regla 13), para que "Ángel" vaya antes que "Bea".
8. Como miembro, quiero ver `Las cuentas están a cero.` cuando no hace falta ningún pago, para saber que no hay nada pendiente.
9. Como miembro, quiero que "cuentas a cero" no se trate como un error (código 0), para poder usar la orden en scripts sin falsos fallos.
10. Como miembro, quiero que un grupo sin gastos muestre que las cuentas están a cero, porque no hay nada que saldar.
11. Como miembro, quiero que los gastos que se compensan entre sí no generen pagos, para no mover dinero sin necesidad.
12. Como miembro con saldo cero, quiero no aparecer en la liquidación, porque ni debo ni me deben.
13. Como miembro, quiero que la liquidación tenga en cuenta los participantes de cada gasto, para que quien no participó en un gasto no pague por él.
14. Como miembro, quiero que los céntimos sobrantes se repartan igual que al anotar el gasto (regla 4), para que la liquidación cuadre con las partes que vi al anotar.
15. Como miembro, quiero que los pagos propuestos sumen exactamente lo que hay que saldar, sin redondeos, para que tras pagarlos no quede ni un céntimo pendiente.
16. Como miembro, quiero que la liquidación sea la misma cada vez que la pido sin cambios en el grupo, para poder fiarme de ella y compartirla.
17. Como miembro, quiero que pedir la liquidación no cambie los datos del grupo, para poder consultarla sin miedo.
18. Como miembro, quiero que, si me equivoco en el nombre del grupo, la orden diga `No existe un grupo con el nombre "X".` con código 1, igual que las demás órdenes.
19. Como miembro, quiero que el nombre del grupo se compare como en el resto de la CLI (regla 11), para que "piso lavapies" encuentre "Piso Lavapiés".
20. Como miembro, quiero un mensaje claro si olvido el nombre del grupo, con la línea de uso, para saber cómo escribir la orden.
21. Como miembro, quiero que se me avise si sobra un argumento, con la pista de poner entre comillas los nombres con espacios, para corregirlo enseguida.
22. Como miembro, quiero que una opción que la orden no conoce se rechace, para no creer que ha tenido efecto.
23. Como miembro, quiero un mensaje claro si el fichero del grupo está dañado, en lugar de un fallo sin explicación.
24. Como miembro, quiero ver `liquidar` en `pnpm cuentas ayuda` con su uso y una descripción, para descubrir que existe.
25. Como miembro, quiero que la liquidación del ejemplo de la cena (10,00 € que paga Ana entre Ana, Bea y Carlos) proponga que Bea y Carlos le paguen 3,33 € cada uno a Ana, para que coincida con lo que dice el modelo de dominio.

## Implementation Decisions

- **Saldos (regla 8).** Función pura nueva en el dominio: recibe un grupo con sus gastos y devuelve el saldo de cada miembro en céntimos. Usa el reparto que ya existe (`repartirIgual`) para las partes. Todavía no hay pagos registrados, así que hoy solo cuentan los gastos. La función se diseña para que los pagos se sumen cuando existan, sin cambiar a quien la llama. Los saldos suman cero (regla 9).
- **Liquidación (reglas 10 y 14).** Función pura nueva en el dominio: recibe los saldos y devuelve la lista de pagos propuestos (quién paga, quién recibe, céntimos), ya ordenada.
  - **Mínimo exacto, nunca una aproximación.** Se descartan los miembros con saldo cero. Con *n* miembros con saldo, el mínimo de pagos es *n − k*, donde *k* es el mayor número de subgrupos disjuntos cuyos saldos suman cero. Se calcula probando combinaciones, por ejemplo con programación dinámica sobre subconjuntos. No hay límite de tamaño: los grupos son pequeños.
  - **Pagos dentro de cada subgrupo.** El que más debe paga al que más le deben, hasta que el subgrupo queda a cero. Los empates se deshacen por la regla 13.
  - **Determinista.** Con los mismos saldos, siempre el mismo resultado. Los miembros se recorren en el orden de la regla 13 al elegir los subgrupos.
  - **Orden de salida (regla 14).** De mayor a menor importe. Si coincide, por orden alfabético de quien paga y luego de quien recibe, con la regla 13.
  - **Invariantes.** Todo en céntimos enteros (regla 1). Cada pago propuesto es mayor que cero (regla 2) y va entre miembros distintos del grupo (regla 7).
- **Orden `liquidar`.** Fichero de orden nuevo y una fila nueva en la tabla de órdenes de la CLI, con el uso `liquidar "<grupo>"` y la descripción "propone los pagos que dejan las cuentas a cero". Lee los argumentos con `leerArgumentos` sin ninguna opción admitida, lee el grupo con el almacén, calcula saldos y liquidación, y redacta la salida. No escribe ningún fichero.
- **Contrato de salida.**
  - Con pagos propuestos: una línea por pago, `<quien paga> paga <importe> a <quien recibe>`, con el importe de `formatearImporte`, unidas por saltos de línea y sin cabecera ni pie. Código 0.
  - Sin pagos propuestos: exactamente `Las cuentas están a cero.`. Código 0.
  - Grupo que no existe: `No existe un grupo con el nombre "X".`, con el nombre normalizado. Código 1.
  - Grupo ilegible: el mismo mensaje que en `gasto anotar`. Código 1.
  - Errores de uso (código 1), seguidos de la línea `Uso: pnpm cuentas liquidar "<grupo>"`:
    - `Falta el nombre del grupo.`;
    - `Sobra el argumento "x". Si el nombre del grupo tiene espacios, escríbelo entre comillas.`;
    - el error de `leerArgumentos` para una opción desconocida.
- **Nombres en la salida.** Se usan los nombres de los miembros tal como están guardados en el grupo.
- **Sin cambios de esquema.** El fichero del grupo no cambia.
- **Documentación.** La regla 14 y el caso límite del mínimo exacto ya están en el modelo de dominio. Hay que actualizar la arquitectura para nombrar los módulos de dominio nuevos (saldos y liquidación) en el esquema de capas.

## Testing Decisions

- **Qué es un buen test.** Prueba el comportamiento externo (la salida y el código de la orden, o lo que devuelve la función de liquidación), nunca detalles internos como los subgrupos elegidos o el orden de iteración.
- **Punto de prueba principal: `ejecutar`.** Carpeta temporal en `CUENTAS_DIR`. Se crean grupos y se anotan gastos con la propia CLI y se comprueba `{ salida, codigo }` de `liquidar`. Se toma como modelo el test de anotar gastos, que ya trabaja así. Escenarios:
  1. Cena de 10,00 € que paga Ana entre Ana, Bea y Carlos: `Bea paga 3,33 € a Ana` y luego `Carlos paga 3,33 € a Ana`.
  2. Cuatro miembros con saldos +5,00 €, +5,00 €, −5,00 € y −5,00 €: exactamente 2 pagos propuestos.
  3. La línea de mayor importe sale primero aunque quien paga vaya después en orden alfabético.
  4. Mismo importe y mismo pagador: `Ana paga 3,00 € a Bea` antes que `Ana paga 3,00 € a Carlos`.
  5. Orden alfabético sin mayúsculas ni tildes en los empates.
  6. Grupo sin gastos: `Las cuentas están a cero.`, código 0.
  7. Gastos que se compensan: `Las cuentas están a cero.`
  8. Gasto con participantes indicados: quien no participa no aparece.
  9. Grupo que no existe: `No existe un grupo con el nombre "X".`, código 1.
  10. Grupo ilegible: mensaje con el motivo, código 1.
  11. Errores de uso: falta el grupo, sobra un argumento, opción desconocida, cada uno con la línea de uso.
  12. Ayuda: aparece la fila de `liquidar`.
  13. El fichero del grupo queda idéntico después de liquidar.
- **Punto de prueba secundario: la función pura de liquidación.** Solo para la propiedad de mínimo, que a través de la CLI exigiría fabricar gastos para cada combinación de saldos. Con muchos conjuntos de saldos generados (pequeños, sumando cero), se comprueba que:
  - al aplicar los pagos propuestos todos los saldos quedan a cero;
  - cada pago es mayor que cero y va entre miembros distintos;
  - la lista viene ordenada según la regla 14;
  - una búsqueda por fuerza bruta no encuentra ninguna lista válida con menos pagos.

  Se toma como modelo el test de las funciones puras de gasto.
- **La función de saldos** no tiene pruebas propias: queda cubierta por los escenarios de `ejecutar`.

## Out of Scope

- Registrar pagos y que la liquidación los tenga en cuenta. Llegará con la funcionalidad de pagos.
- Una orden para ver los saldos.
- Aplicar la liquidación: convertir pagos propuestos en pagos registrados.
- Opciones de salida (formato máquina, JSON) o liquidaciones parciales.
- Límite de tamaño de grupo o una aproximación voraz para grupos grandes.

## Further Notes

- El vocabulario sigue `GLOSSARY.md`: "Liquidación" y "Pago propuesto", nunca "deuda" ni "pago" a secas para las líneas de la liquidación.
- No se ha creado ADR: elegir el algoritmo exacto es fácil de revertir y la regla 10 ya explica el motivo.
- Cuando existan los pagos, el escenario "liquidar y pagar" del modelo de dominio tiene que poder comprobarse de principio a fin: registrar todos los pagos propuestos deja una liquidación nueva vacía.
