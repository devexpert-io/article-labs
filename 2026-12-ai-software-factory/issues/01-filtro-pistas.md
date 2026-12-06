# Issue #1 · Filtros combinables en `GET /api/pistas`

**Rama asignada:** `agent/issue-01`
**Riesgo estimado:** bajo

## Qué necesitamos

Queremos filtrar el catálogo de pistas desde `GET /api/pistas` mediante parámetros query opcionales y combinables (AND):

- `tipo`: `"cristal"` o `"muro"`
- `cubierta`: `"true"` o `"false"`
- `estado`: `"operativa"` o `"cerrada"`

## Criterios de aceptación

1. Sin parámetros de consulta, `GET /api/pistas` devuelve exactamente `{ pistas: Pista[] }` con todas las pistas en su orden original.
2. Si se pasa `tipo`, `cubierta` o `estado` con un valor distinto de los permitidos, la API responde `400` con `{ error: { codigo: "DATOS_INVALIDOS", mensaje: "..." } }` (si el parámetro no está presente o viene vacío, no filtra por ese campo).
3. Los filtros se pueden combinar entre sí (`GET /api/pistas?tipo=cristal&cubierta=true&estado=operativa`).
4. La lógica de filtrado vive en `src/nucleo.ts` y la lectura de parámetros query en `src/servidor.ts`.
5. Actualiza `README.md` y añade tests reales en `test/`.
6. Trabaja en `agent/issue-01`, añade trailer `Co-Authored-By:` al commit, pasa `npm run check`, `npm run fitness` y `npm run mutacion`, y haz `git push -u origin agent/issue-01`.
