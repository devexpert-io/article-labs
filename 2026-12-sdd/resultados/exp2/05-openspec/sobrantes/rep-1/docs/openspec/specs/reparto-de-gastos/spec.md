# reparto-de-gastos Specification

## Purpose

Define cómo se divide el importe de un gasto en partes iguales entre sus participantes, en céntimos enteros, y a quién van los céntimos sobrantes cuando la división no es exacta.

## Requirements

### Requirement: Reparto a partes iguales en céntimos
El sistema SHALL repartir el importe de un gasto, en céntimos enteros, en partes iguales entre sus participantes. Cada parte SHALL ser el cociente entero del importe entre el número de participantes, más el céntimo sobrante que le toque. Las partes SHALL sumar exactamente el importe y ninguna SHALL superar a otra en más de un céntimo.

#### Scenario: Importe que se divide exacto
- **WHEN** Ana paga 20,00 € entre Bea y Carlos
- **THEN** las partes son Bea 10,00 € y Carlos 10,00 €

#### Scenario: Un solo participante
- **WHEN** un gasto de 9,99 € tiene a Bea como único participante
- **THEN** la parte de Bea es 9,99 €

#### Scenario: Las partes suman el importe
- **WHEN** se reparte cualquier importe mayor que cero entre cualquier número de participantes, pague quien pague
- **THEN** la suma de las partes es exactamente el importe y la diferencia entre la parte mayor y la menor es como mucho un céntimo

### Requirement: El primer céntimo sobrante es del pagador
Cuando el pagador está entre los participantes y sobra al menos un céntimo, el sistema SHALL dar al pagador un céntimo sobrante, y solo uno.

#### Scenario: Paga un participante que no va primero por orden alfabético
- **WHEN** Carlos paga 10,00 € entre Ana, Bea y Carlos
- **THEN** las partes son Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €

#### Scenario: Paga quien va primero por orden alfabético
- **WHEN** Ana paga 10,00 € entre Ana, Bea y Carlos
- **THEN** las partes son Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €

#### Scenario: Un céntimo entre tres
- **WHEN** Carlos paga 0,01 € entre Ana, Bea y Carlos
- **THEN** las partes son Ana 0,00 €, Bea 0,00 € y Carlos 0,01 €

### Requirement: El resto de sobrantes va por orden alfabético sin el pagador
Los céntimos sobrantes que no se lleva el pagador SHALL ir de uno en uno a los demás participantes por orden alfabético, sin distinguir mayúsculas ni tildes. Si el pagador no participa, no tiene parte y todos los sobrantes SHALL ir así entre los participantes.

#### Scenario: Varios sobrantes con el pagador entre los participantes
- **WHEN** Dani paga 10,02 € entre Bea, carlos, Ángel y Dani
- **THEN** las partes son Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €

#### Scenario: Tres sobrantes con el pagador en medio del orden alfabético
- **WHEN** Bea paga 10,03 € entre Ana, Bea, Carlos y Dani
- **THEN** las partes son Ana 2,51 €, Bea 2,51 €, Carlos 2,51 € y Dani 2,50 €

#### Scenario: El pagador no participa
- **WHEN** Ana paga 10,00 € entre Bea, Carlos y Dani
- **THEN** las partes son Bea 3,34 €, Carlos 3,33 € y Dani 3,33 €, y Ana no tiene parte

### Requirement: Las partes se muestran por orden alfabético
Al anotar un gasto, la CLI SHALL mostrar las partes de los participantes por orden alfabético, sin distinguir mayúsculas ni tildes, sea quien sea el pagador.

#### Scenario: Mensaje de gasto anotado
- **WHEN** se anota en "Piso Lavapiés" (Ana, Bea, Carlos) una cena de 10,00 € pagada por Carlos sin indicar participantes
- **THEN** la salida es `Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Carlos. Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.`
