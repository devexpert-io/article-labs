# Riesgos y preguntas abiertas

## Decisiones tomadas (ver-saldos)

- Salida: solo una línea por miembro, con los nombres alineados y el signo siempre visible (`+6,66 €`, `-3,33 €`, `0,00 €`).
- Orden: de mayor a menor saldo. Si hay empate, orden alfabético de la regla 13.
- Sin cabecera, sin total y sin nota para el grupo sin gastos.

## Preguntas abiertas

- **Later**: cuando existan los pagos y el borrado de gastos, el cálculo del saldo tendrá que contar los pagos y no contar los gastos borrados (reglas 8 y estados del gasto). Esas features son las responsables de hacer ese cambio y de probarlo.
- **Implementation-time**: ¿la alineación cuenta caracteres de JavaScript (`padEnd`)? Con nombres normales sí, pero un nombre con caracteres combinados o emojis puede quedar mal alineado. Se acepta así: solo afecta a cómo se ve, no al resultado.

## Riesgos

- Que el orden y el formato de la salida acaben dependiendo de detalles de la implementación. Para evitarlo, los tests de la CLI comprueban la salida exacta, empates incluidos.
