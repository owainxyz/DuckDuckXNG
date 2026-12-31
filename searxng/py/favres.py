"""Favicon resolver that always returns an icon.

Order:
1. DuckDuckGo for the host, then each parent domain
   (www.chess.com 404s on DuckDuckGo, chess.com works).
2. Google.
3. The site itself: <link rel="icon"> from its home page, then /favicon.ico.
4. A letter icon made here, so a result never shows a blank.
"""
import base64
import hashlib
import ipaddress
import re
import socket
from html import unescape
from urllib.parse import urljoin, urlparse

from searx import logger, network
from searx.favicons.resolvers import duckduckgo, google

logger = logger.getChild("favicons.favres")

UA = "Mozilla/5.0 (X11; Linux x86_64; rv:140.0) Gecko/20100101 Firefox/140.0"
HEADERS = {"User-Agent": UA, "Accept": "text/html,image/avif,image/webp,image/*,*/*;q=0.8"}
LINK = re.compile(r"<link\b[^>]*>", re.I)
ATTR = re.compile(r"""([\w-]+)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""")
COLOURS = ["#de5833", "#3969ef", "#2e9e5b", "#8a4fd8", "#d9822b", "#c93d6c", "#1f8fa3", "#6b7a8f"]


def sniff(data: bytes | None) -> str | None:
    """Mime type if data is a real image (not a 1x1 tracking pixel), else None. SVG can carry scripts, so it is refused."""
    if not data or len(data) < 20:
        return None
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
        return "image/png" if w > 1 and h > 1 else None
    if data[:4] == b"\x00\x00\x01\x00":
        return "image/x-icon"
    if data[:4] == b"GIF8":
        w, h = int.from_bytes(data[6:8], "little"), int.from_bytes(data[8:10], "little")
        return "image/gif" if w > 1 and h > 1 else None
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def public(url: str) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https") or not u.hostname or u.port not in (None, 80, 443):
            return False
        ips = [ipaddress.ip_address(a[4][0].split("%")[0]) for a in socket.getaddrinfo(u.hostname, None, type=socket.SOCK_STREAM)]
    except (ValueError, OSError):
        return False
    ips = [getattr(i, "ipv4_mapped", None) or i for i in ips]
    return bool(ips) and all(i.is_global and not i.is_multicast for i in ips)


def fetch(url: str, timeout: int) -> bytes | None:
    try:
        for _ in range(4):
            if not public(url):
                return None
            r = network.get(url, headers=HEADERS, timeout=timeout, raise_for_httperror=False, allow_redirects=False)
            if r.status_code not in (301, 302, 303, 307, 308):
                break
            url = urljoin(url, r.headers.get("location", ""))
    except Exception as e:  # pylint: disable=broad-except
        logger.debug("favicon fetch %s failed: %s", url, e)
        return None
    if r is None or r.status_code != 200:
        return None
    return r.content


def icon_links(html: str, base: str) -> list[str]:
    icons, touch = [], []
    for tag in LINK.findall(html):
        attrs = {m[0].lower(): unescape(m[1] or m[2] or m[3]) for m in ATTR.findall(tag)}
        rel = attrs.get("rel", "").lower().split()
        href = attrs.get("href", "").strip()
        if not href or "mask-icon" in rel:
            continue
        if "icon" in rel:
            icons.append(urljoin(base, href))
        elif "apple-touch-icon" in rel or "apple-touch-icon-precomposed" in rel:
            touch.append(urljoin(base, href))
    return icons + touch


def from_data_url(url: str):
    m = re.match(r"data:[^;,]*(;base64)?,(.*)", url, re.S)
    if not m or not m.group(1):
        return None, None
    try:
        data = base64.b64decode(m.group(2))
    except ValueError:
        return None, None
    mime = sniff(data)
    return (data, mime) if mime else (None, None)


def from_site(host: str, timeout: int):
    base = f"https://{host}/"
    page = fetch(base, timeout)
    links = icon_links(page.decode("utf-8", "replace"), base) if page else []
    for url in links[:4] + [urljoin(base, "/favicon.ico")]:
        if url.startswith("data:"):
            data, mime = from_data_url(url)
        else:
            data = fetch(url, timeout)
            mime = sniff(data)
        if mime:
            return data, mime
    return None, None


def letter(host: str):
    name = re.sub(r"^(www\d*|m|mobile)\.", "", host)
    ch = next((c for c in name if c.isalnum()), "?").upper()
    colour = COLOURS[hashlib.sha256(name.encode()).digest()[0] % len(COLOURS)]
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        f'<rect width="32" height="32" rx="7" fill="{colour}"/>'
        '<text x="16" y="22.5" text-anchor="middle" font-family="Figtree,Arial,sans-serif" '
        f'font-size="19" font-weight="700" fill="#fff">{ch}</text></svg>'
    )
    return svg.encode(), "image/svg+xml"


def ddg_fallback(domain: str, timeout: int):
    host = domain.split(":")[0].lower().strip(".")
    labels = host.split(".")
    for d in [".".join(labels[i:]) for i in range(len(labels) - 1)] or [host]:
        try:
            data, mime = duckduckgo(d, timeout)
        except Exception:  # pylint: disable=broad-except
            data, mime = None, None
        if sniff(data):
            return data, sniff(data)
    try:
        data, mime = google(host, timeout)
    except Exception:  # pylint: disable=broad-except
        data, mime = None, None
    if sniff(data):
        return data, sniff(data)
    data, mime = from_site(host, timeout)
    if data:
        return data, mime
    return letter(host)
