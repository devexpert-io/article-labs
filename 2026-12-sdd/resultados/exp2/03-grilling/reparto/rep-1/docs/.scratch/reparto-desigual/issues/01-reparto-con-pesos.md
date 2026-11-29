Status: resolved

# 01: Reparto con pesos y mayor resto en el dominio

**What to build:** prefactor sin cambios visibles para el miembro. El reparto a partes iguales pasa a ser un caso particular de un reparto con pesos: una función pura del dominio recibe el importe en céntimos y los participantes con su peso (entero mayor que 0) y devuelve las partes por orden alfabético. A cada participante le toca importe × peso / suma de pesos, redondeado hacia abajo al céntimo. Los céntimos sobrantes van de uno en uno a los participantes con mayor resto y, si empatan, por orden alfabético, sin distinguir mayúsculas ni tildes (regla 4 de `docs/domain-model.md`, ADR 0001). El cálculo usa aritmética entera exacta, nunca decimales. `repartirIgual` y el mensaje de confirmación de `gasto anotar` pasan a usar esta función con pesos 1. Ver `.scratch/reparto-desigual/spec.md`.

**Blocked by:** None (can start immediately)

**Status:** resolved

- [x] Hay una función pura de reparto con pesos en el dominio, sin imports de Node ni de otras capas.
- [x] Con pesos iguales da exactamente lo mismo que la regla anterior: todos los tests actuales de `repartirIgual` y de `gasto anotar` pasan sin cambios.
- [x] 1,00 € con Ana peso 1 y Bea peso 2 da 0,33 € para Ana y 0,67 € para Bea.
- [x] Con restos empatados, el céntimo va por orden alfabético sin mayúsculas ni tildes.
- [x] Hay tests de propiedades: las partes suman siempre el importe y nadie recibe más de un céntimo por encima de su cuota exacta.
- [x] Con importes y pesos grandes (producto mayor que `Number.MAX_SAFE_INTEGER`) el resultado es exacto y sigue sumando el importe.
- [x] `pnpm typecheck` y `pnpm test` pasan.

## Comments

Resuelto en la rama `reparto-desigual`: commit 14b1531, con las correcciones de la revisión de código en 7b232cb.
