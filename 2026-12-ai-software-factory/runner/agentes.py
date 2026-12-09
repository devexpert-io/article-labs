"""Lanzamiento aislado (bubblewrap) y extracción de métricas para Neon, Claude Code, Codex y DeepSeek."""

from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import signal
import sqlite3
import subprocess
import time
import uuid
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
SCR = Path(os.environ.get("LAB_SCRATCH", "/var/tmp/lab-factory"))
HOME = Path.home()
CODEX_ORIGEN = HOME / ".codex"

PERFILES = {
    "neon": {
        "herramienta": "opencode",
        "modelo": "google/gemini-4-neon",
        "proveedor": "google",
        "env_key": "GEMINI_API_KEY",
    },
    "claude": {
        "herramienta": "claude",
        "modelo": "claude-opus-5-5",
        "proveedor": "anthropic",
        "env_key": None,
    },
    "codex": {
        "herramienta": "codex",
        "modelo": "gpt-6.2-sol",
        "esfuerzo": "medium",
        "proveedor": "openai",
        "env_key": None,
    },
    "deepseek": {
        "herramienta": "opencode",
        "modelo": "nan/deepseek-v4-flash",
        "proveedor": "nan",
        "env_key": "NAN_API_KEY",
    },
}

AJUSTES_CLAUDE = json.dumps({
    "permissions": {
        "deny": [
            f"Read(/{HOME}/Projects/**)",
            f"Read(/{HOME}/DevExpert/**)",
            f"Read(/{HOME}/.claude/**)",
        ]
    },
    "sandbox": {"enabled": False},
})
AISLAR_CLAUDE = [
    "--setting-sources", "project,local",
    "--strict-mcp-config",
    "--mcp-config", '{"mcpServers":{}}',
    "--permission-mode", "bypassPermissions",
    "--settings", AJUSTES_CLAUDE,
]
DESACTIVADAS_CLAUDE = ["Agent", "Task", "SendMessage", "TaskStop", "Workflow"]

OCULTAR = [
    HOME / "Projects",
    HOME / "DevExpert",
    HOME / ".codex",
    HOME / ".config",
    HOME / ".local/share",
    HOME / ".claude",
    SCR,
]

PROVEEDOR_GEMINI = {
    "google": {
        "options": {
            "apiKey": "{env:GEMINI_API_KEY}",
        },
        "models": {
            "gemini-4-neon": {
                "name": "Gemini 4 Neon",
                "reasoning": True,
                "cost": {
                    "input": 3.0,
                    "output": 15.0,
                    "cache_read": 0.15,
                    "cache_write": 0.0833333,
                },
                "limit": {"context": 1048576, "output": 65536},
            }
        },
    }
}

PROVEEDOR_NAN = {
    "nan": {
        "npm": "@ai-sdk/openai-compatible",
        "name": "NaN Builders",
        "options": {
            "baseURL": "https://api.nan.builders/v1",
            "apiKey": "{env:NAN_API_KEY}",
        },
        "models": {
            "deepseek-v4-pro": {
                "name": "DeepSeek V4 Pro",
                "reasoning": True,
                "cost": {
                    "input": 0.89,
                    "output": 1.5069,
                    "cache_read": 0.20,
                    "cache_write": 0.89,
                },
            },
            "deepseek-v4-flash": {
                "name": "DeepSeek V4.1 Flash",
                "reasoning": True,
                "cost": {
                    "input": 0.15,
                    "output": 0.60,
                    "cache_read": 0.003,
                    "cache_write": 0.15,
                },
            },
        },
    }
}

SECRETO = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|^OP_|^OPRUN", re.I)


def entorno_limpio() -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if not SECRETO.search(k)}


def version_herramienta(herramienta: str) -> str:
    ordenes = {
        "claude": ["claude", "--version"],
        "codex": ["codex", "--version"],
        "opencode": ["opencode", "--version"],
    }
    try:
        out = subprocess.run(ordenes[herramienta], capture_output=True, text=True, timeout=20)
        return (out.stdout or out.stderr).strip().splitlines()[0]
    except Exception as exc:  # noqa: BLE001
        return f"? ({exc})"


