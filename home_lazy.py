"""Homepage DOM diet: server-render the nav, hero and first rows only.

Everything below the fold is built after load, when it scrolls near, from an
inert <template> in the same HTML (no extra request, no cache to go stale).
A plain <ul> link list stays in the HTML so crawlers see every link.

Also owns the homepage head tweaks (inlined critical CSS from
assets/home-crit.css, deferred stylesheets, LCP image preloads) so a daily
regeneration keeps them.
"""

import html as _html
import json
import os
import re
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.abspath(__file__))
CRIT_MARK = "crit-css-2026-11-26"
# Measured at 412px / 1280px wide (see homepage notes). Below the fold, so they
# only need to be about right: they keep the scroll height stable.
MORE_MIN_MOBILE = 4400
MORE_MIN_DESKTOP = 3600
# Inline loader: when the placeholder is near the viewport, fetch the fragment and swap it in.
# If the fetch fails the plain link list simply stays.
LOADER_JS = (
    "(function(){var h=document.getElementById('home-more');if(!h)return;var d=0;"
    "function go(){if(d)return;d=1;fetch(h.getAttribute('data-src'),{credentials:'same-origin'})"
    ".then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(t){"
    "h.insertAdjacentHTML('beforebegin',t);h.remove();"
    "try{document.dispatchEvent(new Event('ps:content'))}catch(e){}"
    "if(window.psAdsScan)window.psAdsScan()}).catch(function(){d=0})}"
    "if('IntersectionObserver'in window){new IntersectionObserver(function(e,o){"
    "if(e[0].isIntersecting){o.disconnect();go()}},{rootMargin:'600px 0px'}).observe(h)}"
    "else addEventListener('load',go)})();"
)
FRAGMENT_PATH = "assets/home-below.html"
_last = {"html": ""}


def last_fragment():
    return _last["html"]


# The full stylesheets only style content below the fold (the first screen is covered by the inlined
# critical CSS), so they are requested after the first paint: after load, on idle, or at once on the first
# interaction. window.psCss(cb) lets the below-the-fold scripts wait until the sheets are applied.
CSS_LOADER_JS = (
    "(function(){var u=__CSS__,st=0,q=[],ev=['pointerdown','keydown','touchstart','scroll'];"
    "function fl(){while(q.length)q.shift()()}"
    "function go(cb){if(cb)q.push(cb);if(st)return st==2&&fl();st=1;ev.forEach(function(e){removeEventListener(e,go,true)});"
    "var n=u.length;u.forEach(function(h){var l=document.createElement('link');l.rel='stylesheet';l.href=h;"
    "l.onload=l.onerror=function(){if(!--n){st=2;fl()}};document.head.appendChild(l)});"
    "setTimeout(function(){if(st==1){st=2;fl()}},3000)}"
    "window.psCss=go;ev.forEach(function(e){addEventListener(e,go,{capture:true,passive:true})});"
    "function idle(){window.requestIdleCallback?requestIdleCallback(function(){go()},{timeout:1500}):go()}"
    "addEventListener('load',function(){setTimeout(idle,300)})})();"
)


def crit_css():
    with open(os.path.join(ROOT, "assets", "home-crit.css"), encoding="utf-8") as f:
        return f.read()


# Self-hosted fonts on the homepage: the latin @font-face rules are inlined with the critical CSS (no extra
# request, no Google Fonts connection), the other subsets load with the deferred stylesheets, and only the
# hero/heading face (Space Grotesk) is preloaded, after the LCP images.
FONTS_DIR = os.path.join("assets", "fonts")
HOME_FONT_PRELOADS = ("/assets/fonts/space-grotesk-latin.woff2",)


def font_faces_latin():
    with open(os.path.join(ROOT, FONTS_DIR, "fonts-latin.css"), encoding="utf-8") as f:
        return f.read()


