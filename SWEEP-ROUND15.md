# Round 15 — Auto-pipeline: one photo -> worn + 360 + colours + zoom

Owner order: later he posts his own photos; each must automatically
become like the others — girl wears it, motion, everything.

## Built
- Admin "Add a new garment with one photo" (EN/FA): photo + name
  EN/FA + price/stock + material + model height/size + original
  colour + more colours + sizes. Preview, big submit, build status
  list (waiting/building/ready/failed), one-tap Publish.
- Stage A instant in production (Pillow): clean 3:4 card, zoom crops
  full/chest/sleeve/hem, draft product (featured, unpublished),
  GenerationJob queued with exact AI prompts. Auto SKU.
- Stage B AI worn/side/back: unattended via Gemini image-edit when
  IMAGE_GEN_API_KEY env is set; currently NO key in production, so
  jobs wait as awaiting_generation and Muse processes the queue
  (AUTO-PIPELINE.md runbook: generate with stored prompts, visual
  exact-garment check, POST attach). Server then generates colour
  variants (garment-only recolour, skin/face/hair/background
  protected, numpy) + per-size stock; job ready; publish one tap.
  Product then appears hero (newest featured first)/rail/build-look/
  runway/shop/PDP with wear motion, 360, colours, zoom.
- International gaps applied: material/model-size/SKU/delivery on
  PDP, gallery counter, always-visible sizes on card (sold-out
  struck through), composition EN/FA fix.
- REAL BUG FIXED: CORS_ALLOW_CREDENTIALS was missing — browsers
  blocked credentialed cross-origin API responses (blank live
  screenshots). Verified header live after fix.

## End-to-end test (live, real upload)
Test garment photo (burgundy gold-embroidered dress on hanger)
uploaded via live API -> 201 awaiting_generation, card+zoom done.
Worn/side/back generated from source, visually exact garment
(source-worn-side-back.jpg). Attach -> ready, 4 colourways
Burgundy/Navy/Plum/Charcoal worn+side+back (colour-variants-worn.jpg;
face/hair clean after head-zone protection; minor hem-edge fringe
named). Published -> first in products, PDP SKU/fabric/model
168cm/M, COD order WC-XYGURG 6,500 AFN colour Navy, stock 5->4,
cancel -> 5. Test product deactivated after (public 404 after
cache expiry). Migrations 0013/0014 on TiDB via temp token endpoint,
endpoint+env removed, verified 404.
UI proof (local API, same images; headless cannot tunnel live):
round15-proof-sheet.jpg home/PDP/admin-autoadd/shop-mobile, 0 errors.

## Tests
Backend 69/69 (3 new pipeline tests incl. skin-protection recolour),
frontend 16/16, build within budget.

## Honest limits
- Stage B is agent-assisted until owner provides IMAGE_GEN_API_KEY
  (Google AI key + billing decision); then fully unattended, no
  code change. Admin status shows waiting honestly meanwhile.
- Generation exactness depends on photo quality (flat, lit, full
  garment best); owner previews before publish.
- First colour chosen must be the photo colour.
