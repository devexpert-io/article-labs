# Risks and Open Questions

Feature `liquidar`.

## Blocking Next Phase

Ninguna.

## Implementation-Time Questions

- Cuando hay varias liquidaciones mínimas, cuál se elige. El algoritmo tiene que elegir siempre la misma, por ejemplo recorriendo los miembros en orden alfabético (regla 13). Dentro de cada subgrupo que suma cero, los pagos se hacen en cadena. En los casos con varias soluciones, los tests comprueban las propiedades y el orden de la regla 14, no una solución concreta.
- Mensajes exactos de error de la orden (grupo que no existe, opciones de más). Se toman de los que ya usan `gasto anotar` y `grupo crear`.

## Later / Not MVP

- Registrar pagos, con el campo `pagos` en el fichero del grupo. Cuando llegue, `liquidar` tiene que tenerlos en cuenta y leer como lista vacía los ficheros que no tengan ese campo.
- Orden para mostrar los saldos.

## Assumptions

- Los grupos son pequeños: una casa, un viaje o una cena. Por eso se buscan combinaciones de miembros, con un coste del orden de 2ⁿ, siendo n el número de miembros con saldo distinto de cero. No se pone límite de miembros. Hasta unos 20 va al instante.
- Solo se tienen en cuenta los gastos que no están borrados.

## Risks

- Un grupo con muchos miembros con saldo distinto de cero, más de unos 20, haría que `liquidar` tarde mucho. Si llega a pasar, habrá que decidir entre poner un límite con un mensaje de error o pasar a una aproximación, lo que obligaría a cambiar la regla 10.
- Para escribir los tests de "mínimo" hacen falta casos en los que la estrategia sencilla falle. Sin esos casos, una implementación sin búsqueda exacta también pasaría los tests.

## Research Tasks

Ninguna.
