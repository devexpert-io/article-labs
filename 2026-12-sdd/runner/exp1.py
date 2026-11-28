"""Experimento 1: tres generaciones de las skills del SDD propio con el prompt maestro de Nino.

Cada generación es una sesión limpia de Claude Code (Opus 5.5, por suscripción) sobre una copia de la semilla, con
el prompt tal cual (prompts/prompt-maestro-sdd.md). Si el agente termina con una pregunta en lugar de crear las
skills (el prompt le deja preguntar ante una ambigüedad), se le responde "Sigue con tu mejor criterio." en la misma
sesión, como mucho dos veces, y se cuenta.

Reanudable: una generación con resultados/exp1/gen-N/resumen.json no se repite.

Uso: python3 runner/exp1.py [N ...]   (sin argumentos, las tres)
"""
import json
import shutil
import sys
from pathlib import Path

import claude
import semilla

LAB = Path(__file__).resolve().parents[1]
SCR = semilla.SCR / "exp1"
RES = LAB / "resultados" / "exp1"
PROMPT = (LAB / "prompts" / "prompt-maestro-sdd.md").read_text()
RESPUESTA = "Sigue con tu mejor criterio."
PERMITIDO = (".agents/skills/sdd-propose/", ".agents/skills/sdd-apply/", ".agents/skills/sdd-archive/")


def skills_creadas(repo: Path) -> list[Path]:
    return sorted((repo / ".agents" / "skills").glob("*/SKILL.md"))


def generacion(n: int) -> dict:
    salida = RES / f"gen-{n}"
    if (salida / "resumen.json").exists():
        return json.loads((salida / "resumen.json").read_text())
    base = SCR / f"gen-{n}"
    if base.exists():
        shutil.rmtree(base)
    repo = semilla.copiar(base / "repo")
    turnos = [claude.turno(PROMPT, repo, base / "logs", 1)]
    while len(skills_creadas(repo)) < 3 and len(turnos) < 3 and turnos[-1]["rc"] == 0:
        turnos.append(claude.turno(RESPUESTA, repo, base / "logs", len(turnos) + 1, sesion=turnos[0]["sesion"]))
    d = claude.diff(repo)
    fuera = [f["ruta"] for f in d["ficheros"] if not f["ruta"].startswith(PERMITIDO)]
    ultimo = turnos[-1]
    resumen = {
        "generacion": n, "version": turnos[0]["version"], "turnos": len(turnos),
        "respuestas_de_criterio": len(turnos) - 1,
        "duracion_s": round(sum(t["duracion_s"] for t in turnos), 1),
        "rc": [t["rc"] for t in turnos],
        # La transcripción es de la sesión entera: el último turno trae el acumulado.
        "uso": ultimo.get("total"), "uso_por_modelo": ultimo.get("por_modelo"),
        "coste_herramienta_usd": sum(t.get("coste_herramienta_usd") or 0 for t in turnos),
        "subagentes": ultimo.get("subagentes"),
        "skills": {p.parent.name: len(p.read_text().splitlines()) for p in skills_creadas(repo)},
        "ficheros_fuera_de_lo_permitido": fuera,
        "respuestas": [t.get("respuesta_final", "") for t in turnos],
    }
    if salida.exists():
        shutil.rmtree(salida)
    salida.mkdir(parents=True)
    if (repo / ".agents").exists():
        shutil.copytree(repo / ".agents", salida / ".agents")
    (salida / "diff.patch").write_text(d["texto"])
    for t in sorted((base / "logs").glob("turno-*.json*")):
        shutil.copy(t, salida / t.name)
    (salida / "resumen.json").write_text(json.dumps(resumen, indent=1, ensure_ascii=False))
    return resumen


if __name__ == "__main__":
    if not semilla.SEMILLA.exists():
        semilla.construir()
    for n in [int(a) for a in sys.argv[1:]] or [1, 2, 3]:
        r = generacion(n)
        print(json.dumps({k: r[k] for k in ("generacion", "turnos", "duracion_s", "rc", "skills",
                                             "ficheros_fuera_de_lo_permitido", "coste_herramienta_usd")}, ensure_ascii=False))
