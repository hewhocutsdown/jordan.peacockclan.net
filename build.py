#!/usr/bin/env python3
"""Build docs/ (what GitHub Pages serves) from content/ and static/. Standard library only."""
import json, shutil
from datetime import datetime, timezone
from email.utils import format_datetime
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'docs'
SITE = json.loads((ROOT / 'content/site.json').read_text('utf-8'))
CV = json.loads((ROOT / 'content/cv.json').read_text('utf-8'))
NAV = [('CV', '/cv/'), ('Writing', '/writing/'), ('Talks', '/talks/'), ('Books', '/ebooks/'), ('Games', '/games/'), ('About', '/about/')]
FONTS = 'https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;600;700&family=Literata:ital,opsz,wght@0,7..72,400;0,7..72,650;1,7..72,400&display=swap'
urls = []

def page(path, title, main, desc=None, cls=''):
    home = path == '/'
    full = SITE['name'] if home else f"{title} | {SITE['name']}"
    nav = ''.join(f'<a href="{h}"{" aria-current=page" if h == path else ""}>{t}</a>' for t, h in NAV)
    links = ''.join(f'<a href="{e(u)}">{e(t)}</a>' for t, u in SITE['links'])
    out = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc or SITE['description'])}">
<link rel="canonical" href="{SITE['url']}{path}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc or SITE['description'])}">
<meta property="og:url" content="{SITE['url']}{path}">
<meta property="og:image" content="{SITE['url']}/img/ice-small.jpg">
<link rel="alternate" type="application/rss+xml" title="{e(SITE['name'])}" href="/rss.xml">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{e(FONTS)}">
<link rel="stylesheet" href="/style.css">
</head>
<body class="{cls}">
<a class="skip" href="#main">Skip to content</a>
<header class="top"><a class="name" href="/">{e(SITE['name'])}</a><nav aria-label="Main">{nav}</nav></header>
<main id="main">
{main}
</main>
<footer><nav aria-label="Elsewhere">{links}<a href="/rss.xml">RSS</a></nav></footer>
</body>
</html>
'''
    f = OUT / ('404.html' if path == '/404' else path.strip('/') + '/index.html' if not home else 'index.html')
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(out, 'utf-8')
    if path != '/404': urls.append(path)

def rows(items):
    return '<ul class="rows">' + ''.join(
        f'<li><a href="/{i["slug"]}/">{e(i["title"])}</a><span>{e(i["venue"])}</span><time>{i["date"][:4]}</time></li>' for i in items) + '</ul>'

def games():
    return '<div class="games">' + ''.join(
        f'<a href="/{g["slug"]}/"><img src="/img/{g["img"]}" alt="" loading="lazy"><b>{e(g["title"])}</b><span>{e(g["venue"])}, {g["date"]}</span></a>' for g in SITE['games']) + '</div>'

def books(full):
    return '<div class="books">' + ''.join(
        f'<a href="{e(url)}"><img src="/img/{img}" alt="{"" if full else e(t)}" width="300" height="479" loading="lazy">'
        + (f'<b>{e(t)}</b><span>{e(by)}, {e(pub)}</span>' if full else '') + '</a>' for t, by, pub, img, url in SITE['books']) + '</div>'

def link(t, u):
    return f'<a href="{e(u)}">{e(t)}</a>' if u else e(t)

def entries(items):
    return ''.join(
        f'<article class="job"><p class="dates">{e(j["dates"])}</p><div><h3>{e(j["role"])}</h3><p class="org">{link(j["org"], j.get("url"))}</p>'
        + (f'<p>{e(j["text"])}</p>' if j['text'] else '')
        + ('<ul>' + ''.join(f'<li>{e(p)}</li>' for p in j['points']) + '</ul>' if j['points'] else '') + '</div></article>' for j in items)

def cvlist(items):
    return '<ul class="rows">' + ''.join(f'<li>{link(t, u) if u else f"<b>{e(t)}</b>"}<span>{e(v)}</span><time>{y}</time></li>' for t, v, y, u in items) + '</ul>'

def rss():
    items = ''
    for i in sorted(SITE['writing'] + SITE['fiction'], key=lambda i: i['date'], reverse=True):
        u = f"{SITE['url']}/{i['slug']}/"
        d = format_datetime(datetime.fromisoformat(i['date']).replace(hour=12, tzinfo=timezone.utc))
        items += f"<item><title>{e(i['title'])}</title><link>{u}</link><guid>{u}</guid><pubDate>{d}</pubDate></item>\n"
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>{e(SITE['name'])}</title><link>{SITE['url']}/</link><description>{e(SITE['description'])}</description>
{items}</channel></rss>
'''

