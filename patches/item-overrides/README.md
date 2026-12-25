# Friheim item overrides

`System/itemInfo.lua` is layered by the client over the player's own item
table. Only entries broken in the shipped data belong here; everything else
keeps the player's table.

## 23484 — First Aid Box (5)

- Server (`db/re/item_db_usable.yml`): usable, base level 5, fully bound
  (no drop/trade/cart/storage/mail/auction). Script grants 10x Blue Potion
  (11518), 20x Fresh Milk (11614), 15x Novice Magnifier (12325),
  1x [Not For Sale] Concentration Potion (22542) and 1x First Aid Box (10)
  (23485). It is also a starting item (`start_items` in char_athena.conf).
- Client: the shipped `System/iteminfo.lub` has no readable English entry
  for 23484, and no translation table is installed in game-data, so the
  item shows without a proper name/description. The ROenglishRE source has
  a correct entry, but it is not shipped.
- Fix: this overlay supplies the name, an English description matching the
  server script exactly, and the original resource name for the icon
  (with the Friheim fallback icon if the resource is missing).

Deploy: shipped 2026-12-25 as patch 6 `friheim-items.thor`, manifest
`2026-12-25.11` (signed, signature verified by friheim-fetch-data).
The overlay now carries 11,853 entries from the full item audit
(see `audit-2026-12-25.md`): 8,471 translation fixes, 3,381 entries
synthesised from the server item_db, plus hand-written 23484.

## What is committed here

Only the hand-written 23484 entry (`System/itemInfo.lua`), this README and
the audit. The full generated overlay (11,853 entries: ROenglishRE
translation fixes plus entries synthesised from the server item_db) is
derived translation/game data, so it is not committed to friheim-assets
(see the no-Gravity-data boundary in `../../AGENTS.md`); it ships only as
the signed launcher patch referenced above, generated from the audit.
