# Round 17 — frontend i18n/errors/a11y/design-motion + hero priority

Not deployed (parent deploys). Backend/VESTA untouched (backend read only for error strings).

## Hero: one clean system (owner priority)
Diagnosis from frame captures: statue holds ~2.9s, 0.6s ghost dissolve, 11% width
squeeze pulsing during holds (jelly), colour/garment swaps reset to front frame or
blanked on undecoded images, fly-over card + neighbour dimming + hover scale +
continuing rotation all competing, rail/build-look clicks changed the hero girl,
fallback→API catalogue swap could jump hero identity.

Now:
- TurnViewer rewritten: blend centred on 45° midpoint (phase .34–.66), crisp
  front/side/back, one deliberate turn between; zone velocity (dwell angles pass
  quicker, turn angles linger, ~14s/rev); width dip max 7% only mid-turn;
  turn-shift so silhouettes overlap instead of doubling.
- Double-buffered colour/garment swaps: new set decoded first (matching srcSet,
  1.4s cap), fades in over old at the SAME angle; old keeps turning; no blank,
  no jump to front. Idle preload of current garment colourways + hero fronts
  (skipped on data-saver/2g) makes clicks instant.
- Fly-over, neighbour dimming, hover scale removed; hero cards fixed arc places,
  aria-pressed; panel name fades only. Rail/build-look decoupled from hero.
- Hero identity locked (first slug) so catalogue replacement never jumps the girl.
- Drag: zone-scaled step (finger always effective), capped inertia, vertical
  intent releases to page scroll, focus pauses, keyboard arrows, reduced-motion.

Proof: screenshots/round17-hero-before/ vs round17-hero-after2/ (desktop +
throttled mobile, t=0–12s sheets, colour 0/150/400/900ms, wear, drag).
After: full rev ~11–12s in sequence, crisp views, brief midpoint turn dissolves,
colour navy visible at 0ms same pose, 0 page errors. Honest limit: only 4 source
views exist, so midpoint frames still show a brief dissolve; the 270° view is a
mirrored side photo. Real smoothness needs more turn frames from photography.

## i18n / errors / retry states
- Dari joining fixed globally: `[dir=rtl] [class*=tracking-]{letter-spacing:0}`,
  uppercase off, tiny labels upsized in RTL. Verified joined in FA screenshots.
- New `errors.ts`: `userError()` maps known backend English details + HTTP status
  to EN/FA dictionary messages; unknown → status fallback, never raw text.
  `api.ts` throws typed `ApiError(status, detail)`; DRF field errors flattened.
- No `ex.message` rendered anywhere in shop/account/components/app/home (test).
- Visible `RetryNotice` (role=alert, 44px retry) everywhere failures were silent:
  catalogue banner (App, all routes), search suggestions, shop list/load-more,
  recent/recommendations, PDP load (404 vs network distinguished) + related,
  wishlist/compare, like failure (revert+shake+message), checkout saved
  address/points, account/admin me(), all admin list/stats/settings/analytics/
  alerts/audit/abandoned, generation jobs, visitors, sessions.
- Track distinguishes order-not-found from network/server errors.
- ~45 new matched EN/FA dictionary keys (retry, loadFailed, err* …).

## A11y / design-motion
- Focus-visible double ring; 44px targets across chips, nav, footer, breadcrumbs,
  share, size chart, zoom modes, admin/account buttons, mobile nav, toast wraps.
- Contrast: #857a6d small text → #6f6355; error red-700 → #8f0a3f; auto-add
  emerald/amber/red status chips → VESTA ivory/rose/charcoal; runway "Look"
  localised (lookWord); aria labels localised (language group, skeleton,
  breadcrumbs, like, compare/wishlist pressed states, measurement inputs).
- Card hover lift (desktop), rose tick on hairlines, calm hero entrance.

## Verification (actually run)
- `npx tsc -b` clean; `npm run build` OK (budgets pass, prerender 8 routes ×2).
- `node --test tests/smoke.test.mjs` 17/17 (round17 test added; fly/Look/BLEND
  assertions updated to the new system).
- screenshots/round17-after/: 52 shots, desktop/mobile × EN/FA × 12 routes +
  home-full; 0 page errors; overflow 0 except PDP mobile 2px.
- Shot against static dist (local backend returning 500 from parallel work), so
  the catalogue retry banner is visible in after-shots — that is the new visible
  failure state working, in EN and FA. Hero proof also on static dist.

## Remaining gaps (honest)
- 4-frame turn ceiling (above); PDP rotate/zoom toggle still remounts TurnViewer
  and loses angle.
- errors.ts: "password required to replace 2FA" may map to weak-password message.
- Admin generation-job `error` field not displayed; if surfaced, map it.
- PDP mobile 2px horizontal overflow.
- No live-backend verification this round (backend 500 locally); parent should
  re-check catalogue banner disappears + admin/account flows after deploy.
