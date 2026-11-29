# liquidacion Specification

## Purpose

Calcula los saldos de los miembros de un grupo y propone la liquidación: la lista más corta de pagos propuestos que deja todos los saldos a cero, sin cambiar los datos del grupo.

## Requirements

### Requirement: Saldo de cada miembro
El sistema SHALL calcular el saldo de cada miembro en céntimos enteros como lo que ha pagado en gastos menos la suma de sus partes (regla 8), con las partes repartidas según la regla 4. Los saldos de un grupo SHALL sumar siempre cero (regla 9).

#### Scenario: Cena repartida entre tres
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y una cena de 10,00 € que paga Ana entre los tres
- **WHEN** se calculan los saldos
- **THEN** Ana tiene +6,66 €, Bea -3,33 € y Carlos -3,33 €, y suman cero

#### Scenario: Miembro que no participa
- **GIVEN** un taxi de 20,00 € que paga Bea solo entre Bea y Carlos
- **WHEN** se calculan los saldos
- **THEN** el saldo de Ana es cero, el de Bea +10,00 € y el de Carlos -10,00 €

### Requirement: Liquidación con el menor número de pagos
La liquidación SHALL ser una lista de pagos propuestos, cada uno de un miembro con saldo negativo a un miembro con saldo positivo y por un importe mayor que cero, que deja todos los saldos a cero con el menor número de pagos posible (regla 10). Ningún pago propuesto va de un miembro a sí mismo.

#### Scenario: Dos deudores y un acreedor
- **GIVEN** los saldos Ana +6,66 €, Bea -3,33 € y Carlos -3,33 €
- **WHEN** se calcula la liquidación
- **THEN** propone dos pagos: Bea paga 3,33 € a Ana y Carlos paga 3,33 € a Ana

#### Scenario: Se aprovechan los subgrupos que ya suman cero
- **GIVEN** los saldos Ana -6,00 €, Bea -5,00 €, Carlos +2,00 €, Diego +4,00 € y Eva +5,00 €
- **WHEN** se calcula la liquidación
- **THEN** propone exactamente tres pagos, en este orden: Bea paga 5,00 € a Eva, Ana paga 4,00 € a Diego y Ana paga 2,00 € a Carlos

#### Scenario: Registrar la liquidación deja las cuentas a cero
- **GIVEN** cualquier conjunto de saldos que suma cero
- **WHEN** se aplican a los saldos todos los pagos propuestos por la liquidación
- **THEN** todos los saldos quedan a cero

#### Scenario: Saldos a cero
- **GIVEN** un grupo en el que todos los saldos son cero, por ejemplo sin gastos
- **WHEN** se calcula la liquidación
- **THEN** la liquidación está vacía

### Requirement: Orden estable de la liquidación
Para los mismos gastos, la liquidación SHALL ser siempre la misma. Los pagos propuestos SHALL salir ordenados de mayor a menor importe. Si dos pagos tienen el mismo importe, SHALL ir por el nombre de quien paga, con el orden alfabético de la regla 13; si también coincide quien paga, por el nombre de quien recibe.

#### Scenario: De mayor a menor importe
- **GIVEN** una liquidación con los pagos Ana paga 2,00 € a Carlos, Bea paga 5,00 € a Eva y Ana paga 4,00 € a Diego
- **WHEN** se muestra
- **THEN** las líneas salen en este orden: Bea paga 5,00 € a Eva, Ana paga 4,00 € a Diego y Ana paga 2,00 € a Carlos

#### Scenario: Mismo importe, por quien paga
- **GIVEN** una liquidación con los pagos Carlos paga 3,33 € a Ana y Bea paga 3,33 € a Ana
- **WHEN** se muestra
- **THEN** la línea de Bea sale antes que la de Carlos

#### Scenario: Orden sin mayúsculas ni tildes
- **GIVEN** una liquidación con un pago de "Bea" y otro de "Ángel" del mismo importe
- **WHEN** se muestra
- **THEN** el pago de "Ángel" sale antes que el de "Bea"

