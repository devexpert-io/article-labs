Status: resolved

# Orden `saldos`: el saldo de cada miembro de un grupo

## Problem Statement

Un miembro de un grupo anota gastos con `gasto anotar`, pero no tiene forma de saber cómo van las cuentas: quién ha puesto más de lo que le toca y quién debe. Para saberlo tendría que repasar a mano todos los gastos y repartirlos él mismo, con el riesgo de equivocarse con los céntimos sobrantes.

## Solution

Una orden nueva, `pnpm cuentas saldos "<grupo>"`, que muestra el saldo de cada miembro del grupo: una línea por miembro con su nombre y su saldo. Las líneas van de mayor a menor saldo, primero el miembro al que más le deben. El signo dice en qué lado está cada uno: `+` si le deben, `-` si debe y `0,00 €` sin signo si está a cero.

```
Ana     +6,66 €
Bea     -3,33 €
Carlos  -3,33 €
```

## User Stories

1. Como miembro de un grupo, quiero ver el saldo de cada miembro con una sola orden, para saber cómo van las cuentas sin repasar los gastos a mano.
2. Como miembro, quiero que salga una línea por cada miembro del grupo, para no perder a nadie de vista.
3. Como miembro, quiero que cada línea tenga el nombre del miembro tal como se guardó en el grupo, para reconocerlo aunque yo lo escriba de otra forma.
4. Como miembro, quiero que los saldos positivos lleven `+`, para ver de un vistazo a quién le deben.
5. Como miembro, quiero que los saldos negativos lleven `-`, para ver de un vistazo quién debe.
6. Como miembro, quiero que un saldo a cero salga como `0,00 €` sin signo, para no confundirlo con un saldo a favor o en contra.
7. Como miembro, quiero que los importes vayan en euros con dos decimales y coma decimal, igual que en el resto de la CLI.
8. Como miembro, quiero que las líneas vayan de mayor a menor saldo, para ver primero a quien más le deben y al final a quien más debe.
9. Como miembro, quiero que los miembros con el mismo saldo salgan por orden alfabético, sin distinguir mayúsculas ni tildes (regla 13), para que el orden sea siempre el mismo.
10. Como miembro, quiero que los importes queden alineados en columna, para comparar los saldos de un vistazo.
11. Como miembro, quiero que la salida tenga solo las líneas de los miembros, sin cabecera ni total, para poder leerla o copiarla sin ruido.
12. Como miembro, quiero que el saldo de cada miembro sea lo que ha pagado en gastos menos sus partes (regla 8), para que coincida con el reparto de `gasto anotar`.
13. Como miembro, quiero que los céntimos sobrantes cuenten igual que en `gasto anotar` (regla 4), para que los saldos cuadren al céntimo con las partes que se mostraron al anotar.
14. Como miembro, quiero que los saldos del grupo sumen siempre cero (regla 9), para fiarme de que no se pierde ni aparece dinero.
15. Como miembro que paga un gasto sin participar en él, quiero que todo el importe cuente a mi favor, para que se refleje que invité a los demás.
16. Como miembro que no participa en un gasto que paga otro, quiero que ese gasto no cambie mi saldo.
17. Como miembro que paga un gasto en el que es el único participante, quiero que mi saldo no cambie.
18. Como miembro de un grupo recién creado y sin gastos, quiero ver a todos los miembros con `0,00 €` y que no salga un error, para confirmar que el grupo existe y está a cero.
19. Como miembro, quiero poder escribir el nombre del grupo sin respetar mayúsculas, tildes ni espacios de sobra, para encontrarlo igual que en las demás órdenes.
20. Como miembro que olvida el nombre del grupo, quiero un mensaje `Falta el nombre del grupo.` con la línea de uso, para corregir la orden.
21. Como miembro que escribe el nombre del grupo sin comillas, quiero un mensaje que me diga qué argumento sobra y que lo escriba entre comillas, para corregir la orden.
22. Como miembro que pasa una opción que la orden no conoce, quiero que se rechace con un mensaje claro, para no creer que tuvo efecto.
23. Como miembro que escribe mal el nombre del grupo, quiero el mensaje `No existe un grupo con el nombre "X".`, para saber que el grupo no existe.
24. Como miembro con un fichero de grupo dañado, quiero un mensaje que diga que el grupo no se puede leer y por qué, en lugar de un fallo sin explicación.
25. Como miembro, quiero que cualquier error termine con código de salida 1 y una salida correcta con código 0, para poder usar la orden en scripts.
26. Como miembro, quiero que `saldos` aparezca en `pnpm cuentas ayuda` con su uso y su descripción, para descubrirla.
27. Como miembro, quiero que consultar los saldos no cambie nada en los datos del grupo, para poder consultarlos tantas veces como quiera.
28. Como miembro de un grupo creado antes de que existieran los gastos (fichero sin `gastos`), quiero ver todos los saldos a cero en lugar de un error.

## Implementation Decisions

