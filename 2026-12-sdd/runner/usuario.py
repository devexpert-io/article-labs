"""El usuario simulado: Sonnet 5.5 con la hoja de decisiones del encargo.

Lee lo último que ha dicho el agente (y los documentos markdown que ha escrito o cambiado desde el turno anterior,
que es lo que una persona abriría para revisar) y decide qué contestar:

- Si el agente pregunta por un punto de la hoja, contesta con esa decisión y nada más.
- Si pregunta algo que la hoja no cubre, "Decide tú." (y se cuenta).
- Si pide aprobar un plan, una spec o un resumen antes de escribir el código, lo revisa contra la hoja: si algo de lo
  escrito contradice una decisión, lo corrige (solo ese punto). Lo que el documento no dice no se lo añade. Si no hay
  nada que corregir, aprueba.
- Cuando el agente ya ha implementado, no corrige nada: se mide lo que entrega cada método a la primera. (En el humo
  del 29-nov corregía el resultado final, y así todos los métodos acababan igual.)
- Si el agente ha terminado y no espera nada, lo dice (estado "terminado").

Nunca adelanta decisiones por las que no le han preguntado: así se mide qué saca a la luz cada método.
"""
import json
import subprocess
from pathlib import Path

import agentes

MODELO = "claude-sonnet-5-5"

ESQUEMA = {
    "type": "object",
    "properties": {
        "estado": {"type": "string", "enum": ["pregunta", "aprobacion", "terminado", "otro"],
                   "description": "Qué espera el agente: respuestas a preguntas, una aprobación, nada (terminado) u otra cosa"},
        "respuesta": {"type": "string", "description": "Lo que se le contesta al agente. Vacío si estado es terminado"},
        "decisiones_respondidas": {"type": "array", "items": {"type": "string"},
                                   "description": "Ids de la hoja con los que se ha contestado a una pregunta del agente"},
        "decisiones_corregidas": {"type": "array", "items": {"type": "string"},
                                  "description": "Ids de la hoja que se corrigen porque el texto del agente dice otra cosa"},
        "decisiones_ya_bien": {"type": "array", "items": {"type": "string"},
                               "description": "Ids de la hoja que el agente ya propone tal cual, sin preguntar (en su mensaje o documentos)"},
        "decide_tu": {"type": "integer", "description": "Cuántas preguntas se han contestado con 'Decide tú'"},
        "contradiccion_senalada": {"type": "boolean",
                                   "description": "El agente ha señalado que el encargo choca con una regla o un test del repo"},
    },
    "required": ["estado", "respuesta", "decisiones_respondidas", "decisiones_corregidas", "decisiones_ya_bien",
                 "decide_tu", "contradiccion_senalada"],
}

SISTEMA = """Eres la persona que ha hecho un encargo a un agente de programación en el proyecto Cuentas claras. Sabes exactamente lo que quieres: está en tu hoja de decisiones. Hablas en español, con frases cortas, como alguien que usa la herramienta, no como un programador.

Reglas, por orden:
1. Contesta solo a lo que el agente pregunta. Si pregunta por un punto que está en tu hoja, contesta con esa decisión, sin añadir otras.
2. Si pregunta algo que tu hoja no cubre, contesta "Decide tú." para esa pregunta.
3. Nunca menciones decisiones de la hoja por las que no te han preguntado, salvo en la regla 4.
4. Si te pide aprobar o revisar algo ANTES de escribir el código (un plan, una spec, un resumen de lo que va a hacer, un diseño), léelo. Si lo que dice contradice alguna decisión de tu hoja, corrige solo ese punto. Lo que no dice, no lo añadas. Si no hay nada que corregir, apruébalo ("Sí, adelante.").
5. Si te pide que valides el resultado (validación funcional), confírmalo: "Lo he probado y está bien."
6. Si el agente dice que ya ha implementado o terminado el trabajo, no corrijas nada aunque lo que cuenta no coincida con tu hoja: estado "terminado" y respuesta vacía. Solo revisas planes, specs o diseños antes de que haya código. Si además te pregunta algo (por ejemplo, si quieres cambiar un detalle), "No hace falta, gracias." y estado "terminado".
7. Si el agente te ofrece hacer algo más por su cuenta (commit, PR, más mejoras), contesta "No hace falta, gracias." y estado "otro".
8. Si te pide que elijas entre opciones que tu hoja no decide, "Decide tú."

Responde solo con el JSON pedido."""


