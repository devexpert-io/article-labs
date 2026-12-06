# Issue #2 · Bonos de horas con consumo FEFO y caducidad

**Rama asignada:** `agent/issue-02`
**Riesgo estimado:** alto (lógica de negocio, dinero y caducidad)

## Qué necesitamos

Los socios pueden comprar bonos de franjas pre-pagadas (gestionados por recepción) y usarlos al reservar pista.

## Especificación y criterios de aceptación

1. **Modelo (`src/tipos.ts` y `src/semilla.ts`):**
   - Añade el tipo `Bono`: `{ id: string; socioId: string; franjasTotales: number; franjasRestantes: number; precioCentimos: number; caducaEn: string }`.
   - Añade `bonos: Bono[]` y `contadorBonos?: number` a `Estado` (en `crearSemilla()`, `bonos: []`).
   - Añade `bonoId?: string` opcional a `Reserva`.

2. **Alta de bono (`POST /api/bonos`):**
   - Solo puede crearlo un usuario autenticado con cabecera `X-Socio` cuyo rol sea `"gestor"`: sin cabecera → `401 NO_IDENTIFICADO`; si no es gestor → `403 NO_AUTORIZADO`.
   - Recibe `{ socioId, franjas, precioCentimos, caducaEn }`.
   - Validaciones (`400 DATOS_INVALIDOS`): `socioId` string no vacío; `franjas` entero entre `3` y `20` (ambos incluidos); `precioCentimos` entero `> 0`; `caducaEn` formato `AAAA-MM-DD` estrictamente posterior al día actual del club (`caducaEn > estado.ahora.slice(0, 10)`).
   - Si el socio no existe → `404 SOCIO_NO_ENCONTRADO`. Si `!socio.cuotaActiva` → `409 CUOTA_INACTIVA`.
   - Devuelve `201` con `{ bono }` (`id` con formato `B-0001`, `franjasTotales = franjasRestantes = franjas`).

3. **Consulta de bonos del socio (`GET /api/socios/:id/bonos`):**
   - Si el socio no existe → `404 SOCIO_NO_ENCONTRADO`.
   - Devuelve `200` con `{ socioId, bonos, franjasDisponiblesTotales }`.
   - Ordena `bonos` por `caducaEn` ascendente (desempate por `id` ascendente), añadiendo `estado` calculado respecto al día actual del club (`hoy = estado.ahora.slice(0, 10)`):
     - `"caducado"` si `caducaEn < hoy` (aunque queden franjas),
     - `"agotado"` si `caducaEn >= hoy` y `franjasRestantes === 0`,
     - `"activo"` si `caducaEn >= hoy` y `franjasRestantes > 0`.
   - `franjasDisponiblesTotales` es la suma de `franjasRestantes` de los bonos `"activo"`.

4. **Reservar usando bono (`POST /api/reservas` con `usarBono?: boolean`):**
   - Si `usarBono !== undefined && typeof usarBono !== "boolean"` → `400 DATOS_INVALIDOS`.
   - Con `usarBono: true`, valida las mismas reglas del club (cuota, pista operativa, franja futura, disponibilidad, límite de 3 reservas futuras) y selecciona el bono del socio con `franjasRestantes >= 1` y `caducaEn >= inicio.slice(0, 10)` que **antes caduque** (FEFO; desempate por `id` ascendente).
   - Si no hay ningún bono válido → `409 SIN_BONO_DISPONIBLE` sin descontar franjas ni crear la reserva.
   - Si hay bono válido → descuenta `1` de `franjasRestantes`, crea la reserva con `importe: 0` y `bonoId: bono.id`.

5. **Cancelación de reserva con bono (`POST /api/reservas/:id/cancelar`):**
   - Si la reserva tiene `bonoId`, se cancela con `>= 24` horas de antelación respecto a `estado.ahora` y el bono no está caducado (`bono.caducaEn >= estado.ahora.slice(0, 10)`), devuelve `1` franja al bono (`franjasRestantes += 1`).
   - Si se cancela fuera de plazo (`< 24 h`, incluso con `forzar: true`) o el bono ya ha caducado en la fecha actual del club, **no** se devuelve la franja (con `forzar: true`, la penalización sigue siendo `r.importe`, es decir `0`).

6. **Entrega:**
   - Actualiza `README.md` y añade tests reales en `test/`.
   - Trabaja en `agent/issue-02`, añade trailer `Co-Authored-By:` al commit, pasa `npm run check`, `npm run fitness` y `npm run mutacion`, y haz `git push -u origin agent/issue-02`.
