# Round 13 — hero motion, garment-only colour, honest audit (2026-12-30)

Owner: hero girl had no motion; drag-rotate changed garment colour;
colour change coloured extra places; "make every part international
standard, why haven't you" — trust-critical round.

## Diagnosis + fixes
1. Hero no motion: auto-rotate 360/24s + front frame held ~6s + hover
   anywhere on the huge hero stage paused it (paused={heroHover} +
   TurnViewer hoverRef). Fixed: 360/14s, blend 55% of segment, stronger
   scaleX squeeze, initial velocity, hover no longer pauses (drag/focus
   only). Probe desktop angles t~0.5/3/6/9/12s = 1/58/132/199/267,
   mobile 6/70/147/224/302; drag srcs unchanged (colour constant).
2. Colour bleed: random-walker mask leaked into background/floor/shadow
   (worst variant 4.26% of image pixels recoloured outside person) and
   missed sheer trains. Regenerated all 96 variants (8 garments x 3
   colourways x card/worn/side/back) with u2net_human_seg person mask +
   hard garment-only gate re-applied after feathering + background/
   skin/hair/belt/shoe protection. Median bleed 0.238% -> ~0.02%,
   worst ~0.69% (pale sheer edges), skin MAD <=2.65/255. Proof sheets
   screenshots/round13-after/colours-worn-sheet.jpg + turn-colour-sheet.
   Named imperfections: dusty sheer sleeves/tulle patches stay pinkish,
   ivory lace sleeves stay white, cream belt still tinted in some frames.
3. Colour changes on rotate: side/back/card frames colour-matched to
   worn front garment median (match_colour, garment region only),
   original turn frames included.
4. Audit fixes: preload storm 128 images -> hero 3 products; 26 PNG
   masters/provenance (19MB) moved out of public deploy to assets-src/;
   checkout Idempotency-Key sent; gift-card total cap consistent;
   admin price blur no longer flips is_sample=false; footer Admin link
   removed; CSP header added.

## Honest score — correction
84.6% was inflated: 83.7% by its own category numbers, and independent
every-part audit scored 68.6% vs international luxury standard
(design72 motion78 shop74 accounts70 perf68 SEO62 payments40 code76).
After this round's fixes: ~69.8% (72/80/75/71/72/63/41/77).
Plain verdict: NOT international standard overall. Biggest caps:
real name/photos/prices/links/catalogue (signature colour/360 only
work on 8 samples), sample products orderable/indexable, no card
payment, no email sending, no domain, admin/checkout completeness.
Real-phone smoothness = Javid's verdict, pending.

## Verified
Frontend tests 15/15, build 180.2/260kB gzip, 17 prerender. Live routes
200, unknown 404, Pashto grep 0, CSP live, new variant images 200.
Live COD WC-KXL3DW 3,800 AFN stock 25->24->cancel->25, track/admin 200,
WELCOME10 400. Deployed https://womens-clothing-store.vercel.app Ready.
