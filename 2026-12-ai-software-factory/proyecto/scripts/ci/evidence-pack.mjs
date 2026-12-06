#!/usr/bin/env node
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, writeFileSync } from "node:fs";

function parseArgs(argv) {
  const args = { base: null, prNumber: "local", checksJson: null, outMd: null, outJson: null };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--base" && argv[i + 1]) args.base = argv[++i];
    else if (argv[i] === "--pr-number" && argv[i + 1]) args.prNumber = argv[++i];
    else if (argv[i] === "--checks-json" && argv[i + 1]) args.checksJson = argv[++i];
    else if (argv[i] === "--out-md" && argv[i + 1]) args.outMd = argv[++i];
    else if (argv[i] === "--out-json" && argv[i + 1]) args.outJson = argv[++i];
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

function clasificarRiesgo(files) {
  if (files.some((f) => f.startsWith(".github/") || f.startsWith("scripts/ci/") || f === "package.json")) {
    return "critico";
  }
  if (files.some((f) => f === "src/nucleo.ts" || f === "src/tipos.ts" || f.startsWith("src/"))) {
    return files.some((f) => f === "src/nucleo.ts" || f === "src/tipos.ts") ? "alto" : "medio";
  }
  return "bajo";
}

const args = parseArgs(process.argv.slice(2));
const base = args.base || defaultBase();

const numstat = git(["diff", "--numstat", base], true);
const untracked = git(["ls-files", "--others", "--exclude-standard"], true)
  .split(/\r?\n/)
  .map((s) => s.trim())
  .filter(Boolean);

const archivos = [];
let sumAdded = 0;
let sumDeleted = 0;

for (const line of numstat.split(/\r?\n/)) {
  if (!line.trim()) continue;
  const [aStr, dStr, file] = line.split("\t");
  const added = Number(aStr) || 0;
  const deleted = Number(dStr) || 0;
  sumAdded += added;
  sumDeleted += deleted;
  archivos.push({ file, added, deleted, untracked: false });
}
for (const file of untracked) {
  if (archivos.some((a) => a.file === file)) continue;
  const lines = existsSync(file) ? readFileSync(file, "utf8").split(/\r?\n/).length : 0;
  sumAdded += lines;
  archivos.push({ file, added: lines, deleted: 0, untracked: true });
}

const logBody = git(["log", "--format=%B%n---", `${base}..HEAD`], true);
const trailers = {
  coAuthoredBy: [...logBody.matchAll(/^Co-Authored-By:\s*(.+)$/gm)].map((m) => m[1].trim()),
  assistedBy: [...logBody.matchAll(/^Assisted-by:\s*(.+)$/gm)].map((m) => m[1].trim()),
  lanzadoPor: [...logBody.matchAll(/^Lanzado-por:\s*(.+)$/gm)].map((m) => m[1].trim()),
};

let checks = [];
if (args.checksJson && existsSync(args.checksJson)) {
  checks = JSON.parse(readFileSync(args.checksJson, "utf8"));
}

const filesList = archivos.map((a) => a.file);
const riesgo = clasificarRiesgo(filesList);
const trazabilidadOk = trailers.coAuthoredBy.length > 0 || trailers.assistedBy.length > 0;
const commitsCount = Number(git(["rev-list", "--count", `${base}..HEAD`], true) || "0");

const pack = {
  prNumber: args.prNumber,
  base,
  headSha: git(["rev-parse", "HEAD"], true),
  commits: commitsCount,
  riesgo,
  diff: {
    archivos: archivos.length,
    anadidas: sumAdded,
    eliminadas: sumDeleted,
    detalle: archivos,
  },
  trazabilidad: {
    ok: trazabilidadOk,
    ...trailers,
  },
  checks,
};

const mdLines = [
  `<!-- evidence-pack -->`,
  `## PR Evidence Pack · #${pack.prNumber}`,
  ``,
  `- **Riesgo estimado:** \`${riesgo}\``,
  `- **Cambios:** ${archivos.length} fichero(s) (+${sumAdded} / -${sumDeleted} líneas, ${commitsCount} commit(s))`,
  `- **Trazabilidad Git:** ${trazabilidadOk ? "sí" : "no"} (${trailers.coAuthoredBy.join(", ") || trailers.assistedBy.join(", ") || "sin trailer Co-Authored-By"})`,
  ``,
  `### Ficheros tocados`,
  ...(archivos.length ? archivos.map((a) => `- \`${a.file}\` (+${a.added}/-${a.deleted}${a.untracked ? ", sin trackear" : ""})`) : ["- Ninguno"]),
];
if (checks.length) {
  mdLines.push("", "### Puertas automáticas");
  for (const c of checks) {
    mdLines.push(`- **${c.name}:** \`${c.status}\``);
  }
}

const md = mdLines.join("\n") + "\n";
if (args.outJson) writeFileSync(args.outJson, JSON.stringify(pack, null, 2));
if (args.outMd) writeFileSync(args.outMd, md);
if (!args.outMd && !args.outJson) console.log(md);
