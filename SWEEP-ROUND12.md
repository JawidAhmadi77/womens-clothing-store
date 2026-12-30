# Round 12 — clean 360, instant colour, composed first load, whole-surface pass (2026-12-29/30)

Owner orders: 360 motion very messy; colour change takes too long;
first click on link messy then site becomes fine; every part professional
(structure/style/motions/everything).

## Diagnosis + fixes
1. 360 messy: all 4 frames crossfaded over full 90deg (two half-transparent
   women ghosting) + per-frame rotateY/scale + sweeping gradient + auto
   30deg/s + React re-render 60fps. Rebuilt ONE motion: one crisp frame,
   neighbours blend only in last 36% of each segment (smoothstep), single
   subtle stage scaleX, angle in ref painted to DOM, auto 360/24s with
   velocity ramp, drag 0.55deg/px instant takeover + inertia, gentle resume.
   Probe: max 2 frames visible, opacities sum 1, auto ~11-15deg/s.
2. Colour slow: swap waited for ALL turn frames (up to 1.4s timeout);
   preload fetched full file while browser displayed -480 (cache miss);
   /images must-revalidate forced network check per click; 0.55s fade.
   Fixed: immediate swap, preload+decode ALL colourways (card+worn+turn)
   staged idle after load (data-saver/2G skip, 3G slower), preload srcSet
   matches display, pointerdown preload, decoded = 90ms fade, images
   Cache-Control max-age=604800 SWR, SW wc-v7 cache-first, turn frames
   recompressed 4.73->2.39MB + new -480/-320 sizes.
   Measured click->painted 159ms then 119ms incl. Playwright overhead
   (local); perceived instant once warmed.
3. First load messy: prerendered raw unstyled HTML flashed, then React
   replaced it; font swap; hero arc measured after mount (jump); Home
   lazy chunk delayed hero. Fixed: inline critical CSS + brief brand
   loader (fades after first paint + fonts, max 700ms, noscript-safe),
   hero image preload + API preconnect, stage width correct first frame,
   Home eager. Cold-load throttled 400kbps screenshots 0/0.5/1/2s:
   clean loader only, then composed site. CLS desktop 0.015, mobile 0.042.
4. Whole surface: --ease-soft was self-referential var (invalid - motions
   using it had no easing) fixed; consistent button/link/input transitions,
   heading text-wrap balance, selection/scrollbar, table headers.
   All 9 routes EN desktop + FA mobile screenshots, overflow 0, errors 0.

## Verified live
Frontend tests 14/14, build 180.2/260kB gzip, 17 prerender.
Deployed https://womens-clothing-store.vercel.app (Ready, aliased).
Live image Cache-Control max-age=604800 confirmed; unknown route 404;
loader in live HTML. COD WC-ZHSIF5 3,800 AFN stock 25->24->cancel->25,
track/admin 200, WELCOME10 400. Exact pairs unchanged (same images,
face-protected colours from round 11). Button-matrix spot run was
interrupted by a service restart; surface probe errors 0 instead.

## Honest score
design 85, motion 90, shop 91, accounts/admin 87, perf 84, SEO 85,
payments 50, code 89 = 84.6% (was 83.7). Still NOT international
standard overall. Caps: real name/photos/prices/links/catalogue +8,
card +4, email +2, domain +1.5, code ~+0.4. Real-phone smoothness
and first-load feel = Javid's verdict, pending.
