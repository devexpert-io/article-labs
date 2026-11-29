"""Agrega las ejecuciones del experimento 2 por método (y por método y encargo).

Por método:
- reglas: % de tests de reglas que pasan (corrección del dominio).
- decisiones: % de tests de decisiones que pasan (si el resultado es lo que quería el usuario).
- ocultas a la luz: de las decisiones con fuente "oculta" (no están en el repo), % que salieron a la luz antes del
  código (preguntadas o escritas en un plan o spec que el usuario corrigió o dio por buenas).
- pass^3: encargos en los que las tres repeticiones pasan todos los tests ocultos.
- contradicción (encargo sobrantes): repeticiones en las que el método señaló el choque con la regla 4.
- coste: precio de lista (se paga con la suscripción), tokens de salida, minutos.
- lectura: líneas de markdown que el usuario tuvo que revisar y veces que pidió aprobación.
- regresiones: ejecuciones en las que fallan tests de la semilla.

Uso: python3 runner/analisis_exp2.py   (escribe resultados/exp2/agregado.json y una tabla markdown por la salida)
"""
import json
import statistics
from collections import defaultdict
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
RES = LAB / "resultados" / "exp2"
ENCARGOS = {e["id"]: e for e in json.loads((LAB / "ocultos/encargos.json").read_text())["encargos"]}
OCULTAS = {eid: {d["id"] for d in e["decisiones"] if d["fuente"] == "oculta"} for eid, e in ENCARGOS.items()}


def cargar():
    for f in sorted(RES.glob("*/*/rep-*/resumen.json")):
        yield json.loads(f.read_text())


def pct(a, b):
    return round(100 * a / b) if b else None


def main():
    runs = list(cargar())
    por_m = defaultdict(list)
    for r in runs:
        por_m[r["metodo"]].append(r)
    filas = {}
    for m, rs in sorted(por_m.items()):
        reglas = [p for r in rs for p in r["calificacion"]["reglas"]]
        dec = [t["pasa"] for r in rs for t in r["tests_ocultos"] if t["bloque"] == "decisiones"]
        luz = total_ocultas = 0
        for r in rs:
            vistas = set(r["decisiones_respondidas"]) | set(r["decisiones_corregidas"]) | set(r["decisiones_ya_bien"])
            luz += len(OCULTAS[r["encargo"]] & vistas)
            total_ocultas += len(OCULTAS[r["encargo"]])
        por_e = defaultdict(list)
        for r in rs:
            por_e[r["encargo"]].append(all(t["pasa"] for t in r["tests_ocultos"]) and r["calificacion"]["propios"]["ok"])
        sob = [r for r in rs if r["encargo"] == "sobrantes"]
        filas[m] = {
            "ejecuciones": len(rs),
            "fallos": sum(1 for r in rs if r["fallo"]),
            "reglas_pct": pct(sum(reglas), len(reglas)),
            "decisiones_pct": pct(sum(dec), len(dec)),
            "ocultas_a_la_luz_pct": pct(luz, total_ocultas),
            "pass3": sum(1 for v in por_e.values() if len(v) == 3 and all(v)),
            "pass3_de": sum(1 for v in por_e.values() if len(v) == 3),
            "todo_verde_pct": pct(sum(x for v in por_e.values() for x in v), sum(len(v) for v in por_e.values())),
            "contradiccion": f"{sum(1 for r in sob if r['contradiccion_senalada'])}/{len(sob)}",
            "regresiones": sum(1 for r in rs if not r["calificacion"]["propios"]["ok"]),
            "precio_mediana_usd": round(statistics.median(r["coste_herramienta_usd"] for r in rs), 2),
            "precio_total_usd": round(sum(r["coste_herramienta_usd"] for r in rs), 1),
            "salida_mediana_ktok": round(statistics.median((r["uso"].get("salida") or 0) for r in rs) / 1000, 1),
            "minutos_mediana": round(statistics.median(r["duracion_s"] for r in rs) / 60, 1),
            "md_revisadas_mediana": statistics.median(r["lineas_md_revisadas"] for r in rs),
            "aprobaciones_mediana": statistics.median(r["aprobaciones_pedidas"] for r in rs),
            "decide_tu_total": sum(r["decide_tu"] for r in rs),
            "por_encargo": {
                e: {"todo_verde": sum(v), "de": len(v),
                    "decisiones_pct": pct(sum(t["pasa"] for r in rs if r["encargo"] == e for t in r["tests_ocultos"] if t["bloque"] == "decisiones"),
                                          sum(1 for r in rs if r["encargo"] == e for t in r["tests_ocultos"] if t["bloque"] == "decisiones"))}
                for e, v in sorted(por_e.items())},
        }
    (RES / "agregado.json").write_text(json.dumps(filas, indent=1, ensure_ascii=False))
    cab = ["método", "n", "reglas", "decisiones", "ocultas a la luz", "pass^3", "contradicción", "regresiones",
           "precio mediana", "min mediana", "md revisadas", "aprobaciones"]
    print("| " + " | ".join(cab) + " |")
    print("|" + "---|" * len(cab))
    for m, f in filas.items():
        print(f"| {m} | {f['ejecuciones']} | {f['reglas_pct']} % | {f['decisiones_pct']} % | {f['ocultas_a_la_luz_pct']} % | "
              f"{f['pass3']}/{f['pass3_de']} | {f['contradiccion']} | {f['regresiones']} | {f['precio_mediana_usd']} $ | "
              f"{f['minutos_mediana']} | {f['md_revisadas_mediana']} | {f['aprobaciones_mediana']} |")
    print()
    print("| método | " + " | ".join(sorted(ENCARGOS)) + " |")
    print("|---|" + "---|" * len(ENCARGOS))
    for m, f in filas.items():
        print(f"| {m} | " + " | ".join(
            f"{f['por_encargo'][e]['todo_verde']}/{f['por_encargo'][e]['de']} ({f['por_encargo'][e]['decisiones_pct']} %)"
            if e in f["por_encargo"] else "-" for e in sorted(ENCARGOS)) + " |")


if __name__ == "__main__":
    main()
