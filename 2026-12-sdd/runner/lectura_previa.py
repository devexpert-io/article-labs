"""Lo que el usuario lee ANTES del código: mensajes del agente y markdown nuevo o cambiado en los turnos que
terminan sin haber tocado src/ ni tests/. Corrige lineas_md_revisadas, que cuenta el fichero entero cada vez que
cambia (también cuando el agente marca tareas o añade evidencias durante la implementación) y no cuenta el plan
de plan mode, que vive en el mensaje y no en el repo.

Uso: python3 runner/lectura_previa.py   (escribe resultados/exp2/lectura-previa.json y una tabla)
"""
import gzip, json, re, statistics
import sys
from escribe_codigo import escribe_codigo
from collections import defaultdict
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
RES = LAB / "resultados/exp2"
CABECERA = re.compile(r"^### (\S+\.md)$")


def toca_codigo(p: Path) -> bool:
    for linea in gzip.open(p, "rt"):
        try:
            e = json.loads(linea)
        except json.JSONDecodeError:
            continue
        if e.get("type") != "assistant":
            continue
        for b in e["message"]["content"]:
            if escribe_codigo(b):
                return True
    return False


def lectura(d: Path) -> dict:
    msg = docs = turnos = 0
    ultimas = {}
    for n in range(1, 60):
        t = d / f"turno-{n}.jsonl.gz"
        if not t.exists() or toca_codigo(t):
            break
        u = d / f"usuario-{n}.json"
        if not u.exists():
            break
        p = json.loads(u.read_text())["prompt"]
        bloque = p.split("Documentos que el agente ha escrito o cambiado desde tu última respuesta:\n", 1)[1]
        doc, mensaje = bloque.split("\n\nÚltimo mensaje del agente:\n<<<\n", 1)
        if doc.strip() != "(ninguno)":
            ruta = None
            for l in doc.splitlines():
                m = CABECERA.match(l)
                if m:
                    ruta = m.group(1)
                    ultimas[ruta] = 0
                elif ruta:
                    docs += 1
                    ultimas[ruta] += 1
        msg += len(mensaje.rsplit("\n>>>", 1)[0].splitlines())
        turnos += 1
    return {"mensajes": msg, "documentos": docs, "total": msg + docs, "turnos": turnos,
            "documentos_finales": sum(ultimas.values())}


if __name__ == "__main__":
    por_m = defaultdict(list)
    for f in sorted(RES.glob("*/*/rep-*/resumen.json")):
        d = f.parent
        por_m[d.parts[-3]].append(lectura(d))
    salida = {m: {k: statistics.median(x[k] for x in v) for k in ("mensajes", "documentos", "total", "turnos", "documentos_finales")}
              for m, v in sorted(por_m.items())}
    (RES / "lectura-previa.json").write_text(json.dumps(salida, indent=1))
    print("| método | líneas antes del código (mediana) | de mensajes | de documentos (cada versión) | documentos (última versión) | turnos |")
    print("|---|---|---|---|---|---|")
    for m, s in salida.items():
        print(f"| {m} | {s['total']:g} | {s['mensajes']:g} | {s['documentos']:g} | {s['documentos_finales']:g} | {s['turnos']:g} |")
