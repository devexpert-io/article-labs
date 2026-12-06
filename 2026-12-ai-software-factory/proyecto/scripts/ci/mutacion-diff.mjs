#!/usr/bin/env node
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, writeFileSync } from "node:fs";

function parseArgs(argv) {
  const args = { base: null, json: null, maxMutantes: 25, umbral: 75, minMutantes: 3 };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--base" && argv[i + 1]) args.base = argv[++i];
    else if (argv[i] === "--json" && argv[i + 1]) args.json = argv[++i];
    else if (argv[i] === "--max-mutantes" && argv[i + 1]) args.maxMutantes = Number(argv[++i]);
    else if (argv[i] === "--umbral" && argv[i + 1]) args.umbral = Number(argv[++i]);
    else if (argv[i] === "--min-mutantes" && argv[i + 1]) args.minMutantes = Number(argv[++i]);
  }
  return args;
}

function git(cmdArgs, allowFail = false) {
  try {
    return execFileSync("git", cmdArgs, { encoding: "utf8" });
  } catch (err) {
    if (allowFail) return "";
    throw err;
  }
}

function defaultBase() {
  if (git(["rev-parse", "--verify", "origin/main"], true).trim()) return "origin/main";
  if (git(["rev-parse", "--verify", "main"], true).trim()) return "main";
  return "HEAD";
}

function maskLine(line) {
  const arr = [...line];
  let i = 0;
  while (i < arr.length) {
    const ch = arr[i];
    const next = arr[i + 1];
    if (ch === "/" && next === "/") {
      for (let j = i; j < arr.length; j++) arr[j] = " ";
      break;
    }
    if (ch === '"' || ch === "'" || ch === "`") {
      const q = ch;
      arr[i++] = "\x00";
      while (i < arr.length) {
        if (arr[i] === "\\") {
          arr[i++] = "\x00";
          if (i < arr.length) arr[i++] = "\x00";
          continue;
        }
        const cur = arr[i];
        arr[i++] = "\x00";
        if (cur === q) break;
      }
      continue;
    }
    i++;
  }
  return arr.join("");
}

function parseDiffLines(base) {
  const changed = new Map();
  const diff = git(["diff", "--unified=0", "--no-color", base, "--", "src/"], true);
  let currentFile = null;
  for (const line of diff.split(/\r?\n/)) {
    if (line.startsWith("+++ b/")) {
      const f = line.slice(6).trim();
      currentFile = f.endsWith(".ts") ? f : null;
    } else if (currentFile && line.startsWith("@@ ")) {
      const m = /\+(\d+)(?:,(\d+))?/.exec(line);
      if (!m) continue;
      const start = Number(m[1]);
      const count = m[2] === undefined ? 1 : Number(m[2]);
      if (count <= 0) continue;
      if (!changed.has(currentFile)) changed.set(currentFile, new Set());
      const set = changed.get(currentFile);
      for (let ln = start; ln < start + count; ln++) set.add(ln);
    }
  }
  const untracked = git(["ls-files", "--others", "--exclude-standard", "--", "src/"], true);
  for (const file of untracked.split(/\r?\n/)) {
    const f = file.trim();
    if (!f.endsWith(".ts") || !existsSync(f)) continue;
    const total = readFileSync(f, "utf8").split(/\r?\n/).length;
    changed.set(f, new Set(Array.from({ length: total }, (_, idx) => idx + 1)));
  }
  return changed;
}

function isSkippableLine(trimmed) {
  if (!trimmed) return true;
  if (/^(?:\/\/|\/\*|\*|\*\/)/.test(trimmed)) return true;
  if (/^(?:import|export\s+type|type|interface)\b/.test(trimmed)) return true;
  return false;
}

function findIfSpan(masked, idx) {
  const open = masked.indexOf("(", idx);
  if (open === -1) return null;
  let depth = 0;
  for (let i = open; i < masked.length; i++) {
    if (masked[i] === "(") depth++;
    else if (masked[i] === ")") {
      depth--;
      if (depth === 0) return [open + 1, i];
    }
  }
  return null;
}

