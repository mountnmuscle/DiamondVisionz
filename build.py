#!/usr/bin/env python3
"""Diamond Visionz site generator. One command: python3 build.py  (then audit.py)
All output flat in site/ (assets in site/img + site/fonts only). Relative hrefs, no leading slash."""
import json, os, html, re
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, 'docs')   # GitHub Pages serves /docs

# ---------------- CONFIG (owner inputs live here) ----------------
BRAND = 'Diamond Visionz'
DOMAIN = 'https://mountnmuscle.github.io/DiamondVisionz'   # GitHub Pages URL; switch to the custom domain once bought
CUSTOM_DOMAIN = ''                                   # e.g. 'www.diamondvisionz.com' -> writes docs/CNAME
EMAIL = 'diamondvisionz1215@gmail.com'
PHONE = '704-891-0308'                             # ASSUMED (Nubi's cell)
PHONE_E164 = '+17048910308'
IG_URL = 'https://www.instagram.com/diamondvisionz_/'
IG_HANDLE = '@diamondvisionz_'
FORM_ACTION = 'https://formsubmit.co/' + EMAIL     # live on first submit after the inbox clicks FormSubmit's activation email
SINCE = 2019
MAP_SRC = 'https://maps.google.com/maps?q=Charlotte%2C%20NC&t=&z=10&ie=UTF8&iwloc=&output=embed'

# ---------------- PHOTOS ----------------
PHOTOS = {
 '7546': ('sports', 'Football player in a number 3 jersey on the field under a pink and purple sunset sky'),
 '8860': ('sports', 'Football team in navy and gold huddled on the sideline in front of a packed stadium'),
 '0585': ('sports', 'Football players in teal and white uniforms posing together with a championship belt'),
 '2010': ('sports', 'Lineman in a teal number 55 jersey posing at media day'),
 '5029': ('sports', 'Receiver in a white number 12 jersey under the stadium lights at night'),
 '1695': ('sports', 'Football team in purple uniforms celebrating together outside their school'),
 '7946': ('sports', 'Football player in navy and gold running on the field during warmups'),
 '4714': ('sports', 'Football team in green and white uniforms lined up before taking the field'),
 '8049': ('sports', 'Football team in navy and gold gathered at the tunnel with cheerleaders before kickoff'),
 '1896': ('sports', 'Football players in purple uniforms posed around a boombox outside their school'),
 '7373': ('events', 'Guests raising champagne glasses in a toast at a candlelit dinner table'),
 '1439': ('events', 'Graduate in a cap and gold outfit posing back to back with a gold bull mascot'),
 '7314': ('events', 'Three women smiling together in front of a pink floral arch'),
 '2898': ('events', 'Family dressed in grey posing beside a black and gold balloon garland'),
 '2584': ('events', 'Holiday party food spread with charcuterie and desserts on a kitchen island'),
 '7311': ('events', 'Three women posing in front of a floral arch at a celebration'),
 '2632': ('events', 'Couple posing in front of a decorated holiday tree'),
 '7375': ('events', 'Guests toasting at a long candlelit banquet table'),
 '7457': ('events', 'Group of women in spring dresses posing outside a white-columned venue'),
 '2878': ('events', 'Guest in a white tee and gold chain checking his phone at a party'),
 '0753': ('portraits', 'Family of seven seated on a garden bench with autumn trees behind them'),
 '9350': ('portraits', 'Man in sunglasses tipping his cap in front of a blue mural'),
 '1048': ('portraits', 'Family in black western-style outfits and hats posing in a sunny field'),
 '0748': ('portraits', 'Multi-generation family portrait on a park bench under fall leaves'),
 '9403': ('portraits', 'Man in a graphic tee standing at a graffiti park with apartments behind him'),
 '9343': ('portraits', 'Man in a graphic tee posing in front of a blue cartoon mural'),
 '9400': ('portraits', 'Wide shot of a man standing among colorful graffiti walls'),
}

SLUG = {'7546': 'charlotte-football-photographer-sunset-game', '8860': 'charlotte-hbcu-football-sideline-photo', '0585': 'football-team-media-day-photo-charlotte', '2010': 'high-school-football-media-day-portrait', '5029': 'friday-night-football-photo-charlotte', '1695': 'football-team-celebration-photo-charlotte', '7946': 'college-football-warmup-action-photo', '4714': 'high-school-football-team-walkout-photo', '8049': 'football-team-tunnel-pregame-photo', '1896': 'football-media-day-group-photo-charlotte', '7373': 'charlotte-event-photographer-dinner-toast', '1439': 'graduation-photo-with-mascot-charlotte', '7314': 'celebration-photo-floral-arch-charlotte', '2898': 'holiday-party-family-photo-charlotte', '2584': 'holiday-party-food-photo-charlotte', '7311': 'party-photographer-floral-arch-charlotte', '2632': 'holiday-party-couple-photo-charlotte', '7375': 'event-photography-banquet-toast', '7457': 'spring-celebration-group-photo-charlotte', '2878': 'party-candid-photo-charlotte', '0753': 'charlotte-family-portrait-fall', '9350': 'charlotte-lifestyle-portrait-mural', '1048': 'family-portrait-western-theme-charlotte', '0748': 'multigenerational-family-portrait-charlotte', '9403': 'charlotte-graffiti-park-portrait', '9343': 'charlotte-mural-portrait-photoshoot', '9400': 'charlotte-graffiti-wall-photoshoot'}

def imgf(pid, w, ext):
    return f'img/{SLUG[pid]}-{w}.{ext}'

_dims = {}
def dims(pid, w):
    k = (pid, w)
    if k not in _dims:
        with Image.open(os.path.join(SITE, imgf(pid, w, 'jpg'))) as im:
            _dims[k] = im.size
    return _dims[k]

def pic(pid, sizes, cls='', eager=False, alt=None):
    alt = alt if alt is not None else PHOTOS[pid][1]
    ws = (720, 1280, 1920)
    def ss(ext):
        return ', '.join(f'{imgf(pid, w, ext)} {dims(pid, w)[0]}w' for w in ws)
    W, H = dims(pid, 1280)
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ''
    mob = ''
    if eager and os.path.exists(os.path.join(SITE, f'img/{SLUG[pid]}-m600.webp')):
        for ext in ('webp', 'jpg'):
            mob += (f'<source media="(max-width: 700px)" type="image/{"jpeg" if ext == "jpg" else ext}" '
                    f'srcset="img/{SLUG[pid]}-m600.{ext} 600w, img/{SLUG[pid]}-m800.{ext} 800w" sizes="100vw">')
    return (f'<picture>{mob}<source type="image/webp" srcset="{ss("webp")}" sizes="{sizes}">'
            f'<img{c} src="{imgf(pid, 1280, 'jpg')}" srcset="{ss("jpg")}" sizes="{sizes}" '
            f'width="{W}" height="{H}" alt="{html.escape(alt, quote=True)}" {load}></picture>')

