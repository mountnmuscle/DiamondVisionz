#!/usr/bin/env python3
"""Second-pass SEO crawler: reads the built pages like a crawler/AI would. Separate from audit.py on purpose."""
import os, re, json, html, glob, sys
from html.parser import HTMLParser

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docs')
NOINDEX = {'thanks.html', '404.html'}
pages = sorted(os.path.basename(p) for p in glob.glob(os.path.join(SITE, '*.html')))
content = [p for p in pages if p not in NOINDEX]
issues = []
def I(p, m): issues.append(f'{p}: {m}')

class Text(HTMLParser):
    def __init__(s):
        super().__init__(); s.skip = 0; s.out = []; s.h1_seen = False; s.after_h1 = []; s.links = []
    def handle_starttag(s, t, a):
        if t in ('script', 'style', 'noscript'): s.skip += 1
        if t == 'a':
            h = dict(a).get('href', '')
            if h and not h.startswith(('http', 'mailto', 'tel', 'sms', '#')): s.links.append(h.split('#')[0])
    def handle_endtag(s, t):
        if t in ('script', 'style', 'noscript'): s.skip -= 1
        if t == 'h1': s.h1_seen = True
    def handle_data(s, d):
        if s.skip: return
        s.out.append(d)
        if s.h1_seen and sum(len(x) for x in s.after_h1) < 220: s.after_h1.append(d.strip())

inbound = {p: set() for p in content}
rows = []
for p in pages:
    src = open(os.path.join(SITE, p), encoding='utf-8').read()
    t = Text(); t.feed(src)
    text = re.sub(r'\s+', ' ', ' '.join(t.out))
    for l in t.links:
        l = 'index.html' if l in ('', './') else l
        if l in inbound and l != p: inbound[l].add(p)
    if p in NOINDEX: continue
    title = html.unescape(re.search(r'<title>(.*?)</title>', src).group(1))
    h1 = html.unescape(re.sub('<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', src, re.S).group(1)))
    lead = ' '.join(x for x in t.after_h1 if x)[:220]
    words = len(text.split())
    lds = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', src, re.S)]
    types = set()
    def walk(o):
        if isinstance(o, dict):
            if '@type' in o: types.add(o['@type'])
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(lds)
    if p != 'privacy.html':
        if 'Charlotte' not in title: I(p, 'title lacks "Charlotte"')
        if 'Charlotte' not in h1: I(p, 'H1 lacks "Charlotte"')
        if not re.search(r'\$\d', lead) and p != 'index.html' and 'events' not in p: I(p, f'first 200 chars after H1 carry no price: "{lead[:80]}"')
        if words < 450: I(p, f'thin page: {words} words')
        if 'FAQPage' not in types: I(p, 'no FAQPage schema')
        # FAQ parity: every schema question appears visibly
        for o in lds:
            if o.get('@type') == 'FAQPage':
                for q in o['mainEntity']:
                    if q['name'] not in html.unescape(src): I(p, f'FAQ schema question not visible: {q["name"]}')
        # offer parity: every schema price appears visibly
        for o in lds:
            for node in o.get('@graph', [o]):
                for off in node.get('offers', []) + (node.get('hasOfferCatalog', {}).get('itemListElement', []) if isinstance(node.get('hasOfferCatalog'), dict) else []):
                    pr = off.get('price') or off.get('priceSpecification', {}).get('price')
                    if pr and pr != '0' and f'${pr}' not in text: I(p, f'schema price ${pr} ({off["name"]}) not shown on page')
    rows.append((p, len(title), words, sorted(types), lead[:70]))

for p, s in inbound.items():
    if p != 'index.html' and len(s) < 2: I(p, f'weakly linked: only {len(s)} pages link here')
# duplicate-content check between service pages (shared sentence ratio)
def body_only(src):
    for pat in (r'<form\b.*?</form>', r'<footer\b.*?</footer>', r'<header\b.*?</header>', r'<section class="map-band".*?</section>',
                r'<section class="sec dark" id="process">.*?</section>', r'<section class="sec book" id="book">.*?</section>',
                r'<div class="mobile-menu".*?</div>', r'<div class="lb".*?</div>'):
        src = re.sub(pat, '', src, flags=re.S)
    return src
def sents(p):
    t = Text(); t.feed(body_only(open(os.path.join(SITE, p), encoding='utf-8').read()))
    return {x.strip() for x in re.split(r'[.!?]', ' '.join(t.out)) if len(x.strip()) > 40}
svc = [p for p in content if p not in ('index.html', 'privacy.html')]
for i, a in enumerate(svc):
    for b in svc[i+1:]:
        A, B = sents(a), sents(b)
        shared = len(A & B) / max(1, min(len(A), len(B)))
        if shared > 0.25: I(a, f'{int(shared*100)}% of sentences shared with {b} (duplicate-content risk)')

for p in svc:
    t = Text(); t.feed(body_only(open(os.path.join(SITE, p), encoding='utf-8').read()))
    others = set().union(*[sents(o) for o in svc if o != p])
    uniq = [x for x in sents(p) if x not in others]
    uw = sum(len(x.split()) for x in uniq)
    print(f'{p:22} unique body words {uw}')
    if uw < 300: I(p, f'only {uw} words of copy unique to this page (target 300+)')
for r in rows: print(f'{r[0]:22} title {r[1]:>2}  words {r[2]:>4}  schema {",".join(r[3])}\n{"":22} after-H1: {r[4]}')
print('\nISSUES:' if issues else '\nno issues'); [print(' -', x) for x in issues]
sys.exit(1 if issues else 0)
