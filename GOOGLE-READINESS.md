# Google readiness — checked 2026-12-30

## Verdict: NO — not ready to submit to Google yet
Technical SEO is ready. The business content is not: sample name
("Sample Atelier"), sample photos, sample prices, no real contact links,
no custom domain. Submitting now teaches Google the wrong business name
and sample catalogue; fixing that later means re-indexing and lost trust.
Order: real name/photos/prices/links → domain → Search Console + sitemap.

## Checklist (code side)
| Item | State |
|---|---|
| HTTPS, mobile viewport, responsive | ✅ |
| robots.txt + sitemap index (pages+categories; products only when real) | ✅ live verified |
| Sample products: noindex, excluded from sitemap, JSON-LD without offers/price, not orderable | ✅ |
| Canonical per page; fa alternate canonicalises to itself (?lang=fa) | ✅ fixed this round |
| hreflang en/fa/x-default in head + sitemap | ✅ (FA via JS render; no /fa/ prerender yet) |
| Unique titles/descriptions, OG/Twitter, og:image 720×1280 real dims | ✅ |
| JSON-LD ClothingStore/Breadcrumb/Product(no offers for samples)/FAQ | ✅ valid JSON |
| Prerendered full content per route, real 404 + noindex | ✅ live 404 verified |
| Private pages noindex (meta + X-Robots-Tag header): admin/account/checkout/wishlist/compare/reset/track | ✅ live header verified |
| Alt text, headings, internal links (nav/footer/breadcrumbs) | ✅ |
| Search Console verification slot (GOOGLE_SITE_VERIFICATION env) | ✅ ready, empty |
| Domain swap = one SITE_URL env | ✅ |
| Policies page EN/FA (delivery/exchange/payment/privacy/contact-honest) | ✅ thin until real details |
| Core Web Vitals | ⚠️ JS 189.6kB gzip total, CLS 0.015/0.042 measured round12; hero image heavy, free-tier cold starts |
| Contact info / About / real reviews | ❌ placeholders honest, waiting real details |
| Real catalogue indexable | ❌ 8 samples only, correctly excluded |

Score: technical Google-readiness ~85/100. Content/business readiness ~30/100.
Overall submit-readiness: NO until blockers below clear.

## Blockers (owner inputs)
1. Real business name + domain choice + payer (~$11–12/yr)
2. Real own-work photos + prices (white-background photos planned)
3. Facebook/Telegram/WhatsApp links, delivery area/fee
4. Then: set SITE_URL + GOOGLE_SITE_VERIFICATION, redeploy, Search Console
   verify, submit sitemap.xml, request indexing home/shop/categories.
   Indexing takes days–weeks; ranking is never guaranteed.
5. Vercel Hobby is non-commercial; selling needs Pro $20/mo.

## Fixed this round
hreflang/canonical self-reference for fa; /track noindex + out of sitemap;
empty products sitemap omitted from index; schema/OG name unified to
Sample Atelier; product titles carry brand; descriptive alt; FAQ schema
off homepage; policies payment/privacy/contact sections; X-Robots-Tag
headers; sitemap/robots cache headers. Build+tests 16/16, redeployed,
live sitemap/robots/404/X-Robots-Tag verified.
