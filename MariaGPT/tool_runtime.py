import ast
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DRAFTS = ROOT / "workspace" / "tool_drafts"

TIMEOUT = 3
MAX_SOURCE = 30000
MAX_INPUT = 16000

SAFE_BUILTINS = {
    "abs": abs,
    "min": min,
    "max": max,
    "round": round,
    "int": int,
    "float": float,
    "str": str,
    "bool": bool,
    "len": len,
    "sum": sum,
    "range": range,
    "enumerate": enumerate,
    "zip": zip,
    "all": all,
    "any": any,
}

ALLOWED_NODES = (
    ast.Module, ast.FunctionDef, ast.arguments, ast.arg,
    ast.Return, ast.Expr, ast.Constant, ast.Name,
    ast.Load, ast.Store, ast.BinOp, ast.UnaryOp,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv,
    ast.Mod, ast.UAdd, ast.USub, ast.Not,
    ast.Call, ast.keyword, ast.Assign, ast.If,
    ast.Compare, ast.Eq, ast.NotEq, ast.Lt, ast.LtE,
    ast.Gt, ast.GtE, ast.BoolOp, ast.And, ast.Or,
    ast.IfExp, ast.List, ast.Tuple, ast.Dict,
    ast.Subscript, ast.Slice, ast.For, ast.Pass,
    ast.Break, ast.Continue,
)

def validate_source(source):
    if not isinstance(source, str) or len(source) > MAX_SOURCE:
        raise ValueError("Source không hợp lệ hoặc quá lớn.")

    tree = ast.parse(source)

    if not tree.body:
        raise ValueError("Tool không có hàm.")

    functions = set()

    for node in tree.body:
        if not isinstance(node, ast.FunctionDef):
            raise ValueError("Chỉ cho phép định nghĩa hàm cấp cao nhất.")

        if node.decorator_list or node.returns:
            raise ValueError("Không cho phép decorator hoặc return annotation.")

        if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{0,59}", node.name):
            raise ValueError("Tên hàm không hợp lệ.")

        functions.add(node.name)

        args = node.args
        if (args.vararg or args.kwarg or args.kwonlyargs
                or args.defaults or args.kw_defaults):
            raise ValueError("Không cho phép tham số động hoặc giá trị mặc định.")

        if any(arg.annotation for arg in args.args):
            raise ValueError("Không cho phép annotation.")

    allowed_calls = set(SAFE_BUILTINS) | functions

    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED_NODES):
            raise ValueError(
                "Cú pháp không được phép: " + type(node).__name__
            )

        if isinstance(node, ast.Name) and node.id.startswith("__"):
            raise ValueError("Tên đặc biệt không được phép.")

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Chỉ cho phép gọi hàm trực tiếp.")
            if node.func.id not in allowed_calls:
                raise ValueError("Hàm gọi không được phép: " + node.func.id)

    return tree, functions


def worker():
    try:
        request = json.loads(sys.stdin.read())

        source = request["source"]
        function_name = request["function"]
        kwargs = request["kwargs"]

        if not isinstance(kwargs, dict):
            raise ValueError("kwargs phải là object.")

        tree, functions = validate_source(source)

        if function_name not in functions:
            raise ValueError("Hàm không tồn tại trong tool.")

        namespace = {"__builtins__": SAFE_BUILTINS}
        exec(compile(tree, "<approved-tool>", "exec"), namespace)

        result = namespace[function_name](**kwargs)

        output = json.dumps(
            {"ok": True, "result": result},
            ensure_ascii=False
        )
        print(output)

    except Exception as exc:
        print(json.dumps({
            "ok": False,
            "error": str(exc)
        }, ensure_ascii=False))


def execute_tool(tool_name, function_name, kwargs=None):
    if not re.fullmatch(r"tool_[a-zA-Z0-9_-]{1,60}", tool_name):
        raise ValueError("Tên tool không hợp lệ.")

    if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{0,59}", function_name):
        raise ValueError("Tên hàm không hợp lệ.")

    if kwargs is None:
        kwargs = {}

    if not isinstance(kwargs, dict):
        raise ValueError("Tham số phải là JSON object.")

    payload = json.dumps(kwargs, ensure_ascii=False)

    if len(payload.encode("utf-8")) > MAX_INPUT:
        raise ValueError("Tham số vượt giới hạn.")

    registry_file = ROOT / "workspace" / "tool_registry.json"
    registry = json.loads(
        registry_file.read_text(encoding="utf-8")
    )

    entry = registry.get(tool_name)

    if not isinstance(entry, dict) or entry.get("status") != "approved":
        raise ValueError("Tool chưa được phê duyệt.")

    filename = entry.get("filename", "")

    if filename != tool_name + ".py":
        raise ValueError("Tên file không khớp registry.")

    path = (DRAFTS / filename).resolve()

    if path.parent != DRAFTS.resolve() or not path.is_file():
        raise ValueError("File tool không hợp lệ.")

    source = path.read_text(encoding="utf-8")
    validate_source(source)

    request = json.dumps({
        "source": source,
        "function": function_name,
        "kwargs": kwargs
    }, ensure_ascii=False)

    result = subprocess.run(
        [sys.executable, str(Path(__file__).resolve()), "--worker"],
        input=request,
        capture_output=True,
        text=True,
        timeout=TIMEOUT
    )

    if result.returncode != 0:
        raise RuntimeError("Tool worker thất bại.")

    return json.loads(result.stdout)


if __name__ == "__main__" and "--worker" in sys.argv:
    worker()


def approved_tool_catalog():
    registry_file = ROOT / "workspace" / "tool_registry.json"
    if not registry_file.exists():
        return []

    registry = json.loads(registry_file.read_text(encoding="utf-8"))
    catalog = []

    for name, entry in registry.items():
        if not isinstance(entry, dict):
            continue
        if entry.get("status") != "approved":
            continue
        if entry.get("filename") != name + ".py":
            continue

        path = (DRAFTS / (name + ".py")).resolve()

        if path.parent != DRAFTS.resolve() or not path.is_file():
            continue

        try:
            source = path.read_text(encoding="utf-8")
            tree, functions = validate_source(source)

            for node in tree.body:
                if isinstance(node, ast.FunctionDef):
                    catalog.append({
                        "tool": name,
                        "function": node.name,
                        "parameters": [
                            arg.arg for arg in node.args.args
                        ],
                        "description": ast.get_docstring(node) or ""
                    })
        except Exception:
            continue

    return catalog
