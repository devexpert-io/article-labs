# saldos Specification

## Purpose

Calcula el saldo de cada miembro de un grupo a partir de sus gastos y lo muestra con la orden `saldos` de la CLI, para saber quién debe y a quién le deben.

## Requirements

### Requirement: Cálculo del saldo de cada miembro
El saldo de un miembro SHALL ser lo que ha pagado en gastos menos la suma de sus partes, calculado en céntimos enteros con el mismo reparto que se usa al anotar el gasto (regla 4: céntimos sobrantes por orden alfabético). Positivo significa que le deben; negativo, que debe. Mientras no existan pagos registrados, el saldo solo depende de los gastos.

#### Scenario: Cena repartida entre todos
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y un gasto de 10,00 € que paga Ana entre los tres
- **WHEN** se calculan los saldos
- **THEN** Ana tiene +6,66 €, Bea -3,33 € y Carlos -3,33 €

#### Scenario: Miembro que no participa
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y un gasto de 20,00 € que paga Bea solo entre Bea y Carlos
- **WHEN** se calculan los saldos
- **THEN** Ana tiene 0,00 €, Bea +10,00 € y Carlos -10,00 €

#### Scenario: Pagador que no participa
- **GIVEN** un gasto de 20,00 € que paga Ana entre Bea y Carlos
- **WHEN** se calculan los saldos
- **THEN** Ana tiene +20,00 €, Bea -10,00 € y Carlos -10,00 €

#### Scenario: Gasto de un solo participante que es el pagador
- **GIVEN** un gasto de 5,00 € que paga Ana solo para Ana
- **WHEN** se calculan los saldos
- **THEN** el saldo de Ana no cambia por ese gasto

#### Scenario: Varios gastos se acumulan
- **GIVEN** el gasto de 10,00 € que paga Ana entre Ana, Bea y Carlos y otro de 20,00 € que paga Bea entre Bea y Carlos
- **WHEN** se calculan los saldos
- **THEN** Ana tiene +6,66 €, Bea +6,67 € y Carlos -13,33 €

#### Scenario: Grupo sin gastos
- **GIVEN** un grupo sin gastos, incluido uno cuyo fichero se creó sin el campo `gastos`
- **WHEN** se calculan los saldos
- **THEN** todos los miembros tienen saldo 0,00 €

### Requirement: Los saldos suman cero
La suma de los saldos de todos los miembros de un grupo SHALL ser exactamente cero céntimos, también cuando los importes no se dividen exacto entre los participantes (regla 9).

#### Scenario: Importe con céntimos sobrantes
- **GIVEN** el grupo "Viaje a Oporto" con Bea, carlos, Ángel y Dani y un gasto de 10,02 € que paga Dani entre todos
- **WHEN** se calculan los saldos
- **THEN** Ángel tiene -2,51 €, Bea -2,51 €, carlos -2,50 € y Dani +7,52 €
- **AND** la suma de los cuatro saldos es 0 céntimos

### Requirement: Orden `saldos` de la CLI
La CLI SHALL ofrecer la orden `saldos "<grupo>"`, que muestra una línea por miembro con su nombre, tal como se guardó, y su saldo, sin más líneas. El formato de cada línea es `<nombre>: <saldo>`, con el saldo en euros con dos decimales y coma decimal, `+` delante si es positivo, `-` si es negativo y sin signo si es cero. Termina con código 0 y no cambia ningún fichero.

#### Scenario: Saldos de un grupo con gastos
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y un gasto de 10,00 € que paga Ana entre los tres
- **WHEN** se ejecuta `saldos "Piso Lavapiés"`
- **THEN** la salida es exactamente las tres líneas `Ana: +6,66 €`, `Bea: -3,33 €` y `Carlos: -3,33 €`, en ese orden
- **AND** el código de salida es 0
- **AND** el fichero del grupo queda igual que antes

#### Scenario: Saldo cero sin signo
- **GIVEN** el grupo "Piso Lavapiés" sin gastos
- **WHEN** se ejecuta `saldos "Piso Lavapiés"`
- **THEN** la salida es `Ana: 0,00 €`, `Bea: 0,00 €` y `Carlos: 0,00 €`, una por línea

