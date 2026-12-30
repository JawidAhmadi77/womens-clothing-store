# Domain + Google runbook — women's clothing store

Live now: https://womens-clothing-store.vercel.app (sample name/photos/prices).
Checked 2026-12-30 (Kabul). **Nothing has been bought or registered.**

> **Gate before Google:** do not submit the site to Search Console, and do not
> create a Google Business Profile, while the name, photos and prices are
> samples. The prerendered pages and Product JSON-LD currently publish sample
> prices (e.g. Black Embroidered Abaya, 4,200 AFN). Indexing that teaches
> Google the wrong business. Real name + real photos + real prices first,
> domain second, Google third — in that order, ideally within the same week.

## 0. What the owner must decide / pay

| Decision | Options | Cost |
|---|---|---|
| Business name + domain | §1 shortlist, or owner's own name | ~$11–12/yr (.com) |
| Who pays, and how | Card / PayPal / USDC — see §2 payment gate | domain only |
| Registrar account owner | Must be the business owner, with an email + phone they control long-term | free |
| Primary address | `www.` (recommended, §3) or bare apex | free |
| Vercel plan | Hobby is **personal/non-commercial only**; a selling store needs Pro | $20/mo |
| Optional `.af` twin | Defensive/local trust, later | ~$25–128/yr, verify (§2) |
| Optional business email | e.g. `hello@domain` via a mail provider | ~$1–7/mo, optional |
| Physical shop / service area? | Decides Google Business Profile eligibility (§6) | free |

Total to launch properly: **~$12 for the domain + $20/mo Vercel Pro.**
Search Console, sitemap submission and Business Profile are free. Anyone
charging to "put you on Google" or guaranteeing rankings is selling air.

---

## 1. Name + domain options (business name still unknown)

Short, luxury, pronounceable in English and Dari. Availability checked
2026-12-30 via Verisign RDAP (`rdap.verisign.com`): **404 = no registration
record found, i.e. looks unregistered. That is not a guarantee** — a name can
still be premium-priced, reserved, or blocked at checkout, and trademark /
Facebook / Telegram / Instagram handle availability was **not** checked.
Confirm at the registrar before printing anything. (`anaratelier.com` and
`sadafatelier.com` were already registered — excluded.)

### Top 3

| # | Brand | Domain | Meaning / why |
|---|---|---|---|
| 1 | **Ayna Atelier** | `aynaatelier.com` | آینه — mirror. Mirror-work embroidery is Afghan craft; short, easy to say (EYE-na), a real story for the logo and About page. |
| 2 | **Gulnoor** | `gulnooratelier.com` | گل‌نور — flower + light. Warm, feminine, two easy syllables in both languages. (`shopgulnoor.com` also looked free, but "shop" reads less luxury.) |
| 3 | **Lajward Atelier** | `lajwardatelier.com` | لاجورد — lapis lazuli, Afghanistan's stone. Most distinctive and ownable; risk: English speakers may misspell it (lahj-WARD). |

### Also looked unregistered (RDAP 404)

| Brand | Domain | Note |
|---|---|---|
| Zeba Atelier | `zebaatelier.com` | زیبا — beautiful. Simplest to spell. |
| Mahgul | `mahgulatelier.com` | ماه‌گل — moon-flower. |
| Nilofar Atelier | `nilofaratelier.com` | نیلوفر — water lily. Elegant, longer. |
| Laleh Kabul | `lalehkabul.com` | لاله — tulip + Kabul. Local trust, less global. |
| Firuza Atelier | `firuzaatelier.com` | فیروزه — turquoise. |
| Yasamin Atelier | `yasaminatelier.com` | یاسمین — jasmine. |
| Aynagul | `aynagul.com` | آینه‌گل — mirror-flower. Shortest domain (7 letters). |
| Wear Ayna | `wearayna.com` | Action name, more fashion-startup than atelier. |
| Roya Kabul | `royakabul.com` | رویا — dream + Kabul. |

If the owner already has a real business name, use that instead — the domain
should match the signboard/Facebook page name exactly, even if it is longer.
Before buying any name: search it on Facebook, Telegram, Instagram, TikTok
and Google; if another clothing business already uses it, pick another.

---

## 2. Buy the domain (exact steps)

### Where — honest prices (checked Dec 2026)

