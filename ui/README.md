# Friheim UI assets (procedural)

Decision (Allan, 2026-12-25): Friheim ships its **own UI assets**, visually
close to the recent (2018+) client UI — for now a clone of the most
recent one — instead of pinning newer official data.

## Clone, not copy

- Same **layout, dimensions, states and function** as the images the Rust
  client expects, generated procedurally by `generate_ui.py`. Original
  artwork drawn by code; no Gravity file is copied, traced or redistributed.
- Official game data stays player-supplied and is never committed here.
  If a player supplies their own official data locally, that is a private
  overlay for their machine only and never enters git.
- Magenta (255,0,255) is the client's transparent colour key.

## Design system

Light panels and blue borders like the recent client UI, Friheim identity:
navy `#1B2A4A`, teal `#178C8C`, gold `#D4A020`, panel `#F4F7FB`, border
`#8FA8C8`, accent `#2E7FC2`. States: `normal`, `over` (hover, brighter),
`press` (darker, content nudged down), `off` (grey), `on` (lit).

## Inventory

`missing-ui.txt` is the 506 unique missing-image paths from the client log
against the pinned iRO Oct-2023 data; `inventory.csv` classifies each by
folder, format (434 BMP / 72 TGA), function, state, priority and — where the
client layout defines it — dimensions. Regenerate with:

```bash
python3 generate_ui.py inventory
```

Folders by priority: `select_character_ver3` (36, done),
`make_character_ver2` (124), `basic_interface`+`statuswnd`+`inventory`+
`menu_icon` (46), `navigation_interface3` (113), `refining_renewal` (89) +
`grade_enchant` (28) + `itemreform` (4), then `cashemotion` (20),
`clan_system` (12), `renewalparty` (9), `swap_equipment` (6),
`reputation` (4), `guild` (2) and 2 loose images.

## Prototype: character select

```bash
python3 generate_ui.py select   # 36 images into out/ + preview-select.png
```

Dimensions from the client layout (`ui/char_select.rs`): backdrop
997×626, info panel 188×600 with field labels, cards 157×195 (occupied /
empty-create / locked / 8-frame animated selection border), info buttons
131×24, Game Start 165×110 (original slime mascot; the client draws the
label over it), page arrows 21×28, close 17×18.

Install as a loose overlay (reversible — delete the folder to undo):

```bash
cp -r out/data/texture/* <game-data>/data/texture/
```

## Not images: Lua tables

8 tables are also missing from the pinned data (`lapineddukddakbox`,
`lapineupgradebox`, `itemdbnametbl`, `itemreformsystem`, `enchantlist`,
`stylingshopinfo_f`, `selectpackageitem_cln`, `agitconfig_f`). Those are
data tables, not art: they need Friheim-authored tables matching what the
server actually offers (YAGNI: empty/minimal tables for systems Friheim
does not run), decided per system — not generated here.

## Complete Friheim UI skin (2026-12-25)

Scope clarified by Allan: **UI elements only**. Item/skill icon replacement
is out of scope; `prototype/icons-v2/` stays an approved direction reference,
not a production pipeline.

`generate_skin.py` generates the full loose skin from `inventory.csv` +
`dimensions.csv` (exact client dimensions; cashemotion from the client layout
constants): all **506 inventoried UI images** — including the 20
`cashemotion` images missing from the current data — plus 16 login extras
(original login background `bgi_temp.bmp`, login/service/message windows and
their buttons). Original artwork drawn by code in the Friheim identity (navy/teal/gold). Revised 2026-12-25 after Allan's feedback
("exagerou no cartoon"): modern, clean, welcoming, only slightly less
serious, with a KDE Oxygen-inspired surface language -- soft glass,
subtle vertical gradients, rounded corners, top light, tactile buttons.
No mascots or faces in the chrome, no KDE/Gravity asset copied, traced
or redistributed. States normal/hover/press/off/on/disabled/select,
English labels.

Anchors follow the client layout exactly (char_select.rs / char_make.rs):
card feet (80,137), info value boxes (59,90) rows of 17, Game Start
(816,407) 165x110 with the client-drawn label zone (top+57) kept clear,
race feet (60,136), model feet (500,228), name field (435,268).
`preview-alignment.png` composes select (997x626) and creation (794x422)
at real size; `preview-compare.png` is before/after.

```bash
python3 generate_skin.py all   # skin/Friheim/ (522) + preview/compare/alignment
```

Delivery/default (Allan, 2026-12-25): the launcher patch overlay installs
`Skin/Friheim/` into its own `<game-data>/Skin/` (not the project copy), and
Friheim is the client's default skin with no manual selection; a legacy empty
skin setting migrates to Friheim, while explicitly picking the basic look is
saved as `<Basic Skin>` and persists. The 20 Friheim `cashemotion` images
also stand in as a base overlay under the basic look, so the classic skin
does not log them missing. Delete the folder to undo; player-supplied data
is untouched. Awaiting Allan's visual approval before calling the skin
complete or pushing.

### Skin fix pass (2026-12-25, Allan's in-game screenshot)

525 images now (+3): `basic_interface/basewin_bg2.bmp` (clean basic-info
background; the classic one has baked labels that collided with the
client-drawn text), `basic_interface/itemwin_mid.bmp` (clean inventory
cell wells instead of the classic ovals) and
`basic_interface/friheim_item_fallback.bmp` (original gold/teal diamond
"?" shown by the client when an item icon is missing from player data, so
inventory slots never render blank). Status window backgrounds now carry
the STR/AGI/... labels baked at the exact client value anchors (the
client only draws values); the generic navy header band that swallowed
the first value row is gone from all panels, and the menu background
wells align with the client button grid. Login/select backdrops redrawn
as an epic but clean original dawn over layered ridges (one focal sun,
mist bands, sparse diamond constellation, calm centre for panels).
Previews: `preview-skin-fix.png`, `preview-login-epic.png`. Awaiting
Allan's visual approval.
