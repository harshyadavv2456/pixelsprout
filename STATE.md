# Pixelsprout state (update every run)  — last updated 2026-12-06 (initial)

## Baseline 2026-12-06 (30d; 7d in brackets)
- Sessions 4,233 [1,098]; users 3,771 [988]; pageviews 8,772 [2,221]; engagement rate 58.8% [61.7%]; avg engagement 2m47s [3m52s].
- Channels (30d): AI Assistant 2,932 (69%), Direct 855 (20%), Organic Social 360 (8%), Organic Search 41 (1%), Referral 18.
- AI source: ChatGPT ~all of it; Perplexity, Claude, Gemini, Copilot, Grok = 0.
- Western share of sessions 31%; top countries India, US, Sweden, Japan, Brazil, France.
- Google Search Console: ~0 clicks, positions mostly 36-97, impressions of 1-5 per query. Brand query 'pixelsprout' has 10 impressions at position 6.8. Google is barely sending traffic; indexing/ranking is the biggest unexploited lever.
- Ads (Adsterra, 7d): 1,100 impressions, 5 clicks, CPM $0.33.
- Retention latest cohort: D1 14%, D7 9%, D14 5%, D30 3%.
- Site: ~19.3k HTML pages (5.2k games, 14k guides of which ~8.4k noindex templates), sitemap 10.95k URLs, 0 critical SEO errors, ~3.5k indexable pages under 300 words (thin-content risk). Stack: static site on Vercel; generators in repo root and content-engine/.

## What works (evidence)
- ChatGPT recommends Pixelsprout: top AI landing pages /horror/ (hub, ~1,055 pv/30d), /games/brawl-stars.html, /, /soccer/, /guides/free-horror-games-browser-no-download/. Horror is the strongest cluster: The House 2 (333 pv, 248 users, long engagement), Scary Doll (235), Granny House Escape, Boo Scared, Escape From Work.
- Hub pages and curated 'best/free/no download' guides get cited. Hypothesis H1: AI assistants cite pages that answer a 'best X free browser games' question with a clear short list.

## What does not work / is unproven
- Social posts: 418 posts in 30d, only 135 with tracked visits, near-zero conversions or engagement; most Instagram/X posts get no tracked traffic.
- Google organic: not working yet (cause unknown; check indexing).

## Open questions
1. Why does Google show ~0 clicks: indexing, thin templated pages, or new-site trust? Infer from the report (impressions by page, which pages get any) and from on-site tests; do not ask the owner for external reports.
2. Which hub topics beyond horror does ChatGPT cite? Test /soccer/, /cooking/, /puzzle/ style hubs.
3. Do Perplexity/Gemini/Claude/Copilot send anything once pages are quotable and Bing-indexed (they lean on Bing)?
4. How to raise D1 retention and ad revenue per session.

## Dashboard requests (add to the dashboard report over time; ranked)
1. Gameplay events: game starts/plays per game, play sessions per user, play duration (the 'Game actions' column in the post pipeline is 0, so gameplays are not measured yet).
2. Search Console per-page data: clicks/impressions/position by landing page (not only top queries), and indexed vs not-indexed URL counts if available.
3. Per-landing-page sessions by channel (organic vs AI vs direct) for all pages, not only top 20.
4. Page speed / Core Web Vitals field data by template (game page, guide page, hub).
5. Returning-user rate and sessions per user; D1/D7 retention per landing page type.
6. Ad revenue per page type and per session; ad viewability.
7. AI-assistant referrals split by assistant with the cited landing pages (already present for ChatGPT; keep for others).
8. Bing/Copilot visibility data if obtainable.

## Owner needs (non-data; the owner decides)
- Network allowlist: sources needed for research may be blocked; unrestricted network would help daily blog research.
- Off-site: Reddit/YouTube/game-list mentions drive AI citations.
- Play notes (`played: true`) for games to unlock more factual content.

## Done log
- 2026-12-06 ff46fc25: 2 evergreen guides (Flash games, point-and-click). be8fa680: curated copy for 12 genre hubs (EXP-001). 

## Backlog (ranked, highest expected impact first)
0. Roll the curated-hub method out to remaining genres (see PLAYBOOK genre expansion list); then per-genre 'best of'/explainer guides.
1. Strengthen the pages ChatGPT already cites (/horror/, /soccer/, top guides): answer-first intros, freshness, internal links, ItemList schema. [not started]
2. Build more hub pages in the same format for the next-best demand clusters, driven by analytics. [not started]
3. Thin-content: upgrade or consolidate ~3.5k thin indexable pages starting with those with impressions/traffic. [not started]
4. Sitemap lastmod coverage (1.5% -> 100%), titles over 65 chars on guides, duplicate descriptions. [not started]
5. Retention/engagement: related-games and 'play next' modules on game pages with highest sessions. [not started]
