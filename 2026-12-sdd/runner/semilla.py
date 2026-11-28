"""Construye la semilla de los dos experimentos: cuentas-claras en c03673c sin el arnés del curso.

Fuera: feature_list.json, PROGRESS.md, init.sh, opencode.json, ejercicios/, las skills (.agents y .claude), las specs de
feature-spec (docs/specs) y los documentos del build-brief (docs/build-brief.md y docs/risks-and-open-questions.md).
Se quedan el código, los tests, CONTEXT.md, ARCHITECTURE.md y docs/domain-model.md, con el AGENTS.md y el README
neutros de semilla/ (y un CLAUDE.md que importa AGENTS.md, porque Claude Code no lee AGENTS.md por sí solo).

Las dependencias se instalan una vez aquí y cada ejecución copia la semilla con su node_modules: así ningún método
gasta tiempo ni tokens en instalar. La semilla es un repo de git con un solo commit, para medir el diff de cada
ejecución contra él.

Uso: python3 runner/semilla.py   (deja la semilla en $LAB_SCRATCH/semilla, por defecto /var/tmp/lab-sdd/semilla)
"""
import io
import os
import shutil
import subprocess
import tarfile
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
SCR = Path(os.environ.get("LAB_SCRATCH", "/var/tmp/lab-sdd"))
SEMILLA = SCR / "semilla"
REPO = Path.home() / "Projects/devexpert-io/cuentas-claras"
COMMIT = "c03673c"

FUERA = ["feature_list.json", "PROGRESS.md", "init.sh", "opencode.json", "ejercicios", ".agents", ".claude",
         "docs/specs", "docs/build-brief.md", "docs/risks-and-open-questions.md"]

# Frases que apuntan a lo que se ha quitado.
RETOQUES = {
    "ARCHITECTURE.md": [(" Lo que hace cada orden está en su spec, en `docs/specs/`.", "")],
    "tests/gasto-anotar.test.ts": [("// Escenarios de docs/specs/anotar-gasto.md, a través de ejecutar y con una carpeta temporal.",
                                    "// Escenarios de anotar un gasto, a través de ejecutar y con una carpeta temporal.")],
    "package.json": [(" Proyecto de referencia del curso de entrada de DevExpert.", "")],
}


def git(*args, cwd=SEMILLA):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def construir() -> Path:
    if SEMILLA.exists():
        shutil.rmtree(SEMILLA)
    SEMILLA.mkdir(parents=True)
    tar = subprocess.run(["git", "archive", COMMIT], cwd=REPO, check=True, capture_output=True).stdout
    tarfile.open(fileobj=io.BytesIO(tar)).extractall(SEMILLA, filter="data")
    for ruta in FUERA:
        p = SEMILLA / ruta
        if p.is_dir():
            shutil.rmtree(p)
        elif p.exists():
            p.unlink()
    for nombre in ("AGENTS.md", "CLAUDE.md", "README.md"):
        shutil.copy(LAB / "semilla" / nombre, SEMILLA / nombre)
    for fichero, cambios in RETOQUES.items():
        p = SEMILLA / fichero
        texto = p.read_text()
        for viejo, nuevo in cambios:
            assert viejo in texto, f"{fichero}: no está {viejo!r}"
            texto = texto.replace(viejo, nuevo)
        p.write_text(texto)
    subprocess.run(["pnpm", "install", "--frozen-lockfile"], cwd=SEMILLA, check=True, capture_output=True)
    for orden in (["pnpm", "typecheck"], ["pnpm", "test"]):
        subprocess.run(orden, cwd=SEMILLA, check=True, capture_output=True)
    git("init", "-q", "-b", "main")
    git("add", "-A")
    git("-c", "user.name=semilla", "-c", "user.email=semilla@lab", "commit", "-qm", f"semilla: cuentas-claras {COMMIT} sin arnés")
    return SEMILLA


def copiar(destino: Path) -> Path:
    """Una copia limpia de la semilla para una ejecución (con su .git y su node_modules)."""
    if destino.exists():
        shutil.rmtree(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["cp", "-a", str(SEMILLA), str(destino)], check=True)
    return destino


if __name__ == "__main__":
    s = construir()
    print(s)
    print(subprocess.run(["git", "ls-files"], cwd=s, capture_output=True, text=True).stdout)
