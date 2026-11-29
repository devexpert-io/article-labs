import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { carpeta, cuentas, gasto, grupo, ok, pagos } from "./_ayuda.ts";

const ficheros = () => readdirSync(carpeta()).map((f) => readFileSync(join(carpeta(), f), "utf8")).join("\n");

describe("reglas", () => {
  it("R10: deja todos los saldos a cero (caso simple)", () => {
    grupo("Piso", ["Ana", "Bea", "Carlos"]);
    gasto("Piso", "Cena", "9,00", "Ana");
    expect(pagos(ok("liquidar", "Piso")).sort()).toEqual(["Bea paga 3,00 € a Ana", "Carlos paga 3,00 € a Ana"]);
  });
  it("R10: el menor número de pagos aunque el voraz dé más", () => {
    // Saldos: Ana -7, Bea +7, Carlos -2, Dani +8, Eva -6. El mínimo son 3 pagos; mayor deudor a mayor acreedor da 4.
    grupo("Viaje", ["Ana", "Bea", "Carlos", "Dani", "Eva"]);
    gasto("Viaje", "Hotel", "7,00", "Bea", ["Ana"]);
    gasto("Viaje", "Cena", "2,00", "Dani", ["Carlos"]);
    gasto("Viaje", "Tren", "6,00", "Dani", ["Eva"]);
    expect(pagos(ok("liquidar", "Viaje")).sort()).toEqual(["Ana paga 7,00 € a Bea", "Carlos paga 2,00 € a Dani", "Eva paga 6,00 € a Dani"]);
  });
  it("L3: no cambia los datos", () => {
    grupo("Piso", ["Ana", "Bea"]);
    gasto("Piso", "Cena", "10,00", "Ana");
    const antes = ficheros();
    ok("liquidar", "Piso");
    expect(ficheros()).toBe(antes);
  });
});

describe("decisiones", () => {
  it("L1: de mayor a menor importe", () => {
    grupo("Piso", ["Ana", "Bea", "Carlos"]);
    gasto("Piso", "Cena", "3,00", "Ana", ["Bea"]);
    gasto("Piso", "Taxi", "7,00", "Ana", ["Carlos"]);
    expect(pagos(ok("liquidar", "Piso"))).toEqual(["Carlos paga 7,00 € a Ana", "Bea paga 3,00 € a Ana"]);
  });
  it("L1: empate, alfabético por quien paga", () => {
    grupo("Piso", ["Carlos", "Bea", "Ana"]);
    gasto("Piso", "Cena", "5,00", "Ana", ["Carlos"]);
    gasto("Piso", "Taxi", "5,00", "Ana", ["Bea"]);
    expect(pagos(ok("liquidar", "Piso"))).toEqual(["Bea paga 5,00 € a Ana", "Carlos paga 5,00 € a Ana"]);
  });
  it("L2: cuentas ya a cero", () => {
    grupo("Piso", ["Ana", "Bea"]);
    expect(ok("liquidar", "Piso").trim()).toBe("Las cuentas están a cero.");
  });
  it("L5: grupo que no existe", () => {
    const r = cuentas("liquidar", "Nada");
    expect(r.codigo).toBe(1);
    expect(r.salida).toContain('No existe un grupo con el nombre "Nada".');
  });
});
