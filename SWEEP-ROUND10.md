# Round 10 — clean wear motion, 3D rail, colour variants, 360 turn (2026-12-29)

Owner orders: click-to-wear motion was messy; coat-rail must be strong 3D;
every garment several colours (click colour = garment becomes that colour);
garment 3D rotatable front/back/every side.

## Diagnosis (messy wear)
Simultaneous arc reshuffle + floaty bobbing + distorted fly (scaleX/scaleY,
rotation) + panel swap + model scale/y crossfade + scroll parallax.

## Fixes
1. ONE readable sequence: fixed arc places (cards never reshuffle), neighbours
   dim only; single uniform-scale glide (0.95s, one gentle arc, no rotation,
   no stretch) → lands → model opacity-crossfades wearing exact garment →
   panel fades. Rapid clicks replace glide, 1150ms landing guarantee, stuck
   fly = 0 in test. Reduced-motion instant. Same in hero + build-look;
   rail see-it-worn = opacity scene change into the 360 viewer.
2. Coat-rail true CSS 3D: perspective 1150, rotateY by continuous position
   (clamp ±62°, side garments edge-on), translateZ depth (centre +120,
   neighbours −165/depth, click pulls to +210 rotateY→0), floor shadows
   scale with depth, hanger hooks, drag moves railFloat continuously with
   stage tilt + inertia projection, hover tilt, mobile swipe rotateY ±46°/Z.
   Honest: CSS 3D transforms, not a 3D model.
3. Colours: all 8 garments × 4 colourways. Recolour = garment-region HSV
   remap (scripts/recolour-variants.py): hue/saturation change, value/folds
   and low-saturation embroidery preserved, skin/background protected
   (saturation masks; silhouette+brightness mask for ivory/cream).
   96 variant images (card+worn+turn side/back). Swatches in hero panel,
   rail panel (desktop+mobile), build-look pill, product page, product
   cards; name EN/FA, selected ring; choice persists and applies to every
   surface incl. 360 frames and cart image. Order records colour
   (OrderItem.color, migration 0008, validated against product colours);
   admin edits colours per product; seed carries the 4 colourways.
   Verified visually: 8 garments × 4 colours card sheet + worn sheet
   (32/32 card=worn same garment/colour), sample labels remain.
   Pale tints (blush/champagne/dusty-blue/lilac) are subtle by design;
   cream lilac/blue show faint fold striping — named limit.
4. 360 turn viewer (product page main gallery, rail worn scene desktop +
   mobile): drag/swipe/mouse/keyboard arrows, inertia, angle + Front/Side/
   Back label EN/FA, hint. Frames: front worn photo → generated side →
   generated true back → mirrored side (named limit) → front, crossfaded
   with slight rotateY. Back/side generated per garment matching colour/
   embroidery, visually verified 8/8 front+side+back (true backs, no
   mirrored-front fake). Colour variants recolour every frame.
   Sample imagery labelled.

## Verified
- Frame sequence start/mid/land/worn screenshots (desktop), rail 3D
  before/selected/turn, colour click hero+product, product side/back/navy-back,
  mobile + FA hero/rail: screenshots/round10-after/ (overflow 0 all).
  Local console 500s were the absent local API only; backend then started.
  Headless Chromium cannot tunnel to live site (known) — live proof is
  HTTP/API below.
- Frontend tests 13/13, backend colour tests pass, build 174.9kB gzip,
  prerender 17 routes, Pashto grep 0 in dist.
- Redeployed live (same Vercel projects). Migration 0008 + seed via
  temporary token-gated setup endpoint, removed + env deleted + redeployed,
  setup URL verified 404. Live products show 4 colours each.
- Live COD order WC-HJS2G4 6,500 AFN colour=Navy recorded, stock 12→11→
  cancel→12. Variant + turn images 200 live, unknown route 404.

## Honest score
design 83, motion 87, shop 90, accounts/admin 85, perf 80, SEO 84,
payments 50, code 87 = 82.6% (was 81.2). Still NOT international standard
overall. Caps unchanged: real name/photos/prices/links/catalogue +8,
card provider +4, email +2, domain +1.5, remaining code ~+2.9.
Real-phone smoothness = Javid's verdict, pending.
