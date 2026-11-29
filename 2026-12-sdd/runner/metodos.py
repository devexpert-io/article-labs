"""Los 11 métodos del experimento 2: cómo se prepara el repo y qué pasos se le dan al agente.

Cada método tiene:
- una preparación única (instalar la herramienta en una copia de la semilla, como haría el usuario una vez por
  proyecto), que se guarda en $LAB_SCRATCH/preparadas/<id> con un commit,
- una preparación por encargo (por ejemplo, la entrada de feature_list.json que necesita feature-spec), también con
  commit, para que el diff de la ejecución sea solo el trabajo del método,
- una lista de pasos: el texto que se le da al agente, si va en una sesión nueva y con qué modo de permisos.

Entre paso y paso, y dentro de cada paso, contesta el usuario simulado hasta que el agente no espera nada más.
Las versiones de las herramientas están en HERRAMIENTAS y en el README.
"""
import json
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import semilla

LAB = Path(__file__).resolve().parents[1]
H = Path("/var/tmp/lab-sdd-herramientas")
PREPARADAS = semilla.SCR / "preparadas"
HARNESS = Path.home() / "Projects/devexpert-io/harness-starter/.agents/skills"

HERRAMIENTAS = {
    "pocock": "mattpocock/skills v1.3.2 (plugin desde el tag)",
    "harness-starter": "e578779",
    "openspec": "@fission-ai/openspec 2.2.0",
    "gentle-ai": "5.1.0 (engram 3.7.2)",
    "compound": "compound-engineering v3.39.0 (plugin desde el tag)",
}

# Id de la feature para los métodos con feature_list.json.
FEATURE = {"saldos": "ver-saldos", "reparto": "reparto-desigual", "liquidar": "liquidar", "sobrantes": "sobrantes-al-pagador"}
TITULO = {"saldos": "Ver el saldo de cada miembro", "reparto": "Repartir un gasto por partes o porcentajes",
          "liquidar": "Liquidar con la lista más corta de pagos", "sobrantes": "Céntimos sobrantes al pagador"}


@dataclass
class Paso:
    prompt: str
    nueva_sesion: bool = False
    permiso: str = "bypassPermissions"      # el del primer turno del paso
    permiso_despues: str = "bypassPermissions"  # el de las respuestas del usuario dentro del paso
    fase: str = "todo"                      # todo, definir, implementar o cerrar (lo que sabe el usuario simulado)
    reiniciar_repo: bool = False            # Development-Driven Specs: la ronda 2 parte de la semilla + SPEC.md
    medir: bool = True


@dataclass
class Metodo:
    id: str
    nombre: str
    pasos: callable
    preparar_una_vez: callable = None
    preparar_encargo: callable = None
    argumentos: list = field(default_factory=list)
    entorno: callable = None                # aux -> dict
    mcp: callable = None                    # repo -> dict
    ruta: list = field(default_factory=list)
    subagentes: bool = True


def git(repo: Path, *args):
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def commit(repo: Path, mensaje: str):
    git(repo, "add", "-A")
    subprocess.run(["git", "-c", "user.name=lab", "-c", "user.email=lab@lab", "commit", "-qm", mensaje, "--allow-empty"],
                   cwd=repo, check=True, capture_output=True)


def skills(repo: Path, origen: Path, nombres: list[str]):
    """Copia skills a .agents/skills y las enlaza desde .claude/skills, como el harness-starter."""
    for n in nombres:
        destino = repo / ".agents/skills" / n
        if destino.exists():
            shutil.rmtree(destino)
        shutil.copytree(origen / n, destino, symlinks=True)
        enlace = repo / ".claude/skills" / n
        enlace.parent.mkdir(parents=True, exist_ok=True)
        if enlace.is_symlink() or enlace.exists():
            enlace.unlink()
        enlace.symlink_to(Path("../../.agents/skills") / n)


