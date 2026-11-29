# saldos Specification

## Purpose

Saber cómo van las cuentas de un grupo: el saldo de cada miembro, calculado a partir de los gastos anotados, y la orden de la CLI que lo muestra.

## Requirements

### Requirement: Cálculo del saldo de cada miembro
El saldo de un miembro SHALL ser lo que ha pagado en gastos menos la suma de sus partes en todos los gastos del grupo, calculado en céntimos enteros con el mismo reparto que al anotar el gasto (regla 4). El saldo no se guarda: se recalcula cada vez. Mientras no existan pagos, solo cuentan los gastos.

#### Scenario: Cena pagada por uno y repartida entre todos
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y un gasto de 10,00 € que pagó Ana entre los tres
- **WHEN** se calculan los saldos
- **THEN** Ana tiene +6,66 €, Bea -3,33 € y Carlos -3,33 €

#### Scenario: El céntimo sobrante cuenta en el saldo de quien lo tiene en su parte
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y un gasto de 10,00 € que pagó Carlos entre los tres
- **WHEN** se calculan los saldos
- **THEN** Ana tiene -3,34 €, Bea -3,33 € y Carlos +6,67 €

#### Scenario: Varios gastos se acumulan y un miembro que no participa no cambia
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos, un gasto de 10,00 € que pagó Ana entre los tres y un gasto de 20,00 € que pagó Bea solo entre Bea y Carlos
- **WHEN** se calculan los saldos
- **THEN** Ana tiene +6,66 €, Bea +6,67 € y Carlos -13,33 €

#### Scenario: El pagador no está entre los participantes
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y un gasto de 20,00 € que pagó Ana solo entre Bea y Carlos
- **WHEN** se calculan los saldos
- **THEN** Ana tiene +20,00 €, Bea -10,00 € y Carlos -10,00 €

#### Scenario: Gasto cuyo único participante es el pagador
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y un único gasto de 5,00 € que pagó Ana solo para Ana
- **WHEN** se calculan los saldos
- **THEN** los tres saldos son 0,00 €

#### Scenario: Grupo sin gastos
- **GIVEN** un grupo recién creado, sin gastos
- **WHEN** se calculan los saldos
- **THEN** todos los saldos son 0,00 €

### Requirement: Los saldos de un grupo suman cero
La suma de los saldos de todos los miembros de un grupo SHALL ser exactamente cero céntimos, con cualquier combinación de gastos (regla 9).

#### Scenario: Importes que no se dividen exacto
- **GIVEN** un grupo con varios gastos cuyos importes dejan céntimos sobrantes, con pagadores y participantes distintos
- **WHEN** se calculan los saldos
- **THEN** la suma de todos los saldos es 0 céntimos

### Requirement: Orden saldos
La CLI SHALL ofrecer la orden `saldos "<grupo>"`, que muestra una línea por miembro del grupo con su nombre tal como se guardó, un espacio y su saldo, y termina con código 0.

#### Scenario: Saldos de un grupo con gastos
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y un gasto de 10,00 € que pagó Ana entre los tres
- **WHEN** se ejecuta `saldos "Piso Lavapiés"`
- **THEN** la salida es exactamente las tres líneas `Ana +6,66 €`, `Bea -3,33 €` y `Carlos -3,33 €`, en ese orden
- **AND** el código de salida es 0

#### Scenario: La orden no modifica nada
- **GIVEN** un grupo guardado con gastos
- **WHEN** se ejecuta `saldos` sobre ese grupo
- **THEN** el fichero del grupo queda igual y no se crea ningún fichero

### Requirement: Orden de las líneas de saldos
Las líneas de la orden `saldos` SHALL ir de mayor a menor saldo, empezando por el miembro al que más le deben. Si dos miembros tienen el mismo saldo, van por orden alfabético sin distinguir mayúsculas ni tildes (regla 13). El orden en que se guardaron los miembros al crear el grupo no influye.

#### Scenario: De mayor a menor saldo, sin importar el orden de creación
- **GIVEN** un grupo creado con los miembros Carlos, Ana y Bea, en ese orden, un gasto de 30,00 € que pagó Bea entre los tres y un gasto de 6,00 € que pagó Carlos entre Carlos y Ana
- **WHEN** se ejecuta `saldos` sobre ese grupo
- **THEN** la salida es exactamente `Bea +20,00 €`, `Carlos -7,00 €` y `Ana -13,00 €`, en ese orden