def caja(
    cwd: Path,
    escribibles: list[Path],
    ocultar: list[Path] = OCULTAR,
    montar: list[tuple[Path, Path]] = (),
    ro_binds: list[tuple[Path, Path]] = (),
) -> list[str]:
    cmd = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp"]
    for ruta in ocultar:
        if ruta.exists():
            cmd += ["--tmpfs", str(ruta)]
    for ruta in [*escribibles, cwd]:
        cmd += ["--bind", str(ruta), str(ruta)]
    for origen, destino in montar:
        cmd += ["--bind", str(origen), str(destino)]
    for origen, destino in ro_binds:
        cmd += ["--ro-bind", str(origen), str(destino)]
    return [*cmd, "--chdir", str(cwd), "--die-with-parent"]


def _codex_propio(aux: Path, cwd: Path) -> Path:
    propio = aux / "codex-home"
    propio.mkdir(parents=True, exist_ok=True)
    for f in ("models_cache.json", "installation_id"):
        src = CODEX_ORIGEN / f
        if src.exists():
            shutil.copy(src, propio / f)
    (propio / "skills").mkdir(exist_ok=True)
    (propio / "plugins").mkdir(exist_ok=True)
    (propio / "config.toml").write_text(
        f'[tui]\nscreen_reader_detection_done = true\n\n[projects."{cwd}"]\ntrust_level = "trusted"\n'
    )
    (propio / "auth.json").touch()
    return propio


def _catalogo_sin_subagentes(aux: Path) -> Path:
    cache = json.loads((CODEX_ORIGEN / "models_cache.json").read_text())
    for modelo in cache.get("models", []):
        if "multi_agent_version" in modelo:
            modelo["multi_agent_version"] = None
    ruta = aux / "catalogo-sin-subagentes.json"
    ruta.write_text(json.dumps({"models": cache.get("models", [])}))
    return ruta


def comando(
    perfil: str,
    prompt: str,
    cwd: Path,
    aux: Path,
    escribibles_extra: list[Path],
) -> tuple[list[str], dict[str, str]]:
    spec = PERFILES[perfil]
    herr = spec["herramienta"]
    modelo = spec["modelo"]
    env = entorno_limpio()

    if herr == "claude":
        env["DISABLE_AUTOUPDATER"] = "1"
        conf = aux / "claude-config"
        (conf / "projects").mkdir(parents=True, exist_ok=True)
        global_cfg = json.loads((HOME / ".claude.json").read_text())
        (conf / ".claude.json").write_text(
            json.dumps({
                k: v for k, v in global_cfg.items()
                if k not in ("projects", "skillUsage", "pluginUsage", "tipsHistory")
            })
        )
        (conf / ".credentials.json").touch()
        env["CLAUDE_CONFIG_DIR"] = str(conf)
        cmd = [
            *caja(
                cwd,
                [aux, *escribibles_extra],
                montar=[(HOME / ".claude" / ".credentials.json", conf / ".credentials.json")],
                ro_binds=[(Path("/dev/null"), HOME / ".claude.json")],
            ),
            "claude", "-p", prompt,
            "--model", modelo,
            "--output-format", "stream-json",
            "--verbose",
            *AISLAR_CLAUDE,
            "--disallowedTools", *DESACTIVADAS_CLAUDE,
            "--session-id", str(uuid.uuid4()),
        ]
        return cmd, env

    if herr == "codex":
        propio = _codex_propio(aux, cwd)
        (aux / "home-codex").mkdir(parents=True, exist_ok=True)
        catalogo = _catalogo_sin_subagentes(aux)
        cmd = [
            *caja(
                cwd,
                [aux, *escribibles_extra],
                montar=[(CODEX_ORIGEN / "auth.json", propio / "auth.json")],
            ),
            "codex", "exec",
            "--json",
            "--skip-git-repo-check",
            "-m", modelo,
            "-s", "danger-full-access",
            "-c", f'model_reasoning_effort="{spec["esfuerzo"]}"',
            "--disable", "multi_agent_v2",
            "--disable", "multi_agent",
            "-c", f'model_catalog_json="{catalogo}"',
            "-C", str(cwd),
            prompt,
        ]
        env.update({"HOME": str(aux / "home-codex"), "CODEX_HOME": str(propio)})
        return cmd, env

    # OpenCode (Gemini 4 Neon o DeepSeek V4.1 Flash)
    env_key = spec["env_key"]
    clave = os.environ.get(env_key or "")
    if not clave:
        raise RuntimeError(f"El perfil '{perfil}' necesita {env_key} en el entorno (ejecutar con oprun)")
    proveedor = PROVEEDOR_GEMINI if perfil == "neon" else PROVEEDOR_NAN
    config = {
        "$schema": "https://opencode.ai/config.json",
        "provider": proveedor,
        "model": modelo,
        "autoupdate": False,
        "share": "disabled",
        "automations": False,
        "permissions": [{"action": "subagent", "resource": "*", "effect": "deny"}],
    }
    (aux / "config/opencode").mkdir(parents=True, exist_ok=True)
    (aux / "config/opencode/opencode.json").write_text(json.dumps(config, indent=2))
    for d in ("data", "state", "home-oc/.cache"):
        (aux / d).mkdir(parents=True, exist_ok=True)
    dentro = {
        "HOME": str(aux / "home-oc"),
        "PATH": env["PATH"],
        "LANG": "C.UTF-8",
        env_key: clave,
        "XDG_CONFIG_HOME": str(aux / "config"),
        "XDG_DATA_HOME": str(aux / "data"),
        "XDG_CACHE_HOME": str(aux / "home-oc" / ".cache"),
        "XDG_STATE_HOME": str(aux / "state"),
        "OPENCODE_DISABLE_CLAUDE_CODE": "1",
    }
    cmd = [
        *caja(cwd, [aux, *escribibles_extra]),
        "env", "-i", *[f"{k}={v}" for k, v in dentro.items()],
        "opencode", "run", "--standalone", "--auto", "--archived", "--format", "json", "-m", modelo, prompt,
    ]
    return cmd, {"PATH": env["PATH"]}


