# Risks and Open Questions

## Blocking Next Phase

Ninguna.

## Implementation-Time Questions

- Dónde va la función pura que calcula los saldos: en un `src/dominio/saldo.ts` nuevo o en `gasto.ts`. Tiene que reutilizar `repartirIgual` para que las partes coincidan con las de la regla 4.
- Qué capa decide el orden y la alineación de las líneas. Recomendación: el dominio devuelve los saldos y la orden los ordena y los formatea. El signo `+` es cosa de la presentación, porque `formatearImporte` solo pone el `-`.

## Later / Not MVP

- Pagos: cuando se registren, el cálculo de saldos tiene que sumarlos y restarlos (regla 8). La salida de `saldos` no cambia.
- Borrar gastos: un gasto borrado deja de contar para los saldos.
- Liquidación: usará los mismos saldos.

## Assumptions

- Se muestran todos los miembros del grupo, también los que tienen saldo cero, porque la feature pide una línea por miembro.
- Los ficheros de grupo sin `gastos` se leen con la lista vacía (`ARCHITECTURE.md`), así que todos sus miembros salen con saldo cero.

## Risks

- Que los saldos no sumen cero si el cálculo no reparte igual que `repartirIgual`. Se cubre con un test de la regla 9 sobre importes que no se dividen exactos.
- Que la alineación se descuadre con nombres que llevan tildes o caracteres compuestos, si se mide con `length` sobre texto que no está en forma NFC. Hay que probarlo con un nombre con tilde.
