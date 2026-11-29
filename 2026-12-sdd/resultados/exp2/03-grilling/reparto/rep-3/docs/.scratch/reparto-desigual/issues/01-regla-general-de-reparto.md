Status: resolved

# 01: Regla general de reparto por el mayor resto

**What to build:** prefactor sin cambios visibles. La función pura de reparto del dominio deja de repartir solo a partes iguales y pasa a recibir el importe en céntimos y los participantes con su proporción. Aplica la regla del mayor resto (`docs/adr/0001-reparto-por-mayor-resto.md`): cada participante recibe su parte exacta redondeada hacia abajo, y los céntimos sobrantes van de uno en uno a quien tenga mayor resto. Si hay empate, gana el orden alfabético de la regla 13. Devuelve las partes en orden alfabético. El reparto a partes iguales se calcula con todas las proporciones a 1, y `gasto anotar` sigue dando exactamente los mismos mensajes y ficheros que hoy. Spec: `.scratch/reparto-desigual/spec.md`.

**Blocked by:** None (can start immediately).

- [x] La función de reparto recibe participantes con su proporción y aplica el mayor resto con desempate alfabético (regla 13), siempre en céntimos enteros.
- [x] Tests de la función pura:
  - [x] 10,00 € con Ana=1, Bea=1, Carlos=1 da Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €, igual que la regla 4.
  - [x] 10,00 € con Ana=2, Bea=1 da Ana 6,67 € y Bea 3,33 €.
  - [x] 1,00 € con Ana=1, Bea=2 da Ana 0,33 € y Bea 0,67 €.
  - [x] 10,00 € con Ana=50, Bea=30, Carlos=20 da 5,00 €, 3,00 € y 2,00 €.
  - [x] 0,10 € con Ana=33, Bea=33, Carlos=34 da 0,03 €, 0,03 € y 0,04 €.
  - [x] Las partes suman siempre el importe y nadie se aleja más de un céntimo de su parte exacta.
- [x] Todos los tests que ya existen de `gasto anotar` y del reparto a partes iguales siguen pasando sin cambios en lo que comprueban.
- [x] La regla 4 de `docs/domain-model.md` queda escrita como la regla general del mayor resto, con el reparto a partes iguales como caso particular.
- [x] `pnpm typecheck` y `pnpm test` pasan.