def _uso() -> dict[str, int]:
    return {
        "peticiones": 0,
        "entrada": 0,
        "cache_leida": 0,
        "cache_escrita_5m": 0,
        "cache_escrita_1h": 0,
        "salida": 0,
        "razonamiento": 0,
    }


def eventos(ruta: Path):
    if not ruta.exists():
        return
    for linea in ruta.read_text(errors="replace").splitlines():
        try:
            obj = json.loads(linea)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            yield obj


def _uso_transcripcion_claude(ruta: Path) -> dict[str, int]:
    por_id: dict[str, dict] = {}
    orden: list[str] = []
    for e in eventos(ruta):
        if e.get("type") != "assistant":
            continue
        msg = e.get("message") or {}
        u = msg.get("usage") or {}
        mid = msg.get("id") or str(len(orden))
        if mid not in por_id:
            orden.append(mid)
        if mid not in por_id or (u.get("output_tokens") or 0) >= (por_id[mid].get("output_tokens") or 0):
            por_id[mid] = u
    uso = _uso()
    for u in por_id.values():
        cc = u.get("cache_creation") or {}
        c1h = int(cc.get("ephemeral_1h_input_tokens") or 0)
        c_create = int(u.get("cache_creation_input_tokens") or 0)
        c_read = int(u.get("cache_read_input_tokens") or 0)
        uso["peticiones"] += 1
        uso["entrada"] += int(u.get("input_tokens") or 0) + c_create + c_read
        uso["cache_leida"] += c_read
        uso["cache_escrita_1h"] += c1h
        uso["cache_escrita_5m"] += max(0, c_create - c1h)
        uso["salida"] += int(u.get("output_tokens") or 0)
    return uso


