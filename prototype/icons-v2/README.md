# Friheim icon prototype v2

Status: **approved by Allan on 2026-12-25 15:08 WET for use in the
Friheim pipeline/assets.** No push without coordination. Original
Friheim prototype art; no Gravity or third-party assets. Approval covers
this 16-icon set and its pipeline — it is not approval to scale blindly
to ~30k icons; scaling still needs the batch plan below.

Allan rejected v1 on 2026-12-25 ("como prototipo vale, mas está
orrendo"): flat clip-art, thin outlines, empty silhouettes, monochrome
identity colours. V2 changes the art direction, not just the polish.

## Art direction

- **Painterly semi-realistic game icons**, not flat symbols: steel, glass,
  leather, parchment, gemstone and gold are rendered as materials with
  highlights, occlusion and cast shadow.
- **One light**: top-left key light, cool navy fill, warm gold bounce.
  Every icon in a batch shares camera, scale and shadow direction.
- **Bold silhouette first**: the category must read at 24 px from shape
  alone. Detail lives inside the silhouette, never instead of it.
- **Friheim accents, natural materials**: navy/teal/gold appear as enamel,
  gems and trim; potions stay red/blue, leather stays brown, parchment
  stays cream. Identity must not make the set monochrome.
- **Diamond motif** is a recurring Friheim signature (card, shield, ring),
  used sparingly so it stays a signature instead of wallpaper.
- **Skills are effects, items are objects**: fire/heal/lightning/frost use
  luminous energy and particles; equipment/consumables use solid objects.
  Players separate the two families at a glance in the hotbar.
- No copied silhouettes, palettes or compositions from Gravity art.

## Prototype set (16)

Items: sword, shield, HP potion, SP potion, card, gem, scroll, boots,
ring, bow, staff, axe. Skills: fire, heal, lightning, frost.

Review files in `out/`:

- `icons-v2-sheet.png` — full set with labels.
- `icons-v2-sizes.png` — true-size 24/48/96 px rows plus 24 px pixels
  magnified ×6 without smoothing.
- `icons-v2-inventory-hotbar.png` — inventory grid, item detail and
  hotbar mock in the approved identity.
- `icons/<name>.png` — 256 px transparent masters;
  `icons/<name>-24.png`, `-48.png`, `-96.png` — production-size exports.

## Pipeline (how this scales to ~30k items / ~1.8k skills)

1. **Category templates first.** Define silhouette, camera, material set
   and accent placement per category (weapon, armour, consumable, card,
   gem, scroll, accessory, skill element). A new icon inherits the
   template; it is never invented from a blank page.
2. **Batch generation in sheets.** Generate 4×4 sheets per category with
   fixed parameters: solid dark navy background, even grid, equal
   padding, same light/camera/scale, no text/frames. Batching is what
   keeps style consistent; one-off generation drifts.
3. **Mechanical cleanup.** `build_icons.py` crops cells, estimates the
   background, derives a soft alpha matte, drops bleed fragments from
   neighbouring cells, normalises occupancy to 94% of the canvas and
   exports 256/96/48/24 px. Small exports get fixed enhancement
   (saturation ×1.16, contrast ×1.08, unsharp mask) — geometry never
   changes at export time.
4. **Recognition gate.** Every icon must be named correctly at 24 px
   before colour is considered. Failures go back for a simpler
   silhouette, never for more detail.
5. **Hand-polish the top ~200.** Potions, manuals, gums, cards, currency
   and daily hotbar skills get individual art direction and pixel-level
   cleanup. The long tail rides the category pipeline.
6. **Provenance log.** Each batch records prompt/template version, date,
   reviewer and approval. Generated art is Friheim's only with a clean,
   auditable trail; nothing derived from official data enters the set.

### Parameters that must stay fixed across batches

| Parameter | Value |
|---|---|
| Master canvas | 256 px, subject occupancy 94% |
| Background for generation | solid `#0B1220`, even 4×4 grid |
| Light | top-left key, navy fill, gold bounce |
| Accents | teal `#178C8C`/`#5EC8C0`, gold `#D4A020` |
| Small-size enhancement | saturation 1.16, contrast 1.08, unsharp 145% |
| Review sizes | 24 / 48 / 96 px, true size, no smoothing |

## Next generation direction (Allan, 2026-12-25 15:08 WET)

Allan approved this painterly set ("gostei dos icones, pode usar") and
asked for the next generation — his words were a later "v2"; in practice
the generation after this one, so it should land as `icons-v3/` to avoid
confusing it with this approved set — to sit closer to Ragnarok's mood:
**more cartoonish, warmer and less serious**, without copying Gravity
assets, silhouettes, palettes or compositions.

Direction for that generation:

- Rounder, chunkier proportions; softer edges; friendlier materials.
  Charming first, epic second — the current set leans a little too
  serious/realistic for the game's tone.
- Brighter, more saturated colour with the navy/teal/gold identity as
  accents, not as a desaturating filter.
- Same hard gates as v2, unchanged: category readable at **24 px by
  silhouette before colour**, one shared light/camera per batch, fixed
  parameters, 24/48/96 true-size review, hand-polish for the top ~200,
  provenance log per batch.
- Prototype the cartoon direction on the same 16 categories first and
  get Allan's visual approval on the sheet + 24 px test before any
  batch scaling. Do not scale to ~30k without a written batch plan
  (categories, batch size, review owner, rejection rate budget).

## Known limits of this prototype

- The card reads slightly like a book at large size; acceptable as a
  collectible-card object, revisit if Allan wants a flatter card.
- Bow and staff are the weakest 24 px silhouettes (thin diagonals);
  production versions should thicken limbs and enlarge the focal gem.
- Alpha mattes are derived, not painted; final masters for the top-200
  should be cleaned by hand before shipping.

## Rebuild

```bash
cd friheim-assets/prototype/icons-v2
python3 build_icons.py
```