# ---------------- SHARED CHROME ----------------
LOGO = ('<svg class="mark" viewBox="0 0 40 40" aria-hidden="true" focusable="false">'
        '<path d="M8 15 L14 7 H26 L32 15 L20 33 Z" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round"/>'
        '<path d="M8 15 H32 M14 7 L17 15 L20 33 L23 15 L26 7" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>')

NAV_LINKS = [('sports.html', 'Sports'), ('events.html', 'Events'), ('portraits.html', 'Portraits'),
             ('index.html#work', 'Work'), ('index.html#faq', 'FAQ')]

def nav(current, cta='#book'):
    links = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>' for h, t in NAV_LINKS)
    mlinks = ''.join(f'<a href="{h}">{t}</a>' for h, t in NAV_LINKS)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="nav" id="top">
  <div class="nav-in">
    <a class="brand" href="index.html" aria-label="{BRAND} home">{LOGO}<span>DIAMOND <b>VISIONZ</b></span></a>
    <nav class="nav-links" aria-label="Main">{links}</nav>
    <a class="btn btn-sm nav-cta" href="{cta}">Book a Shoot</a>
    <button class="burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mobile-menu"><span></span><span></span><span></span></button>
  </div>
</header>
<div class="mobile-menu" id="mobile-menu" hidden>
  {mlinks}<a class="btn" href="{cta}">Book a Shoot</a>
  <a class="mm-phone" href="tel:{PHONE_E164}">Call or text {PHONE}</a>
</div>'''

def head(title, desc, path, noindex=False, canonical=True, og_img='og-image.jpg', og_alt='Diamond Visionz sports and event photography, Charlotte NC', extra_ld=None, hero=None):
    assert len(title) <= 70, title
    url = DOMAIN + '/' + ('' if path == 'index.html' else path.replace('.html', ''))
    robots = '<meta name="robots" content="noindex">' if noindex else ''
    base = f'<base href="{DOMAIN}/">\n' if path == '404.html' else ''
    hero_pre = ''
    if hero:
        ss = ', '.join(f'{imgf(hero, w, "webp")} {dims(hero, w)[0]}w' for w in (720, 1280, 1920))
        hero_pre = (f'<link rel="preload" as="image" type="image/webp" media="(max-width: 700px)" imagesrcset="img/{SLUG[hero]}-m600.webp 600w, img/{SLUG[hero]}-m800.webp 800w" imagesizes="100vw" fetchpriority="high">\n'
                    f'<link rel="preload" as="image" type="image/webp" media="(min-width: 701px)" imagesrcset="{ss}" imagesizes="100vw" fetchpriority="high">')
    canon = f'<link rel="canonical" href="{url}">' if canonical and not noindex else ''
    ld = ''
    for node in (extra_ld or []):
        ld += '<script type="application/ld+json">' + json.dumps(node, ensure_ascii=False) + '</script>\n'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{base}<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
{robots}{canon}
<meta name="theme-color" content="#0B0D10">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preload" href="fonts/inter-400-700.woff2" as="font" type="font/woff2" crossorigin>
{hero_pre}
<link rel="stylesheet" href="site.css">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMAIN}/{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{html.escape(og_alt, quote=True)}">
<meta name="twitter:card" content="summary_large_image">
{ld}</head>
<body>'''

BUSINESS_ID = DOMAIN + '/#business'
BUSINESS_FULL = {
  '@context': 'https://schema.org', '@type': 'ProfessionalService', '@id': BUSINESS_ID,
  'name': BRAND, 'url': DOMAIN + '/', 'email': EMAIL, 'telephone': PHONE_E164,
  'image': DOMAIN + '/og-image.jpg', 'logo': DOMAIN + '/apple-touch-icon.png',
  'description': 'Charlotte, NC photography and videography studio specializing in sports media, game day coverage, events and portraits.',
  'address': {'@type': 'PostalAddress', 'addressLocality': 'Charlotte', 'addressRegion': 'NC', 'addressCountry': 'US'},
  'areaServed': {'@type': 'City', 'name': 'Charlotte, NC'},
  'foundingDate': str(SINCE), 'sameAs': [IG_URL], 'priceRange': '$$',
  'knowsAbout': ['Sports photography', 'Sports videography', 'Media day photography', 'Highlight videos', 'Event photography', 'Portrait photography'],
}
BUSINESS_STUB = {'@type': 'ProfessionalService', '@id': BUSINESS_ID, 'name': BRAND, 'url': DOMAIN + '/',
                 'telephone': PHONE_E164, 'image': DOMAIN + '/og-image.jpg', 'logo': DOMAIN + '/apple-touch-icon.png'}

def footer(with_map=True):
    mp = ''
    if with_map:
        mp = f'''<section class="map-band" aria-label="Service area map">
  <div class="wrap map-in">
    <div><p class="eyebrow">Home base</p><h2 class="h3">Charlotte, NC</h2>
    <p class="muted">Shooting across the Charlotte area. Tell us where the game or event is and we&rsquo;ll confirm.</p></div>
    <iframe title="Map of Charlotte, NC" src="{MAP_SRC}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
  </div>
</section>'''
    return f'''{mp}
<footer class="foot">
  <div class="wrap foot-in">
    <div class="foot-brand"><a class="brand" href="index.html">{LOGO}<span>DIAMOND <b>VISIONZ</b></span></a>
      <p class="muted">Sports, event and portrait photo + video. Charlotte, NC. Shooting since {SINCE}.</p></div>
    <div><p class="foot-h">Services</p><a href="sports.html">Sports media</a><a href="events.html">Events</a><a href="portraits.html">Portraits &amp; creative</a><a href="media-day.html">Team media days</a><a href="highlight-videos.html">Highlight videos</a><a href="headshots.html">Headshots</a></div>
    <div><p class="foot-h">Contact</p><a href="tel:{PHONE_E164}">{PHONE}</a><a href="mailto:{EMAIL}">{EMAIL}</a><a href="{IG_URL}" rel="noopener" target="_blank">{IG_HANDLE} on Instagram</a></div>
    <div><p class="foot-h">Book</p><a href="index.html#book">Request a date</a><a href="privacy.html">Privacy</a></div>
  </div>
  <div class="wrap foot-base"><span>&copy; <span data-year>2026</span> {BRAND}</span><span>Charlotte, NC</span></div>
</footer>
<script src="effects.js" defer></script>
</body>
</html>'''

