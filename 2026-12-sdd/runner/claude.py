"""Claude Code en sesiones de varios turnos, con el aislamiento de agentes.py.

Cada sesión tiene su carpeta auxiliar (con su CLAUDE_CONFIG_DIR y sus transcripciones) y se conserva entre turnos:
el primer turno abre la sesión con --session-id y los siguientes la continúan con --resume. Las métricas de cada
turno salen de su stream y de la transcripción de la sesión, que es acumulada: el consumo de la sesión entera es el
del último turno.
"""
import json
import subprocess
import time
import uuid
from pathlib import Path

import agentes


def turno(prompt: str, cwd: Path, carpeta: Path, n: int, sesion: str | None = None,
          subagentes: bool = True, modelo: str = "claude-opus-5-5",
          limite_s: int = 45 * 60, silencio_s: int = 12 * 60, permiso: str = "bypassPermissions",
          argumentos: list[str] = (), entorno: dict | None = None, mcp: dict | None = None,
          ruta: list[str] = ()) -> dict:
    """Un turno de la sesión `sesion` (None: sesión nueva). Escribe turno-<n>.jsonl en `carpeta`.

    `permiso`: modo de permisos del turno (plan para el turno de planificación de plan mode). `argumentos`: más
    opciones de claude (por ejemplo --plugin-dir). `entorno`: variables que añade el método. `mcp`: servidores MCP
    del método (si no, ninguno). `ruta`: carpetas que se anteponen al PATH (binarios del método)."""
    carpeta.mkdir(parents=True, exist_ok=True)
    aux = carpeta / "sesion.aux"
    aux.mkdir(exist_ok=True)
    log = carpeta / f"turno-{n}.jsonl"
    cmd, env = agentes.comando("claude", prompt, cwd, subagentes, aux, modelo=modelo)
    i = cmd.index("--permission-mode")
    cmd[i + 1] = permiso
    if mcp is not None:
        i = cmd.index("--mcp-config")
        cmd[i + 1] = json.dumps({"mcpServers": mcp})
    # Lo que escriben las herramientas fuera del repo (cachés de npm, datos de Engram…) va a la carpeta auxiliar.
    # pnpm 12 instala antes de cada script y cambia a la versión de packageManager, y las dos cosas escriben en el
    # home, que es de solo lectura en la caja (en el piloto del 29-nov, `pnpm test` fallaba y los agentes tiraban de
    # npx). node_modules ya viene instalado en la semilla.
    env.update({"npm_config_cache": str(aux / "npm"), "XDG_CACHE_HOME": str(aux / "cache"),
                "XDG_DATA_HOME": str(aux / "data"), "XDG_STATE_HOME": str(aux / "state"),
                "pnpm_config_verify_deps_before_run": "false", "pnpm_config_manage_package_manager_versions": "false",
                "npm_config_store_dir": str(aux / "pnpm-store"), **(entorno or {})})
    if ruta:
        env["PATH"] = ":".join([*ruta, env["PATH"]])
    cmd += list(argumentos)
    i = cmd.index("--session-id")
    if sesion:
        cmd[i:i + 2] = ["--resume", sesion]
    else:
        sesion = str(uuid.uuid4())
        cmd[i + 1] = sesion
    version = agentes.version("claude")
    inicio = time.time()
    rc = agentes._ejecutar(cmd, env, cwd, log, log.with_suffix(".err"), limite_s, silencio_s)
    m = {"turno": n, "sesion": sesion, "version": version, "modelo": modelo, "subagentes_activados": subagentes,
         "duracion_s": round(time.time() - inicio, 1), "rc": rc, "prompt": prompt,
         "stderr": log.with_suffix(".err").read_text(errors="replace")[-1500:]}
    m.update(agentes.metricas_claude(log, aux / "claude-config" / "projects"))
    (carpeta / f"turno-{n}.json").write_text(json.dumps(m, indent=1, ensure_ascii=False))
    return m


def diff(cwd: Path) -> dict:
    """Lo que ha cambiado la sesión respecto al commit de la semilla (incluidos los ficheros nuevos)."""
    subprocess.run(["git", "add", "-A"], cwd=cwd, check=True, capture_output=True)
    stat = subprocess.run(["git", "diff", "--cached", "--numstat"], cwd=cwd, capture_output=True, text=True).stdout
    ficheros = []
    for linea in stat.splitlines():
        mas, menos, ruta = linea.split("\t", 2)
        ficheros.append({"ruta": ruta, "mas": int(mas) if mas.isdigit() else mas, "menos": int(menos) if menos.isdigit() else menos})
    texto = subprocess.run(["git", "diff", "--cached"], cwd=cwd, capture_output=True, text=True).stdout
    subprocess.run(["git", "reset", "-q"], cwd=cwd, check=True)
    return {"ficheros": ficheros, "texto": texto}