def _metricas_claude(log: Path, aux: Path) -> dict:
    m: dict = {"herramientas": {}, "ordenes": [], "respuesta_final": "", "sesion": None}
    for e in eventos(log):
        tipo = e.get("type")
        if tipo == "system" and e.get("subtype") == "init":
            m["sesion"] = e.get("session_id")
            m["modelo_real"] = e.get("model")
        elif tipo == "assistant" and e.get("parent_tool_use_id") is None:
            for bloque in (e.get("message") or {}).get("content", []):
                if bloque.get("type") == "tool_use":
                    nombre = bloque.get("name", "?")
                    m["herramientas"][nombre] = m["herramientas"].get(nombre, 0) + 1
                    if nombre == "Bash":
                        m["ordenes"].append(str((bloque.get("input") or {}).get("command", ""))[:400])
        elif tipo == "result":
            # total_cost_usd ya es acumulado por sesión: tomar el último evento result
            m["coste_herramienta_usd"] = e.get("total_cost_usd")
            m["turnos"] = e.get("num_turns")
            m["respuesta_final"] = e.get("result") or ""
            m["error_agente"] = e.get("is_error")
    sesion = m["sesion"]
    raiz = next((aux / "claude-config" / "projects").glob(f"*/{sesion}.jsonl"), None) if sesion else None
    m["uso"] = _uso_transcripcion_claude(raiz) if raiz else _uso()
    if not raiz:
        m["aviso"] = "no se encontró transcripción de sesión Claude"
    return m


def _metricas_codex(log: Path, inicio: float, aux: Path) -> dict:
    m: dict = {"herramientas": {}, "ordenes": [], "respuesta_final": "", "sesion": None}
    textos: list[str] = []
    for e in eventos(log):
        tipo = e.get("type")
        if tipo == "thread.started":
            m["sesion"] = e.get("thread_id")
        elif tipo == "item.completed":
            item = e.get("item") or {}
            clase = item.get("type") or "?"
            m["herramientas"][clase] = m["herramientas"].get(clase, 0) + 1
            if clase == "command_execution":
                m["ordenes"].append(str(item.get("command", ""))[:400])
            elif clase == "agent_message":
                textos.append(item.get("text", ""))
        elif tipo in ("turn.failed", "error"):
            m["error_agente"] = json.dumps(e)[:500]
        elif tipo == "turn.completed":
            m["uso_stream"] = e.get("usage")
    m["respuesta_final"] = textos[-1] if textos else ""

    uso = _uso()
    rollout_encontrado = None
    for ruta in (aux / "codex-home" / "sessions").rglob("rollout-*.jsonl"):
        if ruta.stat().st_mtime >= inicio - 5:
            total = None
            req_count = 0
            sid = None
            for ev in eventos(ruta):
                p = ev.get("payload") or {}
                if ev.get("type") == "session_meta" and sid is None:
                    sid = p.get("id")
                elif ev.get("type") == "event_msg" and p.get("type") == "token_count" and p.get("info"):
                    total = p["info"].get("total_token_usage")
                    req_count += 1
            if sid == m["sesion"] or rollout_encontrado is None:
                rollout_encontrado = (total, req_count)
                if sid == m["sesion"]:
                    break
    if rollout_encontrado and rollout_encontrado[0]:
        t, req_count = rollout_encontrado
        uso["peticiones"] = req_count
        uso["entrada"] = int(t.get("input_tokens") or 0)
        uso["cache_leida"] = int(t.get("cached_input_tokens") or 0)
        uso["salida"] = int(t.get("output_tokens") or 0)
        uso["razonamiento"] = int(t.get("reasoning_output_tokens") or 0)
    elif m.get("uso_stream"):
        u = m["uso_stream"]
        uso["peticiones"] = 1
        uso["entrada"] = int(u.get("input_tokens") or 0)
        uso["cache_leida"] = int(u.get("cached_input_tokens") or 0)
        uso["salida"] = int(u.get("output_tokens") or 0)
    m["uso"] = uso
    return m


