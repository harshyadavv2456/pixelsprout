"""Hand-written, genre-specific copy for category hubs (added 2026-12-06).

Rules for editing this file (same standard as the Horror hub):
  * Describe sub-types by what the game TITLES say. Do not claim gameplay, scores, ratings or that we played
    a game; the catalog has no per-game descriptions. Game links must exist in the catalog (validate() checks).
  * No numbers in intro copy (counts change); FAQ answers may use {count}.
  * Each genre must say something specific to that genre; do not reuse sentences across genres.
Consumed by site_pages.py (CATEGORY_INTRO_HTML / CATEGORY_FAQ / CATEGORY_GUIDE_LINK).
"""
import re

UPDATED = "2026-12-06"


def g(slug, name):
    return f'<a href="/games/{slug}.html">{name}</a>'


def intro(heading, paragraphs):
    body = "".join(f"<p>{p}</p>" for p in paragraphs)
    return f'<section class="genre-intro block"><h2 class="block__title">{heading}</h2>{body}</section>'


GENRE_INTRO = {
    "Puzzle": intro("Free puzzle games in your browser", [
        "A puzzle game asks you to solve a problem rather than react quickly, and this is the biggest genre on Pixelsprout. "
        f"By title, the shelf includes <strong>merge games</strong> ({g('gravity-merge','Gravity Merge')}, {g('brainrot-merge','Brainrot Merge')}, "
        f"{g('coin-merge-machine','Coin Merge Machine')}), <strong>falling-block games</strong> ("
        f"{g('blocks-puzzle','Blocks Puzzle')}), <strong>line and connect puzzles</strong> ({g('draw-to-home-draw-the-line','Draw to Home - Draw the Line')}, "
        f"{g('dot-link-puzzle-connect-the-dots','Dot Link Puzzle - Connect the Dots')}), <strong>sorting puzzles</strong> ({g('happy-color-sort-puzzle','Happy Color Sort Puzzle')}) "
        f"and logic classics such as {g('explainable-minesweeper','Explainable Minesweeper')} and {g('dungeon-chess','Dungeon Chess')}. "
        'All the merge titles from across the catalog are collected on the <a href="/merge/">merge games</a> page.']),
    "Arcade": intro("Free arcade games in your browser", [
        "Arcade games are built for short sessions and quick restarts. Going by their titles, Pixelsprout's arcade shelf mixes "
        f"<strong>one-tap flyers and droppers</strong> ({g('flying-bat','Flying Bat')}, {g('flying-triangle','Flying Triangle')}, {g('cat-drop','Cat Drop')}), "
        f"<strong>space and shooter arcades</strong> ({g('galaxy-wars','Galaxy Wars')}, {g('captain-space','Captain Space')}, {g('invaders-destruction','Invaders Destruction')}), "
        f"<strong>retro throwbacks</strong> ({g('super-retro-ping-pong','Super Retro Ping-Pong')}) and <strong>block and mining runs</strong> "
        f"({g('blockminer-run','Blockminer Run')}, {g('stone-miner-idle','Stone Miner Idle')}). Pick one, play a few rounds, and move on if it is not for you."]),
    "Sports": intro("Free sports games in your browser", [
        "The sports shelf covers many games in one place. By title you will find <strong>football and soccer</strong> "
        f"({g('football-tournament','Football Tournament')}, {g('soccer-score','Soccer Score')}, {g('goal-quest','Goal Quest')}), <strong>basketball</strong> "
        f"({g('basketball-kings-2024','Basketball Kings 2024')}), <strong>bat, racket and cue sports</strong> "
        f"({g('gully-cricket','Gully Cricket')}, {g('tennis-open-2022','Tennis Open 2022')}, {g('pool-mania','Pool Mania')}), <strong>target sports</strong> "
        f"({g('golf-challenge','Golf Challenge')}, {g('darts-pro-multiplayer','Darts Pro Multiplayer')}, {g('bowling-challenge','Bowling Challenge')}) and "
        f"<strong>winter and board sports</strong> ({g('ski-king','Ski King')}, {g('snowboard-king-2024','Snowboard King 2024')}, {g('skateboard-challenge','Skateboard Challenge')}). "
        'For one sport in depth, open the <a href="/soccer/">soccer</a> or <a href="/basketball/">basketball</a> pages.']),
    "Racing": intro("Free racing games in your browser", [
        "Racing on Pixelsprout is not only lap times. By title, the shelf includes <strong>circuit and rally racing</strong> "
        f"({g('formula-car-racing-game','Formula Car Racing Game')}, {g('rally-championship-2','Rally Championship 2')}, {g('nitro-racing','Nitro Racing')}), "
        f"<strong>highway and traffic runs</strong> ({g('highway-car-traffic-racer','Highway Car Traffic Racer')}, {g('traffic-driving-car-simulation','Traffic Driving Car Simulation')}), "
        f"<strong>parking challenges</strong> ({g('real-car-parking-3d','Real Car Parking 3D')}, {g('handbrake-parking','Handbrake Parking')}) and "
        f"<strong>crash and destruction games</strong> ({g('max-crusher-crazy-destruction-and-car-crashes','Max Crusher Crazy Destruction and Car Crashes')}). "
        'All the drift titles from across the catalog are collected on the <a href="/drift/">drift games</a> page, '
        'and the slow end of driving is on the <a href="/parking/">parking games</a> page. '
        'More wheels are on the <a href="/driving/">driving</a> and <a href="/car/">car</a> pages.']),
    "Clicker": intro("Free clicker and idle games in your browser", [
        "Clicker games turn simple taps into a growing number, then let you spend it on upgrades. In the catalog you will find "
        f"<strong>idle tycoons</strong> ({g('cash-tycoon','Cash Tycoon')}, {g('idle-space-miner-tycoon','Idle Space Miner Tycoon')}), "
        f"<strong>evolve-and-collect clickers</strong> ({g('evolution-clicker','Evolution Clicker')}, {g('mini-dino-clicker','Mini Dino Clicker')}, {g('fish-clicker','Fish Clicker')}), "
        f"<strong>animal and food clickers</strong> ({g('dog-clicker','Dog Clicker')}, {g('icecream-clicker','IceCream Clicker')}) and "
        f"<strong>whack and pop games</strong> ({g('sprunki-whack-a-mole','Sprunki Whack A Mole')}, {g('sprunki-pop-it','Sprunki Pop It')}). They suit a spare few minutes.",
        'All the idle and tycoon titles from across the catalog are collected on the <a href="/idle-tycoon/">idle tycoon games</a> page.']),
    "Strategy": intro("Free strategy games in your browser", [
        "Strategy games reward planning over reflexes. By title, this shelf leans toward <strong>tower defense</strong> "
        f"({g('tower-defense-the-last-realm','Tower Defense - The Last Realm')}, {g('defend-the-castle','Defend the Castle')}, {g('base-defense','Base Defense')}, "
        f"{g('cursed-treasure-2','Cursed Treasure 2')}), <strong>building and management</strong> ({g('city-building','City Building')}, {g('kiddie-farmers','Kiddie Farmers')}, "
        f"{g('my-auto-service','My Auto Service')}), <strong>idle strategy</strong> ({g('idle-robots','Idle Robots')}, {g('idle-destroyer','Idle Destroyer')}) and "
        f"<strong>army and war games</strong> ({g('knight-wars','Knight Wars')}, {g('star-battles','Star Battles')}).",
        'Every tower defense title is on one page: <a href="/tower-defense/">tower defense games</a>.']),
    "Shooting": intro("Free shooting games in your browser", [
        "Shooting games on Pixelsprout run from quick target practice to long defense runs. By title you can start with "
        f"<strong>zombie shooters</strong> ({g('kill-the-zombies-game','Kill the Zombies Game')}, {g('zombie-fortress','Zombie Fortress')}, {g('boomer-zombie','Boomer Zombie')}), "
        f"<strong>air and space shooters</strong> ({g('space-fighter','Space Fighter')}, {g('air-fighter','Air Fighter')}, {g('air-war','Air War')}, {g('air-attack','Air Attack')}), "
        f"<strong>western duels</strong> ({g('cowboy-showdown','Cowboy Showdown')}, {g('cowboy-s-shooter',"Cowboy's Shooter")}) and "
        f"<strong>range-style games</strong> ({g('3d-shooting-gallery','3D Shooting Gallery')}). Some titles mention zombies or combat, so check the game first for younger players."]),
    "Platformer": intro("Free platformer games in your browser", [
        "Platformers are about timing jumps and reading the level. The shelf includes a fan-made Scratch remake of "
        f"{g('getting-over-it','Getting Over It')} (see our <a href=\"/guides/getting-over-it-scratch-vs-original/\">remake vs original guide</a>), "
        f"<strong>runner-style jumpers</strong> ({g('pet-runner-dinosaur-jump','Pet Runner - Dinosaur Jump')}, {g('mighty-run','Mighty Run')}), "
        f"<strong>knight and hero adventures</strong> ({g('armored-knight','Armored Knight')}, {g('frog-adventure-the-hero-journey','Frog Adventure The Hero Journey')}) and "
        f"games whose titles promise a hard time, like {g('rage-maze-troll-hardest-platformer','Rage Maze Troll Hardest Platformer')}."]),
    "Fighting": intro("Free fighting games in your browser", [
        "Fighting games put you in a one-on-one or arena brawl. By title, Pixelsprout's fighting shelf includes "
        f"<strong>stickman fighters</strong> ({g('stickman-blast','Stickman Blast')}, {g('stickman-war-multiplayer','Stickman War Multiplayer')}), "
        f"<strong>martial arts and boxing-style games</strong> ({g('kung-fu-gym-fighting','Kung Fu Gym Fighting')}, {g('mma-fighter-simulator','MMA Fighter Simulator')}), "
        f"<strong>arena and gladiator games</strong> ({g('gladiator-fights','Gladiator Fights')}, {g('fighting-vehicles-arena','Fighting Vehicles Arena')}) and "
        f"<strong>duels</strong> ({g('monster-duelist','Monster Duelist')}, {g('superhero-fighting-game','Superhero Fighting Game')})."]),
    "Board": intro("Free board and card games in your browser", [
        "These are the tabletop classics, playable without setting up a board. By title you can find "
        f"<strong>solitaire</strong> ({g('klondike-solitaire','Klondike Solitaire')}, {g('spider-solitaire','Spider Solitaire')}), "
        f"<strong>mahjong</strong> ({g('mahjong-mania','Mahjong Mania')}), <strong>dice and race games</strong> ({g('ludo-king-dice-club','Ludo King Dice Club')}, {g('ludo','Ludo')}), "
        f"<strong>dominoes</strong> ({g('domino-legend','Domino legend')}, {g('domino-block','Domino Block')}) and <strong>strategy classics</strong> "
        f"({g('chess-challenges','Chess Challenges')}, {g('double-checkers','Double Checkers')}, {g('classic-backgammon','Classic Backgammon')}, {g('noob-reversi','Noob Reversi')}, {g('noob-gomoku','Noob Gomoku')}). "
        'For card games you play alone, open <a href="/solitaire/">solitaire games</a>. Want a friend to join? See <a href="/two-player/">two-player games</a>.']),
    "Soccer": intro("Free soccer games in your browser", [
        "Soccer here is mostly quick-match and skill-shot games. By title the shelf includes "
        f"<strong>penalties and free kicks</strong> ({g('shoot-up-penalty-kicks','Shoot Up Penalty Kicks')}, {g('penalty-challenge','Penalty Challenge')}, "
        f"{g('power-free-kick','Power Free Kick')}, {g('euro-freekick-frenzy','Euro Freekick Frenzy')}, {g('curve-kick','Curve Kick')}), "
        f"<strong>head-soccer matches</strong> ({g('head-soccer-2026','Head Soccer 2026')}, {g('head-soccer-2022','Head Soccer 2022')}, {g('anime-headball','Anime Headball')}), "
        f"<strong>tournament and career games</strong> ({g('football-stars-championship','Football Stars Championship')}, {g('footballer-of-the-year','Footballer of the Year')}) and "
        f"<strong>3D arena games</strong> ({g('goal-arena-3d','Goal Arena 3D')}). Looking for other sports? Try the <a href=\"/sports/\">sports page</a>."]),
    "Simulation": intro("Free simulation games in your browser", [
        "Simulation games let you run a job or a small business. By title, the shelf includes <strong>shop and tycoon games</strong> "
        f"({g('supermarket-simulator','Supermarket Simulator')}, {g('pixels-supermarket-simulator','Pixels Supermarket Simulator')}, {g('cinema-empire-idle-tycoon','Cinema Empire Idle Tycoon')}), "
        f"<strong>vehicle and driving jobs</strong> ({g('moscow-metro-driver-3d','Moscow Metro Driver 3D')}, {g('emergency-ambulance-driving-game','Emergency Ambulance Driving Game')}, "
        f"{g('truck-simulator-power-slider','Truck Simulator Power Slider')}, {g('offroad-4x4-driving-simulator','OffRoad 4x4 Driving Simulator')}), "
        f"<strong>craft and workshop games</strong> ({g('woodturning-simulator','Woodturning Simulator')}, {g('blade-forge-3d','Blade Forge 3D')}, {g('car-mechanic-simulator-2025','Car Mechanic Simulator 2025')}) and "
        f"<strong>space and pet simulators</strong> ({g('spaceflight-simulator','Spaceflight Simulator')}, {g('pixel-cat-simulator-my-pets','Pixel Cat Simulator My Pets')})."]),
}

