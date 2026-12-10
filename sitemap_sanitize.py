#!/usr/bin/env python3
"""Shared sitemap filter (4 Dec 2026). Every sitemap writer goes through this.

sitemap.xml may only list URLs that
  * are already in the one canonical form (site_shell.canonical_url: https www,
    no query, folder slash, .html kept) - apex/http/slashless/index.html forms redirect
    or duplicate,
  * are not a redirect source in vercel.json,
  * are not a game page listed in excluded-games.json,
  * map to a real file in the repo (so they serve a 200),
  * have no <meta name="robots" ... noindex>, and
  * carry a canonical tag pointing at exactly that URL.

Use:
  import sitemap_sanitize
  if sitemap_sanitize.is_sitemap_ok(url): ...   # gate before adding one URL
  sitemap_sanitize.sanitize()                    # final pass over sitemap.xml

CLI:
  python sitemap_sanitize.py            # apply
  python sitemap_sanitize.py --dry-run  # report only
"""

import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from site_shell import canonical_url, load_excluded_slugs  # noqa: E402

SITEMAP_PATH = os.path.join(ROOT, "sitemap.xml")
VERCEL_PATH = os.path.join(ROOT, "vercel.json")

_ROBOTS_RE = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]*>', re.I)
_CANON_RE = re.compile(r'<link[^>]+rel=["\']canonical["\'][^>]*>', re.I)
_HREF_RE = re.compile(r'href=["\']([^"\']*)["\']', re.I)
_URL_RE = re.compile(r"[ \t]*<url>.*?</url>[ \t]*\n?", re.S)
_LOC_RE = re.compile(r"<loc>\s*([^<]*?)\s*</loc>")

_redirects = None


def _redirect_sources():
    global _redirects
    if _redirects is None:
        _redirects = set()
        try:
            cfg = json.load(open(VERCEL_PATH, encoding="utf-8"))
        except (OSError, ValueError):
            cfg = {}
        for r in cfg.get("redirects", []):
            src = r.get("source", "")
            if src and not r.get("has") and not re.search(r"[:(*]", src):
                _redirects.add(canonical_url(src))
    return _redirects


def url_to_file(url):
    """Local file that serves this (canonical-form) URL, or None."""
    path = url.split("://", 1)[-1].split("/", 1)[-1]
    rel = path + "index.html" if (path == "" or path.endswith("/")) else path
    f = os.path.join(ROOT, *rel.split("/"))
    return f if os.path.isfile(f) else None


def check_url(url):
    """Return None if the URL may be in the sitemap, else a short reason."""
    if canonical_url(url) != url:
        return "not canonical form"
    if url in _redirect_sources():
        return "redirect (vercel.json)"
    m = re.match(r"https://www\.playpixelsprout\.com/games/([^/]+)\.html$", url)
    # brawl-stars / poppy ch.4 are kept indexable 'play these instead' pages (unavailable_pages.py)
    if m and m.group(1) in load_excluded_slugs() and m.group(1) not in {"brawl-stars", "poppy-playtime-chapter-4-safe-haven"}:
        return "excluded game (excluded-games.json)"
    f = url_to_file(url)
    if not f:
        return "no file (404)"
    if not f.endswith(".html"):
        return None
    with open(f, encoding="utf-8", errors="ignore") as fh:
        doc = fh.read()
    head = doc[: doc.lower().find("</head>")] if "</head>" in doc.lower() else doc
    if any("noindex" in m.lower() for m in _ROBOTS_RE.findall(head)):
        return "noindex"
    canons = [_HREF_RE.search(m) for m in _CANON_RE.findall(head)]
    canons = [m.group(1) for m in canons if m]
    if not canons:
        return "no canonical"
    if canons[0] != url:
        return "canonical points elsewhere"
    return None


def is_sitemap_ok(url):
    return check_url(url) is None


def sanitize(path=SITEMAP_PATH, dry_run=False, verbose=False):
    """Drop every <url> entry that fails check_url() or repeats a URL. Returns a Counter."""
    with open(path, encoding="utf-8") as f:
        xml = f.read()
    seen, reasons, removed = set(), Counter(), []

    def keep(m):
        loc = _LOC_RE.search(m.group(0))
        url = loc.group(1) if loc else ""
        reason = "duplicate" if url in seen else check_url(url)
        seen.add(url)
        if reason:
            reasons[reason] += 1
            removed.append((reason, url))
            return ""
        reasons["kept"] += 1
        return m.group(0)

    new = _URL_RE.sub(keep, xml)
    if not dry_run and new != xml:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(new)
    if verbose:
        for reason, url in removed:
            print(f"  - {reason}: {url}")
    return reasons


if __name__ == "__main__":
    dry = "--dry-run" in sys.argv
    r = sanitize(dry_run=dry, verbose=True)
    gone = sum(v for k, v in r.items() if k != "kept")
    print(f"sitemap.xml: kept {r['kept']}, removed {gone} {dict((k, v) for k, v in r.items() if k != 'kept')}"
          + (" (dry run)" if dry else ""))
