"""Theme hubs: genre pages for things people search for that are spread over several catalog categories
(there are 12 "Escape" games by category but many more by theme). Added 27 Dec 2026.

Each hub lists games whose TITLE (or, where noted, provider description) matches the theme, minus a hand-kept
exclude list. Copy lives in the dated genre_copy_*.py files. A new hub needs a distinct search intent, 12+ games that
really fit (read the list!) and its own hand-written copy.

  python3 theme_hubs.py            # rebuild every theme hub + make sure it is in sitemap.xml
  python3 theme_hubs.py --list     # print the matched games, for checking by eye
"""
import html
import os
import re
import sys

import site_pages as P
import site_shell as S
import sitemap_sanitize

DESC_RE = re.compile(r"<!--ps:desc-->(.*?)<!--/ps:desc-->", re.S)

# name -> (folder, title regex, description regex or None, excluded slugs)
HUBS = {
    ".io": ("io", r"\.io\b|\bio\b|snake warz", None, {"office-io", "traffic-io"}),
    "Snake": ("snake", r"\bsnakes?\b|\bworms?\b|snakerush|snakebit|snakegamepro|snakearea|\bcobraz\b|\bgusano|wormpocalypse", None,
              {"snake-n-ladders-game", "snakes-and-ladders", "soccer-snakes", "cobraz-io"}),
    "Solitaire": ("solitaire", r"solitaire", None, {"jigsolitaire-deluxe"}),
    "Tower Defense": ("tower-defense", r"tower ?defen[cs]e", r"tower[ -]*defen[cs]e", set()),
    "Bubble Shooter": ("bubble-shooter", r"bubble shooter|puzzlebubble|alien bubbles|bubble pop|bubbles pop|shooter bubble", r"bubble[- ]shoot", set()),
    "Parking": ("parking", r"\bpark(ing|ings)\b|\bpark the cars|car park|unpark|busparking|drive and park", None,
                {"spiderlox-theme-park-battle", "adventure-park-master"}),
    # 29 Dec 2026: /escape/ listed only the 12-game category; 57 titles are escape games.
    # Excluded: a classic Snake game and one where you play the killer, not the escapee.
    "Escape": ("escape", r"\bescape\b|escaping", None, {"snake-escape", "killer-escape-huggy"}),
    # 30 Dec 2026: 46 titles are merge games, spread over Puzzle/2048/Arcade/etc.
    "Merge": ("merge", r"\bmerge\b", None, set()),
    # 31 Dec 2026: 51 titles are idle/tycoon games, spread over Clicker/Strategy/Simulation/etc.
    "Idle Tycoon": ("idle-tycoon", r"\bidle\b|\btycoon\b", None, set()),
    # 1 Jan 2027: 10 titles are drift games by name, spread over Racing/Car/Driving/Sports/Zombie.
    # Excluded title matches, read from their own descriptions: a Tetris game, a sea glide
    # puzzle and a truck parking-lot game. EXTRA below adds 4 whose descriptions centre drifting.
    "Drift": ("drift", r"\bdrift", None,
              {"pixel-drift-retro-tetris", "driftsea", "grid-drifter"}),
}
# Games included by slug because their own published description centres the theme
# even though the title does not say it. Read the description before adding one.
EXTRA = {
    "Drift": {"tracky-tracks", "threejs-punk-drive", "simulator-gt-motorsport", "furious-speed"},
}
# Catalog categories that belong to a hub in full.
CATEGORIES = {".io": {"Io", ".Io"}, "Snake": {"Snake", "Worm"}, "Solitaire": {"Solitaire"}, "Bubble Shooter": {"Bubble-Shooter"}, "Parking": {"Parking"}, "Escape": {"Escape"}}
NAMES = {folder: name for name, (folder, *_ ) in HUBS.items()}


def _description(slug):
    try:
        with open(os.path.join(S.ROOT, "games", slug + ".html"), encoding="utf-8") as f:
            m = DESC_RE.search(f.read())
    except OSError:
        return ""
    return html.unescape(re.sub(r"<[^>]+>", " ", m.group(1))) if m else ""


def members(name, catalog):
    _, title_re, desc_re, exclude = HUBS[name]
    out = []
    for g in catalog:
        if g["slug"] in exclude:
            continue
        if g["slug"] in EXTRA.get(name, ()) or g.get("category") in CATEGORIES.get(name, ()) or re.search(title_re, g["title"], re.I) or (desc_re and re.search(desc_re, _description(g["slug"]), re.I)):
            out.append(g)
    return out


def build(catalog=None, write=True):
    catalog = catalog or S.load_catalog()
    position = {g["slug"]: i for i, g in enumerate(catalog)}
    counts = {}
    for g in catalog:
        c = S.primary_category(g.get("category", ""))
        counts[c] = counts.get(c, 0) + 1
    cats = sorted(((c, n) for c, n in counts.items() if n >= P.MIN_CATEGORY_GAMES), key=lambda x: -x[1])
    pages = {}
    for name, (folder, *_rest) in HUBS.items():
        games = members(name, catalog)
        games.sort(key=lambda g: (S.source_rank(g), not g.get("thumbnail"), position[g["slug"]]))
        doc = P.render_category_page(name, games, cats, total_games=len(catalog), newness=position)
        pages[os.path.join(S.ROOT, folder, "index.html")] = doc
        if write:
            os.makedirs(os.path.join(S.ROOT, folder), exist_ok=True)
            P._write(os.path.join(S.ROOT, folder, "index.html"), doc)
    if write:
        S.reset_category_dirs()
        _add_to_sitemap()
    return pages


def _add_to_sitemap():
    path = sitemap_sanitize.SITEMAP_PATH
    with open(path, encoding="utf-8") as f:
        xml = f.read()
    for folder in NAMES:
        url = f"{P.DOMAIN}/{folder}/"
        if f"<loc>{url}</loc>" not in xml and sitemap_sanitize.is_sitemap_ok(url):
            xml = xml.replace("</urlset>", f"  <url><loc>{url}</loc><priority>0.6</priority></url>\n</urlset>")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(xml)


if __name__ == "__main__":
    if "--list" in sys.argv:
        cat = S.load_catalog()
        for n in HUBS:
            m = members(n, cat)
            print(f"\n## {n} ({len(m)})\n" + "; ".join(g["title"] for g in m))
    else:
        for p in build():
            print("built", os.path.relpath(p, S.ROOT))
