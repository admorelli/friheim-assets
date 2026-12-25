# Friheim server icon

Painted original (art v2, approved by Allan 2026-12-25): a Nordic hall
arch with knotwork stone pillars around a glowing faceted gold diamond.
No official game art.

- Decision: icon A (hall + diamond). Icon B stays in `../proposals-v2/`.
- Dark master: `../proposals-v2/icon-a-hall-diamond.png` (1600×1600).
- Light variant for light backgrounds: `friheim-icon-light.png`
  (pale dawn field, same arch/diamond, darker outlines).
- Exports: `friheim-icon-{16..512}.png`, `friheim.ico`,
  `friheim-icon-light-{16..512}.png`, `friheim-light.ico`,
  `favicon-16.png`, `favicon-32.png`, monochrome PNGs.
- Consumers: site favicon (light/dark via `prefers-color-scheme`),
  client Flatpak `icon.png`, launcher `assets/` + Flatpak icon
  (next bundle). Keep this folder canonical; do not redraw copies.
- The old flat vector (`friheim-icon.svg`, `build_icon.py`) is retired;
  kept only as history.

Login backgrounds live in `../login-backgrounds/`: dawn peaks (A) and
aurora hall (B), 1920×1200 masters, 640×480 login BMP crops and
997×626 character-select crops. The client alternates A/B each launch;
Extras → Login background can fix Alternate/Dawn/Aurora.