STD = [
    ("Are these {g} games free?", "Yes. Every {g} game on this page is free to play in your browser on Pixelsprout, with no download or account."),
    ("Do they work on mobile?", "They are built for mouse and keyboard on desktop and have not been tested on touch screens, so some may not work on phones."),
    ("How many {g} games are listed here?", "This page lists {count} free {g} games you can open in your browser."),
]

GENRE_QA = {
    "Puzzle": ("puzzle", [
        ("What is a puzzle game?", "A puzzle game asks you to solve a problem, such as matching, merging, sorting, connecting or finding a path, instead of testing how fast you react."),
        ("What kinds of puzzle games can I play here?", "By title: merge games, falling-block games, line and connect puzzles, sorting puzzles and logic classics. The intro above names examples of each."),
    ]),
    "Arcade": ("arcade", [
        ("What is an arcade game?", "An arcade game is a short, score-focused game you can pick up and restart quickly. On Pixelsprout that means one-tap flyers, space shooters, retro games and block runs."),
        ("Which arcade game should I try first?", "Pick by mood from the intro above: a one-tap flyer such as Flying Bat for a quick round, or Galaxy Wars if you want a space-shooter feel. We list titles, not ratings."),
    ]),
    "Sports": ("sports", [
        ("Which sports can I play?", "By title, the page includes football and soccer, basketball, cricket, tennis, pool, golf, darts, bowling, skiing, snowboarding, skateboarding and boxing."),
        ("Where are the soccer and basketball games?", "Open the soccer or basketball pages for those sports on their own; they are linked in the intro above."),
    ]),
    "Racing": ("racing", [
        ("Are all racing games here about winning races?", "No. By title, some are parking challenges, traffic runs or crash games rather than races."),
        ("Where can I find more car and driving games?", "The driving and car pages, linked in the intro above, list more vehicle games. Drift games and parking games have their own pages too, also linked above."),
    ]),
    "Clicker": ("clicker", [
        ("What is a clicker game?", "A clicker or idle game turns simple taps or clicks into a growing number, then lets you spend it on upgrades so the number grows faster."),
        ("Do clicker games need long sessions?", "Not necessarily. They are built to be played in short bursts, and many titles here are described as idle or tycoon games by their names."),
    ]),
    "Strategy": ("strategy", [
        ("What is a strategy game?", "A strategy game rewards planning, such as where to place defenses, how to spend resources or when to upgrade, more than fast reflexes."),
        ("Are there tower defense games here?", "Yes. Several titles are tower defense games by name, including Tower Defense - The Last Realm, Defend the Castle and Cursed Treasure 2."),
    ]),
    "Shooting": ("shooting", [
        ("What types of shooting games are here?", "By title: zombie shooters, air and space shooters, western duels and range-style games. The intro above names examples."),
        ("Are these shooting games suitable for children?", "Some titles mention zombies or combat. We have not assigned age ratings, so check a game before a child plays it."),
    ]),
    "Platformer": ("platformer", [
        ("What is a platformer?", "A platformer is a game about running and jumping across platforms and obstacles, where timing and positioning matter most."),
        ("Is the Getting Over It game here the original?", "No. The page hosts a fan-made Scratch remake by griffpatch, not the original game by Bennett Foddy. Our remake vs original guide explains the difference."),
    ]),
    "Fighting": ("fighting", [
        ("What kinds of fighting games are here?", "By title: stickman fighters, martial arts and boxing-style games, arena and gladiator games, and duels."),
        ("Can I play fighting games with a friend?", "Some titles are named as multiplayer, such as Stickman War Multiplayer. For two on one keyboard, browse the two-player page."),
    ]),
    "Board": ("board and card", [
        ("Which board and card games are here?", "By title: solitaire, mahjong, ludo, dominoes, chess, checkers, backgammon, reversi and gomoku."),
        ("Can I play board games with a friend?", "Some titles are named as multiplayer or online, such as Domino Online Multiplayer and Straight 4 Multiplayer. The two-player page lists more."),
    ]),
    "Soccer": ("soccer", [
        ("What types of soccer games are here?", "By title: penalty and free-kick games, head-soccer matches, tournament and career games, and 3D arena games."),
        ("Are there other sports games?", "Yes. The sports page lists basketball, cricket, tennis, golf and more."),
    ]),
    "Simulation": ("simulation", [
        ("What is a simulation game?", "A simulation game lets you run a job, vehicle or small business, such as a shop or a workshop, rather than follow a fixed story."),
        ("Which simulation game should I try first?", "Pick by interest from the intro above: shop and tycoon games, vehicle jobs, craft games or space and pet simulators. We list titles, not ratings."),
    ]),
}


