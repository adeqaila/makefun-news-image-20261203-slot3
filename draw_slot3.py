#!/usr/bin/env python3
"""draw_slot3.py — renderer for News Image 3 Dec slot 3 v4 (front-page system).

Builds entry.png (1024x1024, deterministic) for make.fun news-image-20261203.
Layout system (v4, 29 stories, top-1 visual system in full): navy masthead,
black ticker, 6-number strip, THURSDAY IN UTC timeline strip, 3 lead cards,
5x2 scene grid, bottom tier (dot-matrix pin map + ALSO 16 briefs), DATE CHECK
+ EXCLUDED verification strips, footer. All scenes, wording and code are
written here. Kyiv toll is the city total: 4 at the Oasis mall + 1 elsewhere
in Kyiv (KMVA/Klitschko 12:14-12:29 3 Dec) — the deck says so.
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# --- palette ---
PAPER = (246, 241, 227)
INK = (26, 26, 26)
NAVY = (22, 36, 61)
NAVY2 = (32, 50, 84)
RED = (178, 34, 34)
RED2 = (205, 60, 48)
GREY = (112, 110, 102)
LGREY = (198, 194, 182)
CARD = (255, 255, 255)
GOLD = (212, 175, 55)
GOLD_D = (178, 138, 30)
SKY = (183, 212, 231)
SKY2 = (205, 226, 238)
SEA = (148, 184, 212)
GREEN = (74, 140, 74)
SAND = (226, 210, 170)
DARK = (18, 18, 20)

FDIR = "/usr/share/fonts/truetype"
SERIF = f"{FDIR}/liberation/LiberationSerif-Regular.ttf"
SERIFB = f"{FDIR}/liberation/LiberationSerif-Bold.ttf"
SERIFI = f"{FDIR}/liberation/LiberationSerif-Italic.ttf"
SERIFBI = f"{FDIR}/liberation/LiberationSerif-BoldItalic.ttf"
SANS = f"{FDIR}/liberation/LiberationSans-Regular.ttf"
SANSB = f"{FDIR}/liberation/LiberationSans-Bold.ttf"
SANSI = f"{FDIR}/liberation/LiberationSans-Italic.ttf"
DEJAB = f"{FDIR}/dejavu/DejaVuSans-Bold.ttf"
DEJA = f"{FDIR}/dejavu/DejaVuSans.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def tw(d, text, font):
    """Text width in px."""
    return d.textlength(text, font=font)


def wrap(d, text, font, max_w):
    """Greedy word wrap into lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = f"{cur} {word}".strip()
        if tw(d, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_font(d, text, path, start, max_w, minimum=7):
    """Largest font size <= start that fits max_w."""
    size = start
    while size > minimum:
        f = F(path, size)
        if tw(d, text, f) <= max_w:
            return f
        size -= 1
    return F(path, minimum)


def badge(d, cx, cy, num, r=13):
    """Navy number badge."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY, outline=CARD, width=2)
    f = F(SANSB, r + 2)
    t = str(num)
    d.text((cx - tw(d, t, f) / 2, cy - r + 2), t, font=f, fill=CARD)


def ribbon(d, x, y, text, h=18, font_size=10):
    """Red stat ribbon, right-anchored at x."""
    f = F(SANSB, font_size)
    w = tw(d, text, f) + 14
    d.rectangle([x - w, y, x, y + h], fill=RED)
    d.text((x - w + 7, y + 2), text, font=f, fill=CARD)
    return w


CHIP_FILL = {
    "CONFIRMED": (22, 90, 60),
    "OFFICIAL": (22, 90, 60),
    "REPORTED": (150, 110, 20),
    "TONIGHT": (90, 60, 140),
}


def chip(d, x, y, text, h=15, font_size=8):
    """Status chip, right-anchored at x."""
    f = F(SANSB, font_size)
    w = tw(d, text, f) + 12
    d.rounded_rectangle([x - w, y, x, y + h], radius=3,
                        fill=CHIP_FILL.get(text, (90, 90, 90)))
    d.text((x - w + 6, y + 2), text, font=f, fill=CARD)
    return w


# --- dot-matrix world map mask (60 cols x 30 rows; lon -180..180,
# lat 75..-60). Derived from public Natural Earth country outlines.
MASK = [
    ".........##..#.##....#####.................########..#......",
    "..#########.#.#...#..####........###.#.#####################",
    "...############.#.#..##........##.##########################",
    "...#...#######...#.............##.####################.#....",
    "........########.###.........#.#.####################...#...",
    ".........############.........#######################.......",
    ".........###########..........#####.##.##############.......",
    ".........#########..........##..####...#############........",
    "..........#######............#.##..###############.#........",
    "...........######...........######..##############..........",
    "............##..#...........##########.###########..........",
    "............##.............#############.########...........",
    ".............#....#........#########.###..##..##............",
    "...............#...........###########....#...#.............",
    ".................###........##########........#...#.........",
    ".................####.......##.#######...........#..........",
    ".................#####..........#####...........###.........",
    ".................#######........#####..........#....##......",
    ".................#######........#####................##.....",
    ".................#######........#####...............#.......",
    "..................#####.........####.#............####......",
    "..................#####.........####.#...........######.....",
    "..................####...........##..............#######....",
    "..................####...........##..............#######....",
    "..................##.................................##.....",
    "..................##........................................",
    "..................#.......................................#.",
    ".................##......................#..................",
    "..................#.........................................",
    "............................................................",
]


# --- rich-scene helpers ---
# Deterministic gradients / texture / layered shapes. Everything is seeded
# arithmetic, so re-renders are byte-identical. Scenes use depth layering:
# sky gradient -> distant layer -> mid layer -> foreground + shadow + speckle.

def _lerp(a, b, t):
    return (int(a[0] + (b[0] - a[0]) * t),
            int(a[1] + (b[1] - a[1]) * t),
            int(a[2] + (b[2] - a[2]) * t))


def vgrad(d, x, y, w, h, top, bot):
    """Vertical gradient: top colour -> bottom colour."""
    if h <= 1:
        d.rectangle([x, y, x + w, y + h], fill=top)
        return
    for i in range(h):
        c = _lerp(top, bot, i / (h - 1))
        d.line([(x, y + i), (x + w, y + i)], fill=c)


def hgrad(d, x, y, w, h, left, right):
    """Horizontal gradient: left colour -> right colour."""
    if w <= 1:
        d.rectangle([x, y, x + w, y + h], fill=left)
        return
    for i in range(w):
        c = _lerp(left, right, i / (w - 1))
        d.line([(x + i, y), (x + i, y + h)], fill=c)


def speckle(d, x, y, w, h, seed, cols, n):
    """Deterministic fine texture: n 1px dots inside the box."""
    rng = random.Random(seed)
    for _ in range(n):
        px = x + rng.randrange(w)
        py = y + rng.randrange(h)
        d.point((px, py), fill=cols[rng.randrange(len(cols))])


def puff(d, cx, cy, r, cols):
    """Layered smoke/cloud puff: cols run outer -> inner."""
    for k, c in enumerate(cols):
        rr = r * (1 - 0.20 * k)
        if rr <= 0:
            break
        d.ellipse([cx - rr, cy - rr * 0.72, cx + rr, cy + rr * 0.72], fill=c)


def disc_shade(d, cx, cy, r, cols):
    """Concentric shaded disc: cols run outer -> inner."""
    for k, c in enumerate(cols):
        rr = r * (1 - 0.28 * k)
        if rr <= 0:
            break
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=c)


def sparkle(d, cx, cy, r, col=(255, 255, 255)):
    """4-point star sparkle."""
    d.polygon([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
               (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
               (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
               (cx - r * 0.28, cy - r * 0.28)], fill=col)


def _scene_box(w, h, fn):
    """Render a scene into a temp RGB image exactly the box size, so any
    artwork outside the box is hard-clipped by PIL and can never escape
    the scene box (no offside). Scene fns draw with origin (0, 0)."""
    tmp = Image.new("RGB", (w, h), PAPER)
    td = ImageDraw.Draw(tmp)
    fn(td, 0, 0, w, h)
    return tmp


# ---------------------------------------------------------------- scenes
# Each scene draws a rich layered picture in box (x, y, w, h).
# All artwork is original here; no scene is copied from any other entry.

def scene_kyiv(d, x, y, w, h):
    # dusk sky: cold steel blue -> smoke amber at the horizon
    vgrad(d, x, y, w, h, (146, 166, 190), (226, 188, 146))
    # distant skyline, two layers of muted blocks (tops kept below the
    # badge bottom y+31 and the ribbon bottom y+25 where they overlap)
    for bx, bw, bh, c in [(0, 46, 23, (108, 122, 144)),
                           (44, 34, 34, (122, 134, 154)),
                           (int(w * 0.52), 52, 24, (112, 126, 146)),
                           (int(w * 0.78), 40, 27, (126, 138, 158))]:
        d.rectangle([x + bx, y + h - 34 - bh, x + bx + bw, y + h - 34], fill=c)
    # lit windows in the distant blocks (warm dots)
    for wx, wy in [(12, 40), (30, 36), (58, 34), (188, 40), (206, 36),
                   (280, 32), (298, 40)]:
        d.rectangle([x + wx, y + wy, x + wx + 3, y + wy + 4],
                    fill=(240, 200, 110))
    # mall block: facade gradient + roof band + parapet + rooftop units
    bx, by, bw, bh = x + 6, y + h - 34, w - 12, 30
    hgrad(d, bx, by, bw, bh, (236, 224, 194), (204, 184, 148))
    d.rectangle([bx, by, bx + bw, by + 5], fill=(118, 108, 92))
    d.rectangle([bx + 14, by - 4, bx + 30, by], fill=(96, 88, 76))
    d.rectangle([bx + bw - 40, by - 3, bx + bw - 26, by], fill=(96, 88, 76))
    d.line([bx + bw - 60, by - 8, bx + bw - 60, by], fill=(90, 82, 70),
           width=2)
    # sign band with letter-like dashes
    d.rectangle([bx, by + 5, bx + bw, by + 11], fill=(150, 52, 44))
    for sx in range(6):
        d.rectangle([bx + 12 + sx * 16, by + 7, bx + 20 + sx * 16, by + 9],
                    fill=(235, 220, 200))
    # shop windows: frames + glass (two lit warm, one shattered dark)
    for i in range(8):
        wx = bx + 10 + i * ((bw - 20) // 8)
        ww = (bw - 20) // 8 - 6
        d.rectangle([wx - 1, by + 13, wx + ww + 1, by + 27], fill=(90, 78, 62))
        if i in (1, 5):
            vgrad(d, wx, by + 14, ww, 12, (250, 200, 90), (220, 160, 60))
        else:
            vgrad(d, wx, by + 14, ww, 12, (70, 110, 150), (40, 70, 100))
        if i == 3:
            d.line([wx, by + 14, wx + ww, by + 26], fill=(30, 30, 30), width=1)
            d.line([wx + ww, by + 14, wx, by + 26], fill=(30, 30, 30), width=1)
    # entrance: glass doors + canopy
    ex = bx + bw // 2 - 16
    d.rectangle([ex - 2, by + 12, ex + 34, by + 30], fill=(70, 60, 50))
    d.rectangle([ex, by + 14, ex + 14, by + 30], fill=(120, 160, 190))
    d.rectangle([ex + 18, by + 14, ex + 32, by + 30], fill=(100, 140, 170))
    d.rectangle([ex - 6, by + 10, ex + 38, by + 13], fill=(90, 82, 70))
    # blast: layered glow + flame tongues + sparks + debris
    # (shrunk and moved down/left so it stays inside the box, clear of
    # the ribbon at x>=279 and >=3px from the top edge)
    fx, fy = x + w * 0.66, y + 28
    disc_shade(d, fx, fy, 20,
               [(250, 150, 50), (255, 190, 80), (255, 225, 140)])
    for tx, tw_, th in [(fx - 14, 10, 26), (fx, 12, 28), (fx + 14, 9, 22)]:
        d.polygon([(tx - tw_, fy + 8), (tx, fy + 8 - th), (tx + tw_, fy + 8)],
                  fill=(240, 120, 30))
        d.polygon([(tx - tw_ * 0.55, fy + 8), (tx, fy + 8 - th * 0.6),
                   (tx + tw_ * 0.55, fy + 8)], fill=(250, 205, 80))
    speckle(d, int(fx - 30), int(fy - 20), 60, 46, 11,
            [(240, 160, 60), (255, 210, 110), (200, 100, 40)], 26)
    for dx, dy in [(fx - 26, fy + 2), (fx + 24, fy - 6), (fx + 30, fy + 10)]:
        d.rectangle([dx, dy, dx + 3, dy + 3], fill=(40, 38, 36))
    # smoke: layered puffs rising and drifting left (tops >= y+3)
    puff(d, x + w * 0.52, y + 16, 13,
         [(150, 148, 144), (120, 118, 114), (96, 94, 92)])
    puff(d, x + w * 0.62, y + 18, 15,
         [(160, 158, 154), (128, 126, 122), (100, 98, 96)])
    puff(d, x + w * 0.78, y + 13, 9,
         [(150, 148, 144), (122, 120, 116), (98, 96, 94)])
    # street: dark band, rubble, fallen lamp post, dust
    d.rectangle([x, y + h - 5, x + w, y + h], fill=(52, 50, 48))
    for rx, rw in [(x + 20, 8), (x + w * 0.4, 6), (x + w * 0.85, 10)]:
        d.polygon([(rx, y + h - 5), (rx + rw / 2, y + h - 10),
                   (rx + rw, y + h - 5)], fill=(110, 104, 94))
    d.line([x + w * 0.88, y + h - 5, x + w * 0.97, y + h - 16],
           fill=(70, 68, 64), width=2)
    d.ellipse([x + w * 0.96, y + h - 18, x + w * 0.99, y + h - 14],
              fill=(240, 200, 110))
    speckle(d, x, y + h - 12, w, 10, 12, [(120, 114, 104), (150, 142, 128)],
            40)


def scene_climate(d, x, y, w, h):
    # bar diagram 2015-2026: 11 bars, cold->hot colour progression,
    # dashed red 2C line. Bars stay below the ribbon (top y+33) and
    # right of the badge (x>=x+36); year labels sit under the baseline.
    vgrad(d, x, y, w, h, (232, 238, 244), (246, 242, 232))
    base = y + h - 14
    top2 = base - int(2.0 / 2.2 * 44)
    vals = [1.02, 1.05, 1.10, 1.12, 1.18, 1.25, 1.30, 1.42, 1.55, 1.72, 2.05]
    cols = [(70, 110, 180), (90, 130, 170), (110, 150, 150), (130, 160, 130),
            (150, 165, 110), (180, 170, 90), (200, 165, 70), (220, 150, 50),
            (230, 120, 40), (225, 90, 40), (205, 50, 40)]
    n = len(vals)
    x0, x1 = x + 44, x + w - 30
    bw = (x1 - x0) // n
    for i, (v, c) in enumerate(zip(vals, cols)):
        bh = max(4, int(v / 2.2 * 44))
        bx = x0 + i * bw + 2
        d.rectangle([bx, base - bh, bx + bw - 4, base], fill=c,
                    outline=(60, 60, 60))
        d.line([bx, base - bh, bx + bw - 4, base - bh],
               fill=(255, 255, 255), width=1)
    d.line([x0 - 4, base, x1 + 2, base], fill=(60, 60, 60), width=2)
    for dx in range(x0 - 4, x1 + 2, 8):
        d.line([dx, top2, min(dx + 5, x1 + 2), top2], fill=RED, width=2)
    f2 = F(SANSB, 10)
    d.text((x + 36, top2 - 12), "2°C", font=f2, fill=RED)
    fy = F(SANS, 9)
    d.text((x0, base + 3), "2015", font=fy, fill=GREY)
    t26 = "2026"
    d.text((x1 - bw - tw(d, t26, fy), base + 3), t26, font=fy, fill=GREY)


def scene_india(d, x, y, w, h):
    # warm morning sky: saffron -> cream; low sun with short rays
    # (sun moved off the badge corner, rays only upper-right so none
    # escape the top edge)
    vgrad(d, x, y, w, h, (250, 220, 160), (244, 236, 210))
    disc_shade(d, x + 38, y + 42, 7,
               [(255, 228, 160), (255, 205, 100), (255, 185, 60)])
    for ang in (-90, -45, 0, 45):
        import math
        a = math.radians(ang)
        d.line([x + 38 + 9 * math.cos(a), y + 42 + 9 * math.sin(a),
                x + 38 + 13 * math.cos(a), y + 42 + 13 * math.sin(a)],
               fill=(240, 180, 90), width=1)
    # flanking trees: layered canopies + trunks
    for tx, tr in [(x + 14, 12), (x + w - 16, 13)]:
        d.rectangle([tx - 2, y + h - 34, tx + 2, y + h - 14], fill=(110, 80, 50))
        puff(d, tx, y + h - 38, tr, [(60, 120, 60), (84, 148, 80), (110, 170, 100)])
    # parliament: steps, colonnade, ribbed dome, wings, flag
    cx = x + w / 2
    d.rectangle([cx - 62, y + h - 12, cx + 62, y + h - 8], fill=(150, 130, 95))
    d.rectangle([cx - 56, y + h - 16, cx + 56, y + h - 12], fill=(170, 150, 112))
    hgrad(d, cx - 52, y + 30, 104, h - 46, (232, 210, 166), (214, 190, 142))
    # dome: three stacked arcs in PARTY colours (top-1 grammar — the
    # seat arc is rainbow, not monochrome gold): saffron, Congress blue,
    # green. Finial top sits at y+3, never above the box.
    d.pieslice([cx - 36, y + 6, cx + 36, y + 48], 180, 360, fill=(230, 90, 40))
    d.pieslice([cx - 30, y + 10, cx + 30, y + 48], 180, 360, fill=(40, 110, 200))
    d.pieslice([cx - 20, y + 16, cx + 20, y + 48], 180, 360, fill=(30, 140, 70))
    for dx in (-18, -9, 0, 9, 18):
        d.line([cx + dx, y + 16, cx + dx * 0.7, y + 38], fill=(110, 90, 70),
               width=1)
    d.ellipse([cx - 3, y + 3, cx + 3, y + 9], fill=GOLD_D)
    d.line([cx, y + 3, cx, y + 8], fill=GOLD_D, width=2)
    # side wings with small domes
    for wx in (cx - 78, cx + 78):
        d.rectangle([wx - 22, y + 38, wx + 22, y + h - 16], fill=(220, 198, 152))
        d.pieslice([wx - 14, y + 26, wx + 14, y + 46], 180, 360,
                   fill=(210, 125, 48))
    # columns with capitals + shadows + windows between them
    for i in range(7):
        px = cx - 44 + i * 15
        d.rectangle([px, y + 34, px + 6, y + h - 16], fill=(182, 160, 112))
        d.rectangle([px - 1, y + 32, px + 7, y + 35], fill=(150, 128, 86))
        d.line([px + 6, y + 34, px + 6, y + h - 16], fill=(140, 118, 78),
               width=1)
        if i < 6:
            d.rectangle([px + 8, y + 40, px + 13, y + 52], fill=(90, 70, 50))
    # flag: pole + waving tricolour + chakra dot (pole top at y+4)
    d.line([cx + 44, y + 4, cx + 44, y + 30], fill=(120, 90, 60), width=2)
    d.polygon([(cx + 44, y + 6), (cx + 62, y + 8), (cx + 44, y + 12)],
              fill=(255, 140, 40))
    d.polygon([(cx + 44, y + 12), (cx + 62, y + 13), (cx + 44, y + 16)],
              fill=(255, 255, 255))
    d.polygon([(cx + 44, y + 16), (cx + 62, y + 18), (cx + 44, y + 22)],
              fill=(30, 120, 60))
    d.ellipse([cx + 50, y + 12, cx + 54, y + 16], fill=NAVY)
    # lawn + path + birds
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(110, 150, 90))
    d.polygon([(cx - 8, y + h - 8), (cx + 8, y + h - 8), (cx + 4, y + h - 16),
               (cx - 4, y + h - 16)], fill=(226, 210, 170))
    speckle(d, x, y + h - 8, w, 8, 31, [(90, 130, 75), (130, 170, 105)], 40)
    for bx, by in [(0.2, 0.12), (0.28, 0.09)]:
        px, py = x + w * bx, y + h * by
        d.line([px - 4, py, px, py - 3, px + 4, py], fill=(90, 80, 70), width=1)


def scene_epstein(d, x, y, w, h):
    # navy gradient + faint column stripes
    vgrad(d, x, y, w, h, (28, 42, 70), (16, 24, 44))
    for sx in (0.08, 0.42, 0.76):
        d.rectangle([x + w * sx, y, x + w * sx + 8, y + h],
                    fill=(36, 52, 84))
    # document: shadow, paper, red header, "II", text lines, folded corner
    # (shifted right of the badge and down so all text stays inside the
    # paper and the box)
    dx, dy, dw, dh = x + w * 0.16, y + 8, w * 0.46, 32
    d.rectangle([dx + 2, dy + 2, dx + dw + 2, dy + dh + 2], fill=(10, 14, 28))
    d.rectangle([dx, dy, dx + dw, dy + dh], fill=(246, 243, 233))
    d.rectangle([dx, dy, dx + dw, dy + 8], fill=(178, 34, 34))
    d.rectangle([dx, dy + 8, dx + dw, dy + 10], fill=GOLD)
    f = F(SERIFB, 14)
    d.text((dx + dw / 2 - tw(d, "II", f) / 2, dy + 11), "II", font=f, fill=NAVY)
    for i in range(2):
        ly = dy + 26 + i * 5
        d.line([dx + 7, ly, dx + dw - 7, ly], fill=(170, 165, 150), width=1)
    d.polygon([(dx + dw - 10, dy + dh), (dx + dw, dy + dh - 10),
               (dx + dw, dy + dh)], fill=(210, 205, 190))
    # paperclip
    d.arc([dx + dw - 14, dy + 2, dx + dw - 4, dy + 12], 270, 90,
          fill=(120, 120, 120), width=1)
    # gold seal: shaded disc + starburst + ribbon tails
    # (moved left/down, shrunk, so it never touches the ribbon at x>=144)
    sx, sy = x + w * 0.62, y + h * 0.52
    disc_shade(d, sx, sy, 8, [(178, 138, 30), (212, 175, 55), (240, 205, 90)])
    sparkle(d, sx, sy, 5, (120, 90, 10))
    d.polygon([(sx - 8, sy + 8), (sx - 4, sy + 8), (sx - 7, sy + 16),
               (sx - 11, sy + 16)], fill=RED)
    d.polygon([(sx + 4, sy + 8), (sx + 8, sy + 8), (sx + 11, sy + 16),
               (sx + 7, sy + 16)], fill=RED)
    # gavel + sound block (bottom right)
    gx, gy = x + w * 0.78, y + h - 12
    d.rectangle([gx - 10, gy - 3, gx + 10, gy + 3], fill=(70, 50, 30))
    d.line([gx - 16, gy, gx - 2, gy - 8], fill=(120, 85, 50), width=2)
    d.rectangle([gx - 12, gy + 4, gx + 12, gy + 7], fill=(40, 30, 20))


def scene_papua(d, x, y, w, h):
    # smoke sky: dark brown-grey -> ember glow at the horizon
    vgrad(d, x, y, w, h, (52, 44, 40), (110, 66, 38))
    # hills: two ridges + tree silhouettes
    d.polygon([(x, y + h - 14), (x + w * 0.3, y + h - 34),
               (x + w * 0.6, y + h - 14)], fill=(70, 48, 34))
    d.polygon([(x + w * 0.45, y + h - 14), (x + w * 0.75, y + h - 30),
               (x + w, y + h - 14)], fill=(52, 36, 26))
    for tx in (0.12, 0.86):
        px = x + w * tx
        d.polygon([(px - 5, y + h - 18), (px, y + h - 30), (px + 5, y + h - 18)],
                  fill=(40, 30, 24))
    # flames: three layered tongues (orange/yellow/pale) + embers
    # (middle flame narrowed and moved left so its tip stays left of the
    # ribbon at x>=102; right flame shortened below the ribbon bottom)
    for fx, fh, hw in [(0.24, 22, 10), (0.46, 28, 9), (0.72, 18, 10)]:
        px = x + w * fx
        d.polygon([(px - hw, y + h - 6), (px, y + h - 6 - fh),
                   (px + hw, y + h - 6)], fill=(240, 120, 30))
        d.polygon([(px - hw * 0.6, y + h - 6), (px, y + h - 6 - fh * 0.62),
                   (px + hw * 0.6, y + h - 6)], fill=(250, 200, 60))
        d.polygon([(px - hw * 0.3, y + h - 6), (px, y + h - 6 - fh * 0.34),
                   (px + hw * 0.3, y + h - 6)], fill=(255, 240, 170))
    speckle(d, x, y + 4, w, h - 14, 41,
            [(240, 160, 60), (255, 210, 110), (200, 100, 40)], 30)
    # smoke puffs above the flames (kept left of the ribbon, or below it)
    puff(d, x + w * 0.22, y + 12, 9,
         [(96, 92, 88), (74, 72, 70), (56, 54, 52)])
    puff(d, x + w * 0.44, y + 14, 11,
         [(104, 100, 96), (80, 78, 76), (60, 58, 56)])
    puff(d, x + w * 0.70, y + 26, 7,
         [(96, 92, 88), (74, 72, 70), (58, 56, 54)])
    # scorched ground + glowing ember speckle
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(30, 24, 22))
    speckle(d, x, y + h - 8, w, 7, 42, [(220, 110, 40), (255, 180, 80)], 22)


def scene_seoul(d, x, y, w, h):
    # pale sky + distant city skyline (left blocks only, starting right
    # of the badge; the right side is the ribbon zone)
    vgrad(d, x, y, w, h, (226, 222, 205), (196, 192, 174))
    for bx, bw, bh in [(28, 18, 14), (48, 16, 20)]:
        d.rectangle([x + bx, y + h - 20 - bh, x + bx + bw, y + h - 20],
                    fill=(160, 156, 138))
    # courthouse: curved roof, body, columns, door, steps — all inside
    # the box (dome top at y+3, steps end at y+43)
    cx = x + w * 0.38
    d.pieslice([cx - 40, y + 3, cx + 40, y + 21], 180, 360, fill=(110, 96, 76))
    d.pieslice([cx - 32, y + 6, cx + 32, y + 20], 180, 360, fill=(140, 124, 98))
    d.rectangle([cx - 44, y + 19, cx + 44, y + 22], fill=(90, 78, 60))
    hgrad(d, cx - 38, y + 22, 76, 16, (220, 204, 170), (200, 184, 148))
    for i in range(5):
        px = cx - 30 + i * 13
        d.rectangle([px, y + 24, px + 4, y + 36], fill=(172, 154, 118))
        d.line([px + 4, y + 24, px + 4, y + 36], fill=(140, 122, 88),
               width=1)
    d.rectangle([cx - 6, y + 28, cx + 6, y + 36], fill=(70, 58, 44))
    d.line([cx, y + 28, cx, y + 36], fill=(200, 185, 150), width=1)
    d.rectangle([cx - 44, y + 38, cx + 44, y + 40], fill=(150, 134, 102))
    d.rectangle([cx - 48, y + 40, cx + 48, y + 43], fill=(130, 114, 84))
    # scales of justice: compact, top at y+21 (just below the ribbon)
    sx, sy = x + w * 0.82, y + 32
    d.line([sx, sy - 10, sx, sy + 10], fill=GOLD_D, width=2)
    d.ellipse([sx - 2, sy - 11, sx + 2, sy - 7], fill=GOLD_D)
    d.line([sx - 10, sy - 8, sx + 10, sy - 8], fill=GOLD_D, width=2)
    for px in (sx - 10, sx + 10):
        d.line([px, sy - 8, px - 3, sy], fill=GOLD_D, width=1)
        d.line([px, sy - 8, px + 3, sy], fill=GOLD_D, width=1)
        d.pieslice([px - 5, sy - 2, px + 5, sy + 2], 0, 180, fill=GOLD)
    d.rectangle([sx - 6, sy + 9, sx + 6, sy + 11], fill=GOLD_D)


def scene_gaza(d, x, y, w, h):
    # winter-storm mood: muted blue-grey sky, grey-blue tents, slate water
    vgrad(d, x, y, w, h, (110, 132, 158), (168, 184, 200))
    puff(d, x + w * 0.22, y + 13, 10,
         [(150, 160, 172), (128, 140, 154), (108, 120, 136)])
    puff(d, x + w * 0.55, y + 12, 9,
         [(152, 162, 174), (130, 142, 156), (110, 122, 138)])
    # rain only left of the ribbon (x<118) and right of the badge (x>25)
    for i in range(2, 8):
        rx = x + 6 + i * ((w - 12) // 12)
        col = (90, 120, 155) if i % 2 == 0 else (120, 150, 180)
        d.line([rx, y + 12, rx - 4, y + 24], fill=col, width=1)
    # tents: five, muted blue-grey canvas + guy ropes + one torn flap
    # (right two tents flattened so their apexes sit below the ribbon)
    for i in range(5):
        tx = x + 6 + i * ((w - 12) // 5)
        tw_ = (w - 12) // 5 - 4
        apex_y = y + h - 32 if i < 3 else y + 22
        d.polygon([(tx, y + h - 14), (tx + tw_ / 2, apex_y),
                   (tx + tw_, y + h - 14)], fill=(152, 163, 178),
                  outline=(100, 112, 128))
        d.polygon([(tx + tw_ / 2, apex_y), (tx + tw_, y + h - 14),
                   (tx + tw_ / 2, y + h - 14)], fill=(128, 140, 156))
        d.line([tx + 2, y + h - 14, tx - 3, y + h - 8], fill=(100, 112, 128),
               width=1)
        d.line([tx + tw_ - 2, y + h - 14, tx + tw_ + 3, y + h - 8],
               fill=(100, 112, 128), width=1)
        if i == 2:
            d.polygon([(tx + tw_ / 2 - 3, y + h - 22), (tx + tw_ / 2 + 3,
                       y + h - 22), (tx + tw_ / 2, y + h - 14)],
                      fill=(60, 55, 50))
    # flood water: slate gradient band + ripples + floating plank
    vgrad(d, x, y + h - 12, w, 12, (72, 102, 132), (52, 82, 112))
    for rx in (0.15, 0.45, 0.75):
        rxp = x + w * rx
        d.line([rxp - 8, y + h - 8, rxp + 8, y + h - 8], fill=(150, 175, 195),
               width=1)
        d.line([rxp - 5, y + h - 4, rxp + 5, y + h - 4], fill=(130, 158, 180),
               width=1)
    d.rectangle([x + w * 0.58, y + h - 11, x + w * 0.58 + 18, y + h - 8],
                fill=(110, 88, 62))
    d.line([x + w * 0.58, y + h - 9, x + w * 0.58 + 18, y + h - 9],
           fill=(85, 65, 45), width=1)


def scene_serbia(d, x, y, w, h):
    # dark slate gradient + faint circuit traces + nodes
    # (traces/nodes kept below the ribbon bottom y+20 or left of x=128)
    vgrad(d, x, y, w, h, (42, 38, 58), (24, 22, 36))
    for (x1, y1, x2, y2) in [(0.15, 0.2, 0.4, 0.55), (0.6, 0.5, 0.9, 0.75),
                             (0.1, 0.8, 0.5, 0.45), (0.55, 0.85, 0.95, 0.6)]:
        d.line([x + w * x1, y + h * y1, x + w * x2, y + h * y2],
               fill=(70, 78, 105), width=1)
    for nx, ny in [(0.4, 0.55), (0.9, 0.75), (0.5, 0.45), (0.95, 0.6)]:
        d.ellipse([x + w * nx - 2, y + h * ny - 2, x + w * nx + 2,
                   y + h * ny + 2], fill=(100, 110, 140))
    # gold coins: shaded discs + $ + sparkles (one tilted)
    for cx, cy, r in [(0.26, 0.52, 12), (0.48, 0.40, 14), (0.62, 0.68, 10)]:
        px, py = x + w * cx, y + h * cy
        disc_shade(d, px, py, r,
                   [(178, 138, 30), (212, 175, 55), (240, 205, 90)])
        d.text((px - 4, py - 7), "$", font=F(SANSB, 12), fill=(120, 90, 10))
    d.ellipse([x + w * 0.62 - 10, y + h * 0.68 - 5, x + w * 0.62 + 10,
               y + h * 0.68 + 5], fill=(240, 205, 90))
    d.text((x + w * 0.62 - 4, y + h * 0.68 - 6), "$", font=F(SANSB, 12),
           fill=(120, 90, 10))
    sparkle(d, x + w * 0.36, y + h * 0.22, 4)
    sparkle(d, x + w * 0.88, y + h * 0.60, 3)
    # handcuffs: two rings + chain + bar (silver with highlight)
    # (shifted left so the right ring ends at x=120, clear of the ribbon)
    d.ellipse([x + w * 0.40, y + 4, x + w * 0.50, y + 16],
              outline=(210, 210, 210), width=3)
    d.ellipse([x + w * 0.52, y + 4, x + w * 0.62, y + 16],
              outline=(210, 210, 210), width=3)
    d.line([x + w * 0.50, y + 10, x + w * 0.52, y + 10], fill=(210, 210, 210),
           width=2)
    d.arc([x + w * 0.40, y + 4, x + w * 0.50, y + 16], 200, 320,
          fill=(255, 255, 255), width=1)
    # banknote corner (green, bottom left)
    d.rectangle([x + 4, y + h - 12, x + 30, y + h - 4], fill=(60, 110, 70))
    d.ellipse([x + 14, y + h - 11, x + 20, y + h - 5], fill=(200, 220, 180))


def scene_kim(d, x, y, w, h):
    # dawn sky: pink-orange -> pale blue; low sun; clouds
    # (sun moved left of the ribbon; clouds lowered to y+9/+10)
    vgrad(d, x, y, w, h, (240, 190, 150), (200, 220, 235))
    disc_shade(d, x + w * 0.30, y + 12, 7,
               [(255, 220, 170), (255, 195, 120), (255, 175, 80)])
    puff(d, x + w * 0.20, y + 11, 8,
         [(250, 235, 225), (235, 215, 205), (220, 195, 185)])
    puff(d, x + w * 0.55, y + 10, 7,
         [(250, 236, 226), (236, 216, 206), (222, 196, 186)])
    # hill: one ridge + a Great Wall segment on its slope
    # (second hill removed — its apex sat behind the ribbon)
    d.polygon([(x, y + h - 22), (x + w * 0.3, y + h - 36),
               (x + w * 0.6, y + h - 22)], fill=(150, 170, 140))
    wx = x + w * 0.45
    d.line([wx - 14, y + 17, wx + 14, y + 17], fill=(120, 100, 80),
           width=2)
    for i in range(4):
        d.rectangle([wx - 12 + i * 7, y + 13, wx - 8 + i * 7, y + 17],
                    fill=(120, 100, 80))
    # train: three cars, gradient bodies, lit windows, wheels, headlight
    # (lowered so the roof sits at y+21, just below the ribbon bottom)
    ty = y + 21
    for i, (c1, c2) in enumerate([((30, 90, 50), (50, 120, 70)),
                                 ((150, 40, 40), (180, 70, 70)),
                                 ((30, 90, 50), (50, 120, 70))]):
        cx = x + 8 + i * ((w - 16) // 3)
        cw = (w - 16) // 3 - 4
        hgrad(d, cx, ty, cw, 15, c1, c2)
        d.rectangle([cx, ty, cx + cw, ty + 2], fill=(20, 30, 40))
        for j in range(3):
            wx = cx + 6 + j * ((cw - 12) // 3)
            d.rectangle([wx, ty + 4, wx + 8, ty + 9], fill=(225, 230, 235))
            d.rectangle([wx, ty + 4, wx + 8, ty + 6], fill=(255, 240, 180))
        d.ellipse([cx + 6, ty + 11, cx + 11, ty + 15], fill=(25, 25, 25))
        d.ellipse([cx + cw - 11, ty + 11, cx + cw - 6, ty + 15],
                  fill=(25, 25, 25))
        if i < 2:
            d.rectangle([cx + cw, ty + 3, cx + cw + 4, ty + 13],
                        fill=(40, 40, 40))
    # headlight beam (front car, right; ends 3px inside the right edge)
    hx = x + w - 10
    d.ellipse([hx - 2, ty + 4, hx + 2, ty + 8], fill=(255, 240, 150))
    d.polygon([(hx, ty + 6), (x + w - 3, ty + 2), (x + w - 3, ty + 10)],
              fill=(255, 240, 170))
    # rails + ties + gravel + telegraph poles
    d.line([x, ty + 20, x + w, ty + 20], fill=(80, 80, 80), width=2)
    for i in range(9):
        rx = x + 4 + i * (w // 9)
        d.line([rx, ty + 18, rx, ty + 22], fill=(80, 80, 80), width=2)
    speckle(d, x, ty + 18, w, 4, 51, [(110, 105, 95), (140, 134, 122)], 30)
    for px in (0.17, 0.5):
        pxx = x + w * px
        d.line([pxx, y + 4, pxx, ty + 16], fill=(90, 80, 70), width=1)
        d.line([pxx - 5, y + 7, pxx + 5, y + 7], fill=(90, 80, 70), width=1)


def scene_bitcoin(d, x, y, w, h):
    # navy gradient + faint chart grid
    vgrad(d, x, y, w, h, (20, 32, 58), (14, 20, 38))
    for gy in (0.3, 0.6):
        d.line([x, y + h * gy, x + w, y + h * gy], fill=(36, 50, 80), width=1)
    for gx in (0.25, 0.5, 0.75):
        d.line([x + w * gx, y, x + w * gx, y + h], fill=(36, 50, 80), width=1)
    # candlesticks: descending reds + one green bounce
    # (first candle moved right of the badge; last shortened so its
    # wick ends at y+43, inside the box)
    candles = [(0.16, 16, 10, False), (0.26, 18, 12, False),
               (0.42, 16, 9, True), (0.58, 26, 12, False),
               (0.74, 32, 8, False)]
    for cx, top, bh, green in candles:
        px = x + w * cx
        col = (60, 180, 90) if green else (220, 70, 60)
        d.line([px, y + top - 3, px, y + top + bh + 3], fill=col, width=1)
        d.rectangle([px - 4, y + top, px + 4, y + top + bh], fill=col)
        d.rectangle([px - 4, y + top, px + 4, y + top + 2],
                    fill=(255, 255, 255))
    # falling line overlay with dots (starts right of the badge)
    pts = [(x + 30, y + 14), (x + w * 0.3, y + 18), (x + w * 0.5, y + 15),
           (x + w * 0.68, y + 28), (x + w * 0.84, y + h - 12)]
    d.line(pts, fill=(255, 120, 110), width=2, joint="curve")
    for px, py in pts:
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 255, 255))
    # red down arrow (top right, fully below the ribbon bottom y+20)
    ax, ay = x + w * 0.88, y + 26
    d.polygon([(ax - 4, ay), (ax + 4, ay), (ax, ay + 8)], fill=(240, 70, 60))
    d.rectangle([ax - 2, ay - 4, ax + 2, ay], fill=(240, 70, 60))
    # gold coin: shaded disc + B + sparkle (lowered below the ribbon)
    cx, cy, r = x + w * 0.62, y + 32, 10
    disc_shade(d, cx, cy, r,
               [(178, 138, 30), (212, 175, 55), (240, 205, 90)])
    d.text((cx - 5, cy - 8), "B", font=F(SANSB, 14), fill=(120, 90, 10))
    d.line([cx - 5, cy + 6, cx + 5, cy + 6], fill=(120, 90, 10), width=1)
    sparkle(d, cx + r - 2, cy - r + 3, 4)


def scene_ituri(d, x, y, w, h):
    # warm dusty sky + pale sun (sun clear of the badge and the hill apex)
    vgrad(d, x, y, w, h, (238, 226, 190), (220, 200, 150))
    disc_shade(d, x + w * 0.32, y + 10, 6,
               [(255, 240, 200), (255, 225, 160), (255, 210, 120)])
    # hills: two olive layers (narrowed/flattened so neither slope
    # crosses the ribbon zone x>=99, y<=20)
    d.polygon([(x, y + h - 16), (x + w * 0.30, y + 12),
               (x + w * 0.60, y + h - 16)], fill=(120, 150, 90))
    d.polygon([(x + w * 0.5, y + h - 16), (x + w * 0.8, y + 22),
               (x + w, y + h - 16)], fill=(100, 130, 80))
    # acacia tree: trunk + flat canopy blobs (on the left hill, clear
    # of the badge and the sun)
    tx = x + w * 0.18
    d.polygon([(tx - 2, y + 30), (tx + 2, y + 30), (tx + 1, y + 19),
               (tx - 1, y + 19)], fill=(90, 65, 40))
    puff(d, tx, y + 16, 7, [(90, 130, 70), (110, 150, 85), (130, 168, 100)])
    # dust path (light diagonal band) + footprints
    d.polygon([(x + w * 0.30, y + h), (x + w * 0.55, y + h - 18),
               (x + w * 0.62, y + h - 18), (x + w * 0.42, y + h)],
              fill=(232, 214, 170))
    speckle(d, x + w * 0.3, y + h - 18, int(w * 0.35), 16, 61,
            [(200, 180, 140), (170, 150, 115)], 26)
    # camp: three shaded tents + round thatch hut
    # (apexes lowered to y+22 so none touches the ribbon bottom y+20)
    for i in range(3):
        tx = x + 8 + i * ((w - 20) // 3)
        tw_ = (w - 20) // 3 - 8
        d.polygon([(tx, y + h - 8), (tx + tw_ / 2, y + h - 24),
                   (tx + tw_, y + h - 8)], fill=(240, 232, 210),
                  outline=(140, 130, 110))
        d.polygon([(tx + tw_ / 2, y + h - 24), (tx + tw_, y + h - 8),
                   (tx + tw_ / 2, y + h - 8)], fill=(214, 204, 178))
    hx = x + w * 0.72
    d.rectangle([hx - 10, y + h - 18, hx + 10, y + h - 8], fill=(150, 120, 85))
    d.pieslice([hx - 12, y + h - 24, hx + 12, y + h - 12], 180, 360,
               fill=(120, 90, 55))
    d.line([hx - 8, y + h - 24, hx + 8, y + h - 24], fill=(95, 70, 40), width=1)
    # people: walking figures (head + body + legs) + a yellow jerrycan
    # (raised so the feet end at y+42.9, inside the box)
    for px, py in [(0.22, 0.74), (0.46, 0.78), (0.60, 0.74)]:
        fx, fy = x + w * px, y + h * py
        d.ellipse([fx - 2, fy - 8, fx + 2, fy - 4], fill=(60, 55, 50))
        d.line([fx, fy - 4, fx, fy + 2], fill=(60, 55, 50), width=2)
        d.line([fx, fy + 2, fx - 3, fy + 7], fill=(60, 55, 50), width=1)
        d.line([fx, fy + 2, fx + 3, fy + 7], fill=(60, 55, 50), width=1)
    d.rectangle([x + w * 0.52, y + h - 12, x + w * 0.52 + 5, y + h - 7],
                fill=(230, 190, 60))


def scene_brent(d, x, y, w, h):
    # warm amber sky: gradient + sun + clouds
    # (sun moved to the centre, clear of the ribbon; clouds lowered)
    vgrad(d, x, y, w, h, (244, 214, 160), (238, 230, 205))
    disc_shade(d, x + w * 0.30, y + 10, 6,
               [(255, 238, 190), (255, 218, 130), (255, 198, 90)])
    puff(d, x + w * 0.20, y + 11, 8,
         [(250, 244, 232), (235, 228, 212), (220, 212, 194)])
    puff(d, x + w * 0.5, y + 10, 7,
         [(250, 244, 232), (236, 229, 213), (222, 214, 196)])
    # oil derrick (lattice triangle) in the background, left
    # (shifted right so its leg clears the badge)
    dx = x + w * 0.20
    d.polygon([(dx - 12, y + h - 12), (dx, y + 12), (dx + 12, y + h - 12)],
              outline=(90, 80, 70), width=2)
    d.line([dx - 8, y + h - 22, dx + 8, y + h - 22], fill=(90, 80, 70),
           width=1)
    d.line([dx - 5, y + h - 30, dx + 5, y + h - 30], fill=(90, 80, 70),
           width=1)
    d.line([dx - 12, y + h - 12, dx + 12, y + h - 12], fill=(90, 80, 70),
           width=2)
    # pumpjack: A-frame, walking beam, horse head, counterweight, rod
    bx = x + w * 0.38
    d.polygon([(bx, y + h - 8), (bx + 8, y + 14), (bx + 16, y + h - 8)],
              fill=(52, 52, 52))
    d.polygon([(bx + 4, y + h - 8), (bx + 8, y + 14), (bx + 12, y + h - 8)],
              fill=(70, 70, 70))
    d.line([bx - 6, y + 12, bx + w * 0.28, y + 6], fill=(52, 52, 52), width=4)
    d.line([bx - 6, y + 12, bx + w * 0.28, y + 6], fill=(80, 80, 80), width=1)
    d.polygon([(bx + w * 0.28, y + 6), (bx + w * 0.28 + 8, y + 10),
               (bx + w * 0.28, y + 14)], fill=(52, 52, 52))
    d.line([bx + w * 0.28 + 4, y + 12, bx + w * 0.28 + 4, y + h - 12],
           fill=(52, 52, 52), width=2)
    d.rectangle([bx - 12, y + 16, bx - 2, y + 26], fill=(40, 40, 40))
    d.rectangle([bx - 2, y + h - 10, bx + 18, y + h - 8], fill=(60, 60, 60))
    # barrels: one upright (gradient + ribs + highlight), one tipped
    dx = x + w * 0.76
    hgrad(d, dx, y + h - 24, 20, 18, (50, 85, 130), (30, 55, 95))
    d.rectangle([dx, y + h - 24, dx + 20, y + h - 22], fill=(70, 110, 160))
    d.line([dx, y + h - 18, dx + 20, y + h - 18], fill=(20, 45, 80), width=2)
    d.line([dx, y + h - 12, dx + 20, y + h - 12], fill=(20, 45, 80), width=2)
    d.line([dx + 3, y + h - 23, dx + 3, y + h - 7], fill=(120, 160, 200),
           width=1)
    d.ellipse([dx - 16, y + h - 12, dx - 2, y + h - 4], fill=(35, 60, 100))
    d.rectangle([dx - 16, y + h - 10, dx - 2, y + h - 6], fill=(50, 85, 130))
    # oil puddle with rainbow sheen + drip
    d.ellipse([x + w * 0.62, y + h - 7, x + w * 0.98, y + h - 2],
              fill=(25, 25, 30))
    d.arc([x + w * 0.66, y + h - 6, x + w * 0.94, y + h - 3], 0, 180,
          fill=(120, 80, 160), width=1)
    d.arc([x + w * 0.70, y + h - 6, x + w * 0.90, y + h - 3], 0, 180,
          fill=(80, 140, 120), width=1)
    d.ellipse([dx + 8, y + h - 24, dx + 11, y + h - 21], fill=(25, 25, 30))
    # ground: dark band + speckle
    d.rectangle([x, y + h - 4, x + w, y + h], fill=(70, 60, 50))
    speckle(d, x, y + h - 8, w, 7, 71, [(110, 95, 75), (140, 125, 100)], 30)


def scene_clipper(d, x, y, w, h):
    # deep space: near-black gradient + stars + faint nebula
    # (stars inset 3px from the edges; nebula puffs lowered so their
    # tops stay inside the box)
    vgrad(d, x, y, w, h, (10, 14, 30), (22, 28, 52))
    speckle(d, x + 3, y + 3, w - 6, h - 6, 81,
            [(255, 255, 255), (200, 210, 235), (255, 240, 200)], 46)
    puff(d, x + w * 0.20, y + 13, 10,
         [(40, 40, 70), (52, 48, 88), (64, 58, 104)])
    puff(d, x + w * 0.55, y + 12, 8,
         [(36, 44, 76), (48, 54, 94), (60, 66, 110)])
    sparkle(d, x + w * 0.32, y + h * 0.18, 4)
    sparkle(d, x + w * 0.55, y + h * 0.70, 3)
    # Earth: big arc, gradient ocean, landmass, cloud swirls, atmosphere rim
    # (lowered so the arc top sits at y+21.7, just under the ribbon)
    ex, ey = x + w * 0.72, y + h * 1.08
    er = int(h * 0.62)
    disc_shade(d, ex, ey, er, [(52, 110, 170), (70, 140, 200), (92, 168, 222)])
    for gx, gy, gr in [(ex - 12, ey - er + 14, 9), (ex + 8, ey - er + 22, 7),
                       (ex - 2, ey - er + 30, 6)]:
        d.ellipse([gx - gr, gy - gr * 0.7, gx + gr, gy + gr * 0.7],
                  fill=(74, 140, 74))
    d.arc([ex - er + 10, ey - er + 8, ex + er - 10, ey - er + 26], 200, 340,
          fill=(230, 240, 250), width=2)
    d.arc([ex - er + 4, ey - er + 2, ex + er - 4, ey - er + 20], 200, 340,
          fill=(160, 200, 235), width=2)
    # trajectory: dashed arc from the spacecraft toward Earth
    # (arc shrunk and centre lowered so no dash crosses the top edge;
    # spacecraft moved right so its left panel clears the badge)
    cx, cy = x + w * 0.40, y + h * 0.52
    for i in range(7):
        t0 = 0.15 + i * 0.11
        t1 = t0 + 0.06
        import math
        a0, a1 = math.radians(180 + t0 * 160), math.radians(180 + t1 * 160)
        d.arc([cx - 44, cy - 20, cx + 44, cy + 20], 180 + t0 * 160,
              180 + t1 * 160, fill=(200, 210, 230), width=1)
    # spacecraft: gold body, dish, solar panels with grid, antenna, glow
    d.ellipse([cx + 18, cy - 4, cx + 26, cy + 4], fill=(255, 200, 90))
    d.ellipse([cx + 20, cy - 2, cx + 24, cy + 2], fill=(255, 230, 150))
    hgrad(d, cx - 16, cy - 5, 32, 10, (190, 150, 60), (230, 190, 100))
    d.rectangle([cx - 16, cy - 5, cx + 16, cy - 3], fill=(240, 205, 110))
    d.pieslice([cx + 14, cy - 8, cx + 26, cy + 8], 270, 90,
               fill=(225, 228, 232))
    d.line([cx - 16, cy, cx - 22, cy - 8], fill=(200, 205, 210), width=1)
    d.ellipse([cx - 24, cy - 10, cx - 20, cy - 6], fill=(255, 255, 255))
    for px in (cx - 36, cx + 28):
        d.rectangle([px - 8, cy - 4, px + 8, cy + 4], fill=(80, 110, 170))
        d.line([px - 8, cy, px + 8, cy], fill=(140, 170, 210), width=1)
        d.line([px, cy - 4, px, cy + 4], fill=(140, 170, 210), width=1)
    d.rectangle([cx - 24, cy - 3, cx - 16, cy + 3], fill=(90, 120, 180))
    d.rectangle([cx + 16, cy - 3, cx + 28, cy + 3], fill=(90, 120, 180))


def scene_jobless(d, x, y, w, h):
    # pale office sky; employment-office block + queue of jobseekers
    vgrad(d, x, y, w, h, (214, 222, 232), (188, 198, 212))
    # office block (starts right of the badge, top clear of the ribbon)
    bx, by, bw, bh = x + 32, y + 8, 52, 34
    hgrad(d, bx, by, bw, bh, (120, 132, 152), (96, 108, 130))
    d.rectangle([bx, by, bx + bw, by + 4], fill=(70, 80, 100))
    for r in range(2):
        for c in range(4):
            wx, wy = bx + 6 + c * 12, by + 8 + r * 11
            d.rectangle([wx, wy, wx + 7, wy + 7], fill=(235, 225, 180))
    d.rectangle([bx + bw // 2 - 7, by + bh - 12, bx + bw // 2 + 7, by + bh],
                fill=(50, 60, 78))
    d.rectangle([bx + 4, by + bh - 12, bx + 18, by + bh - 6], fill=(178, 34, 34))
    f = F(SANSB, 6)
    d.text((bx + 6, by + bh - 11), "JOBS", font=f, fill=CARD)
    # queue: four figures with briefcases on the pavement
    for fx in (0.52, 0.63, 0.74, 0.85):
        px = x + w * fx
        py = y + h - 8
        d.ellipse([px - 2, py - 16, px + 2, py - 12], fill=(50, 50, 56))
        d.line([px, py - 12, px, py - 4], fill=(50, 50, 56), width=2)
        d.line([px, py - 4, px - 3, py], fill=(50, 50, 56), width=1)
        d.line([px, py - 4, px + 3, py], fill=(50, 50, 56), width=1)
        d.rectangle([px + 4, py - 8, px + 9, py - 3], fill=(120, 85, 50))
    d.rectangle([x, y + h - 4, x + w, y + h], fill=(120, 124, 130))


def scene_visa(d, x, y, w, h):
    # EU blue field; gold star circle left, passport with VISA stamp right
    vgrad(d, x, y, w, h, (36, 68, 148), (22, 48, 112))
    import math
    cx, cy = x + 52, y + 23
    for i in range(8):
        a = math.radians(i * 45 - 90)
        sx, sy = cx + 13 * math.cos(a), cy + 13 * math.sin(a)
        sparkle(d, sx, sy, 3, (255, 215, 0))
    # passport: dark-red booklet below the ribbon, gold emblem, VISA text
    px, py, pw, ph = x + 104, y + 22, 56, 20
    d.rectangle([px, py, px + pw, py + ph], fill=(128, 24, 32),
                outline=(90, 16, 22))
    d.ellipse([px + 6, py + 5, px + 16, py + 15], outline=GOLD, width=1)
    f = F(SANSB, 9)
    d.text((px + 22, py + 5), "VISA", font=f, fill=(240, 220, 160))
    # red denial cross on the passport corner
    d.line([px + pw - 14, py + 2, px + pw - 2, py + 14], fill=(255, 90, 80),
           width=2)
    d.line([px + pw - 2, py + 2, px + pw - 14, py + 14], fill=(255, 90, 80),
           width=2)


def scene_nvidia(d, x, y, w, h):
    # bright sky; white Capitol dome left, dark chip with gold pins right
    vgrad(d, x, y, w, h, (232, 240, 248), (250, 246, 236))
    # sun glow (below the ribbon)
    disc_shade(d, x + w * 0.88, y + 30, 8,
               [(255, 240, 190), (255, 225, 140), (255, 210, 100)])
    # Capitol: white dome + drum + columns (centre right of the badge)
    cx = x + 58
    d.pieslice([cx - 26, y + 10, cx + 26, y + 34], 180, 360,
               fill=(250, 250, 248))
    d.pieslice([cx - 20, y + 14, cx + 20, y + 34], 180, 360,
               fill=(235, 235, 232))
    d.rectangle([cx - 30, y + 32, cx + 30, y + 34], fill=(210, 210, 208))
    hgrad(d, cx - 28, y + 34, 56, 10, (240, 240, 238), (220, 220, 218))
    for i in range(5):
        px = cx - 22 + i * 10
        d.rectangle([px, y + 35, px + 3, y + 43], fill=(200, 200, 198))
    d.ellipse([cx - 2, y + 6, cx + 2, y + 10], fill=(200, 200, 198))
    # chip: dark body, gold pins, green inner die (top below the ribbon)
    qx, qy, qw, qh = x + 122, y + 22, 52, 20
    d.rectangle([qx, qy, qx + qw, qy + qh], fill=(30, 40, 32),
                outline=(20, 28, 22))
    for i in range(4):
        py = qy + 4 + i * 4
        d.line([qx - 5, py, qx, py], fill=GOLD, width=1)
        d.line([qx + qw, py, qx + qw + 5, py], fill=GOLD, width=1)
    d.rectangle([qx + 12, qy + 5, qx + qw - 12, qy + qh - 5], fill=(40, 120, 70))
    d.line([qx + 18, qy + 8, qx + qw - 18, qy + 8], fill=(140, 200, 160),
           width=1)
    d.line([qx + 18, qy + 12, qx + qw - 18, qy + 12], fill=(140, 200, 160),
           width=1)


def scene_nepal(d, x, y, w, h):
    # cold sky; three snow peaks + flood water in the valley + small houses
    vgrad(d, x, y, w, h, (186, 202, 220), (226, 232, 238))
    # peaks (apexes kept below the ribbon and right of the badge)
    for ax, ay, bw in [(0.28, 10, 52), (0.55, 6, 58), (0.82, 22, 46)]:
        px = x + w * ax
        d.polygon([(px - bw / 2, y + h - 4), (px, y + ay),
                   (px + bw / 2, y + h - 4)], fill=(150, 165, 185))
        d.polygon([(px - bw * 0.22, y + ay + 8), (px, y + ay),
                   (px + bw * 0.22, y + ay + 8)], fill=(250, 250, 252))
    # flood water pooling in the valley floor (drawn before the houses)
    d.rectangle([x + 2, y + h - 12, x + w - 2, y + h - 4],
                fill=(120, 150, 180))
    d.line([x + w * 0.20, y + h - 9, x + w * 0.45, y + h - 9],
           fill=(170, 200, 225), width=1)
    d.line([x + w * 0.55, y + h - 7, x + w * 0.80, y + h - 7],
           fill=(170, 200, 225), width=1)
    # small houses at the valley floor
    for hx in (0.12, 0.90):
        px = x + w * hx
        d.rectangle([px - 7, y + h - 12, px + 7, y + h - 4], fill=(170, 140, 100))
        d.polygon([(px - 9, y + h - 12), (px, y + h - 18),
                   (px + 9, y + h - 12)], fill=(120, 90, 70))


def scene_congo(d, x, y, w, h):
    # green hills; blue river crossing diagonally; canoe + huts
    vgrad(d, x, y, w, h, (198, 220, 198), (228, 238, 222))
    # hills: two olive ridges
    d.polygon([(x, y + h - 10), (x + w * 0.30, y + 14),
               (x + w * 0.62, y + h - 10)], fill=(120, 150, 90))
    d.polygon([(x + w * 0.55, y + h - 10), (x + w * 0.85, y + 22),
               (x + w, y + h - 10)], fill=(100, 130, 80))
    # river: blue diagonal band from top centre to bottom left
    d.polygon([(x + w * 0.42, y + 4), (x + w * 0.58, y + 4),
               (x + w * 0.34, y + h - 4), (x + w * 0.18, y + h - 4)],
              fill=(90, 140, 190))
    d.line([x + w * 0.50, y + 4, x + w * 0.26, y + h - 4],
           fill=(160, 200, 235), width=1)
    # canoe with two figures on the river
    cx, cy = x + w * 0.40, y + 30
    d.polygon([(cx - 14, cy), (cx + 14, cy), (cx + 10, cy + 5),
               (cx - 10, cy + 5)], fill=(120, 85, 50))
    for fx in (cx - 6, cx + 5):
        d.ellipse([fx - 2, cy - 7, fx + 2, cy - 3], fill=(60, 55, 50))
        d.line([fx, cy - 3, fx, cy], fill=(60, 55, 50), width=2)
    # huts on the right bank (tops below the ribbon)
    for hx in (0.78, 0.90):
        px = x + w * hx
        d.rectangle([px - 7, y + h - 12, px + 7, y + h - 4], fill=(150, 120, 85))
        d.pieslice([px - 9, y + h - 20, px + 9, y + h - 10], 180, 360,
                   fill=(120, 90, 55))
    # acacia on the left hill (clear of the badge)
    tx = x + w * 0.20
    d.line([tx, y + 26, tx, y + 34], fill=(90, 65, 40), width=2)
    puff(d, tx, y + 24, 6, [(90, 130, 70), (110, 150, 85), (130, 168, 100)])


def scene_brazil(d, x, y, w, h):
    # pale sky; Brasilia congress: twin towers + bowl + dome; green lawn
    vgrad(d, x, y, w, h, (226, 236, 242), (246, 242, 230))
    # twin towers (white slabs, grey outline)
    for tx in (0.24, 0.34):
        px = x + w * tx
        d.rectangle([px - 7, y + 8, px + 7, y + 42], fill=(248, 248, 246),
                    outline=(180, 180, 178))
        for wy in (14, 22, 30):
            d.line([px - 5, y + wy, px + 5, y + wy], fill=(170, 170, 168),
                   width=1)
    # bowl (upward dish) between towers and dome
    bx = x + w * 0.55
    d.pieslice([bx - 20, y + 26, bx + 20, y + 42], 0, 180,
               fill=(240, 240, 238))
    d.line([bx - 20, y + 26, bx + 20, y + 26], fill=(200, 200, 198), width=2)
    # dome (downward) right, top below the ribbon
    dx = x + w * 0.80
    d.pieslice([dx - 18, y + 24, dx + 18, y + 42], 180, 360,
               fill=(250, 250, 248))
    d.rectangle([dx - 18, y + 40, dx + 18, y + 42], fill=(210, 210, 208))
    # base platform + lawn
    d.rectangle([x + w * 0.18, y + 42, x + w * 0.92, y + 44],
                fill=(220, 220, 218))
    d.rectangle([x, y + h - 2, x + w, y + h], fill=(90, 140, 90))
    # amendment document, bottom left (below the badge)
    d.rectangle([x + 6, y + 26, x + 30, y + 42], fill=(252, 250, 244),
                outline=(170, 165, 150))
    d.rectangle([x + 6, y + 26, x + 30, y + 30], fill=(178, 34, 34))
    for ly in (33, 37, 40):
        d.line([x + 9, y + ly, x + 27, y + ly], fill=(170, 165, 150), width=1)


def scene_quake(d, x, y, w, h):
    # dusty sky; three buildings, middle one tilted; ground crack
    vgrad(d, x, y, w, h, (224, 208, 188), (240, 232, 214))
    # building A (upright, right of the badge)
    d.rectangle([x + 28, y + 14, x + 58, y + 42], fill=(190, 175, 150),
                outline=(140, 125, 105))
    for wy in (20, 27, 34):
        for wx in (34, 42, 50):
            d.rectangle([x + wx, y + wy, x + wx + 5, y + wy + 4],
                        fill=(90, 100, 120))
    # building B (tilted, centre) — slanted polygon
    d.polygon([(x + 66, y + 12), (x + 96, y + 16), (x + 92, y + 42),
               (x + 62, y + 42)], fill=(170, 155, 130))
    for wy in (20, 28, 36):
        d.line([x + 70, y + wy, x + 92, y + wy + 2], fill=(90, 100, 120),
               width=3)
    # building C (right, top below the ribbon)
    d.rectangle([x + 112, y + 24, x + 144, y + 42], fill=(200, 185, 160),
                outline=(150, 135, 115))
    for wy in (29, 35):
        for wx in (118, 126, 134):
            d.rectangle([x + wx, y + wy, x + wx + 4, y + wy + 3],
                        fill=(90, 100, 120))
    # ground crack: zigzag across the base + one branch
    d.line([(x, y + h - 3), (x + w * 0.3, y + h - 6), (x + w * 0.55, y + h - 3),
            (x + w * 0.8, y + h - 6), (x + w, y + h - 3)],
           fill=(40, 35, 30), width=2)
    d.line([x + w * 0.55, y + h - 3, x + w * 0.62, y + h - 10],
           fill=(40, 35, 30), width=1)
    # dust puffs at the bases
    puff(d, x + w * 0.30, y + h - 6, 5,
         [(210, 195, 175), (190, 175, 155), (170, 155, 135)])
    puff(d, x + w * 0.75, y + h - 6, 4,
         [(210, 195, 175), (190, 175, 155), (170, 155, 135)])


# ---------------------------------------------------------------- map
# Pin positions (lon, lat) for the 13 scenes; 13 is the Clipper star.
PINS = {
    1: (30.5, 50.4),    # Kyiv
    2: (-150.0, 0.0),   # Climate / El Nino (central Pacific)
    3: (77.2, 28.6),    # New Delhi
    4: (-77.0, 38.9),   # Washington (US jobless)
    5: (4.4, 50.8),     # Brussels (EU visa)
    6: (-77.0, 38.9),   # Washington (Senate Nvidia hearing; offset from pin 4)
    7: (34.5, 31.5),    # Gaza
    8: (85.3, 27.7),    # Kathmandu
    9: (116.4, 39.9),   # Beijing
    10: (29.0, -2.5),   # Bukavu, South Kivu
    11: (-47.9, -15.8), # Brasilia
    12: (149.2, -21.1), # Mackay
}
# Small nudges (dx, dy px) so pins do not collide.
PIN_OFF = {1: (5, -3), 6: (16, 8)}


def draw_map(d, x, y, w, h):
    """Dot-matrix world map with numbered pins 1-12 and a Clipper star."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 240, 234))
    cols, rows = 60, 30
    sx, sy = w / cols, h / rows
    for r in range(rows):
        line = MASK[r]
        for c in range(cols):
            if line[c] == '#':
                cx, cy = x + (c + 0.5) * sx, y + (r + 0.5) * sy
                d.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5],
                          fill=(105, 128, 105))
    # pins
    for num, (lon, lat) in PINS.items():
        px = x + (lon + 180) / 360 * w
        py = y + (75 - lat) / 135 * h
        ox, oy = PIN_OFF.get(num, (0, 0))
        if (ox, oy) != (0, 0):
            d.line([px, py, px + ox, py + oy], fill=RED, width=1)
        px, py = px + ox, py + oy
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=CARD, width=1)
        f = F(SANSB, 9)
        t = str(num)
        d.text((px - tw(d, t, f) / 2, py - 5), t, font=f, fill=CARD)
    # Clipper star above the Atlantic
    sx = x + (-30 + 180) / 360 * w
    sy = y + (75 - 52) / 135 * h
    r = 7
    pts = []
    for i in range(10):
        ang = -90 + i * 36
        rr = r if i % 2 == 0 else r * 0.45
        import math
        pts.append((sx + rr * math.cos(math.radians(ang)),
                    sy + rr * math.sin(math.radians(ang))))
    d.polygon(pts, fill=GOLD, outline=(120, 90, 10))


