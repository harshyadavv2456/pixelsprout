#!/usr/bin/env python3
"""Keep two archived-game URLs (200, indexable) as 'no longer available, play these instead' pages.
brawl-stars and poppy-playtime-chapter-4-safe-haven stay in excluded-games.json (never listed anywhere,
not in the sitemap) but are NOT noindexed: ChatGPT sends visitors to them. Idempotent; run: python3 unavailable_pages.py
"""
import html as H
import json
import os
import re

import site_shell as S

ROOT = S.ROOT
INDEXABLE_OVERRIDE = {"brawl-stars", "poppy-playtime-chapter-4-safe-haven"}

PAGES = {
    "brawl-stars": {
        "name": "Brawl Stars",
        "title": "Brawl Stars Browser Game: No Longer Available, Play These Instead | Pixelsprout",
        "desc": "The Brawl Stars browser game that was on this page is no longer available. Play these free arena, shooter and battle games on Pixelsprout instead, no download.",
        "h1": "Brawl Stars: no longer available here, play these instead",
        "lead": "The unofficial Brawl Stars browser arena that used to load on this page has been removed by its provider, so it no longer opens. It was never made by or affiliated with Supercell. These free browser games are the closest we have right now, and all of them load in the tab with no download.",
        "picks": ["brawlers-arena-battle-stars", "ace-brawl-battle-3d", "archers-io", "battlegrid-online-pvp-tank-battles",
                  "guardz-io", "diep-io", "sword-battle-io", "brawl-stars-2"],
        "guide": ("/guides/games-like-brawl-stars-browser/", "Games like Brawl Stars you can play in your browser"),
        "faq": [
            ("Can I still play Brawl Stars free online in my browser?",
             "Not on this page. The unofficial browser game that used to load here is no longer available. Pixelsprout has other free arena, shooter and battle games that open in the browser with no download."),
            ("Is this the official Brawl Stars by Supercell?",
             "No. The game that was here was an unofficial browser game from a third-party publisher that used the Brawl Stars name. It is not made by or affiliated with Supercell."),
            ("What can I play instead of Brawl Stars in a browser?",
             "Try Brawlers Arena Battle Stars, Ace Brawl Battle 3D, Archers.io or Guardz IO. They are free on Pixelsprout and open in the browser. Our guide to games like Brawl Stars has more."),
        ],
        "hub": ("/multiplayer/", "All multiplayer games"),
    },
    "poppy-playtime-chapter-4-safe-haven": {
        "name": "Poppy Playtime Chapter 4 Safe Haven",
        "title": "Poppy Playtime Chapter 4 Browser Game: No Longer Available, Play These Instead | Pixelsprout",
        "desc": "The Poppy Playtime Chapter 4 browser game that was on this page is no longer available. Play these free scary games with a similar mood on Pixelsprout instead, no download.",
        "h1": "Poppy Playtime Chapter 4: no longer available here, play these instead",
        "lead": "The browser game titled Poppy Playtime Chapter 4 Safe Haven that used to load on this page has been removed by its provider, so it no longer opens. Poppy Playtime is a separate game from Mob Entertainment. These free horror games on Pixelsprout are similar in mood, not copies, and all of them load in the tab with no download.",
        "picks": ["granny-house-escape", "scary-doll", "tralalero-tralala-creepy-brainrot", "floppa-scary-horror",
                  "scary-house-clown-evil", "poppy-it-playtime", "boo-scared-escape-from-backrooms", "the-house-2"],
        "guide": ("/guides/scary-games-like-poppy-playtime-browser/", "Scary games like Poppy Playtime you can play in a browser"),
        "faq": [
            ("Can I play Poppy Playtime Chapter 4 in a browser?",
             "Not on this page. The browser game that used to load here is no longer available, and Poppy Playtime is a separate game from Mob Entertainment. Pixelsprout has other free scary games that open in the browser with no download."),
            ("What are free browser games like Poppy Playtime?",
             "Try Granny House Escape or Scary Doll for stealth and a chaser, or Tralalero Tralala Creepy Brainrot and Floppa Scary Horror for something weirder. Our guide to scary games like Poppy Playtime has more."),
            ("Are these games the same as Poppy Playtime?",
             "No. They are separate games with a similar mood. Many have jump scares, so they suit teens and adults."),
        ],
        "hub": ("/horror/", "All horror games"),
    },
    "friday-night-funkin": {
        "name": "Friday Night Funkin'",
        "title": "Friday Night Funkin' Browser Game: Can't Load Here, Play These Rhythm Games Instead | Pixelsprout",
        "desc": "The official Friday Night Funkin' browser build can't load on this page. Play these free rhythm and music games on Pixelsprout instead, no download.",
        "h1": "Friday Night Funkin': can't load here, play these rhythm games instead",
        "lead": "Friday Night Funkin' is made by The Funkin' Crew (ninjamuffin99) and is free on itch.io. Its official browser build only runs on itch.io pages: when we embed it here, it sends the visitor to an itch.io anti-hotlink page instead of the game. We have not found another embeddable source we are allowed to use, so we are not hosting a copy. These free rhythm and music games on Pixelsprout open in the tab with no download.",
        "picks": ["fnf-house", "friday-night-funkin-pixelcrate", "fnf-music-clash", "jump-in-rhythm-to-the-hit-cat-disco",
                  "duet-cats-halloween-cat-music", "robot-band", "sprunki-horror"],
        "guide": None,
        "faq": [
            ("Can you play Friday Night Funkin' in a browser for free?",
             "Yes, on its creators' itch.io page, where the official browser build runs. It does not load when embedded on other sites, including this page, so Pixelsprout cannot show it here."),
            ("What games are like Friday Night Funkin'?",
             "Try FNF - House, Friday Night Funkin PixelCrate, FNF Music Clash or Jump in Rhythm to the Hit! Cat Disco. They are separate rhythm and music games, free on Pixelsprout with no download. The Music page lists more."),
            ("What kind of game is Friday Night Funkin'?",
             "Friday Night Funkin' is a music game where you hit arrows in time with the song. Find more in the Music section."),
        ],
        "hub": ("/music/", "All music games"),
    },
}


