#!/usr/bin/env python3
"""Safe, idempotent SEO auto-fixer for Pixelsprout (stdlib only).

Fixes on indexable (non-noindex) pages, at most --limit files per run:
  1. <title> > 70 chars: drop the " - subtitle" part, keep "| Pixelsprout" (also og/twitter title if identical)
  2. missing og:image: add the default banner
  3. missing meta description: derive from the first real paragraph
Never touches ads.txt/api/assets/.github/.claude. Run daily by .github/workflows/seo-daily-fix.yml.
"""
import argparse, html, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
SKIP = {".git", "node_modules", "api", "examples", "assets", ".github", ".claude", "supabase"}
BANNER = "https://www.playpixelsprout.com/assets/og-banner.jpg"


def pages():
    for d, ds, fs in os.walk(ROOT):
        ds[:] = [x for x in ds if x not in SKIP]
        for f in fs:
            if f.endswith(".html") and not re.match(r"^(google[0-9a-f]+|yandex_[0-9a-f]+)\.html$", f):
                yield os.path.join(d, f)


def fix(s):
    n = []
    if re.search(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', s, re.I) or "<head" not in s:
        return s, n
    m = re.search(r"<title[^>]*>(.*?)</title>", s, re.S | re.I)
    if m:
        t = m.group(1).strip()
        if len(t) > 70 and " - " not in t and ": " in t:
            t_work = t
            head = t.split(": ", 1)[0]
            brand = "| Pixelsprout" if t.endswith("| Pixelsprout") else ""
            new = (head.strip() + " " + brand).strip()
            if 10 < len(new) <= 70:
                s = s.replace(t, new)
                n.append("title")
        elif len(t) > 70 and " - " in t:
            head, _, tail = t.partition(" - ")
            brand = "| Pixelsprout" if t.endswith("| Pixelsprout") else ""
            new = (head.strip() + " " + brand).strip()
            if 10 < len(new) <= (80 if len(t) > 80 else 70):
                s = s.replace(t, new)  # also covers og:title/twitter:title when identical
                n.append("title")
    if not re.search(r'property=["\']og:image["\']', s, re.I):
        s = re.sub(r"</head>", f'<meta property="og:image" content="{BANNER}">\n</head>', s, count=1, flags=re.I)
        n.append("og:image")
    if not re.search(r'name=["\']description["\']', s, re.I):
        for p in re.findall(r"<p[^>]*>(.*?)</p>", s, re.S | re.I):
            txt = html.unescape(re.sub(r"<[^>]+>|\s+", " ", p)).strip()
            if len(txt) >= 70:
                if len(txt) > 155:
                    txt = txt[:155].rsplit(" ", 1)[0].rstrip(",;:- ") + "…"
                tag = '<meta name="description" content="%s">\n' % html.escape(txt, quote=True)
                s = re.sub(r"</head>", tag + "</head>", s, count=1, flags=re.I)
                n.append("description")
                break
    m = re.search(r'(<meta[^>]+name=["\']description["\'][^>]*content=")([^"]*)(")', s, re.I)
    if m and len(html.unescape(m.group(2))) > 170:
        d = html.unescape(m.group(2))[:155].rsplit(" ", 1)[0].rstrip(",;:- ") + "\u2026"
        s = s.replace(m.group(0), m.group(1) + html.escape(d, quote=True) + m.group(3), 1)
        n.append("desc-trim")
    return s, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=1500)
    a = ap.parse_args()
    files = 0
    tally = {}
    for p in pages():
        if files >= a.limit:
            break
        try:
            s = open(p, encoding="utf-8").read()
        except Exception:
            continue
        new, n = fix(s)
        if n:
            open(p, "w", encoding="utf-8").write(new)
            files += 1
            for k in n:
                tally[k] = tally.get(k, 0) + 1
    print(f"fixed {files} files: {tally}")


if __name__ == "__main__":
    main()
