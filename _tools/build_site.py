#!/usr/bin/env python3
"""Generate the landing page (index.html), /get/, sitemap.xml and the short-link redirect stubs.

Inputs : ~/fidget blade/store/i18n-listing.json  (32 languages, when the store-translation work lands)
         or, until then, ~/fidget blade/store/listing.json (en-US + ko)
         ~/fidget blade/store/captions.json (screenshot captions; used as alt text)
         _tools/ui.json (button/footer labels × 32), _tools/landing.html, _tools/get.html (templates)
         assets/ from build_assets.py (hero-<set>-*.webp, shots/<set>/) — run that first when store art changes
Output : index.html, get/index.html, sitemap.xml, app|go|download|dl/index.html, *.html → clean-URL stubs
Run    : python3 _tools/build_site.py ; python3 _tools/build_legal.py   (re-run both whenever the store copy changes)
Jekyll (GitHub Pages legacy build) skips this _tools/ folder, so it is not published.
"""
import datetime, html, json, os, re

STORE = '/Users/juno/fidget blade/store'
SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(SITE, '_tools')
DOMAIN = 'https://fidgetblade.com'
OLD_MAIL, MAIL = 'junooh939@gmail.com', 'support@fidgetblade.com'
IOS = 'https://apps.apple.com/app/id6849011142'
PLAY = 'https://play.google.com/store/apps/details?id=com.mayacrew.fidgetblade'
NSHOTS = 6
e = html.escape

ui = json.load(open(f'{T}/ui.json', encoding='utf-8'))
ALL = list(ui.keys())  # 32 site language codes, display order


def site_code(k):
    lo = k.strip().replace('_', '-').lower()
    if lo.startswith('zh'):
        return 'zh-Hant' if re.search(r'hant|-tw|-hk|-mo', lo) else 'zh-Hans'
    p = lo.split('-')[0]
    return {'nb': 'no', 'nn': 'no', 'in': 'id'}.get(p, p)


src = f'{STORE}/i18n-listing.json'
if not os.path.exists(src):
    src = f'{STORE}/listing.json'
raw = json.load(open(src, encoding='utf-8'))
listing = {}
for k, v in raw.items():
    c = site_code(k)
    if c in ui and c not in listing and isinstance(v, dict) and v.get('name') and v.get('description'):
        listing[c] = v
CODES = [c for c in ALL if c in listing]
assert 'en' in CODES and 'ko' in CODES, CODES
caps_src = json.load(open(f'{STORE}/captions.json', encoding='utf-8'))['scenes']
SCENES = sorted(caps_src)[:NSHOTS]


def parse(desc):
    """Store description → lead, sections [{h, body: [['p', s] | ['ul', [s…]]]}], notes {h, items}.
    Blocks are separated by blank lines; the first is the lead, a one-line block with the mail address is dropped
    (the footer has it), every other block is 'HEADING\\n text or - bullets', and the last all-bullet block is the notes."""
    desc = desc.replace(OLD_MAIL, MAIL).replace('\r', '')
    blocks = [b.strip() for b in re.split(r'\n[ \t]*\n', desc) if b.strip()]
    blocks = [b for b in blocks if not ('@' in b and '\n' not in b)]
    lead, secs = blocks[0].replace('\n', ' '), []
    for b in blocks[1:]:
        lines = [x.strip() for x in b.split('\n') if x.strip()]
        if len(lines) == 1 and secs:
            secs[-1]['body'].append(['p', lines[0]])
            continue
        body = []
        for x in lines[1:]:
            m = re.match(r'^[-•·*‐–]\s*(.+)$', x)
            if m:
                if body and body[-1][0] == 'ul':
                    body[-1][1].append(m.group(1))
                else:
                    body.append(['ul', [m.group(1)]])
            else:
                body.append(['p', x])
        secs.append({'h': lines[0].lstrip('■#').strip(), 'body': body})
    notes = {'h': '', 'items': []}
    if secs and secs[-1]['body'] and all(t == 'ul' for t, _ in secs[-1]['body']):
        last = secs.pop()
        notes = {'h': last['h'], 'items': [i for _, it in last['body'] for i in it]}
    return lead, secs, notes


