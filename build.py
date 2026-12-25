#!/usr/bin/env python3
"""Build docs/ (what GitHub Pages serves) from content/ and static/. Standard library only."""
import json, shutil
from math import sin
from datetime import datetime, timezone
from email.utils import format_datetime
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'docs'
SITE = json.loads((ROOT / 'content/site.json').read_text('utf-8'))
CV = json.loads((ROOT / 'content/cv.json').read_text('utf-8'))
NAV = [('CV', '/cv/'), ('Writing', '/writing/'), ('Talks', '/talks/'), ('Edited Volumes', '/ebooks/'), ('Games', '/games/'), ('About', '/about/')]
FONTS = 'https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..700&family=Climate+Crisis&family=Literata:ital,opsz,wght@0,7..72,400..700;1,7..72,400&display=swap'
urls = []

def edge(to, s):
    """A wave-shaped edge where one colour field meets the next."""
    pts = 'L'.join(f'{k / 36 * 1000:.0f} {50 + 30 * sin(k / 36 * 5.2 + s) + 12 * sin(k / 36 * 11 + s * 2):.1f}' for k in range(37))
    return f'<svg class="edge" viewBox="0 0 1000 100" preserveAspectRatio="none" aria-hidden="true"><path fill="var(--{to})" d="M{pts}V101H0Z"/></svg>'

def art(name, label, ar='2400/1340', cls=''):
    return f'<div class="art {cls}" role="img" aria-label="{e(label)}" style="--art:url(/img/{name}.webp);--ar:{ar}"></div>'

def masthead(h1, extra=''):
    return f'<header class="masthead sun"><h1>{e(h1)}</h1>{extra}</header>' + edge('paper', 1.3)

