#!/usr/bin/env python3
"""
Adds every top-level page folder (genre pages, /all-games/, tool pages) to
sitemap.xml. Run right after generate-category-pages.py.

Also repairs entries written by the old version of this script on Windows,
where glob() returned "action\\" and produced URLs like /action\\/.
"""

import glob
import os
import re

import sitemap_sanitize

DOMAIN = "https://www.playpixelsprout.com"
SKIP = {"games", "assets", ".github", "api", "content-engine", "legacy-scripts", "node_modules", "qa", "qa-screenshots"}

with open("sitemap.xml", encoding="utf-8") as f:
    sitemap = f.read()

repaired = sitemap.count("\\/</loc>")
sitemap = sitemap.replace("\\/</loc>", "/</loc>")

slugs = sorted(
    os.path.basename(os.path.normpath(d)) for d in glob.glob("*/")
    if os.path.exists(os.path.join(d, "index.html"))
)
slugs = [s for s in slugs if s not in SKIP]

added = 0
for slug in slugs:
    if f"{DOMAIN}/{slug}/</loc>" not in sitemap and sitemap_sanitize.is_sitemap_ok(f"{DOMAIN}/{slug}/"):
        url = f"  <url><loc>{DOMAIN}/{slug}/</loc><priority>0.6</priority></url>\n"
        sitemap = sitemap.replace("</urlset>", url + "</urlset>")
        added += 1

# Drop repeated <url> entries for the same <loc>, keeping the first one.
seen = set()
kept = []
dupes = 0
for line in sitemap.splitlines(keepends=True):
    m = re.search(r"<url><loc>(.*?)</loc>", line)
    if m:
        if m.group(1) in seen:
            dupes += 1
            continue
        seen.add(m.group(1))
    kept.append(line)
sitemap = "".join(kept)

with open("sitemap.xml", "w", encoding="utf-8") as f:
    f.write(sitemap)

print(f"Added {added} page folders to sitemap.xml, repaired {repaired} malformed entries, removed {dupes} duplicates")

# Final pass (runs daily after every other writer): drop redirecting, noindex and
# non-self-canonical URLs so sitemap.xml only lists 200, indexable, self-canonical pages.
r = sitemap_sanitize.sanitize()
print(f"sitemap_sanitize: kept {r['kept']}, removed {sum(v for k, v in r.items() if k != 'kept')}")
