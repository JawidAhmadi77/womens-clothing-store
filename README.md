# Women's Clothing Store — real full-stack codebase

Luxury bilingual (English / Dari) women's clothing store. English is the default; Dari is RTL. Pashto was removed user-facing on 2026-12-29 by owner instruction.
React + TypeScript + Vite + Tailwind + Framer Motion + Lenis frontend,
Django + Django REST Framework + JWT backend, MySQL (TiDB-compatible) via env,
SQLite only as local dev/test fallback.
**LIVE since 2026-12-29** (owner approved «اوس یې ژوندی کړه»):
store https://womens-clothing-store.vercel.app ·
API https://womens-clothing-api.vercel.app/api/v1 ·
TiDB Cloud Starter (Singapore, db `womens_clothing`, separate from VESTA),
both Vercel projects pinned sin1. Sample designs/prices still labelled
نمونه/sample until the owner's real name/photos/prices/links replace them.
Seeded WELCOME10 was deactivated before going live (not owner-confirmed).
Admin login: `ADMIN-LOGIN.txt` (private, never in ZIP/git).

Real-path routing with full-content prerendered HTML (home/shop/category/
product/policy) + meta/OG/Product/Breadcrumb/FAQ JSON-LD, sitemap index
(`frontend/scripts/prerender.mjs`, set `SITE_URL` at build for absolute
canonical/sitemap), PWA manifest + service-worker offline shell, bundle
budget gate in build, shop filters/search suggestions/compare/recently-viewed/
back-in-stock notify, gift cards, loyalty points, address book, password
reset with email outbox (set `EMAIL_HOST` etc. for real sending; without it
mail is queued honestly as `queued_no_smtp`), admin image upload, order CSV
export, sales analytics, TOTP 2FA with hashed recovery codes, session list/
revoke + refresh rotation with server-side blacklist (httpOnly cookie option),
admin audit log, order timeline, returns/exchange requests, size-fit
recommender, bulk product edit + CSV import, inventory alerts, zero-result
search analytics, abandoned-cart records (no email sending claimed),
garment video stage + drag 360 frame viewer (ready for real media),
multi-currency display (AFN/USD/EUR, admin-set rates, orders charged in AFN),
personalized recommendations (recently viewed + saved size profile),
push-notification-ready (set VAPID_PUBLIC_KEY/VAPID_PRIVATE_KEY; honestly
unconfigured without them), sales funnel analytics, full store backup export
(admin, secret-free), image CDN base setting, health endpoint with DB check +
X-Request-Id/timing headers, SSR server (`npm run build && SITE_URL=...
API_ORIGIN=... npm run start:ssr` serves prerendered routes + API proxy),
COD + optional bank/Western Union instructions
(admin-enabled, blank by default). Card payment is env-ready only
(`STRIPE_SECRET_KEY`), never faked.

Sample designs/prices are clearly labelled نمونه/sample. The owner replaces
business name, photos, prices, Facebook/Telegram/WhatsApp links in Admin
(or via seed) before going live. No fake testimonials are included.

## TikTok luxury design (2026-12-29)
Patterns from watched TikTok videos (@codevibes_1, @mfa.web CIEL, @karma_commerce,
@ctrlroom.digital, Rainishop, @zee__dev, @atelier9design, @meem.abaya48):
hero arc of frosted glass cards + click-to-wear exact garment + floating glass buy
panel; clothing-rail section (garments on hangers, click zooms ~2x to centre,
neighbours recede, chevrons, "see it worn" crossfade to model); serif headlines
with italic accent, small-caps labels, hairlines; editorial sections, dark charcoal craft/story band, real footer; Round 6 removed marquee/lookbook/trust-row clutter for a clean minimal-luxury layout with less text, search overlay, newsletter, FAQ, breadcrumbs, quick-add, sale/low-stock signals, size-chart table, share row, and consistent Lucide-style stroke icons plus real Facebook/Telegram/WhatsApp brand icons;
product detail zoom, sticky mobile add-to-bag. Palette ivory/charcoal/taupe/
blush/burgundy only — no green, gold or teal. Reduced-motion respected.

## Run locally
Backend:
```
cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate && .venv/bin/python manage.py seed_store
.venv/bin/python manage.py createsuperuser   # owner admin account
DJANGO_DEBUG=1 .venv/bin/python manage.py runserver 127.0.0.1:8000
```
Frontend:
```
cd frontend && npm install && npm run dev   # http://localhost:5173 (proxies /api)
```

