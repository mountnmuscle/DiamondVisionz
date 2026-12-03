# Diamond Visionz website — build spec

Rebuild: `python3 build.py && python3 audit.py && python3 seo_check.py` (both checkers must pass). GitHub Pages serves `docs/` from `main` at https://mountnmuscle.github.io/DiamondVisionz/ — push to main and it redeploys.

## Owner inputs still open
1. **Phone**: set to 704-891-0308 (Nubi's cell). Change `PHONE` / `PHONE_E164` in build.py if different.
2. **Domain**: DONE Dec 2 2026 — diamondvisionz.com is live (Squarespace DNS in Nubi's account, CNAME in docs/). For the record, the order that kept it from going down:
   1. Squarespace DNS: delete the Squarespace Defaults, add A @ 185.199.108.153 / .109 / .110 / .111 and CNAME www -> mountnmuscle.github.io.
   2. Wait until `diamondvisionz.com` resolves to 185.199.x.x.
   3. GitHub repo Settings -> Pages -> Custom domain: diamondvisionz.com, Save, then tick Enforce HTTPS once it's offered.
   4. build.py: `DOMAIN = 'https://diamondvisionz.com'`, `CUSTOM_DOMAIN = 'diamondvisionz.com'`, rebuild, run both checkers, push.
   build.py never deletes docs/CNAME, so the file GitHub writes in step 3 survives rebuilds.
3. **Booking inbox**: the forms post to FormSubmit → diamondvisionz1215@gmail.com. The FIRST real submission triggers a one-time "Activate form" email to that inbox. Click it or no leads arrive.
4. **Prices**: live as of Dec 2 2026 (owner approved, set a little under Charlotte rates on purpose). Single source: `PRICES` in build.py, which feeds the homepage rates, every package card, the form's service list and llms.txt. audit.py check 13 fails any $ figure not on that list. Change a price there, rebuild, done. Event photography and music video stay custom-quote.
5. **Google Business Profile**: none yet. Once it exists, add its URL to `sameAs` and a review link.

## Rules baked in (from past builds)
- Flat pages, relative links, no leading slash (required: the site lives under the /DiamondVisionz/ subpath). Assets only in img/ and fonts/.
- Mobile menu is a sibling of the header; IIFE + stopPropagation; ESC / outside click / link click close it.
- Every Book button lands on a form under the nav (scroll-margin). Sub-pages promote the form above the content on mobile.
- Phone field: 10-digit pattern; SMS consent directly under it; honeypot; thanks page via `_next`.
- Lead source / UTM / landing page stamped into every form, remembered 30 days.
- Photos: 720/1280/1920 in WebP + JPEG with real srcset widths (audit checks the real pixel width).
- Only Inter is preloaded (body text). Never regex-minify the CSS (calc() spaces).
- thanks + 404 are noindex, out of the sitemap, 404 has no canonical.
- No street address, no hours, no review counts, no invented prices or turnaround promises.
- Section classes must not reuse text classes (`.hero-sub` collision squeezed sub-page heroes to 583px once).

## SEO (Dec 2 2026 sweep)
- 7 indexable pages, each aimed at its own search: home, sports, events, portraits, media-day, highlight-videos, headshots. Each page's own copy (excluding shared template) is checked at 300+ words; city pages deliberately NOT built (doorway-page risk).
- First ~200 characters after every H1 state the service, Charlotte and the price, because AI answer tools read that and little else.
- Schema: ProfessionalService + OfferCatalog (home), Service + Offer + BreadcrumbList + FAQPage (every service page). seo_check.py fails if a schema price or FAQ isn't visible on the page.
- Images: descriptive filenames, image sitemap with lastmod. Phones get portrait hero crops (`-m600/-m800`) — took the homepage from 89 to 93-94 in Lighthouse (LCP 3.7s -> 3.0s). Measured 3 runs each; an earlier, heavier crop measured WORSE (84) and was replaced.
- robots.txt and llms.txt only count at the domain root, so they do nothing on the github.io subpath — they start working once diamondvisionz.com is live.
- Off-site is what wins the local map pack: Google Business Profile (Nubi's account), steady real reviews, consistent name/phone on every listing. See the owner checklist PDF.
