"""10 Dec 2026 hub refresh: Horror FAQs, Cooking / Zombie / Soccer hub pattern (lede, intro, FAQ, guide link).
Only titles and categories are described, plus play notes already on the Horror hub (18 Nov and 12 Nov 2026)."""

LAST_UPDATED = {"Horror": "10 Dec 2026", "Cooking": "10 Dec 2026", "Zombie": "10 Dec 2026", "Soccer": "10 Dec 2026"}


def g(slug, name):
    return f'<a href="/games/{slug}.html">{name}</a>'


def _intro(heading, paras):
    return f'<section class="genre-intro block"><h2 class="block__title">{heading}</h2>' + "".join(f"<p>{p}</p>" for p in paras) + "</section>"


INTRO = {
    "Horror": _intro("Free horror games in your browser", [
        "Pixelsprout's horror games are short, free and open in a browser tab with no download. You will find "
        f"<strong>escape-the-house stealth games</strong> ({g('granny-house-escape','Granny House Escape')}, {g('scary-doll','Scary Doll')}, {g('dr-psycho-hospital-escape','Dr. Psycho - Hospital Escape')}), "
        f"<strong>creepy point-and-click mysteries</strong> ({g('the-house-2','The House 2')}, {g('exhibit-of-sorrows','Exhibit of Sorrows')}) and <strong>horror shooters</strong> "
        f"({g('horror-sniper-clown-ghost','Horror Sniper Clown Ghost')}). Some have jump scares, so they suit teens and adults. Tip: use headphones and full screen.",
        'Looking for something like Poppy Playtime? Poppy Playtime is a separate game and the version we had is no longer available; see <a href="/guides/scary-games-like-poppy-playtime-browser/">scary games like Poppy Playtime you can play in a browser</a>. '
        f'For yellow-hallway escapes such as {g("boo-scared-escape-from-backrooms","Boo Scared? Escape from Backrooms")}, see <a href="/guides/free-backrooms-games-browser-no-download/">free Backrooms games in your browser</a>. '
        'All 58 escape games on the site, scary and not, are collected on the <a href="/escape/">escape games page</a>.']),
    "Cooking": _intro("Free cooking games in your browser", [
        "Cooking games on Pixelsprout are free, open in a browser tab and need no download or account. By title, the shelf includes "
        f"<strong>race-the-clock kitchens</strong> ({g('cooking-madness','Cooking Madness')}, {g('kitchen-king-rush','Kitchen King Rush')}, {g('cooking-fast-4-steak','Cooking Fast 4: Steak')}), "
        f"<strong>restaurant builders</strong> ({g('restaurant-tycoon','Restaurant Tycoon')}), <strong>food puzzles</strong> ({g('cook-it-3d','Cook it 3D')}) and "
        f"<strong>sweet and drink shops</strong> ({g('ice-cream-fever-cooking-game','Ice Cream Fever - Cooking Game')}, {g('big-donuts-mania','Big Donuts Mania')}, {g('bakery-chefs-shop','Bakery Chefs Shop')}, {g('speedy-bartender','Speedy Bartender')}).",
        "A few games on this shelf are not about cooking at all and are only filed here by the catalog, so check the title before you open one. "
        'For picks sorted by play style, read <a href="/guides/free-cooking-games-online-no-download/">the best free cooking games online, no download</a>.']),
    "Zombie": _intro("Free zombie games in your browser", [
        "Zombie games on Pixelsprout are free, run in a browser tab and need no download or account. By title, the shelf includes "
        f"<strong>shooters</strong> ({g('city-of-the-dead-zombie-shooter','City of the Dead Zombie Shooter')}, {g('survive-the-zombies','Survive the Zombies')}, {g('zombie-reaper-shooter','Zombie Reaper Shooter')}, {g('bowmastery-zombies','Bowmastery - Zombies!')}), "
        f"<strong>defense games</strong> ({g('zombie-auto-defense','Zombie Auto Defense')}, {g('nubiks-build-a-defense-vs-zombies','Nubiks Build a Defense vs Zombies')}), "
        f"<strong>survival games</strong> ({g('zombie-den-the-lone-survivor','Zombie Den: The Lone Survivor')}, {g('zombie-apocalypse','Zombie Apocalypse')}, {g('quarantine-zombies','Quarantine Zombies')}) and "
        f"<strong>driving and running games</strong> ({g('zombie-drive-drift','Zombie Drive Drift')}, {g('zombie-runner','Zombie Runner')}).",
        "Many have gunfire or monsters, so they suit teens and adults more than young kids. "
        'For picks sorted by play style, read <a href="/guides/free-zombie-games-browser-no-download/">the best free zombie games in your browser, no download</a>.']),
    "Soccer": _intro("Free soccer games in your browser", [
        "Soccer here is mostly quick-match and skill-shot games. By title the shelf includes "
        f"<strong>penalties and free kicks</strong> ({g('shoot-up-penalty-kicks','Shoot Up Penalty Kicks')}, {g('penalty-challenge','Penalty Challenge')}, "
        f"{g('power-free-kick','Power Free Kick')}, {g('euro-freekick-frenzy','Euro Freekick Frenzy')}, {g('curve-kick','Curve Kick')}), "
        f"<strong>head-soccer matches</strong> ({g('head-soccer-2026','Head Soccer 2026')}, {g('head-soccer-2022','Head Soccer 2022')}, {g('anime-headball','Anime Headball')}), "
        f"<strong>tournament and career games</strong> ({g('football-stars-championship','Football Stars Championship')}, {g('footballer-of-the-year','Footballer of the Year')}) and "
        f"<strong>3D arena games</strong> ({g('goal-arena-3d','Goal Arena 3D')}). Looking for other sports? Try the <a href=\"/sports/\">sports page</a>.",
        'For picks sorted by play style, read <a href="/guides/free-soccer-games-online-no-download/">the best free soccer games to play online, no download</a>.']),
}

