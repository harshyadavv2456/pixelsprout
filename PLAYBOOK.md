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
## Genre expansion strategy (owner direction 2026-12-06)
Horror is only 16 of ~5,190 games (145 category labels, 50+ real genre hubs). It is established; do NOT keep centering new work on it. Grow every genre: Puzzle 670, Arcade 506, Hypercasual 453, Adventure 294, Action 247, Sports 244, Kids 218, Shooting 186, Clicker 176, Racing 150, Casual 133, Girls 97, Animal 80, Strategy 71, and the smaller hubs (Platformer, Fighting, Simulation, Board, Soccer, Cooking, Escape, Math, Trivia, Brain, Driving, Zombie, Tanks, Music, Dinosaur, Monster, Stickman, Retro, Two-Player ...).
Why it works: the hubs AI assistants cite (/horror/, /soccer/) are the ones with curated copy; most other hubs had one generic intro and the same 4 FAQs. Method (done for 12 genres on 2026-12-06): genre-specific intro naming real catalog titles by sub-type, genre-specific FAQ, guide link, CollectionPage schema, all in `genre_copy.py` (validate() checks links) wired through site_pages.py; regenerate with `site_pages.build_category_pages(catalog, only={slugs})`. Catalog facts only: game pages have NO per-game descriptions, so describe sub-types by title and never claim gameplay.
Next for genres: Adventure, Action, Hypercasual, Girls, Animal, Cooking, Escape, Math, Trivia, Brain, Driving, Zombie, Tanks, Music, Dinosaur, Monster, Stickman, Retro, Two-Player, Multiplayer, Basketball, Skill, Ball, Runner, Match-3, Drawing, Educational and others with 12+ games; then deepen each hub with a hand-written 'best of' guide per genre with a distinct search intent. Blog/AEO topics must spread across genres (genre explainers, how-it-works, history, 'what is X' definitions with fetched sources), tied to catalog titles only where facts are verified.
Measure per hub: sessions to /<genre>/ and AI-assistant landings from the dashboard; compare curated hubs vs untouched hubs (control) after 14 days.

## Data policy (owner instruction, 2026-12-06)
The analytics dashboard report is the ONLY data source. Never ask the owner for Search Console exports, indexing reports or any other third-party data, and do not tell them to go use other tools. Work with what the report contains. When data you need is missing, add it to `Dashboard requests` in STATE.md (ranked by value, with the exact field/table wanted); the owner will add fields over time and the report will grow. Re-check the report each run for newly added sections and use them.

## Targets (owner ambition: 2-3x weekly growth in visits and gameplays, very engaged users, "super big" by mid-2027)
- Track weekly: sessions, users, pageviews, gameplay events (when the dashboard provides them), engaged sessions, avg engagement time, D1/D7 retention, share of sessions from outside India/China, AI-assistant sessions, organic search sessions, ad clicks/revenue per session.
- Be honest about the math: 2x per week compounded is about 4,000x in 12 weeks and cannot be sustained; 7d sessions were 1,098 with +27% vs the prior week at baseline. Treat 2-3x as the stretch ambition, do not fake it, and never break the guardrails to chase it (no spam, no near-duplicate page floods, no fake traffic, no engagement baiting that harms users; those would get the site demoted or the ad account banned and would reduce growth).
- Maximize the growth RATE and its compounding: find the one or two levers that currently move the numbers, push them harder, and report the weekly multiple (this week / last week) for each metric in every final message and in metrics.csv.
- Concentration risk: ~69% of sessions come from one AI assistant (ChatGPT). Diversify deliberately: make pages quotable and fast for all assistants and search engines, grow direct/returning visitors (retention, 'play next' modules, collections, new-game freshness), and make every landing page lead into more gameplay (engagement, related games, session depth).
- Engagement is the metric that makes growth stick: raise pages per session, plays per session and D1 retention with on-site improvements (related games, 'play next', collections, faster load, clearer controls) in addition to traffic work.

