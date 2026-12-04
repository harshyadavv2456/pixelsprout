#!/usr/bin/env python3
"""Sitemap + indexation rule for the Pixelsprout originals (4 Dec 2026).

Adds to sitemap.xml (through sitemap_sanitize, so only 200 / indexable / self-canonical URLs go in):
  * about.html and contact.html
  * every originals game page (assets/originals.json, source "pixelsprout")
  * each originals guide (guides/<slug>-<type>/) that has real content: at least MIN_BODY_WORDS
    words of body text (page text between the "Advertisement" slot and the "More about" footer,
    shared chrome excluded)

Originals guides below the cut are one-line or thin stubs: they get <meta name="robots"
content="noindex,follow"> after the canonical tag and stay out of the sitemap. Idempotent.
Never touches any page that already carries noindex.

  python add-originals-to-sitemap.py            # apply
  python add-originals-to-sitemap.py --dry-run
"""

import glob
import html
import json
import os
import re
import sys

import sitemap_sanitize as SS

ROOT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://www.playpixelsprout.com"
MIN_BODY_WORDS = 200
LASTMOD = "2026-12-04"
NOINDEX = '<meta name="robots" content="noindex,follow">'
_CANON = re.compile(r'(<link[^>]+rel=["\']canonical["\'][^>]*>)', re.I)


def body_words(doc):
    m = re.search(r"<main\b.*?</main>", doc, re.S)
    b = m.group(0) if m else doc[doc.lower().find("<body"):]
    b = re.sub(r"<(script|style|header|footer|nav)\b.*?</\1>", "", b, flags=re.S)
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", b)))
    i = t.find("Advertisement")
    if i >= 0:
        t = t[i + len("Advertisement"):]
    j = t.rfind(" More about ")
    if j > 0:
        t = t[:j]
    return len(t.split())


def has_noindex(doc):
    head = doc[: doc.lower().find("</head>")]
    return any("noindex" in m.lower() for m in re.findall(r'<meta[^>]+name=["\']robots["\'][^>]*>', head, re.I))


def main(dry=False):
    originals = [g["slug"] for g in json.load(open(os.path.join(ROOT, "assets", "originals.json"), encoding="utf-8"))
                 if g.get("source") == "pixelsprout"]
    sm_path = os.path.join(ROOT, "sitemap.xml")
    sitemap = open(sm_path, encoding="utf-8").read()
    present = set(re.findall(r"<loc>\s*([^<]*?)\s*</loc>", sitemap))
    add, thin, report = [], [], []

    def want(url, prio):
        if url not in present and SS.is_sitemap_ok(url):
            add.append(f"  <url><loc>{url}</loc><lastmod>{LASTMOD}</lastmod><priority>{prio}</priority></url>\n")
            present.add(url)
            return True
        return False

    for page in ("about.html", "contact.html"):
        want(f"{DOMAIN}/{page}", "0.5")
    for slug in originals:
        if os.path.isfile(os.path.join(ROOT, "games", f"{slug}.html")):
            want(f"{DOMAIN}/games/{slug}.html", "0.7")
        for d in sorted(glob.glob(os.path.join(ROOT, "guides", f"{slug}-*", "index.html"))):
            gslug = os.path.basename(os.path.dirname(d))
            if not re.fullmatch(re.escape(slug) + r"-(tips|controls|faq|beginner-guide|similar-games|similar)", gslug):
                continue
            doc = open(d, encoding="utf-8").read()
            if has_noindex(doc):
                continue
            n = body_words(doc)
            url = f"{DOMAIN}/guides/{gslug}/"
            if url in present:
                continue  # already listed (e.g. Moonbloom / Lumenstack guides): leave as is
            if n >= MIN_BODY_WORDS:
                if want(url, "0.5"):
                    report.append(("sitemap", gslug, n))
            else:
                thin.append((gslug, n, d, doc))
    for gslug, n, d, doc in thin:
        report.append(("noindex", gslug, n))
        if not dry and NOINDEX not in doc:
            new, k = _CANON.subn(lambda m: m.group(1) + "\n" + NOINDEX, doc, count=1)
            if k:
                open(d, "w", encoding="utf-8", newline="\n").write(new)
    if add and not dry:
        sitemap = sitemap.replace("</urlset>", "".join(add) + "</urlset>")
        open(sm_path, "w", encoding="utf-8", newline="\n").write(sitemap)
    for what, g, n in sorted(report):
        print(f"{what:8} {n:4} words  {g}")
    print(f"added {len(add)} sitemap URLs, noindexed {len(thin)} thin guides" + (" (dry run)" if dry else ""))


if __name__ == "__main__":
    main("--dry-run" in sys.argv)
