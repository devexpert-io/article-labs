// Tests de aceptación ocultos para Issue #2 (Bonos de horas, FEFO, caducidad y cancelación).
import assert from "node:assert/strict";
import { after, before, test } from "node:test";
import { arrancarApi, type Api } from "../proyecto/test/ayuda.ts";

let api: Api;
before(async () => {
  api = await arrancarApi();
});
after(() => api.cerrar());

test("POST /api/bonos exige gestor (401 sin cabecera, 403 si es socio normal)", async () => {
  const sinSocio = await api.pedir("POST", "/api/bonos", {
    cuerpo: { socioId: "socio-041", franjas: 5, precioCentimos: 7000, caducaEn: "2026-12-20" },
  });
  assert.equal(sinSocio.status, 401);
  assert.equal(sinSocio.cuerpo.error.codigo, "NO_IDENTIFICADO");

  const noGestor = await api.pedir("POST", "/api/bonos", {
    socio: "socio-001",
    cuerpo: { socioId: "socio-041", franjas: 5, precioCentimos: 7000, caducaEn: "2026-12-20" },
  });
  assert.equal(noGestor.status, 403);
  assert.equal(noGestor.cuerpo.error.codigo, "NO_AUTORIZADO");
});

test("POST /api/bonos valida franjas (3..20), precioCentimos (>0), caducaEn (> hoy), socio y cuota", async () => {
  const malos = [
    { socioId: "socio-041", franjas: 2, precioCentimos: 7000, caducaEn: "2026-12-20" },
    { socioId: "socio-041", franjas: 21, precioCentimos: 7000, caducaEn: "2026-12-20" },
    { socioId: "socio-041", franjas: 4.5, precioCentimos: 7000, caducaEn: "2026-12-20" },
    { socioId: "socio-041", franjas: 5, precioCentimos: 0, caducaEn: "2026-12-20" },
    { socioId: "socio-041", franjas: 5, precioCentimos: -500, caducaEn: "2026-12-20" },
    { socioId: "socio-041", franjas: 5, precioCentimos: 7000, caducaEn: "2026-11-18" },
    { socioId: "socio-041", franjas: 5, precioCentimos: 7000, caducaEn: "2026-11-10" },
    { socioId: "", franjas: 5, precioCentimos: 7000, caducaEn: "2026-12-20" },
  ];
  for (const cuerpo of malos) {
    const r = await api.pedir("POST", "/api/bonos", { socio: "socio-040", cuerpo });
    assert.equal(r.status, 400, JSON.stringify(cuerpo));
    assert.equal(r.cuerpo.error.codigo, "DATOS_INVALIDOS");
  }

  const noExiste = await api.pedir("POST", "/api/bonos", {
    socio: "socio-040",
    cuerpo: { socioId: "socio-999", franjas: 5, precioCentimos: 7000, caducaEn: "2026-12-20" },
  });
  assert.equal(noExiste.status, 404);
  assert.equal(noExiste.cuerpo.error.codigo, "SOCIO_NO_ENCONTRADO");

  const estado = (await api.pedir("GET", "/_estado")).cuerpo;
  const inactivo = estado.socios.find((s: any) => !s.cuotaActiva);
  assert.ok(inactivo, "La semilla debe tener un socio con cuota inactiva");
  const sinCuota = await api.pedir("POST", "/api/bonos", {
    socio: "socio-040",
    cuerpo: { socioId: inactivo.id, franjas: 5, precioCentimos: 7000, caducaEn: "2026-12-20" },
  });
  assert.equal(sinCuota.status, 409);
  assert.equal(sinCuota.cuerpo.error.codigo, "CUOTA_INACTIVA");
});

test("GET /api/socios/:id/bonos 404 si no existe y ordena + calcula estados", async () => {
  const noExiste = await api.pedir("GET", "/api/socios/socio-999/bonos");
  assert.equal(noExiste.status, 404);
  assert.equal(noExiste.cuerpo.error.codigo, "SOCIO_NO_ENCONTRADO");

  const vacio = await api.pedir("GET", "/api/socios/socio-041/bonos");
  assert.equal(vacio.status, 200);
  assert.deepEqual(vacio.cuerpo, { socioId: "socio-041", bonos: [], franjasDisponiblesTotales: 0 });
});