def _metricas_opencode(log: Path, aux: Path) -> dict:
    m: dict = {"herramientas": {}, "ordenes": [], "respuesta_final": "", "sesion": None}
    textos: list[str] = []
    pasos = _uso()
    for e in eventos(log):
        part = e.get("part", {}) if isinstance(e.get("part"), dict) else {}
        m["sesion"] = m["sesion"] or e.get("sessionID") or part.get("sessionID")
        tipo = e.get("type")
        if tipo == "step_finish" and part.get("sessionID", m["sesion"]) == m["sesion"]:
            tk = part.get("tokens") or {}
            cache = tk.get("cache") or {}
            c_r = int(cache.get("read") or 0)
            c_w = int(cache.get("write") or 0)
            inp = int(tk.get("input") or 0)
            pasos["peticiones"] += 1
            pasos["entrada"] += inp + c_r + c_w
            pasos["cache_leida"] += c_r
            pasos["cache_escrita_5m"] += c_w
            pasos["salida"] += int(tk.get("output") or 0)
            pasos["razonamiento"] += int(tk.get("reasoning") or 0)
        elif tipo == "tool_use":
            nombre = part.get("tool", "?")
            m["herramientas"][nombre] = m["herramientas"].get(nombre, 0) + 1
            entrada = (part.get("state") or {}).get("input") or {}
            if nombre in ("bash", "shell"):
                m["ordenes"].append(str(entrada.get("command", ""))[:400])
        elif tipo == "text":
            textos.append(part.get("text", ""))
        elif tipo == "error":
            m["error_agente"] = json.dumps(e)[:500]
    m["respuesta_final"] = textos[-1] if textos else ""

    db = aux / "data" / "opencode" / "opencode.db"
    uso_db = None
    if db.exists() and m["sesion"]:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        con.row_factory = sqlite3.Row
        try:
            cols = {c[1] for c in con.execute("PRAGMA table_info(session_v2)")}
            row = con.execute("SELECT * FROM session_v2 WHERE id = ?", (m["sesion"],)).fetchone()
            if row:
                d = dict(row)
                ti = int(d.get("tokens_input") or 0) if "tokens_input" in cols else 0
                cr = int(d.get("tokens_cache_read") or 0) if "tokens_cache_read" in cols else 0
                cw = int(d.get("tokens_cache_write") or 0) if "tokens_cache_write" in cols else 0
                to = int(d.get("tokens_output") or 0) if "tokens_output" in cols else 0
                tr = int(d.get("tokens_reasoning") or 0) if "tokens_reasoning" in cols else 0
                if ti + cr + to > 0:
                    uso_db = {
                        "peticiones": pasos["peticiones"],
                        "entrada": ti + cr + cw,
                        "cache_leida": cr,
                        "cache_escrita_5m": cw,
                        "cache_escrita_1h": 0,
                        "salida": to,
                        "razonamiento": tr,
                    }
                if "cost" in cols and d.get("cost"):
                    m["coste_herramienta_usd"] = d.get("cost")
        except sqlite3.Error:
            pass
        finally:
            con.close()
    m["uso"] = uso_db if uso_db else pasos
    m["uso_stream"] = pasos
    return m


def _ejecutar_cmd(cmd: list[str], env: dict[str, str], cwd: Path, log: Path, err: Path, limite_s: int) -> int | str:
    inicio = time.time()
    with open(log, "w") as out, open(err, "w") as err_out:
        proc = subprocess.Popen(
            cmd,
            cwd=cwd,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=err_out,
            start_new_session=True,
        )
        while True:
            try:
                return proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                if time.time() - inicio > limite_s:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()
                    return "timeout"


def lanzar_turno(
    perfil: str,
    prompt: str,
    cwd: Path,
    log: Path,
    escribibles_extra: list[Path],
    limite_s: int = 420,
) -> dict:
    spec = PERFILES[perfil]
    herr = spec["herramienta"]
    log.parent.mkdir(parents=True, exist_ok=True)
    aux = log.with_suffix(".aux")
    if aux.exists():
        shutil.rmtree(aux)
    aux.mkdir(parents=True)

    ver = version_herramienta(herr)
    cmd, env = comando(perfil, prompt, cwd, aux, escribibles_extra)
    inicio = time.time()
    rc = _ejecutar_cmd(cmd, env, cwd, log, log.with_suffix(".err"), limite_s)
    fin = time.time()

    m: dict = {
        "perfil": perfil,
        "herramienta": herr,
        "version": ver,
        "modelo": spec["modelo"],
        "duracion_s": round(fin - inicio, 1),
        "rc": rc,
        "stderr": log.with_suffix(".err").read_text(errors="replace")[-1200:],
    }
    if herr == "claude":
        m.update(_metricas_claude(log, aux))
    elif herr == "codex":
        m.update(_metricas_codex(log, inicio, aux))
    else:
        m.update(_metricas_opencode(log, aux))
    return m
