Status: resolved

# 01: Reparto por pesos en el dominio

**What to build:** preparación sin cambios visibles. La función de reparto del dominio pasa de repartir a partes iguales a repartir por pesos enteros mayores que cero, según la regla 4 de `docs/domain-model.md`. A cada participante le toca la parte proporcional a su peso, redondeada hacia abajo al céntimo. Los céntimos sobrantes van de uno en uno por resto mayor y, si empatan, por orden alfabético sin mayúsculas ni tildes. Todo lo que hoy reparte a partes iguales (la confirmación de `gasto anotar`) usa la función nueva con pesos iguales y da exactamente el mismo resultado. Las cuentas se hacen con enteros: los restos se comparan como enteros, nunca con decimales. Ver `.scratch/reparto-desigual/spec.md`.

**Blocked by:** None (can start immediately)

**Status:** resolved

- [x] Los tests actuales del reparto a partes iguales y de `gasto anotar` pasan sin cambios.
- [x] 1,00 € con pesos Ana=1 y Bea=2 da 0,33 € para Ana y 0,67 € para Bea: el resto mayor gana al orden alfabético.
- [x] 10,00 € con pesos 50, 30 y 20 da 5,00 €, 3,00 € y 2,00 €.
- [x] Los empates de restos se resuelven por orden alfabético sin mayúsculas ni tildes.
- [x] Las partes salen en orden alfabético.
- [x] Barrido de importes y pesos: las partes suman siempre el importe, y ninguna supera en más de un céntimo su parte exacta ni se queda más de un céntimo por debajo.
- [x] Puede haber partes de 0 céntimos (0,01 € al 50 % entre dos).
- [x] `ARCHITECTURE.md` habla del reparto por pesos en lugar de `repartirIgual`.
- [x] `pnpm typecheck` y `pnpm test` pasan.
