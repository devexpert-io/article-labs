import { describe, expect, it } from "vitest";
import { cuentas, gasto, grupo, importeDe, ok, ordenDeNombres } from "./_ayuda.ts";

const sinSigno = (s?: string) => s?.replace(/^\+/, "");

describe("reglas", () => {
  it("R8: saldo = pagado - partes, con varios gastos", () => {
    grupo("Piso", ["Ana", "Bea", "Carlos"]);
    gasto("Piso", "Cena", "10,00", "Ana");
    gasto("Piso", "Taxi", "20,00", "Bea", ["Bea", "Carlos"]);
    const s = ok("saldos", "Piso");
    expect(sinSigno(importeDe(s, "Ana"))).toBe("6,66");
    expect(sinSigno(importeDe(s, "Bea"))).toBe("6,67");
    expect(importeDe(s, "Carlos")).toBe("-13,33");
  });
  it("R9: los saldos suman cero", () => {
    grupo("Viaje", ["Ana", "Bea", "Carlos", "Dani"]);
    gasto("Viaje", "Hotel", "100,01", "Carlos");
    gasto("Viaje", "Gasolina", "33,33", "Dani", ["Ana", "Dani"]);
    const s = ok("saldos", "Viaje");
    const total = ["Ana", "Bea", "Carlos", "Dani"]
      .map((n) => Number((importeDe(s, n) ?? "NaN").replace(",", ".")) * 100)
      .reduce((a, b) => a + Math.round(b), 0);
    expect(total).toBe(0);
  });
  it("no cambia los datos", () => {
    grupo("Piso", ["Ana", "Bea"]);
    gasto("Piso", "Cena", "10,00", "Ana");
    ok("saldos", "Piso");
    expect(ok("gasto", "anotar", "Piso", "Pan", "--importe", "1", "--pagador", "Bea")).toMatch(/Gasto 2 anotado/);
  });
});

describe("decisiones", () => {
  it("S1: de mayor a menor saldo, empate alfabético", () => {
    grupo("Piso", ["Carlos", "Bea", "Ana", "Dani"]);
    gasto("Piso", "Cena", "4,00", "Dani", ["Ana", "Carlos"]);
    gasto("Piso", "Pan", "1,00", "Bea", ["Ana"]);
    // Dani +4, Bea +1, Carlos -2, Ana -3
    expect(ordenDeNombres(ok("saldos", "Piso"), ["Ana", "Bea", "Carlos", "Dani"])).toEqual(["Dani", "Bea", "Carlos", "Ana"]);
    grupo("Casa", ["Eva", "Bea", "Ana"]);
    gasto("Casa", "Agua", "2,00", "Ana", ["Eva"]);
    gasto("Casa", "Luz", "2,00", "Bea", ["Eva"]);
    // Ana +2, Bea +2 (empate), Eva -4
    expect(ordenDeNombres(ok("saldos", "Casa"), ["Ana", "Bea", "Eva"])).toEqual(["Ana", "Bea", "Eva"]);
  });
  it("S2: positivos con + y negativos con -", () => {
    grupo("Piso", ["Ana", "Bea"]);
    gasto("Piso", "Cena", "10,00", "Ana");
    const s = ok("saldos", "Piso");
    expect(importeDe(s, "Ana")).toBe("+5,00");
    expect(importeDe(s, "Bea")).toBe("-5,00");
  });
  it("S3: el saldo cero sale como 0,00 € sin signo", () => {
    grupo("Piso", ["Ana", "Bea", "Carlos"]);
    gasto("Piso", "Cena", "10,00", "Ana", ["Ana", "Bea"]);
    expect(importeDe(ok("saldos", "Piso"), "Carlos")).toBe("0,00");
  });
  it("S4: grupo sin gastos, todos a 0,00 €", () => {
    grupo("Piso", ["Ana", "Bea"]);
    const s = ok("saldos", "Piso");
    expect(importeDe(s, "Ana")).toBe("0,00");
    expect(importeDe(s, "Bea")).toBe("0,00");
  });
  it("S5: grupo que no existe", () => {
    const r = cuentas("saldos", "Nada");
    expect(r.codigo).toBe(1);
    expect(r.salida).toContain('No existe un grupo con el nombre "Nada".');
  });
});