def faq_for(cat):
    label, qa = GENRE_QA[cat]
    std = [(q.replace("{g}", label), a.replace("{g}", label)) for q, a in STD]
    return [std[0]] + qa + std[1:]


GENRE_FAQ = {c: faq_for(c) for c in GENRE_QA}

GENRE_GUIDE_LINK = {
    "Arcade": ("Read our guide to free arcade games with no download", "/guides/free-arcade-games-online-no-download/"),
    "Casual": ("Read our guide to free casual games with no download", "/guides/free-casual-games-online-no-download/"),
    "Kids": ("Read our guide to free kids games with no download", "/guides/free-kids-games-online-no-download/"),
    "Clicker": ("Read our guide to free clicker games with no download", "/guides/clicker-games-free-online-no-download/"),
    "Escape": ("Read our guide to browser escape games with no download", "/guides/escape-games-browser-no-download/"),
    "Platformer": ("Read our guide to keyboard platformer games online", "/guides/keyboard-platformer-games-online/"),
    "Stickman": ("Read our guide to free stickman games online", "/guides/stickman-games-free-online-no-download/"),
    "Two-Player": ("Read our guide to free games to play with friends", "/guides/free-games-to-play-with-friends-online-no-download/"),
    # 1 Jan 2027: this link was on the live /racing/ page (30 Dec weekly batch) but not in
    # the generator, so a rebuild dropped it. It lives here now.
    "Racing": ("Read our guide to free racing games online, no download", "/guides/free-racing-games-online-no-download/"),
}


def apply(intro_html, faq, guide_link):
    intro_html.update(GENRE_INTRO)
    faq.update(GENRE_FAQ)
    guide_link.update({k: v for k, v in GENRE_GUIDE_LINK.items() if k not in guide_link})


def validate(catalog_slugs, root):
    """Raise if any linked game is missing from the catalog or any guide link has no page."""
    import os
    bad = []
    for cat, html in GENRE_INTRO.items():
        for slug in re.findall(r'href="/games/([^"]+)\.html"', html):
            if slug not in catalog_slugs:
                bad.append((cat, slug))
    for cat, (_, href) in GENRE_GUIDE_LINK.items():
        if not os.path.exists(os.path.join(root, href.strip("/"), "index.html")):
            bad.append((cat, href))
    for cat, html in GENRE_INTRO.items():
        for href in re.findall(r'href="(/(?:guides/[^"]+|[a-z-]+)/)"', html):
            if not os.path.exists(os.path.join(root, href.strip("/"), "index.html")):
                bad.append((cat, href))
    if bad:
        raise SystemExit(f"genre_copy validation failed: {bad}")
    return True
