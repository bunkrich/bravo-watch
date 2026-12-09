"""Reads netlify.toml the way the checks need it: which addresses are blocked, which moved, which headers a path gets.

The matching follows what Netlify was seen to do on a deploy preview (Dec 8, 2026):
  - a rule's "from" is a literal path, or a folder with a trailing /* ;
  - a page saved as x.html is also served at /x, and a rule for /x.html does NOT cover /x
    (v1 blocks /template.html, yet /template answered 200), so both addresses are checked;
  - netlify.toml and files whose name starts with a dot are never served (both answered 404 with no rule).
"""
import os
import re

try:
    import tomllib
except ImportError:  # Python older than 3.11
    tomllib = None


def load(base):
    if tomllib is None:
        raise RuntimeError("the netlify.toml checks need Python 3.11 or newer (tomllib)")
    with open(os.path.join(base, "netlify.toml"), "rb") as f:
        return tomllib.load(f)


def _hit(pattern, url):
    if pattern.endswith("/*"):
        stem = pattern[:-2]
        return url == stem or url.startswith(stem + "/")
    return url == pattern or (len(pattern) > 1 and url.rstrip("/") == pattern.rstrip("/"))


def rule_for(cfg, url):
    """The first redirect rule that answers this site address, or None."""
    for r in cfg.get("redirects", []):
        if r.get("from", "").startswith("/") and _hit(r["from"], url):
            return r
    return None


def blocked(cfg, url):
    r = rule_for(cfg, url)
    return bool(r and r.get("status") == 404 and r.get("force"))


def moved(cfg, url):
    """Where a 301 sends this address, or None."""
    r = rule_for(cfg, url)
    return r["to"] if r and r.get("status") == 301 else None


def never_served(path):
    """Files Netlify does not publish at all."""
    return path == "netlify.toml" or any(part.startswith(".") for part in path.split("/"))


def addresses(path):
    """Every address Netlify serves a file at. The first one is the address people use."""
    if path == "index.html":
        return ["/", "/index.html"]
    if path.endswith("/index.html"):
        d = "/" + path[: -len("index.html")]
        return [d, d + "index.html", d.rstrip("/")]
    if path.endswith(".html"):
        return ["/" + path[: -len(".html")], "/" + path]
    return ["/" + path]


def is_public(cfg, path):
    """True when at least one of the file's addresses is not blocked."""
    return not never_served(path) and any(not blocked(cfg, u) for u in addresses(path))


def open_addresses(cfg, path):
    return [] if never_served(path) else [u for u in addresses(path) if not blocked(cfg, u)]


def _header_re(pat):
    return re.compile("^" + "".join(".*" if c == "*" else re.escape(c) for c in pat) + "$")


def headers_for(cfg, url):
    """All header values Netlify adds for this address (later blocks add to earlier ones)."""
    out = {}
    for h in cfg.get("headers", []):
        if _header_re(h.get("for", "")).match(url):
            for k, v in (h.get("values") or {}).items():
                out[k.lower()] = v if k.lower() not in out else out[k.lower()] + ", " + v
    return out