def main():
    if OUT.exists(): shutil.rmtree(OUT)
    shutil.copytree(ROOT / 'static', OUT)
    intro = ''.join(f'<p>{e(p)}</p>' for p in SITE['intro'])
    ink = '<img class="ink" src="/img/jordan-ink.png" alt="Ink line drawing of Jordan Peacock" width="1000" height="1244">'
    page('/', SITE['name'], f'''<section class="hero"><img src="/img/ice.jpg" srcset="/img/ice-small.jpg 1000w, /img/ice.jpg 2200w" sizes="100vw" alt="Broken sea ice under a low sun" fetchpriority="high"><div><h1>{e(SITE['name'])}</h1></div></section>
<section class="intro"><div>{intro}<p><a class="button" href="/cv/">Read the CV</a></p></div>{ink}</section>
<section><h2><a href="/writing/">Writing</a></h2>{rows(SITE['writing'])}</section>
<section><h2><a href="/talks/">Talks</a></h2>{rows(SITE['talks'])}</section>
<section><h2><a href="/ebooks/">Books edited</a></h2>{books(False)}</section>
<section><h2><a href="/games/">Games</a></h2>{games()}</section>''', cls='home')
    page('/writing/', 'Writing', f"<h1>Writing</h1><h2>Essays</h2>{rows(SITE['writing'])}<h2>Fiction</h2>{rows(SITE['fiction'])}<h2>Drafts</h2>{rows(SITE['drafts'])}")
    page('/talks/', 'Talks', f"<h1>Talks and interviews</h1>{rows(SITE['talks'])}")
    page('/ebooks/', 'Books', f'<h1>Books edited</h1><p>The Venkatesh Rao titles were also curated, for <a href="https://www.ribbonfarm.com/">Ribbonfarm</a> and <a href="https://breakingsmart.com/">Breaking Smart</a>.</p>{books(True)}')
    page('/games/', 'Games', f'<h1>Games</h1>{games()}<h2>Client work</h2><p>{e(SITE["client_games"])}</p>')
    page('/about/', 'About', f'<h1>About</h1><div class="about">{ink}<div>{intro}</div></div>')
    page('/cv/', 'CV', f"<h1>{e(SITE['name'])}</h1><p class=\"lede\">{e(CV['profile'])}</p><h2>Work</h2>{entries(CV['work'])}<h2>Volunteering</h2>{entries(CV['volunteering'])}<h2>Education</h2>{entries(CV['education'])}"
         + ''.join(f'<h2>{e(h)}</h2>{cvlist(i)}' for h, i in CV['lists']), desc='Curriculum vitae of Jordan Peacock.', cls='cv')
    done = set()
    for group, back in (('writing', '/writing/'), ('fiction', '/writing/'), ('drafts', '/writing/'), ('talks', '/talks/'), ('games', '/games/')):
        for i in SITE[group]:
            body = (ROOT / f"content/pages/{i['slug']}.html").read_text('utf-8')
            done.add(i['slug'])
            page(f"/{i['slug']}/", i['title'], f'<article class="post"><h1>{e(i["title"])}</h1><p class="meta">{e(i["venue"])}, {i["date"][:4]}</p>\n{body}<p class="back"><a href="{back}">More {back.strip("/")}</a></p></article>', desc=f"{i['title']}. {i['venue']}, {i['date'][:4]}.")
    left = {f.stem for f in (ROOT / 'content/pages').glob('*.html')} - done
    if left: raise SystemExit(f'content/pages not listed in site.json: {sorted(left)}')
    page('/404', 'Page not found', '<h1>Page not found</h1><p><a href="/">Go to the home page</a></p>')
    (OUT / 'rss.xml').write_text(rss(), 'utf-8')
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f"<url><loc>{SITE['url']}{u}</loc></url>\n" for u in urls) + '</urlset>\n', 'utf-8')
    print(f'{len(urls)} pages -> {OUT}')

main()