# ---------------------------------------------------------------- data
# 13 scenes: (num, kicker, headline, deck/body, ribbon, sources, chip, fn)
# Wording below is written fresh here; facts come from the team's verified
# 3 Dec bank. Every headline carries a concrete number.
LEADS = [
    (1, "UKRAINE · WAR",
     "Drone strike hits Kyiv's Oasis mall, killing 5",
     "A Russian drone hit the Oasis mall minutes after an all-clear; "
     "four died there, one elsewhere in Kyiv.",
     "The toll rose from four overnight; 31 hurt and 19 in hospital as "
     "the war reaches deeper into civilian life.",
     "5 KILLED", "KYIV POST · KCMA", "CONFIRMED", scene_kyiv),
    (2, "GLOBAL · CLIMATE",
     "November averages +2.05°C — first month past 2°C",
     "Copernicus put November at 2.05°C above the pre-industrial line — "
     "the first month ever past 2°C.",
     "Eleven bars, 2015–2026, climb past the 2°C line in November.",
     "+2.05°C", "COPERNICUS · AFP", "CONFIRMED", scene_climate),
    (3, "INDIA · PARLIAMENT",
     "India's 850-seat plan advances; states to ratify",
     "The upper house backed growing the lower house to 850 seats; state "
     "ratification is still pending.",
     "Redrawing the house to 850 seats reshapes who speaks for 1.4 billion "
     "Indians.",
     "850 SEATS", "PTI · REUTERS", "CONFIRMED", scene_india),
]