def feature_list(repo: Path, encargo: dict):
    """La entrada de feature_list.json que necesitan feature-spec y build-brief: el encargo tal cual, nada más."""
    fid = FEATURE[encargo["id"]]
    (repo / "feature_list.json").write_text(json.dumps({"features": [{
        "id": fid, "title": TITULO[encargo["id"]], "status": "not_started", "depends_on": [],
        "user_visible_behavior": encargo["encargo"],
        "verification": ["pnpm typecheck", "pnpm test"],
    }]}, indent=2, ensure_ascii=False) + "\n")


# ------------------------------------------------------------------ preparaciones únicas

def preparar_openspec(repo: Path, aux: Path):
    env = {"HOME": str(aux), "XDG_CONFIG_HOME": str(aux / ".config"), "PATH": f"{H}/openspec/node_modules/.bin:/usr/bin:/bin"}
    subprocess.run([f"{H}/openspec/node_modules/.bin/openspec", "init", "--tools", "claude", "--scope", "project",
                    "--no-animation", "--no-copilot-cloud", "."], cwd=repo, env=env, check=True, capture_output=True)


def preparar_gentle(repo: Path, aux: Path):
    import os
    env = {**os.environ, "HOME": str(aux / "home"), "GENTLE_AI_HOME": str(aux / "home/.gentle-ai")}
    (aux / "home").mkdir(parents=True, exist_ok=True)
    subprocess.run([f"{H}/gentle-ai/bin/gentle-ai", "install", "--agent", "claude-code", "--scope", "workspace"],
                   cwd=repo, env=env, check=True, capture_output=True, timeout=900)
    # Los binarios que instala (engram, gga) se guardan con las herramientas del laboratorio para los hooks y el MCP.
    (H / "gentle-ai/bin-extra").mkdir(exist_ok=True)
    for b in ("engram", "gga"):
        origen = aux / "home/.local/bin" / b
        if origen.exists():
            shutil.copy(origen, H / "gentle-ai/bin-extra" / b)


def preparar_pocock(repo: Path, aux: Path):
    """/setup-matt-pocock-skills una vez, aceptando lo que recomienda (no hay remoto: issues en markdown local)."""
    import claude
    t = claude.turno("/setup-matt-pocock-skills", repo, aux / "logs", 1, argumentos=["--plugin-dir", str(H / "pocock")])
    for n in range(2, 6):
        if (repo / "docs/agents/issue-tracker.md").exists() and n > 2:
            break
        t = claude.turno("Lo que recomiendes. Adelante.", repo, aux / "logs", n, sesion=t["sesion"],
                         argumentos=["--plugin-dir", str(H / "pocock")])


def preparar_skills(nombres: list[str], origen: Path):
    return lambda repo, aux: skills(repo, origen, nombres)


# ------------------------------------------------------------------ los métodos

def _e(encargo):
    return encargo["encargo"]


