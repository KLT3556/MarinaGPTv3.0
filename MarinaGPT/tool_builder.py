from pathlib import Path
import re
import tool_validator
import tool_registry

ROOT = Path(__file__).resolve().parent
DRAFTS = ROOT / "workspace" / "tool_drafts"

def safe_name(name):
    name = re.sub(r"[^a-zA-Z0-9_-]", "_", name)
    if not name or len(name) > 60:
        raise ValueError("Tên tool không hợp lệ.")
    return name

def save_draft(name, description, source):
    name = safe_name(name)
    if not isinstance(source, str) or len(source) > 30000:
        raise ValueError("Mã nguồn không hợp lệ hoặc vượt 30 KB.")

    DRAFTS.mkdir(parents=True, exist_ok=True)
    path = (DRAFTS / (name + ".py")).resolve()

    if DRAFTS.resolve() not in path.parents:
        raise ValueError("Đường dẫn không hợp lệ.")

    path.write_text(source, encoding="utf-8")
    return str(path)

def check(name):
    name = safe_name(name)
    path = DRAFTS / (name + ".py")
    if not path.is_file():
        raise FileNotFoundError(name)
    source = path.read_text(encoding="utf-8")
    return tool_validator.validate_code(source)

def approve(name, description=""):
    name = safe_name(name)
    valid, message = check(name)
    if not valid:
        raise ValueError(message)

    filename = name + ".py"
    tool_registry.register(name, filename, description)
    return message
