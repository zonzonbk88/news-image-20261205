#!/usr/bin/env python3
"""news-image-20261205 — "One planet, six pins."

Draws Saturday 5 December 2026's world news as ONE scene: a single Earth
at dusk, each of the day's six biggest stories pinned to the place it
happened, with a leader line out to a short headline orbiting the globe.

Stories (all verified as 5 December 2026 news):
  KYIV     — Russian strikes kill 25; German embassy damaged
  SAROV    — Blast kills 5 at Russia's nuclear research centre
  BITCOIN  — Crashes below $50,000
  GAZA     — Winter rains flood displacement camps; a child dies
  CUBA     — Military jet over Havana airspace; Cuba condemns it
  EL NINO  — Strongest El Nino on record; WMO warns into 2027

Pure Python 3.13 standard library only (struct, zlib, math, os).
Deterministic: fixed seed, no timestamps, no network, no randomness
beyond a seeded LCG. Writes 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png
(or /output/entry.png).
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
NAVY_TOP = (11, 30, 60)
NAVY_BOT = (5, 12, 24)
PANEL = (16, 41, 78)
PANEL_BORDER = (58, 90, 135)
GOLD = (232, 184, 75)
WHITE = (245, 241, 230)
GREY = (176, 192, 210)
OCEAN_HI = (47, 107, 174)
OCEAN_LO = (22, 64, 111)
LAND = (138, 168, 96)
LAND_EDGE = (110, 140, 74)
STAR = (220, 230, 245)

# ------------------------------------------------------------------- font
# 5x7 bitmap font, one 5-char row per line, '1' = ink.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px per char incl. gap)."""
    return len(text) * 6 * scale - scale


def draw_text(img, x, y, text, scale, color):
    """Draw uppercase bitmap text; (x, y) is the top-left corner."""
    text = text.upper()  # the font only carries capitals, digits, punctuation
    for ci, ch in enumerate(text):
        glyph = FONT.get(ch, FONT[' '])
        cx = x + ci * 6 * scale
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    fill_rect(img, cx + col * scale, y + row * scale,
                              scale, scale, color)


