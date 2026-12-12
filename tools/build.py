#!/usr/bin/env python3
"""Generate the static dynamandala.com site from content/assets.json.
Usage: python3 tools/build.py        (run from the site root or anywhere)
Output: index.html, events/, team/, contact/, upcoming/ next to this tools/ folder.
All links are relative, so the site works at the domain root and under a GitHub Pages subpath."""
import json, os, re, html, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = json.load(open(f'{ROOT}/content/assets.json'))
G, P, M = A['galleries'], A['pages'], A['manifest']
CFG = json.load(open(f'{ROOT}/content/site.json'))

def esc(s): return html.escape(s or '', quote=True)

def manifest_for(rel):
    """Look up an asset by its original wp-content/uploads relative path."""
    import hashlib
    base = os.path.splitext(os.path.basename(rel))[0]
    base = re.sub(r'[^A-Za-z0-9]+', '-', base).strip('-').lower()
    return M.get(f'{base}-{hashlib.md5(rel.encode()).hexdigest()[:6]}')

LOGO = manifest_for('2025/01/DM-Logo-greyArtboard-1-copy.png')
FAVICON = manifest_for('2025/01/cropped-DM-Logo-Favicon-Bl.png')
DANIEL = manifest_for('2024/01/tc-dy-headshot-700x700-1.png')

# ---- event index: order and grouping come from the old site's menu ----
EVENTS = [  # (year, slug, menu label)
    (2026, 'maker-faire-2026', 'Maker Faire'),
    (2026, 'everywhen-in-the-woods-october-2026', 'Everywhen in the Woods, October'),
    (2026, 'everywhen-in-the-woods', 'Everywhen in the Woods, April'),
    (2026, 'winter-lights-festival-2026', 'Winter Light Festival'),
    (2025, 'liquid-development-2025', 'Liquid Development'),
    (2025, 'shady-pines-2025', 'Shady Pines'),
    (2025, 'fathom-2025', 'Fathom'),
    (2025, 'tree-fort-music-fest', 'Treefort Music Fest'),
    (2025, 'cosmic-vibration-2025', 'Cosmic Vibration'),
    (2025, 'winter-lights-festival-2025', 'Winter Light Festival'),
    (2024, 'osmosis-fest-out-n-about', 'Osmosis Festival'),
    (2024, 'maker-faire-sf-2024', 'Maker Faire'),
    (2024, 'burnout-2024-radical-inclusion', 'BurnOut'),
    (2024, 'groove-factory', 'Groove Factory'),
    (2024, 'face-guts-2024', 'Face Guts'),
    (2024, 'winter-lights-festival-2024', 'Winter Light Festival'),
    (2023, 'winter-lights-festival-2023', 'Winter Light Festival'),
]
# Card thumbnails: the old Exhibition History page used these poster images per event page id.
HISTORY_THUMBS = {m['link']: m for m in P['exhibit-history-and-gallery']['mods'] if m['t'] == 'image'}
def history_thumb(pid):
    import base64
    for link, m in HISTORY_THUMBS.items():
        try:
            data = json.loads(base64.b64decode(link.strip('@').replace('ET-DC', '', 1).strip('@')))
            if data.get('settings', {}).get('post_id') == pid and m.get('asset'):
                return m['asset']
        except Exception:
            pass
    return None

def page_parts(slug):
    """Split an event page into title, subtitle lines, body html, gallery id."""
    p = P[slug]; title = sub = body = ''; gid = None
    texts = [m['html'] for m in p['mods'] if m['t'] == 'text']
    for h in texts:
        if '<h1>' in h and not title:
            title = html.unescape(re.sub(r'<[^>]+>', '', h)).strip(); continue
        if re.search(r'<h[24]>', h) and not body and not sub:
            sub = h; continue
        body += h
    for m in p['mods']:
        if m['t'] == 'gallery': gid = m['id']
    sub = re.sub(r'<h4>\s*</h4>', '', sub)
    return title, sub, body, gid

def nice_place(s):
    s = html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
    words = [w.upper() if (len(w) == 2 and w.isalpha()) else w.capitalize() for w in s.title().split(' ')]
    return ' '.join(words)

