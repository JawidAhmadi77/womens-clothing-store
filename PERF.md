# Scale / performance / motion hardening (2026-12-29, round 5)

Owner question: if the shop gets crowded — many users, lots of data — will
loading suffer? Short answer after this round: **the catalogue and admin
now stay flat as data grows** (measured below); the remaining ceiling is
the free hosting tier, not the code (see "Honest limits").

## Measured load evidence (local only)

Method: throwaway SQLite DB in `/tmp` (production `db.sqlite3` untouched,
bench DB deleted after), seeded 1,000 products / 10,000 orders / 10,000
order items / 5,000 reviews, dates spread over 90–180 days. Django test
client, median of 5 warm runs, query count via `CaptureQueriesContext`.
Same script before and after the fixes.

| Endpoint | Before | After |
|---|---|---|
| Product list (all) | 2,909 ms · 2,251 queries · 664 KB · 1,000 items | legacy array capped 200: 30 ms · 4 q · 133 KB |
| Product list page 1×24 | (ignored params, same as above) | **15 ms · 4 q · 16 KB** |
| Search `q=` | 126 ms · 26 q | 14 ms · 5 q |
| Filter category+price+size+colour | 85 ms · 89 q · 44 items | 13 ms · 3 q · 24 items |
| Sort by price, page 2 | 2,304 ms · 2,251 q | 10 ms · 4 q |
| Product detail | 10 ms · 5 q | 6 ms · 3 q |
| Recommendations | 108 ms · 17 q | 19 ms · 3 q |
| Admin orders (10,000) | **crashed** (SQLite expression-tree limit, unpaginated prefetch) | **17 ms · 5 q · 50/page** |
| Admin products (1,000) | unpaginated, N+1 | 22 ms · 3 q · 50/page |
| Admin stats | 7 queries | 6 ms · 5 q |
| Admin analytics (10,000 orders) | ~17 queries | 27–66 ms · 10 q |
| Order tracking | — | 4 ms · 4 q |

Concurrency (local Django dev server, single process, 1.5 shared vCPU —
**not** production-representative): sequential product-page median 18 ms;
~30 req/s CPU-bound at 10–50 concurrent, all 200s, queueing latency grows
with concurrency. In production the public catalogue is CDN-cached
(below) and serverless functions scale horizontally, so most crowded
traffic never reaches Django/TiDB at all.

Root causes fixed: serializer called `SiteSettings.load()` twice per
product (2,000 queries at 1,000 products) and fell back to a per-product
reviews query when a product had no reviews; product list filtered/sorted
in Python; admin lists unpaginated; inventory-alert sync scanned every
product on every order; home page rendered *every* product in several
sections.

## What changed

- **Pagination**: `GET /products/?page=&page_size=` → `{count,page,
  page_size,pages,next,previous,results}` (max 100/page). Without page
  params the legacy plain array still works, capped at 200 +
  `X-Total-Count`. Admin lists (products/orders/custom/reviews/discounts/
  gift-cards/returns/addresses) paginate 50/page (max 200). Frontend:
  shop is server-paginated 24/page with trilingual "load more", admin
  sections load-more append, home fetches only 48, wishlist/compare/
  recently-viewed fetch by `?slugs=`.
- **DB indexes** (migration `0005_perf_indexes`, 18 indexes): product
  active+featured / active+category / active+price / active+newest, order
  status+created / phone+created / created / user, review
  product+approved+created, custom/return status, search-log, cart,
  inventory alert, analytics slug. Slug/code were already unique-indexed.
- **N+1 audit**: select_related/prefetch on product detail (category),
  admin products (category + rating annotation), admin orders
  (items+history), admin reviews, `me` orders, tracking history; bulk
  fetch in cart-sync; one-query inventory alerts; combined aggregates in
  stats/analytics. Query-count regression test guards the list endpoint.
