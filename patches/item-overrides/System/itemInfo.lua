-- Friheim item-description override: hand-written entry only (23484).
-- Layered by the client over the player item table. The full generated
-- overlay from the 2026-12-25 audit (11,853 entries, mostly ROenglishRE
-- translation fixes) is derived translation data and is not committed
-- here; see audit-2026-12-25.md. This entry is original Friheim text
-- matching the server script exactly.
tbl = {
    [23484] = {
        unidentifiedDisplayName = "First Aid Box (5)",
        unidentifiedResourceName = "\192\192\177\222\195\179\196\161\187\243\192\218",
        unidentifiedDescriptionName = {
            "A sealed box of basic supplies for a new adventurer.",
            "Open it from level 5."
        },
        identifiedDisplayName = "First Aid Box (5)",
        identifiedResourceName = "\192\192\177\222\195\179\196\161\187\243\192\218",
        identifiedDescriptionName = {
            "A box of basic supplies for a new adventurer.",
            "Contains:",
            "10x Blue Potion",
            "20x Fresh Milk",
            "15x Novice Magnifier",
            "1x [Not For Sale] Concentration Potion",
            "1x First Aid Box (10)",
            "^ff0000Make sure you have room in your inventory before opening it.^000000",
            "^0000CCRequirement:^000000 Base Level 5",
            "^0000CCWeight:^000000 0"
        },
        slotCount = 0,
        ClassNum = 0,
        costume = false
    },
}