def art_set(kind, l):
    """Which asset set a language uses: its own if build_assets made one, Korean for ko, else English."""
    own = os.path.exists(f'{SITE}/assets/hero-{l}-1024.webp') if kind == 'hero' else os.path.isdir(f'{SITE}/assets/shots/{l}')
    return l if own else 'en'


data = {}
for l in CODES:
    v = listing[l]
    lead, sections, notes = parse(v['description'])
    shots = art_set('shots', l)
    data[l] = {
        'name': v['name'], 'subtitle': v.get('subtitle', ''),
        'short': (v.get('short') or v.get('play_short') or v.get('promo', '')).replace(OLD_MAIL, MAIL),
        'promo': v.get('promo', '').replace(OLD_MAIL, MAIL), 'lead': lead, 'sections': sections, 'notes': notes,
        'hero': art_set('hero', l), 'shots': shots,
        'caps': [(caps_src[s].get(shots) or caps_src[s]['en']).replace('\n', ' ') for s in SCENES], 'ui': ui[l],
    }
for l in ('en', 'ko'):
    assert len(data[l]['sections']) == 6 and len(data[l]['notes']['items']) >= 3, (l, len(data[l]['sections']))
assert OLD_MAIL not in json.dumps(data, ensure_ascii=False)
print('languages:', len(CODES), CODES, '· source', os.path.basename(src))

# ---------- landing ----------
en = data['en']
ICONS = [  # bell · lightning · spinning top · book · team · rewind
    '<path fill="currentColor" d="M12 2a1.5 1.5 0 0 1 1.5 1.5v.7A6.5 6.5 0 0 1 18.5 10.5v4l2 3v1.5h-17V17.5l2-3v-4a6.5 6.5 0 0 1 5-6.3v-.7A1.5 1.5 0 0 1 12 2Zm-2.5 18h5a2.5 2.5 0 0 1-5 0Z"/>',
    '<path fill="currentColor" d="M13.5 1 4 13.5h6.5L9 23l10-13h-6.6L13.5 1Z"/>',
    '<path fill="currentColor" d="M11 1h2v3.1a8.5 8.5 0 0 1 7.4 7.4H3.6A8.5 8.5 0 0 1 11 4.1V1ZM3.5 13.5h17L12 23l-8.5-9.5Z"/>',
    '<path fill="currentColor" d="M4 4.5A2.5 2.5 0 0 1 6.5 2H20v15H6.5a1 1 0 0 0 0 2H20v3H6.5A2.5 2.5 0 0 1 4 19.5v-15Z"/>',
    '<path fill="currentColor" d="M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8Zm7.5 0a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM1 20c0-3.3 3.6-6 8-6s8 2.7 8 6v1H1v-1Zm17.5 1v-1c0-1.9-.8-3.6-2.1-4.8 3.6.3 6.6 2.4 6.6 4.8v1h-4.5Z"/>',
    '<path fill="currentColor" d="M12 4V0L6.5 5.5 12 11V7a6 6 0 1 1-6 6H3a9 9 0 1 0 9-9Z"/>',
]
DL = '<svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M11 3h2v9.2l3.3-3.3 1.4 1.4L12 16l-5.7-5.7 1.4-1.4 3.3 3.3V3ZM4 18h16v3H4v-3Z"/></svg>'
SPIN = ('<svg class="spin {c}" viewBox="-50 -50 100 100" aria-hidden="true"><g fill="currentColor">'
        '<circle r="20"/><circle cy="-27" r="17"/><circle cx="23.4" cy="13.5" r="17"/><circle cx="-23.4" cy="13.5" r="17"/></g>'
        '<g fill="#111338"><circle r="7"/><circle cy="-27" r="9"/><circle cx="23.4" cy="13.5" r="9"/><circle cx="-23.4" cy="13.5" r="9"/></g></svg>')