def page(path, title, main, desc=None, cls=''):
    home = path == '/'
    full = SITE['name'] if home else f"{title} | {SITE['name']}"
    nav = ''.join(f'<a href="{h}"{" aria-current=page" if h == path else ""}>{t}</a>' for t, h in NAV)
    links = ''.join(f'<a href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a>' for t, u in SITE['links'])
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
<meta property="og:image" content="{SITE['url']}/img/og.jpg">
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
<footer><nav aria-label="Elsewhere">{links}<a href="/rss.xml" target="_blank" rel="noopener">RSS</a></nav></footer>
</body>
</html>
'''
    f = OUT / ('404.html' if path == '/404' else path.strip('/') + '/index.html' if not home else 'index.html')
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(out, 'utf-8')
    if path != '/404': urls.append(path)

def rows(items):
    return '<ul class="rows">' + ''.join(
        f'<li>{link(i["title"], "/" + i["slug"] + "/") if i.get("slug") else "<b>" + e(i["title"]) + "</b>"}<span>{e(i["venue"])}</span><time>{i["date"][:4]}</time></li>' for i in items) + '</ul>'

def games():
    return '<div class="games">' + ''.join(
        f'<a href="/{g["slug"]}/"><img src="/img/{g["img"]}" alt="" loading="lazy"><b>{e(g["title"])}</b><span>{e(g["venue"])}, {g["date"]}</span></a>' for g in SITE['games']) + '</div>'

def books(full):
    return f'<div class="{"shelf" if full else "fan"}">' + ''.join(
        f'<a href="{e(url)}"><img src="/img/{img}" alt="{"" if full else e(t)}" width="300" height="479" loading="lazy">'
        + (f'<b>{e(t)}</b><span>{e(by)}, {e(pub)}</span>' if full else '') + '</a>' for t, by, pub, img, url in SITE['books']) + '</div>'

def link(t, u):
    return f'<a href="{e(u)}">{e(t)}</a>' if u else e(t)

def logo(j):
    return f'<img src="{j["logo"]}" alt="" width="96" height="96">' if j.get('logo') else ''

def entries(items):
    return ''.join(
        f'<article class="job"><p class="dates">{e(j["dates"])}{logo(j)}</p><div><h3>{e(j["role"])}</h3><p class="org">{link(j["org"], j.get("url"))}</p>'
        + (f'<p>{e(j["text"])}</p>' if j['text'] else '')
        + ('<ul>' + ''.join(f'<li>{e(p)}</li>' for p in j['points']) + '</ul>' if j['points'] else '') + '</div></article>' for j in items)

def orgs():
    out = '<ul class="orgs">'
    for o in SITE['orgs']:
        mark = f'<span class="tile"><img src="{o["logo"]}" alt="" width="240" height="240"></span>' if o.get('logo') else f'<span class="wordmark" aria-hidden="true">{e(o["name"])}</span>'
        body = f'{mark}<b>{e(o["name"])}</b><span>{e(o["text"])}</span>'
        out += '<li>' + (f'<a href="{o["url"]}">{body}</a>' if o.get('url') else f'<div>{body}</div>') + '</li>'
    return out + '</ul>'

def stints():
    out = '<ul class="stints">'
    for o in SITE['stints']:
        name = f'<a href="{o["url"]}">{e(o["name"])}</a>' if o.get('url') else e(o['name'])
        text = f'<p>{e(o["text"])}</p>' if o.get('text') else ''
        place = f'<p class="place">{e(o["place"])}</p>' if o.get('place') else ''
        out += (f'<li><span class="tile"><img src="{o["logo"]}" alt="" width="{o["size"][0]}" height="{o["size"][1]}"></span><div><h3>{name}</h3>{place}'
                f'<ol>{"".join(f"<li><span>{e(r)}</span> <span>{e(y)}</span></li>" for r, y in o["roles"])}</ol>{text}</div></li>')
    return out + '</ul>'

# Shows one publication at a time, following the paper under the pointer. Without it, all of them are listed.
PICK = '''<script>
(() => {
  const box = document.querySelector('.papers'), stack = box.querySelector('.leaves')
  const leaves = [...stack.children], notes = [...box.querySelectorAll('li')]
  const pick = n => [leaves, notes].forEach(set => set.forEach((el, i) => {
    el.classList.toggle('on', i === n)
    if (set === leaves) el.setAttribute('aria-pressed', i === n)
  }))
  const at = ev => {
    const step = leaves[1].offsetLeft - leaves[0].offsetLeft
    const x = ev.clientX - stack.getBoundingClientRect().left
    pick(Math.max(0, Math.min(leaves.length - 1, Math.floor(x / step))))
  }
  stack.removeAttribute('aria-hidden')
  box.querySelector('ol').setAttribute('aria-live', 'polite')
  leaves.forEach((el, i) => {
    el.tabIndex = 0
    el.setAttribute('role', 'button')
    el.addEventListener('focus', () => el.matches(':focus-visible') && pick(i))
  })
  stack.addEventListener('pointermove', ev => ev.pointerType === 'mouse' && at(ev))
  stack.addEventListener('click', at)
  box.classList.add('one')
  pick(0)
})()
</script>'''

def papers():
    items = SITE['publications']
    stack = ''.join(f'<div class="leaf"><b>{e(p["title"])}</b><i>{e(p["venue"])}</i></div>' for p in items)
    out = ''
    for p in items:
        url = p.get('url') or (f'/{p["slug"]}/' if p.get('slug') else None)
        out += f'<li><h3>{link(p["title"], url)}</h3><p class="venue">{e(p["venue"])}, {p["date"]}</p>' + (f'<p>{e(p["text"])}</p>' if p.get('text') else '') + '</li>'
    return f'<div class="papers"><div class="leaves" aria-hidden="true">{stack}</div><ol>{out}</ol></div>' + PICK

def gm():
    g = SITE['gm']
    img = lambda o, alt: f'<img src="{o["logo"]}" alt="{e(alt)}" width="{o["size"][0]}" height="{o["size"][1]}">'
    pubs = ''.join(f'<li><a href="{p["url"]}"><span class="tile{" dark" if p.get("dark") else ""}">{img(p, "")}</span><b>{e(p["name"])}</b><span>{e(p["text"])}</span></a></li>' for p in g['publishers'])
    run = lambda alt: ''.join(f'<li{" class=dark" if s["dark"] else ""}>{img(s, s["name"] if alt else "")}</li>' for s in g['systems'])
    return ('<div class="say">' + ''.join(f'<p>{e(p)}</p>' for p in g['intro']) + '</div>'
            + '<p class="buttons">' + ''.join(f'<a class="button" href="{e(u)}">{e(t)}</a>' for t, u in g['links']) + '</p>'
            + f'<h3 class="sub">Collaborated With</h3><ul class="orgs pubs">{pubs}</ul><h3 class="sub">Systems</h3>'
            + f'<div class="reel"><div class="track"><ul>{run(True)}</ul><ul aria-hidden="true">{run(False)}</ul></div></div>'
            + f'<p class="also">{g["press"]}</p>')

def cvlist(items):
    return '<ul class="rows small">' + ''.join(f'<li>{link(t, u) if u else f"<b>{e(t)}</b>"}<span>{e(v)}</span><time>{y}</time></li>' for t, v, y, u in items) + '</ul>'

def rss():
    items = ''
    for i in sorted((i for i in SITE['writing'] + SITE['fiction'] if len(i['date']) == 10), key=lambda i: i['date'], reverse=True):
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
    first, last = SITE['name'].split()
    portrait = (art('ink-head', 'Ink drawing of Jordan Peacock looking out over the Winnipeg skyline', cls='head')
                + art('ink-tall', 'Ink drawing of Jordan Peacock above the Winnipeg skyline', '1100/1175', 'tall')
                + art('winnipeg', 'Silhouette of downtown Winnipeg, from the Esplanade Riel bridge to Union Station', '2600/542', 'skyline'))
    band = lambda cls, h, href, inner: f'<section class="band {cls}"><h2 class="big">{link(h, href)}</h2>{inner}</section>'
    cards = f'<section class="band deep">{orgs()}{stints()}</section>'
    say = f'<section class="band deep">{orgs()}{stints()}<div class="say">{intro}<p><a class="button" href="/cv/">Read the CV</a></p></div></section>'
    sheet = lambda inner: f'<div class="sheet">{inner}</div>'
    page('/', SITE['name'], '\n'.join([
        f'<section class="hero sun">{portrait}<h1><span>{first}</span> <span>{last}</span></h1></section>',
        cards,
        edge('ice', 2.2), band('ice', 'Publications', '', papers()),
        edge('sun', 3.7), band('sun', 'Edited Volumes', '/ebooks/', books(False)),
        edge('deep', 5.1), band('deep', 'Professional GM', '', gm()),
        edge('paper', 2.9)]), cls='home')
    page('/writing/', 'Writing', masthead('Writing') + sheet(f"<h2>Essays</h2>{rows(SITE['writing'])}<h2>Fiction</h2>{rows(SITE['fiction'])}<h2>Drafts</h2>{rows(SITE['drafts'])}"))
    page('/talks/', 'Talks', masthead('Talks') + sheet(rows(SITE['talks'])))
    page('/ebooks/', 'Edited Volumes', masthead('Edited Volumes', '<p>Books I edited. The Venkatesh Rao titles were also curated, for <a href="https://www.ribbonfarm.com/">Ribbonfarm</a> and <a href="https://breakingsmart.com/">Breaking Smart</a>.</p>') + sheet(books(True)))
    page('/games/', 'Games', masthead('Games') + sheet(f'{games()}<h2>Client work</h2><p>{e(SITE["client_games"])}</p>'))
    page('/about/', 'About', '<header class="wide sun"><h1>About</h1>' + art('ink-cat', 'Ink drawing of Jordan Peacock on a sofa beside a long-haired cat', '2200/1228', 'crop')
         + '</header>' + edge('deep', 4.4) + say + edge('paper', 1.8))
    page('/cv/', 'CV', masthead(SITE['name'], f'<p>{e(CV["profile"])}</p>') + sheet(f"<h2>Work</h2>{entries(CV['work'])}<h2>Volunteering</h2>{entries(CV['volunteering'])}<h2>Education</h2>{entries(CV['education'])}"
         + ''.join(f'<h2>{e(h)}</h2>{cvlist(i)}' for h, i in CV['lists'])), desc='Curriculum vitae of Jordan Peacock.', cls='cv')
    done = set()
    for group, back in (('writing', '/writing/'), ('fiction', '/writing/'), ('drafts', '/writing/'), ('talks', '/talks/'), ('games', '/games/')):
        for i in SITE[group]:
            body = (ROOT / f"content/pages/{i['slug']}.html").read_text('utf-8')
            done.add(i['slug'])
            page(f"/{i['slug']}/", i['title'], f'<header class="masthead sun post-head"><h1>{e(i["title"])}</h1><p>{e(i["venue"])}, {i["date"][:4]}</p></header>{edge("paper", len(i["slug"]) % 6)}<div class="sheet"><article class="post">\n{body}<p class="back"><a href="{back}">More {back.strip("/")}</a></p></article></div>', desc=f"{i['title']}. {i['venue']}, {i['date'][:4]}.")
    left = {f.stem for f in (ROOT / 'content/pages').glob('*.html')} - done
    if left: raise SystemExit(f'content/pages not listed in site.json: {sorted(left)}')
    page('/404', 'Page not found', '<header class="wide sun"><h1>Page not found</h1>' + art('ink-eyes', 'Ink close-up of a pair of eyes under tousled hair', '2000/1116', 'fade') + '</header>' + edge('paper', 2) + '<div class="sheet"><p><a href="/">Go to the home page</a></p></div>')
    (OUT / 'rss.xml').write_text(rss(), 'utf-8')
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f"<url><loc>{SITE['url']}{u}</loc></url>\n" for u in urls) + '</urlset>\n', 'utf-8')
    print(f'{len(urls)} pages -> {OUT}')

main()
