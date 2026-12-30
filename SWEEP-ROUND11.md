# Round 11 — no-refresh, professional colour, auto-3D hero, visitors/likes, zoom, domain/Google (2026-12-29/30)

Owner orders: whole site refreshes on every action; colour change weak + face coloured;
3D stronger, hero woman slowly auto-rotates; see who likes / who enters; every section
motion checked; zoom full/chest/sleeve/hem separately clear; deep luxury research,
domain + Google ready, nothing simple.

## Fixes
1. Refresh root cause: App-root state + fresh ctx + zero memo re-rendered whole tree;
   images key={slug+colour} remounted blank; AnimatePresence mode=wait panel collapse;
   scrollTo fought Lenis. Fixed: stable callbacks/memoized ctx/cards/footer, CrossfadeImg
   (old photo until new loads, stable DOM), in-place panels, preload variants, Lenis-owned
   scroll. Probe frontend/scripts/probe-no-refresh.mjs 27/27: colour/garment/cart/like
   clicks — scrollY unchanged, sentinel node identity unchanged, unrelated imgs alive,
   0 reload events.
2. Colour: regenerated all variants garment-only mask (random-walker silhouette,
   face-ellipse/skin/hair/gold-thread hard protection, luminance-ratio recolour).
   Skin/face mean abs diff 1.1–2.4/255 (webp noise); garment shift mostly Δ58–179.
   8×4 card=worn + face close-up sheets visually checked. Named imperfections:
   cream/ivory faint aura + white hijab ring + train tip; dusty-rose sheer puffs stay
   pink; navy veil keeps navy cast; plum lace stays mauve; terracotta inner sleeve.
   SW cache bumped wc-v6 + images must-revalidate so new colours actually show.
3. Hero auto-3D turntable front→side→back→side 360°/12s, pause hover/drag, resume idle,
   reduced-motion/offscreen off; colour applies. Rail 3D stronger (perspective 880,
   Z -215/step, centre 1.37). Motion audit all sections, one luxury easing system.
4. Zoom: Full garment / Chest / Sleeve / Hem (تمام لباس/سینه/آستین/دامن) separate large
   views 2.3–2.5×, pinch/drag-pan/wheel/double-tap, Rotate/Zoom toggle, colour applies.
   Verified 32/32 (8×4). Limit: source 720×1280, crops enlarge that — softness named.
5. Visitors & Likes: ProductLike + extended AnalyticsEvent (migration 0009), like toggle
   API + heart UI everywhere, consent-gated beacon (visit/product_view/like), order event
   server-recorded, admin Visitors & Likes panel (today totals, recent who: name if
   logged in else Anonymous+city/device/time, likes per garment, 30s auto-refresh).
   Privacy: hashed IP, no fingerprinting, anonymous cannot be named (honest copy).
6. Luxury/domain/Google: benchmark Zara/NAP/Farfetch/Mango/ASOS applied (hero imagery
   dominance, radius discipline, type scale, PDP sticky buy, checkout labels/total);
   SITE_URL one env drives canonical/hreflang/OG/JSON-LD/sitemap/robots (verified with
   example domain build), 404 noindex, OG/JSON-LD enriched, Search Console + GA env
   slots. DOMAIN-GOOGLE.md runbook + name options (top: Ayna Atelier, Gulnoor,
   Lajward Atelier; RDAP looks-unregistered, not guaranteed). Deferred: /fa/ hreflang
   prefix, checkout code-collapse. Do not submit sample prices to Google.

## Verified live
Backend tests 52 methods exit 0; frontend 13/13; build 180.7/260kB gzip, 17 prerender.
Migration 0009 on TiDB via temp token endpoint (first migrate hit TiDB 1072 partial;
idempotent raw-SQL repair applied, endpoint+env removed, verified 404).
Live routes 200, unknown 404, Pashto grep 0. Like toggle 0→1→0, analytics 201,
admin visitors today/recent correct. COD WC-0LDUYJ 3,800 AFN, stock 25→24→cancel→25,
WELCOME10 still 400. Proof: screenshots/round11-after/round11-proof-sheet.jpg.

## Honest score
design 84, motion 88, shop 91, accounts/admin 87, perf 80, SEO 85, payments 50,
code 88 = 83.7% (was 82.6). Still NOT international standard overall.
Caps: real name/photos/prices/links/catalogue +8, card +4, email +2, domain +1.5,
remaining code ~+0.8. Vercel Hobby non-commercial: selling needs Pro $20/mo (runbook).
Real-phone smoothness = Javid's verdict, pending.