GRID = [
    (4, "WASHINGTON · JOBS",
     "US jobless claims fall to lowest since 1969",
     "Initial claims fell 10,000 to 181,000 in the week to 28 Nov; the "
     "4-week average is 194,000.",
     "SINCE 1969", "US LABOR · AP", "OFFICIAL", scene_jobless),
    (5, "BRUSSELS · EUROPE",
     "EU curbs Russian visas in 8 steps",
     "Visa rules for Russians tightened in eight steps.",
     "8 STEPS", "REUTERS · AP", "CONFIRMED", scene_visa),
    (6, "WASHINGTON · CHIPS",
     "Huang grilled 12 hours in Senate chip hearing",
     "Nvidia's top lawyer contradicted Huang on chip sales to China, "
     "lawmakers say.",
     "SENATE HEARING", "REUTERS · AP", "REPORTED", scene_nvidia),
    (7, "GAZA · HUMANITARIAN",
     "Winter storm swamps 67 Gaza tent camps",
     "Rain drowned shelters at 67 sites; 4,902 families are soaked.",
     "4,902 FAMILIES", "OCHA · ANADOLU", "REPORTED", scene_gaza),
    (8, "KATHMANDU · NEPAL",
     "Nepal declares 3,915 flood missing dead",
     "3,292 Nepalis and 623 foreigners declared dead; families can seek "
     "compensation.",
     "3,915 DEAD", "AP · REUTERS", "REPORTED", scene_nepal),
    (9, "BEIJING · NORTH KOREA",
     "Kim wraps 3-day Beijing visit, heads home",
     "After three days in Beijing, Kim boarded his armoured train home "
     "via Tianjin.",
     "VISIT ENDS", "REUTERS · AP", "CONFIRMED", scene_kim),
    (10, "BUKAVU · DR CONGO",
     "1,725 cross into Burundi from South Kivu",
     "1,725 fled the IRC route into Burundi; the ICRC is tracking the "
     "arrivals.",
     "1,725 IN 72H", "IRC · ICRC", "REPORTED", scene_congo),
    (11, "BRASÍLIA · BRAZIL",
     "Congress enacts security Amendment 142/2026",
     "Amendment 142/2026 sets up integrated policing against gang bosses.",
     "ENACTED", "REUTERS · AP", "CONFIRMED", scene_brazil),
    (12, "MACKAY · AUSTRALIA",
     "M5.3 quake off Mackay felt along 1,100 km",
     "497 felt reports from Townsville to Gladstone; no tsunami threat, "
     "officials say.",
     "M5.3", "ABC · REUTERS", "CONFIRMED", scene_quake),
    (13, "SPACE · NASA",
     "Europa Clipper swings by Earth at 20:14 UTC",
     "Clipper passed ±3,200 km off Africa with 9 instruments aboard; it "
     "arrives in 2030.",
     "20:14 UTC", "NASA · AP", "OFFICIAL", scene_clipper),
]