A `.com` costs every registrar the same wholesale fee ($10.97 + $0.20 ICANN
since 1 Nov 2026), so ~$11.17/yr is the floor. Pay near the floor, flat every
year, no first-year trap:

| Registrar | .com register | .com renew | Notes |
|---|---|---|---|
| Cloudflare Registrar | $11.17 | $11.17 | At cost, no upsells. Domain must use Cloudflare DNS. |
| Dynadot | $11.62 | $11.62 | Flat. Many payment methods (card, PayPal, crypto, Payoneer, wire). |
| Porkbun | $11.81 | $11.81 | Flat, free WHOIS privacy. Card, PayPal, USDC. |
| Namecheap | ~$12 sale | **$20.18** | Cheap first year, expensive renewal. Avoid unless paying crypto to balance. |
| GoDaddy | promo | **~$23** | Avoid: renewal price + aggressive upsells. |
| Vercel Domains | varies | varies | Convenient, but check renewal price before buying; registrar lock-in to Vercel account. |

**Recommendation: Porkbun or Dynadot** (flat price, free privacy, flexible
payment), or Cloudflare if its DNS is wanted anyway.

### Payment gate (Kabul reality)

Registrars do not take cash or HesabPay. Accepted: Visa/Mastercard, PayPal,
and at Porkbun/Dynadot/Namecheap also crypto (USDC/BTC). If the owner has no
card, a trusted person pays — **but the registrar account and registrant name
must still be the business owner's**, with the owner's email. Never let a
local reseller register the domain in their own name/account: whoever holds
the account owns the business address, and getting it back can be impossible.

### Checkout steps

1. Create the registrar account with the owner's long-term email. Turn on
   two-factor authentication immediately.
2. Search the exact domain. Confirm it is standard price (~$11–12), not
   "premium" (hundreds/thousands — if premium, pick another name from §1).
3. Register for **1 year** first (renewal is the same flat price; multi-year
   only ties up cash). Turn **auto-renew ON** and keep a payment method or
   account balance that can actually pay it (PayPal cannot auto-renew at
   Porkbun/Namecheap — top up balance or add a card before expiry).
4. **Decline every upsell:** no hosting, no website builder, no "domain
   protection" / paid privacy (privacy is free at Porkbun/Dynadot/Cloudflare),
   no email bundle, no SEO tool, no extra TLDs (.net/.org/.shop twins are not
   needed now). The only thing being bought is the domain.
5. Registrant details: real name, real email, real phone. False details can
   get a domain suspended. Enable free WHOIS privacy/redaction.
6. Save the receipt + registrar login in the owner's password store. Set a
   calendar reminder 30 days before expiry anyway — auto-renew can fail.

### `.com` vs `.af`

- **`.com` first.** Cheapest (~$12), trusted everywhere, works for diaspora
  customers, no eligibility questions.
- `.af` (Afghanistan ccTLD, run by AFGNIC / Ministry of Communications):
  signals "Afghan business" locally, but prices and rules are murky — one
  Kabul registrar lists $30/yr (`.com.af` $25), foreign registrars list
  $70–128/yr, and sources conflict on whether local presence/documents are
  required. WHOIS privacy may not exist. Buy it later as a defensive twin
  (redirecting to the `.com`) only after verifying current price, eligibility
  and payment method directly — never as the only address.

---

## 3. Connect the domain to Vercel

Two Vercel projects exist: `womens-clothing-store` (frontend) and
`womens-clothing-api` (backend). The domain goes on the **frontend** project.
The API stays on its `vercel.app` address for now (`VITE_API_URL` unchanged);
an `api.` subdomain is optional polish, not launch work.

1. Vercel dashboard → `womens-clothing-store` → **Settings → Domains → Add
   Existing** → enter the domain (e.g. `aynaatelier.com`). Accept Vercel's
   prompt to also add `www.aynaatelier.com`.
2. Choose the primary: **`www` as primary, apex redirects to it** (Vercel's
   recommendation — `www` uses a CNAME, giving Vercel routing flexibility).
   Either choice works; what matters is one canonical form everywhere (§4).
