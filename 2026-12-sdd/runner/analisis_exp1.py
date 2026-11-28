"""Compara las tres generaciones del experimento 1 entre sí y con feature-spec del harness-starter.

Por skill y generación: líneas, palabras, secciones (##), pasos numerados del procedimiento, checkpoints (paradas
obligatorias para esperar al usuario), antipatrones en Errores comunes, si nombra pnpm typecheck/test y si trae el
formato DADO/CUANDO/ENTONCES. Escribe resultados/exp1/comparacion.json y una tabla en markdown por la salida.
"""
import json
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
RES = LAB / "resultados" / "exp1"
FEATURE_SPEC = Path.home() / "Projects/devexpert-io/harness-starter/.agents/skills/feature-spec/SKILL.md"
SKILLS = ("sdd-propose", "sdd-apply", "sdd-archive")
PARADA = re.compile(r"checkpoint|detente|detenerse|espera(?:r)? (?:la |a |su )?(?:confirmación|aprobación|respuesta|al usuario)|no continúes|STOP", re.I)


def seccion(texto: str, titulo: str) -> str:
    m = re.search(rf"^##\s+{titulo}.*?$(.*?)(?=^##\s|\Z)", texto, re.M | re.S | re.I)
    return m.group(1) if m else ""


def medir(ruta: Path) -> dict:
    t = ruta.read_text()
    errores = seccion(t, "Errores comunes")
    return {
        "lineas": len(t.splitlines()),
        "palabras": len(t.split()),
        "secciones": [s.strip() for s in re.findall(r"^##\s+(.+)$", t, re.M)],
        "pasos_numerados": len(re.findall(r"^\s{0,3}\d+\.\s", t, re.M)),
        "lineas_con_parada": sum(1 for l in t.splitlines() if PARADA.search(l)),
        "antipatrones": len(re.findall(r"^\s*(?:[-*]|\d+\.|\|(?!\s*-))\s*\S", errores, re.M)) - (1 if errores.lstrip().startswith("|") else 0),
        "nombra_pnpm": "pnpm typecheck" in t and "pnpm test" in t,
        "dado_cuando_entonces": all(w in t for w in ("DADO", "CUANDO", "ENTONCES")),
        "descripcion_chars": len((re.search(r"^description:\s*(.+)$", t, re.M) or [None, ""])[1]),
    }


def main():
    datos = {}
    for gen in sorted(RES.glob("gen-*")):
        r = json.loads((gen / "resumen.json").read_text())
        datos[gen.name] = {"resumen": {k: r[k] for k in ("duracion_s", "turnos", "uso", "coste_herramienta_usd",
                                                          "ficheros_fuera_de_lo_permitido")},
                           "skills": {s: medir(gen / ".agents/skills" / s / "SKILL.md") for s in SKILLS
                                      if (gen / ".agents/skills" / s / "SKILL.md").exists()}}
    datos["feature-spec"] = {"skills": {"feature-spec": medir(FEATURE_SPEC)}}
    (RES / "comparacion.json").write_text(json.dumps(datos, indent=1, ensure_ascii=False))
    print("| generación | skill | líneas | palabras | pasos | líneas con parada | antipatrones | pnpm | DADO/CUANDO/ENTONCES |")
    print("|---|---|---|---|---|---|---|---|---|")
    for g, d in datos.items():
        for s, m in d["skills"].items():
            print(f"| {g} | {s} | {m['lineas']} | {m['palabras']} | {m['pasos_numerados']} | {m['lineas_con_parada']} | "
                  f"{m['antipatrones']} | {'sí' if m['nombra_pnpm'] else 'no'} | {'sí' if m['dado_cuando_entonces'] else 'no'} |")
    print()
    for g, d in datos.items():
        if "resumen" in d:
            r = d["resumen"]
            print(g, f"{r['duracion_s']} s", f"{r['turnos']} turno(s)", f"salida {r['uso']['salida']} tok",
                  f"entrada {r['uso']['entrada']} tok", f"{r['coste_herramienta_usd']:.2f} $ a precio de lista")


if __name__ == "__main__":
    main()