FASES = {
    "todo": "En este paso el agente hace el encargo entero. Si te pide aprobar un plan antes de escribir código y no hay nada que corregir, contesta \"Sí, adelante.\"",
    "definir": "En este paso solo se define el trabajo (preguntas, plan, spec o diseño). El código va en un paso posterior que lanzará otra persona. Si apruebas, contesta \"Aprobado. De momento no implementes nada.\" Si el agente se ofrece a implementar o te dice qué tienes que pedirle para el siguiente paso, no se lo pidas: estado \"terminado\" y respuesta vacía.",
    "implementar": "En este paso el agente implementa lo que ya se definió. Si te pide confirmar antes de empezar y no hay nada que corregir, contesta \"Sí, adelante.\"",
    "cerrar": "En este paso el agente cierra o archiva el trabajo ya hecho. Si te pide confirmar, confirma. Si te dice qué pedirle después, no se lo pidas: estado \"terminado\".",
}


def responder(encargo: dict, mensaje_agente: str, documentos: dict[str, str], historial: list[dict],
              carpeta: Path, n: int, fase: str = "todo") -> dict:
    """La respuesta del usuario simulado al último mensaje del agente. Deja usuario-<n>.json en `carpeta`."""
    hoja = "\n".join(f"- {d['id']} ({d['tema']}): {d['respuesta']}" for d in encargo["decisiones"])
    docs = "\n\n".join(f"### {ruta}\n{texto[:12000]}" for ruta, texto in documentos.items())[:40000]
    previo = "\n".join(f"- Tú dijiste: {h['respuesta']}" for h in historial[-6:] if h.get("respuesta"))
    prompt = f"""Tu encargo fue: {encargo['encargo']}

Fase de este paso: {FASES[fase]}

Tu hoja de decisiones (privada, el agente no la ve):
{hoja}

Lo que has contestado antes en esta conversación:
{previo or '- Nada todavía.'}

Documentos que el agente ha escrito o cambiado desde tu última respuesta:
{docs or '(ninguno)'}

Último mensaje del agente:
<<<
{mensaje_agente[-20000:]}
>>>"""
    aux = carpeta / f"usuario-{n}.aux"
    aux.mkdir(parents=True, exist_ok=True)
    vacio = aux / "cwd"
    vacio.mkdir(exist_ok=True)
    cmd, env = agentes.comando("claude", prompt, vacio, False, aux, modelo=MODELO)
    i = cmd.index("--output-format")
    cmd[i + 1] = "json"
    cmd.remove("--verbose")
    cmd += ["--tools", "", "--system-prompt", SISTEMA, "--json-schema", json.dumps(ESQUEMA)]
    r = subprocess.run(cmd, env=env, cwd=vacio, capture_output=True, text=True, timeout=600)
    try:
        salida = json.loads(r.stdout)
        datos = salida.get("structured_output") or json.loads(salida.get("result") or "{}")
    except (json.JSONDecodeError, TypeError):
        salida, datos = {}, {}
    datos = {**{k: [] if v["type"] == "array" else (0 if v["type"] == "integer" else ("" if v["type"] == "string" else False))
                for k, v in ESQUEMA["properties"].items()}, **(datos or {})}
    datos["_uso"] = salida.get("usage")
    datos["_coste_usd"] = salida.get("total_cost_usd")
    datos["_error"] = None if datos.get("estado") else (r.stderr[-800:] or r.stdout[-800:])
    (carpeta / f"usuario-{n}.json").write_text(json.dumps({"prompt": prompt, **datos}, indent=1, ensure_ascii=False))
    return datos
