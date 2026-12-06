// Tests de aceptación ocultos para Issue #1 (GET /api/pistas con filtros).
import assert from "node:assert/strict";
import { after, before, test } from "node:test";
import { arrancarApi, type Api } from "../proyecto/test/ayuda.ts";

let api: Api;
before(async () => {
  api = await arrancarApi();
});
after(() => api.cerrar());

test("sin filtros devuelve las cuatro pistas en su orden original", async () => {
  const r = await api.pedir("GET", "/api/pistas");
  assert.equal(r.status, 200);
  assert.deepEqual(
    r.cuerpo.pistas.map((p: any) => p.id),
    ["pista-1", "pista-2", "pista-3", "pista-4"],
  );
});

test("filtra por tipo cristal y muro", async () => {
  const cristal = await api.pedir("GET", "/api/pistas?tipo=cristal");
  assert.equal(cristal.status, 200);
  assert.deepEqual(
    cristal.cuerpo.pistas.map((p: any) => p.id),
    ["pista-1", "pista-2", "pista-4"],
  );
  const muro = await api.pedir("GET", "/api/pistas?tipo=muro");
  assert.equal(muro.status, 200);
  assert.deepEqual(
    muro.cuerpo.pistas.map((p: any) => p.id),
    ["pista-3"],
  );
});

test("filtra por cubierta true y false", async () => {
  const cubiertas = await api.pedir("GET", "/api/pistas?cubierta=true");
  assert.equal(cubiertas.status, 200);
  assert.deepEqual(
    cubiertas.cuerpo.pistas.map((p: any) => p.id),
    ["pista-1", "pista-2"],
  );
  const descubiertas = await api.pedir("GET", "/api/pistas?cubierta=false");
  assert.equal(descubiertas.status, 200);
  assert.deepEqual(
    descubiertas.cuerpo.pistas.map((p: any) => p.id),
    ["pista-3", "pista-4"],
  );
});

test("filtra por estado operativa y cerrada", async () => {
  const ops = await api.pedir("GET", "/api/pistas?estado=operativa");
  assert.equal(ops.status, 200);
  assert.deepEqual(
    ops.cuerpo.pistas.map((p: any) => p.id),
    ["pista-1", "pista-2", "pista-3"],
  );
  const cerradas = await api.pedir("GET", "/api/pistas?estado=cerrada");
  assert.equal(cerradas.status, 200);
  assert.deepEqual(
    cerradas.cuerpo.pistas.map((p: any) => p.id),
    ["pista-4"],
  );
});

test("combina los tres filtros y devuelve lista vacía si nada coincide", async () => {
  const match = await api.pedir("GET", "/api/pistas?tipo=cristal&cubierta=false&estado=cerrada");
  assert.equal(match.status, 200);
  assert.deepEqual(
    match.cuerpo.pistas.map((p: any) => p.id),
    ["pista-4"],
  );
  const vacia = await api.pedir("GET", "/api/pistas?tipo=muro&cubierta=true");
  assert.equal(vacia.status, 200);
  assert.deepEqual(vacia.cuerpo.pistas, []);
});

test("parámetros vacíos no filtran", async () => {
  const r = await api.pedir("GET", "/api/pistas?tipo=&cubierta=&estado=");
  assert.equal(r.status, 200);
  assert.equal(r.cuerpo.pistas.length, 4);
});

test("valores inválidos devuelven 400 DATOS_INVALIDOS", async () => {
  for (const query of ["tipo=cesped", "cubierta=si", "estado=averiada"]) {
    const r = await api.pedir("GET", `/api/pistas?${query}`);
    assert.equal(r.status, 400, query);
    assert.equal(r.cuerpo.error.codigo, "DATOS_INVALIDOS", query);
  }
});