- **Alcance del cálculo**: hoy el saldo se calcula solo con los gastos, porque los pagos todavía no existen en el código. La regla 8 queda así: lo que el miembro ha pagado en gastos menos sus partes. Cuando existan los pagos, entrarán en el mismo cálculo sin que la orden cambie su interfaz ni su formato.
- **Módulo de dominio nuevo para el saldo**: una función pura que recibe un grupo con sus gastos y devuelve el saldo de cada miembro como `{ miembro, centimos }`, en céntimos enteros, ya ordenado: de mayor a menor saldo y, si hay empate, por orden alfabético según la regla 13. Usa el reparto existente (`repartirIgual`) para las partes y la comparación de nombres existente (`compararNombres`) para el desempate. No importa nada de Node ni de otras capas.
- **Orden nueva `saldos`**: un módulo de orden que lee el nombre del grupo con `leerArgumentos`, sin opciones permitidas, y lee el grupo del almacén. Después llama a la función de dominio y prepara la salida. No contiene reglas de dominio y no escribe nada en el almacén.
- **Tabla de órdenes**: una fila nueva con la palabra `saldos`, el uso `saldos "<grupo>"` y la descripción "muestra el saldo de cada miembro". La ayuda sale de esa tabla.
- **Formato de la salida**:
  - Una línea por miembro, sin cabecera ni total.
  - El nombre del miembro va relleno con espacios hasta la anchura del nombre más largo, seguido de dos espacios y del saldo, para que los importes queden en columna.
  - El saldo se formatea con el formateo de importes que ya existe (`formatearImporte`), añadiendo `+` delante de los positivos. Los negativos ya llevan `-` y el cero sale como `0,00 €`.
- **Errores**: los mismos mensajes y el mismo comportamiento que en `gasto anotar`, siempre con código 1.
  - Falta el nombre del grupo: `Falta el nombre del grupo.` y la línea `Uso: pnpm cuentas saldos "<grupo>"`.
  - Sobra un posicional: `Sobra el argumento "…". Si el nombre del grupo tiene espacios, escríbelo entre comillas.` y la línea de uso.
  - Opción desconocida: el mensaje de `leerArgumentos` y la línea de uso.
  - El grupo no existe: `No existe un grupo con el nombre "X".`, con el nombre normalizado.
  - Fichero ilegible o error al leerlo: `El grupo "X" no se puede leer: <motivo>.`
- **Grupo sin gastos**: no es un caso especial. Todos los saldos son cero y salen en orden alfabético, con código 0.

## Testing Decisions

- Un buen test comprueba solo lo que se ve desde fuera: la salida completa y el código de salida de la orden, o lo que devuelve la función de dominio. No depende de cómo se calcula por dentro.
- **Capa principal: `ejecutar`**, con una carpeta temporal en `CUENTAS_DIR`. Los grupos se crean y los gastos se anotan con las órdenes reales (`grupo crear` y `gasto anotar`), y se compara la salida completa. Cubre:
  - El escenario de la cena: 10,00 € que paga Ana entre Ana, Bea y Carlos dan `Ana +6,66 €`, `Bea -3,33 €` y `Carlos -3,33 €`.
  - El escenario del taxi: Ana no participa y su saldo no cambia.
  - El pagador que no participa en su gasto.
  - El gasto con un solo participante que es el propio pagador.
  - El orden de mayor a menor saldo, y el desempate alfabético sin distinguir mayúsculas ni tildes.
  - Los signos (`+`, `-` y `0,00 €` sin signo) y la alineación en columna con nombres de distinta longitud.
  - El grupo sin gastos y el fichero de grupo antiguo sin `gastos`.
  - El nombre del grupo escrito con otras mayúsculas o tildes.
  - Todos los errores, cada uno con su código.
  - Que `saldos` aparece en la ayuda.
  - Que la orden no modifica el fichero del grupo.
- **Capa secundaria: la función de dominio del saldo**, probada sola para las reglas 8 y 9. Los tests comprueban que los saldos suman cero con varios gastos y repartos con céntimos sobrantes, que cuadran con las partes de `repartirIgual` y que el orden y el desempate son correctos.
- **Precedentes**: los tests de las órdenes `gasto anotar` y `grupo crear`, que pasan por `ejecutar` con carpeta temporal, y los tests de dominio del gasto, que prueban `repartirIgual` y `anotarGasto` como funciones puras.

## Out of Scope

- Los pagos entre miembros: no se registran ni cuentan en el saldo hasta que exista su funcionalidad.
- Borrar gastos.
- La liquidación y los pagos propuestos.
- Mostrar el detalle de cómo se llega a cada saldo (gastos y partes por miembro).
- Opciones de la orden: otros formatos de salida, otros órdenes de las líneas o filtrar miembros.
- Una cabecera, una línea de total o textos como "le deben" y "debe".

## Further Notes

- El glosario no cambia: "Saldo" ya tiene la definición necesaria y no aparecen términos nuevos. No hace falta un ADR, porque el orden y el formato de la salida son fáciles de cambiar.
- Cuando se añadan los pagos, la función de dominio del saldo es el único sitio donde entran en el cálculo. Los tests de `saldos` que ya existan tienen que seguir pasando sin cambios.