3. Vercel shows the exact DNS records **for this project**. Copy them
   character-for-character — the values are per-project now; do not reuse an
   IP/CNAME from a blog post. Shape:

   | Type | Name/Host | Value | TTL |
   |---|---|---|---|
   | A | `@` | IP shown by Vercel (often `76.76.21.21`, may differ) | 300–3600 |
   | CNAME | `www` | Target shown by Vercel (e.g. `xxxx.vercel-dns-017.com`) | 300–3600 |

4. At the registrar's DNS panel: delete any existing A/AAAA/CNAME records for
   `@` and `www` (parking records break verification), then add the two
   records above. Do **not** switch nameservers to Vercel unless every
   existing record (MX/TXT for email) is copied first — A+CNAME is enough.
5. Wait for Vercel to show both domains **Valid Configuration** and issue the
   HTTPS certificate (usually minutes, DNS can take up to a few hours).
   Verify: `dig +short A <domain>`, `dig +short CNAME www.<domain>`,
   `curl -IL https://www.<domain>` (apex must 308-redirect to www, http→https).
6. Only after the new domain serves the store: optionally redirect the old
   `womens-clothing-store.vercel.app` host to the new domain (host-based
   redirect in `frontend/vercel.json`) so shared links consolidate. Test
   carefully — a wrong host rule loops the whole site.

---

## 4. The one setting (+ its companions)

The site was built for this: prerender canonical/OG/sitemap/robots URLs come
from one build-time variable.

1. **Frontend Vercel project → Settings → Environment Variables (Production):**
   `SITE_URL=https://www.<domain>` — then **redeploy** (it is read at build
   time by `frontend/scripts/prerender.mjs`; changing it without redeploying
   changes nothing).
2. **Backend Vercel project:** set `SITE_URL=https://www.<domain>` (used for
   links the API generates) and add the new origins to
   `CORS_ALLOWED_ORIGINS=https://www.<domain>,https://<domain>` (keep the old
   vercel.app origin during transition). Without this, the storefront on the
   new domain cannot call the API. `DJANGO_ALLOWED_HOSTS` is the API's own
   host — do not put the storefront domain there.
3. **Code leftovers a frontend worker must update in the same change**
   (hardcoded `womens-clothing-store.vercel.app` / sample brand):
   - `frontend/index.html` — canonical, `og:url`, `og:image`, title,
     ClothingStore JSON-LD name (prerender overwrites canonical/OG per route,
     but the shell + 404 page keep the hardcoded values).
   - `frontend/scripts/prerender.mjs` — default `SITE_URL` fallback and the
     hardcoded store name `"Women's Clothing"` in JSON-LD/titles.
   - `frontend/public/manifest.webmanifest` — name/short_name.
   - Admin settings — real `business_name`, Facebook/Telegram/WhatsApp,
     delivery fee/days (drives UI header/footer; `FALLBACK_SETTINGS` in
     `frontend/src/api.ts` still says "Sample Atelier" for offline fallback).
4. After redeploy, spot-check the served HTML (not just the visible page):
   canonical, `og:url`, sitemap `<loc>` and `robots.txt` Sitemap line must
   all show the new domain, on home, one category and one product.

### SEO fixes to land before/with the domain (audit, 2026-12-30)

Already present: prerendered HTML per route, canonical + hreflang tags,
sitemap index (pages/products/categories), robots.txt with Sitemap line,
Product+Offer, BreadcrumbList, FAQPage and ClothingStore JSON-LD, OG tags.

Gaps, ranked:

1. **Hreflang cluster is broken.** Alternates point to `?lang=en` / `?lang=fa`,
   but the canonical is the bare URL and the prerendered HTML is English with
   `<html lang="en">` regardless of `?lang`. Google will likely ignore the
   cluster and index only the English version. Proper fix: prerender Dari
   under a `/fa/` prefix with self-canonicals and reciprocal hreflang
   (`en` / `fa-AF` / `x-default`). Interim: keep `?lang` for users, but do
   not expect Dari indexing from it.
2. **Prerender/sitemap data is the sample catalogue.** `prerender.mjs` regex-
   parses `FALLBACK_PRODUCTS` from `api.ts` — real DB products, prices and
   stock never reach the sitemap or JSON-LD, and new admin products get no
   prerendered page. Feed prerender from the API/DB before launch.
