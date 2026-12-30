# International benchmark comparison — 2026-12-29

Live store: https://womens-clothing-store.vercel.app  
API: https://womens-clothing-api.vercel.app/api/v1

## Method and limits

Benchmarked Zara, H&M, Mango, ASOS, Net-a-Porter, and Farfetch through public web search and text fetch only. No live-browser session, account sign-in, cart, checkout, payment, or private account area was entered on competitor sites. Therefore competitor motion quality, exact checkout friction, account internals, and some accessibility behaviour could not be directly verified from fetched text. Findings below cite only features visible in fetched/search-indexed public pages or clearly labelled secondary size-guide summaries. Sample name, photos, and prices on our store remain labelled sample/نمونه; no fake reviews, testimonials, prices, or social links were added.

## Dimension-by-dimension comparison

| Dimension | What international sites show | What our store has now | Gap / severity | Round-6 action |
|---|---|---|---|---|
| Homepage / hero | Zara/Mango use image-led minimal editorial presentation; Net-a-Porter leads with editorial stories, edits, and frequent New In; ASOS is more promo-led. | Clean ivory editorial hero, large serif headline, short subline, click-to-wear model, arc garment cards, coat rail, build-your-look, runway, The Edit, categories, short FAQ. | Medium: real brand photography, campaign depth, and catalogue breadth are still missing. | Removed marquee/category rails/lookbook clutter, enlarged type, shortened copy, price-only arc labels, disciplined ivory/charcoal/taupe/blush/burgundy palette. |
| Navigation / search | Competitors expose deep category navigation, prominent search, suggestions, and visual-search/fit tools in some cases (ASOS Style Match/Fit Assistant visible in research). | Shop/Custom/Track navigation, EN/دری switcher, full-width search overlay with live product suggestions, thumbnails, prices, popular category chips, Enter-to-results, Esc close. | Medium: no visual search or personalised search ranking. | Added search overlay and popular categories; search honours `?q=`. |
| Category / filter / sort | H&M category pages show product counts, Filter, and Recommended sort; ASOS/NAP/Farfetch show badges, sale/new/low-stock signals, size/colour/body-fit filters, load-more, and multiple sorts. | Breadcrumbs, category heading, category chips, search, size/colour/price/in-stock/on-sale filters, Featured/Newest/Top rated/Price sorts, grid-density toggle, pagination/load patterns from API. | Low–medium: fewer facet types because catalogue is only 8 sample designs. | Added breadcrumbs, on-sale filter/API, top-rated sort presentation, density toggle, cleaner square controls. |
| Product page | Zara/Mango product pages commonly show model height and size worn; H&M shows article number, fit, garment measurements, ratings/reviews; NAP shows size-and-fit bullets/model measurements; Farfetch shows delivery estimate and duties transparency. | Exact card/worn pair, drag strip, fabric close-up, accordions, colour dots/name, size buttons, generic cm/in size chart, fit recommender, design code, stock, sale price/badge, delivery/returns/COD lines, share row, related designs, reviews only when real. | Medium: no model height/size-worn, true back/detail photography, video/360 media, or real reviews yet. | Added design code, colour presentation, size-chart table, share icons, delivery/returns/COD icon lines, sale presentation; hid sample description to reduce text. Fixed hooks-order bug. |
| Cart / checkout | International stores emphasise guest checkout, order summary, delivery choice/date, promo codes, saved details, and clear steps. Exact competitor checkout was not entered. | Bag drawer with quantity/stock controls, save-for-later, discount/gift/loyalty preview, guest COD checkout, Bag→Details→Done steps, confirmation code, tracking and optional WhatsApp confirmation. | Medium: no delivery-date promise, address autocomplete, or one-click wallet checkout. | Added steps, guest/secure note, save-for-later, confirmation actions; fixed mobile checkout horizontal overflow. |
| Payments | ASOS shows BNPL near price; NAP/Farfetch emphasise duties-included/DDP-DAP transparency; card/wallet options are standard internationally. | Cash on Delivery live; optional bank/Western Union instructions can be admin-enabled; Stripe code is env-ready only and not faked. | High: no live card/wallet/BNPL provider. Stripe/PayPal onboarding is not available for Afghanistan in the current setup. | Kept honest COD/payment presentation; no fake card claim. |
| Delivery / returns | NAP public pages show 28-day returns/free collection positioning; Farfetch shows estimated delivery and duties; Mango secondary summaries mention 30-day returns in some markets. | Phone confirmation before dispatch, size adjustment/exchange copy, tracking timeline, returns/exchange requests, admin delivery fee/settings. | Medium: real delivery area, fee, timing, and returns policy still need owner confirmation. | Shortened delivery/returns copy and added icon lines; no invented dates/fees. |
| Accounts / wishlist | Competitors provide accounts, saved items, order history, loyalty/membership tiers, and personal shopping at luxury level. | Accounts, address book, wishlist/add-all-to-bag, compare, recently viewed, loyalty, gift cards, password-reset outbox, TOTP 2FA, sessions/revoke. | Low–medium: email delivery and push sending need credentials/keys. | Added wishlist add-all and cleaner account/product actions. |
| Trust / reviews | ASOS/H&M show on-site ratings and fit reviews; NAP/Farfetch use authenticity, service, returns, and editorial trust signals. | Real moderated reviews only, sample labels, COD, tracking, policies, FAQ, newsletter, social placeholders clearly marked link coming soon until real links are supplied. | High until real brand/photos/prices/links/reviews exist. | Added short FAQ and newsletter; did not invent testimonials or ratings. |
| SEO / meta | Large retailers use indexable category/product pages, structured data, breadcrumbs, canonical/hreflang, sitemap, and rich metadata. | Real routes, full-content prerender for 17 routes, Product/Breadcrumb/FAQ JSON-LD, sitemap/robots, canonical, EN/FA/x-default hreflang only, real 404. | Medium: no custom domain; sample content limits search value. | Removed Pashto from prerender/hreflang/meta/offline/manifest; titles now EN/FA. |
| Performance | Large retailers use CDN imagery, caching, pagination, code splitting, and image optimisation at global scale. | Paginated API, indexes, N+1 fixes, cache headers, lazy/responsive images, code splitting, bundle budget; measured 1,000-product list at 15 ms locally and total JS 167.1 kB gzip in final build. | Medium: free-tier cold starts/quotas and no dedicated image CDN/SLA. | Kept perf work; verified build budget and live health/products. |
| Mobile UX | Competitors use sticky actions, bottom/filter patterns, large tap targets, and image-first grids. | Mobile bottom navigation, clean header, search overlay, product sticky actions from prior rounds, responsive grids, EN LTR/FA RTL, no horizontal overflow in checked home/shop/checkout after fix. | Low–medium: real-device smoothness still needs owner phone verdict. | Hid crowded mobile header icons, fixed logo truncation and checkout overflow. |
| Accessibility | Public text fetch cannot fully verify competitor accessibility. International standard expects labels, focus states, contrast, keyboard operation, reduced motion. | Aria labels EN/FA, dialog/search Esc handling, focusable controls, reduced-motion support, contrast-conscious palette, semantic breadcrumbs/steps. | Medium: no full screen-reader audit or formal WCAG certification. | Standardised real stroke/brand icons with aria labels; removed emoji/glyph icons. |
| Languages / RTL | International sites localise language/currency by market; RTL quality varies. | English default + Dari RTL only, per owner instruction. Pashto removed user-facing from UI/API/prerender/meta/offline/admin/seed labels. DB Pashto columns remain dormant with defaults to avoid risky migration, but serializers exclude them. | Low for requested scope; Pashto-speaking customers no longer have Pashto UI because owner explicitly ordered removal. | Completed EN/FA conversion and live grep checks. |
| Admin / operations | Large retailers have mature merchandising, analytics, inventory, returns, roles, audit, and fulfilment systems. | Owner admin for products/categories/settings/orders/custom orders/discounts/gift cards/reviews/outbox/analytics/funnel/audit/roles/backup/CSV/import/upload/bulk/inventory alerts. | Medium: no warehouse, courier integration, accounting, or multi-branch operations. | Admin forms converted to EN/FA; newsletter subscribers stored via outbox. |
| Motion / design polish | Zara/Mango minimal editorial; NAP luxury editorial; ASOS promo/product density. Competitor motion could not be verified by text fetch. | Click-to-wear exact garment, coat-rail zoom, build-your-look, drag runway, transform/opacity-focused motion, reduced-motion support, clean minimal-luxury palette, consistent Lucide-style stroke icons and real Facebook/Telegram/WhatsApp brand icons. | Medium: sample imagery and lower-resolution source photos cap luxury feel. | Major clean redesign: less text, more whitespace, sharper editorial corners, uppercase buttons, quieter glass, premium cards/header/footer. |

