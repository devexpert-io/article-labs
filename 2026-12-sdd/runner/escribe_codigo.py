"""¿Esta llamada a herramienta escribe en src/ o tests/? Los agentes editan con Edit/Write, pero también con
heredocs, sed -i o scripts de Python desde Bash, y eso hay que contarlo.

Corregido el 30-nov-2026: antes bastaba con que el comando mencionara src/ o tests/ en cualquier sitio, y un
`cat > design.md <<EOF` que hablaba de src/dominio/gasto.ts contaba como código. Ahora se mira el destino.
"""
import re

_RUTA = r"['\"]?(?:\./)?(?:[\w.-]+/)*(?:src|tests)/"
# Redirección o tee cuyo destino es src/ o tests/.
_REDIRIGE = re.compile(r"(?:>>?|\btee\s+(?:-a\s+)?)\s*" + _RUTA)
# Herramientas que editan los ficheros que reciben como argumento: se mira solo la primera línea del comando.
_EDITA_ARGS = re.compile(r"\b(?:sed\s+-i|perl\s+-[a-z]*i|patch|git\s+apply|cp|mv)\b")
# Scripts en línea que escriben un fichero de src/ o tests/.
_SCRIPT = re.compile(r"\b(?:python3?\s+-|node\s+-e)")
# Una ruta de src/ o tests/ como literal suelto ('src/dominio/gasto.ts'), no mencionada dentro de un texto.
_LITERAL = re.compile(r"['\"](?:\./)?(?:[\w.-]+/)*(?:src|tests)/[\w/.-]+['\"]")
_ESCRIBE_SCRIPT = re.compile(r"(?:open\([^)]*['\"][wa]|write_text|writeFileSync|\.write\()")


def escribe_codigo(b: dict) -> bool:
    if b.get("type") != "tool_use":
        return False
    i = b.get("input") or {}
    if b["name"] in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        return bool(re.search(r"/(src|tests)/", str(i.get("file_path", ""))))
    if b["name"] != "Bash":
        return False
    c = str(i.get("command", ""))
    # Sin los cuerpos de heredoc: lo que va dentro es contenido, no destino.
    fuera, fin = [], None
    for l in c.splitlines():
        if fin is not None:
            if l.strip() == fin:
                fin = None
            continue
        fuera.append(l)
        m = re.search(r"<<-?\s*['\"]?(\w+)['\"]?", l)
        if m:
            fin = m.group(1)
    sin_cuerpos = "\n".join(fuera)
    primera = fuera[0] if fuera else ""
    if _REDIRIGE.search(sin_cuerpos):
        return True
    if _EDITA_ARGS.search(primera) and re.search(_RUTA, primera):
        return True
    if _SCRIPT.search(c) and _ESCRIBE_SCRIPT.search(c) and _LITERAL.search(c):
        return True
    return False
