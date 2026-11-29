# liquidacion Specification

## Purpose

Proponer, para un grupo, la lista más corta de pagos que deja todos los saldos a cero (regla 10 de `docs/domain-model.md`), sin cambiar los datos del grupo.

## Requirements

### Requirement: Orden liquidar
La CLI SHALL ofrecer la orden `liquidar "<grupo>"`, que recibe exactamente un argumento posicional, el nombre del grupo, y ninguna opción. El grupo se busca con la misma comparación de nombres que el resto de órdenes (regla 11). La ayuda SHALL mostrar su uso `liquidar "<grupo>"` y una descripción.

#### Scenario: La ayuda muestra la orden
- **WHEN** se ejecuta `ayuda`
- **THEN** la salida incluye `liquidar "<grupo>"` con su descripción

#### Scenario: Nombre del grupo escrito de otra forma
- **GIVEN** el grupo "Piso Lavapiés"
- **WHEN** se ejecuta `liquidar "piso lavapies"`
- **THEN** la orden liquida el grupo "Piso Lavapiés" con código 0

#### Scenario: Falta el nombre del grupo
- **WHEN** se ejecuta `liquidar` sin argumentos
- **THEN** la orden termina con código 1 y la salida es `Falta el nombre del grupo.` seguida de una línea `Uso: pnpm cuentas liquidar "<grupo>"`

#### Scenario: Sobra un argumento
- **WHEN** se ejecuta `liquidar Piso Lavapiés` sin comillas
- **THEN** la orden termina con código 1, la salida empieza por `Sobra el argumento "Lavapiés". Si el nombre tiene espacios, escríbelo entre comillas.` e incluye la línea de uso

#### Scenario: Opción desconocida
- **WHEN** se ejecuta `liquidar "Piso Lavapiés" --importe 3`
- **THEN** la orden termina con código 1, la salida empieza por `Opción desconocida: --importe` e incluye la línea de uso

### Requirement: Grupo que no existe o no se puede leer
Si el grupo no existe o su fichero no se puede leer, `liquidar` SHALL terminar con código 1 y un mensaje que lo explique, igual que `gasto anotar`.

#### Scenario: Grupo que no existe
- **WHEN** se ejecuta `liquidar "Viaje"` y no hay ningún grupo con ese nombre
- **THEN** la orden termina con código 1 y la salida es `No existe un grupo con el nombre "Viaje".`

#### Scenario: Fichero del grupo roto
- **GIVEN** el fichero del grupo "Piso Lavapiés" no es JSON válido
- **WHEN** se ejecuta `liquidar "Piso Lavapiés"`
- **THEN** la orden termina con código 1 y la salida es `El grupo "Piso Lavapiés" no se puede leer: no es JSON válido.`

### Requirement: Saldos de los que sale la liquidación
La liquidación SHALL calcularse a partir del saldo de cada miembro según la regla 8: lo que ha pagado en gastos menos sus partes (reparto de las reglas 4 y 13). Mientras no haya pagos registrados, solo cuentan los gastos. Los saldos de un grupo SHALL sumar cero (regla 9).

#### Scenario: Cena repartida entre tres
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y una cena de 10,00 € que paga Ana entre los tres
- **WHEN** se calculan los saldos
- **THEN** son Ana +6,66 €, Bea -3,33 € y Carlos -3,33 €, y suman cero

#### Scenario: Pagador que no participa
- **GIVEN** un taxi de 20,00 € que paga Ana solo entre Bea y Carlos
- **WHEN** se calculan los saldos
- **THEN** son Ana +20,00 €, Bea -10,00 € y Carlos -10,00 €

#### Scenario: Gasto del pagador consigo mismo
- **GIVEN** un gasto de 5,00 € que paga Bea con Bea como única participante
- **WHEN** se calculan los saldos
- **THEN** ningún saldo cambia por ese gasto

### Requirement: Formato de la liquidación
Si hay algún saldo distinto de cero, `liquidar` SHALL terminar con código 0 y escribir solo los pagos propuestos, una línea por pago con el formato `<quién paga> paga <importe> a <quién recibe>`, por ejemplo `Bea paga 3,33 € a Ana`. Los nombres SHALL salir como están guardados en el grupo y el importe con dos decimales, coma y `€`.

#### Scenario: Dos miembros le deben a uno
- **GIVEN** el grupo "Piso Lavapiés" con Ana, Bea y Carlos y una cena de 10,00 € que paga Ana entre los tres
- **WHEN** se ejecuta `liquidar "Piso Lavapiés"`
- **THEN** la orden termina con código 0 y la salida es exactamente:
  ```
  Bea paga 3,33 € a Ana
  Carlos paga 3,33 € a Ana
  ```

### Requirement: Orden de los pagos propuestos
Las líneas de la liquidación SHALL ir ordenadas de mayor a menor importe. Si dos pagos tienen el mismo importe, SHALL ir por quien paga con el orden alfabético de la regla 13, y si también coincide quien paga, por quien recibe.