3. **Brand mismatch.** JSON-LD/titles say "Women's Clothing", UI says the
   settings `business_name`. One real name everywhere, plus Organization/
   ClothingStore `url`, `logo`, `telephone`, `address`, `sameAs`
   (Facebook/Telegram/Instagram), opening hours if a shop exists.
4. **Product JSON-LD is minimal.** Add `description`, `brand`, `color`,
   `material`, `aggregateRating`/`review` (only real reviews),
   `shippingDetails` (AFN fee + delivery days, destination AF) and
   `hasMerchantReturnPolicy` (real exchange window). These are Google
   "recommended" fields — missing them means warnings and no rich display.
5. **OG/Twitter incomplete.** `og:type` is `website` even on products (use
   `product` + price meta), no `og:site_name`, no `og:locale`/
   `og:locale:alternate` (en_US/fa_AF), Twitter has only the card type, and
   `og:image` is a 560×747 portrait sample — use a real 1200×630 share image.
6. **Meta is English-only.** Descriptions and product titles have no Dari;
   add Dari title/description per route (with the `/fa/` fix in #1).
7. **Soft-404s / indexable junk.** Unknown `/product/<slug>` rewrites to the
   home shell with HTTP 200; `404.html` keeps the home canonical and has no
   `noindex`; `/wishlist`, `/compare`, `/reset-password` are neither
   disallowed in robots nor `noindex`. Fix status codes + noindex.
8. **No verification/analytics slots in code.** No `google-site-verification`
   meta and no GA4/GTM/Plausible env slot. Not a blocker: verify Search
   Console by DNS TXT (§5, more durable). The store's own consent-gated
   analytics already exists; add GA4 only via an env-gated, consent-gated
   slot if the owner wants Google-side reporting.
9. Minor: sitemap has no `lastmod`; no image sitemap; `public/sitemap.xml`
   is an invalid placeholder (relative `<loc>/</loc>`) that only the
   prerender overwrites — delete it so a skipped prerender can't ship it;
   trailing-slash form must match canonicals exactly.

---

## 5. Google Search Console (free)

1. Sign in at `search.google.com/search-console` with a Google account the
   **business** owns (not a freelancer's personal account).
2. **Add property → Domain** → enter the bare domain (`aynaatelier.com`, no
   `https`, no `www`). A Domain property covers apex + www + all subdomains.
3. Verify by **DNS TXT**: copy the `google-site-verification=…` value, add it
   at the registrar as `TXT @ <value>` (TTL default), click Verify. DNS can
   take minutes to a few hours (Google says up to 2–3 days worst case).
   **Leave the TXT record in place forever** — Google re-checks it.
   (URL-prefix + HTML meta tag is the fallback if DNS is unreachable; it
   would need the code slot from §4.8.)
4. **Sitemaps → Add a new sitemap** → `sitemap.xml` → Submit. Expect
   "Success" within hours–days. Success means Google read it — not that
   every URL is indexed; Google never guarantees indexing from a sitemap.
5. **URL Inspection → Request indexing** for the few pages that matter:
   home, `/shop`, the 4 categories, best products, `/custom`. Quota is
   roughly 10/day — spend it on money pages, not every URL.
6. Check **Page indexing** and **Enhancements** (Product snippets / Merchant
   listings / Breadcrumbs) after a few days; fix errors, ignore most
   "non-critical" warnings until real shipping/return data exists (§4.4).
7. Optional, 5 minutes: import the property into **Bing Webmaster Tools**
   (one-click import from Search Console) for Bing/DuckDuckGo coverage.
8. Google Merchant Center / free product listings: only after real products,
   prices, shipping and returns exist, and eligibility for AFN/COD selling
   from Afghanistan is confirmed in Merchant Center itself. Do not promise
   Shopping-tab placement.

---

## 6. Google Business Profile (Maps) — only if eligible

Free, and for a Kabul shop it can matter more than the website. **But:**
Google only allows profiles for businesses that meet customers in person —
a shop customers visit, or a service-area business that goes to customers.
**Online-only businesses are not eligible**, and a fake/virtual address gets
the profile suspended.

If there is a real shop or in-person fitting/delivery service:

1. `business.google.com/add`, business-owned Google account.
2. Name **exactly** as on the signboard — no keyword stuffing
   ("Ayna Atelier Kabul Best Wedding Dresses" = suspension risk).
3. Primary category: *Women's clothing store* (add *Dress store* /
   *Tailor* only if true). Address + map pin if customers visit; otherwise
   hide address, set service area (e.g. Kabul).
4. Phone/WhatsApp number customers actually get answered on, website =
   `https://www.<domain>`, opening hours including Friday.
5. Verify by the method Google offers (often a short video of signage/
   premises; review can take up to ~5 business days).
6. Fill it properly: real photos (outside, inside, garments, team), products
   with prices, services (custom orders, size adjustment), description in
   Dari + English. Ask real customers for reviews; reply to every review.
7. Keep name/phone/hours identical on the website footer, Facebook and
   Telegram — consistency is a local-ranking signal.

If online-only: skip the profile. The website + Search Console + social
pages are the Google presence; revisit if a shop opens.

---

## 7. Honest indexing timeline

| When | What normally happens |
|---|---|
| Day 0 | Domain live, Search Console verified, sitemap submitted. Site is **not** "on Google" yet. |
| 1–3 days | Googlebot crawls; sitemap shows Success; searching the exact domain/brand may start returning the home page. |
| 1–2 weeks | Handful of key pages indexed (home, shop, categories, some products). Brand-name searches work. |
| 2–6 weeks | Most quality pages indexed; Dari pages only if §4.1 is fixed. Category searches ("لباس عروسی کابل" etc.) — usually not yet, or page 3+. |
| 1–3 months | Crawl pattern stabilises. Rankings grow with real content, reviews, and links from Facebook/Telegram/Instagram and any directory/partner pages. |

No one can guarantee indexing speed or rankings — not Google, not an agency,
not this runbook. What moves it: real products with unique Dari+English
descriptions, correct technical setup (§4), links from the existing
Facebook/Telegram audience to the domain, reviews, and time. Paid Google Ads
is a separate decision (needs a payment method that works for Afghanistan —
verify before budgeting).

---

## 8. Launch-day checklist

- [ ] Real name, photos, prices, delivery fee/days, exchange policy in admin
- [ ] Domain bought in owner's account, privacy on, auto-renew on, 2FA on
- [ ] Vercel: apex + www added, www primary, both Valid, HTTPS working
- [ ] `SITE_URL` set (frontend + backend), `CORS_ALLOWED_ORIGINS` updated, redeployed
- [ ] Hardcoded vercel.app/sample-brand leftovers replaced (§4.3)
- [ ] Canonical/OG/sitemap/robots show new domain on home/category/product
- [ ] Order test on the new domain: browse → bag → COD checkout → track
- [ ] Search Console Domain property verified (TXT), sitemap submitted
- [ ] Request indexing: home, shop, 4 categories, top products, custom
- [ ] Business Profile created **only if** in-person eligible (§6)
- [ ] Facebook/Telegram/Instagram bios + pinned posts link the new domain
- [ ] Rich Results Test on one product URL; Page indexing checked at day 3–7

## Sources (checked 2026-12-30)

- .com pricing Dec 2026: https://promptworkhq.com/blog/domain-registrar-dns-pricing-december-2026-cloudflare-porkbun-namecheap-godaddy/ · https://www.renewpings.com/blog/namecheap-porkbun-cloudflare-renewal
- Vercel custom domain DNS: https://getnamedot.com/guides/connect-domain-to-vercel · https://www.beabstracto.com/en/blog/vercel-eigene-domain-verbinden
- Vercel Hobby commercial restriction / Pro $20: https://resilis.io/guides/vercel-pricing/
- Registrar payment methods: https://tld.reviews/answers/registrar-payment-methods
- .af pricing/rules (conflicting): https://www.domain.af/af-domain-registration · https://www.101domain.com/af-information-help.htm
- Search Console setup/timeline: https://neonboat.com/guides/google-search-console-setup · https://aitoolsguidebook.com/en/articles/submit-website-to-google/
- Business Profile eligibility: https://hypergl.com/blog/google-business-profile-setup · https://luqmandev.com/blog/get-kabul-business-on-google
- Product structured data: https://central.to/guides/product-schema-markup
- Hreflang/canonical: https://tabteca.com/blog/hreflang-para-un-sitio-en-dos-idiomas?lang=en
- Name availability: Verisign RDAP lookups by the author, 2026-12-30 (404 = no record found; not a guarantee).