def mail_html(s):
    return e(s).replace(MAIL, f'<a href="mailto:{MAIL}">{MAIL}</a>')


def body_html(body):
    return ''.join('<ul>' + ''.join(f'<li>{mail_html(x)}</li>' for x in v) + '</ul>' if t == 'ul' else f'<p>{mail_html(v)}</p>'
                   for t, v in body)


stores = (f'<a class="store store-ios" href="{IOS}">{DL}<span><small>{e(en["ui"]["apple"])}</small><b>App Store</b></span></a>'
          f'<a class="store store-play" href="{PLAY}">{DL}<span><small>{e(en["ui"]["google"])}</small><b>Google Play</b></span></a>')
shots = ''.join(
    f'<figure class="shot"><img src="assets/shots/en/{i}-400.webp" srcset="assets/shots/en/{i}-400.webp 400w, assets/shots/en/{i}-720.webp 720w" '
    f'sizes="(min-width: 900px) 290px, 64vw" width="1320" height="2868" alt="{e(c)}" loading="lazy" decoding="async"></figure>'
    for i, c in enumerate(en['caps'], 1))
cards = ''.join(
    f'<div class="card"><div class="ch"><div class="ic"><svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true">{ICONS[i % len(ICONS)]}</svg></div>'
    f'<h3 class="disp">{e(s["h"])}</h3></div><div>{body_html(s["body"])}</div></div>'
    for i, s in enumerate(en['sections']))
notes = f'<h3>{e(en["notes"]["h"])}</h3><ul>{"".join(f"<li>{mail_html(x)}</li>" for x in en["notes"]["items"])}</ul>'
hreflang = '\n'.join(f'<link rel="alternate" hreflang="{l}" href="{DOMAIN}/?lang={l}">' for l in CODES) + \
    f'\n<link rel="alternate" hreflang="x-default" href="{DOMAIN}/">'
options = ''.join(f'<option value="{l}" lang="{l}"{" selected" if l == "en" else ""}>{e(ui[l]["langName"])}</option>' for l in CODES)
langlinks = ''.join(f'<a href="?lang={l}" hreflang="{l}" lang="{l}">{e(ui[l]["langName"])}</a>' for l in CODES)
jsonld = json.dumps({
    '@context': 'https://schema.org', '@type': 'MobileApplication',
    'name': en['name'], 'alternateName': data['ko']['name'], 'description': en['short'],
    'url': f'{DOMAIN}/', 'image': f'{DOMAIN}/assets/og.jpg',
    'applicationCategory': 'GameApplication', 'operatingSystem': 'iOS, Android',
    'inLanguage': CODES, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
    'installUrl': [IOS, PLAY], 'sameAs': [IOS, PLAY],
    'publisher': {'@type': 'Organization', 'name': 'MAYACREW Inc.', 'alternateName': '주식회사 마야크루', 'email': MAIL},
}, ensure_ascii=False)
blob = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

page = open(f'{T}/landing.html', encoding='utf-8').read()
for k, v in {
    'TITLE': e(f'{en["name"]} – {en["subtitle"]}'), 'DESC': e(en['short']), 'HREFLANG': hreflang,
    'JSONLD': jsonld.replace('</', '<\\/'), 'CODES': json.dumps(CODES), 'ICONS': json.dumps(ICONS),
    'SPIN_A': SPIN.format(c='a'), 'SPIN_B': SPIN.format(c='b'),
    'NAME': e(en['name']), 'SUBTITLE': e(en['subtitle']), 'SHORT': e(en['short']), 'PROMO': e(en['promo']),
    'LEAD': e(en['lead']), 'STORES': stores, 'SHOTS': shots, 'CARDS': cards, 'NOTES': notes,
    'PRIVACY_SHORT': e(en['ui']['privacyShort']), 'PRIVACY': e(en['ui']['privacy']), 'TERMS': e(en['ui']['terms']),
    'SUPPORT': e(en['ui']['support']), 'LANG_OPTIONS': options, 'LANG_LINKS': langlinks, 'DATA': blob,
}.items():
    assert f'%%{k}%%' in page, k
    page = page.replace(f'%%{k}%%', v)
