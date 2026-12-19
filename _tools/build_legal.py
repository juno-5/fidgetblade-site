#!/usr/bin/env python3
"""Build the legal pages from one source: _tools/legal/{ko,en}/{privacy,terms,support}.html (body fragments).

Output 1 (this site): privacy/ terms/ support/ (Korean) and en/privacy/ en/terms/ en/support/ (English), index.html each.
Output 2 (legacy, still linked from the stores under review): ~/fidget blade/legal = juno-5/fidgetblade-legal
         → https://juno-5.github.io/fidgetblade-legal/ index.html (privacy, KO+EN on one page), terms.html, support.html.
         The same text as the new site, so the two never drift. --notice adds a line pointing to fidgetblade.com
         (turn it on once https://fidgetblade.com/ answers).
Fragments use {{privacy}} {{terms}} {{support}} for links between the pages; they are resolved per output.
Run: python3 _tools/build_legal.py [--notice]   then commit/push both repos.
"""
import os, re, sys

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(SITE, '_tools', 'legal')
LEGACY = '/Users/juno/fidget blade/legal'
DOMAIN = 'https://fidgetblade.com'
NOTICE = '--notice' in sys.argv
PAGES = ('privacy', 'terms', 'support')

CSS = '''body { font-family: -apple-system, "Apple SD Gothic Neo", "Helvetica Neue", "Noto Sans KR", sans-serif; max-width: 720px; margin: 0 auto; padding: 16px 16px 60px; line-height: 1.75; color: #222; background: #fff; -webkit-text-size-adjust: 100%; word-break: keep-all; overflow-wrap: anywhere; }
a { color: #1d4ed8; }
h1 { font-size: 22px; line-height: 1.4; margin: 18px 0 6px; }
h2 { font-size: 17px; margin-top: 30px; }
.top { display: flex; justify-content: space-between; align-items: center; gap: 12px; font-size: 13px; color: #777; margin: 0; }
.top .home { display: inline-flex; align-items: center; gap: 7px; color: #1b1d5c; font-weight: 700; text-decoration: none; }
.top .home img { width: 26px; height: 26px; border-radius: 7px; }
.meta { color: #666; font-size: 13px; }
li { margin: 4px 0; }
.wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; }
table { border-collapse: collapse; width: 100%; min-width: 560px; font-size: 14px; }
td, th { border: 1px solid #ddd; padding: 6px 8px; text-align: left; vertical-align: top; }
th { background: #f5f6f8; }
dt { font-weight: 700; margin-top: 18px; }
dd { margin: 4px 0 0; }
.mail { display: inline-block; margin: 8px 0 4px; padding: 10px 16px; border-radius: 10px; background: #1b1d5c; color: #fff; text-decoration: none; font-weight: 600; }
.foot { color: #777; font-size: 13px; margin-top: 30px; }'''


def frag(lang, page):
    s = open(f'{SRC}/{lang}/{page}.html', encoding='utf-8').read().strip()
    assert 'junooh939' not in s
    return s


def fill(s, links):
    for k, v in links.items():
        s = s.replace('{{%s}}' % k, v)
    assert '{{' not in s, re.findall(r'\{\{\w+\}\}', s)
    return s


def title(s):
    return re.sub(r'<[^>]+>', '', re.search(r'<h1>(.*?)</h1>', s).group(1))


# ---------- new site ----------
for lang in ('ko', 'en'):
    for p in PAGES:
        body = fill(frag(lang, p), {q: f'../{q}/' for q in PAGES})
        out = f'{SITE}/{p}' if lang == 'ko' else f'{SITE}/en/{p}'
        up = '../' if lang == 'ko' else '../../'
        other = (f'<a href="../../en/{p}/" hreflang="en" lang="en">English</a>' if lang == 'ko'
                 else f'<a href="../../{p}/" hreflang="ko" lang="ko">한국어</a>')
        cur = '한국어' if lang == 'ko' else 'English'
        name = '피젯블레이드' if lang == 'ko' else 'Fidget Blade'
        path = f'{p}/' if lang == 'ko' else f'en/{p}/'
        os.makedirs(out, exist_ok=True)
        open(f'{out}/index.html', 'w', encoding='utf-8').write(f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title(body)}</title>
<link rel="alternate" hreflang="ko" href="{DOMAIN}/{p}/">
<link rel="alternate" hreflang="en" href="{DOMAIN}/en/{p}/">
<link rel="alternate" hreflang="x-default" href="{DOMAIN}/en/{p}/">
<link rel="canonical" href="{DOMAIN}/{path}">
<link rel="icon" href="{up}favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
<style>
{CSS}
</style>
</head>
<body>
<nav class="top"><a class="home" href="{up}?lang={lang}"><img src="{up}assets/icon-192.webp" alt="" width="26" height="26">{name}</a><span>{cur} · {other}</span></nav>
{body}
</body>
</html>
''')

# ---------- legacy juno-5.github.io/fidgetblade-legal ----------
if os.path.isdir(LEGACY):
    files = {'privacy': 'index.html', 'terms': 'terms.html', 'support': 'support.html'}
    heads = {'privacy': '피젯블레이드 개인정보처리방침 / Fidget Blade Privacy Policy',
             'terms': '피젯블레이드 이용약관 / Fidget Blade Terms of Service',
             'support': '피젯블레이드 고객 지원 / Fidget Blade Support'}
    for p in PAGES:
        ko = fill(frag('ko', p), {q: files[q] for q in PAGES})
        en = fill(frag('en', p), {q: files[q] + '#en' for q in PAGES})
        note = canon = ''
        if NOTICE:
            canon = f'<link rel="canonical" href="{DOMAIN}/{p}/">\n'

            note = (f'<p class="meta" style="background:#f1f3ff;border-radius:8px;padding:8px 12px">'
                    f'<span lang="ko">이 문서는 공식 사이트에서도 볼 수 있습니다: <a href="{DOMAIN}/{p}/">{DOMAIN}/{p}/</a></span><br>'
                    f'<span lang="en">This page is also available on the official site: <a href="{DOMAIN}/en/{p}/">{DOMAIN}/en/{p}/</a></span></p>\n')
        open(f'{LEGACY}/{files[p]}', 'w', encoding='utf-8').write(f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{heads[p]}</title>
{canon}<link rel="stylesheet" href="style.css">
</head>
<body>
<!-- GENERATED from fidgetblade-site _tools/legal by _tools/build_legal.py — edit there, not here. -->
<nav class="lang"><a href="#ko" lang="ko">KO</a> | <a href="#en" lang="en">EN</a></nav>
{note}
<section id="ko" lang="ko">
{ko}
</section>

<hr>

<section id="en" lang="en">
{en}
</section>
</body>
</html>
''')
    print('legacy pages written to', LEGACY, '(notice)' if NOTICE else '')
print('legal pages ok')
