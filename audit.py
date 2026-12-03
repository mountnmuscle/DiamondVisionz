#!/usr/bin/env python3
"""Diamond Visionz pre-ship gate. Must print 0 errors. Checks carry the lessons from past builds."""
import os, re, sys, json, html, glob
from html.parser import HTMLParser

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docs')
errs, warns = [], []
def E(f, m): errs.append(f'{f}: {m}')
def W(f, m): warns.append(f'{f}: {m}')

pages = sorted(os.path.basename(p) for p in glob.glob(os.path.join(SITE, '*.html')))
NOINDEX = {'thanks.html', '404.html'}
CONTENT = [p for p in pages if p not in NOINDEX]

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.tags = []; s.ids = set(); s.text = []
    def handle_starttag(s, t, a):
        a = dict(a); s.tags.append((t, a))
        if 'id' in a: s.ids.add(a['id'])
    def handle_data(s, d): s.text.append(d)

import importlib.util
_spec = importlib.util.spec_from_file_location('build', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build.py'))
_b = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_b)
ALLOWED = set()
for _g, _n, _ln, _p, _note in _b.PRICES:
    ALLOWED.update(re.findall(r'\$\d{1,3}(?:,\d{3})*', _p + ' ' + _ln))
ALLOWED.update({'$40', '$600'})
parsed = {}
for p in pages:
    src = open(os.path.join(SITE, p), encoding='utf-8').read()
    pr = P(); pr.feed(src); parsed[p] = (src, pr)

# 01 flat: no html in subfolders
for p in glob.glob(os.path.join(SITE, '*', '**', '*.html'), recursive=True): E(p, '01 html file in a subfolder')

titles, descs = {}, {}
for p, (src, pr) in parsed.items():
    m = re.search(r'<title>(.*?)</title>', src, re.S); t = html.unescape(m.group(1)) if m else ''
    if not t: E(p, '02 missing title')
    if len(t) > 70: E(p, f'02 title {len(t)} chars > 70')
    if t in titles: E(p, f'02 duplicate title with {titles[t]}')
    titles[t] = p
    m = re.search(r'<meta name="description" content="([^"]*)"', src); dsc = html.unescape(m.group(1)) if m else ''
    if not (50 <= len(dsc) <= 160): E(p, f'03 description length {len(dsc)} (need 50-160)')
    descs.setdefault(dsc, p)

    # 04 hrefs: relative, no leading slash; local targets exist; anchors exist
    for t2, a in pr.tags:
        for attr in ('href', 'src'):
            v = a.get(attr)
            if not v or t2 in ('meta',): continue
            if v.startswith(('http://', 'https://', 'mailto:', 'tel:', 'sms:', 'data:', '#')):
                if v.startswith('#') and len(v) > 1 and v[1:] not in pr.ids: E(p, f'04 anchor {v} has no target')
                continue
            if v.startswith('/'): E(p, f'04 leading-slash {attr} {v}'); continue
            path, _, frag = v.partition('#')
            if path and not os.path.exists(os.path.join(SITE, path)): E(p, f'04 missing file {v}')
            if frag and path.endswith('.html'):
                if frag not in parsed.get(path, (None, P()))[1].ids: E(p, f'04 anchor {v} missing in {path}')
        for attr in ('srcset',):
            v = a.get(attr)
            if v:
                for cand in v.split(','):
                    parts = cand.strip().split()
                    if len(parts) != 2 or not re.fullmatch(r'\d+w', parts[1]): E(p, f'05 bad srcset candidate "{cand.strip()}"')
                    elif not os.path.exists(os.path.join(SITE, parts[0])): E(p, f'05 srcset file missing {parts[0]}')
                    else:
                        from PIL import Image
                        with Image.open(os.path.join(SITE, parts[0])) as im:
                            if im.width != int(parts[1][:-1]): E(p, f'05 srcset width lie {parts[0]} says {parts[1]} real {im.width}')
        if t2 == 'img':
            if 'alt' not in a: E(p, '06 img without alt')
            if a.get('src') and not ('width' in a and 'height' in a): E(p, f'06 img without width/height {a.get("src")}')
        if t2 == 'a' and a.get('target') == '_blank' and 'noopener' not in (a.get('rel') or ''): E(p, '07 target=_blank without rel=noopener')

    # 08 robots/canonical rules
    noi = 'name="robots" content="noindex"' in src
    can = re.search(r'<link rel="canonical"', src)
    if p in NOINDEX:
        if not noi: E(p, '08 must be noindex')
        if can: E(p, '08 noindex page must not carry a canonical')
    else:
        if noi: E(p, '08 content page is noindex')
        if not can: E(p, '08 content page missing canonical')

    # 09 JSON-LD parses; one full business entity only on index
    for blob in re.findall(r'<script type="application/ld\+json">(.*?)</script>', src, re.S):
        try: j = json.loads(blob)
        except Exception as ex: E(p, f'09 JSON-LD parse error {ex}'); continue
        if 'openingHoursSpecification' in blob: E(p, '09 hours in schema but owner never gave hours')
        if '"streetAddress"' in blob: E(p, '09 street address in schema')
    if p != 'index.html' and '"foundingDate"' in src: E(p, '09 full business node outside index')

    # 10 forms
    for fm in re.findall(r'<form\b.*?</form>', src, re.S):
        if 'name="_honey"' not in fm: E(p, '10 form without honeypot')
        if 'name="_next"' not in fm: E(p, '10 form without _next')
        if 'formsubmit.co/' not in fm: E(p, '10 form action not FormSubmit')
        ph = re.search(r'<input type="tel" name="phone"[^>]*>', fm)
        if not ph or 'pattern=' not in ph.group(0) or 'required' not in ph.group(0): E(p, '10 phone input missing pattern/required')
        i_phone = fm.find('name="phone"'); i_cons = fm.find('class="consent"'); i_sub = fm.find('type="submit"')
        if not (0 < i_phone < i_cons < i_sub) or fm.find('name="email"') < i_cons: E(p, '10 SMS consent must sit directly under the phone field')
        for nm in ('name', 'email', 'service', 'date', 'location'):
            if f'name="{nm}"' not in fm: E(p, f'10 form missing field {nm}')

    # 11 skip link + main target; mobile menu is sibling of header
    if 'class="skip" href="#main"' not in src or 'id="main"' not in src: E(p, '11 skip link / #main missing')
    hdr_end = src.find('</header>'); mm = src.find('id="mobile-menu"')
    if not (0 < hdr_end < mm): E(p, '11 mobile-menu must sit after </header> (sibling, not inside nav)')
    if 'effects.js' not in src: E(p, '11 effects.js not loaded')

    # 12 map embed on content pages
    if p in CONTENT and 'output=embed' not in src: E(p, '12 map embed missing')

    # 13 banned / risky copy
    txt = ' '.join(pr.text)
    if re.search(r'\d{3,5}\s+\w+\s+(St|Street|Ln|Lane|Rd|Road|Ave|Avenue|Dr|Drive)\b', txt): E(p, '13 looks like a street address in copy')
    for pat in (r'\bguarantee', r'\bfully insured', r'\blicensed\b', r'\b\d+\s*(?:-|to)?\s*hour (?:turnaround|delivery)', r'\b\d+\+?\s*(?:5-star|five-star) reviews', r'\bbest in charlotte\b', r'\b#1\b'):
        if re.search(pat, txt, re.I): E(p, f'13 unverified claim matches /{pat}/')
    # every $ amount must be a budget bucket inside a form (we publish no prices yet)
    stripped = src
    stripped = re.sub(r'<script.*?</script>', '', stripped, flags=re.S)
    for m in re.findall(r'\$\d{1,3}(?:,\d{3})*', stripped):
        if m not in ALLOWED: E(p, f'13 price {m} not on the approved rate card')

    # 14 headings: exactly one h1
    if len(re.findall(r'<h1\b', src)) != 1: E(p, '14 page must have exactly one h1')

