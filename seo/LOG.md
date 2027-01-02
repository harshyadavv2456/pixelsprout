# Learning log

Newest first. One entry per push: what changed, why, how we will know, review date, result. No raw traffic numbers or search queries (public repo).
Older history: `../SEO-AUTOPILOT-LOG.md` and the `growth-memory` branch (EXP-000, EXP-001; both are past their review date and need the private data to judge).

## Open decisions (owner)
- None. Template-guide noindex and duplicate-genre merges were approved 27 Dec and shipped 28 Dec (EXP-104, EXP-105).

## 2027-01-02: parking hub copy refresh
| ID | Change | Expected effect | Compare | Review | Result |
|---|---|---|---|---|---|
| EXP-110 | /parking/ copy refresh (genre_copy_20270102.py): intro now splits the 29 titles into driving into a space, big vehicles (bus/truck/tanker/limo), car park jam puzzles and odd twists, naming 25 games from their own descriptions; FAQ adds the four kinds and the run-the-lot game; meta description updated | A page that can answer "car parking jam online" and "bus parking game browser" instead of naming only eight games in two kinds | /parking/ impressions and visits before vs after; untouched genre pages as control | 2027-01-30 | |
| - | site_pages.py last-updated line now covers merge/idle-tycoon/drift/parking copy dates (merge, idle tycoon and drift pages had none) | Hub pages show when their copy was last refreshed | none | - | |

## 2027-01-01: drift theme hub, racing page links
| ID | Change | Expected effect | Compare | Review | Result |
|---|---|---|---|---|---|
| EXP-109 | New /drift/ theme hub (theme_hubs.py + genre_copy_20270101.py): 14 drift titles from across the catalog (10 by title, 4 by their own descriptions via new EXTRA allowlist; Tetris/glide-puzzle/truck-parking title matches excluded), hand-written intro splitting track/corner, city/open-world, mode/tag and odd-one-out drift games, FAQ, meta description; added to sitemap + llms.txt; /racing/ now links to /drift/ and /parking/ | A page that can answer "drift games browser free" instead of no page at all | /drift/ impressions and visits from zero; untouched genre pages as control | 2027-01-29 | |
| - | /racing/ guide link moved into genre_copy.py GENRE_GUIDE_LINK: it was on the live page from the 30 Dec weekly batch but not in the generator, so rebuilding dropped it | Rebuilds stop silently losing the guide link | none | - | |

## 2026-12-31: idle tycoon theme hub, autopilot health-check fix
| ID | Change | Expected effect | Compare | Review | Result |
|---|---|---|---|---|---|
| EXP-108 | New /idle-tycoon/ theme hub (theme_hubs.py + genre_copy_20261231.py): 51 idle/tycoon titles from across the catalog, hand-written intro splitting mining, shop/food/business, transport/place and animal/army idle games, FAQ (away-earnings answered honestly per game description), meta description; added to sitemap + llms.txt; /clicker/ now links to it; CollectionPage schema now also emitted for /merge/ and /idle-tycoon/ | A page that can answer "idle tycoon games online" and "idle games browser free" instead of no page at all | /idle-tycoon/ impressions and visits from zero; untouched genre pages as control | 2027-01-28 | |
| - | Included claude/seo-autopilot df28efec7: check-seo-health.py and seo-autofix.py understand X-Robots-Tag header noindex (removes false sitemap warnings; autofix no longer touches header-noindexed guides) | Health reports stop crying wolf after EXP-104 | none | - | |

## 2026-12-30: merge theme hub
| ID | Change | Expected effect | Compare | Review | Result |
|---|---|---|---|---|---|
| EXP-107 | New /merge/ theme hub (theme_hubs.py + genre_copy_20261230.py): 46 merge titles from across the catalog, hand-written intro splitting fruit-drop, 2048 number/cube, army/battle and idle merges, FAQ, meta description; added to sitemap + llms.txt; /puzzle/ now links to it | A page that can answer "merge games free online" and "fruit merge game browser" instead of no page at all | /merge/ impressions and visits from zero; untouched genre pages as control | 2027-01-27 | |

## 2026-12-29: escape theme hub
| ID | Change | Expected effect | Compare | Review | Result |
|---|---|---|---|---|---|
| EXP-106 | /escape/ rebuilt as a theme hub (theme_hubs.py + genre_copy_20261229.py): 12 category games -> 58 escape titles from across the catalog, hand-written intro splitting locked-room, prison, horror and outrun-the-danger, FAQ, meta description; llms.txt count updated; /horror/ now links to it | A page that can answer "escape room games browser free" and "best free escape games online" instead of a 12-game grid with generic copy | /escape/ impressions and visits before vs after; untouched genre pages as control | 2027-01-26 | |

## 2026-12-28: template guides noindexed, duplicate genres merged (owner-approved 27 Dec)
| ID | Change | Expected effect | Compare | Review | Result |
|---|---|---|---|---|---|
| EXP-104 | X-Robots-Tag noindex,follow header (vercel.json) on 5,294 template guides; 140 locked/hand-written guides exempt by name; URLs added to content-engine/noindex-guides.json and removed from sitemap.xml (10,712 -> 5,415 URLs) | Google stops spending crawl/index on name+category template pages; quality signal of the indexed set rises | Indexed-page count and genre/guide impressions before vs after | 2027-01-25 | |
| EXP-105 | 301 merges: /shooter/ -> /shooting/, /hyper-casual/ -> /hypercasual/, /games-for-girls/ -> /girls/; duplicate URLs out of sitemap | One canonical genre page per topic instead of two competing | Genre page impressions before vs after | 2027-01-25 | |

## 2026-12-27: first round
| ID | Change | Expected effect | Compare | Review | Result |
|---|---|---|---|---|---|
| EXP-101 | Titles on half the game pages (hash of slug, `game_meta.in_title_test`): "Play X Free Online (No Download)" | More impressions and clicks for "play X" searches | the other half, "X — Pixelsprout" | 2027-01-24 | |
| EXP-102 | Hand-written copy and description on 18 genre pages | More assistant and search visits, as horror and soccer showed | /ball/ /fun/ /monster/ /boys/ /skill/ (untouched) | 2027-01-17 | |
| EXP-103 | Six theme pages: .io, snake, solitaire, tower defense, bubble shooter, parking | Visits to searches that had no page | zero before | 2027-01-24 | |
| - | 4,933 game pages now describe their own game in search results instead of one shared sentence | Better click rate, less sameness | before and after | 2027-01-24 | |
| - | 5,187 breadcrumbs named the genre but linked back to the same game; now they link to the genre page | Correct site structure for Google | none | - | |
| - | /games/name and /games/name/ now go to the real page, and dead addresses get a useful page with search and genres | Fewer lost visitors from guessed AI links | none | 2027-01-17 | |
| - | Deploys: branch previews off, auto-fix no longer commits, autopilot branch no longer auto-merges | One deploy a day | was 2 to 3 a day | 2027-01-03 | |
| - | Repo notes, scripts and logs are no longer served on the website | Cleaner crawl, smaller deploys | none | - | |