def perf_head(doc, preload_images):
    """Inline critical CSS, defer the two stylesheets, preload the LCP tiles."""
    # head() emits the shared-shell font links; the homepage replaces them with the inlined latin faces.
    doc = re.sub(r'<link rel="preload" as="font"[^>]*>\n?', "", doc)
    doc = re.sub(r'<link rel="preload" as="style" href="/assets/fonts/fonts\.css[^"]*"[^>]*>\n?', "", doc)
    doc = re.sub(r'<noscript><link rel="stylesheet" href="/assets/fonts/fonts\.css[^"]*"></noscript>\n?', "", doc)
    m = re.search(r'<link rel="stylesheet" href="(/styles\.css\?v=[^"]*)">\n(?:<link rel="preload" as="image"[^>]*>\n)?', doc)
    s = re.search(r'<link rel="stylesheet" href="(/assets/sprout/sprout\.css\?v=[^"]*)">\n', doc)
    if not m or not s:
        return doc
    ver = re.search(r"\?v=([^\"&]*)", m.group(1)).group(1)
    ext = f"/assets/fonts/fonts-ext.css?v={ver}"
    block = (
        f"\n<!-- {CRIT_MARK} -->\n<style>\n{crit_css()}{font_faces_latin()}</style>\n<!-- /{CRIT_MARK} -->\n"
        f"<script>{CSS_LOADER_JS.replace('__CSS__', json.dumps([m.group(1), s.group(1), ext]))}</script>\n"
        f'<noscript><link rel="stylesheet" href="{m.group(1)}"><link rel="stylesheet" href="{s.group(1)}"><link rel="stylesheet" href="{ext}"></noscript>\n'
        + "".join(f'<link rel="preload" as="image" href="{u}" fetchpriority="high">\n' for u in preload_images)
        + "".join(f'<link rel="preload" as="font" type="font/woff2" href="{u}" crossorigin>\n' for u in HOME_FONT_PRELOADS)
    )
    doc = doc.replace(s.group(0), "\n", 1)
    return doc.replace(m.group(0), block, 1)


class _Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []  # [href, label]
        self._cur = None
        self._cls = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self._cur = [a["href"], "", ""]
        elif self._cur is not None and tag == "span":
            self._cls.append(a.get("class", ""))

    def handle_endtag(self, tag):
        if tag == "span" and self._cls:
            self._cls.pop()
        elif tag == "a" and self._cur is not None:
            href, title, text = self._cur
            self.links.append((href, (title or text).strip()))
            self._cur = None

    def handle_data(self, data):
        if self._cur is None:
            return
        c = self._cls[-1] if self._cls else ""
        if "card__title" in c or "genre-tile__name" in c:
            self._cur[1] += data
        elif not self._cls:
            self._cur[2] += data


def lean_list(fragment_html, extra=()):
    """Compact crawlable link list: every distinct href in the lazy fragment."""
    p = _Links()
    p.feed(fragment_html)
    seen, items = set(), []
    for href, label in list(p.links) + list(extra):
        label = re.sub(r"\s+", " ", label).strip()
        if href in seen or not label:
            continue
        seen.add(href)
        items.append(f'<li><a href="{_html.escape(href, quote=True)}">{_html.escape(label)}</a></li>')
    return '<ul class="home-links">' + "".join(items) + "</ul>", len(items)


def wrap(fragment_html, extra_links=()):
    """Placeholder + crawlable link list in the page; the fragment itself ships as its own file."""
    import hashlib
    _last["html"] = fragment_html
    lst, n = lean_list(fragment_html, extra_links)
    ver = hashlib.sha1(fragment_html.encode("utf-8")).hexdigest()[:10]
    return (
        f'<div id="home-more" class="home-more" data-lazy-home data-src="/{FRAGMENT_PATH}?v={ver}">'
        f'<h2 class="home-more__title">More games and genres</h2>{lst}</div>'
        f"<script>{LOADER_JS}</script>"
    )
