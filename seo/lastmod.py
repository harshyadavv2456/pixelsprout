#!/usr/bin/env python3
"""Set today's <lastmod> in sitemap.xml for pages whose CONTENT really changed (not for sitewide markup edits).
  python3 seo/lastmod.py /snake/ /guides/some-guide/ ..."""
import datetime
import os
import re
import sys

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sitemap.xml")
today = datetime.date.today().isoformat()
xml = open(PATH, encoding="utf-8").read()
n = 0
for p in sys.argv[1:]:
    loc = f"<loc>https://www.playpixelsprout.com{p}</loc>"
    if loc not in xml:
        print("not in sitemap:", p)
        continue
    xml = re.sub(re.escape(loc) + r"(<lastmod>[^<]*</lastmod>)?", f"{loc}<lastmod>{today}</lastmod>", xml, count=1)
    n += 1
open(PATH, "w", encoding="utf-8", newline="\n").write(xml)
print(n, "pages stamped", today)
