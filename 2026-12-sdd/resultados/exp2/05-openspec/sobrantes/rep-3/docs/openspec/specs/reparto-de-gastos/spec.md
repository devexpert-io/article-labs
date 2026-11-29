# reparto-de-gastos Specification

## Purpose

Define cómo se divide el importe de un gasto en partes iguales entre sus participantes y a quién van los céntimos que sobran cuando la división no es exacta.

## Requirements

### Requirement: Reparto a partes iguales
El sistema SHALL repartir el importe de un gasto, en céntimos enteros, a partes iguales entre sus participantes. Las partes SHALL sumar exactamente el importe, y la diferencia entre la parte mayor y la menor SHALL ser como mucho un céntimo.

#### Scenario: Importe divisible
- **WHEN** se reparte un gasto de 9,00 € entre Ana, Bea y Carlos
- **THEN** a cada uno le tocan 3,00 €

#### Scenario: Un solo participante
- **WHEN** se reparte un gasto de 9,99 € con Bea como única participante
- **THEN** a Bea le tocan 9,99 €

#### Scenario: Las partes suman el importe
- **WHEN** se reparte cualquier importe entre cualquier número de participantes, pague quien pague
- **THEN** las partes suman exactamente el importe y ninguna supera a otra en más de un céntimo

### Requirement: El primer céntimo sobrante es del pagador
Si sobran céntimos y el pagador está entre los participantes, el sistema SHALL dar un céntimo sobrante, y solo uno, a la parte del pagador.

#### Scenario: Paga el último por orden alfabético
- **WHEN** Carlos paga 10,00 € entre Ana, Bea y Carlos
- **THEN** las partes son Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €

#### Scenario: Paga el primero por orden alfabético
- **WHEN** Ana paga 10,00 € entre Ana, Bea y Carlos
- **THEN** las partes son Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €

#### Scenario: El pagador no se lleva más de un céntimo
- **WHEN** Dani paga 10,02 € entre Bea, carlos, Ángel y Dani
- **THEN** Dani recibe un solo céntimo sobrante y su parte es 2,51 €

### Requirement: Los demás sobrantes van por orden alfabético
El sistema SHALL repartir de uno en uno, por orden alfabético y sin distinguir mayúsculas ni tildes, los céntimos sobrantes que no van al pagador. Ese reparto es entre los participantes que no son el pagador.

#### Scenario: Sobrantes después del pagador
- **WHEN** Dani paga 10,02 € entre Bea, carlos, Ángel y Dani
- **THEN** las partes son Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €

#### Scenario: Tres sobrantes con el pagador en medio
- **WHEN** carlos paga 10,03 € entre Bea, carlos, Ángel y Dani
- **THEN** las partes son Ángel 2,51 €, Bea 2,51 €, carlos 2,51 € y Dani 2,50 €

### Requirement: El pagador que no participa no tiene parte
Si el pagador no está entre los participantes, el sistema SHALL repartir el gasto solo entre los participantes, sin darle parte ni céntimos sobrantes al pagador. Los sobrantes SHALL ir de uno en uno por orden alfabético, sin distinguir mayúsculas ni tildes.

#### Scenario: Invita y sobra un céntimo
- **WHEN** Ana paga 20,01 € entre Bea y Carlos
- **THEN** las partes son Bea 10,01 € y Carlos 10,00 €, y Ana no aparece entre las partes

### Requirement: Partes en la salida de gasto anotar
Al anotar un gasto, la CLI SHALL mostrar las partes de cada participante por orden alfabético, sin distinguir mayúsculas ni tildes, con los importes calculados según estas reglas.

#### Scenario: Cena pagada por Carlos
- **WHEN** se ejecuta `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Carlos` en un grupo con Ana, Bea y Carlos
- **THEN** la salida es `Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Carlos. Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.`
