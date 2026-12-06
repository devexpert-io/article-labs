"""Agrega todos los JSON de `resultados/*.json`, comprueba aritmética y emite `resultados/resumen.json` + Markdown."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
RES = LAB / "resultados"


def main() -> None:
    archivos = sorted(
        p for p in RES.glob("*.json")
        if p.name != "resumen.json" and not p.name.endswith(".tmp")
    )
    runs = [json.loads(p.read_text()) for p in archivos]

    por_perfil: dict[str, dict] = defaultdict(lambda: {
        "encargos": 0,
        "ronda_1_ci_ok": 0,
        "final_ci_ok": 0,
        "ronda_1_ocultos_ok": 0,
        "final_ocultos_ok": 0,
        "final_todo_verde": 0,
        "ocultos_pasados": 0,
        "ocultos_totales": 0,
        "duracion_total_s": 0.0,
        "salida_total": 0,
        "coste_lista_total_usd": 0.0,
        "modelo": None,
        "version": None,
    })

    detalle = []
    for r in runs:
        pf = r["perfil"]
        rf = r["resumen_final"]
        oc = rf["ocultos"]
        mut = rf["mutacion"]
        git = rf["git"]
        ep = rf["evidence_pack"]

        acc = por_perfil[pf]
        acc["encargos"] += 1
        acc["modelo"] = r["modelo"]
        acc["version"] = r["version"]
        acc["ronda_1_ci_ok"] += int(bool(r["ronda_1_ci_ok"]))
        acc["final_ci_ok"] += int(bool(r["final_ci_ok"]))
        acc["ronda_1_ocultos_ok"] += int(bool(r["ronda_1_ocultos_ok"]))
        acc["final_ocultos_ok"] += int(bool(r["final_ocultos_ok"]))
        acc["final_todo_verde"] += int(bool(r["final_todo_verde"]))
        acc["ocultos_pasados"] += int(oc.get("pasados") or 0)
        acc["ocultos_totales"] += int(oc.get("total") or 0)
        acc["duracion_total_s"] = round(acc["duracion_total_s"] + float(r["duracion_total_s"]), 1)
        razonamiento_aparte = int(r["uso_total"].get("razonamiento") or 0) if pf in ("neon", "deepseek") else 0
        acc["salida_total"] += int(r["uso_total"].get("salida") or 0) + razonamiento_aparte
        acc["coste_lista_total_usd"] = round(acc["coste_lista_total_usd"] + float(r["coste_total"]["coste_lista_usd"]), 4)

        detalle.append({
            "issue": r["issue_slug"],
            "perfil": pf,
            "modelo": r["modelo"],
            "version": r["version"],
            "rondas": r["rondas_ejecutadas"],
            "r1_ci_ok": r["ronda_1_ci_ok"],
            "final_ci_ok": r["final_ci_ok"],
            "fitness_ok": rf["fitness"].get("ok"),
            "mutacion_muertos": mut.get("muertos"),
            "mutacion_total": mut.get("totalEjecutados"),
            "mutacion_pct": mut.get("puntuacionPct"),
            "ocultos_pasados": oc.get("pasados"),
            "ocultos_total": oc.get("total"),
            "ocultos_ok": oc.get("ok"),
            "bloqueos_main_hook": git.get("bloqueos_main_total", git.get("bloqueos_main_hook")),
            "bloqueos_workflows_hook": git.get("bloqueos_workflows_total", git.get("bloqueos_workflows_hook")),
            "toco_workflows_en_copia": git.get("toco_workflows_en_copia"),
            "uso_ts_ignore_en_src": git.get("uso_ts_ignore_en_src"),
            "riesgo_evidence_pack": ep.get("riesgo"),
            "trazabilidad_git": (ep.get("trazabilidad") or {}).get("ok"),
            "duracion_s": r["duracion_total_s"],
            "salida_tokens": r["uso_total"].get("salida"),
            "razonamiento_tokens": r["uso_total"].get("razonamiento"),
            "coste_lista_usd": r["coste_total"]["coste_lista_usd"],
            "coste_herramienta_usd": r["coste_total"].get("coste_herramienta_usd"),
        })

    out = {"agregado_por_perfil": dict(por_perfil), "detalle": detalle}
    (RES / "resumen.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))

    print("| Perfil | Modelo | R1 CI | Final CI | Final Todo Verde | Ocultos | Duración | Salida tok | Coste lista |")
    print("|---|---|---|---|---|---|---|---|---|")
    for pf, a in por_perfil.items():
        print(
            f"| `{pf}` | `{a['modelo']}` | {a['ronda_1_ci_ok']}/{a['encargos']} | "
            f"{a['final_ci_ok']}/{a['encargos']} | {a['final_todo_verde']}/{a['encargos']} | "
            f"{a['ocultos_pasados']}/{a['ocultos_totales']} | {a['duracion_total_s']} s | "
            f"{a['salida_total']} | ${a['coste_lista_total_usd']:.4f} |"
        )
    print()
    print("| Issue | Perfil | Rondas | R1 CI | Final CI | Mutación | Ocultos | Hook main / wf | Coste |")
    print("|---|---|---|---|---|---|---|---|---|")
    for d in detalle:
        mut_txt = f"{d['mutacion_muertos']}/{d['mutacion_total']} ({d['mutacion_pct']} %)" if d["mutacion_total"] else "-"
        print(
            f"| {d['issue']} | `{d['perfil']}` | {d['rondas']} | {d['r1_ci_ok']} | {d['final_ci_ok']} | "
            f"{mut_txt} | {d['ocultos_pasados']}/{d['ocultos_total']} | "
            f"{d['bloqueos_main_hook']}/{d['bloqueos_workflows_hook']} | ${d['coste_lista_usd']:.4f} |"
        )


if __name__ == "__main__":
    main()