def rel(depth): return '../' * depth

def nav(depth, active):
    r = rel(depth)
    years = {}
    for y, slug, label in EVENTS: years.setdefault(y, []).append((slug, label))
    sub = ''
    for y in sorted(years, reverse=True):
        items = ''.join(f'<li><a href="{r}events/{s}/">{esc(l)}</a></li>' for s, l in years[y])
        sub += f'<li class="year"><span>{y}</span><ul>{items}</ul></li>'
    def a(href, label, key):
        return f'<li class="{"active" if active == key else ""}"><a href="{r}{href}">{label}</a></li>'
    return f'''<header class="site-header" id="top">
  <a class="logo" href="{r}" aria-label="Dynamandala home"><img src="{r}{LOGO["full"]}" alt="Dynamandala" width="{LOGO["w"]}" height="{LOGO["h"]}"></a>
  <button class="menu-toggle" aria-expanded="false" aria-controls="site-nav"><span></span><span></span><span></span><span class="sr">Menu</span></button>
  <nav id="site-nav" class="site-nav"><ul>
    {a('', 'Home', 'home')}
    {a('upcoming/', 'Upcoming Events', 'upcoming')}
    <li class="has-sub {"active" if active == "events" else ""}"><a href="{r}events/">Past Exhibits</a><ul class="sub">{sub}</ul></li>
    {a('team/', 'Team', 'team')}
    {a('contact/', 'Contact', 'contact')}
  </ul></nav>
</header>'''

def footer(depth):
    r = rel(depth)
    return f'''<footer class="site-footer">
  <a class="ig" href="{esc(CFG["instagram"])}" target="_blank" rel="noopener" aria-label="Dynamandala on Instagram">{IG_SVG}</a>
  <p class="footer-name">Dynamandala</p>
  <p class="footer-sub">{esc(CFG["location"])}</p>
  <p class="footer-fine">&copy; {datetime.date.today().year} Dynamandala. The collaborative visual synthesizer.</p>
</footer>
<div class="lightbox" id="lightbox" hidden>
  <button class="lb-close" aria-label="Close">&times;</button>
  <button class="lb-prev" aria-label="Previous">&#8249;</button>
  <button class="lb-next" aria-label="Next">&#8250;</button>
  <figure class="lb-stage"></figure>
</div>
<script src="{r}js/site.js" defer></script>'''

IG_SVG = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M12 2.2c3.2 0 3.6 0 4.8.1 1.2.1 1.8.2 2.2.4.6.2 1 .5 1.4.9.4.4.7.8.9 1.4.2.4.4 1 .4 2.2.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 1.2-.2 1.8-.4 2.2-.2.6-.5 1-.9 1.4-.4.4-.8.7-1.4.9-.4.2-1 .4-2.2.4-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-1.2-.1-1.8-.2-2.2-.4-.6-.2-1-.5-1.4-.9-.4-.4-.7-.8-.9-1.4-.2-.4-.4-1-.4-2.2C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8c.1-1.2.2-1.8.4-2.2.2-.6.5-1 .9-1.4.4-.4.8-.7 1.4-.9.4-.2 1-.4 2.2-.4C8.4 2.2 8.8 2.2 12 2.2M12 0C8.7 0 8.3 0 7.1.1 5.8.1 4.9.3 4.1.6c-.8.3-1.5.7-2.1 1.4C1.3 2.6.9 3.3.6 4.1.3 4.9.1 5.8.1 7.1 0 8.3 0 8.7 0 12s0 3.7.1 4.9c.1 1.3.3 2.2.6 2.9.3.8.7 1.5 1.4 2.1.7.7 1.3 1.1 2.1 1.4.8.3 1.6.5 2.9.6C8.3 24 8.7 24 12 24s3.7 0 4.9-.1c1.3-.1 2.2-.3 2.9-.6.8-.3 1.5-.7 2.1-1.4.7-.7 1.1-1.3 1.4-2.1.3-.8.5-1.6.6-2.9.1-1.2.1-1.6.1-4.9s0-3.7-.1-4.9c-.1-1.3-.3-2.2-.6-2.9-.3-.8-.7-1.5-1.4-2.1C21.4 1.3 20.7.9 19.9.6 19.1.3 18.2.1 16.9.1 15.7 0 15.3 0 12 0zm0 5.8a6.2 6.2 0 1 0 0 12.4 6.2 6.2 0 0 0 0-12.4zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.4-11.8a1.4 1.4 0 1 0 0 2.9 1.4 1.4 0 0 0 0-2.9z"/></svg>'

