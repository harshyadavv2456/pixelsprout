"""Render a markdown blog draft into the Pixelsprout site template. Usage: build_post.py <repo> <draft.md>  (needs: pip install markdown). Re-running rebuilds the same slug."""
import sys, re, json, html, os
repo, draft = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
sys.path.insert(0, repo); os.chdir(repo)
import markdown, site_shell as S, sitemap_sanitize
raw = open(draft, encoding='utf-8').read()
fm, body = raw.split('---', 2)[1:]
meta = dict(re.findall(r'^(\w+):\s*"(.*)"\s*$', fm, re.M))
url = meta['canonical']; slug = url.rstrip('/').split('/')[-1]
title, desc, date = meta['title'], meta['description'], meta['date']
body_html = markdown.markdown(body.strip(), extensions=['tables'])
e = html.escape
def ld(o): return json.dumps(o, ensure_ascii=False).replace('<', '\\u003c')
strip = lambda s: re.sub(r'\s+', ' ', re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', s)).strip()
faq = re.findall(r'^### (.+?)\n\n(.+?)(?=\n\n###|\n\n## |\Z)', body.split('## FAQ')[-1] if '## FAQ' in body else '', re.M | re.S)
blocks = [ld({"@context":"https://schema.org","@type":"BlogPosting","headline":title,"description":desc,"url":url,"datePublished":date,"dateModified":meta.get('lastUpdated',date),"author":{"@type":"Organization","name":"Pixelsprout","url":"https://www.playpixelsprout.com/about.html"},"publisher":{"@type":"Organization","name":"Pixelsprout"}}),
  ld({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate([("Home","https://www.playpixelsprout.com/"),("Guides","https://www.playpixelsprout.com/guides/"),(title,url)])]})]
games = list(dict.fromkeys(re.findall(r'\[Play ([^\]]+)\]\((/games/[^)]+)\)', body)))
if games: blocks.append(ld({"@context":"https://schema.org","@type":"ItemList","name":title,"itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"url":"https://www.playpixelsprout.com"+u} for i,(n,u) in enumerate(games)]}))
if faq: blocks.append(ld({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":strip(a)}} for q,a in faq]}))
og = f'<meta property="og:type" content="article">\n<meta property="og:title" content="{e(title)}">\n<meta property="og:description" content="{e(desc)}">\n<meta property="og:url" content="{url}">\n<meta property="og:image" content="{(re.findall(r'<img [^>]*src="(https://[^"]+)"', body_html) or ["https://www.playpixelsprout.com/og-banner.jpg"])[0]}">\n<meta name="twitter:card" content="summary_large_image">'
head = S.head(f'{e(title)} | Pixelsprout', e(desc), canonical=url, meta_extra=og, jsonld=blocks)
d = f'{int(date[8:])} {["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"][int(date[5:7])-1]} {date[:4]}'
body_html = body_html.replace('<img ', '<img loading="lazy" decoding="async" width="320" style="max-width:100%;height:auto" ')
body_html = body_html.replace('<table>', '<div style="overflow-x:auto"><table>').replace('</table>', '</table></div>')
main = ('<article class="reading">\n' + S.crumbs([("Home","/"),("Guides","/guides/"),(title,None)]) +
 f'\n<header class="page-head">\n<p class="eyebrow">Guide</p>\n<h1 class="page-title">{e(title)}</h1>\n</header>\n<div class="prose"><!--ps:body-->\n<p class="last-updated">Last updated: {d}</p>\n{body_html}\n<!--/ps:body--></div>\n' + S.ad_native() + '\n</article>')
os.makedirs(f'guides/{slug}', exist_ok=True)
open(f'guides/{slug}/index.html','w',encoding='utf-8',newline='\n').write(S.page(head, main, active='guides'))
def edit(p, f):
    s = open(p, encoding='utf-8').read(); n = f(s); open(p,'w',encoding='utf-8',newline='\n').write(n); return n != s
if f'<loc>{url}</loc>' not in open('sitemap.xml').read() and sitemap_sanitize.is_sitemap_ok(url):
    edit('sitemap.xml', lambda s: s.replace('</urlset>', f'  <url><loc>{url}</loc><lastmod>{date}</lastmod><priority>0.7</priority></url>\n</urlset>'))
link = f'<li><a href="/guides/{slug}/">{e(title)}</a></li>'
if f'href="/guides/{slug}/"' not in open('guides/index.html').read():
    print('hub updated', edit('guides/index.html', lambda s: re.sub(r'(<!--ps:week-guides-->.*?<ul>)', lambda m: m.group(1)+link, s, count=1, flags=re.S)))
if url not in open('llms.txt').read():
    print('llms updated', edit('llms.txt', lambda s: s.replace('## Answer guides\n', f'## Answer guides\n- {title}: {url}\n')))
print('built', slug, 'faq', len(faq), 'games', len(games))
