"""Builds /404.html, the page visitors get for a dead or mistyped address (27 Dec 2026).
AI assistants and old links often send people to addresses that do not exist; this keeps them on the site.
Vercel serves it with a real 404 status, and it is noindex. Run: python3 build_404.py"""
import json
import os

import site_shell as S
import theme_hubs

GENRES = ["Puzzle", "Action", "Arcade", "Adventure", "Racing", "Sports", "Shooting", "Horror", "Multiplayer", "Two-Player",
          "Kids", "Clicker", "Platformer", "Strategy", "Board"]


def build():
    catalog = S.load_catalog()
    by_slug = {g["slug"]: g for g in catalog}
    with open(os.path.join(S.ROOT, "popular-games.json"), encoding="utf-8") as f:
        popular = [by_slug[x["slug"]] for x in json.load(f)["games"] if x["slug"] in by_slug][:12]
    links = [(S.pretty_genre(g), S.category_url(g)) for g in GENRES] + [(n, S.category_url(n)) for n in theme_hubs.HUBS]
    chips = "".join(f'<a class="chip" href="{u}"><span class="dot" style="--dot:{S.genre_color(n)}"></span>{S.esc(n)}</a>'
                    for n, u in links if u)
    head = S.head("Page not found | Pixelsprout", "This page does not exist. Search 5,000+ free browser games or pick a genre.",
                  meta_extra='<meta name="robots" content="noindex,follow">')
    main = f"""<header class="page-head">
<p class="eyebrow">Page not found</p>
<h1 class="page-title">We can't find that page</h1>
<p class="page-lede">The address may be mistyped, or the game may have been taken down by its maker. Search for it, or pick something below.</p>
<p><button class="btn btn--primary" type="button" data-search-open>{S.icon("search")}<span>Search every game</span></button> <a class="btn btn--ghost" href="/all-games/">All games A–Z</a></p>
</header>
<section class="related-genres" aria-labelledby="nf-genres"><h2 class="section-title" id="nf-genres">Pick a genre</h2><div class="chips">{chips}</div></section>
<section class="block" aria-labelledby="nf-popular"><h2 class="block__title" id="nf-popular">Often played</h2><div class="grid grid--genre">{"".join(S.card(g) for g in popular)}</div></section>"""
    doc = S.page(head, main, body_attrs='class="category-page" data-page="404"', total_games=len(catalog))
    with open(os.path.join(S.ROOT, "404.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)


if __name__ == "__main__":
    build()
    print("built 404.html")
