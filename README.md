# Diamond Visionz website — build spec

Rebuild: `python3 build.py && python3 audit.py` (audit must say 0 errors). GitHub Pages serves `docs/` from `main` at https://mountnmuscle.github.io/DiamondVisionz/ — push to main and it redeploys.

## Owner inputs still open
1. **Phone**: set to 704-891-0308 (Nubi's cell). Change `PHONE` / `PHONE_E164` in build.py if different.
2. **Domain**: none yet, so `DOMAIN` is the GitHub Pages URL. Once a domain is bought: set `DOMAIN` to it and `CUSTOM_DOMAIN` to the bare host (writes docs/CNAME), rebuild, push, then point DNS at GitHub Pages.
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