## Evidence from this round

- Frontend tests: 10/10 pass.
- Backend full test suite completed successfully; Round-6 specific tests: 2/2 pass, including no Pashto fields in API, newsletter, and on-sale filter.
- Production build: 17 prerendered routes; total JS 167.1/260 kB gzip.
- Local screenshots: `screenshots/round6/` desktop/mobile EN/FA home, click-to-wear, search, shop, product, footer, checkout. Checked screenshots show clean ivory/charcoal/burgundy palette, no green/gold/teal, real icons, EN/دری only.
- Screenshot probes: 0 console errors; no horizontal overflow on checked desktop/mobile EN/FA home/shop and mobile EN/FA checkout after fix; Pashto-word check false.
- Live verification after redeploy: health `db:true`; 8 products; product API has no `name_ps`; home/shop/product/custom/track/policies/sitemap returned 200; live HTML grep for Pashto markers returned 0; hreflang only `en`, `fa`, `x-default`.
- Live COD cycle: order `WC-3ACMLX`, 3,800 AFN, stock 25→24, admin cancel succeeded, stock restored 25, tracking returned cancelled status. Newsletter GET correctly returned 405; on-sale endpoint returned 200.

## Honest re-score

Weights: design 20, motion 10, shop 20, accounts/admin 10, performance 10, SEO 10, payments 10, code 10.

