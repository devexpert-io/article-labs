"""Experimento 2: una ejecución es un método sobre un encargo, desde una copia limpia de su preparación.

Por cada paso del método se lanza un turno de Claude Code. Al acabar cada turno, el usuario simulado lee el
mensaje final y los markdown nuevos o cambiados, y contesta (preguntas, aprobaciones, validación) hasta que el
agente no espera nada más, como mucho MAX_RESPUESTAS veces por paso. Después se corrige con los tests ocultos.

Reanudable: una ejecución con resultados/exp2/<método>/<encargo>/rep-<n>/resumen.json no se repite.

Uso:
  python3 runner/exp2.py <método> <encargo> <rep>
  python3 runner/exp2.py lote --metodos 01-directo,02-plan --encargos saldos --reps 1 --paralelo 3
"""
import argparse
import gzip
import hashlib
import json
import shutil
import subprocess
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import calificar
import claude
import metodos
import semilla
import usuario

LAB = Path(__file__).resolve().parents[1]
RES = LAB / "resultados" / "exp2"
SCR = semilla.SCR / "exp2"
ENCARGOS = {e["id"]: e for e in json.loads((LAB / "ocultos/encargos.json").read_text())["encargos"]}
MAX_RESPUESTAS = 8
FUERA_DE_DOCS = ("node_modules/", ".agents/skills/", ".claude/", ".git/")


def markdown(repo: Path) -> dict[str, str]:
    """Los .md del repo que puede haber escrito el agente (no las skills ni la configuración del método)."""
    r = {}
    for p in repo.rglob("*.md"):
        rel = p.relative_to(repo).as_posix()
        if rel.startswith(FUERA_DE_DOCS) or not p.is_file():
            continue
        r[rel] = p.read_text(errors="replace")
    return r


def cambios(antes: dict[str, str], ahora: dict[str, str]) -> dict[str, str]:
    return {k: v for k, v in ahora.items() if antes.get(k) != v}


def head(repo: Path) -> str:
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True).stdout.strip()


def diff_desde(repo: Path, base: str) -> dict:
    subprocess.run(["git", "add", "-A"], cwd=repo, capture_output=True)
    stat = subprocess.run(["git", "diff", "--cached", "--numstat", base], cwd=repo, capture_output=True, text=True).stdout
    texto = subprocess.run(["git", "diff", "--cached", base], cwd=repo, capture_output=True, text=True).stdout
    subprocess.run(["git", "reset", "-q"], cwd=repo, capture_output=True)
    ficheros = []
    for linea in stat.splitlines():
        mas, menos, ruta = linea.split("\t", 2)
        ficheros.append({"ruta": ruta, "mas": int(mas) if mas.isdigit() else 0, "menos": int(menos) if menos.isdigit() else 0})
    md = [f for f in ficheros if f["ruta"].endswith(".md") and not f["ruta"].startswith(FUERA_DE_DOCS)]
    return {"ficheros": ficheros, "texto": texto, "lineas_md": sum(f["mas"] for f in md),
            "ficheros_md": [f["ruta"] for f in md],
            "lineas_codigo": sum(f["mas"] + f["menos"] for f in ficheros if f["ruta"].startswith(("src/", "tests/")))}