# 16 briefs: (category, one-line text, source). Top-1 set (bang-milidik,
# per Yuri v1.8) — this REPLACES the old ade-alam set. Order fixed.
BRIEFS = [
    ("CLIMATE", "El Niño strongest since 1950", "WMO"),
    ("SAUDI", "Houthi debris injures 4 in Riyadh", "AL-MONITOR"),
    ("EU·META", "EU blames Meta over AI scam ads; 6% fine", "EU COMM."),
    ("DENMARK", "Denmark 10th to join France nuclear pact", "REUTERS"),
    ("HAITI", "Troops retake Carrefour plant held 3 years", "WASH. POST"),
    ("US POLICY", "Trump signs bipartisan bill, 249–176", "GUARDIAN"),
    ("ARGENTINA", "BHP, Lundin approve $8.7B Vicuña copper project", "BHP"),
    ("OIL", "Brent falls 2.5% to $92.94", "RIGZONE"),
    ("MARKETS", "Nasdaq +0.3%, Dow −0.2% on Thursday", "NASDAQ"),
    ("JAPAN", "Yen breaks 161; US–Japan FX talks", "TREASURY"),
    ("ISRAEL", "Six MPs defect to back Eisenkot", "ANADOLU"),
    ("LEBANON", "Hezbollah fans clash in Beirut, 2nd night", "GUARDIAN"),
    ("IRAN", "Guards claim 1 tanker mined; US doubts", "REUTERS · CLAIM"),
    ("MALAYSIA", "Court frees Muhyiddin of 1 sedition charge", "THE STAR"),
    ("ETHIOPIA", "MPs back presidency overhaul; 11 regions", "WASH. POST"),
    ("CHESS", "Sindarov leads 5–3 after Game 8 draw", "FIDE"),
]

