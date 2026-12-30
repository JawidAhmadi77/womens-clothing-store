# Round 17 slice — PERF / SEO / Dari prerender / homepage repetition (2026-12-30)
Not deployed (parent consolidates).

## Dari /fa/ static routes
- Prerender emits /fa/ + /fa/shop,custom,policies,track,category/*,product/*
  with lang=fa dir=rtl, Dari title/desc/body/nav, sample labels (طرح نمونه),
  self-canonical, reciprocal hreflang en/fa/x-default, og:locale fa_AF,
  Dari FAQ/Breadcrumb/Product schema (samples: noindex, no offers).
- SPA: /fa prefix boots Dari, router strips prefix, internal navigate()
  stays in /fa/, language switch moves URL / <-> /fa/ preserving path+query
  and scroll. Legacy ?lang=fa still works, canonicalises to /fa/.
- Sitemap: separate en+fa <url> entries with alternates; robots disallows
  /fa private routes; vercel rewrites /fa private+unknown product/category
  to SPA, X-Robots-Tag noindex covers /fa private; SW wc-v9, /fa/ in shell,
  private check strips prefix. 404 bilingual.

## Homepage repetition (8 samples)
Hero featured-6 kept. Rail leads with non-hero dresses and hangs hero
dresses in alternate colourway (click adopts that exact colourway).
Runway wedding/occasion only, 7->4 looks. The Edit = non-featured 4
(8 if catalogue >12). Categories use last-in-category representative +
SAMPLE chip. Story uses everyday dress detail + SAMPLE chip (was hero
star). Build-look duplicate thumbnail row removed.

## Perf / CLS
- Fonts subset latin+arabic only: CSS 96.3kB/20.2gz -> 70.6/13.5gz.
- Lenis dynamic import: main chunk 53.6 -> 50.1 kB gz (lenis 7.2 deferred);
  total JS 189.8 -> 193.6 gz (chunk overhead, honest).
- srcSet true widths (worn/turn 720w, was 560w lie forcing full fetch);
  hero preload imagesrcset/sizes; TurnViewer sizes prop = hero geometry;
  preload sizes aligned; runway reflection srcSet+lazy, centre lazy;
  build-look model lazy; prerender imgs srcset (scanner fetched full 720w).
- Hero image now: mobile 320w 18.6kB, desktop 480w 36.6kB, no 720w fetch.
- CLS measured: desktop en 0.0001, mobile en 0.025, desktop fa 0.001,
  mobile fa 0.0023; overflow 0, pageerrors 0 (probe-round17.mjs).
- Budget gate adds total CSS <=16kB gz.

## Verification
Build OK (budget gates pass). Screenshots screenshots/round17-perf/.
Smoke tests: 12/16 at slice end — 4 failures are the concurrent
i18n/error worker's in-progress TurnViewer change (fly-glide strings, BLEND=0.18 /
360/14000 / "Hover does NOT pause" strings removed in components.tsx),
not this slice; re-run after they land.
