# Round 14 — international benchmark + code maximum (2026-12-30)

Owner: check international sites, make this 100% professional.
Benchmark: Net-a-Porter/Farfetch/SSENSE/Mytheresa/Zara/Mango/ASOS public
research. Lesson: exact product truth + fit + total COD cost + human help
+ fast accessible EN/Dari; motion/360 do not compensate sample data.

## Fixed (code)
- Samples NOT orderable (UI guard + cart purge + server 400), noindex,
  excluded sitemap, JSON-LD without offers/price. WELCOME10 deactivated.
- Variants data model: per-colour card/worn/side/back + size_stock, sku,
  fabric/care/fit/composition EN/FA, updated_at. Colour/360 only with
  real variant images; never fabricated for real uploads. Admin full
  product editor (is_sample default false, variant rows, uploads).
- Checkout: email, Afghan phone validation, city/address required,
  idempotency fingerprint 409, per-phone velocity, bank/WU reservation
  expiry+release, Custom size -> custom order only.
- Money: PaymentRecord ledger, un-refund forbidden, stats exclude
  cancelled/refunded, money actions superuser-only, Django admin locked.
- Security: CORS idempotency header, prod fail-closed, custom media
  staff-only, analytics query-strip, unique email claim, CSV savepoints.
- Email outbox retry/resend/redact, order+admin notifications queued
  (honest queued_no_smtp until credentials).
- SEO: dynamic sitemap/robots (real products), runtime head/canonical,
  filtered-shop canonical. Shop suggestions/chips/race guard, PDP
  per-size stock, a11y 44px/qty labels/skip link, fa-AF numbers,
  preload storm killed.

## Verified live
Migrations 0010-0012 on TiDB via temp token endpoint (0011 FK type fix),
endpoint+env removed, 404 verified. Routes 200, unknown 404, Pashto 0.
8 samples, 4 variants each. Sample order 400. Real test product COD
WC-5LFU6J 1,000 AFN stock 5->4->cancel->5, track 200, product
deactivated. Backend 66/66, frontend 16/16, build budget OK.
Button matrix 757 controls EN desktop + FA mobile, 0 pageerrors,
30 suspects (validation/already-selected/search toggles).
Screenshots screenshots/round14-after/ overflow 0.

## Honest score
Overall ~74.5% (design74 motion80 shop82 accounts78 perf74 SEO72
payments45 code84), up from 69.8. Code-only ~81%.
NOT 100%: real name/photos/prices/links/catalogue +8, card provider
(Afghanistan) +4.5, email credentials +2, domain +1.5, remaining code
+9.5 (Dari prerender, real-product prerender, design-system tokens,
homepage repetition, verified reviews, shared-cache throttles, 2FA
secret encryption, media object storage). Real-phone verdict pending.