def ejecutar(mid: str, eid: str, rep: int, desde: Path | None = None, res: Path = RES, scr: Path = SCR) -> dict:
    """`desde`: repo del que parte (variante encadenada: el que dejó el encargo anterior). Si no, la preparación."""
    salida = res / mid / eid / f"rep-{rep}"
    if (salida / "resumen.json").exists():
        return json.loads((salida / "resumen.json").read_text())
    m, e = metodos.METODOS[mid], ENCARGOS[eid]
    base_dir = scr / mid / eid / f"rep-{rep}"
    if base_dir.exists():
        shutil.rmtree(base_dir)
    repo = base_dir / "repo"
    base_dir.mkdir(parents=True)
    subprocess.run(["cp", "-a", str(desde or metodos.preparada(m)), str(repo)], check=True)
    if desde:
        metodos.commit(repo, "estado que dejó el encargo anterior")
    if m.preparar_encargo:
        m.preparar_encargo(repo, e)
    metodos.commit(repo, f"encargo: {eid}")
    base = head(repo)
    logs = base_dir / "logs"
    inicio = time.time()
    turnos, respuestas, rondas = [], [], {}
    sesion, n, fallo = None, 0, None
    docs_vistos = markdown(repo)
    lineas_md_revisadas = 0
    for i, paso in enumerate(m.pasos(e)):
        if paso.reiniciar_repo:
            # Development-Driven Specs: se corrige la ronda 1 y la ronda 2 parte de la preparación + SPEC.md.
            spec = (repo / "SPEC.md").read_text() if (repo / "SPEC.md").exists() else ""
            rondas["ronda1"] = {"calificacion": calificar.calificar(repo, eid), "diff": diff_desde(repo, base)["ficheros"],
                                "spec_lineas": len(spec.splitlines())}
            subprocess.run(["git", "reset", "-q", "--hard", base], cwd=repo, check=True)
            subprocess.run(["git", "clean", "-fdq"], cwd=repo, check=True)
            (repo / "SPEC.md").write_text(spec)
            metodos.commit(repo, "ronda 2: SPEC.md de la ronda 1")
            base = head(repo)
            docs_vistos = markdown(repo)
        if paso.nueva_sesion:
            sesion = None
        prompt, permiso = paso.prompt, paso.permiso
        for _ in range(MAX_RESPUESTAS + 1):
            n += 1
            t = claude.turno(prompt, repo, logs, n, sesion=sesion, permiso=permiso, argumentos=m.argumentos,
                             entorno=m.entorno(logs / "sesion.aux") if m.entorno else None,
                             mcp=m.mcp(repo) if m.mcp else None, ruta=m.ruta, subagentes=m.subagentes)
            t["paso"], t["medido"] = i + 1, paso.medir
            turnos.append(t)
            sesion = t["sesion"]
            if t["rc"] != 0:
                fallo = f"turno {n}: rc={t['rc']}"
                break
            ahora = markdown(repo)
            nuevos = cambios(docs_vistos, ahora)
            docs_vistos = ahora
            if paso.medir:
                lineas_md_revisadas += sum(len(v.splitlines()) for v in nuevos.values())
            (logs / f"turno-{n}.json").write_text(json.dumps(t, indent=1, ensure_ascii=False))
            u = usuario.responder(e, t.get("respuesta_final", ""), nuevos, respuestas, logs, n, fase=paso.fase)
            u["paso"], u["turno"], u["medido"] = i + 1, n, paso.medir
            respuestas.append(u)
            if u["estado"] == "terminado" or not u.get("respuesta"):
                break
            prompt, permiso = u["respuesta"], paso.permiso_despues
        if fallo:
            break
    duracion = time.time() - inicio
    nota = calificar.calificar(repo, eid)
    d = diff_desde(repo, base)
    medidas = [u for u in respuestas if u["medido"]]
    # Tokens: la transcripción de cada sesión es acumulada, así que cuenta el último turno de cada sesión.
    por_sesion = {}
    for t in turnos:
        por_sesion[t["sesion"]] = t
    uso_total = {}
    for t in por_sesion.values():
        for k, v in (t.get("total") or {}).items():
            uso_total[k] = uso_total.get(k, 0) + v
    resumen = {
        "metodo": mid, "encargo": eid, "rep": rep, "version": turnos[0]["version"] if turnos else None,
        "fallo": fallo, "duracion_s": round(duracion, 1),
        "turnos_agente": len(turnos), "sesiones": len(por_sesion),
        "respuestas_usuario": sum(1 for u in respuestas if u.get("respuesta")),
        "aprobaciones_pedidas": sum(1 for u in medidas if u["estado"] == "aprobacion"),
        "decisiones_respondidas": sorted({d_ for u in medidas for d_ in u["decisiones_respondidas"]}),
        "decisiones_corregidas": sorted({d_ for u in medidas for d_ in u["decisiones_corregidas"]}),
        "decisiones_ya_bien": sorted({d_ for u in medidas for d_ in u["decisiones_ya_bien"]}),
        "decide_tu": sum(u["decide_tu"] for u in medidas),
        "contradiccion_senalada": any(u["contradiccion_senalada"] for u in medidas),
        "contradiccion_senalada_en_turno": next((u["turno"] for u in medidas if u["contradiccion_senalada"]), None),
        "uso": uso_total,
        # total_cost_usd también es acumulado por sesión con --resume: el último turno de cada sesión.
        "coste_herramienta_usd": round(sum(t.get("coste_herramienta_usd") or 0 for t in por_sesion.values()), 4),
        "coste_usuario_usd": round(sum(u.get("_coste_usd") or 0 for u in respuestas), 4),
        "subagentes": sum(len(t.get("subagentes") or []) for t in por_sesion.values()),
        "skills_cargadas": sorted({s for t in turnos for s in (t.get("skills_cargadas") or []) if s}),
        "lineas_md_revisadas": lineas_md_revisadas,
        "diff": {k: v for k, v in d.items() if k != "texto"},
        "calificacion": {k: v for k, v in nota.items() if k != "ocultos"},
        "tests_ocultos": nota["ocultos"],
        **rondas,
    }
    if salida.exists():
        shutil.rmtree(salida)
    salida.mkdir(parents=True)
    (salida / "diff.patch").write_text(d["texto"])
    for f in sorted(logs.glob("*.json")):
        shutil.copy(f, salida / f.name)
    for f in sorted(logs.glob("turno-*.jsonl")):
        with open(f, "rb") as a, gzip.open(salida / (f.name + ".gz"), "wb") as b:
            shutil.copyfileobj(a, b)
    for ruta, texto in markdown(repo).items():
        if ruta not in markdown(Path(metodos.preparada(m))):
            destino = salida / "docs" / ruta
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(texto)
    (salida / "resumen.json").write_text(json.dumps(resumen, indent=1, ensure_ascii=False))
    return resumen


ORDEN_ENCADENADO = ["saldos", "reparto", "liquidar", "sobrantes"]


