"""Match stack frames against Proofline's own source without executing issue text."""
import ast
import re
from pathlib import Path

FRAME = re.compile(r'File "([^"\r\n]+)", line (\d{1,9})(?:, in ([^\s]+))?')


def locate(body: str):
    root = Path(__file__).resolve().parent
    sources = {f"app/{p.name}": p for p in root.glob("*.py") if not p.is_symlink()}
    for raw, number, name in reversed(FRAME.findall(body)):
        path = raw.replace("\\", "/")
        relative = "/".join(path.split("/")[-2:])
        if relative not in sources or ".." in path.split("/"):
            continue
        tree = ast.parse(sources[relative].read_text(encoding="utf-8"))
        line = int(number)
        functions = [
            node for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.lineno <= line <= node.end_lineno
        ]
        if functions:
            function = max(functions, key=lambda node: node.lineno)
            if not name or name == function.name:
                return {"file": relative, "line": line, "function": function.name}
    return None
