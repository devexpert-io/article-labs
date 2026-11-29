# Riesgos y preguntas abiertas

## Riesgos aceptados

- **Los saldos de gastos ya anotados cambian unos céntimos.** Las partes se recalculan con la regla actual (regla 14), así que en un gasto antiguo con céntimos sobrantes en el que el pagador participaba pero no recibía uno de ellos, ese gasto reparte de otra forma. Cambia como mucho un céntimo por gasto: el último participante que lo recibía por orden alfabético lo pierde y se lo lleva el pagador. Se acepta para no tener que cambiar el formato de los ficheros.

## Preguntas abiertas

- Ninguna bloquea la siguiente fase.
- Momento de implementar: cómo pasar el pagador a `repartirIgual` (un parámetro más o el gasto entero). Es una decisión de diseño de la función, no de producto.
