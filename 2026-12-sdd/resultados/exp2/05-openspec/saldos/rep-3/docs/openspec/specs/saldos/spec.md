# saldos Specification

## Purpose

Permite ver cuánto le deben o cuánto debe cada miembro de un grupo, calculado a partir de los gastos anotados, para saber cómo están las cuentas antes de saldarlas.

## Requirements

### Requirement: Cálculo del saldo de cada miembro
El saldo de cada miembro SHALL ser lo que ha pagado en gastos del grupo menos la suma de sus partes en esos gastos, en céntimos enteros, con las partes repartidas según la regla 4 de `docs/domain-model.md`. El saldo no se guarda: se recalcula cada vez con los gastos que hay.

#### Scenario: Cena que paga Ana entre los tres
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos
- **AND** un gasto "Cena" de 10,00 € que paga Ana entre Ana, Bea y Carlos
- **WHEN** se calculan los saldos
- **THEN** Ana tiene +6,66 €, Bea -3,33 € y Carlos -3,33 €

#### Scenario: Un miembro que no participa no cambia su saldo
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos
- **AND** un gasto "Taxi" de 20,00 € que paga Bea solo entre Bea y Carlos
- **WHEN** se calculan los saldos
- **THEN** Ana tiene 0,00 €, Bea +10,00 € y Carlos -10,00 €

#### Scenario: Pagador que no participa
- **GIVEN** un gasto de 20,00 € que paga Ana entre Bea y Carlos
- **WHEN** se calculan los saldos
- **THEN** Ana tiene +20,00 €, Bea -10,00 € y Carlos -10,00 €

#### Scenario: Pagador que es el único participante
- **GIVEN** un gasto de 5,00 € que paga Ana solo para Ana
- **WHEN** se calculan los saldos
- **THEN** el saldo de Ana no cambia por ese gasto

#### Scenario: Varios gastos se acumulan
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos
- **AND** el gasto "Cena" de 10,00 € que paga Ana entre los tres
- **AND** el gasto "Taxi" de 20,00 € que paga Bea entre Bea y Carlos
- **WHEN** se calculan los saldos
- **THEN** Ana tiene +6,66 €, Bea +6,67 € y Carlos -13,33 €

#### Scenario: Grupo sin gastos
- **GIVEN** un grupo sin gastos
- **WHEN** se calculan los saldos
- **THEN** todos los miembros tienen 0,00 €

### Requirement: Los saldos de un grupo suman cero
La suma de los saldos de todos los miembros de un grupo SHALL ser exactamente cero céntimos, también cuando los importes no se dividen exacto entre los participantes.

#### Scenario: Importe con céntimos sobrantes
- **GIVEN** el grupo "Viaje a Oporto" con Ángel, Bea, carlos y Dani
- **AND** un gasto de 10,02 € que paga Dani entre los cuatro
- **WHEN** se calculan los saldos
- **THEN** Ángel tiene -2,51 €, Bea -2,51 €, carlos -2,50 € y Dani +7,52 €
- **AND** los cuatro saldos suman 0,00 €

### Requirement: Orden saldos
La CLI SHALL ofrecer la orden `saldos "<grupo>"`, que lee el grupo sin modificarlo y muestra una línea por miembro con su nombre, dos puntos y su saldo, con código de salida 0. El nombre del grupo se busca igual que en las demás órdenes (sin distinguir mayúsculas, tildes, espacios ni signos).

#### Scenario: Mostrar los saldos de un grupo con gastos
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y la cena de 10,00 € que paga Ana entre los tres
- **WHEN** se ejecuta `saldos "Piso Lavapiés"`
- **THEN** la salida es exactamente:
  ```
  Ana: +6,66 €
  Bea: -3,33 €
  Carlos: -3,33 €
  ```
- **AND** el código de salida es 0

#### Scenario: Grupo sin gastos
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y sin gastos
- **WHEN** se ejecuta `saldos "Piso Lavapiés"`
- **THEN** cada línea muestra `0,00 €`, sin signo: `Ana: 0,00 €`, `Bea: 0,00 €` y `Carlos: 0,00 €`

#### Scenario: Nombre del grupo escrito de otra forma
- **GIVEN** el grupo "Piso Lavapiés"
- **WHEN** se ejecuta `saldos "piso lavapies"`
- **THEN** se muestran los saldos de "Piso Lavapiés" con código 0

#### Scenario: La orden no modifica el grupo
- **GIVEN** el grupo "Piso Lavapiés" con gastos
- **WHEN** se ejecuta `saldos "Piso Lavapiés"`
- **THEN** el fichero del grupo queda exactamente igual que antes

