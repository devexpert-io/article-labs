"""¿Esta llamada a herramienta escribe en src/ o tests/? Los agentes editan con Edit/Write, pero también con
heredocs, sed -i o scripts de Python desde Bash, y eso hay que contarlo."""
import re

_RUTA = r"(?:^|[\s'\"=(/])(?:\./)?(?:src|tests)/"
_ESCRIBE = re.compile(r"(cat\s*>>?|>>?\s*\S*(?:src|tests)/|\btee\b|sed\s+-i|perl\s+-[a-z]*i|python3?\s+-|node\s+-e|"
                      r"\bpatch\b|git\s+apply|\bcp\b|\bmv\b|write_text|writeFileSync|open\([^)]*['\"]w)")


def escribe_codigo(b: dict) -> bool:
    if b.get("type") != "tool_use":
        return False
    i = b.get("input") or {}
    if b["name"] in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        return bool(re.search(r"/(src|tests)/", str(i.get("file_path", ""))))
    if b["name"] == "Bash":
        c = str(i.get("command", ""))
        return bool(re.search(_RUTA, c)) and bool(_ESCRIBE.search(c))
    return False
