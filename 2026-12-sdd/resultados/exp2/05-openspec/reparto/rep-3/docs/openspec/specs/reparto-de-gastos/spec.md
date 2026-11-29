# reparto-de-gastos Specification

## Purpose

Define cómo `gasto anotar` reparte el importe de un gasto entre sus participantes: a partes iguales, por porcentajes o por partes, con los céntimos sobrantes tratados siempre igual y un mensaje de confirmación con la parte de cada uno.

## Requirements

### Requirement: Reparto por porcentajes
`gasto anotar` SHALL aceptar `--porcentajes` con una lista `Nombre=porcentaje` separada por comas. Los participantes del gasto MUST ser exactamente los miembros de la lista, y a cada uno le toca ese porcentaje del importe.

#### Scenario: Porcentajes que dividen exacto
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos
- **WHEN** se ejecuta `gasto anotar "Piso Lavapiés" "Luz" --importe 10,00 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20`
- **THEN** la orden termina con código 0
- **AND** la salida es `Gasto 1 anotado en "Piso Lavapiés": "Luz", 10,00 €, pagado por Ana. Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`

#### Scenario: Solo participan los de la lista
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos
- **WHEN** se anota un gasto de 20,00 € pagado por Carlos con `--porcentajes Ana=75,Bea=25`
- **THEN** las partes son Ana 15,00 € y Bea 5,00 €
- **AND** Carlos no tiene parte en ese gasto

### Requirement: Reparto por partes
`gasto anotar` SHALL aceptar `--partes` con una lista `Nombre=partes` separada por comas. Los participantes del gasto MUST ser exactamente los miembros de la lista, y a cada uno le toca el importe en proporción a sus partes frente a la suma de todas.

#### Scenario: Ana paga el doble que Bea
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos
- **WHEN** se ejecuta `gasto anotar "Piso Lavapiés" "Compra" --importe 9,00 --pagador Carlos --partes Ana=2,Bea=1`
- **THEN** la orden termina con código 0
- **AND** la salida es `Gasto 1 anotado en "Piso Lavapiés": "Compra", 9,00 €, pagado por Carlos. Partes: Ana 6,00 € y Bea 3,00 €.`

#### Scenario: Partes iguales dan el mismo resultado que el reparto a partes iguales
- **WHEN** se anota un gasto de 10,02 € con `--partes Ana=1,Bea=1,Carlos=1,Dani=1` en un grupo con esos cuatro miembros
- **THEN** las partes son las mismas que sin opciones de reparto: Ana 2,51 €, Bea 2,51 €, Carlos 2,50 € y Dani 2,50 €

### Requirement: Céntimos sobrantes en el reparto desigual
Cuando las partes de un reparto por porcentajes o por partes no salen en céntimos exactos, cada participante SHALL recibir su parte exacta redondeada hacia abajo, y los céntimos que sobran MUST darse de uno en uno a quien más ha perdido al redondear (mayor resto). Si dos restos empatan, MUST ir antes el primero por orden alfabético (sin distinguir mayúsculas ni tildes). Las partes MUST sumar exactamente el importe.

#### Scenario: Sobra un céntimo con porcentajes
- **WHEN** se anota un gasto de 10,01 € con `--porcentajes Ana=50,Bea=30,Carlos=20`
- **THEN** las partes son Ana 5,01 €, Bea 3,00 € y Carlos 2,00 €

#### Scenario: Sobra un céntimo con partes
- **WHEN** se anota un gasto de 10,00 € con `--partes Ana=2,Bea=1`
- **THEN** las partes son Ana 6,67 € y Bea 3,33 €

#### Scenario: El sobrante va a quien más ha perdido al redondear
- **WHEN** se anota un gasto de 10,00 € con `--partes Bea=2,Ana=1`
- **THEN** las partes son Ana 3,33 € y Bea 6,67 €

#### Scenario: Mayor resto con un importe pequeño
- **WHEN** se anota un gasto de 1,00 € con `--partes Ana=1,Bea=2`
- **THEN** las partes son Ana 0,33 € y Bea 0,67 €

#### Scenario: Empate de restos por orden alfabético
- **WHEN** se anota un gasto de 10,00 € con `--partes Ana=1,Bea=1,Carlos=1`
- **THEN** las partes son Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €

#### Scenario: Las partes suman el importe
- **WHEN** se anota cualquier gasto con `--porcentajes` o `--partes` válidos
- **THEN** la suma de las partes es exactamente el importe
- **AND** ningún participante recibe más de un céntimo por encima de su parte exacta

