#!/usr/bin/env python3
"""10 Dec 2026: 'Last updated' line + how-it-plays text on four thin AI-cited game pages. Text restates only what
each game's own description says (no tested-controls claims). Idempotent."""
import os, re
import site_shell as S

NOTES = {
    "restaurant-tycoon": ("How it plays: the game's own description says you start with a small kitchen and grow a restaurant floor by floor, hiring managers and upgrading kitchens and the elevator. We have not tested the controls on every device. For more kitchen games, see our <a href=\"/guides/free-cooking-games-online-no-download/\">guide to free cooking games</a>."),
    "passenger-airplane-flight-3d": ("How it plays: the game's own description lists a World Map mode, a Flight Training mode, joystick controls, 1x, 2x and 3x speed, six camera views and three weather types. We have not confirmed how the controls respond on every device. For more, see our <a href=\"/guides/free-simulator-games-browser-no-download/\">guide to free simulator games</a>."),
    "buckshot-roulette": ("How it plays: the game's own description calls it a turn-based shooting game where each round has a set number of live shells and blanks. This is a browser game from a third-party publisher, not the original Buckshot Roulette. We have not tested the controls on every device. See <a href=\"/guides/buckshot-roulette-browser-free-similar-games/\">Buckshot Roulette in your browser and similar games</a>."),
    "friday-night-funkin": ("How it plays: you hit arrows in time with the music, as the game's own description says. We have not tested the controls on every device. If the game does not load for you, try the <a href=\"/music/\">Music</a> page for other rhythm games."),
}

for slug, note in NOTES.items():
    p = os.path.join(S.ROOT, "games", f"{slug}.html")
    t = open(p, encoding="utf-8").read()
    if "<!--ps:notes-->" in t:
        continue
    block = f'<!--ps:notes--><p class="how-to-play">{note}</p><p class="last-updated">Last updated: 10 Dec 2026</p><!--/ps:notes-->\n'
    t, n = re.subn(r'(<div class="facts">)', lambda m: block + m.group(1), t, count=1)
    assert n == 1, slug
    open(p, "w", encoding="utf-8", newline="\n").write(t)
    print("noted", slug)
