# liquidacion Specification

## Purpose

Calcula el saldo de cada miembro de un grupo y propone la liquidación: la lista con el menor número de pagos propuestos que deja todos los saldos a cero, mostrada con la orden `liquidar`.

## Requirements

### Requirement: Saldo de cada miembro
El sistema SHALL calcular el saldo de cada miembro en céntimos enteros como lo que ha pagado en gastos menos la suma de sus partes, con las partes repartidas según las reglas 4 y 13 de `docs/domain-model.md`. Los saldos de un grupo SHALL sumar exactamente cero. Mientras no existan pagos registrados, solo cuentan los gastos.

#### Scenario: Cena repartida entre tres
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y un gasto de 10,00 € que paga Ana entre los tres
- **WHEN** se calculan los saldos
- **THEN** Ana tiene +6,66 €, Bea -3,33 € y Carlos -3,33 €, y suman cero

#### Scenario: Miembro que no participa
- **GIVEN** el grupo con Ana, Bea y Carlos y un gasto de 20,00 € que paga Bea solo entre Bea y Carlos
- **WHEN** se calculan los saldos
- **THEN** Ana tiene saldo 0,00 €, Bea +10,00 € y Carlos -10,00 €

#### Scenario: Grupo sin gastos
- **GIVEN** un grupo recién creado
- **WHEN** se calculan los saldos
- **THEN** todos los saldos son cero

### Requirement: Liquidación con el menor número de pagos
El sistema SHALL proponer una lista de pagos propuestos, cada uno de un miembro con saldo negativo a un miembro con saldo positivo por un importe mayor que cero, tal que al aplicarlos todos los saldos quedan a cero y no existe otra lista con menos pagos que lo consiga (regla 10).

#### Scenario: Dos deudores y un acreedor
- **GIVEN** saldos Ana +6,66 €, Bea -3,33 € y Carlos -3,33 €
- **WHEN** se calcula la liquidación
- **THEN** propone exactamente 2 pagos: Bea paga 3,33 € a Ana y Carlos paga 3,33 € a Ana

#### Scenario: Agrupar quien se compensa ahorra pagos
- **GIVEN** saldos Ana +4,00 €, Bea +3,00 €, Carlos -3,00 €, Dani -2,00 € y Elena -2,00 €
- **WHEN** se calcula la liquidación
- **THEN** propone exactamente 3 pagos: Carlos paga 3,00 € a Bea, Dani paga 2,00 € a Ana y Elena paga 2,00 € a Ana
- **AND** no propone 4 pagos, que es lo que saldría de emparejar siempre el mayor deudor con el mayor acreedor

#### Scenario: Aplicar la liquidación deja los saldos a cero
- **GIVEN** cualquier grupo con gastos
- **WHEN** se suman a los saldos los pagos propuestos (más para quien paga, menos para quien recibe)
- **THEN** todos los saldos quedan a cero

#### Scenario: Saldos a cero no necesitan pagos
- **GIVEN** un grupo cuyos saldos son todos cero
- **WHEN** se calcula la liquidación
- **THEN** la lista de pagos propuestos está vacía

### Requirement: Liquidación determinista y ordenada
Para los mismos gastos, el sistema SHALL proponer siempre la misma liquidación. Los pagos propuestos SHALL ir ordenados de mayor a menor importe. A igual importe, SHALL ir por orden alfabético de quien paga y, si también coincide, de quien recibe, con el orden de la regla 13 (sin distinguir mayúsculas ni tildes).

#### Scenario: De mayor a menor importe
- **GIVEN** saldos Ana -1,00 €, Bea -3,00 € y Carlos +4,00 €
- **WHEN** se calcula la liquidación
- **THEN** el primer pago propuesto es Bea paga 3,00 € a Carlos y el segundo Ana paga 1,00 € a Carlos

#### Scenario: Mismo importe, orden alfabético de quien paga
- **GIVEN** saldos Ángel -1,00 €, bea -1,00 € y Carlos +2,00 €
- **WHEN** se calcula la liquidación
- **THEN** el primer pago propuesto es el de Ángel y el segundo el de bea

#### Scenario: Mismo importe y mismo pagador, orden alfabético de quien recibe
- **GIVEN** saldos Ana -2,00 €, Carlos +1,00 € y Bea +1,00 €
- **WHEN** se calcula la liquidación
- **THEN** el primer pago propuesto es Ana paga 1,00 € a Bea y el segundo Ana paga 1,00 € a Carlos

