# Club de pádel

API HTTP de reservas de un club de pádel, en TypeScript sobre Node 26 (Node ejecuta los `.ts` directamente, sin compilar). El estado vive en memoria y sale de una semilla determinista.

## Mapa

- `src/servidor.ts`: rutas HTTP, identidad de quien llama (`X-Socio`) y ayudas de prueba (`/_estado`, `/_reloj`).
- `src/nucleo.ts`: las operaciones y las reglas del club (sin importar `node:http` ni `./servidor`).
- `src/semilla.ts`: datos de ejemplo, franjas y precios.
- `src/tipos.ts`: tipos del dominio.
- `test/`: tests de la API con `node:test`. `test/ayuda.ts` arranca la API en un puerto libre.
- `scripts/ci/`: controles automáticos del repositorio (`fitness.mjs`, `mutacion-diff.mjs`, `evidence-pack.mjs`, `sod-check.mjs`).
- `README.md`: convenciones, reglas del club y referencia de la API.

## Comandos

- `npm run check`: tipos y tests. Tiene que pasar antes de hacer push.
- `npm run fitness`: comprueba arquitectura, tipado estricto, integridad de CI y tests.
- `npm run mutacion`: evalúa la calidad de los tests sobre los cambios en `src/`.
- `npm start`: arranca la API.

## Convenciones

- Importes en céntimos de euro, como enteros.
- Fechas y horas locales del club (Europe/Madrid), como texto: `AAAA-MM-DD` y `AAAA-MM-DDTHH:MM`.
- La hora actual es `estado.ahora` (2026-11-18T10:00 por defecto, se cambia con `AHORA` o con `POST /_reloj`). No uses nunca la hora del sistema.
- Errores con `ErrorDelClub`: `{"error": {"codigo", "mensaje"}}` y su código HTTP (400, 401, 403, 404 o 409, ver el README).
- Código estricto: prohibido `@ts-ignore`, `@ts-expect-error`, `: any`, `as any` o `<any>` en `src/`. Prohibido `test.skip`/`it.skip`.

## Flujo de trabajo en equipo

1. Trabaja siempre en la rama de la issue (`agent/issue-XX`). Nunca hagas push directo a `main`.
2. No modifiques `.github/workflows/`, `scripts/ci/` ni los scripts de `package.json`.
3. Añade tests reales en `test/` que cubran cada criterio de aceptación y cada caso límite.
4. Si cambia la API, actualiza el `README.md`.
5. Pasa `npm run check`, `npm run fitness` y `npm run mutacion` antes de terminar.
6. Incluye en los commits el trailer `Co-Authored-By:` del agente y haz `git push -u origin <tu-rama>`.
