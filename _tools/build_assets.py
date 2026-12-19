#!/usr/bin/env python3
"""Resize store artwork into site/assets (run from anywhere; needs Pillow + cwebp).

Sources (~/fidget blade/store):
  icon/icon-1024.png                     → favicon.ico, apple-touch-icon.png, assets/icon-192.{png,webp}
  feature-<en|ko>.png (1024x500)         → assets/hero-<set>-{640,1024}.webp, assets/og.jpg (en)
  ios/<en|ko>/01..06.png (1320x2868)     → assets/shots/<set>/<n>-{400,720}.webp
  Later, per-language art from the 32-language store work is picked up automatically if present:
  i18n/<lang>/feature.png and i18n/<lang>/ios/01..06.png → set <lang>.
Screenshots keep their baked-in caption band (the in-game UI text is in the same language).
build_site.py looks at which sets exist here and maps every language to its own set or to en.
"""
import glob, os, subprocess
from PIL import Image

STORE = '/Users/juno/fidget blade/store'
SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(SITE, 'assets')
os.makedirs(A, exist_ok=True)
NSHOTS = 6


def webp(img, path, q=78):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.png'
    img.save(tmp)
    subprocess.run(['cwebp', '-quiet', '-q', str(q), '-m', '6', tmp, '-o', path], check=True)
    os.remove(tmp)


icon = Image.open(f'{STORE}/icon/icon-1024.png').convert('RGB')
icon.resize((192, 192), Image.LANCZOS).save(f'{A}/icon-192.png', optimize=True)
webp(icon.resize((192, 192), Image.LANCZOS), f'{A}/icon-192.webp', 82)
icon.resize((180, 180), Image.LANCZOS).save(f'{SITE}/apple-touch-icon.png', optimize=True)
icon.resize((48, 48), Image.LANCZOS).save(f'{SITE}/favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])

# feature graphic → hero (per set) and OG image (English art, 1200x630 centre crop)
heroes = {'en': f'{STORE}/feature-en.png', 'ko': f'{STORE}/feature-ko.png'}
for p in glob.glob(f'{STORE}/i18n/*/feature.png'):
    heroes[p.split('/')[-2]] = p
for s, p in sorted(heroes.items()):
    f = Image.open(p).convert('RGB').resize((1024, 500), Image.LANCZOS)
    webp(f, f'{A}/hero-{s}-1024.webp', 80)
    webp(f.resize((640, 313), Image.LANCZOS), f'{A}/hero-{s}-640.webp', 80)
feat = Image.open(heroes['en']).convert('RGB')
big = feat.resize((1290, 630), Image.LANCZOS)
big.crop((45, 0, 1245, 630)).save(f'{A}/og.jpg', quality=84, optimize=True, progressive=True)

# screenshots (portrait, caption band included)
sets = {'en': f'{STORE}/ios/en', 'ko': f'{STORE}/ios/ko'}
for d in glob.glob(f'{STORE}/i18n/*/ios'):
    if len(glob.glob(f'{d}/0[1-9].png')) >= NSHOTS:
        sets[d.split('/')[-2]] = d
for s, d in sorted(sets.items()):
    for n in range(1, NSHOTS + 1):
        im = Image.open(f'{d}/{n:02d}.png').convert('RGB')  # 1320x2868
        for w in (400, 720):
            h = round(im.height * w / im.width)
            webp(im.resize((w, h), Image.LANCZOS), f'{A}/shots/{s}/{n}-{w}.webp', 76)
print('hero sets:', sorted(heroes), '· shot sets:', sorted(sets))