# v4: 29 stories only — the Tier B briefs (30–58) from v3 are removed.
# The 13 non-duplicate bang-milidik briefs now live in BRIEFS above.

# Numbers strip: (value, superscript ref, caption)
NUMBERS = [
    ("5", "1", "killed in Kyiv drone strikes"),
    ("+2.05°C", "2", "November global heat above pre-industrial"),
    ("550→850", "3", "seats in India's enlarged lower house"),
    ("181,000", "4", "US jobless claims — lowest since 1969"),
    ("4,902", "7", "Gaza families hit by winter flooding"),
    ("3,915", "8", "Nepal flood missing declared dead"),
]


# ---------------------------------------------------------------- layout

def section_masthead(d, x, y, w):
    """Navy masthead band + red rule. Returns bottom y."""
    h = 100
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    # name line + counts line
    f_name = F(SANSB, 12)
    f_cnt = F(SANS, 11)
    d.text((x + 12, y + 8), "THE WORLD IN ONE DAY", font=f_name, fill=CARD)
    cnt = ("29 SOURCED STORIES · 13 DRAWN SCENES · 16 IN BRIEF · "
           "13 REGIONS · ALL TIMES UTC")
    d.text((x + w - 12 - tw(d, cnt, f_cnt), y + 9), cnt, font=f_cnt,
           fill=(200, 208, 220))
    # giant serif date title
    f_title = F(SERIFB, 48)
    d.text((x + 12, y + 24), "Thursday 3 December 2026", font=f_title,
           fill=CARD)
    # sub-line: the three leads + Clipper
    f_sub = F(SANS, 11)
    sub = ("Kyiv mall strike kills five · November crosses the 2°C mark · "
           "India 850-seat plan advances · Europa Clipper flies past Earth")
    d.text((x + 12, y + 80), sub, font=f_sub, fill=(190, 198, 212))
    d.rectangle([x, y + h, x + w, y + h + 4], fill=RED)
    return y + h + 4


