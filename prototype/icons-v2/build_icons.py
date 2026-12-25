#!/usr/bin/env python3
"""Build Friheim icon prototype v2 deliverables from the generated master sheet.

The master sheet is original Friheim prototype art generated for this project.
This script crops the 4x4 sheet, estimates the dark navy background, derives a
soft alpha matte, normalises each icon, and renders review sheets/mocks.
"""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
MASTER = next(ROOT.glob("media-generation-*.webp"))
OUT = ROOT / "out"
ICONS = OUT / "icons"
OUT.mkdir(exist_ok=True)
ICONS.mkdir(exist_ok=True)

NAMES = [
    "sword", "shield", "potion-hp", "potion-sp",
    "card", "gem", "scroll", "boots",
    "ring", "bow", "staff", "axe",
    "skill-fire", "skill-heal", "skill-lightning", "skill-frost",
]
LABELS = [
    "Sword", "Shield", "HP potion", "SP potion",
    "Card", "Gem", "Scroll", "Boots",
    "Ring", "Bow", "Staff", "Axe",
    "Fire", "Heal", "Lightning", "Frost",
]

NAVY = (11, 18, 32)
PANEL = (16, 24, 39)
PANEL_2 = (27, 42, 74)
TEAL = (94, 200, 192)
GOLD = (212, 160, 32)
TEXT = (234, 241, 250)
MUTED = (169, 188, 212)


def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def estimate_background(cell: np.ndarray) -> np.ndarray:
    """Estimate the smooth radial navy background from border samples."""
    h, w, _ = cell.shape
    border = np.concatenate([
        cell[:8].reshape(-1, 3), cell[-8:].reshape(-1, 3),
        cell[:, :8].reshape(-1, 3), cell[:, -8:].reshape(-1, 3),
    ]).astype(np.float32)
    edge = np.median(border, axis=0)
    # Centre is slightly lighter in the generated sheet.  A gentle radial
    # lift is enough for a matte; object colours remain far from this model.
    yy, xx = np.mgrid[0:h, 0:w]
    r2 = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    lift = np.clip(1.0 - r2, 0, 1)[..., None] * np.array([4, 8, 14], np.float32)
    return edge[None, None, :] + lift


def matte(cell_img: Image.Image) -> Image.Image:
    cell = np.asarray(cell_img.convert("RGB")).astype(np.float32)
    bg = estimate_background(cell)
    dist = np.sqrt(np.sum((cell - bg) ** 2, axis=2))
    # Soft threshold: background noise -> 0, object edge -> 1.
    alpha = np.clip((dist - 13.0) / 34.0, 0, 1)
    # Keep only components connected to the main subject mass; this removes
    # isolated background sparkle while retaining skill glow attached to it.
    mask = alpha > 0.18
    labelled, count = ndimage.label(mask)
    if count:
        sizes = ndimage.sum(mask, labelled, range(1, count + 1))
        keep = np.zeros(count + 1, bool)
        # Largest component plus any component at least 0.35% of the cell
        # (arrowheads, sparkles, detached glow) — but not tiny noise.
        keep[1:] = sizes >= max(90, sizes.max() * 0.004)
        # Drop fragments bleeding in from the row above (drop shadows at
        # the very top edge of a cell, far from the subject mass).
        objects = ndimage.find_objects(labelled)
        main = int(np.argmax(sizes)) + 1
        for idx, sl in enumerate(objects, start=1):
            if idx != main and sl is not None and sl[0].start <= 10 and sl[0].stop < cell.shape[0] * 0.16:
                keep[idx] = False
        alpha = alpha * keep[labelled]
    alpha_img = Image.fromarray((alpha * 255).astype(np.uint8), "L")
    alpha_img = alpha_img.filter(ImageFilter.GaussianBlur(0.7))
    rgba = cell_img.convert("RGBA")
    rgba.putalpha(alpha_img)
    return rgba


