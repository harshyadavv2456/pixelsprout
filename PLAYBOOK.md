# Pixelsprout growth playbook (read first, every run)

Mission: make Pixelsprout the biggest browser-gaming destination possible by compounding what the data shows works.
This branch (`growth-memory`) is the system's long-term memory. It is NOT deployed. Sessions start with no memory, so
read STATE.md and metrics.csv first and update them last. Never put the analytics key or any secret in this branch (the repo may be public).

## Operating loop (every run, any task)
1. READ memory: PLAYBOOK.md, STATE.md, metrics.csv, experiments.md.
2. MEASURE: pull the dashboard report (7d and 30d). Append one row to metrics.csv (date, sessions, ai_sessions, chatgpt, organic_search, gsc_clicks, gsc_impressions, western_share, engagement_rate, ad_clicks, notes).
3. EVALUATE past experiments: for each experiment in experiments.md with status `running` and age >= its review window, compare the target page/cluster metrics vs its baseline and a control (similar pages untouched). Mark `won`, `lost` or `inconclusive` with the numbers. Small samples (<30 sessions) are inconclusive, say so; do not claim causation from tiny numbers.
4. LEARN: update STATE.md `What works`, `What does not`, `Open questions` with evidence (numbers, dates, commit hashes).
5. DECIDE: choose the next actions by expected impact = (traffic/impression potential x evidence it works) / effort. Double down on winners (extend the pattern to similar pages, more depth, more internal links), stop or revert losers, run 1-3 new small experiments per day with a written hypothesis, metric, baseline and review date.
6. ACT: ship improvements to the site (see authority), verify with the safety gate, push to main.
7. RECORD: update experiments.md, STATE.md, metrics.csv; commit and push this branch (`git push origin growth-memory`, never force). Keep files concise; prune old detail into one-line summaries so they stay readable.

## Authority (owner granted maximum latitude, 2026-12-06)
Any on-site improvement that grows qualified traffic: new content hubs and guides, rewriting weak pages, schema/AEO work, internal-link architecture, new landing pages for demand seen in analytics (including game categories, 'best of' and 'how to' pages), performance work, llms.txt and discovery files, sitemap strategy, UX changes that raise engagement or ad revenue per session, new tools or interactive pages that earn links. You may also improve this playbook and the scheduled tasks' behaviour; record why.
## Hard guardrails (do not cross even with maximum latitude)
- Truth: never fabricate gameplay, ratings, players, tests, quotes, stats or prizes; never imply we played a game unless play notes with `played: true` exist; external facts need a source you actually fetched and read.
- Quality: no scaled near-duplicate pages (Google scaled-content abuse); publish only pages with a distinct search intent and real value. Fewer, better pages beat many thin ones.
- Safety: never delete pages or data; never remove noindex outside the documented rules; never touch ad code, ad placement policy, tracking or analytics keys without the owner; no cloaking, hidden text, link schemes, fake reviews or paid-link tricks; don't copy third-party content; respect trademarks (no brand imitation) and game developers' credit.
- Process: push to main only after `python3 -I check-seo-health.py` exits 0 and sitemap parses; small, revertable commits (subject prefix 'SEO daily:', 'Blog daily:' or 'Growth:'); `git pull --rebase origin main` before pushing; never force-push; if blocked, report plainly.
- Privacy: never write the analytics URL/key or personal data into repo, commits or site.
- Network: the sandbox allowlist limits hosts; if a needed host is blocked, record it under Owner needs in STATE.md rather than working around it.
## Things only the owner can do (surface these in the final message, ranked by impact)
Google Search Console page-indexing review, Bing Webmaster, off-site presence (Reddit, YouTube, game lists, press), play notes for games, ad network decisions, domain/hosting changes.
