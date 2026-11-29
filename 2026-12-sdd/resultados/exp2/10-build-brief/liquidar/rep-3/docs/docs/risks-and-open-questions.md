# Risks and Open Questions

## Blocking Next Phase

Ninguna.

## Implementation-Time Questions

- Dónde van las funciones de saldo y de liquidación dentro de `src/dominio/`: uno o dos ficheros nuevos. Hay que actualizar la lista de ficheros de `ARCHITECTURE.md`.
- Forma del parámetro de pagos de la función de saldo. Debe bastar con quien paga, quien recibe e importe en céntimos, sin fijar el formato del fichero.

## Later / Not MVP

- Grupos muy grandes: la búsqueda exacta crece de forma exponencial con el número de miembros con saldo. No se pone límite ni método voraz de respaldo, porque los grupos de esta CLI son pequeños. Se revisa si aparece un caso real.
- Cuando exista la feature de pagos, `liquidar` tendrá que leerlos y pasárselos a la función de saldo.
- Gastos borrados: cuando exista el borrado, no deben contar en el saldo.

## Assumptions

- Hoy el saldo sale solo de los gastos, porque todavía no hay pagos registrados.

## Risks

- Una implementación voraz pasaría los ejemplos sencillos y fallaría el de 5 miembros. Los tests tienen que incluir ese caso y la comparación con la búsqueda de referencia.
