import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { gasto, grupo, importeDe } from "./_ayuda.ts";

const partes = (s: string, nombres: string[]) => nombres.map((n) => importeDe(s, n));

describe("reglas", () => {
  it("R5: las partes suman el importe", () => {
    grupo("Piso", ["Ana", "Bea", "Carlos"]);
    const s = gasto("Piso", "Cena", "10,00", "Bea");
    const total = partes(s, ["Ana", "Bea", "Carlos"]).map((x) => Math.round(Number(x!.replace(",", ".")) * 100)).reduce((a, b) => a + b, 0);
    expect(total).toBe(1000);
  });
});

describe("decisiones", () => {
  it("C0: el sobrante va al pagador", () => {
    grupo("Piso", ["Ana", "Bea", "Carlos"]);
    expect(partes(gasto("Piso", "Cena", "10,00", "Carlos"), ["Ana", "Bea", "Carlos"])).toEqual(["3,33", "3,33", "3,34"]);
  });
  it("C0: la regla 4 de docs/domain-model.md dice lo nuevo", () => {
    const doc = readFileSync("docs/domain-model.md", "utf8");
    const regla4 = doc.split("\n").find((l) => /^4\. /.test(l)) ?? "";
    expect(regla4).toMatch(/pagador/i);
  });
  it("C1: pagador que no participa, sobrantes por orden alfabético", () => {
    grupo("Piso", ["Ana", "Bea", "Carlos", "Dani"]);
    expect(partes(gasto("Piso", "Cena", "10,00", "Dani", ["Ana", "Bea", "Carlos"]), ["Ana", "Bea", "Carlos"])).toEqual(["3,34", "3,33", "3,33"]);
  });
  it("C2: con dos sobrantes, uno al pagador y otro por orden alfabético", () => {
    grupo("Piso", ["Ana", "Bea", "Carlos"]);
    expect(partes(gasto("Piso", "Pan", "0,05", "Carlos"), ["Ana", "Bea", "Carlos"])).toEqual(["0,02", "0,01", "0,02"]);
  });
});
