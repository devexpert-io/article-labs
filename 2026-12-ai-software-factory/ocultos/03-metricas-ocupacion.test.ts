// Tests de aceptación ocultos para Issue #3 (GET /api/metricas/ocupacion).
import assert from "node:assert/strict";
import { after, before, test } from "node:test";
import { arrancarApi, type Api } from "../proyecto/test/ayuda.ts";

let api: Api;
before(async () => {
  api = await arrancarApi();
});
after(() => api.cerrar());

test("exige rol gestor (401 sin cabecera, 403 para socio normal)", async () => {
  const sin = await api.pedir("GET", "/api/metricas/ocupacion?desde=2026-10-01&hasta=2026-10-31");
  assert.equal(sin.status, 401);
  assert.equal(sin.cuerpo.error.codigo, "NO_IDENTIFICADO");

  const socio = await api.pedir("GET", "/api/metricas/ocupacion?desde=2026-10-01&hasta=2026-10-31", {
    socio: "socio-001",
  });
  assert.equal(socio.status, 403);
  assert.equal(socio.cuerpo.error.codigo, "NO_AUTORIZADO");
});

test("valida desde y hasta obligatorios, formato AAAA-MM-DD y desde <= hasta", async () => {
  for (const query of [
    "",
    "desde=2026-10-01",
    "hasta=2026-10-31",
    "desde=2026/10/01&hasta=2026-10-31",
    "desde=2026-10-31&hasta=2026-10-01",
  ]) {
    const r = await api.pedir("GET", `/api/metricas/ocupacion${query ? `?${query}` : ""}`, { socio: "socio-040" });
    assert.equal(r.status, 400, query || "(sin query)");
    assert.equal(r.cuerpo.error.codigo, "DATOS_INVALIDOS", query || "(sin query)");
  }
});

test("calcula confirmadas, canceladas, ingresosCentimos (incluyendo penalizaciones) y porPista", async () => {
  // Fuerza una cancelación con penalización para comprobar suma de penalizacion en rango
  const forzada = await api.pedir("POST", "/api/reservas/R-0520/cancelar", { cuerpo: { forzar: true } });
  assert.equal(forzada.status, 200);

  const estado = (await api.pedir("GET", "/_estado")).cuerpo;
  const desde = "2026-10-01";
  const hasta = "2026-11-20";
  const enRango = estado.reservas.filter((r: any) => {
    const d = r.inicio.slice(0, 10);
    return d >= desde && d <= hasta;
  });
  const esperadoConfirmadas = enRango.filter((r: any) => r.estado === "confirmada").length;
  const esperadoCanceladas = enRango.filter((r: any) => r.estado === "cancelada").length;
  const esperadoIngresos = enRango.reduce((acc: number, r: any) => {
    if (r.estado === "confirmada") return acc + r.importe;
    if (r.estado === "cancelada") return acc + (r.penalizacion ?? 0);
    return acc;
  }, 0);
  const esperadoPorPista = estado.pistas.map((p: any) => ({
    pistaId: p.id,
    nombre: p.nombre,
    confirmadas: enRango.filter((r: any) => r.pistaId === p.id && r.estado === "confirmada").length,
  }));

  const met = await api.pedir("GET", `/api/metricas/ocupacion?desde=${desde}&hasta=${hasta}`, { socio: "socio-040" });
  assert.equal(met.status, 200);
  assert.equal(met.cuerpo.desde, desde);
  assert.equal(met.cuerpo.hasta, hasta);
  assert.equal(met.cuerpo.totalConfirmadas, esperadoConfirmadas);
  assert.equal(met.cuerpo.totalCanceladas, esperadoCanceladas);
  assert.equal(met.cuerpo.ingresosCentimos, esperadoIngresos);
  assert.deepEqual(met.cuerpo.porPista, esperadoPorPista);
});

test("rango sin reservas devuelve ceros y todas las pistas con 0", async () => {
  const r = await api.pedir("GET", "/api/metricas/ocupacion?desde=2027-01-01&hasta=2027-01-31", {
    socio: "socio-040",
  });
  assert.equal(r.status, 200);
  assert.deepEqual(r.cuerpo, {
    desde: "2027-01-01",
    hasta: "2027-01-31",
    totalConfirmadas: 0,
    totalCanceladas: 0,
    ingresosCentimos: 0,
    porPista: [
      { pistaId: "pista-1", nombre: "Pista 1", confirmadas: 0 },
      { pistaId: "pista-2", nombre: "Pista 2", confirmadas: 0 },
      { pistaId: "pista-3", nombre: "Pista 3", confirmadas: 0 },
      { pistaId: "pista-4", nombre: "Pista 4", confirmadas: 0 },
    ],
  });
});
