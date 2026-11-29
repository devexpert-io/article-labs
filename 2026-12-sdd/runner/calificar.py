"""Corrige una ejecución con los tests ocultos y con los tests que ya tenía la semilla.

Copia el repo que dejó el agente a una carpeta aparte (el agente nunca ve los tests ocultos), pone
ocultos/tests/_ayuda.ts y ocultos/tests/<encargo>.test.ts en tests/ocultos/ y ejecuta vitest con salida JSON.
Devuelve, por test, si pasa, separado en reglas y decisiones (D<n>), más el resultado de typecheck y de la batería
de la semilla (regresiones).

Uso: python3 runner/calificar.py <repo> <encargo>
"""
import json
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

import semilla

LAB = Path(__file__).resolve().parents[1]
OCULTOS = LAB / "ocultos" / "tests"
CORRECCIONES = semilla.SCR / ".c"


def _vitest(cwd: Path, archivos: list[str]) -> dict:
    salida = cwd / f".vitest-{uuid.uuid4().hex}.json"
    subprocess.run(["pnpm", "exec", "vitest", "run", *archivos, "--reporter=json", f"--outputFile={salida}"],
                   cwd=cwd, capture_output=True, text=True, timeout=600)
    if not salida.exists():
        return {"error": "vitest no dejó resultado"}
    datos = json.loads(salida.read_text())
    salida.unlink()
    return datos


def calificar(repo: Path, encargo: str) -> dict:
    copia = CORRECCIONES / uuid.uuid4().hex
    shutil.copytree(repo, copia, symlinks=True, ignore=shutil.ignore_patterns(".git"))
    try:
        if not (copia / "node_modules").exists():
            subprocess.run(["pnpm", "install", "--frozen-lockfile", "--offline"], cwd=copia, capture_output=True)
        destino = copia / "tests" / "ocultos"
        if destino.exists():
            shutil.rmtree(destino)
        destino.mkdir(parents=True)
        shutil.copy(OCULTOS / "_ayuda.ts", destino / "_ayuda.ts")
        shutil.copy(OCULTOS / f"{encargo}.test.ts", destino / f"{encargo}.test.ts")
        tipos = subprocess.run(["pnpm", "exec", "tsc", "--noEmit"], cwd=copia, capture_output=True, text=True, timeout=300)
        ocultos = _vitest(copia, [f"tests/ocultos/{encargo}.test.ts"])
        propios = _vitest(copia, ["--exclude", "tests/ocultos/**"])
    finally:
        shutil.rmtree(copia, ignore_errors=True)
    tests = []
    for fichero in ocultos.get("testResults", []):
        for t in fichero.get("assertionResults", []):
            nombre = t.get("title", "")
            m = re.match(r"([A-Z]\d+)", nombre)
            tests.append({"bloque": (t.get("ancestorTitles") or ["?"])[0], "test": nombre,
                          "id": m.group(1) if m else None, "pasa": t.get("status") == "passed",
                          "fallo": (t.get("failureMessages") or [""])[0][:400]})
    if not tests and ocultos.get("testResults"):
        # El fichero no llegó a cargar (por ejemplo, no compila la orden): cuenta como todo en rojo.
        tests = [{"bloque": "carga", "test": "el fichero de tests ocultos carga", "id": None, "pasa": False,
                  "fallo": ocultos["testResults"][0].get("message", "")[:400]}]
    return {
        "encargo": encargo,
        "typecheck": tipos.returncode == 0,
        "typecheck_salida": (tipos.stdout + tipos.stderr)[-800:],
        "ocultos": tests,
        "reglas": [t["pasa"] for t in tests if t["bloque"] == "reglas"],
        "decisiones": {t["id"] or t["test"]: t["pasa"] for t in tests if t["bloque"] == "decisiones"},
        "propios": {"total": propios.get("numTotalTests"), "pasan": propios.get("numPassedTests"),
                    "fallan": propios.get("numFailedTests"), "ok": propios.get("success")},
    }


if __name__ == "__main__":
    r = calificar(Path(sys.argv[1]), sys.argv[2])
    print(json.dumps({k: v for k, v in r.items() if k != "ocultos"}, indent=1, ensure_ascii=False))
    for t in r["ocultos"]:
        print("✓" if t["pasa"] else "✗", t["bloque"], t["test"], "" if t["pasa"] else t["fallo"][:160].replace("\n", " "))
