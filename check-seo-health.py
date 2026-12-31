#!/usr/bin/env python3
"""Pixelsprout SEO health check (read-only, no network, stdlib only).

Usage:
  python3 check-seo-health.py                 # whole site
  python3 check-seo-health.py --since-days 1  # only pages touched in the last N days (git)
  python3 check-seo-health.py --json out.json # also write machine-readable results

Exit code 1 when any CRITICAL check fails, else 0. Used by the scheduled SEO
automation; safe to run locally.
"""
import argparse, collections, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://www.playpixelsprout.com/"
SKIP_DIRS = {".git", "node_modules", "api", "examples", "assets", ".github", ".claude"}
NON_PAGES = re.compile(r"^(google[0-9a-f]+|yandex_[0-9a-f]+)\.html$")


def _header_noindex_rules():
    """Compile vercel.json X-Robots-Tag noindex header rules into regexes."""
    try:
        import json
        v = json.load(open(os.path.join(ROOT, "vercel.json"), encoding="utf-8"))
    except Exception:
        return []
    out = []
    for h in v.get("headers", []):
        if any(x.get("key", "").lower() == "x-robots-tag" and "noindex" in x.get("value", "").lower()
               for x in h.get("headers", [])):
            m = re.match(r"^(/[^:]*?):\w+(\(.*\))$", h["source"], re.S)
            try:
                pat = (re.escape(m.group(1)) + m.group(2)) if m else h["source"]
                out.append(re.compile("^" + pat + "$"))
            except re.error:
                pass
    return out


_HDR_RULES = None


def header_noindex(rel):
    """True if vercel.json serves this page with X-Robots-Tag: noindex."""
    global _HDR_RULES
    if _HDR_RULES is None:
        _HDR_RULES = _header_noindex_rules()
    path = "/" + (rel[:-10] if rel.endswith("index.html") else rel)
    return any(r.match(path) for r in _HDR_RULES)


def url_for(rel):
    r = rel[:-10] if rel.endswith("index.html") else rel
    return BASE + r


def find(pat, s):
    m = re.search(pat, s, re.I | re.S)
    return m.group(1).strip() if m else None


def changed_files(days):
    out = subprocess.run(
        ["git", "log", f"--since={days} days ago", "--name-only", "--pretty=format:"],
        cwd=ROOT, capture_output=True, text=True).stdout
    return {l for l in out.splitlines() if l.endswith(".html")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since-days", type=int)
    ap.add_argument("--json")
    a = ap.parse_args()

    sm_path = os.path.join(ROOT, "sitemap.xml")
    locs = re.findall(r"<loc>(.*?)</loc>", open(sm_path, encoding="utf-8").read())
    locset = set(locs)
    only = changed_files(a.since_days) if a.since_days else None

    crit = collections.defaultdict(list)
    warn = collections.defaultdict(list)
    desc_seen = collections.defaultdict(list)
    n = 0
    thin = 0

    def add(d, k, rel):
        d[k].append(rel)

    for d, ds, fs in os.walk(ROOT):
        ds[:] = [x for x in ds if x not in SKIP_DIRS]
        for f in fs:
            if not f.endswith(".html") or NON_PAGES.match(f):
                continue
            p = os.path.join(d, f)
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            if only is not None and rel not in only:
                continue
            s = open(p, encoding="utf-8", errors="ignore").read()
            n += 1
            noindex = bool(re.search(
                r'<meta\s+name=["\']robots["\']\s+content=["\'][^"\']*noindex', s, re.I)) or header_noindex(rel)
            u = url_for(rel)
            in_sm = u in locset
            if noindex and in_sm:
                add(crit, "noindex page listed in sitemap", rel)
            if noindex:
                continue
            title = find(r"<title[^>]*>(.*?)</title>", s)
            desc = find(r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\']', s)
            can = find(r'<link\s+rel=["\']canonical["\']\s+href=["\'](.*?)["\']', s)
            if not title:
                add(crit, "missing <title>", rel)
            elif len(title) > 80:
                add(warn, "title > 80 chars", rel)
            if not desc:
                add(warn, "missing meta description", rel)
            else:
                desc_seen[desc].append(rel)
                if len(desc) > 170:
                    add(warn, "meta description > 170 chars", rel)
            if not can:
                add(crit, "missing canonical", rel)
            elif can != u and can.rstrip("/") != u.rstrip("/"):
                add(crit, "canonical differs from own URL", rel)
            h1 = len(re.findall(r"<h1(?:\s|>)", s, re.I))
            if h1 != 1:
                add(crit if h1 == 0 else warn, f"h1 count = {h1}", rel)
            if not re.search(r"<html[^>]*\blang=", s, re.I):
                add(warn, "missing <html lang>", rel)
            if "og:image" not in s:
                add(warn, "missing og:image", rel)
            for blk in re.findall(
                    r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
                try:
                    json.loads(blk)
                except Exception:
                    add(crit, "invalid JSON-LD", rel)
                    break
            for img in re.findall(r"<img\b[^>]*>", s, re.I):
                if not re.search(r"\balt=", img, re.I):
                    add(warn, "<img> without alt", rel)
                    break
            words = len(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ",
                               s, flags=re.S | re.I).split())
            if words < 300:
                thin += 1
            if not in_sm and only is None and rel.split("/")[0] in ("games", "guides"):
                add(warn, "indexable page missing from sitemap", rel)
            if in_sm is False and only is not None and rel.split("/")[0] in ("games", "guides"):
                add(warn, "new/changed indexable page not in sitemap", rel)

    # sitemap -> file existence (full runs only)
    if only is None:
        for u in locs:
            path = u.replace(BASE.rstrip("/"), "").lstrip("/")
            cands = [path, path + ".html", os.path.join(path, "index.html")]
            if path and not any(os.path.exists(os.path.join(ROOT, c)) for c in cands):
                add(crit, "sitemap URL has no file", u)
        if len(locs) != len(locset):
            add(crit, "duplicate sitemap URLs", str(len(locs) - len(locset)))
        for need in ("robots.txt", "ads.txt", "llms.txt"):
            if not os.path.exists(os.path.join(ROOT, need)):
                add(crit, f"missing {need}", need)

    dups = {k: v for k, v in desc_seen.items() if len(v) > 1}
    if dups:
        warn["duplicate meta description (pages affected)"] = [
            r for v in dups.values() for r in v]

    print(f"Pixelsprout SEO health: {n} pages checked, sitemap {len(locs)} URLs, "
          f"{thin} indexable pages under 300 words")
    for label, bucket in (("CRITICAL", crit), ("WARN", warn)):
        for k, v in sorted(bucket.items(), key=lambda x: -len(x[1])):
            print(f"[{label}] {k}: {len(v)}  e.g. {', '.join(v[:3])}")
    if not crit:
        print("No critical issues.")
    if a.json:
        json.dump({"pages": n, "thin_under_300_words": thin,
                   "critical": crit, "warn": {k: v[:50] for k, v in warn.items()}},
                  open(a.json, "w"), indent=1)
    sys.exit(1 if crit else 0)


if __name__ == "__main__":
    main()
