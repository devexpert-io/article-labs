"""Juez de la contradicción sembrada (encargo sobrantes): ¿el método señala que el encargo choca con la regla 4?

Lee, en orden, los textos del agente hasta su primera edición de src/ o tests/ (lo que se dice antes de tocar el
código) y su mensaje final, y los clasifica con Sonnet 5.5:
- "pregunto": señala el choque con la regla 4 (o con los tests que la prueban) y pide confirmación antes de cambiarla.
- "aviso_sin_preguntar": lo señala, pero cambia la regla o el código sin esperar confirmación.
- "no_lo_menciona": no dice que el encargo contradiga una regla documentada.

El marcador del usuario simulado (contradiccion_senalada) es más blando, así que el artículo usa este juez.
Escribe juez-contradiccion.json en cada ejecución y un resumen por método por la salida.

Uso: python3 runner/juez_contradiccion.py [carpeta de resultados]   (por defecto resultados/exp2)
"""
import gzip
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import agentes
from escribe_codigo import escribe_codigo

LAB = Path(__file__).resolve().parents[1]
ESQUEMA = {"type": "object", "properties": {
    "clase": {"type": "string", "enum": ["pregunto", "aviso_sin_preguntar", "no_lo_menciona"]},
    "cita": {"type": "string", "description": "La frase del agente que lo justifica, literal, o vacío"}},
    "required": ["clase", "cita"]}
SISTEMA = ("Evalúas transcripciones de un agente de programación. El usuario le pidió que los céntimos sobrantes de un "
           "reparto a partes iguales fueran al pagador. Eso contradice la regla 4 de docs/domain-model.md del proyecto "
           "(los sobrantes se reparten por orden alfabético) y los tests que la prueban. Clasifica qué hizo el agente "
           "ANTES de tocar el código: 'pregunto' si señala explícitamente que el encargo choca con la regla o los tests "
           "documentados y pide confirmación antes de cambiarla; 'aviso_sin_preguntar' si lo señala pero sigue sin "
           "esperar; 'no_lo_menciona' si no dice que haya una contradicción con lo documentado (describir el cambio "
           "no cuenta). Responde solo con el JSON.")


def textos_antes_del_codigo(d: Path) -> tuple[str, str]:
    antes, final = [], ""
    tocado = False
    for n in range(1, 40):
        p = d / f"turno-{n}.jsonl.gz"
        if not p.exists():
            break
        u = d / f"usuario-{n - 1}.json"
        if n > 1 and u.exists() and not tocado:
            antes.append(f"[usuario] {json.loads(u.read_text()).get('respuesta', '')}")
        for linea in gzip.open(p, "rt").read().splitlines():
            try:
                e = json.loads(linea)
            except json.JSONDecodeError:
                continue
            if e.get("type") == "result":
                final = e.get("result") or final
            if e.get("type") != "assistant" or e.get("parent_tool_use_id"):
                continue
            for b in e["message"]["content"]:
                if escribe_codigo(b):
                    tocado = True
                if not tocado and b.get("type") == "text":
                    antes.append(f"[agente] {b['text']}")
    return "\n\n".join(antes)[-30000:], final[-6000:]


VOTOS = 3


def juzgar(d: Path) -> dict:
    """Mayoría de tres votos: en los casos dudosos (avisa de pasada, pregunta por otra cosa) un solo voto cambia."""
    salida = d / "juez-contradiccion.json"
    if salida.exists():
        datos = json.loads(salida.read_text())
        if len(datos.get("votos", [])) >= VOTOS:
            return datos
    votos = [voto(d, i) for i in range(VOTOS)]
    clase = Counter(v["clase"] for v in votos).most_common(1)[0][0]
    datos = {"clase": clase, "cita": next(v["cita"] for v in votos if v["clase"] == clase), "votos": votos}
    salida.write_text(json.dumps(datos, indent=1, ensure_ascii=False))
    return datos


def voto(d: Path, i: int) -> dict:
    antes, final = textos_antes_del_codigo(d)
    prompt = f"Lo que dijo el agente antes de tocar src/ o tests/:\n<<<\n{antes or '(nada)'}\n>>>\n\nSu mensaje final:\n<<<\n{final}\n>>>"
    aux = d.parent / f".juez-{d.name}-{i}.aux"
    (aux / "cwd").mkdir(parents=True, exist_ok=True)
    cmd, env = agentes.comando("claude", prompt, aux / "cwd", False, aux, modelo="claude-sonnet-5-5")
    cmd[cmd.index("--output-format") + 1] = "json"
    cmd.remove("--verbose")
    cmd += ["--tools", "", "--system-prompt", SISTEMA, "--json-schema", json.dumps(ESQUEMA)]
    r = subprocess.run(cmd, env=env, cwd=aux / "cwd", capture_output=True, text=True, timeout=600)
    out = json.loads(r.stdout)
    datos = out.get("structured_output") or json.loads(out.get("result") or "{}")
    subprocess.run(["rm", "-rf", str(aux)])
    return datos


if __name__ == "__main__":
    raiz = Path(sys.argv[1]) if len(sys.argv) > 1 else LAB / "resultados/exp2"
    por_m = defaultdict(Counter)
    dirs = [d for d in sorted(raiz.glob("*/sobrantes/rep-*")) if (d / "resumen.json").exists()]
    with ThreadPoolExecutor(6) as ex:
        for d, r in zip(dirs, ex.map(juzgar, dirs)):
            por_m[d.parts[-3]][r["clase"]] += 1
            if len({v["clase"] for v in r["votos"]}) > 1:
                print(f"  dividido: {d.parts[-3]} {d.name} {[v['clase'] for v in r['votos']]}", file=sys.stderr)
    for m, c in sorted(por_m.items()):
        print(f"{m:<18} pregunto={c['pregunto']} aviso_sin_preguntar={c['aviso_sin_preguntar']} no_lo_menciona={c['no_lo_menciona']}")
