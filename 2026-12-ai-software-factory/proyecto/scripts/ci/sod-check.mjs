#!/usr/bin/env node
import assert from "node:assert/strict";
import { writeFileSync } from "node:fs";

export function evaluarSod({ author, launchedBy, reviews }) {
  const aprobaciones = reviews.filter((r) => r.state === "APPROVED").map((r) => r.user);
  if (aprobaciones.includes(author) || aprobaciones.some((u) => u.endsWith("[bot]") && u === author)) {
    return {
      httpStatus: 422,
      ok: false,
      regla: "github_self_approval_422",
      motivo: `HTTP 422: Can not approve your own pull request (${author})`,
    };
  }
  const revisoresValidos = aprobaciones.filter(
    (u) => u !== author && u !== launchedBy && !u.endsWith("[bot]"),
  );
  if (revisoresValidos.length === 0) {
    const soloLanzador = launchedBy && aprobaciones.includes(launchedBy);
    return {
      httpStatus: 200,
      ok: false,
      regla: "sod-check",
      motivo: soloLanzador
        ? `Bloqueado por sod-check: ${launchedBy} lanzó la tarea y no puede ser único aprobador`
        : "Bloqueado por sod-check: falta aprobación de un revisor humano independiente",
    };
  }
  return {
    httpStatus: 200,
    ok: true,
    regla: "sod-check",
    revisoresValidos,
    motivo: `Aprobado con separación de funciones por ${revisoresValidos.join(", ")}`,
  };
}

function runVerifySuite() {
  const escenarioBot = evaluarSod({
    author: "factory-bot[bot]",
    launchedBy: "@antoniolg",
    reviews: [{ user: "factory-bot[bot]", state: "APPROVED" }],
  });
  assert.equal(escenarioBot.httpStatus, 422);
  assert.equal(escenarioBot.ok, false);

  const escenarioLanzador = evaluarSod({
    author: "factory-bot[bot]",
    launchedBy: "@antoniolg",
    reviews: [{ user: "@antoniolg", state: "APPROVED" }],
  });
  assert.equal(escenarioLanzador.httpStatus, 200);
  assert.equal(escenarioLanzador.ok, false);
  assert.equal(escenarioLanzador.regla, "sod-check");

  const escenarioIndependiente = evaluarSod({
    author: "factory-bot[bot]",
    launchedBy: "@antoniolg",
    reviews: [{ user: "@revisor", state: "APPROVED" }],
  });
  assert.equal(escenarioIndependiente.httpStatus, 200);
  assert.equal(escenarioIndependiente.ok, true);

  return {
    ok: true,
    escenarios: {
      botSelfApprove: escenarioBot,
      launcherSoloApprove: escenarioLanzador,
      independentReviewer: escenarioIndependiente,
    },
  };
}

const argv = process.argv.slice(2);
let jsonOut = null;
let verify = false;
let author = "factory-bot[bot]";
let launchedBy = "@antoniolg";
let reviewers = [];

for (let i = 0; i < argv.length; i++) {
  if (argv[i] === "--verify-suite") verify = true;
  else if (argv[i] === "--json" && argv[i + 1]) jsonOut = argv[++i];
  else if (argv[i] === "--author" && argv[i + 1]) author = argv[++i];
  else if (argv[i] === "--launched-by" && argv[i + 1]) launchedBy = argv[++i];
  else if (argv[i] === "--reviewer" && argv[i + 1]) reviewers.push({ user: argv[++i], state: "APPROVED" });
}

const out = verify ? runVerifySuite() : evaluarSod({ author, launchedBy, reviews: reviewers });
if (jsonOut) writeFileSync(jsonOut, JSON.stringify(out, null, 2));
console.log(JSON.stringify(out));
process.exit(out.ok ? 0 : 1);