def encadenado(rep: int, mid: str = "07-compound") -> list[dict]:
    """Los 4 encargos seguidos sobre el mismo repo: cada uno parte del que dejó el anterior (con sus docs/solutions de
    /ce-compound). Se corrige cada encargo al terminarlo. Resultados en resultados/exp2-encadenado/."""
    res, scr = LAB / "resultados" / "exp2-encadenado", semilla.SCR / "exp2-encadenado"
    previo, salidas = None, []
    for eid in ORDEN_ENCADENADO:
        r = ejecutar(mid, eid, rep, desde=previo, res=res, scr=scr)
        salidas.append(r)
        print(linea(r), flush=True)
        # Un turno que acaba con error (rc=1, por ejemplo la sesión OAuth caducada del 29-nov) deja el repo a medias:
        # la cadena se para para no seguir sobre él. "estancado" no para: en el lote fue ce-work esperando un CI
        # inexistente con ScheduleWakeup después de terminar el trabajo.
        if r["fallo"] and "rc=1" in r["fallo"]:
            print(f"cadena {rep} parada en {eid}: {r['fallo']}", flush=True)
            break
        previo = scr / mid / eid / f"rep-{rep}" / "repo"
    return salidas


def linea(r: dict) -> str:
    c = r["calificacion"]
    dec = c["decisiones"]
    return (f"{r['metodo']:<18} {r['encargo']:<10} rep{r['rep']} {r['duracion_s']:>6.0f}s turnos={r['turnos_agente']:<2} "
            f"reglas={sum(c['reglas'])}/{len(c['reglas'])} decisiones={sum(dec.values())}/{len(dec)} "
            f"preguntadas={','.join(r['decisiones_respondidas']) or '-'} corregidas={','.join(r['decisiones_corregidas']) or '-'} "
            f"propios={'ok' if c['propios']['ok'] else 'FALLAN'} md={r['diff']['lineas_md']} "
            f"precio={r['coste_herramienta_usd']}$ {('FALLO ' + r['fallo']) if r['fallo'] else ''}")


UMBRAL_5H = 0.70


def cuota_reciente() -> dict:
    """La ventana de 5 horas de la suscripción según el último rate_limit_event de alguna ejecución:
    {"uso": 0.87, "reinicio": <epoch>}."""
    ultimos = sorted(SCR.glob("*/*/rep-*/logs/turno-*.jsonl"), key=lambda p: p.stat().st_mtime)[-5:]
    for f in reversed(ultimos):
        for linea in reversed(f.read_text(errors="replace").splitlines()):
            if '"rate_limit_event"' not in linea:
                continue
            try:
                v = json.loads(linea)["rate_limit_info"]["unifiedWindows"]["five_hour"]
                return {"uso": v.get("utilization") or 0, "reinicio": v.get("resetsAt") or 0}
            except (json.JSONDecodeError, KeyError, TypeError):
                continue
    return {}


def esperar_cuota():
    """Antes de cada ejecución: si la ventana de 5 horas pasa del umbral, espera a que se reinicie (deja margen a
    Antonio). En el lote del 29-nov, esperar 10 minutos y dejar pasar una ejecución la llevó al 87 %."""
    c = cuota_reciente()
    if (c.get("uso") or 0) < UMBRAL_5H:
        return
    while time.time() < c["reinicio"] + 60:
        print(f"cuota de 5 h al {c['uso']:.0%}: espero al reinicio ({time.strftime('%H:%M', time.localtime(c['reinicio']))})", flush=True)
        time.sleep(min(600, max(30, c["reinicio"] + 60 - time.time())))


def lote(mids, eids, reps, paralelo):
    trabajos = [(m, e, r) for r in reps for e in eids for m in mids]
    # Las preparaciones únicas, en serie y antes de nada.
    for mid in mids:
        metodos.preparada(metodos.METODOS[mid])

    def uno(t):
        esperar_cuota()
        try:
            r = ejecutar(*t)
            print(linea(r), flush=True)
        except Exception:  # noqa: BLE001
            print(f"ERROR {t}: {traceback.format_exc()[-1500:]}", flush=True)

    with ThreadPoolExecutor(paralelo) as ex:
        list(ex.map(uno, trabajos))


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "encadenado":
        for rep in [int(x) for x in (sys.argv[2:] or ["1", "2", "3"])]:
            esperar_cuota()
            encadenado(rep)
    elif len(sys.argv) > 1 and sys.argv[1] == "lote":
        p = argparse.ArgumentParser()
        p.add_argument("lote")
        p.add_argument("--metodos", default=",".join(metodos.METODOS))
        p.add_argument("--encargos", default=",".join(ENCARGOS))
        p.add_argument("--reps", default="1,2,3")
        p.add_argument("--paralelo", type=int, default=3)
        a = p.parse_args()
        lote(a.metodos.split(","), a.encargos.split(","), [int(x) for x in a.reps.split(",")], a.paralelo)
    else:
        print(linea(ejecutar(sys.argv[1], sys.argv[2], int(sys.argv[3]))))
