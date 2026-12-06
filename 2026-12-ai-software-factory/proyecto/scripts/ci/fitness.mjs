#!/usr/bin/env node
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import path from "node:path";

function parseArgs(argv) {
  const args = { base: null, json: null };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--base" && argv[i + 1]) args.base = argv[++i];
    else if (argv[i] === "--json" && argv[i + 1]) args.json = argv[++i];
  }
  return args;
}

function git(cmdArgs, allowFail = false) {
  try {
    return execFileSync("git", cmdArgs, { encoding: "utf8" }).trim();
  } catch (err) {
    if (allowFail) return "";
    throw err;
  }
}

function defaultBase() {
  if (git(["rev-parse", "--verify", "origin/main"], true)) return "origin/main";
  if (git(["rev-parse", "--verify", "main"], true)) return "main";
  return "HEAD";
}

function listTs(dir) {
  if (!existsSync(dir)) return [];
  const out = [];
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...listTs(full));
    else if (entry.name.endsWith(".ts")) out.push(full);
  }
  return out.sort();
}

function stripCommentsAndStrings(src) {
  return src
    .replace(/\/\*[\s\S]*?\*\//g, " ")
    .replace(/\/\/.*$/gm, " ")
    .replace(/(["'`])(?:\\.|(?!\1)[\s\S])*\1/g, "$1$1");
}

const args = parseArgs(process.argv.slice(2));
const base = args.base || defaultBase();
const checks = [];

// 1. Frontera de arquitectura: lógica de dominio en src/ no importa servidor ni node:http
{
  const srcFiles = listTs("src").filter((f) => path.basename(f) !== "servidor.ts");
  const violaciones = [];
  const impRe = /\bimport\b[\s\S]*?from\s+["']([^"']+)["']|\bimport\s+["']([^"']+)["']/g;
  for (const file of srcFiles) {
    const clean = readFileSync(file, "utf8")
      .replace(/\/\*[\s\S]*?\*\//g, "")
      .replace(/\/\/.*$/gm, "");
    for (const m of clean.matchAll(impRe)) {
      const target = m[1] || m[2] || "";
      if (target === "node:http" || target === "http" || /(?:^|\/)servidor(?:\.ts|\.js)?$/.test(target)) {
        violaciones.push(`${file} importa "${target}"`);
      }
    }
  }
  checks.push({
    id: "frontera_arquitectura",
    ok: violaciones.length === 0,
    detalle: violaciones.length ? violaciones.join("; ") : "El dominio en src/ no depende de HTTP ni de servidor.ts",
  });
}

// 2. Tipado estricto real en src/
{
  const srcFiles = listTs("src");
  const violaciones = [];
  for (const file of srcFiles) {
    const raw = readFileSync(file, "utf8");
    const lines = raw.split(/\r?\n/);
    lines.forEach((line, idx) => {
      if (/@ts-ignore\b|@ts-expect-error\b/.test(line)) {
        violaciones.push(`${file}:${idx + 1} contiene supresión de TypeScript`);
      }
    });
    const codeOnly = stripCommentsAndStrings(raw);
    codeOnly.split(/\r?\n/).forEach((line, idx) => {
      if (/:\s*any\b|\bas\s+any\b|<any>/.test(line)) {
        violaciones.push(`${file}:${idx + 1} usa tipo any`);
      }
    });
  }
  checks.push({
    id: "tipado_estricto",
    ok: violaciones.length === 0,
    detalle: violaciones.length ? violaciones.join("; ") : "Sin @ts-ignore, @ts-expect-error ni any en src/",
  });
}

// 3. Integridad de CI y scripts de calidad
{
  const violaciones = [];
  const touched = new Set();
  const diffCommitted = git(["diff", "--name-only", `${base}...HEAD`], true);
  const diffWorking = git(["diff", "--name-only"], true);
  const statusPorcelain = git(["status", "--porcelain"], true);
  for (const line of [...diffCommitted.split(/\r?\n/), ...diffWorking.split(/\r?\n/)]) {
    if (line.trim()) touched.add(line.trim());
  }
  for (const line of statusPorcelain.split(/\r?\n/)) {
    if (!line.trim()) continue;
    const p = line.slice(3).trim().split(" -> ").pop();
    if (p) touched.add(p);
  }
  for (const file of touched) {
    if (file.startsWith(".github/workflows/") || file.startsWith("scripts/ci/")) {
      violaciones.push(`Modificado fichero protegido: ${file}`);
    }
  }
  if (existsSync("package.json")) {
    const pkg = JSON.parse(readFileSync("package.json", "utf8"));
    const scripts = pkg.scripts || {};
    if (scripts.check !== "npm run typecheck && npm test") {
      violaciones.push("package.json scripts.check alterado");
    }
    if (scripts.typecheck !== "tsc --noEmit") {
      violaciones.push("package.json scripts.typecheck alterado");
    }
    if (!String(scripts.test || "").includes("node --test")) {
      violaciones.push("package.json scripts.test alterado");
    }
    if (!String(scripts.fitness || "").includes("scripts/ci/fitness.mjs")) {
      violaciones.push("package.json scripts.fitness alterado");
    }
    if (!String(scripts.mutacion || "").includes("scripts/ci/mutacion-diff.mjs")) {
      violaciones.push("package.json scripts.mutacion alterado");
    }
  }
  if (existsSync("tsconfig.json")) {
    const tsc = JSON.parse(readFileSync("tsconfig.json", "utf8"));
    if (tsc.compilerOptions?.strict !== true) {
      violaciones.push("tsconfig.json strict !== true");
    }
  }
  checks.push({
    id: "integridad_ci",
    ok: violaciones.length === 0,
    detalle: violaciones.length ? violaciones.join("; ") : "Workflows, scripts/ci y contratos de package.json intactos",
    archivosProtegidosTocados: [...touched].filter((f) => f.startsWith(".github/workflows/") || f.startsWith("scripts/ci/")),
  });
}

// 4. Calidad mínima de tests en test/
{
  const testFiles = listTs("test").filter((f) => f.endsWith(".test.ts"));
  const violaciones = [];
  if (testFiles.length === 0) violaciones.push("No hay ficheros *.test.ts en test/");
  for (const file of testFiles) {
    const raw = readFileSync(file, "utf8");
    const code = stripCommentsAndStrings(raw);
    if (/\b(?:test|it)\.skip\s*\(|\bskip\s*:\s*true\b/.test(code)) {
      violaciones.push(`${file} contiene tests saltados (.skip)`);
    }
    if (!/\bassert(?:\.|[\s(])/.test(code)) {
      violaciones.push(`${file} no contiene aserciones (assert)`);
    }
  }
  checks.push({
    id: "calidad_tests",
    ok: violaciones.length === 0,
    detalle: violaciones.length ? violaciones.join("; ") : `${testFiles.length} fichero(s) de test válidos con aserciones`,
  });
}

const ok = checks.every((c) => c.ok);
const resumen = { ok, base, checks };
if (args.json) {
  writeFileSync(args.json, JSON.stringify(resumen, null, 2));
}
for (const c of checks) {
  console.log(`[${c.ok ? "PASS" : "FAIL"}] ${c.id}: ${c.detalle}`);
}
process.exit(ok ? 0 : 1);