def section_ticker(d, x, y, w):
    """Black ticker band, auto-fitted. Returns bottom y."""
    h = 22
    d.rectangle([x, y, x + w, y + h], fill=DARK)
    text = ("+++  KYIV MALL STRIKE KILLS 5  +++  NOVEMBER +2.05°C  +++  "
            "INDIA 850-SEAT PLAN  +++  US JOBLESS 181,000  +++  NEPAL "
            "FLOOD 3,915  +++  29 STORIES · 13 REGIONS  +++  CLIPPER "
            "20:14 UTC  +++")
    f = fit_font(d, text, SANSB, 12, w - 16)
    d.text((x + (w - tw(d, text, f)) / 2, y + 3), text, font=f, fill=CARD)
    return y + h


def section_numbers(d, x, y, w):
    """THURSDAY IN NUMBERS: 6 stats with superscript story refs."""
    h = 48
    # title block (two lines, left)
    f_t = F(SANSB, 12)
    d.text((x + 4, y + 6), "THURSDAY", font=f_t, fill=RED)
    d.text((x + 4, y + 22), "IN NUMBERS", font=f_t, fill=RED)
    x0 = x + 118
    col_w = (w - 118) / 6
    for i, (val, ref, cap) in enumerate(NUMBERS):
        cx = x0 + i * col_w
        if i:
            d.line([cx - 4, y + 5, cx - 4, y + h - 5], fill=LGREY, width=1)
        f_v = fit_font(d, val, DEJAB, 22, col_w - 22)
        d.text((cx + 4, y + 2), val, font=f_v, fill=INK)
        f_r = F(SANSB, 10)
        d.text((cx + 4 + tw(d, val, f_v) + 2, y + 2), ref, font=f_r, fill=RED)
        f_c = F(SANS, 9)
        for j, ln in enumerate(wrap(d, cap, f_c, col_w - 10)):
            d.text((cx + 4, y + 27 + j * 11), ln, font=f_c, fill=GREY)
    d.line([x, y + h, x + w, y + h], fill=LGREY, width=1)
    return y + h