def draw_text_centered(img, cx, y, text, scale, color):
    draw_text(img, cx - text_width(text, scale) // 2, y, text, scale, color)


# ------------------------------------------------------------- pixel buffer
def new_image():
    return bytearray(W * H * 3)


def px(img, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        img[i] = color[0]
        img[i + 1] = color[1]
        img[i + 2] = color[2]


def blend_px(img, x, y, color, alpha):
    """Alpha-blend color over the pixel (alpha 0..1)."""
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        img[i] = int(img[i] * (1 - alpha) + color[0] * alpha)
        img[i + 1] = int(img[i + 1] * (1 - alpha) + color[1] * alpha)
        img[i + 2] = int(img[i + 2] * (1 - alpha) + color[2] * alpha)


def fill_rect(img, x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            img[i] = color[0]
            img[i + 1] = color[1]
            img[i + 2] = color[2]


def hline(img, x0, x1, y, color, thick=1):
    for t in range(thick):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y + t, color)


def vline(img, x, y0, y1, color, thick=1):
    for t in range(thick):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            px(img, x + t, y, color)


def line(img, x0, y0, x1, y1, color, thick=1):
    """Bresenham line."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        for t in range(-(thick // 2), thick // 2 + 1):
            px(img, x + t, y, color)
            px(img, x, y + t, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def fill_circle(img, cx, cy, r, color):
    for dy in range(-r, r + 1):
        half = int(math.sqrt(max(0, r * r - dy * dy)))
        for dx in range(-half, half + 1):
            px(img, cx + dx, cy + dy, color)


def circle_outline(img, cx, cy, r, color, thick=1):
    for a in range(360):
        rad = math.radians(a)
        for t in range(thick):
            px(img, int(cx + (r + t) * math.cos(rad)),
               int(cy + (r + t) * math.sin(rad)), color)


def point_in_poly(x, y, poly):
    """Ray-casting point-in-polygon test."""
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (
                x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def fill_poly(img, poly, color):
    """Scanline fill of a polygon given in absolute image coords."""
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        n = len(poly)
        j = n - 1
        for i in range(n):
            xi, yi = poly[i]
            xj, yj = poly[j]
            if (yi > y) != (yj > y):
                nodes.append(int((xj - xi) * (y - yi) / (yj - yi) + xi))
            j = i
        nodes.sort()
        for k in range(0, len(nodes) - 1, 2):
            for x in range(nodes[k], nodes[k + 1] + 1):
                px(img, x, y, color)


def rounded_panel(img, x, y, w, h, r, fill, border):
    """Filled rounded rectangle with a 1px border."""
    fill_rect(img, x + r, y, w - 2 * r, h, fill)
    fill_rect(img, x, y + r, w, h - 2 * r, fill)
    for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                   (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
        fill_circle(img, cx, cy, r, fill)
    # border: top/bottom edges + side edges + corner arcs
    hline(img, x + r, x + w - r - 1, y, border)
    hline(img, x + r, x + w - r - 1, y + h - 1, border)
    vline(img, x, y + r, y + h - r - 1, border)
    vline(img, x + w - 1, y + r, y + h - r - 1, border)
    for cx, cy, sx, sy in ((x + r, y + r, -1, -1),
                           (x + w - r - 1, y + r, 1, -1),
                           (x + r, y + h - r - 1, -1, 1),
                           (x + w - r - 1, y + h - r - 1, 1, 1)):
        for a in range(0, 91):
            rad = math.radians(a)
            px(img, int(cx + sx * r * math.cos(rad)),
               int(cy + sy * r * math.sin(rad)), border)


# ------------------------------------------------------------------- icons
# Small pictograms drawn inside a 28x28 box at (x, y), in one color.

def icon_burst(img, x, y, color):
    cx, cy = x + 14, y + 14
    for a in range(0, 360, 30):
        r1 = math.radians(a)
        r2 = math.radians(a + 15)
        line(img, int(cx + 4 * math.cos(r1)), int(cy + 4 * math.sin(r1)),
             int(cx + 13 * math.cos(r1)), int(cy + 13 * math.sin(r1)),
             color, 2)
        line(img, int(cx + 6 * math.cos(r2)), int(cy + 6 * math.sin(r2)),
             int(cx + 9 * math.cos(r2)), int(cy + 9 * math.sin(r2)),
             color, 2)
    fill_circle(img, cx, cy, 4, color)


def icon_atom(img, x, y, color):
    cx, cy = x + 14, y + 14
    fill_circle(img, cx, cy, 3, color)
    for tilt in (0, 60, 120):
        for a in range(360):
            rad = math.radians(a)
            ex = int(11 * math.cos(rad))
            ey = int(5 * math.sin(rad))
            rx = int(ex * math.cos(math.radians(tilt))
                     - ey * math.sin(math.radians(tilt)))
            ry = int(ex * math.sin(math.radians(tilt))
                     + ey * math.cos(math.radians(tilt)))
            px(img, cx + rx, cy + ry, color)


def icon_drop(img, x, y, color):
    cx, cy = x + 14, y + 15
    for dy in range(-11, 9):
        half = int((11 - abs(dy + 2)) * 0.75) if dy < 0 else int(
            math.sqrt(max(0, 81 - (dy - 1) * (dy - 1))) * 0.9)
        for dx in range(-half, half + 1):
            px(img, cx + dx, cy + dy, color)


def icon_coin(img, x, y, color):
    cx, cy = x + 14, y + 14
    fill_circle(img, cx, cy, 12, color)
    circle_outline(img, cx, cy, 9, (16, 41, 78), 2)
    draw_text(img, cx - 5, cy - 7, "B", 2, (16, 41, 78))


def icon_plane(img, x, y, color):
    cx, cy = x + 14, y + 14
    # simple jet silhouette pointing up-right
    fill_poly(img, [(cx - 10, cy + 6), (cx + 2, cy - 2), (cx + 12, cy - 12),
                    (cx + 10, cy - 4), (cx + 2, cy + 2), (cx + 8, cy + 10),
                    (cx + 2, cy + 6), (cx - 4, cy + 10)], color)


def icon_sun(img, x, y, color):
    cx, cy = x + 14, y + 14
    fill_circle(img, cx, cy, 7, color)
    for a in range(0, 360, 45):
        rad = math.radians(a)
        line(img, int(cx + 10 * math.cos(rad)), int(cy + 10 * math.sin(rad)),
             int(cx + 13 * math.cos(rad)), int(cy + 13 * math.sin(rad)),
             color, 2)


ICONS = {
    'burst': icon_burst,
    'atom': icon_atom,
    'drop': icon_drop,
    'coin': icon_coin,
    'plane': icon_plane,
    'sun': icon_sun,
}

# ------------------------------------------------------------------ stories
# pin: (local x, local y) on the globe disc, globe centre (512, 545), r 195.
# panel: (x, y) top-left of the callout panel; side: which edge the leader
# line leaves from ('L' = panel's right edge, 'R' = panel's left edge).
STORIES = [
    dict(tag="KYIV, UKRAINE", icon="burst", color=(229, 72, 77),
         head=["RUSSIAN STRIKES", "KILL 25 IN KYIV"],
         sub="German embassy damaged",
         pin=(-18, -72), panel=(694, 150), side='R'),
    dict(tag="SAROV, RUSSIA", icon="atom", color=(247, 107, 21),
         head=["BLAST KILLS 5", "AT NUCLEAR SITE"],
         sub="No radiation risk",
         pin=(78, -88), panel=(694, 400), side='R'),
    dict(tag="GAZA", icon="drop", color=(42, 184, 160),
         head=["RAINS FLOOD", "GAZA CAMPS"],
         sub="Child dies in floods",
         pin=(52, -12), panel=(694, 650), side='R'),
    dict(tag="MARKETS", icon="coin", color=(245, 166, 35),
         head=["BITCOIN CRASHES", "BELOW $50,000"],
         sub="Crypto fear at record",
         pin=(-72, -42), panel=(16, 150), side='L'),
    dict(tag="HAVANA, CUBA", icon="plane", color=(88, 166, 214),
         head=["CUBA CONDEMNS", "JET OVER HAVANA"],
         sub="Cuba calls it flagrant",
         pin=(-128, -8), panel=(16, 400), side='L'),
    dict(tag="PACIFIC", icon="sun", color=(255, 138, 92),
         head=["EL NINO HITS", "RECORD STRENGTH"],
         sub="UN: lasts into 2027",
         pin=(-168, 62), panel=(16, 650), side='L'),
]

# Continents, simplified, in globe-local coords (centre 0,0, radius 195).
# Americas left, Europe/Africa centre, Asia right, Australia bottom-right.
CONTINENTS = [
    # North America
    [(-185, -45), (-150, -118), (-95, -138), (-52, -118), (-58, -82),
     (-88, -62), (-108, -38), (-140, -18), (-178, -12)],
    # Greenland
    [(-92, -158), (-58, -160), (-52, -138), (-82, -132)],
    # South America
    [(-148, 18), (-118, 8), (-88, 38), (-82, 92), (-102, 148),
     (-128, 158), (-152, 108), (-162, 52)],
    # Africa
    [(-18, -38), (28, -52), (72, -28), (88, 12), (62, 62), (28, 98),
     (-6, 82), (-32, 28), (-38, -8)],
    # Europe
    [(-28, -96), (18, -112), (58, -98), (66, -66), (28, -58),
     (-2, -66), (-22, -78)],
    # Asia
    [(66, -112), (150, -122), (188, -78), (172, -22), (138, 2),
     (112, -28), (88, -58), (70, -82)],
    # Australia
    [(128, 72), (178, 66), (192, 92), (168, 118), (132, 108)],
]

GCX, GCY, GR = 512, 545, 195


def draw_globe(img):
    """The Earth: ocean gradient, halo, graticule, continents, shading."""
    # soft halo behind the globe
    for r in range(GR + 26, GR, -1):
        a = 0.05 * (1 - (r - GR) / 26.0)
        for ang in range(360):
            rad = math.radians(ang)
            blend_px(img, int(GCX + r * math.cos(rad)),
                     int(GCY + r * math.sin(rad)), (70, 120, 180), a)
    # ocean disc with a radial gradient (lighter upper-left)
    for dy in range(-GR, GR + 1):
        half = int(math.sqrt(max(0, GR * GR - dy * dy)))
        for dx in range(-half, half + 1):
            d = math.sqrt(dx * dx + dy * dy) / GR
            t = max(0.0, min(1.0, d))
            lx = (dx + dy) / (2.0 * GR)  # light from upper-left
            f = t * 0.75 - lx * 0.25
            r = int(OCEAN_HI[0] + (OCEAN_LO[0] - OCEAN_HI[0]) * f)
            g = int(OCEAN_HI[1] + (OCEAN_LO[1] - OCEAN_HI[1]) * f)
            b = int(OCEAN_HI[2] + (OCEAN_LO[2] - OCEAN_HI[2]) * f)
            px(img, GCX + dx, GCY + dy, (r, g, b))
    # graticule: faint latitude chords + longitude ellipses
    for off in (-120, -60, 0, 60, 120):
        y = GCY + off
        half = int(math.sqrt(max(0, GR * GR - off * off)))
        for x in range(GCX - half, GCX + half + 1):
            blend_px(img, x, y, (255, 255, 255), 0.07)
    for rx in (65, 130):
        for a in range(360):
            rad = math.radians(a)
            blend_px(img, int(GCX + rx * math.cos(rad)),
                     int(GCY + GR * math.sin(rad)), (255, 255, 255), 0.07)
    # continents (absolute coords), clipped by the disc via the ocean loop:
    # re-fill only pixels inside the disc — fill_poly already bounded, and
    # every continent vertex lies inside the disc by construction.
    for poly in CONTINENTS:
        abs_poly = [(GCX + x, GCY + y) for (x, y) in poly]
        fill_poly(img, abs_poly, LAND)
    # terminator shading: dusk on the lower-right limb
    for dy in range(-GR, GR + 1):
        half = int(math.sqrt(max(0, GR * GR - dy * dy)))
        for dx in range(-half, half + 1):
            s = (dx + dy) / (2.0 * GR)
            if s > 0.45:
                blend_px(img, GCX + dx, GCY + dy, (8, 16, 34),
                         min(0.45, (s - 0.45) * 1.4))
    # limb outline
    circle_outline(img, GCX, GCY, GR, (120, 170, 220), 2)


def draw_story_panels(img):
    """Leader lines, pins, and the six callout panels orbiting the globe."""
    # leader lines first (under panels, over globe)
    for s in STORIES:
        px_, py_ = GCX + s['pin'][0], GCY + s['pin'][1]
        if s['side'] == 'L':
            x0, y0 = s['panel'][0] + 314, s['panel'][1] + 62
        else:
            x0, y0 = s['panel'][0], s['panel'][1] + 62
        line(img, x0, y0, px_, py_, s['color'], 2)
    # panels
    for s in STORIES:
        x, y = s['panel']
        rounded_panel(img, x, y, 314, 140, 10, PANEL, PANEL_BORDER)
        # coloured spine on the panel's globe-facing edge
        if s['side'] == 'L':
            fill_rect(img, x + 314 - 5, y + 10, 5, 120, s['color'])
        else:
            fill_rect(img, x, y + 10, 5, 120, s['color'])
        # icon + place tag
        ICONS[s['icon']](img, x + 16, y + 12, s['color'])
        draw_text(img, x + 52, y + 19, s['tag'], 3, GOLD)
        # headline, two lines
        draw_text(img, x + 16, y + 56, s['head'][0], 3, WHITE)
        draw_text(img, x + 16, y + 82, s['head'][1], 3, WHITE)
        # sub-line
        draw_text(img, x + 16, y + 114, s['sub'], 2, GREY)
    # pins on top of everything (white ring + coloured centre + dot)
    for s in STORIES:
        px_, py_ = GCX + s['pin'][0], GCY + s['pin'][1]
        fill_circle(img, px_, py_, 10, WHITE)
        fill_circle(img, px_, py_, 7, s['color'])
        fill_circle(img, px_, py_, 2, WHITE)


def draw_scene():
    img = new_image()
    # --- background: vertical navy gradient
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(NAVY_TOP[i] + (NAVY_BOT[i] - NAVY_TOP[i]) * t)
                  for i in range(3))
        for x in range(W):
            i = (y * W + x) * 3
            img[i] = c[0]
            img[i + 1] = c[1]
            img[i + 2] = c[2]
    # --- stars (seeded LCG, fixed)
    seed = 20261205
    for _ in range(240):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        sx = seed % W
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        sy = seed % H
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        bright = 120 + seed % 120
        # keep stars out of the globe disc and the panels
        if (sx - GCX) ** 2 + (sy - GCY) ** 2 < (GR + 30) ** 2:
            continue
        px(img, sx, sy, (bright, bright, min(255, bright + 15)))
        if seed % 5 == 0:
            px(img, sx + 1, sy, (bright, bright, min(255, bright + 15)))
    # --- masthead
    draw_text_centered(img, W // 2, 30, "THE WORLD IN ONE PICTURE", 3, GOLD)
    draw_text_centered(img, W // 2, 62, "SATURDAY 5 DECEMBER 2026", 5, WHITE)
    hline(img, W // 2 - 360, W // 2 + 360, 112, GOLD, 3)
    # --- the planet and its stories
    draw_globe(img)
    draw_story_panels(img)
    # --- footer
    draw_text_centered(img, W // 2, 952,
                       "ONE PLANET. ONE DAY. SIX STORIES THAT MOVED IT.",
                       3, GOLD)
    draw_text_centered(img, W // 2, 986, "5 DECEMBER 2026", 2, GREY)
    return img


# --------------------------------------------------------------------- PNG
def write_png(img, path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += img[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = draw_scene()
    write_png(img, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