| Area | Score |
|---|---:|
| Design | 78 |
| Motion | 79 |
| Shop | 90 |
| Accounts/admin | 89 |
| Performance | 82 |
| SEO | 84 |
| Payments | 50 |
| Code | 89 |
| **Weighted total** | **81.2 / 100** |

Calculation: 15.6 + 7.9 + 18.0 + 8.9 + 8.2 + 8.4 + 5.0 + 8.9 = **81.2%**.

This is only slightly above the pre-deploy 80% because deployment and redesign help, but comparison with real international stores exposes the same hard caps: sample brand/photos/prices, only 8 designs, no live card payment, no email sending credentials, no custom domain, no real reviews/social links, and limited real photography/video. It would be dishonest to claim 90+ or 100.

## Remaining gap to 100

Approximate remaining 18.8 points:

- Real business name, own-work photos, real prices, Facebook/Telegram/WhatsApp links, deeper catalogue, back/detail/video/360 media, real reviews: **+8**
- Live card/wallet payment provider that can legally onboard and settle for the business: **+4**
- Email SMTP/Resend credentials for reset/order/newsletter sending: **+2**
- Custom domain and production brand trust signals: **+1.5**
- Remaining code/product depth: delivery-date logic, visual search, personalisation, push sending with VAPID keys, SSR hydration, formal accessibility audit, courier/accounting integrations: **+3.3**

Code alone cannot reach 100. The next real jump requires owner-supplied brand/photos/prices/links and external payment/email/domain setup.

## Addendum — Zara/H&M/Mango fetched evidence

Additional text-fetch/search evidence received after the first comparison draft:

- **Zara:** category fetches showed product names/prices/`NEW` badges and sale strikethrough percentages; one fetched product page returned only 15 lines, so gallery/size selector/cart/reviews were not verified from that fetch. Search-indexed Zara product pages commonly show model height and sometimes size worn, plus composition percentages. Zara delivery help fetched for Switzerland showed free ship-to-store in 3–5 working days, 15 days to collect, QR/e-receipt collection, home/drop-point options, and market-locked delivery. No Zara reviews or points loyalty were seen in fetched pages. Visual search/360 claims remained third-party only and unverified.
- **H&M:** richest fetch. Category pages explicitly stated product counts and applied filter/sort state, including Recommended and Lowest price. Product fetch showed six unique images with descriptive alt text, fit/construction description, sale/original price patterns, and Find in store. H&M membership evidence showed points/vouchers, Plus-tier benefits, Conscious points, reviews/rating fields, restock alerts in app evidence, and market-specific product legal/measurement detail. Shipping/return/points figures vary by market and conflict between sources, so they were not copied as universal facts.
- **Mango:** category fetches showed New Now, Online Exclusive, Plus available, Selection badges, struck-through initial price/current price/discount percent, and promo-code badges. Product evidence showed model height/size, colour/size selectors, fit labels and explicit fit advice, out-of-stock “I want it” pattern, composition/origin/care, traceability, recycled-material flags, REF code, recommendations, and newsletter capture. Mango terms vary by market; examples seen included cards/PayPal, iDEAL, cash on delivery in Hungary, and US Klarna/Afterpay/Apple Pay/Venmo. Capsule returns were shorter than standard returns in evidence gathered.
- **Not verified for Zara/H&M/Mango:** visual/photo search, size recommender, virtual try-on/AR, 360 views, cart/checkout screens, guest checkout, and motion quality. These were not claimed as facts in the score.

This addendum does not change the honest score: **81.2/100**. It strengthens the evidence for the same gaps: real photography/model data, deeper catalogue, delivery/returns operations, payment breadth, loyalty/service depth, and formal accessibility maturity.

## Round 7 addendum (2026-12-29) — owner: raise every part, smooth luxury
motion, rail too simple, every button must work; VESTA colours; nothing small.
Done: VESTA palette, boutique coat-rail rebuild (drag/spring/see-worn),
fly-to-model click-to-wear, scale-up hero/build-look/runway, delivery-date
estimate (admin-set, honest hidden at 0), visual search by photo colour,
button matrix 1,077 controls 0 pageerrors + targeted suspect verify 9/9.
Honest re-score: design 78->82, motion 79->83, shop 90->91, accounts/admin
89->90, perf 82->81 (bigger stage costs headless fps), SEO 84, payments 50,
code 89->91. Weighted: 16.4+8.3+18.2+9.0+8.1+8.4+5.0+9.1 = 82.5/100.
External caps unchanged: real name/photos/prices/links/catalogue/reviews +8,
card +4, email +2, domain +1.5, remaining code +2.0 (push sending, SSR
hydration, formal a11y audit, courier/accounting).