### Requirement: Orden de las líneas de saldos
La orden saldos SHALL mostrar los miembros de mayor a menor saldo: primero a quien más le deben y al final quien más debe. Si dos miembros tienen el mismo saldo, SHALL ir por orden alfabético sin distinguir mayúsculas ni tildes, como en la regla 13 de `docs/domain-model.md`. El orden en que se crearon los miembros del grupo no influye.

#### Scenario: De mayor a menor saldo
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos, creado en ese orden
- **AND** un gasto "Taxi" de 20,00 € que paga Bea solo entre Bea y Carlos
- **WHEN** se ejecuta `saldos "Piso Lavapiés"`
- **THEN** la salida es exactamente:
  ```
  Bea: +10,00 €
  Ana: 0,00 €
  Carlos: -10,00 €
  ```

#### Scenario: Empate de saldos por orden alfabético
- **GIVEN** el grupo "Piso Lavapiés" creado con los miembros Carlos, Bea y Ana, en ese orden
- **AND** un gasto "Cena" de 10,00 € que paga Ana entre los tres
- **WHEN** se ejecuta `saldos "Piso Lavapiés"`
- **THEN** la salida es exactamente:
  ```
  Ana: +6,66 €
  Bea: -3,33 €
  Carlos: -3,33 €
  ```

#### Scenario: Empate sin distinguir mayúsculas ni tildes
- **GIVEN** el grupo "Viaje a Oporto" creado con Bea, carlos, Ángel y Dani
- **AND** un gasto de 10,02 € que paga Dani entre los cuatro
- **WHEN** se ejecuta `saldos "Viaje a Oporto"`
- **THEN** la salida es exactamente:
  ```
  Dani: +7,52 €
  carlos: -2,50 €
  Ángel: -2,51 €
  Bea: -2,51 €
  ```

#### Scenario: Todos con saldo cero
- **GIVEN** el grupo "Piso Lavapiés" creado con Carlos, Ana y Bea, sin gastos
- **WHEN** se ejecuta `saldos "Piso Lavapiés"`
- **THEN** las líneas salen por orden alfabético: `Ana: 0,00 €`, `Bea: 0,00 €` y `Carlos: 0,00 €`

### Requirement: Formato del saldo
Cada saldo SHALL mostrarse en euros con dos decimales y coma decimal, seguido de ` €`. Un saldo positivo lleva `+` delante, uno negativo lleva `-` y un saldo cero no lleva signo.

#### Scenario: Saldos positivo, negativo y cero
- **WHEN** los saldos son 666, -333 y 0 céntimos
- **THEN** se muestran como `+6,66 €`, `-3,33 €` y `0,00 €`

### Requirement: Errores de la orden saldos
Ante un error, la orden saldos SHALL devolver código de salida 1 con un mensaje en español y sin mostrar saldos. Los errores de uso SHALL ir seguidos del uso de la orden.

#### Scenario: Falta el nombre del grupo
- **WHEN** se ejecuta `saldos` sin argumentos
- **THEN** el mensaje dice que falta el nombre del grupo, seguido de `Uso: pnpm cuentas saldos "<grupo>"`, con código 1

#### Scenario: Sobra un argumento
- **WHEN** se ejecuta `saldos Piso Lavapiés` sin comillas
- **THEN** el mensaje dice que sobra el argumento "Lavapiés" y recuerda escribir entre comillas un nombre con espacios, seguido del uso, con código 1

#### Scenario: Opción desconocida
- **WHEN** se ejecuta `saldos "Piso Lavapiés" --importe 3`
- **THEN** el mensaje es `Opción desconocida: --importe`, seguido del uso, con código 1

#### Scenario: El grupo no existe
- **WHEN** se ejecuta `saldos "Casa Rural"` y no hay ningún grupo con ese nombre
- **THEN** el mensaje es `No existe un grupo con el nombre "Casa Rural".` con código 1

#### Scenario: El fichero del grupo está roto
- **GIVEN** el fichero del grupo "Piso Lavapiés" no es JSON válido
- **WHEN** se ejecuta `saldos "Piso Lavapiés"`
- **THEN** el mensaje dice que el grupo "Piso Lavapiés" no se puede leer y por qué, con código 1

### Requirement: La orden saldos aparece en la ayuda
La ayuda de la CLI SHALL incluir la orden `saldos "<grupo>"` con una descripción breve.

#### Scenario: Ayuda
- **WHEN** se ejecuta `ayuda`
- **THEN** la salida incluye `saldos "<grupo>"` y una descripción que dice que muestra el saldo de cada miembro