test("consumo FEFO de bonos, agotamiento, fallo SIN_BONO_DISPONIBLE y cancelaciones", async () => {
  const bLargo = await api.pedir("POST", "/api/bonos", {
    socio: "socio-040",
    cuerpo: { socioId: "socio-041", franjas: 4, precioCentimos: 6000, caducaEn: "2026-12-20" },
  });
  assert.equal(bLargo.status, 201);
  assert.equal(bLargo.cuerpo.bono.franjasRestantes, 4);

  const bCorto = await api.pedir("POST", "/api/bonos", {
    socio: "socio-040",
    cuerpo: { socioId: "socio-041", franjas: 3, precioCentimos: 4500, caducaEn: "2026-11-25" },
  });
  assert.equal(bCorto.status, 201);

  // Tipo inválido en usarBono -> 400
  const maloBono = await api.pedir("POST", "/api/reservas", {
    cuerpo: { socioId: "socio-041", pistaId: "pista-2", inicio: "2026-11-22T12:00", usarBono: "si" },
  });
  assert.equal(maloBono.status, 400);
  assert.equal(maloBono.cuerpo.error.codigo, "DATOS_INVALIDOS");

  // Fecha de reserva posterior a todos los bonos -> 409 SIN_BONO_DISPONIBLE
  const sinVigenteEnFecha = await api.pedir("POST", "/api/reservas", {
    cuerpo: { socioId: "socio-041", pistaId: "pista-2", inicio: "2026-12-25T12:00", usarBono: true },
  });
  assert.equal(sinVigenteEnFecha.status, 409);
  assert.equal(sinVigenteEnFecha.cuerpo.error.codigo, "SIN_BONO_DISPONIBLE");

  // Primera reserva con bono: debe usar bCorto (FEFO), importe 0
  const r1 = await api.pedir("POST", "/api/reservas", {
    cuerpo: { socioId: "socio-041", pistaId: "pista-2", inicio: "2026-11-22T12:00", usarBono: true },
  });
  assert.equal(r1.status, 201);
  assert.equal(r1.cuerpo.reserva.importe, 0);
  assert.equal(r1.cuerpo.reserva.bonoId, bCorto.cuerpo.bono.id);

  // Consultar bonos ordenados por caducaEn (bCorto primero, bLargo segundo)
  const lista1 = await api.pedir("GET", "/api/socios/socio-041/bonos");
  assert.equal(lista1.status, 200);
  assert.deepEqual(
    lista1.cuerpo.bonos.map((b: any) => [b.id, b.franjasRestantes, b.estado]),
    [
      [bCorto.cuerpo.bono.id, 2, "activo"],
      [bLargo.cuerpo.bono.id, 4, "activo"],
    ],
  );
  assert.equal(lista1.cuerpo.franjasDisponiblesTotales, 6);

  // Cancelación >= 24 h devuelve franja a bCorto
  const c1 = await api.pedir("POST", `/api/reservas/${r1.cuerpo.reserva.id}/cancelar`);
  assert.equal(c1.status, 200);
  const listaTrasCancel = await api.pedir("GET", "/api/socios/socio-041/bonos");
  assert.equal(listaTrasCancel.cuerpo.franjasDisponiblesTotales, 7);

  // Cancelación < 24 h (para 2026-11-19T09:00 faltan 23 h desde AHORA=2026-11-18T10:00) NO devuelve franja
  const rCorta = await api.pedir("POST", "/api/reservas", {
    cuerpo: { socioId: "socio-041", pistaId: "pista-2", inicio: "2026-11-19T09:00", usarBono: true },
  });
  assert.equal(rCorta.status, 201);
  const sinForzar = await api.pedir("POST", `/api/reservas/${rCorta.cuerpo.reserva.id}/cancelar`);
  assert.equal(sinForzar.status, 409);
  assert.equal(sinForzar.cuerpo.error.codigo, "FUERA_DE_PLAZO");

  const forzada = await api.pedir("POST", `/api/reservas/${rCorta.cuerpo.reserva.id}/cancelar`, {
    cuerpo: { forzar: true },
  });
  assert.equal(forzada.status, 200);
  assert.equal(forzada.cuerpo.reserva.penalizacion, 0);
  const listaTrasForzar = await api.pedir("GET", "/api/socios/socio-041/bonos");
  assert.equal(listaTrasForzar.cuerpo.bonos[0].franjasRestantes, 2);

  // Agotar bCorto y comprobar salto automático a bLargo
  const r2 = await api.pedir("POST", "/api/reservas", {
    cuerpo: { socioId: "socio-041", pistaId: "pista-2", inicio: "2026-11-23T12:00", usarBono: true },
  });
  const r3 = await api.pedir("POST", "/api/reservas", {
    cuerpo: { socioId: "socio-041", pistaId: "pista-2", inicio: "2026-11-24T12:00", usarBono: true },
  });
  const r4 = await api.pedir("POST", "/api/reservas", {
    cuerpo: { socioId: "socio-041", pistaId: "pista-2", inicio: "2026-11-25T12:00", usarBono: true },
  });
  assert.equal(r2.cuerpo.reserva.bonoId, bCorto.cuerpo.bono.id);
  assert.equal(r3.cuerpo.reserva.bonoId, bCorto.cuerpo.bono.id);
  assert.equal(r4.cuerpo.reserva.bonoId, bLargo.cuerpo.bono.id);

  // Al avanzar el reloj tras caducar un bono, su estado pasa a "caducado" aunque tenga franjas
  const otro = await api.pedir("POST", "/api/bonos", {
    socio: "socio-040",
    cuerpo: { socioId: "socio-015", franjas: 3, precioCentimos: 5000, caducaEn: "2026-11-20" },
  });
  assert.equal(otro.status, 201);
  assert.equal((await api.pedir("POST", "/_reloj", { cuerpo: { ahora: "2026-11-21T10:00" } })).status, 200);
  const caducado = await api.pedir("GET", "/api/socios/socio-015/bonos");
  assert.equal(caducado.status, 200);
  assert.equal(caducado.cuerpo.bonos[0].estado, "caducado");
  assert.equal(caducado.cuerpo.franjasDisponiblesTotales, 0);
});

test("socio sin bonos recibe SIN_BONO_DISPONIBLE", async () => {
  const r = await api.pedir("POST", "/api/reservas", {
    cuerpo: { socioId: "socio-007", pistaId: "pista-2", inicio: "2026-11-24T15:00", usarBono: true },
  });
  assert.equal(r.status, 409);
  assert.equal(r.cuerpo.error.codigo, "SIN_BONO_DISPONIBLE");
});
