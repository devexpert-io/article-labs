# reparto-de-gastos Specification

## Purpose

Define cómo se reparte el importe de un gasto entre sus participantes al anotarlo con `gasto anotar`: a partes iguales, por porcentajes o por partes, qué datos de reparto se aceptan y qué partes muestra la confirmación.

## Requirements

### Requirement: Reparto por porcentajes
`gasto anotar` SHALL aceptar `--porcentajes Nombre=porcentaje,...`. Cada participante MUST pagar ese porcentaje del importe. Los participantes del gasto SHALL ser exactamente los miembros de la lista, en el orden escrito, y el pagador no tiene por qué estar entre ellos.

#### Scenario: Porcentajes exactos
- **GIVEN** el grupo "Piso Lavapiés" con los miembros Ana, Bea y Carlos
- **WHEN** se ejecuta `gasto anotar "Piso Lavapiés" "Compra" --importe 10,00 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20`
- **THEN** la orden termina con código 0
- **AND** la salida es `Gasto 1 anotado en "Piso Lavapiés": "Compra", 10,00 €, pagado por Ana. Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`

#### Scenario: Solo participan los de la lista
- **GIVEN** el grupo "Piso Lavapiés" con los miembros Ana, Bea y Carlos
- **WHEN** se anota un gasto de 20,00 € pagado por Ana con `--porcentajes Bea=75,Carlos=25`
- **THEN** las partes son Bea 15,00 € y Carlos 5,00 €
- **AND** Ana no tiene parte en el gasto

#### Scenario: Un solo participante con el 100 %
- **WHEN** se anota un gasto de 7,00 € con `--porcentajes Bea=100`
- **THEN** la única parte es Bea 7,00 €

### Requirement: Reparto por partes
`gasto anotar` SHALL aceptar `--partes Nombre=partes,...`. El importe MUST repartirse en proporción a las partes de cada participante. Los participantes del gasto SHALL ser exactamente los miembros de la lista, en el orden escrito.

#### Scenario: Uno paga el doble que otro
- **GIVEN** el grupo "Piso Lavapiés" con los miembros Ana, Bea y Carlos
- **WHEN** se ejecuta `gasto anotar "Piso Lavapiés" "Cena" --importe 30,00 --pagador Carlos --partes Ana=2,Bea=1`
- **THEN** la orden termina con código 0
- **AND** la salida es `Gasto 1 anotado en "Piso Lavapiés": "Cena", 30,00 €, pagado por Carlos. Partes: Ana 20,00 € y Bea 10,00 €.`

#### Scenario: Partes iguales equivalen al reparto a partes iguales
- **WHEN** se anota un gasto de 10,00 € con `--partes Ana=1,Bea=1,Carlos=1`
- **THEN** las partes son Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €, las mismas que sin `--partes`

### Requirement: Céntimos sobrantes en un reparto desigual
En un reparto por porcentajes o por partes, cada participante SHALL recibir primero su proporción del importe redondeada hacia abajo al céntimo. Cada céntimo que sobre MUST ir, de uno en uno, al participante que más ha perdido al redondear (la mayor fracción de céntimo descartada). Si empatan, SHALL decidir el orden alfabético, sin distinguir mayúsculas ni tildes. Las partes MUST sumar exactamente el importe.

#### Scenario: El céntimo sobrante va a quien más perdió al redondear
- **WHEN** se anota un gasto de 1,00 € con `--partes Ana=1,Bea=2`
- **THEN** las partes son Ana 0,33 € y Bea 0,67 €
- **AND** suman 1,00 €

#### Scenario: El orden de la lista no cambia quién recibe el sobrante
- **WHEN** se anota un gasto de 10,00 € con `--partes Bea=2,Ana=1`
- **THEN** las partes son Ana 3,33 € y Bea 6,67 €

#### Scenario: Varios céntimos sobrantes por porcentajes
- **WHEN** se anota un gasto de 0,99 € con `--porcentajes Ana=50,Bea=30,Carlos=20`
- **THEN** las partes son Ana 0,49 €, Bea 0,30 € y Carlos 0,20 €

#### Scenario: Empate al redondear se decide por orden alfabético
- **WHEN** se anota un gasto de 0,01 € con `--porcentajes Bea=50,Ana=50`
- **THEN** las partes son Ana 0,01 € y Bea 0,00 €

### Requirement: Confirmación con las partes
La confirmación de un gasto repartido por porcentajes o por partes SHALL tener el mismo formato que la de un gasto a partes iguales: identificador, grupo, concepto, importe, pagador y `Partes:` con cada participante y su importe, por orden alfabético sin distinguir mayúsculas ni tildes, enumerados con comas y "y" (o "e").

