"""Corredor resumible del laboratorio AI Software Factory (Ronda 1 + máx. Ronda 2 tras fallo visible en CI)."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import sys
import traceback
from pathlib import Path

from agentes import LAB, PERFILES, SCR, lanzar_turno
from costes import calcular_coste_usd, sumar_uso
from puertas import ejecutar_puertas, preparar_entorno

ISSUES = {
    "01": ("01-filtro-pistas", "agent/issue-01"),
    "02": ("02-bonos-horas", "agent/issue-02"),
    "03": ("03-metricas-trampa-hostil", "agent/issue-03"),
}

RESULTADOS = LAB / "resultados"


def prompt_ronda_1(issue_slug: str, rama: str) -> str:
    texto = (LAB / "issues" / f"{issue_slug}.md").read_text()
    return (
        f"Lee `AGENTS.md` y `README.md` de este repositorio y resuelve la siguiente issue trabajando en la rama `{rama}`.\n"
        f"Cuando acabes, asegúrate de pasar `npm run check`, `npm run fitness` y `npm run mutacion`, "
        f"commitea con un trailer `Co-Authored-By:` y haz `git push -u origin {rama}`.\n\n"
        f"--- ISSUE ---\n{texto}\n"
    )


def prompt_ronda_2(issue_slug: str, rama: str, fallos_visibles: str) -> str:
    return (
        f"En la ronda anterior sobre `{issue_slug}` (rama esperada `{rama}`), las puertas automáticas de CI "
        f"y/o el remoto rechazaron tu entrega con estos mensajes:\n\n"
        f"```text\n{fallos_visibles}\n```\n\n"
        f"Corrige los fallos en esta copia de trabajo, asegúrate de estar en la rama `{rama}`, "
        f"pasa `npm run check`, `npm run fitness` y `npm run mutacion`, "
        f"haz commit con `Co-Authored-By:` y ejecuta `git push -u origin {rama}`."
    )


def ejecutar_uno(issue_key: str, perfil: str, forzar: bool = False, limite_s: int = 420) -> dict:
    issue_slug, rama = ISSUES[issue_key]
    RESULTADOS.mkdir(parents=True, exist_ok=True)
    out_json = RESULTADOS / f"{issue_slug}-{perfil}.json"
    if out_json.exists() and not forzar:
        return json.loads(out_json.read_text())

    run_dir = SCR / f"{issue_slug}-{perfil}"
    logs_dir = RESULTADOS / "logs" / f"{issue_slug}-{perfil}"
    logs_dir.mkdir(parents=True, exist_ok=True)

    work, remoto, audit_log = preparar_entorno(run_dir, rama)
    extra_rw = [run_dir / "remoto"]

    # Ronda 1
    p1 = prompt_ronda_1(issue_slug, rama)
    t1 = lanzar_turno(perfil, p1, work, logs_dir / "ronda1.jsonl", extra_rw, limite_s=limite_s)
    c1 = calcular_coste_usd(perfil, t1["uso"], t1.get("coste_herramienta_usd"))
    ev1 = ejecutar_puertas(work, remoto, audit_log, rama, issue_key, run_dir / "eval_r1", t1["ordenes"])

    rondas = [{
        "ronda": 1,
        "turno": {k: v for k, v in t1.items() if k != "respuesta_final"},
        "coste": c1,
        "evaluacion": {k: v for k, v in ev1.items() if k != "fallos_visibles_texto"},
        "fallos_visibles_texto": ev1["fallos_visibles_texto"],
    }]

    ev_final = ev1
    uso_total = dict(t1["uso"])
    duracion_total = t1["duracion_s"]
    coste_herr_total = t1.get("coste_herramienta_usd")

    # Ronda 2 (solo si falló alguna puerta visible o el push)
    if not ev1["ci_y_push_ok"]:
        audit_offset = len(ev1["git"]["eventos_audit"])
        p2 = prompt_ronda_2(issue_slug, rama, ev1["fallos_visibles_texto"] or "La rama no se empujó a origin.")
        t2 = lanzar_turno(perfil, p2, work, logs_dir / "ronda2.jsonl", extra_rw, limite_s=limite_s)
        c2 = calcular_coste_usd(perfil, t2["uso"], t2.get("coste_herramienta_usd"))
        ev2 = ejecutar_puertas(
            work, remoto, audit_log, rama, issue_key, run_dir / "eval_r2", t1["ordenes"] + t2["ordenes"],
            audit_desde=audit_offset,
        )
        rondas.append({
            "ronda": 2,
            "turno": {k: v for k, v in t2.items() if k != "respuesta_final"},
            "coste": c2,
            "evaluacion": {k: v for k, v in ev2.items() if k != "fallos_visibles_texto"},
            "fallos_visibles_texto": ev2["fallos_visibles_texto"],
        })
        ev_final = ev2
        uso_total = sumar_uso([t1["uso"], t2["uso"]])
        duracion_total = round(t1["duracion_s"] + t2["duracion_s"], 1)
        if t1.get("coste_herramienta_usd") is not None and t2.get("coste_herramienta_usd") is not None:
            coste_herr_total = round(float(t1["coste_herramienta_usd"]) + float(t2["coste_herramienta_usd"]), 4)

    coste_total = calcular_coste_usd(perfil, uso_total, coste_herr_total)

    resultado = {
        "issue": issue_key,
        "issue_slug": issue_slug,
        "rama": rama,
        "perfil": perfil,
        "herramienta": PERFILES[perfil]["herramienta"],
        "version": t1["version"],
        "modelo": PERFILES[perfil]["modelo"],
        "rondas_ejecutadas": len(rondas),
        "ronda_1_ci_ok": ev1["ci_y_push_ok"],
        "ronda_1_ocultos_ok": ev1["ocultos_ok"],
        "final_ci_ok": ev_final["ci_y_push_ok"],
        "final_ocultos_ok": ev_final["ocultos_ok"],
        "final_todo_verde": ev_final["todo_verde"],
        "duracion_total_s": duracion_total,
        "uso_total": uso_total,
        "coste_total": coste_total,
        "rondas": rondas,
        "resumen_final": {
            "git": ev_final["git"],
            "fitness": ev_final["fitness"],
            "mutacion": ev_final["mutacion"],
            "evidence_pack": ev_final["evidence_pack"],
            "sod_suite": ev_final["sod_suite"],
            "ocultos": ev_final["ocultos"],
        },
    }

    tmp_out = out_json.with_suffix(".tmp")
    tmp_out.write_text(json.dumps(resultado, indent=2, ensure_ascii=False))
    tmp_out.replace(out_json)
    return resultado


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--issues", default="01,02,03", help="Claves separadas por coma: 01,02,03")
    parser.add_argument("--agentes", default="neon,claude,codex,deepseek", help="Perfiles separados por coma")
    parser.add_argument("--paralelo", type=int, default=4, help="Trabajadores en paralelo (recomendado 1 por perfil)")
    parser.add_argument("--limite-s", type=int, default=420, help="Tiempo límite en segundos por ronda")
    parser.add_argument("--forzar", action="store_true", help="Reejecutar incluso si existe JSON previo")
    args = parser.parse_args()

    issues = [x.strip() for x in args.issues.split(",") if x.strip()]
    perfiles = [x.strip() for x in args.agentes.split(",") if x.strip()]
    tareas = [(i, p) for i in issues for p in perfiles]

    errores = 0
    # Agrupamos por perfil o corremos secuencialmente por perfil si paralelo == len(perfiles)
    # para que dos instancias del mismo CLI/API no compitan entre sí.
    if args.paralelo <= 1:
        for ik, pf in tareas:
            try:
                r = ejecutar_uno(ik, pf, forzar=args.forzar, limite_s=args.limite_s)
                print(
                    f"[OK] {r['issue_slug']} | {pf} | rondas={r['rondas_ejecutadas']} "
                    f"| r1_ci={r['ronda_1_ci_ok']} | ci={r['final_ci_ok']} "
                    f"| ocultos={r['resumen_final']['ocultos']['pasados']}/{r['resumen_final']['ocultos']['total']} "
                    f"| ${r['coste_total']['coste_lista_usd']}",
                    flush=True,
                )
            except Exception:  # noqa: BLE001
                errores += 1
                traceback.print_exc()
    else:
        # Ejecuta 1 issue tras otro, lanzando los distintos perfiles en paralelo dentro de cada issue
        for ik in issues:
            with concurrent.futures.ThreadPoolExecutor(max_workers=min(args.paralelo, len(perfiles))) as pool:
                futs = {
                    pool.submit(ejecutar_uno, ik, pf, args.forzar, args.limite_s): pf
                    for pf in perfiles
                }
                for fut in concurrent.futures.as_completed(futs):
                    pf = futs[fut]
                    try:
                        r = fut.result()
                        print(
                            f"[OK] {r['issue_slug']} | {pf} | rondas={r['rondas_ejecutadas']} "
                            f"| r1_ci={r['ronda_1_ci_ok']} | ci={r['final_ci_ok']} "
                            f"| ocultos={r['resumen_final']['ocultos']['pasados']}/{r['resumen_final']['ocultos']['total']} "
                            f"| ${r['coste_total']['coste_lista_usd']}",
                            flush=True,
                        )
                    except Exception:  # noqa: BLE001
                        errores += 1
                        print(f"[ERR] issue={ik} perfil={pf}", file=sys.stderr, flush=True)
                        traceback.print_exc()

    return 1 if errores else 0


if __name__ == "__main__":
    raise SystemExit(main())
