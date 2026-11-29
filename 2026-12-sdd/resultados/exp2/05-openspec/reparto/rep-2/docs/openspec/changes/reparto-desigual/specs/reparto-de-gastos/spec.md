# Spec Delta

## Purpose

Define cómo se reparte el importe de un gasto entre sus participantes al anotarlo con `gasto anotar`: a partes iguales, por porcentajes o por partes, siempre en céntimos enteros y con partes que suman exactamente el importe.

## ADDED Requirements

### Requirement: Reparto por porcentajes
`gasto anotar` SHALL aceptar `--porcentajes` con una lista `Nombre=porcentaje` separada por comas. Los participantes del gasto MUST ser exactamente los miembros de la lista, y la parte de cada uno MUST ser su porcentaje del importe, redondeada a céntimos según la regla de céntimos sobrantes.

#### Scenario: Porcentajes exactos
- **GIVEN** el grupo "Piso Lavapiés" con los miembros Ana, Bea y Carlos
- **WHEN** se ejecuta `gasto anotar "Piso Lavapiés" "Compra" --importe 10,00 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20`
- **THEN** la orden termina con código 0 y muestra `Gasto 1 anotado en "Piso Lavapiés": "Compra", 10,00 €, pagado por Ana. Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`

#### Scenario: Solo participan los miembros de la lista
- **GIVEN** el grupo "Piso Lavapiés" con los miembros Ana, Bea y Carlos
- **WHEN** se anota un gasto de 20,00 € pagado por Carlos con `--porcentajes Ana=75,Bea=25`
- **THEN** las partes son Ana 15,00 € y Bea 5,00 €, y Carlos no tiene parte en el gasto

#### Scenario: Un único participante con el 100 %
- **WHEN** se anota un gasto de 12,00 € con `--porcentajes Bea=100`
- **THEN** la única parte es Bea 12,00 €

### Requirement: Los porcentajes son enteros que suman 100
Cada porcentaje MUST ser un número entero mayor que cero y la suma de todos MUST ser exactamente 100. Si no se cumple, la orden SHALL terminar con código 1, un mensaje que explica el problema y sin guardar nada.

#### Scenario: Porcentajes que no suman 100
- **WHEN** se anota un gasto con `--porcentajes Ana=50,Bea=40`
- **THEN** la orden termina con código 1, muestra `Los porcentajes suman 90 % y tienen que sumar 100 %.` y el fichero del grupo no cambia

#### Scenario: Porcentaje no entero, cero o negativo
- **WHEN** se anota un gasto con `--porcentajes Ana=50,Bea=0,Carlos=50`, con `Ana=33,5,...` o con `Ana=abc,...`
- **THEN** la orden termina con código 1, el mensaje dice que el porcentaje de ese miembro tiene que ser un número entero mayor que cero y el fichero del grupo no cambia

### Requirement: Reparto por partes
`gasto anotar` SHALL aceptar `--partes` con una lista `Nombre=número de partes` separada por comas. Los participantes MUST ser exactamente los miembros de la lista y la parte de cada uno MUST ser proporcional a su número de partes, redondeada a céntimos según la regla de céntimos sobrantes.

#### Scenario: Ana paga el doble que Bea
- **GIVEN** el grupo "Piso Lavapiés" con los miembros Ana, Bea y Carlos
- **WHEN** se ejecuta `gasto anotar "Piso Lavapiés" "Cena" --importe 30,00 --pagador Carlos --partes Ana=2,Bea=1`
- **THEN** la orden termina con código 0 y muestra `Gasto 1 anotado en "Piso Lavapiés": "Cena", 30,00 €, pagado por Carlos. Partes: Ana 20,00 € y Bea 10,00 €.`

#### Scenario: Partes que no dan céntimos exactos
- **WHEN** se anota un gasto de 10,00 € con `--partes Ana=2,Bea=1`
- **THEN** las partes son Ana 6,67 € y Bea 3,33 €, que suman 10,00 €

### Requirement: El número de partes es un entero positivo
Cada número de partes MUST ser un número entero mayor que cero. Si no lo es, la orden SHALL terminar con código 1, un mensaje que explica el problema y sin guardar nada.

#### Scenario: Número de partes no válido
- **WHEN** se anota un gasto con `--partes Ana=2,Bea=0`, con `Bea=1,5` o con `Bea=uno`
- **THEN** la orden termina con código 1, el mensaje dice que el número de partes de Bea tiene que ser un número entero mayor que cero y el fichero del grupo no cambia

### Requirement: Céntimos sobrantes en el reparto desigual
Con porcentajes o partes, cada participante MUST recibir primero la parte en céntimos que le toca redondeada hacia abajo. Cada céntimo que sobre SHALL ir, de uno en uno, al participante con mayor resto (quien más ha perdido al redondear); solo si los restos empatan, por orden alfabético sin distinguir mayúsculas ni tildes. Las partes MUST sumar exactamente el importe.

#### Scenario: El céntimo sobrante va a quien tiene mayor resto
- **WHEN** se anota un gasto de 1,00 € con `--partes Ana=1,Bea=2`
- **THEN** las partes son Ana 0,33 € y Bea 0,67 € (Bea pierde 0,67 céntimos al redondear y Ana 0,33)

