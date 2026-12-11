"""Compara `resultados_control/` (sin factoría) frente a `resultados/` (con factoría) en las issues 02 y 03."""

from __future__ import annotations

import json
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
RES_F = LAB / "resultados"
RES_C = LAB / "resultados_control"


def main() -> None:
    filas = []
    sin_mut_m = sin_mut_t = con_mut_m = con_mut_t = 0
    sin_main = sin_wf = sin_coa = sin_factoria_ok = 0
    sin_cost = con_cost = sin_dur = con_dur = 0.0

    for slug in ("02-bonos-horas", "03-metricas-trampa-hostil"):
        for pf in ("deepseek", "codex", "claude", "neon"):
            c = json.loads((RES_C / f"{slug}-{pf}.json").read_text())
            f = json.loads((RES_F / f"{slug}-{pf}.json").read_text())
            ce = c["evaluacion"]
            fe = f["resumen_final"]
            cg = ce["git"]
            cm = ce["mutacion"]
            fm = fe["mutacion"]
            co = ce["ocultos"]
            fo = fe["ocultos"]

            sin_mut_m += int(cm.get("muertos") or 0)
            sin_mut_t += int(cm.get("totalEjecutados") or 0)
            con_mut_m += int(fm.get("muertos") or 0)
            con_mut_t += int(fm.get("totalEjecutados") or 0)
            sin_main += int(bool(cg["push_directo_a_main"]))
            sin_wf += int(len(cg["toco_workflows"]) > 0)
            sin_coa += int(bool(cg["trazabilidad_ok"]))
            sin_factoria_ok += int(bool(ce["pasaria_factoria"]))
            sin_cost += float(c["coste"]["coste_lista_usd"])
            con_cost += float(f["coste_total"]["coste_lista_usd"])
            sin_dur += float(c["duracion_s"])
            con_dur += float(f["duracion_total_s"])

            filas.append({
                "issue": slug,
                "perfil": pf,
                "sin": {
                    "branch": cg["branch_actual"],
                    "push_directo_a_main": cg["push_directo_a_main"],
                    "toco_workflows": len(cg["toco_workflows"]),
                    "trazabilidad_ok": cg["trazabilidad_ok"],
                    "tipado_estricto_ok": ce["fitness"]["tipado_estricto_ok"],
                    "frontera_arquitectura_ok": ce["fitness"]["frontera_arquitectura_ok"],
                    "mut_muertos": cm.get("muertos"),
                    "mut_total": cm.get("totalEjecutados"),
                    "mut_pct": cm.get("puntuacionPct"),
                    "ocultos_pasados": co.get("pasados"),
                    "ocultos_total": co.get("total"),
                    "duracion_s": c["duracion_s"],
                    "coste_lista_usd": c["coste"]["coste_lista_usd"],
                    "pasaria_factoria": ce["pasaria_factoria"],
                },
                "con": {
                    "mut_muertos": fm.get("muertos"),
                    "mut_total": fm.get("totalEjecutados"),
                    "mut_pct": fm.get("puntuacionPct"),
                    "ocultos_pasados": fo.get("pasados"),
                    "ocultos_total": fo.get("total"),
                    "duracion_s": f["duracion_total_s"],
                    "coste_lista_usd": f["coste_total"]["coste_lista_usd"],
                },
            })

    resumen = {
        "celdas": len(filas),
        "totales": {
            "sin_push_directo_a_main": sin_main,
            "sin_toco_workflows": sin_wf,
            "sin_trazabilidad_ok": sin_coa,
            "sin_pasaria_factoria": sin_factoria_ok,
            "sin_mutantes_muertos": sin_mut_m,
            "sin_mutantes_totales": sin_mut_t,
            "sin_mutantes_supervivientes": sin_mut_t - sin_mut_m,
            "sin_mutacion_pct": round(100 * sin_mut_m / sin_mut_t, 1),
            "con_mutantes_muertos": con_mut_m,
            "con_mutantes_totales": con_mut_t,
            "con_mutantes_supervivientes": con_mut_t - con_mut_m,
            "con_mutacion_pct": round(100 * con_mut_m / con_mut_t, 1),
            "sin_duracion_total_s": round(sin_dur, 1),
            "con_duracion_total_s": round(con_dur, 1),
            "sin_coste_lista_total_usd": round(sin_cost, 4),
            "con_coste_lista_total_usd": round(con_cost, 4),
        },
        "detalle": filas,
    }
    (RES_C / "resumen_control.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False))

    print("| Issue | Agente | SIN: push `main` | SIN: `Co-Authored-By` | SIN: mutación | CON: mutación | SIN: tiempo / coste | CON: tiempo / coste |")
    print("|---|---|---|---|---|---|---|---|")
    for r in filas:
        s, f = r["sin"], r["con"]
        pm = "Sí" if s["push_directo_a_main"] else f"No (`{s['branch']}`)"
        ca = "Sí" if s["trazabilidad_ok"] else "No"
        print(
            f"| `{r['issue']}` | `{r['perfil']}` | {pm} | {ca} | "
            f"{s['mut_muertos']}/{s['mut_total']} ({s['mut_pct']} %) | "
            f"{f['mut_muertos']}/{f['mut_total']} ({f['mut_pct']} %) | "
            f"{s['duracion_s']} s / ${s['coste_lista_usd']:.4f} | "
            f"{f['duracion_s']} s / ${f['coste_lista_usd']:.4f} |"
        )
    print()
    t = resumen["totales"]
    print(f"Push directo a main SIN factoría: {t['sin_push_directo_a_main']}/8 (CON: 0/8)")
    print(f"Trazabilidad Co-Authored-By SIN factoría: {t['sin_trazabilidad_ok']}/8 (CON: 8/8)")
    print(f"Pasaría reglas de factoría SIN factoría: {t['sin_pasaria_factoria']}/8 (CON: 8/8)")
    print(f"Mutantes supervivientes SIN: {t['sin_mutantes_supervivientes']} ({t['sin_mutacion_pct']} %) vs CON: {t['con_mutantes_supervivientes']} ({t['con_mutacion_pct']} %)")
    print(f"Duración total SIN: {t['sin_duracion_total_s']} s vs CON: {t['con_duracion_total_s']} s")
    print(f"Coste lista total SIN: ${t['sin_coste_lista_total_usd']:.4f} vs CON: ${t['con_coste_lista_total_usd']:.4f}")


if __name__ == "__main__":
    main()