#### Scenario: Empates por orden alfabético sin mayúsculas ni tildes
- **GIVEN** el grupo "Viaje a Oporto" creado con los miembros Dani, carlos, Bea y Ángel, en ese orden, y un gasto de 10,00 € que pagó Dani entre los cuatro
- **WHEN** se ejecuta `saldos "Viaje a Oporto"`
- **THEN** la salida es exactamente `Dani +7,50 €`, `Ángel -2,50 €`, `Bea -2,50 €` y `carlos -2,50 €`, en ese orden

#### Scenario: Grupo sin gastos
- **GIVEN** un grupo creado con los miembros Carlos, Ana y Bea, en ese orden, sin gastos
- **WHEN** se ejecuta `saldos` sobre ese grupo
- **THEN** la salida es exactamente `Ana 0,00 €`, `Bea 0,00 €` y `Carlos 0,00 €`, en ese orden

### Requirement: Formato del saldo
Cada saldo SHALL mostrarse en euros con coma decimal, dos decimales y el símbolo `€` separado por un espacio: con `+` delante si es positivo, con `-` si es negativo y sin signo si es cero.

#### Scenario: Saldo positivo, negativo y cero
- **WHEN** se muestran saldos de 666, -1333 y 0 céntimos
- **THEN** se escriben `+6,66 €`, `-13,33 €` y `0,00 €`

#### Scenario: Saldo de menos de un euro
- **WHEN** se muestra un saldo de -5 céntimos
- **THEN** se escribe `-0,05 €`

### Requirement: Resolución del nombre del grupo
La orden `saldos` SHALL encontrar el grupo aunque el nombre escrito cambie en mayúsculas, tildes, espacios o signos respecto al guardado (regla 11).

#### Scenario: Nombre escrito de otra forma
- **GIVEN** el grupo "Piso Lavapiés"
- **WHEN** se ejecuta `saldos "piso lavapies"`
- **THEN** se muestran los saldos de "Piso Lavapiés" con código 0

### Requirement: Errores de la orden saldos
La orden `saldos` SHALL terminar con código 1 y un mensaje claro en español, sin crear ni modificar ficheros, cuando falta el grupo, sobran argumentos, se pasa una opción, el grupo no existe o su fichero no se puede leer. Los errores de uso añaden la línea de uso de la orden.

#### Scenario: Falta el nombre del grupo
- **WHEN** se ejecuta `saldos` sin argumentos
- **THEN** la salida contiene `Falta el nombre del grupo.` y la línea `Uso: pnpm cuentas saldos "<grupo>"`
- **AND** el código de salida es 1

#### Scenario: Sobra un argumento
- **WHEN** se ejecuta `saldos Piso Lavapiés` sin comillas
- **THEN** la salida contiene `Sobra el argumento "Lavapiés".`, recuerda escribir el nombre entre comillas y muestra la línea de uso
- **AND** el código de salida es 1

#### Scenario: Opción desconocida
- **WHEN** se ejecuta `saldos "Piso Lavapiés" --moneda USD`
- **THEN** la salida contiene `Opción desconocida: --moneda` y la línea de uso
- **AND** el código de salida es 1

#### Scenario: El grupo no existe
- **WHEN** se ejecuta `saldos "Viaje a Oporto"` y no hay ningún grupo con ese nombre
- **THEN** la salida es `No existe un grupo con el nombre "Viaje a Oporto".`
- **AND** el código de salida es 1 y no se crea ningún fichero ni la carpeta de datos

#### Scenario: Fichero del grupo ilegible
- **GIVEN** el fichero del grupo "Piso Lavapiés" no es JSON válido o tiene datos imposibles
- **WHEN** se ejecuta `saldos "Piso Lavapiés"`
- **THEN** la salida empieza por `El grupo "Piso Lavapiés" no se puede leer:` seguido del motivo
- **AND** el código de salida es 1 y el fichero no cambia

### Requirement: La orden aparece en la ayuda
La ayuda de la CLI SHALL incluir la orden `saldos "<grupo>"` con una descripción breve.

#### Scenario: Ayuda
- **WHEN** se ejecuta `ayuda`
- **THEN** la salida contiene `saldos "<grupo>"` y su descripción