# ---------------- BOOKING FORM ----------------
PRICES_UPDATED = 'December 2026'
# (group, name, length, price, note)
PRICES = [
 ('Photography', 'Professional Headshots', '35 min', '$125', ''),
 ('Photography', 'Photoshoot', '1 hr', '$175', 'Family, lifestyle, branding or couples'),
 ('Photography', 'Personal Gameday Photoshoot', '2 hrs', '$200', ''),
 ('Photography', 'Team Pictures / Media Day', '15-athlete min ($600)', '$40/athlete', 'Coach headshots included'),
 ('Videography', 'Workout Video', '1 hr', '$199', ''),
 ('Videography', 'Personal Gameday Highlight Mix', '2 hrs', '$225', ''),
 ('Videography', 'Team Gameday Highlight Mix', '2 hrs', '$300', ''),
 ('Videography', 'Event Videography', '4 hrs', '$450', ''),
 ('Videography', 'Nightlife Video Shoot', '4 hrs', '$500', ''),
 ('Consultation', 'Consultation', '15 min', 'Free', 'Talk through your shoot before you book'),
]
PRICE = {n: (ln, p, note) for g, n, ln, p, note in PRICES}
SERVICE_OPTS = [n for g, n, ln, p, note in PRICES] + ['Event Photography (custom quote)', 'Creative / Music Video (custom quote)', 'Something else']

def form(fid, heading='Book your shoot', preselect=None, compact=False):
    opts = ''.join(f'<option{" selected" if o == preselect else ""}>{html.escape(o)}</option>' for o in SERVICE_OPTS)
    extra = '' if compact else f'''
      <div class="row2">
        <label>Start time<input type="time" name="start_time"></label>
        <label>How long? <select name="duration"><option value="">Pick one</option><option>Under 1 hour</option><option>1–2 hours</option><option>2–4 hours</option><option>Half day+</option><option>Full game / full event</option><option>Not sure yet</option></select></label>
      </div>
      <label>How many athletes or guests?<input type="text" name="headcount" placeholder="e.g. 1 athlete, 45-player roster, 80 guests"></label>'''
    return f'''<form class="bform" id="{fid}" action="{FORM_ACTION}" method="POST" data-form>
    <h3 class="h3">{heading}</h3>
    <p class="muted small">Tell us the shoot. We&rsquo;ll confirm your date and total.</p>
    <input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
    <input type="hidden" name="_captcha" value="false">
    <input type="hidden" name="_template" value="table">
    <input type="hidden" name="_subject" value="New booking request — Diamond Visionz">
    <input type="hidden" name="_next" value="{DOMAIN}/thanks.html" data-next>
    <input type="hidden" name="page" value="" data-page>
    <input type="hidden" name="lead_source" value="" data-src>
    <input type="hidden" name="utm" value="" data-utm>
    <label>Name<input type="text" name="name" autocomplete="name" required></label>
    <label>Phone<input type="tel" name="phone" autocomplete="tel" inputmode="tel" required pattern="\\D*1?\\D*[2-9]\\d{{2}}\\D*\\d{{3}}\\D*\\d{{4}}\\D*" title="Enter your full 10-digit phone number"></label>
    <p class="consent">By giving your number you agree to texts and calls from {BRAND} about your booking. Msg &amp; data rates may apply. Reply STOP to opt out.</p>
    <label>Email<input type="email" name="email" autocomplete="email" required></label>
    <label>What are we shooting?<select name="service" required><option value="">Pick one</option>{opts}</select></label>
    <fieldset class="chips"><legend>Photo, video or both?</legend>
      <label><input type="radio" name="media" value="Photo" required> Photo</label>
      <label><input type="radio" name="media" value="Video"> Video</label>
      <label><input type="radio" name="media" value="Photo + Video"> Both</label></fieldset>
    <div class="row2">
      <label>Date<input type="date" name="date" data-mindate required></label>
      <label>Location<input type="text" name="location" placeholder="Venue, school or city" required></label>
    </div>
    <label><span>Backup date <span class="opt">(optional)</span></span><input type="date" name="backup_date" data-mindate></label>{extra}
    <label>Anything else?<textarea name="details" rows="3" placeholder="Opponent, jersey number, theme, must-have shots…"></textarea></label>
    <button class="btn btn-block" type="submit">Request My Date</button>
  </form>'''

def contact_card():
    return f'''<div class="ccard">
    <p class="eyebrow">Rather talk?</p>
    <a class="cline" href="tel:{PHONE_E164}"><span>Call</span>{PHONE}</a>
    <a class="cline" href="sms:{PHONE_E164}"><span>Text</span>{PHONE}</a>
    <a class="cline" href="mailto:{EMAIL}"><span>Email</span>{EMAIL}</a>
    <a class="cline" href="{IG_URL}" rel="noopener" target="_blank"><span>DM</span>{IG_HANDLE}</a>
  </div>'''

# ---------------- CONTENT ----------------
FAQ_HOME = [
 ('Do you shoot photo and video?', 'Yes. Book photo, video, or both on the same shoot. Pick what you need in the booking form and we&rsquo;ll confirm your date.'),
 ('What sports do you cover?', 'Football is our home turf: game day, media day, senior night and team portraits. We shoot basketball and other sports too, so just tell us the matchup.'),
 ('Can you shoot a single athlete instead of the whole team?', 'Yes. Individual athletes can book game day coverage, portraits or a highlight video built around their plays.'),
 ('What events do you photograph?', 'Birthdays, bridal and baby showers, holiday parties, graduations, galas and corporate events. If people are celebrating, we can cover it.'),
 ('How far ahead should I book?', 'As early as you can. Friday nights, Saturdays and holiday weekends go first. Send the date and we&rsquo;ll tell you right away if it&rsquo;s open.'),
 ('How much does it cost?', 'Every price is listed in our rates, with the time it covers: headshots are $125, game day photos are $200, and media days are $40 per athlete with a 15-athlete minimum. Event photography and music videos are quoted per project. Not sure what you need? The 15-minute consultation is free.'),
]

PACKAGES = {
 'sports': [
   ('Personal Gameday Photoshoot', 'Sideline coverage built around one athlete: warmups, big plays, the bench and the post-game moments.', ['Action + candid photos', 'Edited, high-res gallery', 'Built for social and recruiting']),
   ('Team Pictures / Media Day', 'A pro photo day for the whole roster, with posed portraits and hype shots for every player.', ['Team + individual portraits', 'Posed hype and group shots', 'Coach headshots included']),
   ('Personal Gameday Highlight Mix', 'A cut of your plays from the game, set to music and ready to post or send to coaches.', ['Your plays, set to music', 'Vertical cut for social', 'Ready to send to coaches']),
   ('Team Gameday Highlight Mix', 'The whole team&rsquo;s game in one hype video for the program&rsquo;s socials.', ['Whole-team game footage', 'Edited highlight video', 'Built for team socials']),
   ('Workout Video', 'Your training session filmed and cut so recruiters and followers see the work.', ['Gym, field or track', 'Edited workout video', 'Vertical cut for social']),
 ],
 'events': [
   ('Event Videography', 'Parties, showers, graduations, galas and corporate nights, captured on video start to finish.', ['Full event coverage', 'Edited recap video', 'Toasts, speeches and the dance floor']),
   ('Nightlife Video Shoot', 'Club, lounge and party content shot for promo, from the line outside to the last song.', ['Club, lounge or party', 'Low-light ready', 'Promo-ready edit']),
   ('Event Photography', 'Candids, group shots and the decor, so you can actually enjoy your own party.', ['Candids + group photos', 'Decor and detail shots', 'Edited gallery']),
 ],
 'portraits': [
   ('Professional Headshots', 'Clean, polished headshots for LinkedIn, your team page, acting or your brand.', ['Business or creative looks', 'Coaching on posing', 'Edited selects']),
   ('Photoshoot', 'Family portraits, lifestyle, couples or personal branding at the spot that fits you.', ['Location ideas included', 'Outfit changes welcome', 'Edited gallery']),
   ('Creative & Music Video', 'Concept shoots and music videos with a cinematic look, from idea to final cut.', ['Concept planning', 'Video shoot + edit', 'Stills from the set']),
 ],
}