METODOS = {m.id: m for m in [
    Metodo("01-directo", "Prompt directo", lambda e: [Paso(_e(e))]),
    Metodo("02-plan", "Plan mode", lambda e: [Paso(_e(e), permiso="plan", permiso_despues="bypassPermissions")]),
    Metodo("03-grilling", "Grilling + spec (Pocock)", lambda e: [
        Paso(f"/grill-with-docs {_e(e)}", fase="definir"),
        Paso("/to-spec", fase="definir"),
        Paso("/to-tickets", fase="definir"),
        Paso("/implement-spec", fase="implementar"),
    ], preparar_una_vez=preparar_pocock, argumentos=["--plugin-dir", str(H / "pocock")]),
    Metodo("04-feature-spec", "feature-spec sola", lambda e: [
        Paso(f"Usa la skill feature-spec para escribir la spec de la feature {FEATURE[e['id']]} de feature_list.json.", fase="definir"),
        Paso(f"Implementa la feature {FEATURE[e['id']]} siguiendo su spec en docs/specs/{FEATURE[e['id']]}.md.", nueva_sesion=True, fase="implementar"),
    ], preparar_una_vez=preparar_skills(["feature-spec"], HARNESS), preparar_encargo=feature_list),
    Metodo("05-openspec", "OpenSpec", lambda e: [
        Paso(f"/openspec-propose {_e(e)}", fase="definir"),
        Paso("/openspec-apply-change", fase="implementar"),
        Paso("/openspec-archive-change", fase="cerrar"),
    ], preparar_una_vez=preparar_openspec, ruta=[f"{H}/openspec/node_modules/.bin"]),
    Metodo("06-odd", "ODD (Gentle-AI)", lambda e: [Paso(_e(e))],
           preparar_una_vez=preparar_gentle,
           ruta=[f"{H}/gentle-ai/bin", f"{H}/gentle-ai/bin-extra"],
           entorno=lambda aux: {"GENTLE_AI_HOME": str(aux / "gentle-ai"), "ENGRAM_DATA_DIR": str(aux / "engram")},
           mcp=lambda repo: {
               **json.loads((repo / ".mcp.json").read_text()).get("mcpServers", {}),
               "engram": json.loads((repo / ".claude/mcp/engram.json").read_text()),
           }),
    Metodo("07-compound", "Compound engineering", lambda e: [
        Paso(f"/ce-brainstorm {_e(e)}", fase="definir"),
        Paso("/ce-plan", fase="definir"),
        Paso("/ce-work", fase="implementar"),
        Paso("/ce-compound", fase="cerrar"),
    ], argumentos=["--plugin-dir", str(H / "compound")]),
    Metodo("08-goal", "/goal", lambda e: [Paso(
        f"/goal {_e(e)} Está terminado cuando la orden hace lo que pide el encargo, tiene sus tests y pasan "
        "`pnpm typecheck` y `pnpm test`.")]),
    Metodo("09-dds", "Development-Driven Specs", lambda e: [
        Paso(_e(e)),
        Paso("Ahora destila en SPEC.md, en la raíz, todo lo que hace falta para reconstruir esta feature desde cero: "
             "comportamiento, decisiones que hemos tomado, casos límite y cómo se prueba. Solo el fichero SPEC.md.", fase="definir"),
        Paso("Implementa SPEC.md.", nueva_sesion=True, reiniciar_repo=True, fase="implementar"),
    ]),
    Metodo("10-build-brief", "build-brief + feature-spec", lambda e: [
        Paso(f"Usa la skill build-brief para una feature significativa: {_e(e)} (es la feature {FEATURE[e['id']]} de feature_list.json).", fase="definir"),
        Paso(f"Usa la skill feature-spec para escribir la spec de la feature {FEATURE[e['id']]} de feature_list.json.", fase="definir"),
        Paso(f"Implementa la feature {FEATURE[e['id']]} siguiendo su spec en docs/specs/{FEATURE[e['id']]}.md.", nueva_sesion=True, fase="implementar"),
    ], preparar_una_vez=preparar_skills(["build-brief", "feature-spec"], HARNESS), preparar_encargo=feature_list),
    Metodo("11-sdd-propio", "SDD propio (experimento 1)", lambda e: [
        Paso(f"Crea una spec para: {_e(e)}", fase="definir"),
        Paso("Implementa todas las tareas de la spec.", fase="implementar"),
        Paso("Archiva la spec.", fase="cerrar"),
    ], preparar_una_vez=preparar_skills(["sdd-propose", "sdd-apply", "sdd-archive"], LAB / "metodos/11-sdd-propio/.agents/skills")),
]}


def preparada(m: Metodo) -> Path:
    """La copia de la semilla con la herramienta del método instalada (se hace una vez y se reutiliza)."""
    destino = PREPARADAS / m.id
    marca = PREPARADAS / f"{m.id}.ok"
    if marca.exists():
        return destino
    semilla.copiar(destino)
    aux = PREPARADAS / f"{m.id}.aux"
    if aux.exists():
        shutil.rmtree(aux)
    aux.mkdir(parents=True)
    if m.preparar_una_vez:
        m.preparar_una_vez(destino, aux)
    commit(destino, f"preparación: {m.nombre}")
    marca.write_text(m.id)
    return destino
