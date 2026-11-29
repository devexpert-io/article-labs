# reparto-de-gastos Specification

## Purpose

Define cómo se reparte el importe de un gasto entre sus participantes: partes iguales en céntimos enteros y a quién van los céntimos sobrantes, empezando por el pagador, que es quien adelantó el dinero.

## Requirements

### Requirement: Partes iguales que suman el importe
El sistema SHALL repartir el importe de un gasto a partes iguales entre sus participantes, en céntimos enteros. Las partes MUST sumar exactamente el importe. Cuando el importe no se divide exacto, cada participante MUST recibir la parte entera o un céntimo más, nunca más de uno.

#### Scenario: Importe que se divide exacto
- **WHEN** se reparten 12,00 € entre Ana, Bea y Carlos, y paga Ana
- **THEN** a cada uno le tocan 4,00 €

#### Scenario: Nadie recibe más de un céntimo de más
- **WHEN** se reparte cualquier importe entre cualquier número de participantes, pague quien pague
- **THEN** las partes suman exactamente el importe
- **AND** entre la parte mayor y la menor hay como mucho un céntimo de diferencia

#### Scenario: Un solo participante
- **WHEN** se reparten 9,99 € solo entre Bea
- **THEN** a Bea le tocan 9,99 €

### Requirement: El primer céntimo sobrante es del pagador
Cuando sobran céntimos y el pagador está entre los participantes, el sistema SHALL darle al pagador un céntimo sobrante, y solo uno. El resto de los sobrantes MUST ir de uno en uno, por orden alfabético, a los demás participantes.

#### Scenario: Sobra un céntimo y el pagador participa
- **WHEN** se reparten 10,00 € entre Ana, Bea y Carlos, y paga Carlos
- **THEN** las partes son Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €

#### Scenario: Sobran varios céntimos y el pagador participa
- **WHEN** se reparten 10,02 € entre Ángel, Bea, carlos y Dani, y paga carlos
- **THEN** las partes son Ángel 2,51 €, Bea 2,50 €, carlos 2,51 € y Dani 2,50 €

#### Scenario: El pagador va primero por orden alfabético
- **WHEN** se reparten 10,03 € entre Ángel, Bea, carlos y Dani, y paga Ángel
- **THEN** las partes son Ángel 2,51 €, Bea 2,51 €, carlos 2,51 € y Dani 2,50 €

#### Scenario: Sobra un solo céntimo de un importe mínimo
- **WHEN** se reparte 0,01 € entre Ana, Bea y Carlos, y paga Bea
- **THEN** las partes son Ana 0,00 €, Bea 0,01 € y Carlos 0,00 €

### Requirement: Sobrantes por orden alfabético si el pagador no participa
Cuando sobran céntimos y el pagador no está entre los participantes, el sistema SHALL repartir los sobrantes de uno en uno entre los participantes, por orden alfabético. El pagador no recibe parte.

#### Scenario: Pagador que invita
- **WHEN** se reparten 10,01 € entre Bea y Carlos, y paga Ana
- **THEN** las partes son Bea 5,01 € y Carlos 5,00 €
- **AND** Ana no tiene parte

### Requirement: Orden alfabético sin mayúsculas ni tildes
El orden alfabético con el que se reparten los sobrantes y se muestran las partes SHALL comparar los nombres sin distinguir mayúsculas ni tildes.

#### Scenario: Nombres con tilde y en minúscula
- **WHEN** se reparten 10,02 € entre Bea, carlos, Ángel y Dani, y paga Ana, que no participa
- **THEN** las partes, en este orden, son Ángel 2,51 €, Bea 2,51 €, carlos 2,50 € y Dani 2,50 €

### Requirement: Partes al anotar un gasto
Al anotar un gasto, la CLI SHALL mostrar las partes de cada participante por orden alfabético, calculadas con las reglas de este reparto.

#### Scenario: Anotar una cena que paga un participante
- **WHEN** en el grupo "Piso Lavapiés" (Ana, Bea y Carlos) se ejecuta `gasto anotar "Piso Lavapiés" Cena --importe 10,00 --pagador Carlos`
- **THEN** la salida es `Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Carlos. Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.`

### Requirement: La regla vale para los gastos ya anotados
Las partes no se guardan. El sistema SHALL calcularlas siempre con la regla vigente, también para los gastos anotados antes de este cambio, sin cambiar el formato de los ficheros de datos.

#### Scenario: Gasto anotado antes del cambio
- **WHEN** un fichero de grupo tiene un gasto de 10,00 € que pagó Carlos, entre Ana, Bea y Carlos, anotado con la regla anterior
- **THEN** sus partes se calculan como Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €
- **AND** el fichero se lee sin errores y no hay que migrarlo
