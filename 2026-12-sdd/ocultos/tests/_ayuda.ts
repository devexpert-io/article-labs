// Ayudas de los tests ocultos. Se copian a tests/ocultos/ de la copia que se corrige, nunca al repo del agente.
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, beforeEach, expect } from "vitest";
import { ejecutar } from "../../src/cli.ts";

let datos = "";
beforeEach(() => {
  datos = mkdtempSync(join(tmpdir(), "ocultos-"));
});
afterEach(() => {
  rmSync(datos, { recursive: true, force: true });
});

export const carpeta = () => datos;

export function cuentas(...args: string[]) {
  return ejecutar(args, { CUENTAS_DIR: datos });
}

export function ok(...args: string[]) {
  const r = cuentas(...args);
  expect(r.codigo, r.salida).toBe(0);
  return r.salida;
}

export function grupo(nombre: string, miembros: string[]) {
  ok("grupo", "crear", nombre, "--miembros", miembros.join(","));
}

export function gasto(g: string, concepto: string, importe: string, pagador: string, participantes?: string[]) {
  const extra = participantes ? ["--participantes", participantes.join(",")] : [];
  return ok("gasto", "anotar", g, concepto, "--importe", importe, "--pagador", pagador, ...extra);
}

const IMPORTE = "([+-]?\\d+,\\d{2}) €";

// El importe que acompaña a un nombre en un texto: "Ana 3,34 €", "Ana: +6,66 €", "Ana ..... -3,33 €".
export function importeDe(texto: string, nombre: string): string | undefined {
  const m = new RegExp(`(?:^|[^\\p{L}])${nombre}[^\\p{L}\\d+-]*?${IMPORTE}`, "u").exec(texto);
  return m?.[1];
}

// Las líneas que mencionan a un miembro, en el orden en que salen.
export function ordenDeNombres(texto: string, nombres: string[]): string[] {
  const lineas = texto.split("\n");
  return nombres
    .map((n) => ({ n, i: lineas.findIndex((l) => new RegExp(`(?:^|[^\\p{L}])${n}(?:[^\\p{L}]|$)`, "u").test(l)) }))
    .filter((x) => x.i >= 0)
    .sort((a, b) => a.i - b.i)
    .map((x) => x.n);
}

// Las líneas "X paga N € a Y" de una liquidación.
export function pagos(texto: string): string[] {
  return texto
    .split("\n")
    .map((l) => /(\p{L}+) paga (\d+,\d{2}) € a (\p{L}+)/u.exec(l))
    .filter((m): m is RegExpExecArray => m !== null)
    .map((m) => `${m[1]} paga ${m[2]} € a ${m[3]}`);
}
