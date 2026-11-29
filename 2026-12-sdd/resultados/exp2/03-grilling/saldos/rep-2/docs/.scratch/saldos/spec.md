Status: ready-for-agent

# Spec: orden `saldos`

## Problem Statement

Los miembros de un grupo ya pueden anotar gastos, pero no tienen forma de saber cómo van las cuentas: cuánto ha puesto cada uno de más o de menos y a quién le deben. Para saberlo tendrían que abrir el fichero del grupo y hacer las cuentas a mano, repartiendo cada gasto y repartiendo los céntimos sobrantes.

## Solution

Una orden nueva, `pnpm cuentas saldos "<grupo>"`, que muestra el saldo de cada miembro del grupo: una línea por miembro con su nombre y su saldo. Las líneas van de mayor a menor saldo, así que arriba sale a quien más le deben y abajo quien más debe. El saldo lleva signo explícito: positivo si le deben, negativo si debe.

```
Saldos de "Piso Lavapiés":
Ana     +6,66 €
Dani     0,00 €
Bea     -3,33 €
Carlos  -3,33 €
```

## User Stories

1. Como miembro de un grupo, quiero ver el saldo de cada miembro, para saber cómo van las cuentas sin calcularlas a mano.
2. Como miembro, quiero ver mi saldo con signo `+` cuando me deben, para distinguirlo de un vistazo de un saldo negativo.
3. Como miembro, quiero ver mi saldo con signo `-` cuando debo, para saber que me toca poner dinero.
4. Como miembro con las cuentas al día, quiero ver `0,00 €` sin signo, para saber que no debo ni me deben.
5. Como miembro, quiero ver primero a quien más le deben y al final a quien más debe, para saber enseguida quién tiene que cobrar y quién tiene que pagar.
6. Como miembro, quiero que los miembros con el mismo saldo salgan en orden alfabético, sin distinguir mayúsculas ni tildes, para que la lista sea siempre la misma.
7. Como miembro, quiero que los nombres y los importes salgan alineados en columnas, para leer la lista como una tabla.
8. Como miembro, quiero ver los nombres tal como se escribieron al crear el grupo, para reconocerlos.
9. Como miembro, quiero una cabecera con el nombre del grupo tal como está guardado, para confirmar que estoy viendo el grupo correcto aunque haya escrito el nombre con otras mayúsculas o sin tildes.
10. Como miembro, quiero escribir el nombre del grupo con otras mayúsculas, sin tildes o con espacios de más y que lo encuentre, igual que en las demás órdenes.
11. Como miembro de un grupo sin gastos, quiero ver a todos los miembros con `0,00 €`, para saber que todavía no hay nada que repartir.
12. Como miembro que no ha participado en un gasto, quiero que ese gasto no cambie mi saldo.
13. Como pagador que invita a los demás (no está entre los participantes), quiero que todo el importe cuente a mi favor.
14. Como pagador de un gasto en el que solo participo yo, quiero que mi saldo no cambie.
15. Como miembro, quiero que los céntimos sobrantes se repartan igual que al anotar el gasto, para que los saldos cuadren con las partes que vi entonces.
16. Como miembro, quiero que los saldos del grupo sumen siempre exactamente cero, para fiarme de las cuentas.
17. Como miembro que se olvida del nombre del grupo, quiero un mensaje "Falta el nombre del grupo." con la línea de uso.
18. Como miembro que escribe el nombre del grupo sin comillas, quiero que se me avise de que sobra un argumento y de que lo ponga entre comillas.
19. Como miembro que pasa una opción que la orden no conoce, quiero que se rechace con un mensaje claro y la línea de uso.
20. Como miembro que se equivoca de grupo, quiero ver `No existe un grupo con el nombre "X".`, el mismo mensaje que en las demás órdenes.
21. Como miembro con el fichero de un grupo estropeado, quiero que se me diga que el grupo no se puede leer y por qué, en lugar de ver un error interno.
22. Como usuario de un script, quiero que la orden salga con código 0 si todo va bien y con código 1 si hay un error.
23. Como miembro que consulta la ayuda, quiero ver la orden `saldos` con su uso y su descripción, para descubrirla.
24. Como miembro, quiero que consultar los saldos no cambie nada en los datos del grupo.

## Implementation Decisions

