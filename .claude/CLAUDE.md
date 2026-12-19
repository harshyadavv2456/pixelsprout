# SEO (claude-seo v3.0.0 installed)

Skills live in `.claude/skills/seo*`, agents in `.claude/agents/`.
Use `/seo audit https://www.playpixelsprout.com`, `/seo geo <url>` (AI search), `/seo schema <url>`, `/seo sitemap <url>`.
First run bootstraps its own Python venv (git-ignored). Weekly automation: `.github/workflows/seo-automation.yml`.
Priority: Google rankings + citations in ChatGPT / Perplexity / Gemini / Claude (keep robots.txt AI bots allowed, keep llms.txt current).
