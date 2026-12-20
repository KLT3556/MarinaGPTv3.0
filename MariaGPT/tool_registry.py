import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REGISTRY = ROOT / "workspace" / "tool_registry.json"

def load():
    if not REGISTRY.exists():
        return {}
    try:
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}

def register(name, filename, description):
    data = load()
    data[name] = {
        "filename": filename,
        "description": description,
        "status": "approved"
    }
    REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    REGISTRY.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    return data[name]