def _cards(slugs):
    cat = {g["slug"]: g for g in S.load_catalog()}
    out = []
    for i, s in enumerate(slugs):
        if s not in cat:
            raise SystemExit(f"pick not live in catalog: {s}")
        out.append(S.card(cat[s], show_meta=True, index=i))
    return "".join(out)


def _faq_ld(pairs):
    return json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]})


def build(slug, cfg):
    p = os.path.join(ROOT, "games", f"{slug}.html")
    t = open(p, encoding="utf-8").read()
    e = H.escape
    t = t.replace(S.NOINDEX_TAG + "\n", "").replace(S.NOINDEX_TAG, "")
    t = re.sub(r"<title>.*?</title>", f"<title>{e(cfg['title'])}</title>", t, count=1, flags=re.S)
    t = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(cfg["desc"], quote=True)}">', t, count=1)
    t = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(cfg["title"].replace(" | Pixelsprout", ""), quote=True)}">', t, count=1)
    t = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(cfg["desc"], quote=True)}">', t, count=1)
    # drop the VideoGame JSON-LD (nothing playable), rewrite FAQ JSON-LD
    t = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "VideoGame".*?</script>\n?', "", t, flags=re.S)
    t = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>',
               lambda m: '<script type="application/ld+json">' + _faq_ld(cfg["faq"]) + "</script>", t, flags=re.S)
    hub_href, hub_label = cfg["hub"]
    g_href, g_label = cfg["guide"] or cfg["hub"]
    panel = (
        '<section class="unavailable block" aria-labelledby="unavail-title">'
        f'<h1 class="block__title" id="unavail-title">{e(cfg["h1"])}</h1>'
        f'<p class="how-to">{e(cfg["lead"])}</p>'
        f'<p><a class="btn btn--primary" href="{g_href}">{e(g_label)}</a></p>'
        f'<h2 class="block__title">Play these instead</h2>'
        f'<div class="grid grid--genre">{_cards(cfg["picks"])}</div>'
        f'<p><a href="{hub_href}">{e(hub_label)}</a></p></section>')
    if '<div class="stage">' in t:
        t = re.sub(r'<div class="stage">.*?</iframe></div></div>', lambda m: panel, t, count=1, flags=re.S)
    if '<div class="game-bar">' in t:
        t = re.sub(r'<div class="game-bar">.*?(?=<aside)', "</div>\n", t, count=1, flags=re.S)
    # About + FAQ sections
    about = (f'<section class="game-about" aria-labelledby="about-title"><h2 id="about-title">About this page</h2>'
             f'<p class="how-to">{e(cfg["lead"])}</p>'
             f'<p class="last-updated">Last updated: 10 Dec 2026</p></section>')
    t = re.sub(r'<section class="game-about".*?</section>', lambda m: about, t, count=1, flags=re.S)
    faq_html = ('<section class="game-faq" aria-labelledby="game-faq-title"><h2 id="game-faq-title">FAQ</h2>' +
                "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in cfg["faq"]) + "</section>")
    if '<section class="game-faq"' in t:
        t = re.sub(r'<section class="game-faq".*?</section>', lambda m: faq_html, t, count=1, flags=re.S)
    else:
        t = t.replace("</section>\n<div class=\"ad ad--native", "</section>\n" + faq_html + "\n<div class=\"ad ad--native", 1)
    # per-game guides (all noindexed with the dead game): replace with the one live guide
    guides = (f'<section aria-labelledby="guides-title"><h2 class="block__title" id="guides-title">Guide</h2><ul class="link-list"><li><a href="{g_href}">'
              f'<span class="link-list__label">{e(g_label)}</span></a></li></ul></section>')
    t = re.sub(r'<section aria-labelledby="guides-title">.*?</section>', lambda m: guides, t, count=1, flags=re.S)
    t = re.sub(r'<p class="rd-note game-notice">.*?</p>\n?', "", t, count=1, flags=re.S)
    open(p, "w", encoding="utf-8", newline="\n").write(t)


if __name__ == "__main__":
    for s, c in PAGES.items():
        build(s, c)
        print("rebuilt", s)
