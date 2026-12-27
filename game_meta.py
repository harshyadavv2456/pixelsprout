"""Search title and meta description for game pages (27 Dec 2026).

  python3 game_meta.py            # fix every page in games/ (idempotent; hand-written titles/descriptions are left alone)
  python3 game_meta.py --dry-run

Fixes: (1) breadcrumb JSON-LD whose genre level pointed back at the game itself, (2) the one-size-fits-all
"Play X free online, no download needed." description, now taken from the game's own published description,
(3) title experiment EXP-101 (seo/LOG.md): half the pages, picked by a hash of the slug, say
"Play X Free Online (No Download)"; the other half keep "X — Pixelsprout" as the control.
"""
import hashlib
import html
import json
import os
import re
import sys

BRAND = "Pixelsprout"
SUFFIX = " Free in your browser, no download."
GENERIC_DESC = "Play {t} free online, no download needed."
MAX_DESC = 158


def in_title_test(slug):
    return int(hashlib.md5(slug.encode("utf-8")).hexdigest(), 16) % 2 == 0


def title_tag(slug, title):
    if in_title_test(slug):
        for form in (f"Play {title} Free Online (No Download) | {BRAND}", f"Play {title} Free Online | {BRAND}"):
            if len(form) <= 65:
                return form
    return f"{title} — {BRAND}"


def _clean(desc):
    d = re.sub(r"\s+", " ", re.sub(r"<[^>]*>|[*_#•<>]|https?://\S+", " ", desc or "")).strip()
    d = re.sub(r"^(game description|description from the creator|description|game ?play|about|overview|title)\s*:\s*", "", d, flags=re.I)
    d = re.sub(r"^Play .{1,80}? free online in your browser on Pixelsprout[^.]*\.\s*", "", d)
    return d.strip(' "“”\':;,.-–—')


def meta_description(title, desc):
    """A sentence about this game, or the plain fallback when the description is unusable."""
    plain = GENERIC_DESC.format(t=title)
    d = _clean(desc)
    ascii_share = sum(c.isascii() for c in d) / max(len(d), 1)
    if len(d) < 50 or ascii_share < 0.9 or "game you can play right here in your browser" in d:
        return plain
    named = title.lower() in d[:120].lower()
    room = MAX_DESC - len(SUFFIX) - (0 if named else len(title) + 2)
    if room < 50:
        return plain
    parts = re.split(r"(?<=[.!?])\s+", d)
    out = ""
    for p in parts:
        if len(out) + len(p) + 1 > room:
            break
        out = (out + " " + p).strip()
    if len(out) < 45:
        out = d[:room - 1].rsplit(" ", 1)[0].rstrip(" ,;:-–—&'\"(") + "…"
    if out[-1] not in ".!?…":
        out += "."
    return (out if named else f"{title}: {out}") + SUFFIX


def fix_page(doc, slug, S, domain):
    changed = []
    m = re.search(r'data-title="([^"]*)"', doc)
    if not m or 'data-page="game"' not in doc:
        return doc, changed
    title = html.unescape(m.group(1))
    cat = html.unescape((re.search(r'data-genre="([^"]*)"', doc) or [0, ""])[1])

    def crumb(mm):
        try:
            data = json.loads(mm.group(1))
        except ValueError:
            return mm.group(0)
        items = data.get("itemListElement") or []
        own = f"{domain}/games/{slug}.html"
        if data.get("@type") != "BreadcrumbList" or len(items) != 3 or items[1].get("item") != own:
            return mm.group(0)
        url = S.category_url(cat)
        if url:
            items[1]["item"] = domain + url
            items[1]["name"] = S.pretty_genre(cat)
        else:
            items = [items[0], dict(items[2], position=2)]
        data["itemListElement"] = items
        changed.append("breadcrumb")
        return '<script type="application/ld+json">' + json.dumps(data) + "</script>"

    doc = re.sub(r'<script type="application/ld\+json">(\{"@context": "https://schema.org", "@type": "BreadcrumbList".*?\})</script>', crumb, doc, flags=re.S)

    old = f'content="{html.escape(GENERIC_DESC.format(t=title), quote=True)}"'
    if old in doc:
        dm = re.search(r"<!--ps:desc-->(.*?)<!--/ps:desc-->", doc, re.S)
        new = meta_description(title, html.unescape(re.sub(r"<[^>]+>", " ", dm.group(1))) if dm else "")
        new = f'content="{html.escape(new, quote=True)}"'
        if new != old:
            doc = doc.replace(old, new)
            changed.append("description")

    tm = re.search(r"<title>(.*?)</title>", doc, re.S)
    if tm and html.unescape(tm.group(1)) == f"{title} — {BRAND}":
        new = html.escape(title_tag(slug, title), quote=False)
        if html.unescape(new) != html.unescape(tm.group(1)):
            doc = doc.replace(tm.group(0), f"<title>{new}</title>", 1)
            changed.append("title")
    return doc, changed


def main():
    import site_shell as S
    from site_pages import DOMAIN
    tally, seen = {}, {}
    folder = os.path.join(S.ROOT, "games")
    for f in sorted(os.listdir(folder)):
        if not f.endswith(".html"):
            continue
        path = os.path.join(folder, f)
        with open(path, encoding="utf-8", newline="") as fh:
            doc = fh.read()
        new, changed = fix_page(doc, f[:-5], S, DOMAIN)
        for c in changed:
            tally[c] = tally.get(c, 0) + 1
        if new != doc and "--dry-run" not in sys.argv:
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(new)
    print(tally)


if __name__ == "__main__":
    main()
