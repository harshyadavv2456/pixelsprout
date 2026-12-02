#!/usr/bin/env python3
"""
Refresh the homepage "Gameplay Shorts" shelf from @Playpixelsprout's public YouTube RSS feed.
- Fetches https://www.youtube.com/feeds/videos.xml?channel_id=UCn2DZlF_8y3rvLZUvD80mSg
- Matches each Short to a live Pixelsprout game page when possible
- Writes assets/youtube-shorts.json (static fallback, zero client CORS)
- Refreshes assets/youtube-shorts.json and re-stamps the lazy (scroll-triggered)
  Gameplay Shorts placeholder into index.html. Cards are not in first-paint HTML;
  a YouTube iframe is created only after a visitor clicks a card.
"""
import html as h
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.abspath(__file__))
CHANNEL_ID = "UCn2DZlF_8y3rvLZUvD80mSg"
RSS_URL = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
JSON_OUT = os.path.join(ROOT, "assets", "youtube-shorts.json")
INDEX_HTML = os.path.join(ROOT, "index.html")
GAMES_INDEX = os.path.join(ROOT, "games-index.json")

# Explicit high-confidence title keyword -> (slug, display title)
KEYWORD_MAP = [
    (r"protect my dog|draw nothing|did the roof hold|5 lines,\s*5 fails|2 seconds from safe", "protect-my-dog", "Protect My Dog"),
    (r"falling dummy|brutal fall|worst fall|damage without falling", "falling-dummy", "Falling Dummy"),
    (r"granny watch|granny house|granny vs", "granny-house-escape", "Granny House Escape"),
    (r"scare watch|the house 2|house 2", "the-house-2", "The House 2"),
    (r"scary doll", "scary-doll", "Scary Doll"),
    (r"backrooms", "boo-scared-escape-from-backrooms", "Boo Scared? Escape from Backrooms"),
    (r"slope racing|138m on run", "slope-racing-3d", "Slope Racing 3D"),
    (r"getting over it", "getting-over-it", "Getting Over It"),
    (r"bottle flip|0 on the table", "bottle-flip-game", "Bottle Flip Game"),
    (r"books tower|book 11 hold", "books-tower", "Books Tower"),
    (r"escape from work|worst glitch in a browser game", "escape-from-work", "Escape From Work"),
    (r"geometrical dash|attempt 1 vs attempt", "geometrical-dash", "Geometrical Dash"),
    (r"stack ball crash", "stack-ball-crash", "Stack Ball Crash"),
]


def load_games_lookup():
    if not os.path.exists(GAMES_INDEX):
        return []
    try:
        data = json.load(open(GAMES_INDEX, encoding="utf-8"))
        items = data if isinstance(data, list) else data.get("games", [])
        out = []
        for g in items:
            title = (g.get("title") or g.get("name") or "").strip()
            slug = (g.get("slug") or "").strip()
            if title and slug and len(title) >= 5:
                out.append((title.lower(), slug, title))
        out.sort(key=lambda x: len(x[0]), reverse=True)
        return out
    except Exception:
        return []


def match_game(title, games_lookup):
    low = title.lower()
    for pat, slug, gname in KEYWORD_MAP:
        if re.search(pat, low):
            if os.path.exists(os.path.join(ROOT, "games", f"{slug}.html")):
                return f"/games/{slug}.html", gname
    for g_low, slug, gname in games_lookup:
        if g_low in low and os.path.exists(os.path.join(ROOT, "games", f"{slug}.html")):
            return f"/games/{slug}.html", gname
    return "", ""


def fetch_shorts(limit=12):
    req = urllib.request.Request(RSS_URL, headers={"User-Agent": "Mozilla/5.0"})
    rss = urllib.request.urlopen(req, timeout=15).read()
    root = ET.fromstring(rss)
    ns = {
        "atom": "http://www.w3.org/2005/Atom",
        "yt": "http://www.youtube.com/xml/schemas/2015",
    }
    games_lookup = load_games_lookup()
    items = []
    for entry in root.findall("atom:entry", ns)[:limit]:
        vid_el = entry.find("yt:videoId", ns)
        title_el = entry.find("atom:title", ns)
        pub_el = entry.find("atom:published", ns)
        if vid_el is None or not vid_el.text:
            continue
        vid = vid_el.text.strip()
        raw_title = (title_el.text or "").strip() if title_el is not None else "Pixelsprout Gameplay"
        clean_title = re.sub(r"\s*#shorts\b", "", raw_title, flags=re.I).strip() or raw_title
        pub = (pub_el.text or "")[:10] if pub_el is not None else ""
        game_url, game_title = match_game(clean_title, games_lookup)
        items.append({
            "id": vid,
            "title": clean_title,
            "published": pub,
            "thumb": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
            "url": f"https://www.youtube.com/shorts/{vid}",
            "gameUrl": game_url,
            "gameTitle": game_title,
        })
    return items


def render_shelf(items):
    import home_shorts
    return home_shorts.render_shelf(items)



def main():
    try:
        items = fetch_shorts(limit=12)
    except Exception as e:
        print(f"RSS fetch failed ({e}); keeping existing fallback if present.", file=sys.stderr)
        if os.path.exists(JSON_OUT):
            items = json.load(open(JSON_OUT, encoding="utf-8"))
        else:
            return 1

    if not items:
        print("No Shorts returned from RSS.", file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(JSON_OUT), exist_ok=True)
    with open(JSON_OUT, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    print(f"Wrote {len(items)} Shorts to {JSON_OUT}")

    txt = open(INDEX_HTML, encoding="utf-8").read()
    txt = re.sub(r"<!--ps:yt-shorts-shelf-->.*?<!--/ps:yt-shorts-shelf-->\n?", "", txt, flags=re.S)
    shelf = render_shelf(items)
    assert "</main>" in txt, "No </main> in index.html"
    txt = txt.replace("</main>", shelf + "\n</main>", 1)
    with open(INDEX_HTML, "w", encoding="utf-8") as f:
        f.write(txt)
    print(f"Updated {INDEX_HTML} with {len(items)}-card Gameplay Shorts shelf.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
