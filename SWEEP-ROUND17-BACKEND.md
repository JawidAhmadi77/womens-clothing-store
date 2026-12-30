# Round 17 — backend slice (2026-12-30, NOT deployed)

## Verified-purchase reviews (enforced)
- `POST /reviews/` now REQUIRES proof: `order_code` + `phone` of a
  DELIVERED, non-refunded order containing the product, or a logged-in
  buyer of such an order. No proof → 403 `review_not_verified`;
  not delivered → 403 `review_order_not_delivered`; half proof → 400
  `review_proof_incomplete`. Wrong code/phone/product all answer the same.
- One review per order+product (DB constraint); re-posting edits it and
  returns it to moderation. `verified_purchase` is server-set only.
- Admin cannot approve an unverified legacy review (API + Django admin);
  migration un-approves any previously approved unverified reviews.
  Public lists/ratings count approved+verified only. `order_code` is
  admin-only in the serializer (tracking credential).

## Checkout completeness
- New `POST /checkout/quote/`: authoritative totals (items/stock/colour/
  size/sample validation, discount, delivery, gift, loyalty caps) with
  NO mutation/reservation. Returns lines, free-delivery remaining,
  loyalty available/earned, delivery days, available payment methods.
- Discount codes: `min_subtotal_afn` + `expires_at`; gift cards:
  `expires_at` — enforced identically in quote, validate, and checkout
  (`discount_expired` / `discount_exhausted` / `discount_min_subtotal`
  +params / `gift_card_expired`).
- `SiteSettings.free_delivery_threshold_afn` (0=off): fee waived when
  subtotal−discount ≥ threshold, in quote and checkout.
- Saved-address checkout: `address_id` (owner-checked) fills omitted
  name/phone/city/address. Track response adds city/address,
  `delivery_estimate` dates, item `product`/`product_slug`/`can_review`.

## Structured errors (frontend i18n)
- Every JSON error now carries `{detail, code, params?}`; serializer
  field errors: `{detail, code:'validation_error', fields:{...}}`;
  429 adds `retry_after_seconds`. Codes are stable contract
  (`store/errors.py` maps all legacy details; new sites use `err()`).
  Frontend should translate by `code`+`params`, fall back to `detail`.

## Admin completeness
- New: `GET admin/customers/` (owner), `GET admin/stock-notify/` +
  `POST …/<id>/ack/`, `GET admin/newsletter/` (owner),
  `GET admin/media/` + `DELETE admin/media/<key>/` (owner, 409
  `media_in_use` if referenced, `?force=1` overrides),
  `POST admin/generation-jobs/<id>/retry/`,
  `DELETE admin/generation-jobs/<id>/` (owner, job row only).
- Order PATCH: phone/city/address/email correction (validated);
  customer_name + money stay immutable. Custom-order PATCH:
  `quoted_price_afn`, `admin_note` (hidden from customers), forward-only
  status. Return PATCH: forward-only status. Stats adds queue counts
  (new orders/customs, returns, stock-notify, subscribers, customers,
  generation pending, email failed). Audit list: search + limit/offset
  envelope when params present (legacy array otherwise).
- Product publish guard in serializer: real product going active needs
  card + worn photos.

## Security
- DB-backed login lockout: 10 failures/15 min per username+IP locks
  15 min (`login_locked` 429), for password login and 2FA step.
- TOTP replay blocked (`last_counter`); 2FA disable now requires
  account password + code and revokes all refresh sessions.
- Refresh cookie `SameSite=None; Secure` in production (storefront/API
  are different sites; Lax was never sent cross-site), Lax in dev.
- Headers: COOP same-origin, CORP cross-origin on media only,
  `private, no-store` on admin/auth/order/track + any authorized API
  response, `Vary: Authorization, Cookie`.
- Throttle scopes: analytics 300/min, like 60/min, fit/compute 60/min,
  admin writes (upload/bulk/import/auto/attach) 120/min.
- Private custom-order photos: staff get 1-hour signed URLs (plain
  browser links previously 403'd); unsigned stays forbidden.
  Public media: ETag/304 + Content-Length.

## Migration / deploy notes for parent
- ONE migration: `0015_round17_verified_reviews_checkout_security`
  (additive fields + LoginThrottle + review constraint + un-approve
  unverified legacy reviews). Apply on live TiDB before/with deploy;
  no env changes required. Optional env: THROTTLE_ANALYTICS/LIKE/
  COMPUTE/ADMIN_WRITE.
- FRONTEND MUST CHANGE with this deploy or features break:
  1. Review form: add order-code + phone fields (or require login),
     show verified badge; translate `review_*` codes EN/FA.
  2. 2FA disable: send `password` with the code.
  3. Error display: use `code`/`params` for EN/FA messages.
  4. Checkout totals: use `POST /checkout/quote/` numbers.
  5. Admin UI tabs can now wire customers/stock-notify/newsletter/
     media/custom-quote fields (backend ready, UI not touched here).

## Tests
- Backend 76/76 (69 existing + 7 new Round17Tests; 1 legacy review test
  updated to the verified flow). `makemigrations --check` clean,
  `manage.py check` clean. No frontend/VESTA/sample-label changes.

## Remaining gaps (honest)
- Card payment still env-only (no Stripe keys/account) — unchanged.
- Email still needs SMTP/Resend credentials — unchanged.
- 2FA enable does not revoke other sessions (access-token jti ≠ refresh
  jti, cannot keep only current session); password reset/disable do.
- Login lockout is per username+IP; distributed credential stuffing
  across IPs is only slowed by the 10/min/IP auth throttle.
- Variant-size low stock does not raise inventory alerts (product-total
  only). Media referenced-scan is O(catalogue) per admin list call.
- Sample catalogue/name/photos/prices/domain: owner data, unchanged.