### Requirement: Calcular la liquidación no cambia el grupo
Calcular o mostrar la liquidación MUST NOT modificar los datos guardados del grupo: los pagos propuestos no cuentan hasta que se registran.

#### Scenario: El fichero no cambia
- **GIVEN** un grupo con gastos guardado en la carpeta de datos
- **WHEN** se ejecuta `liquidar` sobre ese grupo
- **THEN** el fichero del grupo tiene exactamente el mismo contenido que antes

### Requirement: Orden liquidar
La CLI SHALL ofrecer la orden `liquidar "<grupo>"`, que busca el grupo por su nombre (con la misma comparación que la regla 11), muestra una línea por pago propuesto con el formato `<quien paga> paga <importe> a <quien recibe>` y sale con código 0. Los nombres salen como están guardados y el importe con el formato de los demás mensajes, por ejemplo `3,33 €`.

#### Scenario: Liquidar una cena
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y un gasto de 10,00 € que paga Ana entre los tres
- **WHEN** se ejecuta `liquidar "Piso Lavapiés"`
- **THEN** la salida es `Bea paga 3,33 € a Ana` y `Carlos paga 3,33 € a Ana`, en dos líneas y sin nada más, con código 0

#### Scenario: Céntimo sobrante
- **GIVEN** el grupo con Ana, Bea y Carlos y un gasto de 10,00 € que paga Carlos entre los tres
- **WHEN** se ejecuta `liquidar` sobre el grupo
- **THEN** la salida es `Ana paga 3,34 € a Carlos` y `Bea paga 3,33 € a Carlos`

#### Scenario: Nombre del grupo escrito de otra forma
- **GIVEN** el grupo "Piso Lavapiés" con gastos
- **WHEN** se ejecuta `liquidar "piso lavapies"`
- **THEN** muestra la liquidación de "Piso Lavapiés"

#### Scenario: Cuentas ya a cero
- **GIVEN** el grupo "Piso Lavapiés" sin gastos
- **WHEN** se ejecuta `liquidar "Piso Lavapiés"`
- **THEN** la salida es exactamente `Las cuentas están a cero.`, con código 0 y sin tratarse como error

#### Scenario: La ayuda incluye la orden
- **WHEN** se ejecuta `ayuda`
- **THEN** la salida incluye `liquidar "<grupo>"` con su descripción

### Requirement: Errores de la orden liquidar
Ante un uso incorrecto o un grupo que no se puede usar, la orden `liquidar` SHALL salir con código 1 y un mensaje claro en español, sin lanzar excepciones. Los errores de uso SHALL terminar con la línea `Uso: pnpm cuentas liquidar "<grupo>"`.

#### Scenario: Falta el grupo
- **WHEN** se ejecuta `liquidar` sin argumentos
- **THEN** sale con código 1 y el mensaje `Falta el nombre del grupo.` seguido de la línea de uso

#### Scenario: Sobra un argumento
- **WHEN** se ejecuta `liquidar Piso Lavapiés` sin comillas
- **THEN** sale con código 1 y el mensaje `Sobra el argumento "Lavapiés". Si el nombre tiene espacios, escríbelo entre comillas.` seguido de la línea de uso

#### Scenario: Opción desconocida
- **WHEN** se ejecuta `liquidar "Piso Lavapiés" --importe 3`
- **THEN** sale con código 1 y el mensaje `Opción desconocida: --importe` seguido de la línea de uso

#### Scenario: El grupo no existe
- **WHEN** se ejecuta `liquidar "Viaje"` y no hay ningún grupo con ese nombre
- **THEN** sale con código 1 y el mensaje `No existe un grupo con el nombre "Viaje".`

#### Scenario: El grupo no se puede leer
- **GIVEN** el fichero del grupo "Piso Lavapiés" no es JSON válido
- **WHEN** se ejecuta `liquidar "Piso Lavapiés"`
- **THEN** sale con código 1 y el mensaje `El grupo "Piso Lavapiés" no se puede leer: no es JSON válido.`

#### Scenario: Demasiados miembros con saldo
- **GIVEN** un grupo con más de 20 miembros cuyo saldo no es cero
- **WHEN** se ejecuta `liquidar` sobre el grupo
- **THEN** sale con código 1 y un mensaje que explica que la liquidación exacta solo se calcula con 20 miembros con saldo como mucho