### Requirement: Orden liquidar
La CLI SHALL ofrecer la orden `liquidar "<grupo>"`, que aparece en la ayuda. Muestra una línea por pago propuesto con el formato `<quien paga> paga <importe> a <quien recibe>`, con el importe en euros con coma y dos decimales seguido de ` €` y los nombres tal como están guardados en el grupo. Termina con código 0.

#### Scenario: Liquidar una cena
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y una cena de 10,00 € que paga Ana entre los tres
- **WHEN** se ejecuta `liquidar "Piso Lavapiés"`
- **THEN** la salida es `Bea paga 3,33 € a Ana` y `Carlos paga 3,33 € a Ana`, una por línea, y el código es 0

#### Scenario: El nombre del grupo no distingue mayúsculas ni tildes
- **GIVEN** el grupo "Piso Lavapiés" con gastos
- **WHEN** se ejecuta `liquidar "piso lavapies"`
- **THEN** la orden liquida ese grupo y el código es 0

#### Scenario: La orden aparece en la ayuda
- **WHEN** se ejecuta `ayuda`
- **THEN** la salida incluye el uso `liquidar "<grupo>"` y su descripción

### Requirement: Cuentas ya a cero
Cuando la liquidación está vacía, la salida de la orden `liquidar` SHALL ser exactamente `Las cuentas están a cero.` y el código SHALL ser 0.

#### Scenario: Grupo sin gastos
- **GIVEN** el grupo "Piso Lavapiés" recién creado, sin gastos
- **WHEN** se ejecuta `liquidar "Piso Lavapiés"`
- **THEN** la salida es exactamente `Las cuentas están a cero.` y el código es 0

#### Scenario: Gasto que no mueve saldos
- **GIVEN** un gasto que paga Ana y en el que Ana es la única participante
- **WHEN** se ejecuta `liquidar` del grupo
- **THEN** la salida es exactamente `Las cuentas están a cero.` y el código es 0

### Requirement: Liquidar no cambia los datos
La orden `liquidar` SHALL NOT crear, modificar ni borrar ningún fichero de la carpeta de datos. Los pagos propuestos no cuentan hasta que se registran (regla 10).

#### Scenario: El fichero del grupo no cambia
- **GIVEN** el grupo "Piso Lavapiés" con gastos
- **WHEN** se ejecuta `liquidar "Piso Lavapiés"` dos veces
- **THEN** el fichero del grupo es idéntico byte a byte al de antes y las dos salidas son iguales

### Requirement: Errores de la orden liquidar
Ante un error, la orden `liquidar` SHALL terminar con código 1 y un mensaje en español, sin escribir nada. Los errores de uso SHALL ir seguidos de la línea `Uso: pnpm cuentas liquidar "<grupo>"`.

#### Scenario: Falta el grupo
- **WHEN** se ejecuta `liquidar` sin argumentos
- **THEN** la salida empieza por `Falta el nombre del grupo.`, incluye la línea de uso y el código es 1

#### Scenario: Sobra un argumento
- **WHEN** se ejecuta `liquidar Piso Lavapiés` sin comillas
- **THEN** la salida dice `Sobra el argumento "Lavapiés". Si el nombre tiene espacios, escríbelo entre comillas.`, incluye la línea de uso y el código es 1

#### Scenario: Opción desconocida
- **WHEN** se ejecuta `liquidar "Piso Lavapiés" --importe 3`
- **THEN** la salida dice `Opción desconocida: --importe`, incluye la línea de uso y el código es 1

#### Scenario: El grupo no existe
- **WHEN** se ejecuta `liquidar "Casa Playa"` y no hay ningún grupo con ese nombre
- **THEN** la salida es `No existe un grupo con el nombre "Casa Playa".` y el código es 1

#### Scenario: Fichero del grupo ilegible
- **GIVEN** el fichero del grupo "Piso Lavapiés" no es JSON válido
- **WHEN** se ejecuta `liquidar "Piso Lavapiés"`
- **THEN** la salida es `El grupo "Piso Lavapiés" no se puede leer: no es JSON válido.` y el código es 1
