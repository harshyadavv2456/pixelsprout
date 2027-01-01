"""1 Jan 2027: hand-written copy for the Drift theme hub (see theme_hubs.py).

Drift games are spread over Racing, Car, Driving, Sports and Zombie, and
there was no /drift/ page, so "drift games browser free" (the racing row's
first target search in seo/GENRES.md) had nothing to land on. 10 titles are
drift games by name; 4 more are included because their own published
descriptions centre drifting (see EXTRA in theme_hubs.py). Three title
matches are excluded there: a Tetris game, a glide puzzle and a truck
parking game. Kinds come from game titles and each game's own published
description, never from play we have not done. No ratings, scores or
player counts. validate() checks links.
META is the page's meta description ({count} is filled in).
"""
import re

UPDATED = "2027-01-01"
UPDATED_TEXT = "1 Jan 2027"


def g(slug, name):
    return f'<a href="/games/{slug}.html">{name}</a>'


def _intro(heading, *paras):
    return (f'<section class="genre-intro block"><h2 class="block__title">{heading}</h2>'
            + "".join(f"<p>{p}</p>" for p in paras) + "</section>")


INTRO = {
    "Drift": _intro("Free drift games in your browser",
        "Drifting is holding a car sideways through a corner instead of gripping round it, "
        "and these games are built around that one skill. "
        f"<strong>Track and corner drift games</strong> score the slide itself: "
        f"{g('pocket-drift','Pocket Drift')} drifts tiny cars round intricate tracks, "
        f"{g('extreme-drift-racing','Extreme Drift Racing')} is about tight corners and screeching tyres, "
        f"{g('drifting-mania','Drifting Mania')} earns points for controlled drifts, "
        f"{g('russian-car-drift-3d','Russian Car Drift 3D')} is an isometric drifter its description says uses tap controls, and "
        f"{g('snow-drifting-3d-champ-2024','Snow Drifting 3D Champ 2024')} moves the sliding onto snow. "
        f"<strong>City and open-world drift games</strong> give you streets instead of a circuit: "
        f"{g('drift-race-in-the-open-world','Drift Race in the Open World')} explores urban landscapes, "
        f"{g('furious-speed','Furious Speed')} has you dodge, drift and outrun the cops, and "
        f"{g('threejs-punk-drive','Threejs-Punk Drive')} is a neon city at night in the rain where you drift for points. "
        f"<strong>Drift as a mode or a match</strong>: {g('simulator-gt-motorsport','Simulator GT Motorsport')} "
        f"lists Drift alongside Circuit, Short Race and Drag Race, {g('tracky-tracks','Tracky Tracks')} "
        f"drifts through mountains, cities and lakes, and {g('noob-vs-pro-drift-tag','Noob vs Pro : Drift Tag')} "
        "makes the car holding a bomb pass it to another player before the timer runs out. "
        f"And the odd ones out: {g('train-drift','Train Drift')} drifts locomotives, "
        f"{g('zombie-drive-drift','Zombie Drive Drift')} drifts through zombie-packed roads, and "
        f"{g('oiia-oiia-cat-drift-master','OIIA OIIA CAT Drift Master')} drifts with a cat, hitting snow piles and avoiding barriers.",
        "New to drifting? Start with a track game, where the slide is the whole point, then try a city "
        "game once holding the angle feels natural. "
        'For lap times see <a href="/racing/">racing games</a>, for open roads '
        '<a href="/driving/">driving games</a>, and for the opposite of speed '
        '<a href="/parking/">parking games</a>.'),
}

_MOBILE = ("Do they work on mobile?",
           "They are built for mouse and keyboard on desktop and have not been tested on touch screens, so some may not work on phones.")

QA = {
    "Drift": ("drift", [
        ("What is a drift game?",
         "A drift game is a driving game built around drifting: sliding a car sideways through corners "
         "while keeping control, instead of steering round them with full grip. Pocket Drift, Extreme "
         "Drift Racing and Drifting Mania are all about the slide itself."),
        ("Which drift games here are not about cars?",
         "Train Drift drifts locomotives, Zombie Drive Drift drifts through zombie-packed roads, and "
         "OIIA OIIA CAT Drift Master drifts with a cat. The rest are car games."),
        ("Are there drift games with an open world or a city?",
         "Yes. Drift Race in the Open World explores urban landscapes, Furious Speed has you outrun the "
         "cops, and Threejs-Punk Drive is set in a neon city at night in the rain."),
        ("Which drift game can I play against other players?",
         "Noob vs Pro : Drift Tag is described as a tag match: the car holding a bomb must pass it to "
         "another player before the timer runs out. Check each game's own menu for how joining works."),
    ]),
}


def _faq(label, pairs):
    first = (f"Are these {label} games free?",
             f"Yes. Every game on this page is free to play in your browser on Pixelsprout, with no download or account.")
    last = (f"How many {label} games are listed here?", f"This page lists {{count}} free {label} games you can open in your browser.")
    return [first] + pairs + [_MOBILE, last]


FAQ = {c: _faq(*v) for c, v in QA.items()}

META = {
    "Drift": "Play {count} free drift games in your browser: track and corner drifting, open-world city drift, snow drifting and drift tag. No download.",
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
        bad += [(cat, h) for h in re.findall(r'href="(/[^"]+/)"', html)
                if not h.startswith("/games/") and not os.path.exists(os.path.join(root, h.strip("/"), "index.html"))]
    bad += [(c, "no META") for c in INTRO if c not in META]
    if bad:
        raise SystemExit(f"genre_copy_20270101 validation failed: {bad}")
    return True
