import ast

ALLOWED_IMPORTS = {
    "json", "math", "re", "datetime", "statistics",
    "collections", "itertools", "string"
}

BLOCKED_CALLS = {
    "eval", "exec", "compile", "open", "__import__",
    "input", "breakpoint"
}

def validate_code(source):
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return False, f"Lỗi cú pháp: {e}"

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = (
                [x.name.split(".")[0] for x in node.names]
                if isinstance(node, ast.Import)
                else [(node.module or "").split(".")[0]]
            )
            for name in names:
                if name not in ALLOWED_IMPORTS:
                    return False, f"Import không được phép: {name}"

        if isinstance(node, ast.Call):
            name = node.func.id if isinstance(node.func, ast.Name) else ""
            if name in BLOCKED_CALLS:
                return False, f"Lệnh bị chặn: {name}"

        if isinstance(node, ast.Name) and node.id.startswith("__"):
            return False, "Không cho phép tên biến đặc biệt."

    return True, "Kiểm tra cú pháp và cấu trúc đạt."
