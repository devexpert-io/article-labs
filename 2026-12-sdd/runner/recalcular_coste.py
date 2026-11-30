"""Recalcula coste_herramienta_usd en los resumen.json ya escritos (corregido el 30-nov-2026).

Claude Code devuelve en cada turno el total_cost_usd acumulado de la sesión (también con --resume), y exp2.py lo
sumaba turno a turno, así que contaba varias veces lo mismo en los métodos con muchos turnos por sesión. Ahora
cuenta el último turno de cada sesión. Guarda el valor antiguo en coste_herramienta_usd_sumado_por_turno.

Uso: python3 runner/recalcular_coste.py resultados/exp2 resultados/exp2-encadenado
"""
import json
import sys
from pathlib import Path

for raiz in sys.argv[1:]:
    n = 0
    for r in sorted(Path(raiz).rglob("resumen.json")):
        d = r.parent
        turnos = []
        for i in range(1, 80):
            t = d / f"turno-{i}.json"
            if t.exists():
                turnos.append(json.loads(t.read_text()))
        if not turnos:
            continue
        por_sesion = {}
        for t in turnos:
            por_sesion[t.get("sesion")] = t
        nuevo = round(sum(t.get("coste_herramienta_usd") or 0 for t in por_sesion.values()), 4)
        res = json.loads(r.read_text())
        res.setdefault("coste_herramienta_usd_sumado_por_turno", res["coste_herramienta_usd"])
        res["coste_herramienta_usd"] = nuevo
        r.write_text(json.dumps(res, indent=1, ensure_ascii=False))
        n += 1
    print(raiz, n, "resúmenes")
