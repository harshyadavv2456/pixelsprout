"""2 Jan 2027: hand-written copy refresh for the Parking theme hub (see theme_hubs.py).

Parking has had a theme hub since 27 Dec 2026, but its copy named only eight
games in two kinds. The 29 listed titles split into four kinds, from their
titles and each game's own published description: driving into a space, big
vehicles (bus, truck, tanker, limo), jam/unblock puzzles, and odd twists
(drawing a path, running the lot, dodging police). Search checks on 2 Jan
2027 for "car parking jam game online" and "bus parking game browser" showed
small sites winning by explaining the jam puzzle order and naming bus
parking directly, so the refresh does both. No ratings, scores or player
counts. validate() checks links.
META is the page's meta description ({count} is filled in).
"""
import re

UPDATED = "2027-01-02"
UPDATED_TEXT = "2 Jan 2027"


def g(slug, name):
    return f'<a href="/games/{slug}.html">{name}</a>'


def _intro(heading, *paras):
    return (f'<section class="genre-intro block"><h2 class="block__title">{heading}</h2>'
            + "".join(f"<p>{p}</p>" for p in paras) + "</section>")


INTRO = {
    "Parking": _intro("Free parking games in your browser",
        "Parking games split into kinds that play nothing alike, so pick by the kind you want. "
        f"<strong>Driving into a space</strong> is the classic kind: steer and reverse without hitting anything in "
        f"{g('real-car-parking-3d','Real Car Parking 3D')}, {g('perfect-car-parking','Perfect Car Parking')}, "
        f"{g('car-parking-master-3d','Car Parking Master 3D')}, {g('park-the-cars','Park the Cars')} and "
        f"{g('dr-parking-2','Dr. Parking 2')}, or learn it as a lesson in {g('parking-master-school','Parking Master School')}. "
        f"{g('car-park-simulator','Car Park Simulator')} strings its spaces into 72 levels, and "
        f"{g('drive-and-park-master','Drive and Park Master')} makes you find the spot in busy streets first. "
        f"<strong>Big vehicles</strong> are the same skill with a longer wheelbase: {g('school-bus-3d-parking','School Bus 3D Parking')} "
        f"and {g('busparking','BusParking')} park buses, {g('truck-parking-game','Truck Parking Game')} parks a cargo truck "
        f"(its page lists the arrow keys), {g('oil-tanker-truck-parking-game','Oil Tanker Truck Parking Game')} adds a tanker trailer, "
        f"and {g('classic-limo-car-parking','Classic Limo Car Parking')} threads a limo through tight lots. "
        f"<strong>Car park jam puzzles</strong> are not driving at all: the lot is packed and you move cars in the right order to free them. "
        f"{g('car-parking-jam','Car Parking Jam')}, {g('unpark-me','Unpark Me')}, {g('parking-solution','Parking Solution')} and "
        f"{g('sort-my-parking-area','Sort my Parking Area')} clear the jam, {g('parking-jam-escape','Parking Jam Escape')} frees a yellow bank van "
        f"with no time limit, {g('my-parking-lot','My Parking Lot')} uses drag controls, and "
        f"{g('parking-order-ultimate','Parking Order Ultimate')} parks cars in sequence instead. "
        f"And the odd ones out: {g('parking-line','Parking Line')} has you draw the path to the space, "
        f"{g('parking-lot','Parking Lot')} has you run and expand the lot itself, {g('handbrake-parking','Handbrake Parking')} "
        f"auto-pilots toward the spot while you time the stop, {g('gt-burnout-parking-simulator','GT Burnout Parking Simulator')} "
        f"mixes drifting into parking, and {g('car-chase-parking','Car Chase Parking')} adds police cars to dodge.",
        "Not sure where to start? A jam puzzle is the calmest first game, a car space is the classic test, "
        "and a bus or truck is the same test made harder by size. "
        'For speed instead of precision see <a href="/racing/">racing games</a> and '
        '<a href="/drift/">drift games</a>, and for more jam-style thinking see '
        '<a href="/puzzle/">puzzle games</a>.'),
}

_MOBILE = ("Do they work on mobile?",
           "They are built for mouse and keyboard on desktop and have not been tested on touch screens, so some may not work on phones.")

QA = {
    "Parking": ("parking", [
        ("What types of parking games are there?",
         "Four kinds are listed here: driving a car into a space, parking big vehicles such as buses and trucks, "
         "car park jam puzzles where you move cars in the right order to free them, and twists such as drawing "
         "the path or running the lot."),
        ("Which parking games are puzzles, not driving?",
         "Car Parking Jam, Unpark Me, Parking Jam Escape, Parking Solution, Sort my Parking Area, My Parking Lot "
         "and Parking Order Ultimate. Parking Jam Escape has no time limit and frees a yellow bank van."),
        ("Can I park a bus or a truck?",
         "Yes. School Bus 3D Parking and BusParking park buses, Truck Parking Game parks a cargo truck, and "
         "Oil Tanker Truck Parking Game adds a tanker trailer."),
        ("Which parking game is about running the car park?",
         "Parking Lot, where you build and expand the lot, hire staff and upgrade facilities instead of driving."),
    ]),
}


def _faq(label, pairs):
    first = (f"Are these {label} games free?",
             f"Yes. Every game on this page is free to play in your browser on Pixelsprout, with no download or account.")
    last = (f"How many {label} games are listed here?", f"This page lists {{count}} free {label} games you can open in your browser.")
    return [first] + pairs + [_MOBILE, last]


FAQ = {c: _faq(*v) for c, v in QA.items()}

META = {
    "Parking": "Play {count} free parking games in your browser: 3D car parking, bus and truck parking, and car park jam puzzles. No download.",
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
        raise SystemExit(f"genre_copy_20270102 validation failed: {bad}")
    return True
