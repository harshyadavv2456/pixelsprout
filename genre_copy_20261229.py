"""29 Dec 2026: hand-written copy for the Escape theme hub (see theme_hubs.py).

The catalog category "Escape" holds 12 games, but 57 titles across the catalog
are escape games, so /escape/ now lists them all, split by kind. Sub-types come
from game titles and each game's own published description, never from play we
have not done. No ratings, scores or player counts. validate() checks links.
META is the page's meta description ({count} is filled in).
"""
import re

UPDATED = "2026-12-29"
UPDATED_TEXT = "29 Dec 2026"


def g(slug, name):
    return f'<a href="/games/{slug}.html">{name}</a>'


def _intro(heading, *paras):
    return (f'<section class="genre-intro block"><h2 class="block__title">{heading}</h2>'
            + "".join(f"<p>{p}</p>" for p in paras) + "</section>")


INTRO = {
    "Escape": _intro("Free escape games in your browser",
        "\"Escape game\" covers four different kinds of game, and this page has all of them. "
        f"<strong>Locked-room puzzles</strong> shut you in and make you find keys and mechanisms "
        f"({g('100-rooms-escape','100 Rooms Escape')}, {g('100-doors-escape-puzzle','100 Doors Escape Puzzle')}, "
        f"{g('the-rooms-escape-challenge','The Rooms-Escape Challenge')}, "
        f"{g('100-doors-games-escape-from-school','100 Doors Games: Escape from School')}). "
        f"<strong>Prison breakouts</strong> are about guards and patrols "
        f"({g('prison-escape-plan','Prison Escape Plan')}, {g('100-doors-escape-from-prison','100 Doors - Escape from Prison')}, "
        f"{g('stickman-huggy-escape','Stickman Huggy Escape')}). "
        f"<strong>Horror escapes</strong> put something in the building with you "
        f"({g('granny-house-escape','Granny House Escape')}, {g('dr-psycho-hospital-escape','Dr. Psycho - Hospital Escape')}, "
        f"{g('escape-from-the-silence','Escape From the Silence')}). And <strong>outrun-the-danger games</strong> "
        f"skip the locks and make you run ({g('tsunami-escape','Tsunami Escape')}, {g('shark-escape','Shark Escape')}, "
        f"{g('escape-the-bots','Escape the Bots')}).",
        "Want a partner? "
        f"{g('steve-and-alex-house-escape','Steve and Alex House Escape')} is built for two characters with different "
        f"abilities, and {g('escape-the-sewer','Escape The Sewer')} is described as a two-player puzzle escape. "
        'For more scares see <a href="/horror/">horror games</a>; for slower logic see '
        '<a href="/puzzle/">puzzle games</a>.'),
}

_MOBILE = ("Do they work on mobile?",
           "They are built for mouse and keyboard on desktop and have not been tested on touch screens, so some may not work on phones.")

QA = {
    "Escape": ("escape", [
        ("What is the difference between an escape room game and an escape game?",
         "An escape room game locks you in a room or building and you solve puzzles, find keys and open mechanisms to get out, like 100 Rooms Escape. Escape game is the wider label: it also covers prison breakouts past guards, horror escapes, and action games where you outrun a danger such as a tsunami."),
        ("Which escape games here are locked-room puzzles?",
         "100 Rooms Escape, 100 Doors Escape Puzzle, The Rooms-Escape Challenge, 100 Doors Games: Escape from School, Noobcraft House Escape and Cambini's Great Escape are all described as finding keys, hidden items or mechanisms to get out."),
        ("Which escape games are horror games?",
         "Granny House Escape, Dr. Psycho - Hospital Escape, Escape From the Silence, Escape Story and Boo Scared? Escape from Backrooms. The horror page lists more."),
        ("Can two people play an escape game together?",
         "Steve and Alex House Escape uses two characters with different abilities, and Escape The Sewer is described as a two-player game. The two-player page has more games for one keyboard."),
    ]),
}


def _faq(label, pairs):
    first = (f"Are these {label} games free?",
             f"Yes. Every game on this page is free to play in your browser on Pixelsprout, with no download or account.")
    last = (f"How many {label} games are listed here?", f"This page lists {{count}} free {label} games you can open in your browser.")
    return [first] + pairs + [_MOBILE, last]


FAQ = {c: _faq(*v) for c, v in QA.items()}

META = {
    "Escape": "Play {count} free escape games in your browser: locked-room puzzles, prison breakouts, horror escapes and outrun-the-danger runs. No download.",
}

GUIDE_LINK = {
    "Escape": ("Read our guide to browser escape games with no download", "/guides/escape-games-browser-no-download/"),
}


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
    bad += [(c, h) for c, (_, h) in GUIDE_LINK.items() if not os.path.exists(os.path.join(root, h.strip("/"), "index.html"))]
    bad += [(c, "no META") for c in INTRO if c not in META]
    if bad:
        raise SystemExit(f"genre_copy_20261229 validation failed: {bad}")
    return True