# 14b class collision guard: hero modifier must not reuse a text class
for p,(src,pr) in parsed.items():
    if re.search(r'<section class="[^"]*\bhero-sub\b', src): E(p, '14b section reuses .hero-sub (paragraph class) — squeezes the hero')

# 15 effects.js
ej = open(os.path.join(SITE, 'effects.js')).read()
if not ej.lstrip().startswith('/*') or '(function () {' not in ej or not ej.rstrip().endswith('})();'): E('effects.js', '15 not a single IIFE')
if 'stopPropagation' not in ej: E('effects.js', '15 menu click lacks stopPropagation')
if 'prefers-reduced-motion' not in ej: E('effects.js', '15 no reduced-motion guard')
if 'localStorage' in ej and 'try {' not in ej: E('effects.js', '15 storage not wrapped in try/catch')

# 16 CSS calc() spacing
css = open(os.path.join(SITE, 'site.css')).read()
for c in re.findall(r'calc\(([^;{}]*?)\)\s*[;}]', css):
    if re.search(r'\S[+\-]\S', re.sub(r'var\(--[\w-]+\)', 'V', c).replace('-webkit', '')) and not re.search(r'\d-\w', c):
        E('site.css', f'16 calc() missing spaces: calc({c})')
for c in re.findall(r'min\(([^;{}]*?)\)', css):
    if re.search(r'%-|px\+', c): E('site.css', f'16 min() arithmetic missing spaces: {c}')
for fam in re.findall(r"url\((fonts/[^)]+)\)", css):
    if not os.path.exists(os.path.join(SITE, fam)): E('site.css', f'16 missing font {fam}')

# 17 sitemap matches indexable pages
sm = open(os.path.join(SITE, 'sitemap.xml')).read()
locs = re.findall(r'<loc>([^<]+)</loc>', sm)
want = len(CONTENT)
if len(locs) != want: E('sitemap.xml', f'17 has {len(locs)} urls, indexable pages = {want}')
for p in NOINDEX:
    if p.replace('.html', '') in sm: E('sitemap.xml', f'17 lists noindex page {p}')

# 18 required root files
for f in ('robots.txt', 'sitemap.xml', 'llms.txt', 'favicon.svg', 'apple-touch-icon.png', 'og-image.jpg', '404.html', 'thanks.html'):
    if not os.path.exists(os.path.join(SITE, f)): E(f, '18 missing')

# 19 image weight
for f in glob.glob(os.path.join(SITE, 'img', '*-720.*')):
    if os.path.getsize(f) > 260_000: W(os.path.basename(f), f'19 720w is {os.path.getsize(f)//1024} KB')

print(f'{len(pages)} pages checked')
for w in warns: print('WARN ', w)
for e in errs: print('ERROR', e)
print(f'{len(errs)} errors, {len(warns)} warnings')
sys.exit(1 if errs else 0)
