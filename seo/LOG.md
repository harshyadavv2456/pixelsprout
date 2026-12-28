# Learning log

Newest first. One entry per push: what changed, why, how we will know, review date, result. No raw traffic numbers or search queries (public repo).
Older history: `../SEO-AUTOPILOT-LOG.md` and the `growth-memory` branch (EXP-000, EXP-001; both are past their review date and need the private data to judge).

## Open decisions (owner)
- **Template guides.** 5,294 indexable guides (tips, controls, beginner guide, FAQ, games like X) for about 1,080 games came from a model that knew only each game's name and category.
  That is about half of everything in the sitemap. Guides for the 25 games rewritten from real play, originals and hand-written guides are not in that count. Recommended: noindex the 5,294, keep them live, and bring a game's guides back when rewritten from play. One command does it: `seo/noindex_template_guides.py`. Not done; waiting for a yes.
- Merge the three duplicate genre pages (shooter, hyper-casual, games-for-girls).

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