PKG = {n: (d, i) for cat in PACKAGES.values() for n, d, i in cat}

def offer_ld(name):
    ln, p, note = PRICE[name]
    o = {'@type': 'Offer', 'name': name, 'description': ln, 'priceCurrency': 'USD', 'areaServed': {'@type': 'City', 'name': 'Charlotte, NC'}}
    if p == 'Free':
        o['price'] = '0'
    elif '/athlete' in p:
        o['priceSpecification'] = {'@type': 'UnitPriceSpecification', 'price': p.split('/')[0].lstrip('$'), 'priceCurrency': 'USD', 'unitText': 'athlete'}
    else:
        o['price'] = p.lstrip('$')
    return o

def price_tag(name):
    if name in PRICE:
        ln, p, note = PRICE[name]
        return f'<p class="price"><b>{p}</b><span>{ln}</span></p>'
    return '<p class="price"><b>Custom quote</b><span>priced per project</span></p>'

def packages_html(cat, names=None):
    cards = ''
    rows = [(n, PKG[n][0], PKG[n][1]) for n in names] if names else PACKAGES[cat]
    for name, desc, items in rows:
        li = ''.join(f'<li>{i}</li>' for i in items)
        pick = name if name in PRICE else name + ' (custom quote)'
        cards += f'<article class="pkg reveal"><h3 class="h3">{name}</h3>{price_tag(name)}<p>{desc}</p><ul>{li}</ul><a class="btn btn-ghost" href="#book" data-pick="{html.escape(pick, quote=True)}">Book This</a></article>'
    return f'<div class="pkgs">{cards}</div>'

def rates_html():
    out = ''
    for grp in ('Photography', 'Videography'):
        rows = ''.join(f'<li><span class="rn">{n}<small>{ln}{" · " + note if note else ""}</small></span><b>{p}</b></li>' for g, n, ln, p, note in PRICES if g == grp)
        out += f'<div class="rate reveal"><h3 class="h3">{grp}</h3><ul>{rows}</ul></div>'
    g, n, ln, p, note = PRICES[-1]
    out += f'<div class="rate rate-wide reveal"><ul><li><span class="rn">{n}<small>{ln} · {note}</small></span><b>{p}</b></li></ul></div>'
    return f'<div class="rates">{out}</div>'

def faq_html(items):
    return ''.join(f'<details class="faq-i"><summary>{q}</summary><p>{a}</p></details>' for q, a in items)

def faq_ld(items):
    import re
    clean = lambda s: html.unescape(re.sub('<[^>]+>', '', s))
    return {'@context': 'https://schema.org', '@type': 'FAQPage',
            'mainEntity': [{'@type': 'Question', 'name': clean(q), 'acceptedAnswer': {'@type': 'Answer', 'text': clean(a)}} for q, a in items]}

PROCESS = [('Tell us the shoot', 'Date, location, photo or video. Takes about a minute.'),
           ('We confirm the date', 'We check the calendar and confirm your date and total.'),
           ('Lock it in', 'Say the word and your date is on our calendar.'),
           ('Get the gallery', 'Edited photos and video delivered digitally, ready to post.')]

