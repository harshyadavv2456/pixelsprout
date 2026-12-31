"""31 Dec 2026: hand-written copy for the Idle Tycoon theme hub (see theme_hubs.py).

51 titles across the catalog are idle or tycoon games but there was no
/idle-tycoon/ page, so "idle tycoon games online" and "idle games browser
free" had nothing to land on. Kinds come from game titles and each game's
own published description, never from play we have not done. Offline or
away earnings are claimed only where a game's own description says so.
No ratings, scores or player counts. validate() checks links.
META is the page's meta description ({count} is filled in).
"""
import re

UPDATED = "2026-12-31"
UPDATED_TEXT = "31 Dec 2026"


def g(slug, name):
    return f'<a href="/games/{slug}.html">{name}</a>'


def _intro(heading, *paras):
    return (f'<section class="genre-intro block"><h2 class="block__title">{heading}</h2>'
            + "".join(f"<p>{p}</p>" for p in paras) + "</section>")


INTRO = {
    "Idle Tycoon": _intro("Free idle and tycoon games in your browser",
        "Idle and tycoon games run on one loop: earn, spend the earnings on upgrades and helpers, "
        "and the next round earns faster. What changes is the empire you are building. "
        f"<strong>Mining idle games</strong> turn clicks into a mine that runs itself "
        f"({g('stone-miner-idle','Stone Miner Idle')}, {g('idle-gold-miner','Idle Gold Miner')}, "
        f"{g('idle-space-miner-tycoon','Idle Space Miner Tycoon')}, "
        f"{g('merge-mine-idle-clicker','Merge Mine - Idle Clicker')}, which merges tools for more power). "
        f"<strong>Shop, food and business tycoons</strong> grow one small place into an empire: a cinema "
        f"({g('cinema-empire-idle-tycoon','Cinema Empire Idle Tycoon')}), a supermarket "
        f"({g('supermarket-empire-tycoon','Supermarket Empire Tycoon')}, "
        f"{g('my-idle-mart-empire-tycoon','My Idle Mart Empire Tycoon')}), a restaurant "
        f"({g('restaurant-tycoon','Restaurant Tycoon')}, {g('idle-restaurant-game','Idle Restaurant Game')}), "
        f"a bank ({g('idle-bank','Idle Bank')}) or a tech startup "
        f"({g('silicon-valley-idle-tycoon','Silicon Valley - Idle Tycoon')}). "
        f"<strong>Transport and place tycoons</strong> put you in charge of somewhere busy: an airport "
        f"({g('airport-master-plane-tycoon','Airport Master Plane Tycoon')}, "
        f"{g('taxi-empire-airport-tycoon','Taxi Empire - Airport Tycoon')}), a cargo port "
        f"({g('harbor-master-container-tycoon','Harbor Master Container Tycoon')}), a shipyard "
        f"({g('shipbuilding-tycoon','Shipbuilding Tycoon')}) or a bus station "
        f"({g('terminal-master-bus-tycoon','Terminal Master - Bus Tycoon')}). And some skip business "
        f"altogether: <strong>animal idle games</strong> ({g('idle-zoo','Idle Zoo')}, "
        f"{g('idle-cat-town-clicker','Idle Cat Town Clicker')}, "
        f"{g('noob-s-chicken-farm-tycoon',"Noob's Chicken Farm Tycoon")}) and "
        f"<strong>army and defense idle games</strong> ({g('noob-army-tycoon','Noob Army Tycoon')}, "
        f"{g('idle-military-base-army-tycoon','Idle Military Base. Army Tycoon')}, "
        f"{g('zombie-idle-defense','Zombie Idle Defense')}, {g('polygun-idle-td','PolyGun: Idle TD')}).",
        "Not sure where to start? Pick the empire, not the mechanics: mining for the classic "
        "click-upgrade-automate loop, a shop or restaurant if you like watching a place fill up, "
        "an airport or port if you want staff and vehicles to manage. "
        'For more in that direction see <a href="/clicker/">clicker games</a>, '
        '<a href="/simulation/">simulation games</a> and <a href="/merge/">merge games</a>.'),
}

_MOBILE = ("Do they work on mobile?",
           "They are built for mouse and keyboard on desktop and have not been tested on touch screens, so some may not work on phones.")

QA = {
    "Idle Tycoon": ("idle tycoon", [
        ("What is an idle tycoon game?",
         "An idle tycoon game is a business game where what you build keeps earning for you: you click or tap to earn at first, spend the earnings on upgrades, staff and automation, and each round earns faster than the last. Stone Miner Idle does it with a mine, Cinema Empire Idle Tycoon with a cinema, and Airport Master Plane Tycoon with an airport."),
        ("Do these games keep earning while I am away?",
         "Some say so in their own descriptions and some do not, so check the game you pick. Idle Gold Miner says its automated processes earn even offline, Idle Zoo says your zoo thrives in your absence, and Idle Cat Town Clicker says your city flourishes while you are away. We have not tested away earnings ourselves, so treat those as the games' own claims."),
        ("Which idle games here are mining games?",
         "Stone Miner Idle, Idle Gold Miner, Idle Space Miner Tycoon and Merge Mine - Idle Clicker. Merge Mine adds merging: you combine tools to make stronger ones."),
        ("Which tycoon games here are about running a business?",
         "Cinema Empire Idle Tycoon (a cinema), Supermarket Empire Tycoon and My Idle Mart Empire Tycoon (shops), Restaurant Tycoon and Idle Restaurant Game (restaurants), Idle Bank (a bank), Silicon Valley - Idle Tycoon (a tech startup) and Fitness Club Tycoon (a gym)."),
    ]),
}


def _faq(label, pairs):
    first = (f"Are these {label} games free?",
             f"Yes. Every game on this page is free to play in your browser on Pixelsprout, with no download or account.")
    last = (f"How many {label} games are listed here?", f"This page lists {{count}} free {label} games you can open in your browser.")
    return [first] + pairs + [_MOBILE, last]


FAQ = {c: _faq(*v) for c, v in QA.items()}

META = {
    "Idle Tycoon": "Play {count} free idle and tycoon games in your browser: mining idle games, shop and restaurant tycoons, airport and army empires. No download.",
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
        raise SystemExit(f"genre_copy_20261231 validation failed: {bad}")
    return True