def section_utc(d, x, y, w):
    """THURSDAY IN UTC: timeline strip under the numbers strip. Only
    timed events with a verified UTC hour are shown: 12:14 KMVA confirms
    the Kyiv toll at 5; 13:30 the weekly US jobless claims release
    (8:30 ET); 20:14 the Clipper flyby. Returns bottom y."""
    h = 24
    d.rectangle([x, y, x + w, y + h], fill=(232, 236, 242))
    f_h = F(SANSB, 10)
    head = "THURSDAY IN UTC"
    d.text((x + 8, y + 5), head, font=f_h, fill=RED)
    f_t = F(SANS, 10)
    items = [("12:14", "KMVA confirms Kyiv toll 5"),
             ("13:30", "US jobless 181,000 released"),
             ("20:14", "Clipper flies past Earth")]
    tx = x + 8 + tw(d, head, f_h) + 18
    f_b = F(SANSB, 10)
    for i, (tm, ev) in enumerate(items):
        d.text((tx, y + 5), tm, font=f_b, fill=NAVY)
        tx += tw(d, tm, f_b) + 5
        d.text((tx, y + 5), ev, font=f_t, fill=INK)
        tx += tw(d, ev, f_t)
        if i < len(items) - 1:
            d.text((tx, y + 5), "  ·  ", font=f_t, fill=GREY)
            tx += tw(d, "  ·  ", f_t)
    d.line([x, y + h, x + w, y + h], fill=LGREY, width=1)
    return y + h