def normalise(icon: Image.Image, size=256, occupancy=0.88) -> Image.Image:
    bbox = icon.getchannel("A").point(lambda a: 255 if a > 60 else 0).getbbox()
    if bbox:
        icon = icon.crop(bbox)
    scale = min(size * occupancy / icon.width, size * occupancy / icon.height)
    new = (max(1, round(icon.width * scale)), max(1, round(icon.height * scale)))
    icon = icon.resize(new, Image.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(icon, ((size - new[0]) // 2, (size - new[1]) // 2))
    return canvas


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def export_size(icon: Image.Image, size: int) -> Image.Image:
    """Production export: small sizes get contrast/saturation/sharpening so
    silhouettes survive; geometry is never changed at export time."""
    out = icon.resize((size, size), Image.LANCZOS)
    if size <= 48:
        out = ImageEnhance.Color(out).enhance(1.16)
        out = ImageEnhance.Contrast(out).enhance(1.08)
        out = out.filter(ImageFilter.UnsharpMask(radius=1.1, percent=145, threshold=1))
    return out


def paste_icon(base, icon, box, pad=4):
    x, y, w, h = box
    thumb = icon.resize((w - pad * 2, h - pad * 2), Image.LANCZOS)
    base.alpha_composite(thumb, (x + pad, y + pad))


def build_icons():
    sheet = Image.open(MASTER).convert("RGB")
    cell_w, cell_h = sheet.width // 4, sheet.height // 4
    icons = []
    for i, name in enumerate(NAMES):
        x, y = (i % 4) * cell_w, (i // 4) * cell_h
        cell = sheet.crop((x, y, x + cell_w, y + cell_h))
        icon = normalise(matte(cell))
        icon.save(ICONS / f"{name}.png")
        for size in (24, 48, 96):
            export_size(icon, size).save(ICONS / f"{name}-{size}.png")
        icons.append(icon)
    return icons


def review_sheet(icons):
    # 16 icons at 96px with labels.
    W, H = 1600, 1180
    img = Image.new("RGBA", (W, H), NAVY + (255,))
    d = ImageDraw.Draw(img)
    d.text((56, 42), "Friheim icon direction v2", font=font(44, True), fill=TEXT)
    d.text((56, 98), "Painterly materials  •  bold silhouettes  •  navy / teal / gold accents  •  natural material colours",
           font=font(23), fill=MUTED)
    for i, (icon, label) in enumerate(zip(icons, LABELS)):
        col, row = i % 4, i // 4
        x, y = 56 + col * 380, 160 + row * 248
        rounded(d, (x, y, x + 336, y + 204), 22, PANEL, (38, 64, 96), 2)
        # subtle slot glow
        glow = Image.new("RGBA", (336, 204), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse((68, 8, 268, 190), fill=(23, 140, 140, 34))
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(28)), (x, y))
        paste_icon(img, icon, (x + 92, y + 4, 152, 152), 0)
        tw = d.textlength(label, font=font(24, True))
        d.text((x + (336 - tw) / 2, y + 168), label, font=font(24, True), fill=TEXT)
    img.convert("RGB").save(OUT / "icons-v2-sheet.png", quality=95)


def size_sheet(icons):
    # Actual-size proof: 24 / 48 / 96 px, enlarged with nearest-neighbour
    # insets so Allan can judge pixels, plus true-size rows.
    W, H = 1900, 1040
    img = Image.new("RGBA", (W, H), NAVY + (255,))
    d = ImageDraw.Draw(img)
    d.text((56, 40), "Recognition test — 24 / 48 / 96 px", font=font(42, True), fill=TEXT)
    d.text((56, 94), "All three rows are true size.  Large cells below show 24 px pixels magnified without smoothing.",
           font=font(23), fill=MUTED)
    sizes = [24, 48, 96]
    for s_idx, size in enumerate(sizes):
        y = 150 + s_idx * 112
        d.text((56, y + max(0, size // 2 - 13)), f"{size}px", font=font(24, True), fill=GOLD)
        for i, icon in enumerate(icons):
            x = 150 + i * 108
            rounded(d, (x, y, x + 96, y + 96), 12, PANEL, (38, 64, 96), 1)
            thumb = export_size(icon, size)
            img.alpha_composite(thumb, (x + (96 - size) // 2, y + (96 - size) // 2))
    # Magnified 24px pixels for the eight hardest silhouettes.
    d.text((56, 512), "24 px pixels, magnified ×6", font=font(30, True), fill=TEXT)
    chosen = [0, 2, 4, 6, 9, 10, 12, 14]
    for j, i in enumerate(chosen):
        x, y = 56 + j * 228, 570
        rounded(d, (x, y, x + 204, y + 190), 18, PANEL, (38, 64, 96), 2)
        tiny = export_size(icons[i], 24).resize((144, 144), Image.NEAREST)
        img.alpha_composite(tiny, (x + 30, y + 8))
        label = LABELS[i]
        tw = d.textlength(label, font=font(21, True))
        d.text((x + (204 - tw) / 2, y + 156), label, font=font(21, True), fill=TEXT)
    d.text((56, 820), "Pass rule: category must be named correctly at 24 px before colour is considered.",
           font=font(25, True), fill=TEAL)
    d.text((56, 866), "If a silhouette fails, simplify the shape first — never add detail.",
           font=font(24), fill=MUTED)
    img.convert("RGB").save(OUT / "icons-v2-sizes.png", quality=95)


def inventory_mock(icons):
    W, H = 1600, 1000
    img = Image.new("RGBA", (W, H), (7, 12, 22, 255))
    d = ImageDraw.Draw(img)
    # Inventory panel
    rounded(d, (56, 48, 1010, 760), 26, PANEL, (52, 82, 116), 2)
    d.text((92, 82), "Inventory", font=font(38, True), fill=TEXT)
    d.text((92, 130), "Midgard Pure", font=font(22), fill=TEAL)
    counts = ["", "", "24", "12", "1", "3", "5", "", "", "99", "", "", "2", "8", "", "1", "", ""]
    order = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 5, 2, 6, 4, 3, 8]
    for idx, icon_idx in enumerate(order):
        col, row = idx % 6, idx // 6
        x, y = 92 + col * 148, 190 + row * 148
        rounded(d, (x, y, x + 132, y + 132), 16, (13, 22, 38), (43, 68, 98), 2)
        paste_icon(img, icons[icon_idx], (x + 8, y + 8, 116, 116), 0)
        if counts[idx]:
            d.text((x + 96, y + 98), counts[idx], font=font(22, True), fill=(255, 255, 255),
                   stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((92, 716), "Zeny  128,450", font=font(24, True), fill=GOLD)
    # Tooltip / detail card
    rounded(d, (1050, 48, 1544, 760), 26, PANEL, (52, 82, 116), 2)
    paste_icon(img, icons[2], (1160, 92, 274, 274), 0)
    d.text((1092, 392), "HP Potion", font=font(36, True), fill=TEXT)
    d.text((1092, 442), "Restores health over time.", font=font(23), fill=MUTED)
    d.text((1092, 492), "Consumable  •  Account-bound", font=font(22), fill=TEAL)
    rounded(d, (1092, 560, 1502, 632), 14, GOLD)
    d.text((1210, 580), "Use item", font=font(26, True), fill=(27, 42, 74))
    # Hotbar
    rounded(d, (300, 812, 1300, 952), 24, (13, 22, 38, 235), (52, 82, 116), 2)
    hot = [12, 13, 14, 15, 2, 3, 6, 4]
    keys = ["1", "2", "3", "4", "Q", "W", "E", "R"]
    for i, icon_idx in enumerate(hot):
        x = 330 + i * 118
        rounded(d, (x, 838, x + 96, 934), 14, PANEL_2 if i == 0 else (16, 28, 48),
                GOLD if i == 0 else (43, 68, 98), 3 if i == 0 else 2)
        paste_icon(img, icons[icon_idx], (x + 8, 842, 80, 80), 0)
        d.text((x + 8, 842), keys[i], font=font(18, True), fill=(255, 255, 255),
               stroke_width=2, stroke_fill=(0, 0, 0))
    img.convert("RGB").save(OUT / "icons-v2-inventory-hotbar.png", quality=95)


def main():
    icons = build_icons()
    review_sheet(icons)
    size_sheet(icons)
    inventory_mock(icons)
    manifest = {
        "version": "prototype-v2",
        "master": MASTER.name,
        "icons": NAMES,
        "master_size_px": 256,
        "review_sizes_px": [24, 48, 96],
        "provenance": "Original Friheim prototype art generated for this project; no Gravity or third-party assets.",
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"built {len(icons)} icons -> {OUT}")


if __name__ == "__main__":
    main()