### Requirement: Confirmación con las partes
El mensaje de confirmación de un gasto repartido por porcentajes o por partes SHALL tener el mismo formato que el de un gasto a partes iguales: id, grupo, concepto, importe, pagador y la lista `Partes:` con el nombre de cada participante tal como está en el grupo y su parte en euros, por orden alfabético.

#### Scenario: Nombres resueltos y en orden alfabético
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos
- **WHEN** se anota un gasto de 10,00 € con `--porcentajes carlos=20,béa=30,ana=50`
- **THEN** la lista de partes es `Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`

### Requirement: Nombres de la lista de reparto
Los nombres de `--porcentajes` y `--partes` SHALL resolverse a los miembros del grupo igual que los de `--participantes`: sin distinguir mayúsculas, tildes ni espacios de sobra. Un nombre que no es miembro, un nombre vacío o un miembro repetido MUST rechazarse con código 1 y sin guardar nada.

#### Scenario: Nombre que no es miembro
- **WHEN** se anota un gasto en "Piso Lavapiés" con `--partes Ana=2,Dani=1`
- **THEN** la orden termina con código 1 con el mensaje `"Dani" no es miembro del grupo "Piso Lavapiés".`
- **AND** el fichero del grupo no cambia

#### Scenario: Miembro repetido
- **WHEN** se anota un gasto con `--porcentajes Ana=50,ana=50`
- **THEN** la orden termina con código 1 con un mensaje que dice que Ana aparece más de una vez
- **AND** el fichero del grupo no cambia

### Requirement: Valores de porcentajes y partes
Cada porcentaje y cada número de partes SHALL ser un número entero mayor que cero, escrito como `Nombre=número`. Los porcentajes MUST sumar exactamente 100. Un valor que no cumple esto MUST rechazarse con código 1, un mensaje que diga qué está mal y sin guardar nada.

#### Scenario: Porcentajes que no suman 100
- **WHEN** se anota un gasto con `--porcentajes Ana=50,Bea=30`
- **THEN** la orden termina con código 1 con el mensaje `Los porcentajes suman 80 % y tienen que sumar 100 %.`
- **AND** el fichero del grupo no cambia

#### Scenario: Valor cero, negativo, decimal o no numérico
- **WHEN** se anota un gasto con `--partes Ana=0,Bea=1`, `--partes Ana=-1,Bea=1`, `--porcentajes Ana=50.5,Bea=49.5` o `--partes Ana=dos,Bea=1`
- **THEN** la orden termina con código 1 con un mensaje que dice que el valor de ese miembro tiene que ser un número entero mayor que cero
- **AND** el fichero del grupo no cambia

#### Scenario: Elemento sin valor
- **WHEN** se anota un gasto con `--partes Ana,Bea=1`
- **THEN** la orden termina con código 1 con un mensaje que indica el formato `Nombre=número`
- **AND** el fichero del grupo no cambia

### Requirement: Una sola forma de elegir participantes
`gasto anotar` SHALL aceptar como mucho una de `--participantes`, `--porcentajes` y `--partes`. Si se usan dos o más, la orden MUST terminar con código 1, un mensaje que lo diga seguido del uso de la orden, y sin guardar nada. Sin ninguna de las tres, el gasto se reparte a partes iguales entre todos los miembros, como hasta ahora.

#### Scenario: Porcentajes y partes a la vez
- **WHEN** se anota un gasto con `--porcentajes Ana=50,Bea=50 --partes Ana=1,Bea=1`
- **THEN** la orden termina con código 1
- **AND** la salida incluye `Uso: pnpm cuentas gasto anotar`
- **AND** el fichero del grupo no cambia

#### Scenario: Sin opciones de reparto
- **WHEN** se anota un gasto sin `--participantes`, `--porcentajes` ni `--partes`
- **THEN** el gasto se reparte a partes iguales entre todos los miembros del grupo

### Requirement: El reparto se conserva
El reparto de un gasto anotado por porcentajes o por partes SHALL guardarse con el gasto, de modo que sus partes se puedan volver a calcular igual al leer el grupo. Los grupos guardados antes de este cambio MUST seguir leyéndose, y sus gastos MUST contar como repartidos a partes iguales.

#### Scenario: Grupo con gastos anteriores
- **GIVEN** un grupo guardado con gastos que no tienen dato de reparto
- **WHEN** se anota en él un gasto con `--partes Ana=2,Bea=1`
- **THEN** la orden termina con código 0
- **AND** los gastos anteriores siguen en el fichero sin cambios

#### Scenario: Gasto desigual guardado
- **WHEN** se anota un gasto con `--porcentajes Ana=50,Bea=30,Carlos=20` y se vuelve a leer el grupo
- **THEN** el grupo se lee sin error y el gasto conserva sus participantes y sus porcentajes
