"""Homepage Gameplay Shorts shelf: a fixed-height placeholder, filled on scroll.

Used by site_pages.render_home (so generate-homepage.py keeps the shelf) and by
refresh-youtube-shorts.py (which only refreshes assets/youtube-shorts.json and
re-stamps this placeholder into index.html).
"""
from __future__ import annotations

import html as h
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(ROOT, "assets", "youtube-shorts.json")
CHANNEL_SHORTS = "https://www.youtube.com/@Playpixelsprout/shorts"
# Measured on 2 Dec 2026 at a 412px mobile viewport (Lighthouse default):
# section 474px, track 412px, head 46px, margin-top 24px. Desktop section was 467px.
# Keep these reserved so late fill cannot raise CLS.
SHELF_MIN_HEIGHT_PX = 474
TRACK_MIN_HEIGHT_PX = 412

# Compact loader: IntersectionObserver, then fetch JSON and paint cards + modal.
# No YouTube iframe is created until a card is clicked.
_LOADER_JS = r"""(function(){
var root=document.getElementById("gameplay-shorts");
if(!root||root.dataset.ready)return;
function esc(s){return String(s||"").replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c];});}
function bind(items){
  if(root.dataset.ready)return;root.dataset.ready="1";
  var track=root.querySelector("[data-shorts-track]");
  if(!track||!items||!items.length)return;
  var count=root.querySelector(".shelf__count");
  if(count)count.textContent=items.length+" clip"+(items.length===1?"":"s");
  track.removeAttribute("aria-hidden");
  track.innerHTML=items.map(function(it){
    var title=esc(it.title),id=esc(it.id),gurl=esc(it.gameUrl||""),gt=esc(it.gameTitle||"");
    var badge=gurl?'<a class="short-card__game" href="'+gurl+'" onclick="event.stopPropagation()">Play '+gt+" →</a>":'<span class="short-card__tag">Gameplay Short</span>';
    return '<article class="short-card"><button type="button" class="short-card__btn" data-short-id="'+id+'" data-short-title="'+title+'" data-game-url="'+gurl+'" data-game-title="'+gt+'" aria-label="Watch '+title+'">'+
      '<span class="short-card__media"><img src="'+esc(it.thumb)+'" alt="'+title+'" width="480" height="360" loading="lazy" decoding="async">'+
      '<span class="short-card__play" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg></span></span>'+
      '<span class="short-card__title">'+title+"</span></button>"+badge+"</article>";
  }).join("");
  if(!document.getElementById("yt-shorts-modal")){
    var wrap=document.createElement("div");
    wrap.innerHTML='<div class="shorts-modal" id="yt-shorts-modal" role="dialog" aria-modal="true" aria-labelledby="yt-shorts-modal-title">'+
      '<div class="shorts-modal__box"><div class="shorts-modal__top">'+
      '<h3 class="shorts-modal__title" id="yt-shorts-modal-title">Gameplay Short</h3>'+
      '<button type="button" class="shorts-modal__close" id="yt-shorts-modal-close" aria-label="Close video">×</button></div>'+
      '<div class="shorts-modal__player" id="yt-shorts-modal-player"></div>'+
      '<div class="shorts-modal__actions"><a class="shorts-modal__cta" id="yt-shorts-modal-cta" href="#" hidden>Play This Game</a>'+
      '<a class="shorts-modal__yt" id="yt-shorts-modal-yt" href="https://www.youtube.com/@Playpixelsprout/shorts" target="_blank" rel="noopener">Open on YouTube ↗</a>'+
      "</div></div></div>";
    root.appendChild(wrap.firstChild);
  }
  var m=document.getElementById("yt-shorts-modal"),p=document.getElementById("yt-shorts-modal-player"),
      t=document.getElementById("yt-shorts-modal-title"),c=document.getElementById("yt-shorts-modal-cta"),
      y=document.getElementById("yt-shorts-modal-yt"),x=document.getElementById("yt-shorts-modal-close");
  function close(){m.classList.remove("is-open");p.innerHTML="";}
  root.querySelectorAll(".short-card__btn").forEach(function(b){
    b.addEventListener("click",function(){
      var id=b.getAttribute("data-short-id"),title=b.getAttribute("data-short-title")||"Gameplay Short",
          gu=b.getAttribute("data-game-url"),gt=b.getAttribute("data-game-title");
      t.textContent=title;y.href="https://www.youtube.com/shorts/"+id;
      if(gu){c.href=gu;c.textContent="Play "+(gt||"This Game");c.hidden=false;}else{c.hidden=true;}
      p.innerHTML='<iframe src="https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&rel=0&playsinline=1" title="'+String(title).replace(/"/g,"")+'" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe>';
      m.classList.add("is-open");
    });
  });
  x.addEventListener("click",close);
  m.addEventListener("click",function(e){if(e.target===m)close();});
  document.addEventListener("keydown",function(e){if(e.key==="Escape"&&m.classList.contains("is-open"))close();});
}
function load(){
  if(root.dataset.loading)return;root.dataset.loading="1";
  fetch("/assets/youtube-shorts.json").then(function(r){return r.json();}).then(bind).catch(function(){root.dataset.loading="";});
}
if("IntersectionObserver" in window){
  var io=new IntersectionObserver(function(es){if(es.some(function(e){return e.isIntersecting;})){io.disconnect();load();}},{rootMargin:"200px"});
  io.observe(root);
}else load();
})();"""


def load_items():
    if not os.path.exists(JSON_PATH):
        return []
    try:
        items = json.load(open(JSON_PATH, encoding="utf-8"))
        return items if isinstance(items, list) else []
    except (OSError, ValueError):
        return []


def render_shelf(items=None) -> str:
    """Fixed-height placeholder + scroll-triggered fill. Safe for first paint."""
    items = list(items) if items is not None else load_items()
    n = len(items)
    count = f"{n} clip" + ("" if n == 1 else "s") if n else "Shorts"
    return (
        '<!--ps:yt-shorts-shelf-->'
        f'<section class="shelf shelf--shorts" id="gameplay-shorts" aria-labelledby="gameplay-shorts-title" '
        f'data-shorts-lazy style="min-height:{SHELF_MIN_HEIGHT_PX}px">'
        '<div class="shelf__head">'
        '<h2 class="shelf__title" id="gameplay-shorts-title">Gameplay Shorts</h2>'
        f'<span class="shelf__count">{h.escape(count)}</span>'
        '<span class="shelf__spacer"></span>'
        f'<a class="shelf__more" href="{CHANNEL_SHORTS}" target="_blank" rel="noopener">See all on YouTube ↗</a>'
        "</div>"
        f'<div class="shorts-track shorts-track--placeholder" data-shorts-track role="list" aria-hidden="true" '
        f'style="min-height:{TRACK_MIN_HEIGHT_PX}px"></div>'
        f'<noscript><p class="shorts-noscript"><a href="{CHANNEL_SHORTS}" target="_blank" rel="noopener">'
        "Watch gameplay Shorts on YouTube</a></p></noscript>"
        f"<script>{_LOADER_JS}</script>"
        "</section>"
        "<!--/ps:yt-shorts-shelf-->"
    )


def render_from_json() -> str:
    items = load_items()
    return (render_shelf(items) + "\n") if items else ""