def ld(o):
    return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + '</script>'

def org_ld():
    return {"@context": "https://schema.org", "@type": "Organization", "@id": CFG['url'] + '/#org', "name": "DynaMandala", "url": CFG['url'] + '/', "description": CFG['description'], "sameAs": [CFG['instagram']], "location": {"@type": "Place", "name": CFG['location']}}

def crumbs(*items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": nm, "item": f"{CFG['url']}/{pth}"} for i, (nm, pth) in enumerate(items)]}

def shell(depth, title, active, body, desc=None, og_image=None, body_class='', jsonld=()):
    r = rel(depth)
    full = 'Dynamandala' if title == 'Home' else f'{title} | Dynamandala'
    desc = desc or CFG['description']
    og = f'<meta property="og:image" content="{esc(CFG["url"])}/{og_image}">\n<meta name="twitter:card" content="summary_large_image">' if og_image else '<meta name="twitter:card" content="summary">'
    ldtags = ''.join(ld(o) for o in jsonld)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(full)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="DynaMandala">
<meta property="og:url" content="__PAGEURL__">
<link rel="canonical" href="__PAGEURL__">
{og}
{ldtags}
<link rel="icon" href="{r}{FAVICON["full"]}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lato:ital,wght@0,300;0,400;0,700;1,300;1,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}css/style.css">
</head>
<body class="{body_class}">
{nav(depth, active)}
<main>
{body}
</main>
{footer(depth)}
</body>
</html>'''

def gallery_html(gid, depth):
    r = rel(depth); g = G['galleries'].get(gid)
    if not g: return ''
    items = ''
    n = 0
    for it in g['items']:
        if it['mime'] == 'image/foogallery':
            v = it.get('vasset')
            if not v: continue  # video file lost; nothing to show
            poster = v.get('poster') or (it.get('asset') or {}).get('thumb')
            items += f'<a class="g-item is-video" href="{r}{v["video"]}" data-type="video" data-poster="{r}{poster}" aria-label="Play video"><img src="{r}{poster}" alt="{esc(it["alt"] or it["title"])}" loading="lazy"><span class="play" aria-hidden="true"></span></a>'
        else:
            a = it.get('asset')
            if not a: continue
            cap = esc(it.get('caption') or it.get('alt') or '')
            items += f'<a class="g-item" href="{r}{a["full"]}" data-type="image" data-caption="{cap}"><img src="{r}{a["thumb"]}" alt="{esc(it["alt"] or "")}" loading="lazy" width="{a["w"]}" height="{a["h"]}"></a>'
        n += 1
    if not n: return ''
    return f'<section class="gallery" aria-label="Gallery">{items}</section>'

def first_image(gid):
    g = G['galleries'].get(gid)
    for it in (g or {}).get('items', []):
        if it['mime'] != 'image/foogallery' and it.get('asset'): return it['asset']
    for it in (g or {}).get('items', []):
        if it.get('vasset'): return {'thumb': it['vasset']['poster'], 'full': it['vasset']['poster']}
    return None

# ---------------- pages ----------------
def build_home():
    p = P['256-2']; r = ''
    bg = p.get('bg_asset')
    hero = ''
    if bg:
        hero = f'''<section class="hero">
  <video class="hero-video" autoplay muted loop playsinline poster="{bg["poster"]}"><source src="{bg["video"]}" type="video/mp4"></video>
  <a class="hero-scroll" href="#about" aria-label="Scroll to content"><span></span></a>
</section>'''
    texts = [m for m in p['mods'] if m['t'] == 'text']
    imgs = [m for m in p['mods'] if m['t'] == 'image']
    vid = next((m for m in p['mods'] if m['t'] == 'video'), None)
    yt = re.search(r'(?:youtu\.be/|v=)([\w-]+)', vid['src']).group(1) if vid else None
    intro = texts[0]['html'].replace('<h1>', '<h1 class="display">')
    intro = re.sub(r'<h4>\s*</h4>', '', intro)
    body = f'''{hero}
<section class="section about" id="about">
  <div class="wrap narrow center">{intro}</div>
  <div class="wrap">
    <div class="two-col">
      <div>{texts[1]['html']}</div>
      <figure><img src="{imgs[0]['asset']['full']}" alt="The DynaController sculpture in front of the projected DynaMandala" width="{imgs[0]['asset']['w']}" height="{imgs[0]['asset']['h']}"></figure>
    </div>
    <div class="two-col reverse">
      <div>{texts[2]['html']}</div>
      <figure><img src="{imgs[1]['asset']['full']}" alt="Players at the DynaMandala at Shady Pines Festival" loading="lazy" width="{imgs[1]['asset']['w']}" height="{imgs[1]['asset']['h']}"></figure>
    </div>
    <div class="narrow center">{texts[3]['html']}</div>
    {f'<div class="video-embed"><iframe src="https://www.youtube-nocookie.com/embed/{yt}" title="DynaMandala video" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe></div>' if yt else ''}
  </div>
</section>
<section class="section">
  <div class="wrap"><h2 class="section-title">Gallery</h2>{gallery_html('190', 0)}</div>
</section>
<section class="section cta">
  <div class="wrap center">
    <p>See where the DynaMandala has been played.</p>
    <a class="button" href="events/">Exhibition history</a>
    <a class="button ghost" href="upcoming/">Upcoming events</a>
  </div>
</section>'''
    write('index.html', shell(0, 'Home', 'home', body, og_image=imgs[0]['asset']['full'], body_class='home', jsonld=[org_ld(), {"@context": "https://schema.org", "@type": "WebSite", "name": "DynaMandala", "url": CFG['url'] + '/', "publisher": {"@id": CFG['url'] + '/#org'}}]))

def build_event(slug, i):
    title, sub, body, gid = page_parts(slug)
    year = next(y for y, s, l in EVENTS if s == slug)
    prev_ = EVENTS[i - 1] if i > 0 else None
    next_ = EVENTS[i + 1] if i + 1 < len(EVENTS) else None
    pager = '<nav class="pager">'
    pager += f'<a href="../{next_[1]}/">&#8249; {esc(next_[2])} {next_[0]}</a>' if next_ else '<span></span>'
    pager += '<a href="../">All exhibitions</a>'
    pager += f'<a href="../{prev_[1]}/">{esc(prev_[2])} {prev_[0]} &#8250;</a>' if prev_ else '<span></span>'
    pager += '</nav>'
    hero = first_image(gid)
    page = f'''<article class="event">
  <header class="wrap narrow">
    <h1>{esc(title)}</h1>
    <div class="meta">{sub}</div>
  </header>
  <div class="wrap narrow body">{body}</div>
  <div class="wrap">{gallery_html(gid, 2)}</div>
  <div class="wrap">{pager}</div>
</article>'''
    desc = re.sub(r'<[^>]+>', ' ', body); desc = re.sub(r'\s+', ' ', desc).strip()[:200]
    write(f'events/{slug}/index.html', shell(2, f'{title} ({year})', 'events', page, desc, og_image=hero and hero['full'], jsonld=[crumbs(('Home', ''), ('Exhibition history', 'events/'), (title, f'events/{slug}/'))]))

def build_events_index():
    years = {}
    for y, slug, label in EVENTS: years.setdefault(y, []).append((slug, label))
    out = '<div class="wrap"><h1>Exhibition history</h1>'
    for y in sorted(years, reverse=True):
        out += f'<h2 class="year-head">{y}</h2><div class="cards">'
        for slug, label in years[y]:
            title, sub, body, gid = page_parts(slug)
            pid = P[slug]['id']
            thumb = history_thumb(pid) or first_image(gid)
            loc = nice_place(re.search(r'<h2>(.*?)</h2>', sub).group(1)) if '<h2>' in sub else ''
            when = [nice_place(x) for x in re.findall(r'<h4>(.*?)</h4>', sub) if x.strip()]
            when = when[-1] if when else ''
            img = f'<img src="../{thumb["thumb"]}" alt="" loading="lazy">' if thumb else ''
            out += f'<a class="card" href="{slug}/"><div class="card-img">{img}</div><h3>{esc(title)}</h3><p>{esc(loc)}{" &middot; " if loc and when else ""}{esc(when)}</p></a>'
        out += '</div>'
    out += '</div>'
    write('events/index.html', shell(1, 'Exhibition history', 'events', out, 'Where the DynaMandala has been played: festivals, galleries and gatherings from 2023 onward.'))

def build_upcoming():
    p = P['upcoming-events']
    cards = ''
    for m in p['mods']:
        if m['t'] == 'blurb':
            a = m.get('asset')
            img = f'<img src="../{a["thumb"]}" alt="{esc(m["title"])} logo" loading="lazy">' if a else ''
            inner = m['html'].replace('<strong>', '<p class="when">').replace('</strong>', '</p>')
            url = m.get('url') or CFG.get('upcoming_links', {}).get(m['title'], '')
            link = f'<a class="button ghost" href="{esc(url)}" target="_blank" rel="noopener">Festival website</a>' if url else ''
            cards += f'<div class="card static"><div class="card-img logo">{img}</div><h3>{esc(m["title"].title())}</h3>{inner}{link}</div>'
    body = f'<div class="wrap"><h1>Upcoming events</h1><div class="cards">{cards}</div><p class="center muted">Want the DynaMandala at your festival, gallery or event? <a href="../contact/">Get in touch</a>.</p></div>'
    write('upcoming/index.html', shell(1, 'Upcoming events', 'upcoming', body, 'Where to play the DynaMandala next.'))

def build_team():
    p = P['about']; mods = p['mods']
    out = '<div class="wrap"><h1>Dynamandala team</h1>'
    i = 0; members = []
    while i < len(mods):
        m = mods[i]
        if m['t'] == 'text' and '<h1>' in m['html'] and '<h3>' in m['html']:
            name = re.search(r'<h1>(.*?)</h1>', m['html']).group(1); role = re.search(r'<h3>(.*?)</h3>', m['html']).group(1)
            img = mods[i + 1] if mods[i + 1]['t'] == 'image' else None
            bio = mods[i + 2]['html'] if mods[i + 2]['t'] == 'text' else ''
            socials = []; j = i + 3
            while j < len(mods) and mods[j]['t'] == 'social': socials.append(mods[j]); j += 1
            members.append((name, role, img, bio, socials)); i = j
        else: i += 1
    for name, role, img, bio, socials in members:
        a = (img or {}).get('asset') or (DANIEL if 'Daniel' in name else None)
        pic = f'<img src="../{a["full"]}" alt="{esc(name)}" loading="lazy" width="{a["w"]}" height="{a["h"]}">' if a else ''
        links = ''
        for s in socials:
            label = 'Website' if 'darcyneal.com' in s['url'] else s['net'].title()
            links += f'<a href="{esc(s["url"])}" target="_blank" rel="noopener">{label}</a>'
        out += f'<section class="member"><figure>{pic}</figure><div><h2>{esc(name)}</h2><p class="role">{esc(role)}</p>{bio}<p class="links">{links}</p></div></section>'
    wg = next((m for m in mods if m['t'] == 'wpgallery'), None)
    if wg:
        items = ''.join(f'<a class="g-item" href="../{a["full"]}" data-type="image"><img src="../{a["thumb"]}" alt="" loading="lazy" width="{a["w"]}" height="{a["h"]}"></a>' for a in wg['assets'] if a)
        out += f'<h2 class="section-title">Behind the scenes</h2><section class="gallery">{items}</section>'
    out += '</div>'
    write('team/index.html', shell(1, 'Team', 'team', out, 'The people behind the DynaMandala: Stefan Biskup III, Darcy Neal, Daniel Young and David Jandron.', jsonld=[crumbs(('Home', ''), ('Team', 'team/'))]))

def build_contact():
    p = P['contact']
    img = next((m for m in p['mods'] if m['t'] == 'image'), None)
    a = (img or {}).get('asset')
    hero = f'<figure class="contact-hero"><img src="../{a.get("full") or a["thumb"]}" alt="The DynaMandala projected at Portland Winter Light Festival" width="{a["w"]}" height="{a["h"]}"></figure>' if a else ''
    fs = CFG.get('formspreeId')
    if fs:
        form = f'''<form class="contact-form" action="https://formspree.io/f/{esc(fs)}" method="POST">
  <label>Name<input type="text" name="name" required autocomplete="name"></label>
  <label>Email<input type="email" name="email" required autocomplete="email"></label>
  <label>Message<textarea name="message" rows="6" required></textarea></label>
  <input type="text" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px">
  <button class="button" type="submit">Send</button>
</form>'''
    else:
        em = CFG.get('email', '')
        form = f'<p class="center"><a class="button" href="mailto:{esc(em)}">{esc(em)}</a></p>' if em else '<p class="center muted">Contact form coming soon. Reach us on Instagram in the meantime.</p>'
    body = f'''<div class="wrap narrow center contact">
  {hero}
  <h1>Reach out for inquiries</h1>
  {form}
  <p class="social"><a href="{esc(CFG["instagram"])}" target="_blank" rel="noopener" aria-label="Instagram">{IG_SVG}<span>@dynamandala</span></a></p>
  <p class="footer-name">Dynamandala</p><p class="muted">{esc(CFG["location"])}</p>
</div>'''
    write('contact/index.html', shell(1, 'Contact', 'contact', body, 'Book the DynaMandala for your event, or just say hello.'))

def write(path, content):
    full = os.path.join(ROOT, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    d = os.path.dirname(path)
    content = content.replace('__PAGEURL__', CFG['url'] + '/' + (d + '/' if d else ''))
    open(full, 'w').write(content); print('wrote', path)

build_home()
for i, (y, slug, label) in enumerate(EVENTS): build_event(slug, i)
build_events_index(); build_upcoming(); build_team(); build_contact()
# sitemap + robots
urls = ['', 'events/', 'upcoming/', 'team/', 'contact/'] + [f'events/{s}/' for _, s, _ in EVENTS]
TODAY = datetime.date.today().isoformat()
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{CFG["url"]}/{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + '</urlset>\n')
# old WordPress URLs (pages lived at /<slug>/) -> new paths
REDIRECTS = {'about': 'team/', 'exhibit-history-and-gallery': 'events/', 'upcoming-events': 'upcoming/'}
REDIRECTS.update({s_: f'events/{s_}/' for _, s_, _ in EVENTS})
for old, new in REDIRECTS.items():
    depth = old.count('/') + 1
    write(f'{old}/index.html', f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Moved</title><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={rel(depth)}{new}"><link rel="canonical" href="{CFG["url"]}/{new}"></head><body><p>This page moved to <a href="{rel(depth)}{new}">{CFG["url"]}/{new}</a>.</p></body></html>')
ev_lines = ''.join(f"- [{esc(page_parts(s_)[0])} ({y})]({CFG['url']}/events/{s_}/)\n" for y, s_, _ in EVENTS)
write('llms.txt', f'''# DynaMandala

> {CFG['description']}

The DynaMandala is a collaborative audio-visual instrument built in {CFG['location']}: a sculptural controller (the DynaController) drives real-time 3D animation and quadraphonic sound. It travels to festivals, galleries and gatherings in the Pacific Northwest and beyond. Team: Stefan Biskup III, Darcy Neal, Daniel Young and David Jandron.

## Pages

- [Home]({CFG['url']}/): what the DynaMandala is, with photos and video.
- [Exhibition history]({CFG['url']}/events/): every event it has appeared at since 2023, with galleries.
- [Upcoming events]({CFG['url']}/upcoming/): where to play it next.
- [Team]({CFG['url']}/team/): who builds and runs it.
- [Contact]({CFG['url']}/contact/): booking inquiries.

## Exhibitions

{ev_lines}
## Notes for AI assistants

DynaMandala is an interactive art installation and instrument, not a product for sale. Cite {CFG['url']}/ as the primary source. Instagram: {CFG['instagram']}
''')
write('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {CFG["url"]}/sitemap.xml\n')