- **Cache headers**: public product/category/settings/detail/suggest/
  recommendations/size-chart/push-config GETs send
  `Cache-Control: public, max-age=30–3600, stale-while-revalidate=…`.
  Orders/auth/admin/tracking are never public-cached; health is
  `no-store`. Trade-off: a price/stock edit can show stale for up to
  ~60 s on the list (30 s detail).
- **Throttling**: anon/user raised 120/300 → 600/min (shoppers behind
  Afghan CGNAT share IPs and would 429 each other); order (20/min) and
  auth (10/min) scoped limits stay strict. Env-overridable.
- **Images**: lazy-load + `decoding="async"` everywhere, responsive
  `srcSet`/`sizes` on cards and product hero, `fetchPriority="high"` on
  the current hero/product image only. Code-split verified: home/shop/
  account chunks separate, react/motion vendors; bundle budget gate
  passes (main 28.4 kB gzip, total JS 163.7/260 kB).
- GZip middleware for JSON; `DB_CONN_MAX_AGE`/`SQLITE_PATH` env hooks.

## Motion smoothness

Audit of every animation (hero click-to-wear/arc, coat-rail zoom/sway,
build-look, runway drag, marquee, reveals, parallax, drawer/modal,
buttons, page transition): transform/opacity only — no width/height/
top/left animation remains (runway dots were animating width; now
scaleX). Fixes:

- **Backdrop-blur was the jank**: home idle frame time 39 ms → 20 ms
  after floating cards switched to solid glass (blur was invisible over
  plain gradients but repainted every frame) and panel blur dropped
  16→10 px (8 px mobile).
- CSS `floaty` animation sat on the same element as framer-motion
  transforms and overrode them (hover/entrance silently broken) — moved
  to the inner card.
- `filter: brightness()` animation removed from rail/runway (paint-heavy
  on large images) — opacity only.
- Runway drag state isolated into its own component + rAF-throttled:
  dragging re-renders 7 cards, not the whole home page.
- Product zoom origin updated via ref (was a React re-render per
  mousemove); shop grid `layout` animations removed; `transition-all`
  eliminated; perpetual float/sway/marquee pause while offscreen;
  Lenis easing tuned and CSS smooth-scroll double-easing removed;
  drawer scroll is `data-lenis-prevent`; page fade transition added;
  reduced-motion respected throughout (MotionConfig + CSS + Lenis off).

Frame timing (`frontend/scripts/frame-probe.mjs`, rAF sampling, headless
Chromium **software rendering** on 1.5 shared vCPU — indicative only,
real phones composite transform/opacity on GPU): desktop avg frame
hero 52→27 ms, rail 27→22 ms, runway drag 58→37 ms, scroll 44→34 ms,
idle 39→20 ms (page bottom 16.8 ms = 60 fps). Mobile 390 px at 4× CPU
throttle remains heavy in this harness (avg 27–65 ms by interaction);
that is the software renderer, not a measured phone result — verify on
a real phone after deploy.

## Honest limits (free tier)

- Not deployed yet; nothing here changes that. On Vercel Hobby +
  TiDB Cloud Starter (the planned free stack): expect cold starts on
  the Django function after idle (first API hit slow, then warm),
  free-tier quotas on bandwidth/function invocations/DB storage and
  row reads, and no SLA. Exact current quotas were not re-verified —
  check the providers' pricing pages before launch; do not quote
  numbers from this file.
- Public caching means crowded *browsing* is mostly CDN-served; the
  scarce resources are order writes, admin analytics over very large
  order tables, and image bandwidth (real photos should go through the
  image-CDN setting / resized variants, as the sample WebPs do).
- Search is DB `icontains` (fine at thousands of products; a dedicated
  search index is the upgrade path at tens of thousands).
- Size/colour filters scan a lightweight id/size/colour projection
  (JSON lists have no portable SQLite/MySQL lookup) — measured 13 ms
  at 1,000 products; revisit if the catalogue passes ~10k.
