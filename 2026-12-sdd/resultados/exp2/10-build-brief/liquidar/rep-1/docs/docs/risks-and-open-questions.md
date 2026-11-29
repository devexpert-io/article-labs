# Riesgos y preguntas abiertas

## Riesgos

- **Coste exponencial de la búsqueda exacta.** Crece del orden de 2ⁿ con n = miembros con saldo ≠ 0. Con unos 20 es instantáneo, y a partir de unos 25 empieza a notarse. Se acepta porque los grupos son pequeños y no hay límite de miembros. Si aparecen grupos grandes, habrá que decidir entre un límite con error claro o avisar de que tarda. — `Later`
- **Integración con pagos registrados.** Cuando exista la feature de pagos, los saldos tendrán que incluirlos (regla 8). La liquidación debe recibir saldos, no gastos, para que ese cambio no la toque. — `Implementation-time`

## Supuestos

- El texto exacto cuando no hay pagos es `Las cuentas están a cero.`, sin nombrar al grupo.
- `liquidar` no acepta opciones: solo el nombre del grupo.

## Preguntas abiertas

Ninguna bloquea la implementación.
