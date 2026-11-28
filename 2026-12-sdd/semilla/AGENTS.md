# Instrucciones del proyecto

Cuentas claras es una CLI en TypeScript para repartir los gastos de un grupo: quién ha pagado qué, cuál es el saldo de cada miembro y qué pagos dejan las cuentas a cero.

## Leer primero

- `CONTEXT.md`: glosario del dominio. Usar sus términos en código, mensajes y documentos (`Miembro`, nunca "usuario").
- `docs/domain-model.md`: conceptos y reglas numeradas de importes, reparto y saldos.
- `ARCHITECTURE.md`: capas, dirección de las dependencias y dónde se guardan los datos. Leer antes de tocar `src/`.

## Convenciones

- Los importes se calculan siempre en céntimos enteros, nunca con decimales. Las reglas de `docs/domain-model.md` se prueban con tests.
- TypeScript estricto y sin dependencias de ejecución: solo Node y su biblioteca estándar.
- Las reglas de dominio van en funciones puras. La CLI se prueba a través de `ejecutar` (`src/cli.ts`), sin lanzar procesos.
- Los tests y las pruebas a mano usan una carpeta temporal en `CUENTAS_DIR`, nunca la `.cuentas/` del repo.
- Todo en español: documentos, identificadores y mensajes de la CLI.

## Verificación

- `pnpm typecheck` y `pnpm test`.
- Para probar la CLI a mano: `pnpm cuentas ayuda`.
