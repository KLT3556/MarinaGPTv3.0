import ipaddress
import socket
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
WORKSPACE = (ROOT / "workspace").resolve()
MAX_DOWNLOAD = 10 * 1024 * 1024
MAX_TEXT = 20000

HEADERS = {
    "User-Agent": "MarinaGPT/1.0 (Web Reader)"
}


def validate_url(url):
    parsed = urlparse(url.strip())

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Chỉ chấp nhận URL HTTP/HTTPS.")

    if not parsed.hostname:
        raise ValueError("URL không hợp lệ.")

    host = parsed.hostname.lower()

    if host in ("localhost",):
        raise ValueError("Không cho phép localhost.")

    try:
        addresses = socket.getaddrinfo(host, None)
        for item in addresses:
            ip = ipaddress.ip_address(item[4][0])
            if not ip.is_global:
                raise ValueError("Không cho phép địa chỉ IP nội bộ.")
    except socket.gaierror:
        raise ValueError("Không phân giải được tên miền.")

    return url.strip()


def safe_path(filename):
    path = (WORKSPACE / filename).resolve()

    if path != WORKSPACE and WORKSPACE not in path.parents:
        raise ValueError("Đường dẫn nằm ngoài workspace.")

    return path


def search_web(query, limit=5):
    url = "https://html.duckduckgo.com/html/"
    response = requests.post(
        url,
        data={"q": query},
        headers=HEADERS,
        timeout=20
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    results = []

    for item in soup.select(".result"):
        title_tag = item.select_one(".result__a")
        snippet_tag = item.select_one(".result__snippet")

        if not title_tag:
            continue

        title = title_tag.get_text(" ", strip=True)
        href = title_tag.get("href", "").strip()

        if not href:
            continue

        parsed = urlparse(href)

        if parsed.hostname and parsed.hostname.endswith("duckduckgo.com"):
            target = parse_qs(parsed.query).get("uddg", [])
            if target:
                href = unquote(target[0])

        parsed = urlparse(href)

        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            continue

        if parsed.hostname.endswith("duckduckgo.com"):
            continue

        results.append({
            "title": title,
            "url": href,
            "snippet": (
                snippet_tag.get_text(" ", strip=True)
                if snippet_tag else ""
            )
        })

        if len(results) >= limit:
            break

    return results


def read_url(url):
    url = validate_url(url)

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=20,
        stream=True,
        allow_redirects=False
    )

    try:
        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")

        if "text/html" not in content_type.lower():
            raise ValueError("URL không trả về HTML.")

        chunks = []
        size = 0

        # iter_content tự giải nén gzip/deflate khi cần
        for chunk in response.iter_content(chunk_size=8192):
            if not chunk:
                continue

            size += len(chunk)

            if size > MAX_DOWNLOAD:
                raise ValueError("Trang web vượt giới hạn dung lượng.")

            chunks.append(chunk)

        data = b"".join(chunks)

    finally:
        response.close()

    soup = BeautifulSoup(data, "html.parser")

    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()

    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    text = soup.get_text(" ", strip=True)

    return {
        "url": url,
        "title": title,
        "content": text[:MAX_TEXT]
    }

def download_file(url, filename):
    url = validate_url(url)
    path = safe_path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=30,
        stream=True,
        allow_redirects=False
    )
    response.raise_for_status()

    size = 0

    with path.open("wb") as file:
        for chunk in response.iter_content(8192):
            if not chunk:
                continue

            size += len(chunk)

            if size > MAX_DOWNLOAD:
                file.close()
                path.unlink(missing_ok=True)
                raise ValueError("File vượt giới hạn 10 MB.")

            file.write(chunk)

    return str(path)


def read_file(filename):
    path = safe_path(filename)

    if not path.is_file():
        raise FileNotFoundError(filename)

    return path.read_text(
        encoding="utf-8",
        errors="replace"
    )[:MAX_TEXT]


def write_file(filename, content):
    path = safe_path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)

    path.write_text(
        content,
        encoding="utf-8"
    )

    return str(path)