assert '%%' not in page
open(f'{SITE}/index.html', 'w', encoding='utf-8').write(page)

# ---------- /get/ ----------
names = {l: data[l]['name'] for l in CODES}
g = open(f'{T}/get.html', encoding='utf-8').read()
g = g.replace('%%NAMES%%', json.dumps(names, ensure_ascii=False)).replace('%%CODES%%', json.dumps(CODES)) \
     .replace('%%OGDESC%%', e(f'{data["ko"]["short"]} · {en["short"]}'))
assert '%%' not in g
os.makedirs(f'{SITE}/get', exist_ok=True)
open(f'{SITE}/get/index.html', 'w', encoding='utf-8').write(g)


# ---------- redirect stubs (keep query + hash) ----------
def stub(path, target, title, lang='en', canonical=None):
    os.makedirs(os.path.dirname(f'{SITE}/{path}'), exist_ok=True)
    canon = f'\n<link rel="canonical" href="{DOMAIN}/{canonical}">' if canonical is not None else ''
    open(f'{SITE}/{path}', 'w', encoding='utf-8').write(f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>{canon}
<script>location.replace('{target}' + location.search + location.hash);</script>
<meta http-equiv="refresh" content="0; url={target}">
</head>
<body style="font-family:-apple-system,sans-serif;padding:24px"><p><a href="{target}">{e(title)}</a></p></body>
</html>
''')


for d in ('app', 'go', 'download', 'dl'):
    stub(f'{d}/index.html', '../get/', '피젯블레이드 · Fidget Blade — Download', canonical='get/')
for n, t in (('privacy', '피젯블레이드 개인정보처리방침'), ('terms', '피젯블레이드 이용약관'), ('support', '피젯블레이드 고객 지원')):
    stub(f'{n}.html', f'{n}/', t, 'ko', f'{n}/')
for n, t in (('privacy', 'Fidget Blade Privacy Policy'), ('terms', 'Fidget Blade Terms of Service'), ('support', 'Fidget Blade Support')):
    stub(f'en/{n}.html', f'{n}/', t, 'en', f'en/{n}/')
stub('en/index.html', '../?lang=en', 'Fidget Blade', 'en', '')

# ---------- sitemap ----------
today = datetime.date.today().isoformat()
urls = [f'''  <url>
    <loc>{DOMAIN}/</loc>
    <lastmod>{today}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
''' + ''.join(f'    <xhtml:link rel="alternate" hreflang="{l}" href="{DOMAIN}/?lang={l}"/>\n' for l in CODES) +
        f'    <xhtml:link rel="alternate" hreflang="x-default" href="{DOMAIN}/"/>\n  </url>']
for n in ('privacy', 'terms', 'support'):
    alt = (f'    <xhtml:link rel="alternate" hreflang="ko" href="{DOMAIN}/{n}/"/>\n'
           f'    <xhtml:link rel="alternate" hreflang="en" href="{DOMAIN}/en/{n}/"/>\n'
           f'    <xhtml:link rel="alternate" hreflang="x-default" href="{DOMAIN}/en/{n}/"/>\n')
    for p in (f'{n}/', f'en/{n}/'):
        urls.append(f'  <url>\n    <loc>{DOMAIN}/{p}</loc>\n    <lastmod>{today}</lastmod>\n    <changefreq>monthly</changefreq>\n'
                    f'    <priority>0.5</priority>\n{alt}  </url>')
open(f'{SITE}/sitemap.xml', 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
    'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + '\n'.join(urls) + '\n</urlset>\n')
print('index.html', len(page.encode()), 'bytes · get/index.html · sitemap.xml · stubs')
