# SEO autopilot log

## 2026-12-20
- Measured: 19,334 pages, 0 critical, 3,656 indexable pages under 300 words, 28 titles >80 chars, sitemap valid (10,706 URLs).
- Fixed: remaining long titles trimmed (colon-subtitle form).
- Finding: ~2,400 game pages sit at 275-299 words (boilerplate-driven, right at the threshold); padding them would be filler, so no bulk copy was written. Real per-game facts (controls, tips) are needed before adding content; do not invent them.
- Next: add genuine FAQ/controls only where the game's real controls are verifiable; review duplicate descriptions; check Search Console once connected.

## 2026-12-21
- Measured: 0 critical; 4 titles >80 chars left (long game names, left as-is); sitemap valid (10,706 URLs).
- Fixed: 16 more long titles trimmed.
- Checked: the 9 "duplicate meta description" warnings are false positives (each description names its own game; the checker's normalisation merges them). The 1 sitemap gap is a redirected URL, correctly excluded.
- Still open: ~3,650 pages under 300 words (mostly game pages at 275-299 words); needs verified per-game facts, not filler.
- Next: connect Search Console data when available; target new guides at real queries.

## 2026-12-22
- Measured: 0 critical; only known non-issues remain (4 long game-name titles, 9 false-positive duplicate descriptions, 1 redirected URL outside the sitemap). Autofix found 0 files to change. Sitemap valid, 10,706 URLs; llms.txt matches ("5,000+ free games", 5,212 game pages).
- Infra: GitHub daily auto-fix fired 4x on its own in the last 36h (all success); weekly job also ran (success). Claude routine fired and pushed 3 days running.
- Open: ~3,650 thin pages need verified per-game facts; Search Console data not connected.

## 2026-12-23
- Measured: 0 critical, no new issues; autofix found 0 files to change; live sitemap 200. Same known non-issues as 12-22.
- Open: thin pages need verified per-game facts; Search Console data not connected.

## 2026-12-24
- Measured: 0 critical, no new issues; autofix found 0 files to change; live sitemap 200.
- Open: thin pages need verified per-game facts; Search Console data not connected.

## 2026-12-25
- Measured: 0 critical, no new issues; autofix found 0 files to change; live sitemap 200.
- Open: thin pages need verified per-game facts; Search Console data not connected.

## 2026-12-26 .. 2026-12-30 (5 queued runs handled together)
- Found: a separate "SEO daily" automation on main noindexed 5,294 template guides via X-Robots-Tag in vercel.json and trimmed sitemap.xml to 5,416 URLs, added genre pages and theme hubs. Live sitemap 200, 0 critical.
- Fixed: check-seo-health.py and seo-autofix.py now understand header-based noindex (vercel.json), removing 5,295 false "missing from sitemap" warnings. True indexable thin pages: 2,225 (was reported 3,656).
- Remaining: 1 long title, 1 long description, 1 redirected URL outside the sitemap (all intentional/minor).
- Open: thin game pages need verified per-game facts; Search Console data not connected.
