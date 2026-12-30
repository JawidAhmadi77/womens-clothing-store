# Auto-pipeline — owner uploads one photo, site builds the rest

Owner flow (Admin → "Add a new garment with one photo"):
one garment photo (phone photo OK) + name EN/FA + price + stock +
material + model height/size + original colour + more colours + sizes.
Everything else is automatic: clean card, zoom regions
(full/chest/sleeve/hem), girl-model worn photo, side + back 360
frames, colour variants (garment-only recolour, face protected),
hero/rail/build-look/runway/shop integration with the same motions.
Publish is one tap in Admin when the build shows "Ready".

## How it works (honest architecture)

Stage A — instant, in production (`backend/store/pipeline.py`, Pillow):
clean 3:4 card + four zoom crops stored as DB media assets; product
created as unpublished draft, featured; a `GenerationJob` is queued
with status `awaiting_generation` and the exact AI prompts stored.

Stage B — AI model photos (worn front / side / back):
- **Unattended** if `IMAGE_GEN_API_KEY` (Gemini image-edit) is set in
  the backend Vercel env: generation runs inside the upload request,
  colour variants are generated server-side, job → `ready`.
  Optional `IMAGE_GEN_MODEL` (default `gemini-2.5-flash-image`).
- **Agent-assisted** (current production — no key set): the job waits
  in Admin as "Waiting for model photos". Muse processes the queue:
  1. `GET /api/v1/admin/generation-jobs/` (staff JWT) — list jobs,
     each with `source_url` and stored `prompts`.
  2. Download `source_url`; generate worn/side/back with the image
     edit tool using the stored prompts verbatim (exact garment:
     same colour/embroidery/pattern/length). Check each result
     visually against the source — reject/regenerate mismatches.
  3. `POST /api/v1/admin/generation-jobs/<id>/attach/` multipart
     fields `worn`, `side`, `back`. Server crops 3:4, generates
     colour variants (garment-only, skin/face/background protected),
     writes variants + per-size stock, job → `ready`.
  4. Owner taps Publish in Admin (or agent on his word). Product
     appears in hero (featured), rail, build-look, runway, shop and
     product page with wear motion, 360 rotate, colours, zoom.

Nothing is faked: before stage B completes the product is an
unpublished draft; sample products stay sample-labelled and
unorderable; colour variants are never invented URLs.

## Limits (plain)

- Generation quality depends on the uploaded photo: flat, well-lit,
  full garment visible = best exact-garment match. Busy background /
  folded garment = weaker match; owner preview before publish is
  the control.
- First colour in the form must be the colour in the photo; other
  colourways are recolours of the generated photos.
- Recolour mask protects skin/face/background; very pale sheer
  fabric may recolour weakly (named, checked on proof sheets).
- To make stage B fully unattended: set `IMAGE_GEN_API_KEY` in the
  `womens-clothing-api` Vercel env (needs owner's Google AI key +
  billing decision). No code change needed.