#### Scenario: Nombre del grupo sin mayúsculas ni tildes
- **GIVEN** el grupo "Piso Lavapiés"
- **WHEN** se ejecuta `saldos "piso lavapies"`
- **THEN** se muestran los saldos de "Piso Lavapiés" con código 0

#### Scenario: La orden aparece en la ayuda
- **WHEN** se ejecuta `ayuda`
- **THEN** la salida incluye el uso `saldos "<grupo>"` y una descripción de la orden

### Requirement: Orden de las líneas de `saldos`
La orden `saldos` SHALL mostrar los miembros de mayor a menor saldo: primero a quien más le deben y al final quien más debe. Si dos miembros tienen el mismo saldo, van por orden alfabético sin distinguir mayúsculas ni tildes (regla 13). El orden en que se dieron los miembros al crear el grupo no influye.

#### Scenario: De mayor a menor saldo
- **GIVEN** el grupo "Piso Lavapiés" creado con Carlos, Bea y Ana, un gasto de 10,00 € que paga Ana entre los tres y otro de 20,00 € que paga Bea entre Bea y Carlos
- **WHEN** se ejecuta `saldos "Piso Lavapiés"`
- **THEN** la salida es `Bea: +6,67 €`, `Ana: +6,66 €` y `Carlos: -13,33 €`, en ese orden

#### Scenario: Empate de saldo por orden alfabético sin mayúsculas ni tildes
- **GIVEN** el grupo "Viaje a Oporto" creado con Bea, carlos, Ángel y Dani y un gasto de 10,02 € que paga Dani entre todos
- **WHEN** se ejecuta `saldos "Viaje a Oporto"`
- **THEN** la salida es `Dani: +7,52 €`, `carlos: -2,50 €`, `Ángel: -2,51 €` y `Bea: -2,51 €`, en ese orden, con los nombres escritos como se guardaron

#### Scenario: Todos a cero
- **GIVEN** el grupo "Cena" creado con Carlos, bea y Ángel, sin gastos
- **WHEN** se ejecuta `saldos "Cena"`
- **THEN** la salida es `Ángel: 0,00 €`, `bea: 0,00 €` y `Carlos: 0,00 €`, en ese orden

### Requirement: Errores de la orden `saldos`
Ante un uso incorrecto o un grupo que no se puede leer, la orden `saldos` SHALL terminar con código 1, un mensaje claro en español y sin crear ni cambiar ningún fichero. Los errores de uso añaden la línea `Uso: pnpm cuentas saldos "<grupo>"`.

#### Scenario: Falta el grupo
- **WHEN** se ejecuta `saldos` sin argumentos
- **THEN** la salida dice `Falta el nombre del grupo.` seguida de la línea de uso, con código 1

#### Scenario: Argumento de más
- **WHEN** se ejecuta `saldos Piso Lavapiés` sin comillas
- **THEN** la salida dice `Sobra el argumento "Lavapiés". Si el nombre tiene espacios, escríbelo entre comillas.` seguida de la línea de uso, con código 1

#### Scenario: Opción desconocida
- **WHEN** se ejecuta `saldos "Piso Lavapiés" --formato json`
- **THEN** la salida dice `Opción desconocida: --formato` seguida de la línea de uso, con código 1

#### Scenario: El grupo no existe
- **GIVEN** que no hay ningún grupo "Viaje a Oporto"
- **WHEN** se ejecuta `saldos "Viaje a Oporto"`
- **THEN** la salida es `No existe un grupo con el nombre "Viaje a Oporto".`, con código 1
- **AND** no se crea ni la carpeta de datos ni ningún fichero

#### Scenario: Fichero del grupo ilegible
- **GIVEN** que el fichero del grupo "Piso Lavapiés" no es JSON válido
- **WHEN** se ejecuta `saldos "Piso Lavapiés"`
- **THEN** la salida es `El grupo "Piso Lavapiés" no se puede leer: no es JSON válido.`, con código 1
