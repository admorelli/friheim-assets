#!/usr/bin/env python3
"""Generate the complete Friheim UI skin (loose images only, no Gravity art).

Scope (Allan, 2026-12-25): replace UI elements only -- the 506 inventoried
interface images (incl. the 20 cashemotion images missing from the current
data) plus original login / character-select backgrounds. Item and skill
icons are out of scope; icons-v2 stays an approved direction reference.

Every image is original artwork drawn by code in the Friheim identity
(navy/teal/gold; modern, clean and welcoming, only slightly less serious
than a productivity app -- no mascots or faces in the chrome). Surface
language is KDE Oxygen-inspired (Allan, 2026-12-25): soft glass, subtle
vertical gradients, rounded corners, top light, tactile buttons; original
code-drawn art, no KDE or Gravity asset copied. At the exact dimensions the
client layout expects (dimensions.csv: measured from the local data index,
cashemotion from the client layout constants). States follow the file name:
normal / over (hover) / press / off / on / disable / select / pick.

Output: ui/skin/Friheim/... mirroring the client's Skin folder layout
(Skin/Friheim/basic_interface/x.bmp stands in for the interface image of the
same name). Magenta (255,0,255) is the client's transparent colour key.
Install reversibly by copying skin/Friheim into <game-data>/Skin/ and
picking "Friheim" in Esc > Game Settings > Skin; delete the folder to undo.

Usage: python3 generate_skin.py [skin|preview|all]
"""
import csv
import math
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = os.path.join(HERE, "skin", "Friheim")
UI = "유저인터페이스"

NAVY = (27, 42, 74)          # brand navy-800
NAVY_DEEP = (16, 24, 39)     # brand navy-900
NAVY_SOFT = (35, 54, 88)
TEAL = (15, 118, 110)        # brand teal-600
TEAL_LIT = (94, 200, 192)    # brand teal-300
GOLD = (212, 160, 32)        # brand gold-500, scarce highlight
GOLD_LIT = (245, 158, 11)    # brand gold-400
PANEL = (244, 247, 251)
PANEL_ALT = (233, 239, 247)
BORDER = (196, 208, 222)
BORDER_DARK = (110, 128, 152)
INK = (27, 42, 74)
GREY = (186, 196, 208)
GREY_DARK = (100, 114, 134)
PINK = (216, 164, 176)       # muted rose, hair/emotion accent only
PINK_DARK = (164, 96, 114)
RED = (214, 69, 69)
GREEN = (47, 163, 107)
MAGENTA = (255, 0, 255)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def font(size):
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(path, max(8, size))
    return ImageFont.load_default()


