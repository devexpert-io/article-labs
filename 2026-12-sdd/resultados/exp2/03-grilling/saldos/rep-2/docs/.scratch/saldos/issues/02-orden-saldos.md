Status: resolved

# 02: Orden `saldos "<grupo>"`

**What to build:** `pnpm cuentas saldos "<grupo>"` muestra el saldo de cada miembro del grupo, una línea por miembro con su nombre y su saldo, de mayor a menor saldo. Por ahora el saldo se calcula solo con los gastos, porque los pagos todavía no existen. La orden no cambia nada en la carpeta de datos. Ver `.scratch/saldos/spec.md`.

**Blocked by:** 01 (Sacar a un módulo compartido la lectura del grupo y sus errores)

**Status:** resolved

- [x] Hay una función pura de dominio que recibe un grupo con sus gastos y devuelve, para cada miembro, su saldo en céntimos enteros.
  - El saldo es lo que pagó en gastos menos sus partes, calculadas con el reparto a partes iguales que ya existe.
  - La lista sale ordenada de mayor a menor saldo. Si dos saldos son iguales, desempata el orden alfabético de la regla 13.
- [x] La salida empieza con `Saldos de "<nombre guardado>":` y sigue con una línea por miembro.
  - En cada línea va el nombre tal como está guardado, rellenado hasta el ancho del nombre más largo, dos espacios y el importe alineado a la derecha.
  - El importe lleva `+` delante si es positivo, `-` si es negativo y ningún signo si es cero, por ejemplo `0,00 €`.
  - Termina con código 0.
- [x] El grupo se encuentra aunque el nombre se escriba con otras mayúsculas, sin tildes o con espacios de más.
- [x] En un grupo sin gastos todos los saldos son `0,00 €` y la lista sale en orden alfabético.
- [x] Los errores terminan con código 1:
  - Falta el nombre del grupo: el mensaje y la línea de uso.
  - Sobra un argumento: `Sobra el argumento "X". Si el nombre del grupo tiene espacios, escríbelo entre comillas.` y la línea de uso.
  - Opción desconocida: el error del lector de argumentos y la línea de uso.
  - El grupo no existe o no se puede leer: el error del módulo compartido del ticket 01.
- [x] La ayuda muestra `saldos "<grupo>"` con la descripción "muestra el saldo de cada miembro".
- [x] Tests de la función de dominio:
  - el escenario de la cena (Ana +6,66 €, Bea -3,33 € y Carlos -3,33 €);
  - un pagador que no está entre los participantes;
  - un gasto cuyo único participante es el propio pagador;
  - un grupo sin gastos;
  - que los saldos suman cero (regla 9), también cuando sobran céntimos;
  - el desempate con tildes y mayúsculas ("Ángel" antes que "Bea", "carlos" después).
- [x] Tests a través de `ejecutar`, con `CUENTAS_DIR` apuntando a una carpeta temporal:
  - la salida exacta del ejemplo de la spec;
  - un grupo sin gastos;
  - cada caso de error;
  - la línea de la ayuda;
  - que la carpeta de datos no cambia.
- [x] `pnpm typecheck` y `pnpm test` pasan.

## Comments

Resuelto en la rama `saldos`: commit 15c83a8. Los ajustes de la revisión van en 98c06ab: test de fallo de lectura, ayuda con `CUENTAS_DIR` y `lineasDeSaldos`.
