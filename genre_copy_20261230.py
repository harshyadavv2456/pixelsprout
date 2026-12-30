"""30 Dec 2026: hand-written copy for the Merge theme hub (see theme_hubs.py).

46 titles across the catalog are merge games but there was no /merge/ page, so
"merge games free online" had nothing to land on. Kinds come from game titles
and each game's own published description, never from play we have not done.
No ratings, scores or player counts. validate() checks links.
META is the page's meta description ({count} is filled in).
"""
import re

UPDATED = "2026-12-30"
UPDATED_TEXT = "30 Dec 2026"


def g(slug, name):
    return f'<a href="/games/{slug}.html">{name}</a>'


def _intro(heading, *paras):
    return (f'<section class="genre-intro block"><h2 class="block__title">{heading}</h2>'
            + "".join(f"<p>{p}</p>" for p in paras) + "</section>")


INTRO = {
    "Merge": _intro("Free merge games in your browser",
        "Every merge game runs on one move: put two matching things together and get one bigger thing. "
        "What changes is what you are merging. "
        f"<strong>Fruit-drop merges</strong> make you drop matching fruit into a box without overflowing it "
        f"({g('watermelon-merge-saga','Watermelon Merge Saga')}, {g('fruit-merge-reloaded','Fruit Merge Reloaded')}). "
        f"<strong>Number and cube merges</strong> are the 2048 family: matching numbers combine into higher ones "
        f"({g('2048-x2-merge-blocks','2048 X2 Merge Blocks')}, {g('chain-cube-2048-3d-merge-game','Chain Cube 2048 3D Merge Game')}, "
        f"{g('merge-cubes','Merge Cubes')}, {g('hexa-merge-puzzle','Hexa Merge Puzzle')}, "
        f"{g('merge-royal','Merge Royal')}, which merges matching cards). "
        f"<strong>Army and battle merges</strong> combine identical fighters into stronger ones before a fight "
        f"({g('stick-merge','Stick Merge')}, {g('merge-battler','Merge Battler')}, {g('blade-merge','Blade Merge')}, "
        f"{g('merge-tower-defense','Merge Tower Defense')}). And <strong>idle and tycoon merges</strong> fold merging "
        f"into collecting and upgrading ({g('merge-mine-idle-clicker','Merge Mine - Idle Clicker')}, "
        f"{g('minetap-merge-clicker','MineTap Merge Clicker')}, {g('merge-cooking-game','Merge Cooking Game')}, "
        f"{g('merge-dragons','Merge Dragons')}).",
        "Not sure where to start? Pick by the thing you want to combine: fruit for a calm drop-and-stack puzzle, "
        "numbers for the classic 2048 chase, fighters if you want the merge to end in a battle. "
        'For more in that direction see <a href="/puzzle/">puzzle games</a>, <a href="/2048/">2048 games</a> '
        'and <a href="/clicker/">clicker games</a>.'),
}

_MOBILE = ("Do they work on mobile?",
           "They are built for mouse and keyboard on desktop and have not been tested on touch screens, so some may not work on phones.")

QA = {
    "Merge": ("merge", [
        ("What is a merge game?",
         "A merge game is built on one move: combine two matching items to make one bigger or stronger item, then repeat. Watermelon Merge Saga merges fruit, 2048 X2 Merge Blocks merges numbers, and Stick Merge merges identical fighters into stronger warriors."),
        ("Which merge games here are fruit games?",
         "Watermelon Merge Saga and Fruit Merge Reloaded both merge matching fruit into larger fruit; in Watermelon Merge Saga you manage space in a box and aim for the biggest watermelon without overflowing it."),
        ("Which merge games are like 2048?",
         "2048 X2 Merge Blocks, Chain Cube 2048 3D Merge Game, Merge Cubes, Hexa Merge Puzzle and Merge Master - Puzzle all merge matching numbers into higher values. Merge Royal does the same with matching cards."),
        ("Are there merge games with fighting?",
         "Yes. Stick Merge and Merge Battler merge identical fighters into stronger armies, Blade Merge merges blades for duels, and Merge Tower Defense merges towers to make them stronger against enemy waves."),
    ]),
}


def _faq(label, pairs):
    first = (f"Are these {label} games free?",
             f"Yes. Every game on this page is free to play in your browser on Pixelsprout, with no download or account.")
    last = (f"How many {label} games are listed here?", f"This page lists {{count}} free {label} games you can open in your browser.")
    return [first] + pairs + [_MOBILE, last]


FAQ = {c: _faq(*v) for c, v in QA.items()}

META = {
    "Merge": "Play {count} free merge games in your browser: fruit-drop merges, 2048 number merges, army merges and idle merges. No download.",
}

GUIDE_LINK = {}


def apply(intro_html, faq, guide_link):
    intro_html.update(INTRO)
    faq.update(FAQ)
    for k, v in GUIDE_LINK.items():
        guide_link.setdefault(k, v)


def validate(catalog, root):
    """Raise if a linked game, page or guide does not exist."""
    import os
    slugs = {x["slug"] for x in catalog}
    bad = []
    for cat, html in INTRO.items():
        bad += [(cat, s) for s in re.findall(r'href="/games/([^"]+)\.html"', html) if s not in slugs]
        bad += [(cat, h) for h in re.findall(r'href="(/(?!games/)[^"]+/)"', html)
                if not os.path.exists(os.path.join(root, h.strip("/"), "index.html"))]
    bad += [(c, "no META") for c in INTRO if c not in META]
    if bad:
        raise SystemExit(f"genre_copy_20261230 validation failed: {bad}")
    return True
