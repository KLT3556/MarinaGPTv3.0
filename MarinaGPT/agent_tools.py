import json
from pathlib import Path
import requests
import web_tools

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT / "workspace"
ENDPOINT_FILE = WORKSPACE / "allowed_endpoints.json"

ALLOWED_ACTIONS = {
    "none", "search", "read", "download",
    "file_read", "file_write", "http_post"
}

BLOCKED_KEYS = {
    "password", "passwd", "secret", "api_key", "apikey",
    "access_token", "refresh_token", "authorization",
    "cookie", "private_key"
}

def load_endpoints():
    if not ENDPOINT_FILE.exists():
        return {}
    try:
        data = json.loads(ENDPOINT_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}

def register_endpoint(name, url):
    url = web_tools.validate_url(url)
    if not url.lower().startswith("https://"):
        raise ValueError("Chỉ chấp nhận HTTPS.")
    if not name or len(name) > 40:
        raise ValueError("Tên endpoint không hợp lệ.")

    data = load_endpoints()
    data[name] = url
    WORKSPACE.mkdir(parents=True, exist_ok=True)
    ENDPOINT_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    return name

def contains_sensitive_key(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if str(key).lower() in BLOCKED_KEYS:
                return True
            if contains_sensitive_key(item):
                return True
    if isinstance(value, list):
        return any(contains_sensitive_key(x) for x in value)
    return False

def execute_plan(plan, confirm_callback=None):
    if not isinstance(plan, dict):
        raise ValueError("Plan không hợp lệ.")

    action = plan.get("action", "none")
    args = plan.get("args", {})

    if action not in ALLOWED_ACTIONS or not isinstance(args, dict):
        raise ValueError("Action hoặc tham số không hợp lệ.")

    if action == "none":
        return {"ok": True, "result": "Không cần công cụ."}

    if action == "search":
        query = str(args.get("query", "")).strip()
        if not query or len(query) > 500:
            raise ValueError("Query không hợp lệ.")
        return {"ok": True, "result": web_tools.search_web(query, 5)}

    if action == "read":
        return {"ok": True, "result": web_tools.read_url(args["url"])}

    if action == "download":
        filename = str(args["filename"])
        if not confirm_callback or not confirm_callback(
            f"Tải {args['url']} vào workspace/{filename}?"
        ):
            return {"ok": False, "result": "Đã từ chối tải."}
        return {
            "ok": True,
            "result": web_tools.download_file(args["url"], filename)
        }

    if action == "file_read":
        return {
            "ok": True,
            "result": web_tools.read_file(args["filename"])
        }

    if action == "file_write":
        content = args.get("content", "")
        if not isinstance(content, str) or len(content) > 50000:
            raise ValueError("Nội dung không hợp lệ.")
        if not confirm_callback or not confirm_callback(
            f"Ghi tệp workspace/{args['filename']}?"
        ):
            return {"ok": False, "result": "Đã từ chối ghi."}
        return {
            "ok": True,
            "result": web_tools.write_file(args["filename"], content)
        }

    if action == "http_post":
        endpoints = load_endpoints()
        name = str(args.get("endpoint", ""))
        payload = args.get("data")

        if name not in endpoints:
            raise ValueError("Endpoint chưa đăng ký.")
        if not isinstance(payload, (dict, list)):
            raise ValueError("Payload phải là JSON object hoặc array.")
        if contains_sensitive_key(payload):
            raise ValueError("Payload có trường dữ liệu nhạy cảm.")

        body = json.dumps(payload, ensure_ascii=False)
        if len(body.encode("utf-8")) > 65536:
            raise ValueError("Payload vượt 64 KB.")

        url = endpoints[name]
        preview = f"POST {url}\nDữ liệu:\n{body[:4000]}"
        if not confirm_callback or not confirm_callback(preview):
            return {"ok": False, "result": "Đã từ chối gửi."}

        response = requests.post(
            url, json=payload, timeout=20, allow_redirects=False
        )
        return {
            "ok": response.status_code < 400,
            "status_code": response.status_code,
            "result": response.text[:10000]
        }

    raise ValueError("Action chưa triển khai.")