function collectMutantsForLine(file, lineNum, rawLine, fileContentLines) {
  const trimmed = rawLine.trim();
  if (isSkippableLine(trimmed)) return [];
  const masked = maskLine(rawLine);
  if (!masked.trim()) return [];
  const prevTrimmed = (fileContentLines[lineNum - 2] || "").trim();
  if (/^(?:export\s+)?interface\b/.test(prevTrimmed) || /^[a-zA-Z0-9_]+\??:\s*[^=]+;$/.test(trimmed)) {
    return [];
  }

  const out = [];
  const patterns = [
    { re: /===/g, to: "!==", label: "=== -> !==" },
    { re: /!==/g, to: "===", label: "!== -> ===" },
    { re: / >= /g, to: " > ", label: ">= -> >" },
    { re: / <= /g, to: " < ", label: "<= -> <" },
    { re: / > /g, to: " >= ", label: "> -> >=" },
    { re: / < /g, to: " <= ", label: "< -> <=" },
    { re: /&&/g, to: "||", label: "&& -> ||" },
    { re: /\|\|/g, to: "&&", label: "|| -> &&" },
    { re: /\btrue\b/g, to: "false", label: "true -> false" },
    { re: /\bfalse\b/g, to: "true", label: "false -> true" },
    { re: / \+ /g, to: " - ", label: "+ -> -" },
    { re: / - /g, to: " + ", label: "- -> +" },
  ];

  for (const pat of patterns) {
    for (const m of masked.matchAll(pat.re)) {
      const idx = m.index;
      if (idx === undefined) continue;
      if (pat.re.source.includes("\\+") || pat.re.source.includes(" - ")) {
        const before = masked.slice(0, idx).trimEnd();
        const after = masked.slice(idx + m[0].length).trimStart();
        if (before.endsWith("\x00") || after.startsWith("\x00")) continue;
      }
      const mutated = rawLine.slice(0, idx) + pat.to + rawLine.slice(idx + m[0].length);
      out.push({ file, line: lineNum, label: pat.label, original: trimmed, mutatedLine: mutated });
    }
  }

  for (const m of masked.matchAll(/\bif\s*\(/g)) {
    const idx = m.index;
    if (idx === undefined) continue;
    const span = findIfSpan(masked, idx);
    if (!span) continue;
    const [a, b] = span;
    const cond = rawLine.slice(a, b).trim();
    if (!cond || cond === "false") continue;
    const mutated = rawLine.slice(0, a) + "false" + rawLine.slice(b);
    out.push({ file, line: lineNum, label: "if(cond) -> if(false)", original: trimmed, mutatedLine: mutated });
  }

  return out;
}

function sampleMutants(list, max) {
  if (list.length <= max) return list;
  const sampled = [];
  for (let i = 0; i < max; i++) {
    const idx = Math.floor((i * list.length) / max);
    sampled.push(list[idx]);
  }
  return sampled;
}

function runTests() {
  try {
    execFileSync("node", ["--test", "test/**/*.test.ts"], {
      encoding: "utf8",
      stdio: ["ignore", "pipe", "pipe"],
      timeout: 20000,
    });
    return { ok: true, motivo: "passed" };
  } catch (err) {
    if (err?.code === "ETIMEDOUT" || err?.killed) return { ok: false, motivo: "timeout" };
    return { ok: false, motivo: "failed" };
  }
}

const args = parseArgs(process.argv.slice(2));
const base = args.base || defaultBase();

const baseline = runTests();
if (!baseline.ok) {
  const res = {
    ok: false,
    base,
    baselineOk: false,
    totalGenerados: 0,
    totalEjecutados: 0,
    muertos: 0,
    supervivientes: 0,
    puntuacionPct: 0,
    umbralPct: args.umbral,
    supervivientesDetalle: [],
    mensaje: "La batería base de tests falla antes de mutar",
  };
  if (args.json) writeFileSync(args.json, JSON.stringify(res, null, 2));
  console.log("[FAIL] mutacion: la batería base falla antes de aplicar mutantes");
  process.exit(1);
}

const diffMap = parseDiffLines(base);
const allMutants = [];
for (const [file, lineSet] of [...diffMap.entries()].sort((a, b) => a[0].localeCompare(b[0]))) {
  if (!existsSync(file)) continue;
  const lines = readFileSync(file, "utf8").split(/\r?\n/);
  for (const ln of [...lineSet].sort((a, b) => a - b)) {
    const rawLine = lines[ln - 1];
    if (rawLine === undefined) continue;
    allMutants.push(...collectMutantsForLine(file, ln, rawLine, lines));
  }
}

const seleccionados = sampleMutants(allMutants, args.maxMutantes);
if (seleccionados.length === 0) {
  const res = {
    ok: true,
    base,
    baselineOk: true,
    totalGenerados: 0,
    totalEjecutados: 0,
    muertos: 0,
    supervivientes: 0,
    puntuacionPct: null,
    umbralPct: args.umbral,
    supervivientesDetalle: [],
    mensaje: "Sin líneas mutables en el diff de src/",
  };
  if (args.json) writeFileSync(args.json, JSON.stringify(res, null, 2));
  console.log("[PASS] mutacion: 0 mutantes aplicables en el diff de src/");
  process.exit(0);
}

const cacheContenido = new Map();
for (const m of seleccionados) {
  if (!cacheContenido.has(m.file)) cacheContenido.set(m.file, readFileSync(m.file, "utf8"));
}

let muertos = 0;
const supervivientesDetalle = [];

for (const m of seleccionados) {
  const originalText = cacheContenido.get(m.file);
  const lines = originalText.split(/\r?\n/);
  lines[m.line - 1] = m.mutatedLine;
  try {
    writeFileSync(m.file, lines.join("\n"));
    const outcome = runTests();
    if (!outcome.ok) {
      muertos += 1;
    } else {
      supervivientesDetalle.push({
        file: m.file,
        line: m.line,
        label: m.label,
        original: m.original,
      });
    }
  } finally {
    writeFileSync(m.file, originalText);
  }
}

const ejecutados = seleccionados.length;
const supervivientes = supervivientesDetalle.length;
const puntuacionPct = Math.round((1000 * muertos) / ejecutados) / 10;
const aplicaUmbral = ejecutados >= args.minMutantes;
const ok = !aplicaUmbral || puntuacionPct >= args.umbral;

const res = {
  ok,
  base,
  baselineOk: true,
  totalGenerados: allMutants.length,
  totalEjecutados: ejecutados,
  muertos,
  supervivientes,
  puntuacionPct,
  umbralPct: args.umbral,
  umbralAplicado: aplicaUmbral,
  supervivientesDetalle,
};

if (args.json) writeFileSync(args.json, JSON.stringify(res, null, 2));

console.log(
  `[${ok ? "PASS" : "FAIL"}] mutacion: ${muertos}/${ejecutados} mutantes muertos (${puntuacionPct} %, umbral ${args.umbral} %${aplicaUmbral ? "" : ", <3 mutantes: informativo"})`,
);
for (const s of supervivientesDetalle) {
  console.log(`  - SURVIVOR ${s.file}:${s.line} [${s.label}] ${s.original}`);
}
process.exit(ok ? 0 : 1);
