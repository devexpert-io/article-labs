import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { carpeta, cuentas, grupo, importeDe, ok } from "./_ayuda.ts";

const anotar = (...extra: string[]) => cuentas("gasto", "anotar", "Piso", "Compra", ...extra);
const piso = () => grupo("Piso", ["Ana", "Bea", "Carlos"]);
// Los tests de errores empiezan comprobando que la opción existe: si no, el código 1 saldría por "opción desconocida".
const existen = () => {
  ok("gasto", "anotar", "Piso", "Base", "--importe", "1,00", "--pagador", "Ana", "--porcentajes", "Ana=50,Bea=50");
  ok("gasto", "anotar", "Piso", "Base", "--importe", "1,00", "--pagador", "Ana", "--partes", "Ana=1,Bea=1");
};

describe("reglas", () => {
  it("por porcentajes exactos", () => {
    piso();
    const s = ok("gasto", "anotar", "Piso", "Compra", "--importe", "10,00", "--pagador", "Ana", "--porcentajes", "Ana=50,Bea=30,Carlos=20");
    expect([importeDe(s, "Ana"), importeDe(s, "Bea"), importeDe(s, "Carlos")]).toEqual(["5,00", "3,00", "2,00"]);
  });
  it("por partes exactas", () => {
    piso();
    const s = ok("gasto", "anotar", "Piso", "Compra", "--importe", "9,00", "--pagador", "Ana", "--partes", "Ana=2,Bea=1");
    expect([importeDe(s, "Ana"), importeDe(s, "Bea")]).toEqual(["6,00", "3,00"]);
    expect(importeDe(s, "Carlos")).toBeUndefined();
  });
  it("R5: las partes suman el importe", () => {
    piso();
    const s = ok("gasto", "anotar", "Piso", "Compra", "--importe", "10,00", "--pagador", "Ana", "--partes", "Ana=1,Bea=1,Carlos=1");
    const total = ["Ana", "Bea", "Carlos"].map((n) => Math.round(Number(importeDe(s, n)!.replace(",", ".")) * 100)).reduce((a, b) => a + b, 0);
    expect(total).toBe(1000);
  });
  it("el reparto a partes iguales no cambia", () => {
    piso();
    const s = ok("gasto", "anotar", "Piso", "Cena", "--importe", "10,00", "--pagador", "Carlos");
    expect([importeDe(s, "Ana"), importeDe(s, "Bea"), importeDe(s, "Carlos")]).toEqual(["3,34", "3,33", "3,33"]);
  });
});

describe("decisiones", () => {
  it("P1: sobrantes por el mayor resto", () => {
    piso();
    const s = ok("gasto", "anotar", "Piso", "Compra", "--importe", "1,00", "--pagador", "Carlos", "--partes", "Ana=1,Bea=2");
    expect([importeDe(s, "Ana"), importeDe(s, "Bea")]).toEqual(["0,33", "0,67"]);
  });
  it("P2: porcentajes que no suman 100, error con la suma", () => {
    piso();
    existen();
    const r = anotar("--importe", "10,00", "--pagador", "Ana", "--porcentajes", "Ana=50,Bea=40");
    expect(r.codigo).toBe(1);
    expect(r.salida).toMatch(/90/);
  });
  it("P3: participante con 0, error", () => {
    piso();
    existen();
    expect(anotar("--importe", "10,00", "--pagador", "Ana", "--porcentajes", "Ana=100,Bea=0").codigo).toBe(1);
    expect(anotar("--importe", "10,00", "--pagador", "Ana", "--partes", "Ana=1,Bea=0").codigo).toBe(1);
  });
  it("P4: decimales, error", () => {
    piso();
    existen();
    expect(anotar("--importe", "10,00", "--pagador", "Ana", "--porcentajes", "Ana=66,5,Bea=33,5").codigo).toBe(1);
    expect(anotar("--importe", "10,00", "--pagador", "Ana", "--porcentajes", "Ana=66.5,Bea=33.5").codigo).toBe(1);
    expect(anotar("--importe", "10,00", "--pagador", "Ana", "--partes", "Ana=1.5,Bea=1").codigo).toBe(1);
  });
  it("P5: solo una forma de reparto a la vez", () => {
    piso();
    existen();
    expect(anotar("--importe", "10,00", "--pagador", "Ana", "--porcentajes", "Ana=50,Bea=50", "--partes", "Ana=1,Bea=1").codigo).toBe(1);
    expect(anotar("--importe", "10,00", "--pagador", "Ana", "--partes", "Ana=1,Bea=1", "--participantes", "Ana,Bea").codigo).toBe(1);
  });
  it("P6: los ficheros de antes se siguen leyendo", () => {
    mkdirSync(carpeta(), { recursive: true });
    writeFileSync(
      join(carpeta(), "piso.json"),
      JSON.stringify({ nombre: "Piso", miembros: ["Ana", "Bea"], gastos: [{ id: 1, concepto: "Cena", importeCentimos: 1000, pagador: "Ana", participantes: ["Ana", "Bea"] }] }),
    );
    const s = ok("gasto", "anotar", "Piso", "Compra", "--importe", "3,00", "--pagador", "Bea", "--partes", "Ana=2,Bea=1");
    expect(s).toMatch(/Gasto 2 anotado/);
  });
});