## Scale/perf/motion (round 5, 2026-12-29)
Paginated catalogue + admin lists, DB indexes (migration 0005), N+1 fixes,
public Cache-Control with stale-while-revalidate, motion hardening
(transform/opacity only, solid-glass floating cards, isolated runway drag).
Measured at 1,000 products / 10,000 orders locally: product page 15 ms /
4 queries (was 2.9 s / 2,251 queries unpaginated); admin orders paginated
(was crashing at 10k). Full numbers, method and free-tier limits: PERF.md.
Frame probe: `node frontend/scripts/frame-probe.mjs` (servers running).

## Tests
```
cd backend && .venv/bin/python manage.py test store
cd frontend && npm test && npm run build
node scripts/shoot.mjs   # screenshots + click-to-wear/order/admin probes (servers running)
npm run e2e              # route/overflow smoke (servers running)
```

## Independent audit 2026-12-29
From-scratch audit (desktop 1440 + mobile 390, all routes; languages later changed to EN/FA only) fixed: real 404
(unknown route + unknown product no longer show home/stale product), wishlist page,
shop category sync, cart quantity edit + stock cap, checkout discount preview + total,
form labels/autocomplete, emoji icons replaced with SVG, contrast (rose 2.3:1 -> 4.7:1),
reduced-motion (Lenis off + MotionConfig), Esc closes bag, admin create/delete design,
discount management, custom-order status, review delete, order detail, delivered-only
revenue + pipeline + low-stock stats; backend validation (phone/size/qty/measurements/
upload type+size/password), login + tracking throttling, cancelled-order restock,
security headers, DEBUG off by default. Tests: backend 11/11, frontend 5/5.
Still capped by: not deployed, sample name/photos/prices, no card payment/email/domain,
no real back/detail photography, hash routing (SEO), single-file frontend.

## Redeploy runbook (live since 2026-12-29)
Projects: `womens-clothing-api` (backend/), `womens-clothing-store` (frontend/),
team ahmad-jawids-projects, region sin1. Env already set in Vercel production
(backend: DJANGO_SECRET_KEY, DJANGO_DEBUG=0, DJANGO_ALLOWED_HOSTS,
DJANGO_SSL_REDIRECT=1, MYSQL_* + MYSQL_SSL=1, CORS_ALLOWED_ORIGINS, SITE_URL;
frontend: VITE_API_URL=https://womens-clothing-api.vercel.app/api/v1,
SITE_URL=https://womens-clothing-store.vercel.app for prerender canonical/sitemap).
Redeploy: `cd backend && vercel deploy --prod --yes`, same in frontend/.
Note: sandbox cannot TCP to TiDB, so migrate/seed/superuser ran once via a
temporary token-gated setup endpoint, removed + redeployed right after
(setup URL now 404). For future migrations repeat that pattern or run from a
machine with direct MySQL access. DB connection file `.deploy-db.env`
(chmod 600, excluded from ZIP) is kept locally for that.
Verify after deploy: `node frontend/scripts/live-verify.mjs`
(SKIP_BROWSER=1 for API-only order cycle; set ADMIN_USERNAME/ADMIN_PASSWORD).
4. In Admin: set real business name, Facebook/Telegram/WhatsApp, delivery fee;
   replace sample designs with real photos/prices (uncheck sample), add discount codes.
5. Optional later: custom domain, Stripe card payment (`STRIPE_SECRET_KEY` env-ready,
   not faked), SMTP email.

## Tomorrow's real-data checklist
Business name · own-work photos (card + worn pairs) · garment types & prices ·
ready-made vs custom · delivery area/fee · Facebook + Telegram links · WhatsApp number.


## International benchmark + EN/FA redesign (Round 6, 2026-12-29)
Compared against Zara, H&M, Mango, ASOS, Net-a-Porter, and Farfetch using public
search/text fetch only (no competitor sign-in/checkout). Full dimension table,
evidence, honest re-score (**81.2/100**), and remaining gap split: `COMPARISON.md`.
Owner changes applied: Pashto removed user-facing, English default + Dari RTL,
clean minimal-luxury palette (ivory/charcoal/taupe/blush/burgundy; no green/gold/teal),
less text/clutter, real professional icons, search overlay, newsletter endpoint,
on-sale filter, breadcrumbs, quick-add, size chart, share row, FAQ, mobile checkout
overflow fix. Backend dormant Pashto DB columns remain with defaults to avoid a risky
migration, but serializers/API/UI do not expose them.
