"""DuckDuckGo favicons with fallbacks: parent domains, then Google.

DDG has no icon for some hosts (www.chess.com 404s, chess.com works),
so try each parent domain before giving up.
"""
from searx.favicons.resolvers import duckduckgo, google


def ddg_fallback(domain: str, timeout: int):
    host = domain.split(":")[0].lower()
    labels = host.split(".")
    tries = [".".join(labels[i:]) for i in range(len(labels) - 1)] or [host]
    for d in tries:
        data, mime = duckduckgo(d, timeout)
        if data:
            return data, mime
    return google(host, timeout)
