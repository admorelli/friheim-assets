# Friheim UI assets (procedural)

Decision (Allan, 2026-12-25): Friheim ships its **own UI assets**, visually
close to the recent (2018+) client UI — "pra já podem ser um clone do mais
recente" — instead of pinning newer official data.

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