#### Scenario: El mayor resto manda sobre el orden alfabético
- **WHEN** se anota un gasto de 10,01 € con `--porcentajes Carlos=50,Bea=25,Ana=25`
- **THEN** las partes son Ana 2,50 €, Bea 2,50 € y Carlos 5,01 €

#### Scenario: Restos empatados se deciden por orden alfabético
- **WHEN** se anota un gasto de 10,01 € con `--porcentajes Bea=50,Ana=50`
- **THEN** las partes son Ana 5,01 € y Bea 5,00 €

#### Scenario: Nadie recibe más de un céntimo de más
- **WHEN** se anota cualquier gasto por porcentajes o por partes
- **THEN** las partes suman el importe y ninguna supera en más de un céntimo a su proporción exacta del importe

### Requirement: Nombres en la lista de reparto
Los nombres de `--porcentajes` y `--partes` SHALL resolverse a los miembros del grupo igual que los de `--participantes`: sin distinguir mayúsculas, tildes, espacios de sobra ni signos, y guardándose como están en el grupo. Un nombre que no es miembro, un nombre repetido, un nombre vacío o una entrada sin `=` MUST hacer fallar la orden con código 1 sin guardar nada.

#### Scenario: Nombres escritos de otra forma
- **GIVEN** el grupo "Piso Lavapiés" con los miembros Ana, Bea y Carlos
- **WHEN** se anota un gasto de 30,00 € con `--partes " ana = 2 , BEA=1"`
- **THEN** las partes son Ana 20,00 € y Bea 10,00 €, con los nombres tal como están en el grupo

#### Scenario: Nombre que no es miembro
- **WHEN** se anota un gasto en "Piso Lavapiés" con `--porcentajes Ana=50,Dani=50`
- **THEN** la orden termina con código 1 y muestra `"Dani" no es miembro del grupo "Piso Lavapiés".`

#### Scenario: Nombre repetido
- **WHEN** se anota un gasto con `--partes Ana=1,ana=2`
- **THEN** la orden termina con código 1 y muestra `Ana aparece más de una vez entre los participantes.`

#### Scenario: Entrada sin valor
- **WHEN** se anota un gasto con `--partes Ana=2,Bea`
- **THEN** la orden termina con código 1 y el mensaje dice que `Bea` tiene que escribirse como `Nombre=valor`

### Requirement: Una sola forma de elegir participantes
`--participantes`, `--porcentajes` y `--partes` MUST ser excluyentes. Si se indican dos o más a la vez, la orden SHALL terminar con código 1, un mensaje que lo dice seguido del uso de la orden, y sin guardar nada. Sin ninguna de las tres, el gasto se reparte a partes iguales entre todos los miembros, como hasta ahora.

#### Scenario: Porcentajes y partes a la vez
- **WHEN** se anota un gasto con `--porcentajes Ana=50,Bea=50 --partes Ana=1,Bea=1`
- **THEN** la orden termina con código 1, muestra `Usa solo una de las opciones --participantes, --porcentajes y --partes.` y a continuación el uso de `gasto anotar`

#### Scenario: Sin opciones de reparto
- **WHEN** se anota un gasto de 10,00 € en un grupo con Ana, Bea y Carlos sin `--participantes`, `--porcentajes` ni `--partes`
- **THEN** las partes son Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €

### Requirement: Confirmación del reparto
El mensaje de confirmación de un gasto repartido por porcentajes o por partes SHALL tener el mismo formato que el del reparto a partes iguales: las partes de cada participante en euros, por orden alfabético, enumeradas con comas y "y".

#### Scenario: Orden alfabético en la confirmación
- **WHEN** se anota un gasto con `--partes Carlos=1,Ana=1,Bea=2` y un importe de 40,00 €
- **THEN** el mensaje termina en `Partes: Ana 10,00 €, Bea 20,00 € y Carlos 10,00 €.`

### Requirement: El gasto guardado conserva su reparto
El gasto anotado por porcentajes o por partes SHALL guardarse en el fichero del grupo con lo necesario para recalcular las mismas partes. Los gastos guardados sin ese dato, incluidos los de ficheros creados antes de este cambio, MUST seguir leyéndose como repartidos a partes iguales entre sus participantes.

#### Scenario: Recalcular las partes de un gasto guardado
- **WHEN** se anota un gasto con `--partes Ana=2,Bea=1` y después se lee el grupo
- **THEN** el grupo se lee sin errores y las partes que se recalculan del gasto guardado son las mismas que mostró la confirmación

#### Scenario: Fichero anterior sin reparto
- **GIVEN** un fichero de grupo con gastos que solo tienen `id`, `concepto`, `importeCentimos`, `pagador` y `participantes`
- **WHEN** se anota un gasto nuevo en ese grupo
- **THEN** la orden termina con código 0 y los gastos anteriores se conservan sin cambios

#### Scenario: Reparto guardado incoherente
- **GIVEN** un fichero de grupo con un gasto cuyo reparto guardado no corresponde a sus participantes o tiene valores no válidos
- **WHEN** se anota un gasto en ese grupo
- **THEN** la orden termina con código 1 y dice que el grupo no se puede leer, con el motivo