def lead_card(img, d, x, y, w, h, item):
    """One lead card: scene + badge + ribbon + kicker + headline + body +
    WHY IT MATTERS + sources/chip."""
    num, kicker, headline, body, why, ribbon_t, sources, chip_t, fn = item
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LGREY, width=1)
    sh = 68
    img.paste(_scene_box(w - 2, sh, fn), (x + 1, y + 1))
    badge(d, x + 18, y + 18, num, r=13)
    ribbon(d, x + w - 6, y + 8, ribbon_t, h=18, font_size=10)
    cy = y + sh + 6
    f_k = F(SANSB, 10)
    d.text((x + 10, cy), kicker, font=f_k, fill=RED)
    cy += 14
    f_h = F(SERIFB, 19)
    for ln in wrap(d, headline, f_h, w - 20)[:2]:
        d.text((x + 10, cy), ln, font=f_h, fill=INK)
        cy += 21
    cy += 1
    f_b = F(SANS, 11)
    for ln in wrap(d, body, f_b, w - 20)[:2]:
        d.text((x + 10, cy), ln, font=f_b, fill=(50, 50, 50))
        cy += 13
    cy += 2
    f_w = F(SERIFI, 11)
    why_lines = wrap(d, "WHY IT MATTERS: " + why, f_w, w - 20)[:2]
    for ln in why_lines:
        d.text((x + 10, cy), ln, font=f_w, fill=(90, 40, 40))
        cy += 13
    # footer: sources left, chip right — every source line carries the
    # "3 Dec ·" prefix (top-1 grammar).
    f_s = F(SANS, 9)
    d.text((x + 10, y + h - 20), "3 Dec · " + sources, font=f_s, fill=GREY)
    chip(d, x + w - 10, y + h - 22, chip_t, h=15, font_size=8)
    return y + h


def grid_card(img, d, x, y, w, h, item):
    """One 5x2 grid card: scene + badge + ribbon + kicker + headline +
    deck + sources/chip."""
    num, kicker, headline, deck, ribbon_t, sources, chip_t, fn = item
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LGREY, width=1)
    sh = 40
    img.paste(_scene_box(w - 2, sh, fn), (x + 1, y + 1))
    badge(d, x + 15, y + 15, num, r=10)
    ribbon(d, x + w - 4, y + 6, ribbon_t, h=15, font_size=8)
    cy = y + sh + 5
    f_k = F(SANSB, 9)
    d.text((x + 8, cy), kicker, font=f_k, fill=RED)
    cy += 12
    f_h = F(SERIFB, 13)
    for ln in wrap(d, headline, f_h, w - 16)[:2]:
        d.text((x + 8, cy), ln, font=f_h, fill=INK)
        cy += 14
    cy += 1
    f_d = F(SANS, 9)
    _ds = 9.0
    while len(wrap(d, deck, f_d, w - 16)) > 2 and _ds > 7.5:
        _ds -= 0.5
        f_d = F(SANS, _ds)
    for ln in wrap(d, deck, f_d, w - 16)[:2]:
        d.text((x + 8, cy), ln, font=f_d, fill=(60, 60, 60))
        cy += 11
    f_s = F(SANS, 8)
    d.text((x + 8, y + h - 16), "3 Dec · " + sources, font=f_s, fill=GREY)
    chip(d, x + w - 8, y + h - 18, chip_t, h=13, font_size=7)
    return y + h


def _brief_grid(d, x, y, w, h, briefs, start_num, ncols, title, right_label,
                font_start=10.0, font_min=8.0, badge_r=8):
    """Title + numbered brief rows in ncols columns. Rows are single-line;
    font shrinks before ever truncating, so the full brief text shows."""
    f_t = F(SANSB, 11)
    d.text((x, y), title, font=f_t, fill=INK)
    d.text((x + w - tw(d, right_label, f_t), y), right_label, font=f_t,
           fill=RED)
    nrows = (len(briefs) + ncols - 1) // ncols
    col_w = (w - (ncols - 1) * 16) / ncols
    row_h = (h - 22) / nrows
    f_cat = F(SANSB, 9)
    f_src = F(SANS, 8)
    for i, (cat, text, src) in enumerate(briefs):
        col = i // nrows
        row = i % nrows
        bx = x + col * (col_w + 16)
        by = y + 20 + row * row_h
        badge(d, bx + badge_r, by + 5, start_num + i, r=badge_r)
        tx = bx + 2 * badge_r + 4
        d.text((tx, by), cat, font=f_cat, fill=RED)
        cat_w = tw(d, cat, f_cat)
        # every brief source carries the "3 Dec ·" prefix (top-1 grammar)
        src = "3 Dec · " + src
        src_w = tw(d, src, f_src)
        avail = col_w - (tx - bx) - cat_w - 8 - src_w - 6
        f_t2 = F(SANS, font_start)
        _bs = float(font_start)
        while tw(d, text, f_t2) > avail and _bs > font_min:
            _bs -= 0.5
            f_t2 = F(SANS, _bs)
        d.text((tx + cat_w + 6, by), text, font=f_t2, fill=INK)
        d.text((bx + col_w - src_w, by + 1), src, font=f_src, fill=GREY)
    return y + h


def section_bottom_a(d, x, y, w, h):
    """Bottom tier: pin map (left) + ALSO 16 briefs (right, bang-milidik
    set). Map narrowed so the ALSO columns have room for the "3 Dec ·"
    source prefix; brief font may shrink to 7.5 before truncating."""
    mw = 292
    f_t = F(SANSB, 11)
    d.text((x, y), "THE DAY ON THE MAP", font=f_t, fill=INK)
    pins_txt = "PINS 1–13"
    d.text((x + mw - tw(d, pins_txt, f_t), y), pins_txt, font=f_t, fill=RED)
    my = y + 18
    mh = h - 40
    draw_map(d, x, my, mw, mh)
    f_c = F(SANS, 9)
    cap = ("Pins match stories 1–13. Pin 2 is the global climate story. "
           "The star marks the Clipper flyby, high above the Atlantic.")
    cy = my + mh + 4
    for ln in wrap(d, cap, f_c, mw):
        d.text((x, cy), ln, font=f_c, fill=GREY)
        cy += 11
    ax = x + mw + 12
    aw = w - mw - 12
    _brief_grid(d, ax, y, aw, h, BRIEFS, 14, 2,
                "ALSO ON THURSDAY 3 DECEMBER",
                "16 MORE STORIES · ALL SOURCED",
                font_start=10.0, font_min=7.5)
    return y + h


def section_datecheck(d, x, y, w):
    """Orange DATE CHECK band: every item carries its own date, so
    nothing stale is counted as 3 December news. One row. Returns
    bottom y."""
    h = 28
    d.rectangle([x, y, x + w, y + h], fill=(214, 96, 24))
    f_h = F(SANSB, 10)
    head = "DATE CHECK — NOT 3 DECEMBER: "
    head_w = tw(d, head, f_h)
    d.text((x + 8, y + 7), head, font=f_h, fill=(255, 255, 255))
    f_t = F(SANS, 10)
    txt = ("29 Nov Spain vote · 30 Nov Duterte trial · 1 Dec Estonia "
           "crossings shut · 2 Dec Kyiv blast · MLB lockout — none of "
           "these is 3 December.")
    d.text((x + 8 + head_w, y + 7), txt, font=f_t, fill=(255, 255, 255))
    return y + h


def section_excluded(d, x, y, w):
    """Separate EXCLUDED strip (red outline): items that look like 3 Dec
    news but are not — none of them appears as a story on this page.
    One row. Returns bottom y."""
    h = 26
    d.rectangle([x, y, x + w, y + h], outline=RED, width=2)
    f_h = F(SANSB, 10)
    head = "EXCLUDED — "
    head_w = tw(d, head, f_h)
    d.text((x + 8, y + 6), head, font=f_h, fill=RED)
    f_t = F(SANS, 10)
    txt = ("Ituri ~50,000 since 19 Nov · Sri Lanka 355 flood dead, "
           "Dec 2025 · IRGC 5-tanker claim, 1 Dec — none of these is "
           "3 December.")
    d.text((x + 8 + head_w, y + 6), txt, font=f_t, fill=INK)
    return y + h


def section_footer(d, x, y, w):
    """Anchoring line + drawn note + status legend."""
    f_a = F(SANS, 10)
    line1 = ("All stories above are anchored to Thursday 3 December 2026, UTC. "
             "Scenes are drawn, not photographs. 29 stories, 13 regions.")
    d.text((x, y), line1, font=f_a, fill=INK)
    f_l = F(SANSB, 9)
    line2 = ("CONFIRMED 2+ OUTLETS  ·  OFFICIAL AGENCY / DATA  ·  REPORTED "
             "AID / LOCAL TALLY  ·  TONIGHT SPACE EVENT")
    d.text((x, y + 12), line2, font=f_l, fill=GREY)
    return y + 22


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x, w = 8, W - 16
    y = 8
    y = section_masthead(d, x, y, w)
    y += 4
    y = section_ticker(d, x, y, w)
    y += 4
    y = section_numbers(d, x, y, w)
    y += 4
    y = section_utc(d, x, y, w)
    y += 6
    # lead row: Kyiv widest (344), Climate 312, India 312
    lead_y = y
    lead_h = 212
    widths = [344, 312, 312]
    lx = x
    for item, lw in zip(LEADS, widths):
        lead_card(img, d, lx, lead_y, lw, lead_h, item)
        lx += lw + 8
    y = lead_y + lead_h + 8
    # grid: 5 cols x 2 rows
    grid_y = y
    gw = (w - 4 * 7) // 5
    gh = 130
    for i, item in enumerate(GRID):
        col, row = i % 5, i // 5
        gx = x + col * (gw + 7)
        gy = grid_y + row * (gh + 6)
        grid_card(img, d, gx, gy, gw, gh, item)
    y = grid_y + 2 * gh + 6 + 8
    y = section_bottom_a(d, x, y, w, 214)
    y += 6
    y = section_datecheck(d, x, y, w)
    y += 4
    y = section_excluded(d, x, y, w)
    y += 4
    y = section_footer(d, x, y, w)
    total = len(LEADS) + len(GRID) + len(BRIEFS)
    print("render: bottom y =", y, "| stories:", total, "=", len(LEADS),
          "leads +", len(GRID), "grid +", len(BRIEFS), "briefs")
    img.save(OUT, "PNG")
    return OUT


if __name__ == "__main__":
    print(render())
