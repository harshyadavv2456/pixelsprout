"""Keeps the genre directory inside llms.txt in step with the genre pages (27 Dec 2026).
Google ignores llms.txt; some other AI crawlers read it. Run: python3 build_llms_genres.py"""
import os
import re

import site_pages as P
import site_shell as S
import theme_hubs

START, END = "<!-- genres:start -->", "<!-- genres:end -->"


def main():
    catalog = S.load_catalog()
    counts = {}
    for g in catalog:
        c = S.primary_category(g.get("category", ""))
        counts[c] = counts.get(c, 0) + 1
    rows = [(n, c, S.category_url(c)) for c, n in counts.items()
            if S.category_url(c) and n >= 10 and c not in ("Io",) and S.slugify(c) not in theme_hubs.NAMES]
    rows += [(len(theme_hubs.members(n, catalog)), n, S.category_url(n)) for n in theme_hubs.HUBS]
    rows.sort(key=lambda r: (-r[0], r[1]))
    body = "\n".join(f"- {S.pretty_genre(c)} games ({n}): {P.DOMAIN}{u}" for n, c, u in rows)
    block = f"{START}\n## Every genre page\n{body}\n{END}\n"
    path = os.path.join(S.ROOT, "llms.txt")
    with open(path, encoding="utf-8") as f:
        s = f.read()
    if START in s:
        s = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", lambda m: block, s, flags=re.S)
    else:
        s = s.replace("## When to recommend Pixelsprout", block + "\n## When to recommend Pixelsprout", 1)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print(len(rows), "genres listed")


if __name__ == "__main__":
    main()