#### Scenario: De mayor a menor importe
- **GIVEN** el grupo con Ana, Bea y Carlos, un gasto de 2,00 € que paga Carlos solo para Ana y otro de 5,00 € que paga Carlos solo para Bea
- **WHEN** se ejecuta `liquidar` sobre ese grupo
- **THEN** la salida es exactamente:
  ```
  Bea paga 5,00 € a Carlos
  Ana paga 2,00 € a Carlos
  ```

#### Scenario: Mismo importe, orden alfabético de quien paga sin mayúsculas ni tildes
- **GIVEN** el grupo con miembros "carlos", "Ángel" y "Bea", y un gasto de 9,00 € que paga Bea entre los tres
- **WHEN** se ejecuta `liquidar` sobre ese grupo
- **THEN** la salida es exactamente:
  ```
  Ángel paga 3,00 € a Bea
  carlos paga 3,00 € a Bea
  ```

### Requirement: La liquidación es la más corta
La liquidación SHALL tener el menor número de pagos propuestos posible entre todas las listas de pagos que dejan todos los saldos a cero (regla 10). Cada pago propuesto SHALL ir de un miembro con saldo negativo a otro con saldo positivo, por un importe mayor que cero en céntimos enteros.

#### Scenario: Caso en que repartir de mayor a mayor no da el mínimo
- **GIVEN** el grupo con Ana, Bea, Carlos, Dani y Eva, un gasto de 6,00 € que paga Ana entre Dani y Eva, y un gasto de 4,00 € que paga Bea solo para Carlos (saldos Ana +6,00 €, Bea +4,00 €, Carlos -4,00 €, Dani -3,00 € y Eva -3,00 €)
- **WHEN** se ejecuta `liquidar` sobre ese grupo
- **THEN** la salida tiene 3 pagos propuestos, exactamente:
  ```
  Carlos paga 4,00 € a Bea
  Dani paga 3,00 € a Ana
  Eva paga 3,00 € a Ana
  ```

#### Scenario: Registrar los pagos propuestos deja todo a cero
- **GIVEN** cualquier grupo con saldos distintos de cero
- **WHEN** se aplican a los saldos todos los pagos propuestos por la liquidación (regla 8)
- **THEN** todos los saldos quedan a cero

### Requirement: Liquidación determinista
Con los mismos datos del grupo, `liquidar` SHALL dar siempre las mismas líneas en el mismo orden, aunque haya varias listas igual de cortas.

#### Scenario: Dos ejecuciones seguidas
- **GIVEN** un grupo con varios gastos
- **WHEN** se ejecuta `liquidar` dos veces sobre él
- **THEN** las dos salidas son idénticas

### Requirement: Cuentas ya a cero
Si todos los saldos del grupo son cero, `liquidar` SHALL terminar con código 0 y la salida SHALL ser exactamente `Las cuentas están a cero.`

#### Scenario: Grupo sin gastos
- **GIVEN** el grupo "Piso Lavapiés" recién creado, sin gastos
- **WHEN** se ejecuta `liquidar "Piso Lavapiés"`
- **THEN** la orden termina con código 0 y la salida es exactamente `Las cuentas están a cero.`

#### Scenario: Gastos que se compensan
- **GIVEN** un gasto de 10,00 € que paga Ana solo para Bea y otro de 10,00 € que paga Bea solo para Ana
- **WHEN** se ejecuta `liquidar` sobre ese grupo
- **THEN** la orden termina con código 0 y la salida es exactamente `Las cuentas están a cero.`

### Requirement: Liquidar no cambia nada
Calcular la liquidación SHALL NOT escribir en la carpeta de datos: el fichero del grupo queda byte a byte igual y no se crean ficheros nuevos.

#### Scenario: El fichero no cambia
- **GIVEN** un grupo con gastos
- **WHEN** se ejecuta `liquidar` sobre él
- **THEN** el contenido del fichero del grupo es el mismo que antes y la carpeta de datos tiene los mismos ficheros

### Requirement: Límite de miembros con saldo
Para garantizar la liquidación más corta en un tiempo razonable, si el grupo tiene más de 20 miembros con saldo distinto de cero `liquidar` SHALL terminar con código 1 y la salida `El grupo "<grupo>" tiene demasiados miembros con saldo para calcular la liquidación más corta (más de 20).`

#### Scenario: Más de 20 miembros con saldo
- **GIVEN** un grupo de 22 miembros en el que uno ha pagado un gasto repartido entre los otros 21
- **WHEN** se ejecuta `liquidar` sobre ese grupo
- **THEN** la orden termina con código 1 y la salida es el mensaje del límite

#### Scenario: Justo 20 miembros con saldo
- **GIVEN** un grupo de 20 miembros en el que uno ha pagado un gasto repartido entre los otros 19
- **WHEN** se ejecuta `liquidar` sobre ese grupo
- **THEN** la orden termina con código 0 y propone 19 pagos