- **Nombre de la orden**: `saldos "<grupo>"`, de una sola palabra. Su descripción en la ayuda es "muestra el saldo de cada miembro". No admite opciones: se leen con el lector de argumentos común, que rechaza las que la orden no conoce.
- **Módulo de dominio nuevo, el del saldo**: una función pura que recibe un grupo con sus gastos y devuelve la lista de saldos (miembro y céntimos), ya en el orden de salida. No importa nada de Node ni de las otras capas.
  - Saldo = suma de los importes de los gastos que pagó el miembro − suma de sus partes. Las partes salen de la función de reparto a partes iguales que ya existe. Todo en céntimos enteros (regla 1).
  - Orden: de mayor a menor saldo. Si dos tienen el mismo saldo, se compara el nombre como en la regla 13, con la función de comparación de nombres que ya existe.
- **Pagos**: aún no existen en el código. El saldo se calcula solo con los gastos. Cuando se puedan registrar pagos, se añadirán a esta misma función según la regla 8. No se cambia el formato de los ficheros de datos.
- **Orden nueva en la capa de órdenes**: lee los argumentos y el grupo, llama al dominio y redacta la salida. Se registra con una fila nueva en la tabla de órdenes de la CLI, que es de donde sale la ayuda.
- **Formato de salida**:
  - primera línea: `Saldos de "<nombre guardado>":`;
  - después, una línea por miembro: el nombre rellenado a la derecha hasta el ancho del nombre más largo, dos espacios y el importe alineado a la derecha en su columna;
  - el importe sale del formateador de importes que ya existe, con un `+` delante si es positivo; un saldo cero no lleva signo;
  - el `+` se añade en la presentación: el formateador de importes del dominio no cambia.
- **Errores**: mismos casos y textos que `gasto anotar`, todos con código 1:
  - falta el nombre del grupo (con la línea de uso);
  - sobra un argumento: `Sobra el argumento "X". Si el nombre del grupo tiene espacios, escríbelo entre comillas.` (con la línea de uso);
  - opción desconocida (con la línea de uso);
  - `No existe un grupo con el nombre "X".`;
  - `El grupo "X" no se puede leer: <motivo>.`, tanto si el fichero es ilegible como si falla la lectura.
- **Código compartido**: la parte de leer un grupo o devolver el error, que ahora está dentro de la orden `gasto anotar`, pasa a un módulo compartido de la capa de órdenes. Lo usan `gasto anotar` y `saldos`, y los mensajes de `gasto anotar` no cambian.
- **Solo lectura**: la orden no escribe nada en la carpeta de datos.

## Testing Decisions

- Un buen test prueba solo el comportamiento externo, lo que ve quien llama: la salida y el código de una orden, o el resultado de una función pura. No prueba cómo se calcula por dentro.
- **Dónde se prueba**:
  - **`ejecutar` de la CLI**, con una carpeta temporal en `CUENTAS_DIR`. Es el punto más alto y cubre:
    - la salida exacta del escenario de la cena;
    - el orden de las líneas;
    - un grupo sin gastos;
    - encontrar el grupo con el nombre escrito de otra forma;
    - cada caso de error con su código;
    - que la ayuda incluye la orden;
    - que la carpeta de datos no cambia.
  - **La función pura de saldos**, porque las convenciones del proyecto piden probar las reglas de dominio sobre funciones puras. Cubre:
    - el escenario de la cena (Ana +6,66 €, Bea -3,33 € y Carlos -3,33 €);
    - un pagador que no participa;
    - un único participante que es el propio pagador;
    - un grupo sin gastos;
    - que los saldos suman cero (regla 9), también con céntimos sobrantes;
    - el desempate alfabético con tildes y mayúsculas ("Ángel" antes que "Bea", "carlos" después).
- **Tests que sirven de modelo**: los tests de dominio de gasto (reparto y anotación) para la función pura, y los tests de las órdenes `gasto anotar` y `grupo crear` a través de `ejecutar`.
- Los tests que ya tiene `gasto anotar` tienen que seguir pasando después de sacar la lectura del grupo al módulo compartido.

## Out of Scope

- Registrar pagos y que cuenten en el saldo.
- La liquidación y los pagos propuestos.
- Borrar gastos.
- Cambiar el formato de los ficheros de datos.
- Opciones de la orden, como filtrar por miembro o cambiar el formato de salida.

## Further Notes

- El glosario no cambia: «Saldo» ya está definido tal como se usa aquí.
- No hace falta ningún ADR: ninguna de estas decisiones es difícil de revertir.
- Con solo gastos, la regla 9 se cumple por la regla 5 (las partes de un gasto suman su importe). No se comprueba al ejecutar la orden.