def process_html():
    s = ''.join(f'<li class="reveal"><span class="pnum">0{i+1}</span><h3 class="h3">{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(PROCESS))
    return f'''<section class="sec dark" id="process"><div class="wrap">
  <p class="eyebrow">How booking works</p><h2 class="h2">Four steps to game day.</h2>
  <ol class="steps">{s}</ol></div></section>'''

def gallery(ids, filters=True):
    tiles = ''
    for i, pid in enumerate(ids):
        cat = PHOTOS[pid][0]
        W, H = dims(pid, 1280)
        tall = ' tall' if H > W else ''
        tiles += (f'<button class="tile{tall} reveal" type="button" data-cat="{cat}" data-full="{imgf(pid, 1920, 'jpg')}" '
                  f'data-alt="{html.escape(PHOTOS[pid][1], quote=True)}" aria-label="View larger: {html.escape(PHOTOS[pid][1], quote=True)}">'
                  + pic(pid, '(max-width: 640px) 50vw, (max-width: 1100px) 33vw, 380px') + '</button>')
    f = ''
    if filters:
        f = ('<div class="filters" role="group" aria-label="Filter work">'
             '<button type="button" class="fbtn on" data-filter="all" aria-pressed="true">All</button>'
             '<button type="button" class="fbtn" data-filter="sports" aria-pressed="false">Sports</button>'
             '<button type="button" class="fbtn" data-filter="events" aria-pressed="false">Events</button>'
             '<button type="button" class="fbtn" data-filter="portraits" aria-pressed="false">Portraits</button></div>')
    return f + f'<div class="grid">{tiles}</div>'

LIGHTBOX = ('<div class="lb" id="lb" hidden role="dialog" aria-modal="true" aria-label="Photo viewer">'
            '<button class="lb-x" type="button" aria-label="Close">&times;</button>'
            '<button class="lb-prev" type="button" aria-label="Previous photo">&#8249;</button>'
            '<img alt="" class="lb-img"><button class="lb-next" type="button" aria-label="Next photo">&#8250;</button></div>')

def book_section(preselect=None):
    return f'''<section class="sec book" id="book"><div class="wrap book-in">
  <div class="book-copy">
    <p class="eyebrow">Book a shoot</p>
    <h2 class="h2">Lock in your date.</h2>
    <p class="lead">Game days and weekends fill first. Send the details and we&rsquo;ll confirm availability and your quote.</p>
    {contact_card()}
  </div>
  {form('book-form', 'Request your date', preselect)}
</div></section>'''

# ---------------- PAGES ----------------
def write(name, body):
    with open(os.path.join(SITE, name), 'w', encoding='utf-8') as f:
        f.write(body)

def build_index():
    sports = ['8860', '0585', '2010', '5029', '1695', '7946', '4714', '8049', '1896']
    events = ['7373', '1439', '7314', '2898', '2584', '7311', '2632', '7375', '7457', '2878']
    ports = ['0753', '9350', '1048', '0748', '9403', '9343', '9400']
    order = []
    for trio in zip(sports, events, ports):
        order += list(trio)
    order += [p for p in sports + events + ports if p not in order]
    title = 'Sports & Event Photographer + Videographer in Charlotte, NC | Diamond Visionz'
    if len(title) > 70:
        title = 'Sports & Event Photo + Video in Charlotte, NC | Diamond Visionz'
    desc = 'Charlotte sports photography and videography: game day, media day, highlight reels, plus events and portraits. Request your date online.'
    biz = dict(BUSINESS_FULL)
    biz['hasOfferCatalog'] = {'@type': 'OfferCatalog', 'name': 'Diamond Visionz rates', 'itemListElement': [offer_ld(n) for g, n, ln, p, note in PRICES]}
    b = head(title, desc, 'index.html', extra_ld=[biz, faq_ld(FAQ_HOME)], hero='7546')
    b += nav('index.html')
    b += f'''
<main id="main">
<section class="hero">
  {pic('7546', '100vw', 'hero-img', eager=True)}
  <div class="hero-shade"></div>
  <div class="wrap hero-in">
    <p class="kicker">Photo + Video &middot; Charlotte, NC &middot; Since {SINCE}</p>
    <h1 class="h1">Sports &amp; event photo + video in Charlotte, NC</h1>
    <p class="hero-sub">Charlotte photographer and videographer for team media days, game day photos, highlight videos, headshots and events. Media days $40 per athlete, headshots $125.</p>
    <div class="hero-ctas"><a class="btn" href="#book">Book a Shoot</a><a class="btn btn-ghost-l" href="#work">See the Work</a></div>
  </div>
</section>

<section class="proof" aria-label="Highlights">
  <div class="wrap proof-in">
    <div><b>{SINCE}</b><span>Shooting since</span></div>
    <div><b>Photo + Video</b><span>One crew, one booking</span></div>
    <div><b>Game day &rarr; gala</b><span>Sports, events, portraits</span></div>
    <div><a href="{IG_URL}" rel="noopener" target="_blank"><b>{IG_HANDLE}</b><span>See the latest on Instagram</span></a></div>
  </div>
</section>

<section class="sec" id="services"><div class="wrap">
  <p class="eyebrow">What we shoot</p>
  <h2 class="h2">Three lanes. One standard.</h2>
  <div class="svc">
    <a class="svc-c reveal" href="sports.html">{pic('8860', '(max-width: 900px) 100vw, 33vw')}<div class="svc-t"><p class="eyebrow">Our specialty</p><h3 class="h3">Sports media</h3><p>Game day, media day, highlight reels and athlete portraits.</p><span class="more">Sports packages &rarr;</span></div></a>
    <a class="svc-c reveal" href="events.html">{pic('7373', '(max-width: 900px) 100vw, 33vw')}<div class="svc-t"><p class="eyebrow">Celebrate it</p><h3 class="h3">Events</h3><p>Parties, showers, graduations, galas and corporate nights.</p><span class="more">Event packages &rarr;</span></div></a>
    <a class="svc-c reveal" href="portraits.html">{pic('0753', '(max-width: 900px) 100vw, 33vw')}<div class="svc-t"><p class="eyebrow">Be seen</p><h3 class="h3">Portraits &amp; creative</h3><p>Family sessions, lifestyle, branding and music videos.</p><span class="more">Portrait packages &rarr;</span></div></a>
  </div>
</div></section>

<section class="sec alt" id="work"><div class="wrap">
  <p class="eyebrow">The work</p>
  <h2 class="h2">Recent shoots.</h2>
  {gallery(order)}
</div></section>

<section class="sec split" id="about"><div class="wrap split-in">
  <div class="split-img reveal">{pic('2010', '(max-width: 900px) 100vw, 45vw')}</div>
  <div class="split-copy">
    <p class="eyebrow">About Diamond Visionz</p>
    <h2 class="h2">Built on Friday nights.</h2>
    <p class="lead">Diamond Visionz has been shooting Charlotte since {SINCE}: youth and high school football, HBCU game days, community events and the families behind them.</p>
    <p>We know where to stand when the ball is snapped, and how to make a 300-pound lineman look like a poster. That same eye shows up at your shower, your graduation and your family portrait. Every shoot gets the same energy.</p>
    <a class="btn" href="#book">Check My Date</a>
  </div>
</div></section>

{process_html()}

<section class="sec" id="rates"><div class="wrap">
  <p class="eyebrow">Rates</p>
  <h2 class="h2">Straight prices. No guessing.</h2>
  {rates_html()}
  <p class="muted small center">Prices updated {PRICES_UPDATED}. Event photography and music videos are quoted per project. See what&rsquo;s included on the <a href="sports.html">sports</a>, <a href="events.html">events</a> and <a href="portraits.html">portraits</a> pages.</p>
  <p class="center"><a class="btn" href="#book">Book a Shoot</a></p>
</div></section>

<section class="sec alt" id="faq"><div class="wrap narrow">
  <p class="eyebrow">Questions</p><h2 class="h2">Before you book.</h2>
  {faq_html(FAQ_HOME)}
</div></section>

{book_section()}
</main>
{LIGHTBOX}'''
    b += footer()
    write('index.html', b)

SERVICE_PAGES = {
 'sports': dict(file='sports.html', hero='8860', title='Sports Photographer & Videographer in Charlotte, NC | Diamond Visionz',
   desc='Charlotte sports photography and video: game day coverage, team media days, highlight reels and athlete portraits. Request your date.',
   h1='Sports photography &amp; video in Charlotte, NC', kicker='Our specialty',
   sub='Game day photos $200, team media days $40 per athlete and highlight videos from $199. Diamond Visionz has shot Charlotte football sidelines since 2019.',
   related=[('media-day.html', 'Team media day photography'), ('highlight-videos.html', 'Football highlight videos')],
   intro='Football is where Diamond Visionz started, and it is still home. We shoot full games from the sideline, run media days with posed hype shots for the whole roster, and cut highlight reels that athletes can post or send to coaches.',
   cover=['Friday night and Saturday game day coverage', 'Team and individual media days', 'Senior night and signing day', 'Highlight and recruiting videos', 'Athlete portraits and hype graphics source shots', 'Youth, high school and college programs'],
   pre='Personal Gameday Photoshoot', gal=['8860', '0585', '2010', '5029', '1695', '7946', '4714', '8049', '1896', '7546'],
   faq=[('Do you do team media days?', 'Yes. We bring the setup to your school or field and shoot team, position group and individual portraits in one session.'),
        ('Can a parent book just their athlete?', 'Yes. Individual game day coverage and highlight videos are built around one player and their plays.'),
        ('Do you make recruiting or highlight videos?', 'Yes. We film the game and cut a highlight video with music, plus a vertical version for social.'),
        ('Do I need to clear sideline access?', 'For school games, let us know the home team and athletic director contact in the form and we&rsquo;ll coordinate field access before game day.')],
   svc='Sports photography and videography'),
 'events': dict(file='events.html', hero='7373', title='Event Photographer in Charlotte, NC | Diamond Visionz',
   desc='Charlotte event photography and video for birthdays, showers, holiday parties, graduations, galas and corporate events. Request your date.',
   h1='Event photography &amp; video in Charlotte, NC', kicker='Celebrate it right',
   sub='Event videography $450 for 4 hours, nightlife video $500, and event photography for parties, showers, graduations, galas and corporate nights in Charlotte.',
   intro='From candlelit dinners and bridal brunches to holiday parties and graduation days, we cover the whole room. You get the posed group shots everyone asks for and the candid moments nobody saw coming.',
   cover=['Birthdays and milestone parties', 'Bridal and baby showers', 'Holiday parties', 'Graduations and commencement', 'Galas and award nights', 'Corporate events and launches'],
   pre='Event Videography', gal=['7373', '1439', '7314', '2898', '2584', '7311', '2632', '7375', '7457', '2878'],
   faq=[('Do you take group photos at events?', 'Yes. We work through the must-have groups early, then move to candids for the rest of the night.'),
        ('Can you shoot decor and food before guests arrive?', 'Yes. Put your start time a little early in the form and we&rsquo;ll capture the setup while the room is clean.'),
        ('Do you offer event video?', 'Yes. Add a recap video and we&rsquo;ll cut a short highlight of the night.'),
        ('Do you cover graduations?', 'Yes. Cap-and-gown portraits, family groups and the ceremony or the party after.')],
   svc='Event photography and videography'),
 'portraits': dict(file='portraits.html', hero='0753', title='Portrait & Family Photographer in Charlotte, NC | Diamond Visionz',
   desc='Charlotte family portraits, lifestyle and branding shoots, plus creative and music video production. Request your session date.',
   h1='Portraits &amp; creative shoots in Charlotte, NC', kicker='Be seen',
   sub='Headshots $125, one-hour photoshoots $175 for families, lifestyle and branding, and music videos quoted per project, all around Charlotte.',
   related=[('headshots.html', 'Professional headshots')],
   intro='Whether it is three generations on a park bench in October or a graffiti-wall shoot for your brand, we plan the location and the light so you can just show up and be yourself.',
   cover=['Family and multi-generation portraits', 'Lifestyle and street-style shoots', 'Personal branding for creators', 'Artist promo and music videos', 'Couples and milestone portraits', 'Seasonal mini sessions'],
   pre='Photoshoot', gal=['0753', '9350', '1048', '0748', '9403', '9343', '9400'],
   faq=[('Can you help pick a location?', 'Yes. Tell us the vibe in the form, from park and fall leaves to murals and city streets, and we&rsquo;ll suggest spots around Charlotte.'),
        ('Can I bring outfit changes?', 'Yes. Mention how many looks you want so we plan enough time.'),
        ('Do you shoot music videos?', 'Yes. Pick Creative / music video in the form and share the song or concept.'),
        ('Can the whole extended family come?', 'Yes. Put your headcount in the form and we&rsquo;ll plan the groupings.')],
   svc='Portrait photography and creative video'),
 'media-day': dict(file='media-day.html', hero='0585', parent=('sports.html', 'Sports'), label='media day shoots',
   title='Team Media Day Photographer in Charlotte, NC | Diamond Visionz',
   desc='Team media day photography in Charlotte: player portraits, hype shots and team photos for $40 per athlete, coach headshots included.',
   h1='Team media day photography in Charlotte, NC', kicker='Sports media',
   sub='Player portraits, hype shots and team photos for $40 per athlete (15-athlete minimum, $600), with coach headshots included. Shot at your school, field or gym.',
   intro='A media day gives every player a pro portrait for game day graphics, senior night and recruiting, and gives the program a season of social content from one session. We shoot the whole roster, position groups and captains, and coaches get headshots at no extra cost.',
   cover=['Individual player portraits', 'Hype and pose shots for graphics', 'Team and position group photos', 'Captains and seniors photos', 'Coach headshots included', 'Youth, high school, travel and college teams'],
   pk=['Team Pictures / Media Day', 'Team Gameday Highlight Mix', 'Personal Gameday Photoshoot'],
   related=[('highlight-videos.html', 'Football highlight videos'), ('sports.html', 'All sports coverage')],
   pre='Team Pictures / Media Day', gal=['0585', '2010', '1896', '1695', '8049', '4714'],
   faq=[('How much is a media day?', '$40 per athlete with a 15-athlete minimum, which is $600. Coach headshots are included.'),
        ('How big a roster can you shoot?', 'Any size. Put your roster count in the booking form and we&rsquo;ll plan the day around it.'),
        ('Where does media day happen?', 'At your school, field or gym, or another spot you pick. Put the location in the booking form.'),
        ('Can we add a team highlight video?', 'Yes. A Team Gameday Highlight Mix is $300 for 2 hours of filming at a game.')],
   svc='Sports media day photography'),
 'highlight-videos': dict(file='highlight-videos.html', hero='5029', parent=('sports.html', 'Sports'), label='game day shoots',
   title='Football Highlight Videos in Charlotte, NC | Diamond Visionz',
   desc='Football highlight videos in Charlotte: player highlight mixes $225, team highlight mixes $300 and workout videos $199. Book your game.',
   h1='Football highlight videos in Charlotte, NC', kicker='Sports video',
   sub='Player highlight mixes $225, team highlight mixes $300 and workout videos $199. Filmed from the sideline at Charlotte-area games and cut to post or send to coaches.',
   intro='A highlight mix puts your best plays in one video set to music, ready for Instagram, TikTok or a college coach&rsquo;s inbox. We film the game around your athlete, cut the highlights, and deliver a vertical version for social. Programs book team mixes for weekly hype content.',
   cover=['Player highlight mixes', 'Team game highlight mixes', 'Workout and training videos', 'Recruiting videos for coaches', 'Vertical cuts for Instagram and TikTok', 'Football, basketball and more'],
   pk=['Personal Gameday Highlight Mix', 'Team Gameday Highlight Mix', 'Workout Video'],
   related=[('media-day.html', 'Team media day photography'), ('sports.html', 'All sports coverage')],
   pre='Personal Gameday Highlight Mix', gal=['5029', '7546', '7946', '8860', '4714', '8049'],
   faq=[('How much is a highlight video?', 'A Personal Gameday Highlight Mix is $225 for 2 hours of filming. A Team Gameday Highlight Mix is $300. A one-hour Workout Video is $199.'),
        ('Can you film my athlete for recruiting?', 'Yes. Book a Personal Gameday Highlight Mix and put the jersey number in the form so we film around that player.'),
        ('Do I get a version for Instagram?', 'Yes. Highlight mixes include a vertical cut for social.'),
        ('Do you film workouts?', 'Yes. A one-hour Workout Video is filmed at your gym, field or track.')],
   svc='Sports highlight video production'),
 'headshots': dict(file='headshots.html', hero='9350', parent=('portraits.html', 'Portraits'), label='portraits',
   title='Headshot Photographer in Charlotte, NC | Diamond Visionz',
   desc='Professional headshots in Charlotte for $125 (35 minutes) and one-hour portrait and branding photoshoots for $175. Request your date.',
   h1='Professional headshots in Charlotte, NC', kicker='Portraits',
   sub='Headshots for $125 (35 minutes) and one-hour portrait and branding photoshoots for $175, for LinkedIn, team pages, acting and your brand.',
   intro='Clean, confident headshots with direction on posing, so you are not guessing in front of the camera. Need more looks, outfit changes or a location shoot for your brand? Book the one-hour photoshoot.',
   cover=['LinkedIn and business headshots', 'Team and company headshots', 'Coach and staff headshots', 'Actor and model headshots', 'Personal branding photos', 'Realtor and entrepreneur portraits'],
   pk=['Professional Headshots', 'Photoshoot'],
   related=[('portraits.html', 'Portraits and creative shoots'), ('media-day.html', 'Team media days (coach headshots included)')],
   pre='Professional Headshots', gal=['9350', '9343', '0748', '9403', '1048', '0753'],
   faq=[('How much are headshots?', 'A 35-minute headshot session is $125. A one-hour photoshoot is $175.'),
        ('Can you shoot our whole team?', 'Yes. Put the number of people in the booking form and we&rsquo;ll plan the session.'),
        ('What should I wear?', 'Solid colors you feel good in. Bring a second outfit if you want options.'),
        ('How long is a headshot session?', '35 minutes. For more outfits or locations, book the one-hour photoshoot.')],
   svc='Headshot photography'),
}

MORE = {'sports': [('Game day, start to finish', 'Game day coverage starts before kickoff. We catch the walkout, warmups and the sideline energy, then follow the action through the last whistle and the post-game moments with family. Parents booking for one athlete get a gallery built around their player, not a generic team album.'), ('Built for recruiting and social', "Recruiters and followers scroll fast. Clean action shots, a strong portrait and a short highlight video give an athlete everything they need for a profile, a commitment post or a senior night graphic. Every package is delivered digitally so it can go straight to Instagram, X or a coach's inbox.")], 'events': [('Plan the night, then enjoy it', 'Send us the timeline and a short must-have list: the people, the toast, the cake, the reveal. We cover the planned moments first, then work the room for candids so nobody gets left out of the gallery.'), ('Recap videos people actually watch', 'Event Videography covers four hours and is cut into a recap that is short enough to share. Toasts and speeches are captured cleanly so the words land, and the dance floor gets its own energy.'), ('Nightlife and promo content', 'Clubs, lounges and party hosts book the Nightlife Video Shoot for promo content: the line outside, the DJ, the bottles and the crowd. We shoot for low light and edit for social so the next event sells itself.')], 'portraits': [('Locations around Charlotte', 'Charlotte has no shortage of backdrops. Murals and graffiti walls for streetwear and artist shoots, parks and fall trees for families, and Uptown streets for branding. Tell us the vibe in the booking form and we will suggest a spot that fits it.'), ('Family sessions without the stress', 'Big families take planning. We set up the full group first while everyone is fresh, then break into couples, siblings and grandparents. Kids get breaks, and the session keeps moving.')], 'media-day': [('How to plan your media day', 'Send the roster count, the date and the location in the booking form. Have players in full uniform with helmets, and line up the order by position so the day runs on time. Seniors and captains photos are easiest at the end, once everyone is warmed up in front of the camera.'), ('What the program gets', 'Every player gets portraits that work for game day graphics, senior banners and recruiting profiles. The program gets team and position group photos, coach headshots, and a stack of content to post all season long.')], 'highlight-videos': [('What makes a highlight video work', 'Lead with your best play, keep it tight, and make sure coaches can find you. We put your jersey number up front, cut out the dead time between snaps, and set it to music that fits the energy without drowning out the hits.'), ('Team mixes for weekly hype', "Programs book the Team Gameday Highlight Mix to post a hype video after every game. It keeps players, parents and boosters engaged, and it gives the school's socials something worth sharing every Friday or Saturday."), ('Workout videos', 'The off-season is where the work happens. A one-hour Workout Video captures speed, strength and drill work at your gym, field or track, cut for social so followers and coaches see the progress.')], 'headshots': [('Headshots for teams and coaches', 'Booking a whole staff? Put the headcount in the form and we will run everyone through quickly with the same lighting and background, so the team page looks consistent. Coaches booking a team media day get their headshots included.'), ('What to wear and bring', 'Solid colors photograph best. Skip busy patterns and bring a second top if you want options. For acting and modeling headshots, keep makeup natural and hair the way you usually wear it, so the photo looks like you on your best day.'), ('Where your headshot goes', 'Use it on LinkedIn, your company team page, your realtor or agent profile, a speaker bio, or your Instagram. One strong, current headshot does more for a first impression than a dozen old selfies.')]}

def more_html(key):
    return ''.join(f'<h3 class="h3 mt-s">{h}</h3><p>{p}</p>' for h, p in MORE.get(key, []))

def build_service(key):
    c = SERVICE_PAGES[key]
    cover = ''.join(f'<li>{x}</li>' for x in c['cover'])
    service_ld = {'@context': 'https://schema.org', '@graph': [BUSINESS_STUB, {
        '@type': 'Service', 'name': c['svc'], 'serviceType': c['svc'], 'provider': {'@id': BUSINESS_ID},
        'areaServed': {'@type': 'City', 'name': 'Charlotte, NC'}, 'url': DOMAIN + '/' + c['file'].replace('.html', ''),
        'offers': [offer_ld(n) for n in (c.get('pk') or [x[0] for x in PACKAGES[key]]) if n in PRICE]}]}
    crumbs = [('Home', DOMAIN + '/')]
    if c.get('parent'):
        crumbs.append((c['parent'][1], DOMAIN + '/' + c['parent'][0].replace('.html', '')))
    crumbs.append((html.unescape(re.sub('<[^>]+>', '', c['h1'])), DOMAIN + '/' + c['file'].replace('.html', '')))
    service_ld['@graph'].append({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(crumbs)]})
    rel = ''
    if c.get('related'):
        rel = '<p class="related">Go deeper: ' + ' &middot; '.join(f'<a href="{h}">{t}</a>' for h, t in c['related']) + '</p>'
    b = head(c['title'], c['desc'], c['file'], extra_ld=[service_ld, faq_ld(c['faq'])],
             og_img=imgf(c['hero'], 1280, 'jpg'), og_alt=PHOTOS[c['hero']][1], hero=c['hero'])
    b += nav(c['file'], '#book-top')
    b += f'''
<main id="main">
<section class="hero hero-page">
  {pic(c['hero'], '100vw', 'hero-img', eager=True)}
  <div class="hero-shade"></div>
  <div class="wrap hero-in">
    <p class="kicker">{c['kicker']} &middot; Charlotte, NC</p>
    <h1 class="h1">{c['h1']}</h1>
    <p class="hero-sub">{c['sub']}</p>
    <div class="hero-ctas"><a class="btn" href="#book-top">Book a Shoot</a><a class="btn btn-ghost-l" href="#work">See the Work</a></div>
  </div>
</section>

<section class="sec"><div class="wrap sub-grid">
  <article class="sub-art">
    <p class="eyebrow">What we cover</p>
    <h2 class="h2">Every angle, start to finish.</h2>
    <p class="lead">{c['intro']}</p>
    <ul class="ticks">{cover}</ul>
    <h2 class="h2 mt">Packages</h2>
    {packages_html(key, c.get('pk'))}
    {more_html(key)}
    {rel}
  </article>
  <aside class="rail">
    <div class="rail-form" id="book-top">{form('rail-form', 'Check your date', c['pre'], compact=True)}</div>
  </aside>
</div></section>

<section class="sec alt" id="work"><div class="wrap">
  <p class="eyebrow">Recent {c.get('label', key)}</p><h2 class="h2">From the camera roll.</h2>
  {gallery(c['gal'], filters=False)}
</div></section>

{process_html()}

<section class="sec" id="faq"><div class="wrap narrow">
  <p class="eyebrow">Questions</p><h2 class="h2">Good to know.</h2>
  {faq_html(c['faq'])}
</div></section>

{book_section(c['pre'])}
</main>
{LIGHTBOX}'''
    b += footer()
    write(c['file'], b)