GUIDE = {
    "Cooking": ("Read our guide to the best free cooking games online", "/guides/free-cooking-games-online-no-download/"),
    "Zombie": ("Read our guide to the best free zombie games in your browser", "/guides/free-zombie-games-browser-no-download/"),
    "Soccer": ("Read our guide to the best free soccer games online", "/guides/free-soccer-games-online-no-download/"),
}

FAQ_ADD = {
    "Horror": [
        ("Are there horror games like Poppy Playtime in a browser?",
         "Poppy Playtime is a separate game and the version we had is no longer available. For a similar mood, try the stealth-escape games Granny House Escape and Scary Doll. Our guide to scary games like Poppy Playtime lists more."),
        ("What are the scariest free browser horror games?",
         "That depends on what scares you. For being chased in the dark, start with Scary Doll or Granny House Escape; for a slow, creepy mystery, try The House 2. We list titles and our own play notes, not scare ratings."),
        ("Are there free Backrooms games with no download?",
         "Yes. Boo Scared? Escape from Backrooms is on this page and opens in the browser with no download. Our Backrooms guide lists the other Backrooms-style games on Pixelsprout."),
    ],
    "Cooking": [
        ("What are the best free cooking games to play online?",
         "For a classic race-the-clock kitchen, start with Cooking Madness or Kitchen King Rush. To build a restaurant over time, try Restaurant Tycoon, and for a quick food puzzle, try Cook it 3D. All are free in your browser."),
        ("Are there cooking games with no download?",
         "Yes. Every cooking game on this page opens in your browser tab with no download and no account."),
        ("Are all the games on this page about cooking?",
         "Not all. A few titles on this shelf, such as Cookie Clicker: Clicker Games, are filed here by the catalog but are not cooking games, so check the title first."),
    ],
    "Zombie": [
        ("What are the best free zombie games to play in a browser?",
         "For shooting, try City of the Dead Zombie Shooter or Survive the Zombies. For defense, try Zombie Auto Defense. For survival, try Zombie Den: The Lone Survivor. All run free in your browser."),
        ("Are there zombie games with no download?",
         "Yes. Every zombie game on this page opens in your browser tab with no download and no account."),
        ("Are these zombie games OK for kids?",
         "Many involve guns or monsters and suit teens and adults better. We have not assigned age ratings, so check a game before a child plays it."),
    ],
    "Soccer": [
        ("What are the best free soccer games to play online?",
         "For a quick head-to-head match, try Head Soccer 2026. For penalties and free kicks, try Penalty Challenge or Power Free Kick. All are free in your browser with no download."),
        ("Can I play soccer games with no download?",
         "Yes. Every soccer game on this page opens in your browser tab with no download and no account."),
    ],
}


def apply(intro_html, faq, guide_link):
    for k, v in INTRO.items():
        intro_html[k] = v
    for k, v in FAQ_ADD.items():
        faq[k] = list(faq.get(k, [])) + v
    guide_link.update(GUIDE)