class Canvas:
    """Supersampled drawing surface; coordinates are in final pixels."""

    def __init__(self, w, h, opaque=False):
        self.w, self.h = w, h
        self.ss = 4 if w * h <= 120_000 else 2 if w * h <= 700_000 else 1
        self.img = Image.new("RGBA", (w * self.ss, h * self.ss), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        if opaque:
            self.rect([0, 0, w, h], PANEL)

    def _box(self, box):
        return [v * self.ss for v in box]

    def rect(self, box, fill, outline=None, width=1, radius=0):
        radius = min(radius, max(0, (box[2] - box[0]) * 0.24), max(0, (box[3] - box[1]) * 0.24))
        if radius:
            self.d.rounded_rectangle(self._box(box), radius=radius * self.ss,
                                     fill=fill, outline=outline, width=max(1, round(width * self.ss)))
        else:
            self.d.rectangle(self._box(box), fill=fill, outline=outline,
                             width=max(1, round(width * self.ss)))

    def ellipse(self, box, fill, outline=None, width=1):
        self.d.ellipse(self._box(box), fill=fill, outline=outline, width=max(1, round(width * self.ss)))

    def line(self, pts, fill, width=1):
        self.d.line([(x * self.ss, y * self.ss) for x, y in pts], fill=fill,
                    width=max(1, round(width * self.ss)), joint="curve")

    def poly(self, pts, fill, outline=None, width=1):
        pts = [(x * self.ss, y * self.ss) for x, y in pts]
        self.d.polygon(pts, fill=fill)
        if outline:
            self.d.line(pts + [pts[0]], fill=outline, width=max(1, round(width * self.ss)), joint="curve")

    def arc(self, box, start, end, fill, width=1):
        self.d.arc(self._box(box), start, end, fill=fill, width=max(1, round(width * self.ss)))

    def text(self, xy, s, size, fill=INK, anchor="la"):
        self.d.text((xy[0] * self.ss, xy[1] * self.ss), s, font=font(size * self.ss),
                    fill=fill, anchor=anchor)

    def text_width(self, s, size):
        return self.d.textlength(s, font=font(size * self.ss)) / self.ss

    def gradient(self, top, bottom):
        for y in range(self.h):
            t = y / max(self.h - 1, 1)
            row = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
            self.rect([0, y, self.w, y + 1], row)

    def gradient_rect(self, box, top, bottom, radius=5, outline=None, width=1):
        """Oxygen-style soft glass: vertical gradient clipped to a rounded rect."""
        x0, y0, x1, y1 = [v * self.ss for v in box]
        wpx, hpx = max(1, int(x1 - x0)), max(1, int(y1 - y0))
        grad = Image.new("RGBA", (wpx, hpx))
        gd = ImageDraw.Draw(grad)
        for yy in range(hpx):
            t = yy / max(hpx - 1, 1)
            gd.line([(0, yy), (wpx, yy)],
                    fill=tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,))
        mask = Image.new("L", (wpx, hpx), 0)
        ImageDraw.Draw(mask).rounded_rectangle(
            [0, 0, wpx - 1, hpx - 1],
            radius=min(radius * self.ss, wpx // 2, hpx // 2), fill=255)
        self.img.paste(grad, (int(x0), int(y0)), mask)
        self.d = ImageDraw.Draw(self.img)
        if outline:
            self.d.rounded_rectangle([x0, y0, x1, y1],
                                     radius=min(radius * self.ss, wpx // 2, hpx // 2),
                                     outline=outline, width=max(1, round(width * self.ss)))
        # Top light: one bright line just inside the upper edge.
        if hpx > 8 and wpx > 12:
            self.line([(box[0] + radius * .8, box[1] + 1.4),
                       (box[2] - radius * .8, box[1] + 1.4)], (255, 255, 255), .9)

    def shadow(self, box, radius=5):
        """Soft drop shadow under a raised element."""
        self.rect([box[0] + 1, box[1] + 2, box[2] + 1, box[3] + 2],
                  (148, 164, 184), radius=radius)

    def diamond(self, cx, cy, r, fill=GOLD, outline=None):
        self.poly([(cx, cy - r), (cx + r * 0.7, cy), (cx, cy + r), (cx - r * 0.7, cy)], fill, outline)

    def finish(self):
        img = self.img.resize((self.w, self.h), Image.LANCZOS) if self.ss > 1 else self.img
        out = Image.new("RGB", (self.w, self.h), MAGENTA)
        alpha = img.split()[3].point(lambda a: 255 if a > 110 else 0)
        out.paste(img.convert("RGB"), mask=alpha)
        return out


def state_of(name):
    n = name.lower()
    for state in ("disable", "press", "over", "select", "pick", "normal", "off", "on"):
        if state in n:
            return state
    if n.endswith("_a.bmp") or n.endswith("_b.bmp"):
        return "over" if n.endswith("_a.bmp") else "press"
    return "normal"


STATE_STYLE = {
    # state: (fill, border, ink) -- flat tints, no gloss bands
    "normal": ((255, 255, 255), BORDER, INK),
    "over": ((238, 246, 245), TEAL, NAVY),
    "press": ((226, 235, 245), NAVY_SOFT, NAVY),
    "select": ((253, 246, 224), GOLD, NAVY),
    "pick": ((253, 246, 224), GOLD, NAVY),
    "on": ((230, 244, 242), TEAL, NAVY),
    "off": ((240, 243, 247), GREY, GREY_DARK),
    "disable": ((237, 240, 244), GREY, GREY_DARK),
}

LABELS = [
    ("getdirections", "Directions"), ("arrowback", ""), ("shortui", "Macro"),
    ("search", "Search"), ("buy", "Buy"), ("close", "Close"), ("female", "Female"),
    ("male", "Male"), ("make", "Create"), ("hairstyle", ""), ("leftturn", ""),
    ("rightturn", ""), ("refining_again", "Again"), ("refining_return", "Return"),
    ("refining", "Refine"), ("reform", "Reform"), ("material", "Material"),
    ("start", "Start"), ("unbroken", "Safe"), ("change", "Change"),
    ("confirm", "Confirm"), ("listtab", "List"), ("roadlistwnd", "Routes"),
    ("searchbar", "Search"), ("share", "Share"), ("connect", "Connect"),
    ("exit", "Exit"), ("cancel", "Cancel"), ("back", "Back"), ("next", "Next"),
    ("ok", "OK"), ("help", "Help"), ("intro", "Intro"), ("request", "Request"),
    ("menu", ""), ("expand", ""), ("chance_up", ""), ("chance_down", ""),
    ("maximize", ""), ("maximum", ""), ("comparison_resize", ""),
    ("e_change", "Swap"), ("e_off", "Off"), ("view", "View"),
]


def label_for(name):
    n = name.lower()
    for key, label in LABELS:
        if key in n:
            return label
    return ""


def glyph(c, name, cx, cy, r, colour):
    """Small original pictograms, drawn from the file name's meaning."""
    n = name.lower()
    w = max(1.4, r * 0.22)
    if "close" in n or "exit" in n and r < 9:
        c.line([(cx - r * .55, cy - r * .55), (cx + r * .55, cy + r * .55)], colour, w)
        c.line([(cx + r * .55, cy - r * .55), (cx - r * .55, cy + r * .55)], colour, w)
    elif "search" in n:
        c.ellipse([cx - r * .75, cy - r * .75, cx + r * .25, cy + r * .25], None, colour, w)
        c.line([(cx + r * .2, cy + r * .2), (cx + r * .75, cy + r * .75)], colour, w)
    elif "arrowback" in n or "back" in n or "left" in n:
        c.poly([(cx + r * .6, cy - r * .7), (cx - r * .6, cy), (cx + r * .6, cy + r * .7)], colour)
    elif "right" in n:
        c.poly([(cx - r * .6, cy - r * .7), (cx + r * .6, cy), (cx - r * .6, cy + r * .7)], colour)
    elif "up" in n or "maximum" in n or "maximize" in n or "expand" in n:
        c.poly([(cx - r * .7, cy + r * .5), (cx, cy - r * .6), (cx + r * .7, cy + r * .5)], colour)
    elif "down" in n or "dropdown" in n:
        c.poly([(cx - r * .7, cy - r * .5), (cx, cy + r * .6), (cx + r * .7, cy - r * .5)], colour)
    elif "lock" in n:
        c.arc([cx - r * .45, cy - r * .8, cx + r * .45, cy + r * .1], 180, 360, colour, w)
        c.rect([cx - r * .6, cy - r * .1, cx + r * .6, cy + r * .75], colour, radius=2)
    elif "checkbox" in n or "chk_" in n or "compare" in n:
        if "on" in n:
            c.line([(cx - r * .6, cy), (cx - r * .15, cy + r * .55), (cx + r * .65, cy - r * .55)], TEAL, w)
    elif "crown" in n:
        c.poly([(cx - r, cy + r * .6), (cx - r, cy - r * .4), (cx - r * .35, cy + r * .1),
                (cx, cy - r * .8), (cx + r * .35, cy + r * .1), (cx + r, cy - r * .4),
                (cx + r, cy + r * .6)], GOLD, GOLD_LIT)
    elif "location" in n or "destination" in n or "target" in n:
        c.poly([(cx, cy + r), (cx - r * .65, cy - r * .1), (cx + r * .65, cy - r * .1)], RED)
        c.ellipse([cx - r * .65, cy - r, cx + r * .65, cy + r * .3], RED)
        c.ellipse([cx - r * .28, cy - r * .62, cx + r * .28, cy - r * .05], (255, 255, 255))
    elif "notice" in n or "caution" in n:
        c.poly([(cx, cy - r), (cx + r, cy + r * .8), (cx - r, cy + r * .8)], GOLD_LIT, GOLD)
        c.text((cx, cy + r * .55), "!", max(9, int(r * 1.1)), NAVY, anchor="ms")
    elif "share" in n:
        for dx, dy in [(-.6, 0), (.6, -.6), (.6, .6)]:
            c.ellipse([cx + dx * r - r * .28, cy + dy * r - r * .28,
                       cx + dx * r + r * .28, cy + dy * r + r * .28], colour)
        c.line([(cx - r * .4, cy), (cx + r * .4, cy - r * .45)], colour, w)
        c.line([(cx - r * .4, cy), (cx + r * .4, cy + r * .45)], colour, w)
    elif "mouse" in n:
        c.rect([cx - r * .5, cy - r, cx + r * .5, cy + r], (255, 255, 255), colour, 1.2, radius=r * .5)
        c.line([(cx, cy - r), (cx, cy - r * .2)], colour, w)
    elif "map" in n:
        c.poly([(cx - r, cy - r * .6), (cx - r * .33, cy - r), (cx + r * .33, cy - r * .6),
                (cx + r, cy - r), (cx + r, cy + r * .6), (cx + r * .33, cy + r),
                (cx - r * .33, cy + r * .6), (cx - r, cy + r)], PANEL_ALT, colour, 1.2)
    elif "mob" in n:
        # Minimal paw mark, not a mascot face.
        c.ellipse([cx - r * .42, cy + r * .08, cx + r * .42, cy + r * .78], None, colour, w)
        for dx, dy in [(-.62, -.28), (-.22, -.55), (.22, -.55), (.62, -.28)]:
            c.ellipse([cx + dx * r - r * .17, cy + dy * r - r * .22,
                       cx + dx * r + r * .17, cy + dy * r + r * .22], None, colour, w)
    elif "npc" in n or "party" in n or "human" in n or "doram" in n:
        # Person outline: head circle + shoulders arc.
        c.ellipse([cx - r * .38, cy - r * .9, cx + r * .38, cy - r * .14], None, colour, w)
        c.arc([cx - r * .78, cy - r * .05, cx + r * .78, cy + r * 1.25], 200, 340, colour, w)
    elif "female" in n:
        c.ellipse([cx - r * .45, cy - r, cx + r * .45, cy - r * .1], None, colour, w)
        c.line([(cx, cy - r * .1), (cx, cy + r * .7)], colour, w)
        c.line([(cx - r * .4, cy + r * .3), (cx + r * .4, cy + r * .3)], colour, w)
    elif "male" in n:
        c.ellipse([cx - r * .55, cy - r * .1, cx + r * .35, cy + r * .8], None, NAVY_SOFT, w)
        c.line([(cx + r * .1, cy - r * .35), (cx + r * .8, cy - r)], NAVY_SOFT, w)
        c.line([(cx + r * .25, cy - r), (cx + r * .8, cy - r), (cx + r * .8, cy - r * .45)], NAVY_SOFT, w)
    elif "wheel" in n or "grade" in n:
        c.ellipse([cx - r, cy - r, cx + r, cy + r], None, GOLD, max(1.2, w * .55))
        for a in range(0, 360, 60):
            c.line([(cx, cy), (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))], GOLD, w * .7)
        c.diamond(cx, cy, r * .35, TEAL)
    elif "light" in n:
        fill = {"blue": (84, 158, 219), "red": RED}.get(
            next((k for k in ("blue", "red") if k in n), ""), (240, 243, 248))
        c.ellipse([cx - r, cy - r, cx + r, cy + r], fill, BORDER_DARK, 1)
        c.ellipse([cx - r * .5, cy - r * .65, cx - r * .05, cy - r * .2], (255, 255, 255))
    else:
        c.diamond(cx, cy, r * .8, TEAL if "on" in n else GOLD, NAVY_SOFT)


def button(w, h, name, state):
    c = Canvas(w, h)
    fill, border, ink = STATE_STYLE[state]
    dy = 1 if state == "press" else 0
    # Three-piece text buttons (left/mid/right) must tile seamlessly.
    m = re.search(r"_(left|mid|right)(?:_|\.)", name.lower())
    piece = "_" + m.group(1) if m and w <= 6 else None  # bt_left_off is an arrow, not a tile
    if piece:
        c.rect([0, 0, w, h], fill)
        c.line([(0, 0.5), (w, 0.5)], border, 1)
        c.line([(0, h - 0.5), (w, h - 0.5)], border, 1)
        if piece == "_left":
            c.line([(0.5, 0), (0.5, h)], border, 1)
            c.rect([1, 1, 3, h - 1], TEAL if state != "disable" else GREY)
        if piece == "_right":
            c.line([(w - 0.5, 0), (w - 0.5, h)], border, 1)
        return c.finish()
    radius = min(6, h // 2)
    box = [0.5, 0.5 + dy, w - 0.5, h - 0.5]
    if state != "press":
        c.shadow(box, radius)
    top = tuple(min(255, v + 10) for v in fill)
    bot = tuple(max(0, v - 14) for v in fill)
    c.gradient_rect(box, top, bot, radius=radius, outline=border, width=1.1)
    # bt_info / bt_make: the client draws the label centred on the button,
    # so the bitmap stays blank (a baked glyph would sit under the text).
    label = "" if name.lower().startswith(("bt_info", "bt_make")) else label_for(name)
    blank = name.lower().startswith(("bt_info", "bt_make"))
    show_glyph = not label or w >= 64 and any(
        k in name.lower() for k in ("search", "close", "female", "male", "share", "back"))
    if label and w >= 30:
        size = 11 if h >= 20 else 9
        while size > 7 and c.text_width(label, size) > w - (22 if show_glyph else 8):
            size -= 1
        tx = w / 2 + (7 if show_glyph else 0)
        c.text((tx, h / 2 + dy), label, size, ink, anchor="mm")
        if show_glyph:
            glyph(c, name, 11, h / 2 + dy, min(7, h * .32), ink)
    elif not blank:
        glyph(c, name, w / 2, h / 2 + dy, min(w, h) * .34, ink)
    return c.finish()


def tab(w, h, name, state):
    c = Canvas(w, h)
    fill, border, ink = STATE_STYLE["select" if state == "press" else "normal"]
    c.gradient_rect([0.5, 0.5, w - 0.5, h - 0.5],
                    tuple(min(255, v + 8) for v in fill),
                    tuple(max(0, v - 12) for v in fill),
                    radius=5, outline=border, width=1.1)
    if state == "press":
        c.rect([w - 4, 4, w - 1, h - 4], GOLD, radius=2)
    words = {"unbought": "New", "basic": "Basic", "bought": "Owned", "search": "Search"}
    word = next((v for k, v in words.items() if k in name.lower()), "Tab")
    glyph(c, "search" if word == "Search" else "grade" if word == "Owned" else "npc",
          w / 2, 13, 7, ink)
    # Vertical label, letter by letter, readable at native size.
    y = 25
    for ch in word.upper():
        c.text((w / 2, y), ch, 9, ink, anchor="mm")
        y += 8
    return c.finish()


def slot(w, h, name, state):
    c = Canvas(w, h)
    fill, border, ink = STATE_STYLE[state]
    if "red" in name.lower():
        border = RED
    if "blue" in name.lower():
        border = (84, 158, 219)
    c.gradient_rect([1, 1, w - 1, h - 1],
                    tuple(max(0, v - 10) for v in fill),
                    tuple(min(255, v + 6) for v in fill),
                    radius=min(5, min(w, h) // 4), outline=border, width=1.2)
    if "lock" in name.lower() or "disable" in name.lower():
        glyph(c, "lock", w / 2, h / 2, min(w, h) * .22, GREY_DARK)
    elif "empty" in name.lower():
        c.diamond(w / 2, h / 2, min(w, h) * .14, PANEL_ALT, BORDER)
    return c.finish()



def scenery(c, seed=0, warm=True, dark=False):
    """Original backdrop: layered ridges and mist, no mascots or faces.

    Desaturated navy/teal layers with a soft dawn glow and a fine diamond
    constellation -- calm behind panels, legible at any stretch.
    """
    if dark:
        c.gradient((16, 28, 48), (23, 72, 76))
    else:
        c.gradient((196, 216, 234), (238, 244, 242))
    # Soft glow, upper right: concentric translucent discs, no hard sun.
    gx, gy = c.w * (0.84 - 0.05 * (seed % 3)), c.h * 0.18
    glow = [(120, (44, 76, 88)), (84, (62, 96, 102)), (50, (88, 122, 122))] if dark else \
           [(120, (214, 228, 238)), (84, (226, 236, 240)), (50, (240, 242, 236))]
    for r, col in glow:
        c.ellipse([gx - r, gy - r * .62, gx + r, gy + r * .62], col)
    # Fine diamond constellation, sparse and small.
    for i in range(14):
        x = (i * 173 + seed * 97) % max(c.w - 30, 1) + 15
        y = 18 + (i * 53 + seed * 29) % max(int(c.h * .34), 1)
        c.diamond(x, y, 2.6 if i % 3 else 3.6, GOLD if i % 4 == 0 else TEAL_LIT)
    # Layered ridges, back to front, increasingly deep teal/navy.
    layers = [(0.62, (148, 182, 196)), (0.74, (96, 146, 152)),
              (0.86, (52, 110, 112)), (0.96, (30, 76, 82))] if not dark else \
             [(0.62, (38, 74, 96)), (0.74, (30, 92, 96)),
              (0.86, (22, 78, 80)), (0.96, (14, 52, 60))]
    for i, (base, colour) in enumerate(layers):
        pts = [(0, c.h)]
        for x in range(0, c.w + 30, 30):
            pts.append((x, c.h * base + 13 * math.sin(x / 190.0 + seed * 1.7 + i * 2.1)
                        + 6 * math.sin(x / 67.0 + i)))
        pts.append((c.w, c.h))
        c.poly(pts, colour)
        # Mist line along each ridge crest.
        crest = [(x, c.h * base + 13 * math.sin(x / 190.0 + seed * 1.7 + i * 2.1)
                  + 6 * math.sin(x / 67.0 + i)) for x in range(0, c.w + 30, 30)]
        c.line(crest, (226, 238, 240) if not dark else (120, 170, 172), 1.1)
    # Distant pine silhouettes on the front ridge: thin trunks, soft crowns.
    for i in range(7):
        x = (i * 167 + seed * 71) % max(c.w - 30, 1) + 15
        y = c.h * (0.90 + 0.025 * (i % 3))
        hgt = 15 + (i % 3) * 5
        col = (18, 58, 62) if not dark else (10, 38, 46)
        c.line([(x, y), (x, y - hgt * .45)], col, 2)
        c.poly([(x - hgt * .30, y - hgt * .35), (x + hgt * .30, y - hgt * .35),
                (x, y - hgt)], col)



def epic_scenery(c, dark=True):
    """Epic but clean original backdrop: dawn over layered ridges.

    One focal sun, three ridge layers, mist bands and a sparse diamond
    constellation. No mascots, no clutter behind panels: the centre stays
    calm so login/select panels read on top.
    """
    if dark:
        c.gradient((10, 18, 38), (24, 64, 78))
    else:
        c.gradient((168, 198, 226), (238, 240, 228))
    # Sun: concentric glow discs, low centre-right, gold core.
    gx, gy = c.w * 0.68, c.h * 0.42
    scale = max(c.w, c.h) / 640.0
    outer = (24, 52, 74) if dark else (190, 212, 230)
    inner = (226, 178, 92) if dark else (246, 198, 110)
    for step in range(28, -1, -1):
        t = step / 28.0
        rr = (26 + 150 * t) * scale
        col = tuple(round(inner[i] + (outer[i] - inner[i]) * t ** 1.6) for i in range(3))
        c.ellipse([gx - rr, gy - rr, gx + rr, gy + rr], col)
    c.ellipse([gx - 22 * scale, gy - 22 * scale, gx + 22 * scale, gy + 22 * scale],
              (252, 224, 150) if dark else (255, 236, 180))
    # Diamond constellation, sparse, upper sky only.
    for i in range(18):
        x = (i * 173 + 41) % max(c.w - 30, 1) + 15
        y = 14 + (i * 47) % max(int(c.h * 0.30), 1)
        c.diamond(x, y, 2.4 if i % 3 else 3.4, GOLD if i % 4 == 0 else TEAL_LIT)
    # Ridge layers back to front, snow-lit crests on the far layer.
    layers = [(0.58, (52, 88, 112)), (0.72, (34, 76, 88)),
              (0.86, (22, 58, 70)), (0.97, (13, 40, 52))] if dark else \
             [(0.58, (132, 168, 192)), (0.72, (92, 140, 150)),
              (0.86, (58, 112, 116)), (0.97, (36, 84, 88))]
    for i, (base, colour) in enumerate(layers):
        pts = [(0, c.h)]
        for x in range(0, c.w + 30, 30):
            pts.append((x, c.h * base + 22 * abs(math.sin(x / 230.0 + i * 2.3)) - 12
                        + 6 * math.sin(x / 61.0 + i * 1.7)))
        pts.append((c.w, c.h))
        c.poly(pts, colour)
        crest = [(x, c.h * base + 22 * abs(math.sin(x / 230.0 + i * 2.3)) - 12
                  + 6 * math.sin(x / 61.0 + i * 1.7)) for x in range(0, c.w + 30, 30)]
        c.line(crest, (240, 220, 170) if i == 0 else (170, 205, 205), 1.2 if i == 0 else 1)
        # Mist band under each crest.
        mist = (30, 62, 80) if dark else (214, 228, 232)
        c.line([(x, y + 7) for x, y in crest], mist, 3)
    # Vignette edges, subtle.
    edge = (8, 14, 30) if dark else (120, 150, 176)
    c.rect([0, 0, c.w, 3], edge); c.rect([0, c.h - 3, c.w, c.h], edge)
    c.rect([0, 0, 3, c.h], edge); c.rect([c.w - 3, 0, c.w, c.h], edge)


def backdrop(w, h, name):
    """Character select/create backdrop, 997x626, drawn at real size.

    The card grid (10,21; 5x3 cells of 157x195) and info panel (809,26;
    188x600) cover most of it, so the art stays quiet: gradient, ridges
    along the bottom edge, nothing that needs aligning under a panel.
    """
    c = Canvas(w, h, opaque=True)
    epic_scenery(c, dark=False)
    c.rect([0, 0, w, 3], GOLD)
    return c.finish()


def login_background(w, h):
    """Full-screen login backdrop (bgi_temp.bmp, stretched by the client)."""
    c = Canvas(w, h, opaque=True)
    epic_scenery(c, dark=True)
    c.diamond(w / 2, 52, 7, GOLD)
    c.text((w / 2, 92), "Friheim", 40, (255, 255, 255), anchor="mm")
    c.text((w / 2, 122), "M I D G A R D   P U R E", 11, (190, 216, 228), anchor="mm")
    c.text((w / 2, h - 24), "Free to play · No pay-to-win", 11, (214, 230, 238), anchor="mm")
    return c.finish()

def login_window(w, h, name):
    """Login / service / message window with fields where the client draws."""
    c = Canvas(w, h, opaque=True)
    c.rect([0, 0, w, h], (255, 255, 255))
    c.rect([0.5, 0.5, w - 0.5, h - 0.5], None, BORDER_DARK, 1.2, radius=6)
    c.gradient_rect([1, 1, w - 1, 22], NAVY_SOFT, NAVY_DEEP, radius=6)
    c.rect([1, 14, w - 1, 22], NAVY)
    title = {"win_login": "Friheim Login", "win_service": "Select Server",
             "win_msgbox": "Friheim", "win_selectmap": "Select Map"}.get(
                 next((k for k in ("win_login", "win_service", "win_msgbox", "win_selectmap")
                       if k in name.lower()), ""), "Friheim")
    c.diamond(14, 11, 5, GOLD)
    c.text((24, 11), title, 11, (255, 255, 255), anchor="lm")
    if "win_login" in name.lower():
        # Classic iRO layout: fields at (92,30)/(92,62), 100x16; save at right.
        for y, label in [(30, "ID"), (62, "Password")]:
            c.text((84, y + 8), label, 10, NAVY, anchor="rm")
            c.rect([92, y, 192, y + 16], (255, 255, 255), BORDER, 1.2, radius=4)
        c.text((198, 38), "Save ID", 9, NAVY_SOFT, anchor="lm")
    elif "win_service" in name.lower():
        for i in range(3):
            y = 32 + i * 20
            c.rect([14, y, w - 14, y + 17], (255, 255, 255) if i else (214, 240, 236),
                   TEAL if i == 0 else BORDER, 1.2, radius=4)
            if i == 0:
                c.text((22, y + 8), "Midgard Pure", 10, NAVY, anchor="lm")
                c.diamond(w - 26, y + 8, 5, GOLD)
    return c.finish()


def panel(w, h, name, state):
    c = Canvas(w, h, opaque=True)
    c.gradient_rect([0, 0, w, h], (255, 255, 255), PANEL, radius=min(6, h // 3))
    c.rect([0.5, 0.5, w - 0.5, h - 0.5], None, BORDER, 1.1, radius=min(6, h // 3))
    # No header band: these backgrounds sit below the client's own title
    # bar, so a baked navy strip lands on the first content row.
    if "collection" in name.lower() or "gradeitem" in name.lower():
        grade = int(re.search(r"(\d)", name).group(1)) if re.search(r"\d", name) else 1
        colours = [GREY, GREEN, (84, 158, 219), (150, 110, 210), GOLD]
        c.rect([6, 6, w - 6, h - 6], (255, 255, 255), colours[min(grade, 5) - 1], 2, radius=6)
        c.diamond(w / 2, h / 2, min(w, h) * .16, colours[min(grade, 5) - 1], NAVY_SOFT)
    elif "clan_illust" in name.lower():
        seed = int(re.search(r"(\d+)", name).group(1))
        inner = Canvas(w, h, opaque=True)
        scenery(inner, seed=seed)
        c.img.paste(inner.finish().resize((w * c.ss, h * c.ss), Image.NEAREST), (0, 0))
        c.d = ImageDraw.Draw(c.img)
        c.rect([0.5, 0.5, w - 0.5, h - 0.5], None, BORDER, 1.4, radius=6)
    elif "equipwin" in name.lower() or "basewin" in name.lower():
        # Clean Oxygen panel: the client draws every label/value itself, so
        # the background stays quiet -- one soft separator, no baked rows.
        c.line([(8, h - 18), (w - 8, h - 18)], BORDER, 1)
    elif "grade_enchant" in name.lower():
        glyph(c, "gradewheel", w / 2, 92, 44, GOLD)
        for i in range(4):
            x = w / 2 - 132 + i * 70
            c.rect([x, 168, x + 56, 224], (255, 255, 255), GOLD if i == 1 else BORDER, 1.6, radius=7)
            c.diamond(x + 28, 196, 13, [GREY, GREEN, (84, 158, 219), GOLD][i], NAVY_SOFT)
        c.text((w / 2, 252), "Grade Enchant", 14, NAVY, anchor="mm")
        c.text((w / 2, 276), "Materials are consumed on attempt", 10, GREY_DARK, anchor="mm")
    elif "search" in name.lower() or "combo" in name.lower() or "bg_down" in name.lower():
        c.rect([2, 2, w - 2, h - 2], (255, 255, 255), BORDER, 1.2, radius=min(6, h // 2))
        if "search" in name.lower():
            glyph(c, "search", 11, h / 2, 6, GREY_DARK)
    elif "menu" in name.lower():
        # Wells under the client's menu buttons: 32x34 at (9,10), step 42x43
        # (basic_info.rs MENU_BUTTONS/MENU_STEP, bg drawn 9px above buttons).
        for row in range(5):
            for col in range(5):
                x, y = 9 + col * 42, 10 + row * 43
                if x + 32 < w and y + 34 < h:
                    c.gradient_rect([x - 2, y - 2, x + 34, y + 36],
                                    (255, 255, 255), (238, 243, 249),
                                    radius=6, outline=BORDER, width=1)
    return c.finish()


def refining(w, h, name):
    """Forge animation frames: anvil, hammer arc and sparks by frame number."""
    c = Canvas(w, h, opaque=True)
    c.rect([0, 0, w, h], (248, 250, 252))
    c.rect([0.5, 0.5, w - 0.5, h - 0.5], None, BORDER, 1.4, radius=9)
    c.gradient_rect([1, 1, w - 1, 22], NAVY_SOFT, NAVY_DEEP, radius=6)
    c.rect([1, 14, w - 1, 22], NAVY)
    c.text((14, 11), "Refine", 11, (255, 255, 255), anchor="lm")
    frame = int(re.search(r"(\d+)$", name.rsplit(".", 1)[0]).group(1)) if re.search(r"\d+$", name.rsplit(".", 1)[0]) else 0
    phase = frame / 19.0
    cx, cy = w / 2, h * 0.62
    # Anvil and glowing workpiece.
    c.poly([(cx - 52, cy), (cx + 52, cy), (cx + 30, cy + 22), (cx + 16, cy + 22),
            (cx + 16, cy + 52), (cx - 16, cy + 52), (cx - 16, cy + 22), (cx - 30, cy + 22)],
           NAVY_SOFT, NAVY, 1.5)
    glow = GOLD_LIT if "success" in name else RED if "fail" in name else (232, 138, 60)
    c.rect([cx - 26, cy - 12, cx + 26, cy - 2], glow, GOLD, 1.2, radius=4)
    # Hammer swings with the frame; sparks grow with progress.
    angle = -50 + 55 * abs(math.sin(phase * math.pi * 3))
    hx, hy = cx + 62 * math.sin(math.radians(angle)), cy - 58 * math.cos(math.radians(angle)) - 18
    c.line([(cx + 34, cy - 64), (hx, hy)], (120, 84, 52), 7)
    c.rect([hx - 20, hy - 11, hx + 20, hy + 11], GREY_DARK, NAVY, 1.4, radius=4)
    sparks = int(4 + phase * 22)
    for i in range(sparks):
        a = (i * 137.5 + frame * 23) % 360
        dist = 18 + (i * 29 + frame * 7) % 54
        x, y = cx + dist * math.cos(math.radians(a)), cy - 8 + dist * 0.55 * math.sin(math.radians(a))
        c.diamond(x, y, 2.6, glow)
    if "success" in name:
        c.text((cx, h - 26), "Success!", 15, GREEN, anchor="mm")
    elif "fail" in name and frame > 12:
        c.text((cx, h - 26), "Failed", 15, RED, anchor="mm")
    elif "wait" in name or "ready" in name:
        c.text((cx, h - 26), "Ready", 13, NAVY_SOFT, anchor="mm")
    # Item slot row at the bottom.
    for i in range(3):
        x = cx - 66 + i * 46
        c.rect([x, h - 58, x + 38, h - 20], (255, 255, 255), GOLD if i == 1 else BORDER, 1.4, radius=5)
    return c.finish()



def hairstyle(w, h, name):
    """Original hair silhouettes by variant number; no copied sprite art.

    Neutral head shape with no facial features -- the hair is the subject.
    """
    c = Canvas(w, h)
    num = int(re.search(r"(\d+)$", name.rsplit(".", 1)[0]).group(1)) if re.search(r"\d+$", name.rsplit(".", 1)[0]) else 1
    colours = [(74, 56, 44), (146, 104, 66), (206, 172, 104), (62, 66, 78), (168, 84, 72),
               (96, 134, 184), (110, 178, 162), (204, 158, 176)]
    colour = colours[(num - 1) % len(colours)]
    cx, cy, r = w / 2, h * 0.46, min(w, h) * 0.34
    c.ellipse([cx - r * .68, cy - r * .5, cx + r * .68, cy + r * 1.02], (238, 226, 214), BORDER, 1)
    style = (num - 1) % 6
    if style == 0:      # cap
        c.arc([cx - r, cy - r * 1.12, cx + r, cy + r * .45], 180, 360, colour, r * .52)
    elif style == 1:    # spikes
        for i in range(5):
            x = cx - r + i * r / 2
            c.poly([(x, cy - r * .35), (x + r * .28, cy - r * 1.4), (x + r * .55, cy - r * .35)], colour)
    elif style == 2:    # long sides
        c.rect([cx - r, cy - r, cx - r * .58, cy + r * 1.45], colour, radius=5)
        c.rect([cx + r * .58, cy - r, cx + r, cy + r * 1.45], colour, radius=5)
        c.arc([cx - r, cy - r * 1.18, cx + r, cy + r * .35], 180, 360, colour, r * .48)
    elif style == 3:    # twin tails
        for dx in (-1.02, 1.02):
            c.ellipse([cx + dx * r - r * .4, cy - r * .5, cx + dx * r + r * .4, cy + r * 1.05], colour)
        c.arc([cx - r, cy - r * 1.12, cx + r, cy + r * .45], 180, 360, colour, r * .48)
    elif style == 4:    # bun
        c.ellipse([cx - r * .4, cy - r * 1.68, cx + r * .4, cy - r * .88], colour)
        c.arc([cx - r, cy - r * 1.12, cx + r, cy + r * .45], 180, 360, colour, r * .44)
    else:               # fringe
        c.rect([cx - r, cy - r * 1.02, cx + r, cy - r * .18], colour, radius=6)
        for i in range(4):
            x = cx - r + i * r / 2
            c.poly([(x, cy - r * .22), (x + r * .25, cy + r * .3), (x + r * .5, cy - r * .22)], colour)
    if "doram" in name.lower():
        for dx in (-.78, .78):
            c.poly([(cx + dx * r - r * .28, cy - r * .72), (cx + dx * r, cy - r * 1.5),
                    (cx + dx * r + r * .28, cy - r * .72)], colour, PINK_DARK, 1)
    return c.finish()

def swatch(w, h, name, state):
    c = Canvas(w, h)
    num = int(re.search(r"color(\d+)", name.lower()).group(1))
    colours = [(74, 56, 44), (146, 104, 66), (206, 172, 104), (62, 66, 78), (168, 84, 72),
               (96, 134, 184), (110, 178, 162), (204, 158, 176), (238, 240, 244)]
    fill = colours[(num - 1) % len(colours)]
    border = GOLD if state in ("on", "select") else TEAL_LIT if state == "over" else BORDER
    c.rect([1, 1, w - 1, h - 1], fill, border, 2 if state in ("on", "over") else 1.2,
           radius=min(6, min(w, h) // 3))
    return c.finish()


def navi_grid(w, h, name):
    """Navigation arrow tiles: chevrons rotated by the tile's turn index."""
    c = Canvas(w, h)
    turn = int(re.search(r"(\d+)(?:\.\w+)?$", name).group(1))
    angle = math.radians(turn * 45 - 90)
    cx, cy, r = w / 2, h / 2, min(w, h) * .36
    pts = []
    for dx, dy in [(0, -1), (.62, .55), (0, .18), (-.62, .55)]:
        pts.append((cx + r * (dx * math.cos(angle) - dy * math.sin(angle)),
                    cy + r * (dx * math.sin(angle) + dy * math.cos(angle))))
    c.poly(pts, TEAL, NAVY_SOFT, 1.2)
    return c.finish()


def generic(w, h, name, state, function):
    n = name.lower()
    if "scrollbar" in n or "scroll_btn" in n:
        c = Canvas(w, h)
        if "btn" in n:
            glyph(c, "up" if "up" in n else "down", w / 2, h / 2, min(w, h) * .32, NAVY_SOFT)
            c.rect([0.5, 0.5, w - 0.5, h - 0.5], None, BORDER, 1, radius=3)
        else:
            c.rect([1, 0, w - 1, h], TEAL if "mid" in n else NAVY_SOFT, radius=3)
        return c.finish()
    if "emblem" in n or "clan_emblem" in n:
        c = Canvas(w, h)
        seed = int(re.search(r"(\d+)", n).group(1)) if re.search(r"\d", n) else 0
        colours = [TEAL, GOLD, RED, NAVY_SOFT, GREEN, (150, 110, 210)]
        c.poly([(w / 2, 1), (w - 2, h * .28), (w - 2, h * .62), (w / 2, h - 1),
                (2, h * .62), (2, h * .28)], colours[seed % len(colours)], NAVY, 1.2)
        c.diamond(w / 2, h / 2, min(w, h) * .2, (255, 255, 255))
        return c.finish()
    if function in ("background", "panel/image") or w >= 120 or h >= 80:
        return panel(w, h, name, state)
    if function == "slot/card":
        return slot(w, h, name, state)
    if function == "tab":
        return tab(w, h, name, state)
    if function == "icon" or max(w, h) <= 32:
        c = Canvas(w, h)
        if state in ("on", "off") and ("checkbox" in n or "compare" in n or "lock" in n):
            c.rect([1, 1, w - 1, h - 1], (255, 255, 255), BORDER_DARK, 1.2, radius=3)
        glyph(c, name, w / 2, h / 2, min(w, h) * .38,
              GREY_DARK if state in ("off", "disable") else NAVY_SOFT)
        return c.finish()
    return button(w, h, name, state)


# Login-screen extras beyond the 506 (Allan: new login background).
EXTRAS = [
    ("bgi_temp.bmp", 640, 480, "login-bg"),
    ("login_interface/win_login.bmp", 280, 120, "login-window"),
    ("login_interface/win_service.bmp", 280, 120, "login-window"),
    ("win_msgbox.bmp", 280, 120, "login-window"),
    ("login_interface/btn_connect.bmp", 42, 20, "button"),
    ("login_interface/btn_connect_a.bmp", 42, 20, "button"),
    ("login_interface/btn_connect_b.bmp", 42, 20, "button"),
    ("login_interface/btn_exit.bmp", 42, 20, "button"),
    ("login_interface/btn_exit_a.bmp", 42, 20, "button"),
    ("login_interface/btn_exit_b.bmp", 42, 20, "button"),
    ("login_interface/btn_cancel.bmp", 42, 20, "button"),
    ("login_interface/btn_back.bmp", 42, 20, "button"),
    ("login_interface/btn_ok.bmp", 42, 20, "button"),
    ("login_interface/btn_make.bmp", 42, 20, "button"),
    ("login_interface/chk_saveoff.bmp", 34, 10, "check"),
    ("login_interface/chk_saveon.bmp", 34, 10, "check"),
    # Window backgrounds/cells the 506 inventory missed (Allan screenshot
    # 2026-12-25): basic-info bg (client draws all text), inventory cell,
    # and our fallback item icon.
    ("basic_interface/basewin_bg2.bmp", 220, 135, "panel"),
    ("basic_interface/itemwin_mid.bmp", 32, 32, "cell"),
    ("basic_interface/friheim_item_fallback.bmp", 24, 24, "fallback"),
]



def char_card(w, h, name, state):
    """Character card, 161x197 in a 157x195 cell (client char_select.rs).

    Anchors are absolute, not proportional: visible card (5,5,147x183),
    character feet (80,137), name strip y 159..187, job icon (118,14).
    The pedestal is centred exactly under the feet.
    """
    c = Canvas(w, h)
    fill, border, ink = STATE_STYLE[state]
    if "lock" in name:
        fill, border = (238, 241, 245), GREY
    c.shadow([5, 5, 152, 188], 6)
    c.gradient_rect([5, 5, 152, 188], tuple(min(255, v + 6) for v in fill),
                    tuple(max(0, v - 10) for v in fill), radius=6, outline=border, width=1.2)
    # Pedestal shadow centred on the feet anchor (80,137).
    c.ellipse([80 - 44, 137 - 9, 80 + 44, 137 + 9], (222, 233, 231), (196, 216, 212), 1)
    c.line([(5, 159), (152, 159)], BORDER, 1)
    if "slot2" in name:  # empty slot: create, centred on the card
        cx, cy = 78, 92
        c.line([(cx - 13, cy), (cx + 13, cy)], TEAL, 4)
        c.line([(cx, cy - 13), (cx, cy + 13)], TEAL, 4)
        c.text((cx, cy + 26), "Create", 11, NAVY_SOFT, anchor="mm")
    if "lock" in name:
        glyph(c, "lock", 78, 92, 22, GREY_DARK)
    m = re.search(r"select(\d)", name)
    if m:  # animated selection: corner brackets, one lit per frame pair
        frame = int(m.group(1))
        corners = [((3, 3), (1, 1)), ((154, 3), (-1, 1)),
                   ((154, 190), (-1, -1)), ((3, 190), (1, -1))]
        for i, ((x, y), (sx, sy)) in enumerate(corners):
            col = GOLD if (i + frame) % 2 == 0 else TEAL
            c.line([(x, y), (x + sx * 26, y)], col, 3)
            c.line([(x, y), (x, y + sy * 26)], col, 3)
    return c.finish()


def char_info(w, h):
    """Info panel, 173x575 at window (809,26) (client char_select.rs).

    Value boxes are info-local (59, 90 + row*17), 107x15 -- drawn exactly
    there so client text lands inside them. Buttons sit at (21,296) and
    (21,325), Game Start at (7,381) 165x110, page arrows at y 532.
    """
    c = Canvas(w, h)
    c.gradient_rect([0.5, 0.5, w - 0.5, h - 0.5], (255, 255, 255), PANEL,
                    radius=6, outline=BORDER, width=1.2)
    c.gradient_rect([1, 1, w - 1, 46], NAVY_SOFT, NAVY_DEEP, radius=6)
    c.rect([1, 36, w - 1, 46], NAVY)
    c.diamond(16, 23, 5, GOLD)
    c.text((28, 15), "Character", 13, (255, 255, 255))
    c.text((28, 31), "Information", 10, (170, 196, 222))
    labels = ["Map", "Job", "Base Lv", "Exp", "HP", "SP",
              "STR", "AGI", "VIT", "INT", "DEX", "LUK"]
    for i, label in enumerate(labels):
        y = 90 + i * 17
        c.text((12, y + 2), label, 10, GREY_DARK)
        c.rect([59, y, 166, y + 15], (248, 250, 252), (214, 224, 236), 1, radius=3)
    # Quiet separators above the button block and the page bar.
    c.line([(12, 286), (w - 12, 286)], BORDER, 1)
    c.line([(12, 522), (w - 12, 522)], BORDER, 1)
    # Page bar band: the client draws the page line in white at y 538
    # info-local, arrows at y 532 -- they need a dark ground to read on.
    c.gradient_rect([1, 528, w - 1, h - 1], NAVY_SOFT, NAVY_DEEP, radius=6)
    c.rect([1, 528, w - 1, 534], NAVY_SOFT)
    return c.finish()


def game_start(w, h, state):
    """Game Start, 165x110 at info-local (7,381).

    The client draws the label itself, centred, top 57px down the button
    (START_LABEL_TOP in char_select.rs) -- so no baked text, and the small
    diamond mark sits centred at y 30, clear of the label zone. The old
    mascot blob overlapped both the panel edge and the label.
    """
    c = Canvas(w, h)
    fill = {"off": (226, 231, 237), "on": GOLD, "over": GOLD_LIT,
            "press": (196, 148, 28), "normal": GOLD}[state]
    edge = GREY if state == "off" else (166, 124, 22)
    dy = 2 if state == "press" else 0
    if state != "press":
        c.shadow([2, 2, w - 2, h - 2], 10)
    c.gradient_rect([2, 2 + dy, w - 2, h - 2],
                    tuple(min(255, v + 22) for v in fill),
                    tuple(max(0, v - 26) for v in fill),
                    radius=10, outline=edge, width=1.4)
    c.diamond(w / 2, 30 + dy, 9, NAVY if state != "off" else GREY_DARK)
    c.diamond(w / 2, 30 + dy, 4, (255, 255, 255) if state != "off" else GREY)
    return c.finish()


def race_panel(w, h, name):
    """Race panel, 364x166 (client char_make.rs).

    Anchors panel-local: title chip text (45,22), description (110,22)
    230 wide, figure feet (60,136) -- pedestal centred exactly there.
    """
    c = Canvas(w, h)
    on = name.endswith("_on.bmp")
    c.shadow([0.5, 0.5, w - 0.5, h - 0.5], 6)
    c.gradient_rect([0.5, 0.5, w - 0.5, h - 0.5], (255, 255, 255), PANEL,
                    radius=6, outline=TEAL if on else BORDER, width=1.6 if on else 1.1)
    c.gradient_rect([21, 14, 96, 38], NAVY_SOFT, NAVY_DEEP, radius=4)
    c.ellipse([60 - 40, 136 - 8, 60 + 40, 136 + 8], (222, 233, 231), (196, 216, 212), 1)
    if on:
        glyph(c, "checkbox_on", w - 20, 24, 9, TEAL)
    return c.finish()


def make_background(w, h):
    """Creation window, 794x422 (client char_make.rs), zones at real anchors.

    Model feet (500,228) on its stage, name field (435,268) 130x20,
    gender buttons (437/500,59), turn buttons (426/551,179), hair grid
    (606,59), colours (619,306), Back/Make (25/616,379) 152x27.
    """
    c = Canvas(w, h, opaque=True)
    c.rect([0, 0, w, h], PANEL)
    c.rect([0.5, 0.5, w - 0.5, h - 0.5], None, BORDER_DARK, 1.2, radius=6)
    c.gradient_rect([1, 1, w - 1, 34], NAVY_SOFT, NAVY_DEEP, radius=6)
    c.rect([1, 24, w - 1, 34], NAVY)
    c.diamond(20, 17, 5, GOLD)
    # Model stage: soft panel + pedestal centred on the feet (500,228).
    c.rect([410, 44, 590, 258], (255, 255, 255), BORDER, 1.1, radius=6)
    c.ellipse([500 - 52, 228 - 11, 500 + 52, 228 + 11], (222, 233, 231), (196, 216, 212), 1)
    c.diamond(500, 66, 5, GOLD)
    # Name field box exactly where the client types.
    c.rect([435, 268, 565, 288], (255, 255, 255), BORDER_DARK, 1.2, radius=4)
    # Hair and colour sections.
    c.rect([600, 44, 778, 284], (255, 255, 255), BORDER, 1.1, radius=6)
    c.rect([606, 300, 778, 362], (255, 255, 255), BORDER, 1.1, radius=6)
    c.line([(16, 368), (w - 16, 368)], BORDER, 1)
    return c.finish()



def status_background(w, h, expanded):
    """Status window background with baked labels (client status.rs).

    The labels are the background's own -- the client draws only values.
    Anchors are window-local; the background sits under the 17px title bar,
    so subtract 17: stat rows text-top 23+16r, derived 22+16r, trait bar
    at 121, trait rows 144+16r. Values: stats x36, derived right x189,
    right column right x275, costs right x101.
    """
    c = Canvas(w, h, opaque=True)
    c.gradient_rect([0, 0, w, h], (255, 255, 255), PANEL, radius=4)
    c.rect([0.5, 0.5, w - 0.5, h - 0.5], None, BORDER, 1.1, radius=4)
    label = lambda x, y, s, size=10: c.text((x, y), s, size, NAVY_SOFT)
    # Row separators, quiet.
    for r in range(6):
        y = 6 + r * 16
        if r:
            c.line([(6, y - 2), (w - 6, y - 2)], (226, 233, 242), 1)
    for r, s in enumerate(["STR", "AGI", "VIT", "INT", "DEX", "LUK"]):
        label(6, 6 + r * 16, s)
    for r, s in enumerate(["Atk", "Matk", "Hit", "Critical", "Status Point", "Guild"]):
        label(108, 5 + r * 16, s)
    for r, s in enumerate(["Def", "Mdef", "Flee", "ASPD"]):
        label(194, 5 + r * 16, s)
    if expanded:
        for r in range(6):
            y = 127 + r * 16
            if r:
                c.line([(6, y - 2), (w - 6, y - 2)], (226, 233, 242), 1)
        for r, s in enumerate(["POW", "STA", "WIS", "SPL", "CON", "CRT"]):
            label(6, 127 + r * 16, s)
        for r, s in enumerate(["P.ATK", "S.MATK", "H.PLUS", "C.RATE", "Trait Point"]):
            label(108, 126 + r * 16, s)
        for r, s in enumerate(["RES", "MRES"]):
            label(194, 126 + r * 16, s)
    return c.finish()


def inventory_cell(w, h):
    """Inventory cell (itemwin_mid, 32x32): a quiet rounded well."""
    c = Canvas(w, h)
    c.gradient_rect([1, 1, w - 1, h - 1], (255, 255, 255), (240, 244, 249),
                    radius=5, outline=BORDER, width=1)
    return c.finish()


def item_fallback(w, h):
    """Own fallback icon for items whose icon the data lacks (24x24)."""
    c = Canvas(w, h)
    c.gradient_rect([1, 1, w - 1, h - 1], (253, 246, 224), (246, 231, 196),
                    radius=5, outline=GOLD, width=1.2)
    c.diamond(w / 2, h / 2, 6, TEAL, NAVY_SOFT)
    c.text((w / 2, h / 2), "?", 11, (255, 255, 255), anchor="mm")
    return c.finish()


def render(row):
    path, w, h = row["path"], int(row["width"]), int(row["height"])
    name = path.replace("\\", "/").rsplit("/", 1)[-1]
    folder = path.replace("\\", "/").split("/")[-2] if "/" in path.replace("\\", "/") else ""
    state = state_of(name)
    n = name.lower()
    if n in ("bg_back1.tga", "bg_back2.tga"):
        return backdrop(w, h, n)
    if folder == "select_character_ver3":
        if n.startswith("img_slot"):
            return char_card(w, h, n, state)
        if n == "img_info.bmp":
            return char_info(w, h)
        if n.startswith("bt_gamestart"):
            return game_start(w, h, state)
    if folder == "make_character_ver2" and n == "bg_makebg.bmp":
        return make_background(w, h)
    if folder == "make_character_ver2" and n.startswith(("img_human", "img_doram")):
        return race_panel(w, h, n)
    if n in ("w_statwin_bg.bmp", "w_ex_statwin_bg.bmp"):
        return status_background(w, h, n.startswith("w_ex"))
    if folder == "refining_renewal" and n.startswith("bg_"):
        return refining(w, h, n)
    if "hairstyle" in n and n.startswith("img_"):
        return hairstyle(w, h, n)
    if n.startswith("color") and folder == "make_character_ver2":
        return swatch(w, h, n, state)
    if n.startswith("navi_grid") or n.startswith("location"):
        return navi_grid(w, h, n)
    if n.startswith("tap_"):
        return tab(w, h, n, state)
    if "slot" in n:
        return slot(w, h, n, state)
    if n.startswith(("bt_", "btn_")) or row["function"] == "button":
        return button(w, h, n, state)
    return generic(w, h, n, state, row["function"])


def skin_relpath(client_path):
    """data\\texture\\<UI>\\basic_interface\\x.bmp -> basic_interface/x.bmp"""
    parts = client_path.replace("\\", "/").split("/")
    idx = parts.index(UI) if UI in parts else 2
    return os.path.join(*parts[idx + 1:])


def generate():
    inventory = {r["path"]: r for r in csv.DictReader(open(os.path.join(HERE, "inventory.csv"), encoding="utf-8"))}
    dims = list(csv.DictReader(open(os.path.join(HERE, "dimensions.csv"), encoding="utf-8")))
    count = 0
    for row in dims:
        inv = inventory.get(row["path"], {"function": "image"})
        img = render({**row, "function": inv["function"]})
        dest = os.path.join(SKIN, skin_relpath(row["path"]))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        img.save(dest)
        count += 1
    for rel, w, h, kind in EXTRAS:
        name = rel.rsplit("/", 1)[-1]
        if kind == "login-bg":
            img = login_background(w, h)
        elif kind == "login-window":
            img = login_window(w, h, name)
        elif kind == "cell":
            img = inventory_cell(w, h)
        elif kind == "fallback":
            img = item_fallback(w, h)
        elif kind == "panel":
            img = panel(w, h, name, state_of(name))
        elif kind == "check":
            img = generic(w, h, "checkbox_on" if "on" in name else "checkbox_off",
                          "on" if "on" in name else "off", "icon")
        else:
            img = button(w, h, name, state_of(name))
        dest = os.path.join(SKIN, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        img.save(dest)
        count += 1
    print(f"generated {count} UI images into {SKIN}")
    return count


def load(rel):
    img = Image.open(os.path.join(SKIN, rel)).convert("RGB")
    # Magenta key -> transparent for compositing.
    rgba = img.convert("RGBA")
    px = rgba.load()
    for y in range(rgba.height):
        for x in range(rgba.width):
            if px[x, y][:3] == MAGENTA:
                px[x, y] = (0, 0, 0, 0)
    return rgba



def _paste(img, rel, xy, size=None):
    piece = load(rel)
    if size:
        piece = piece.resize(size, Image.LANCZOS)
    img.alpha_composite(piece, xy)


def select_screen():
    """Character select composed at real size, 997x626 (char_select.rs).

    Grid (10,21) cells 157x195, info (809,26), values (868,116) rows of
    17, buttons info-local (21,296)/(21,325), Game Start (816,407) with
    the client-drawn label simulated at top+57, arrows info-local y 532,
    close (945,5). Placeholder figures mark the feet anchor (80,137).
    """
    img = load("select_character_ver3/bg_back1.tga").convert("RGBA")
    d = ImageDraw.Draw(img)
    for slot in range(15):
        x, y = 10 + (slot % 5) * 157, 21 + (slot // 5) * 195
        rel = ("select_character_ver3/img_slot_select0.bmp" if slot == 0 else
               "select_character_ver3/img_slot_normal.bmp" if slot < 3 else
               "select_character_ver3/img_slot2_normal.bmp" if slot < 9 else
               "select_character_ver3/img_slot_lock.bmp")
        _paste(img, rel, (x, y))
        if slot < 3:  # placeholder figure standing on the feet anchor
            fx, fy = x + 80, y + 137
            d.ellipse([fx - 13, fy - 74, fx + 13, fy - 48], fill=(238, 226, 214), outline=BORDER_DARK)
            d.rounded_rectangle([fx - 17, fy - 48, fx + 17, fy - 2], radius=8, fill=TEAL)
            d.text((x + 78, y + 173), f"Hero {slot + 1}", font=font(12), fill=NAVY, anchor="mm")
    _paste(img, "select_character_ver3/img_info.bmp", (809, 26))
    values = ["Prontera", "Novice", "42", "1,234", "890", "120",
              "10", "10", "10", "10", "10", "10"]
    for i, v in enumerate(values):
        d.text((872, 116 + i * 17 + 1), v, font=font(11), fill=(0, 0, 0))
    for j, label in enumerate(["Delete Character", "Notice"]):
        _paste(img, "select_character_ver3/bt_info_normal.bmp", (830, 322 + j * 29))
        d.text((895, 334 + j * 29), label, font=font(11), fill=INK, anchor="mm")
    _paste(img, "select_character_ver3/bt_gamestart_on.bmp", (816, 407))
    d.text((816 + 82, 407 + 57 + 8), "Game Start", font=font(16), fill=(255, 255, 255), anchor="mm")
    d.text((896, 538 + 6), "Character List", font=font(12), fill=(87, 102, 145), anchor="mm")
    d.text((896, 564 + 6), "1 / 1", font=font(12), fill=(255, 255, 255), anchor="mm")
    _paste(img, "select_character_ver3/bt_left_off.bmp", (830, 558))
    _paste(img, "select_character_ver3/bt_right_off.bmp", (939, 558))
    _paste(img, "select_character_ver3/bt_close2_normal.bmp", (945, 5))
    return img


def make_screen():
    """Character creation composed at real size, 794x422 (char_make.rs)."""
    img = load("make_character_ver2/bg_makebg.bmp").convert("RGBA")
    d = ImageDraw.Draw(img)
    d.text((44, 17), "Create Character", font=font(13), fill=(255, 255, 255), anchor="lm")
    for i, (rel, title) in enumerate([("make_character_ver2/img_human_on.bmp", "Human"),
                                      ("make_character_ver2/img_doram_off.bmp", "Doram")]):
        y = 36 + i * 166
        _paste(img, rel, (21, y))
        d.text((66, y + 26), title, font=font(12), fill=(255, 255, 255), anchor="lm")
        d.text((131, y + 22), "Description text wraps here,", font=font(11), fill=(85, 85, 85))
        d.text((131, y + 37), "clear of the figure pedestal.", font=font(11), fill=(85, 85, 85))
        fx, fy = 21 + 60, y + 136  # race feet anchor
        d.ellipse([fx - 12, fy - 66, fx + 12, fy - 42], fill=(238, 226, 214), outline=BORDER_DARK)
        d.rounded_rectangle([fx - 16, fy - 42, fx + 16, fy - 2], radius=8,
                            fill=TEAL if i == 0 else NAVY_SOFT)
    _paste(img, "make_character_ver2/bt_male_on.bmp", (437, 59))
    _paste(img, "make_character_ver2/bt_female_off.bmp", (500, 59))
    fx, fy = 500, 228  # model feet anchor
    d.ellipse([fx - 15, fy - 88, fx + 15, fy - 58], fill=(238, 226, 214), outline=BORDER_DARK)
    d.rounded_rectangle([fx - 20, fy - 58, fx + 20, fy - 2], radius=9, fill=TEAL)
    _paste(img, "make_character_ver2/bt_leftturn_normal.bmp", (426, 179))
    _paste(img, "make_character_ver2/bt_rightturn_normal.bmp", (551, 179))
    d.text((440, 278), "HeroName", font=font(12), fill=(0, 0, 0), anchor="lm")
    d.text((609, 46), "Hairstyle", font=font(12), fill=INK, anchor="lm")
    for style in range(23):
        x, y = 606 + (style % 4) * 38, 59 + (style // 4) * 37
        _paste(img, f"make_character_ver2/bt_hairstyle_{'select' if style == 0 else 'normal'}.bmp", (x, y))
        _paste(img, f"make_character_ver2/img_hairstyle{style + 1:02d}.bmp", (x, y))
    d.text((609, 287), "Hair Color", font=font(12), fill=INK, anchor="lm")
    for col in range(9):
        _paste(img, f"make_character_ver2/color{col + 1:02d}_{'on' if col == 0 else 'off'}.bmp",
               (619 + (col % 5) * 27, 306 + (col // 5) * 24))
    for x, label in [(25, "Back"), (616, "Create")]:
        _paste(img, "make_character_ver2/bt_make_normal.bmp", (x, 379))
        d.text((x + 76, 392), label, font=font(12), fill=INK, anchor="mm")
    _paste(img, "make_character_ver2/bt_close_normal.bmp", (768, 9))
    return img


def preview():
    """Approval preview: login, real-size select/create, states, emotions."""
    W, H = 1400, 1240
    img = Image.new("RGBA", (W, H), (233, 239, 246, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 46], fill=NAVY_DEEP)
    d.text((20, 23), "Friheim UI skin — revised: modern Oxygen-inspired glass, navy/teal/gold (original art, UI only)",
           font=font(15), fill=(255, 255, 255), anchor="lm")
    _paste(img, "bgi_temp.bmp", (20, 62), (520, 390))
    _paste(img, "login_interface/win_login.bmp", (140, 252))
    _paste(img, "login_interface/btn_connect.bmp", (329, 348))
    _paste(img, "login_interface/btn_exit.bmp", (374, 348))
    d.text((20, 462), "Login", font=font(13), fill=NAVY)
    sel = select_screen().resize((830, 521), Image.LANCZOS)
    img.alpha_composite(sel, (556, 62))
    d.text((556, 592), "Character select — composed at real anchors (997x626, scaled here)",
           font=font(13), fill=NAVY)
    mk = make_screen().resize((720, 383), Image.LANCZOS)
    img.alpha_composite(mk, (20, 620))
    d.text((20, 1012), "Character creation — real anchors (794x422, scaled here)", font=font(13), fill=NAVY)
    # Buttons / states
    bx, by = 770, 620
    d.text((bx, by), "Buttons — normal / hover / press / disabled", font=font(13), fill=NAVY)
    for i, rel in enumerate(["basic_interface/btn_close.bmp", "basic_interface/btn_close_a.bmp",
                             "basic_interface/btn_close_b.bmp", "cashemotion/btn_buy_disable.bmp",
                             "itemreform/btn_reform_item.bmp", "itemreform/btn_reform_item_over.bmp",
                             "itemreform/btn_reform_item_press.bmp"]):
        _paste(img, rel, (bx + (i % 4) * 140, by + 28 + (i // 4) * 36),
               (128, 22) if "reform" in rel else None)
    # Emotions: minimal line faces, expressions differ
    ex, ey = 770, 730
    d.text((ex, ey), "Emotions (cashemotion tabs + line faces)", font=font(13), fill=NAVY)
    for i, tabname in enumerate(["basic", "bought", "unbought", "search"]):
        _paste(img, f"cashemotion/tap_{tabname}_{'press' if i == 0 else 'normal'}.bmp",
               (ex + i * 40, ey + 26))
    for row in range(3):
        for col in range(6):
            x, y = ex + 180 + col * 62, ey + 26 + row * 62
            d.rounded_rectangle([x, y, x + 52, y + 52], radius=7, fill=(255, 255, 255), outline=BORDER)
            cx, cy = x + 26, y + 26
            d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], outline=NAVY_SOFT, width=2)
            k = (row * 6 + col) % 6
            for dx in (-6, 6):
                if k == 3:
                    d.line([(cx + dx - 3, cy - 4), (cx + dx + 3, cy - 4)], fill=NAVY, width=2)
                else:
                    d.ellipse([cx + dx - 2, cy - 6, cx + dx + 2, cy - 1], fill=NAVY)
            if k in (0, 1):
                d.arc([cx - 7, cy - 2, cx + 7, cy + 10], 15, 165, fill=TEAL, width=2)
            elif k == 2:
                d.arc([cx - 7, cy + 2, cx + 7, cy + 14], 195, 345, fill=RED, width=2)
            elif k == 4:
                d.ellipse([cx - 4, cy + 3, cx + 4, cy + 11], outline=NAVY_SOFT, width=2)
            else:
                d.line([(cx - 6, cy + 7), (cx + 6, cy + 7)], fill=NAVY_SOFT, width=2)
    _paste(img, "refining_renewal/bg_refining_success_10.bmp", (20, 1040), (240, 180))
    _paste(img, "grade_enchant/bg_grade_enchant.bmp", (280, 1040), (260, 180))
    d.text((570, 1040), "Hair / colours", font=font(13), fill=NAVY)
    for i in range(12):
        _paste(img, f"make_character_ver2/img_hairstyle{i + 1:02d}.bmp",
               (570 + (i % 6) * 44, 1066 + (i // 6) * 46))
    for i in range(9):
        _paste(img, f"make_character_ver2/color{i + 1:02d}_on.bmp", (570 + i * 34, 1166))
    out = os.path.join(HERE, "preview-skin.png")
    img.convert("RGB").save(out)
    print("preview", out)
    # Real-size alignment proof, unscaled.
    proof = Image.new("RGBA", (1037, 626 + 422 + 90), (233, 239, 246, 255))
    pd = ImageDraw.Draw(proof)
    pd.text((20, 18), "Alignment proof at real size — select 997x626", font=font(15), fill=NAVY)
    proof.alpha_composite(select_screen(), (20, 44))
    pd.text((20, 44 + 626 + 14), "Creation 794x422 — pedestals under feet anchors, Game Start label zone clear",
            font=font(15), fill=NAVY)
    proof.alpha_composite(make_screen(), (20, 44 + 626 + 44))
    pout = os.path.join(HERE, "preview-alignment.png")
    proof.convert("RGB").save(pout)
    print("alignment", pout)
    # Before/after comparison.
    before_path = os.path.join(HERE, "preview-skin-before.png")
    if os.path.exists(before_path):
        before = Image.open(before_path).convert("RGB").resize((680, 478), Image.LANCZOS)
        after = img.convert("RGB").resize((680, 602), Image.LANCZOS)
        comp = Image.new("RGB", (1400, 680), (233, 239, 246))
        cd = ImageDraw.Draw(comp)
        cd.text((20, 16), "BEFORE — cartoon / retro", font=font(16), fill=RED)
        cd.text((720, 16), "AFTER — modern Oxygen-inspired glass", font=font(16), fill=TEAL)
        comp.paste(before, (10, 48))
        comp.paste(after, (710, 48))
        cout = os.path.join(HERE, "preview-compare.png")
        comp.save(cout)
        print("compare", cout)
    return out


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("skin", "all"):
        generate()
    if what in ("preview", "all"):
        preview()