def build_simple():
    # thanks
    b = head('Request Received | Diamond Visionz', 'Your booking request is in. Diamond Visionz will confirm your date and your total.', 'thanks.html', noindex=True)
    b += nav('thanks.html', 'index.html#book')
    b += f'''<main id="main"><section class="sec center-page"><div class="wrap narrow center">
  {LOGO}
  <p class="eyebrow">Request received</p>
  <h1 class="h1 dark-t">We got it. Your date is next.</h1>
  <p class="lead">We&rsquo;ll check the calendar and confirm your date and total. Need it faster? Call or text <a href="tel:{PHONE_E164}">{PHONE}</a>.</p>
  <div class="hero-ctas"><a class="btn" href="index.html#work">Browse the Work</a><a class="btn btn-ghost" href="{IG_URL}" rel="noopener" target="_blank">Follow {IG_HANDLE}</a></div>
</div></section></main>'''
    b += footer(with_map=False)
    write('thanks.html', b)
    # 404
    b = head('Page Not Found | Diamond Visionz', 'That page is not here. Head back to Diamond Visionz sports, event and portrait photography in Charlotte.', '404.html', noindex=True, canonical=False)
    b += nav('404.html', 'index.html#book')
    b += f'''<main id="main"><section class="sec center-page"><div class="wrap narrow center">
  <p class="eyebrow">404</p><h1 class="h1 dark-t">Missed that one.</h1>
  <p class="lead">The page you wanted isn&rsquo;t here. Try one of these.</p>
  <div class="hero-ctas"><a class="btn" href="index.html">Home</a><a class="btn btn-ghost" href="sports.html">Sports</a><a class="btn btn-ghost" href="events.html">Events</a><a class="btn btn-ghost" href="portraits.html">Portraits</a></div>
</div></section></main>'''
    b += footer(with_map=False)
    write('404.html', b)
    # privacy
    b = head('Privacy Policy | Diamond Visionz', 'How Diamond Visionz handles the information you send through the booking form.', 'privacy.html')
    b += nav('privacy.html', 'index.html#book')
    b += f'''<main id="main"><section class="sec"><div class="wrap narrow prose">
  <p class="eyebrow">Privacy</p><h1 class="h1 dark-t">Privacy policy</h1>
  <p>When you send a booking request, we receive your name, phone, email, the shoot details you enter, and the page and link you arrived from (for example an Instagram or Google link). We use it only to answer your request, schedule your shoot and send your gallery.</p>
  <p>The form is delivered to our inbox by FormSubmit. We don&rsquo;t sell your information. Your browser may store how you found us for up to 30 days so it can be attached to your request.</p>
  <p>If you give us your number, we may call or text you about your booking. Reply STOP to opt out of texts any time.</p>
  <p>To have your information removed, email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</div></section></main>'''
    b += footer()
    write('privacy.html', b)