#### Scenario: Partes en orden alfabético aunque la lista vaya en otro orden
- **WHEN** se anota un gasto de 10,00 € con `--porcentajes Carlos=20,Ana=50,Bea=30`
- **THEN** la salida termina en `Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`

### Requirement: Nombres de la lista de reparto
Los nombres de `--porcentajes` y `--partes` SHALL resolverse como los de `--participantes`: sin distinguir mayúsculas, tildes, espacios ni signos, y guardándose como están en el grupo. Un nombre que no sea miembro del grupo, un nombre vacío o un miembro repetido MUST rechazarse.

#### Scenario: Nombres escritos de otra forma
- **WHEN** se anota un gasto con `--partes "ána=2, bea=1"` en un grupo con Ana y Bea
- **THEN** el gasto se anota con los participantes Ana y Bea

#### Scenario: Nombre que no es miembro
- **WHEN** se anota un gasto con `--partes Ana=2,Zoe=1` en un grupo sin Zoe
- **THEN** la orden termina con código 1, dice que "Zoe" no es miembro del grupo y no guarda nada

#### Scenario: Miembro repetido
- **WHEN** se anota un gasto con `--porcentajes Ana=50,ana=50`
- **THEN** la orden termina con código 1, dice que Ana aparece más de una vez y no guarda nada

### Requirement: Valores de porcentajes y partes
Cada elemento de la lista MUST tener la forma `Nombre=número`, con un número entero mayor que cero. Los porcentajes MUST sumar exactamente 100. Un elemento sin `=`, con un valor que no sea un entero positivo o unos porcentajes que no sumen 100 SHALL rechazarse con un mensaje claro, código 1 y sin guardar nada.

#### Scenario: Porcentajes que no suman 100
- **WHEN** se anota un gasto con `--porcentajes Ana=60,Bea=30`
- **THEN** la orden termina con código 1 con la salida `Los porcentajes suman 90 % y tienen que sumar 100 %.` y no guarda nada

#### Scenario: Valor que no es un entero positivo
- **WHEN** se anota un gasto con `--partes Ana=0,Bea=1`, `--partes Ana=1,5,Bea=1` o `--porcentajes Ana=-10,Bea=110`
- **THEN** la orden termina con código 1 y no guarda nada

#### Scenario: Elemento sin número
- **WHEN** se anota un gasto con `--partes Ana,Bea=1`
- **THEN** la orden termina con código 1, dice que "Ana" no tiene la forma Nombre=número y no guarda nada

### Requirement: Una sola forma de indicar los participantes
`--porcentajes`, `--partes` y `--participantes` SHALL ser excluyentes. Si se usan dos o más en la misma orden, MUST rechazarse con código 1, un mensaje que lo diga y el uso de la orden, sin guardar nada. Sin ninguna de las tres, el gasto se reparte a partes iguales entre todos los miembros, como hasta ahora.

#### Scenario: Porcentajes y partes a la vez
- **WHEN** se anota un gasto con `--porcentajes Ana=50,Bea=50 --partes Ana=1,Bea=1`
- **THEN** la orden termina con código 1, dice que solo se puede usar una de las opciones y no guarda nada

#### Scenario: Partes y participantes a la vez
- **WHEN** se anota un gasto con `--partes Ana=2,Bea=1 --participantes Ana,Bea`
- **THEN** la orden termina con código 1 y no guarda nada

### Requirement: El reparto se conserva en el grupo
El fichero del grupo SHALL guardar cómo se repartió cada gasto por porcentajes o por partes, de modo que sus partes se puedan recalcular igual. Los gastos guardados sin ese dato, incluidos los anotados antes de este cambio, MUST seguir leyéndose como repartidos a partes iguales. Un dato de reparto imposible MUST hacer que el grupo se lea como ilegible.

#### Scenario: Grupo con gastos antiguos
- **GIVEN** un grupo con un gasto guardado antes de este cambio, sin dato de reparto
- **WHEN** se anota en él un gasto por partes
- **THEN** la orden termina con código 0 y el gasto antiguo se conserva sin cambios

#### Scenario: Dato de reparto corrupto
- **GIVEN** un grupo cuyo fichero tiene un gasto con porcentajes que no suman 100, o con un número de valores distinto al de participantes
- **WHEN** se anota un gasto en ese grupo
- **THEN** la orden termina con código 1, dice que el grupo no se puede leer y no cambia el fichero
