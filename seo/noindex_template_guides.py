#!/usr/bin/env python3
"""Hide the auto-written template guides from search engines. RUN --apply ONLY AFTER THE OWNER SAYS YES (see seo/LOG.md).

They stay live and linked; they get noindex,follow and leave sitemap.xml. Kept indexable: hand-written guides, guides for
Pixelsprout originals, and games whose guides were rewritten from real play ("locked" in content-engine/manifest.json).
Undo for one game after a played rewrite: python3 content-engine/lift_noindex.py <slug>

  python3 seo/noindex_template_guides.py           # report only
  python3 seo/noindex_template_guides.py --apply
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(ROOT, "content-engine", "noindex-guides.json")
TAG = '<meta name="robots" content="noindex,follow">'


def targets():
    manifest = json.load(open(os.path.join(ROOT, "content-engine", "manifest.json"), encoding="utf-8"))
    out = []
    for game, info in sorted(manifest.items()):
        if info.get("locked"):
            continue
        for kind in ("tips", "controls", "beginner-guide", "faq", "similar"):
            folder = f"games-like-{game}" if kind == "similar" else f"{game}-{kind}"
            path = os.path.join(ROOT, "guides", folder, "index.html")
            if os.path.exists(path):
                doc = open(path, encoding="utf-8").read()
                if not re.search(r'<meta\s+name="robots"[^>]*noindex', doc):
                    out.append((f"/guides/{folder}/", path, doc))
    return out


def main():
    found = targets()
    print(len(found), "template guides are open to search engines")
    if "--apply" not in sys.argv:
        return
    for _, path, doc in found:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(doc.replace("<head>", "<head>\n" + TAG, 1))
    data = json.load(open(LIST, encoding="utf-8"))
    data["urls"] = sorted(set(data["urls"]) | {u for u, _, _ in found})
    with open(LIST, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    sys.path.insert(0, ROOT)
    import sitemap_sanitize
    print(sitemap_sanitize.sanitize())


if __name__ == "__main__":
    main()