def build_meta():
    import datetime
    today = datetime.date.today().isoformat()
    pages = ['index.html'] + [c['file'] for c in SERVICE_PAGES.values()] + ['privacy.html']
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
    for p in pages:
        u = DOMAIN + '/' + ('' if p == 'index.html' else p.replace('.html', ''))
        src = open(os.path.join(SITE, p), encoding='utf-8').read()
        imgs = []
        for m in re.findall(r'<img[^>]+src="(img/[^"]+-1280\.jpg)"', src):
            if m not in imgs:
                imgs.append(m)
        im = ''.join(f'<image:image><image:loc>{DOMAIN}/{m}</image:loc></image:image>' for m in imgs)
        sm += f'  <url><loc>{u}</loc><lastmod>{today}</lastmod>{im}</url>\n'
    sm += '</urlset>\n'
    write('sitemap.xml', sm)
    write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n')
    rates = ''.join(f'- {n} ({ln}): {p}\n' for g, n, ln, p, note in PRICES)
    write('llms.txt', f'''# {BRAND}

> Charlotte, NC photography and videography studio, shooting since {SINCE}. Specialty: sports media (game day photos, team media days, highlight mixes, workout videos). Also event and nightlife video, headshots, photoshoots and music videos.

- Book: {DOMAIN}/#book (online booking request form)
- Phone: {PHONE}
- Email: {EMAIL}
- Instagram: {IG_URL}

## Rates (updated {PRICES_UPDATED})
{rates}- Event photography, creative and music video: custom quote

## Pages
- [Sports]({DOMAIN}/sports): game day photos, media day, highlight mixes, workout video
- [Events]({DOMAIN}/events): event videography, nightlife video, event photography
- [Portraits & creative]({DOMAIN}/portraits): headshots, photoshoots, music video
- [Team media days]({DOMAIN}/media-day): $40 per athlete, 15-athlete minimum, coach headshots included
- [Highlight videos]({DOMAIN}/highlight-videos): player $225, team $300, workout $199
- [Headshots]({DOMAIN}/headshots): $125 for 35 minutes
''')

    cname = os.path.join(SITE, 'CNAME')
    if CUSTOM_DOMAIN:
        write('CNAME', CUSTOM_DOMAIN + '\n')
    write('.nojekyll', '')

def build_icons():
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><rect width="40" height="40" rx="8" fill="#0B0D10"/>'
           '<path d="M8 15 L14 7 H26 L32 15 L20 33 Z" fill="none" stroke="#7FD4F5" stroke-width="2.4" stroke-linejoin="round"/>'
           '<path d="M8 15 H32 M14 7 L17 15 L20 33 L23 15 L26 7" fill="none" stroke="#7FD4F5" stroke-width="1.6" stroke-linejoin="round"/></svg>')
    write('favicon.svg', svg)

def main():
    build_index()
    for k in SERVICE_PAGES:
        build_service(k)
    build_simple()
    build_meta()
    build_icons()
    print('built')

if __name__ == '__main__':
    main()
