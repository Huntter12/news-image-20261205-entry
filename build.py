"""Render the 5 December 2026 front page, v6 (Pillow, deterministic).

v6 H6: keep v5's winning system EXACTLY (H2 numbered date-first layout +
v4's verified 44-story pool) and close the visual-density gap to the top
pages with drawn content only: (a) small drawn scenes for briefs 7-12 in
a strip at the top of the briefs block, (b) deeper rendering of the 6
lead scenes (more figures, background, atmosphere — same compositions),
(c) one extra drawn element that fits without crowding: a compass rose +
faint graticule on the map. Geometric price, explicit: map block
120->112, gap after it 8->4, lead scenes 132->124 (cards 252->244),
freeing the 20px the briefs scene strip needs. Briefs 13-44 keep their
3-column 15px-row layout exactly. No WHY IT MATTERS anywhere, no
3-big-leads, no 8-mid grid. Drawn from the verified stories in
stories.md; no new facts, no copied wording.

Run:  python3 build.py            (writes ./entry.png)
      MAKEFUN_OUTPUT_DIR=out python3 main.py   (copies entry.png to out/)
"""

import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.environ.get("BUILD_OUT", "entry.png")

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

NAVY = (13, 32, 66)
NAVY2 = (24, 52, 96)
INK = (18, 18, 20)
PAPER = (250, 247, 238)
PAPER2 = (242, 236, 224)
RULE = (150, 140, 120)
RED = (178, 34, 34)
RED2 = (205, 60, 50)
GOLD = (176, 132, 40)
TEAL = (18, 110, 110)
GREY = (90, 88, 82)
OCEAN = (214, 230, 238)
LAND = (196, 205, 190)


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def fit(draw, s, fpath, size, max_w, min_size=9):
    """Largest font size (<= size) at which s fits max_w on one line."""
    while size > min_size:
        f = font(fpath, size)
        if draw.textlength(s, font=f) <= max_w:
            return f
        size -= 1
    return font(fpath, min_size)


def centre(draw, x0, x1, y, s, f, fill):
    w = draw.textlength(s, font=f)
    draw.text(((x0 + x1 - w) / 2, y), s, font=f, fill=fill)


def wrap(draw, s, f, max_w):
    """Greedy word wrap; returns list of lines."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def kicker(draw, x, y, s, fill=RED):
    f = font(SANS_B, 11)
    draw.text((x, y), s.upper(), font=f, fill=fill)
    return y + 15


def num_badge(d, x, y, n):
    """Big red number badge on a scene corner (story number)."""
    r = 13
    d.ellipse([x - r, y - r, x + r, y + r], fill=RED,
              outline=(255, 255, 255), width=2)
    f = font(SANS_B, 13)
    s = str(n)
    tw = d.textlength(s, font=f)
    d.text((x - tw / 2, y - 9), s, font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- scenes

def scene_gambia(d, x, y, w, h):
    """Polling station: ballot box with Gambian stripes, voters queuing.

    v6: deeper rendering — clouds, five voters, queue rope + posts,
    ground shadow under the box, a second sun glow."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 238))
    # sun + glow
    d.ellipse([x + w - 66, y - 2, x + w - 8, y + 56], fill=(245, 214, 120))
    d.ellipse([x + w - 58, y + 6, x + w - 16, y + 48], fill=(250, 226, 140))
    # clouds
    d.ellipse([x + 14, y + 8, x + 66, y + 24], fill=(238, 244, 248))
    d.ellipse([x + 44, y + 4, x + 92, y + 18], fill=(242, 246, 250))
    # Gambian flag stripes across the top
    for i, c in enumerate([(206, 17, 38), (12, 35, 64), (0, 122, 61)]):
        d.rectangle([x, y + i * 5, x + w, y + i * 5 + 5], fill=c)
    # ground + shadow under the box
    d.rectangle([x, y + h - 20, x + w, y + h], fill=(196, 178, 140))
    d.rectangle([x, y + h - 20, x + w, y + h - 17], fill=(176, 156, 118))
    # ballot box, centre-left (v6 fix: box ends h-22 so its bottom edge
    # no longer strikes through the "1,146,474 VOTERS" line below it)
    bx0, by0, bx1, by1 = x + 96, y + 28, x + 206, y + h - 22
    d.rectangle([bx0 - 6, by1, bx1 + 6, by1 + 4], fill=(150, 132, 100))
    d.rectangle([bx0, by0, bx1, by1], fill=(245, 242, 232),
                outline=(90, 80, 60), width=3)
    for i, c in enumerate([(206, 17, 38), (12, 35, 64), (0, 122, 61)]):
        d.rectangle([bx0 + 8, by0 + 8 + i * 8, bx1 - 8,
                     by0 + 8 + (i + 1) * 8 - 1], fill=c)
    d.rectangle([bx0 + 38, by0 - 6, bx0 + 72, by0 + 2], fill=(40, 40, 40))
    f = font(SANS_B, 13)
    s = "VOTE"
    tw = d.textlength(s, font=f)
    d.text((bx0 + (bx1 - bx0 - tw) / 2, by1 - 19), s, font=f, fill=(30, 30, 30))
    # voters queuing, right — five now, behind a rope barrier
    for i, (vx, c) in enumerate([(212, (178, 34, 34)), (233, (24, 90, 160)),
                                 (254, (0, 122, 61)), (275, (210, 130, 30)),
                                 (296, (120, 60, 140))]):
        d.ellipse([x + vx, y + 50, x + vx + 15, y + 65], fill=(60, 45, 35))
        d.rectangle([x + vx - 2, y + 65, x + vx + 17, y + h - 20], fill=c)
    # rope barrier in front of the queue
    d.line([x + 206, y + h - 44, x + w - 8, y + h - 44], fill=(90, 70, 50),
           width=2)
    for px in (210, 256, 302):
        d.line([x + px, y + h - 44, x + px, y + h - 20], fill=(90, 70, 50),
               width=3)
    f2 = font(SANS_B, 12)
    d.text((x + 12, y + h - 16), "1,146,474 VOTERS", font=f2, fill=(20, 40, 70))


def scene_reko(d, x, y, w, h):
    """v6: deeper rendering — snow on both peaks, ore pile, second
    truck, dust, birds, more headframe bracing."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 196, 130))
    d.ellipse([x + w - 62, y + 8, x + w - 14, y + 56], fill=(245, 214, 120))
    # birds
    for bx, by in [(216, 32), (240, 20)]:
        d.line([x + bx, y + by, x + bx + 6, y + by - 4], fill=(90, 70, 50),
               width=2)
        d.line([x + bx + 6, y + by - 4, x + bx + 12, y + by], fill=(90, 70, 50),
               width=2)
    # mountains: right slope ends clear of the truck zone
    d.polygon([(x, y + h), (x + 60, y + 55), (x + 130, y + h)], fill=(170, 120, 70))
    d.polygon([(x + 36, y + 78), (x + 60, y + 55), (x + 82, y + 76)],
              fill=(250, 244, 230))
    d.polygon([(x + 90, y + h), (x + 180, y + 30), (x + 250, y + h)],
              fill=(150, 100, 55))
    d.polygon([(x + 150, y + 62), (x + 180, y + 30), (x + 205, y + 60)],
              fill=(250, 244, 230))
    # mine headframe, left — with cross-bracing
    d.line([x + 46, y + h - 8, x + 66, y + 58], fill=(60, 45, 30), width=4)
    d.line([x + 86, y + h - 8, x + 66, y + 58], fill=(60, 45, 30), width=4)
    d.line([x + 46, y + h - 8, x + 86, y + h - 8], fill=(60, 45, 30), width=4)
    d.line([x + 52, y + h - 26, x + 80, y + h - 26], fill=(60, 45, 30), width=3)
    d.ellipse([x + 58, y + 48, x + 74, y + 64], fill=(60, 45, 30))
    # ore pile beside the headframe
    d.polygon([(x + 96, y + h - 26), (x + 122, y + h - 52),
               (x + 148, y + h - 26)], fill=(140, 105, 60))
    d.polygon([(x + 112, y + h - 40), (x + 122, y + h - 52),
               (x + 132, y + h - 40)], fill=(190, 160, 110))
    # flat foreground ground strip, then the haul trucks fully on it
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(120, 82, 45))
    d.rectangle([x + 218, y + h - 58, x + 306, y + h - 30], fill=(200, 90, 40))
    d.rectangle([x + 272, y + h - 76, x + 306, y + h - 58], fill=(170, 70, 30))
    d.rectangle([x + 278, y + h - 72, x + 300, y + h - 62], fill=(180, 220, 235))
    d.ellipse([x + 230, y + h - 30, x + 250, y + h - 12], fill=(30, 30, 30))
    d.ellipse([x + 276, y + h - 30, x + 296, y + h - 12], fill=(30, 30, 30))
    # second, smaller truck in the distance + dust puffs
    d.rectangle([x + 158, y + h - 44, x + 196, y + h - 28], fill=(170, 80, 40))
    d.rectangle([x + 178, y + h - 56, x + 196, y + h - 44], fill=(150, 65, 30))
    d.ellipse([x + 164, y + h - 28, x + 176, y + h - 16], fill=(30, 30, 30))
    d.ellipse([x + 184, y + h - 28, x + 194, y + h - 16], fill=(30, 30, 30))
    d.ellipse([x + 148, y + h - 52, x + 162, y + h - 42], fill=(220, 190, 150))
    d.ellipse([x + 200, y + h - 60, x + 212, y + h - 50], fill=(220, 190, 150))
    f = font(SANS_B, 13)
    d.text((x + 34, y + 6), "REKO DIQ, BALOCHISTAN", font=f, fill=(70, 45, 20))


def scene_forthood(d, x, y, w, h):
    """Fort Hood gate, drawn relative to h (v4 fix for the sparse sky).

    v6: deeper rendering — sun, two trees, second building behind
    the guardhouse."""
    d.rectangle([x, y, x + w, y + h], fill=(168, 190, 214))
    # sun, top right
    d.ellipse([x + w - 104, y + 4, x + w - 72, y + 36], fill=(245, 224, 130))
    # sky + clouds
    d.ellipse([x + 20, y + 10, x + 90, y + 32], fill=(235, 240, 245))
    d.ellipse([x + 60, y + 6, x + 130, y + 28], fill=(240, 244, 248))
    # flag pole + US flag (schematic)
    d.line([x + 30, y + 16, x + 30, y + h - 8], fill=(60, 60, 60), width=3)
    d.rectangle([x + 30, y + 18, x + 96, y + 52], fill=(178, 34, 52))
    for sy in range(y + 24, y + 50, 9):
        d.rectangle([x + 30, sy, x + 96, sy + 3], fill=(255, 255, 255))
    d.rectangle([x + 30, y + 18, x + 58, y + 38], fill=(30, 50, 110))
    # second building behind the guardhouse
    d.rectangle([x + 150, y + 66, x + 196, y + h - 10], fill=(130, 120, 105))
    d.rectangle([x + 158, y + 74, x + 168, y + 88], fill=(200, 210, 220))
    d.rectangle([x + 176, y + 74, x + 186, y + 88], fill=(200, 210, 220))
    # trees flanking the gate
    for tx in (100, 236):
        d.rectangle([x + tx, y + h - 40, x + tx + 6, y + h - 10],
                    fill=(90, 60, 40), width=1)
        d.ellipse([x + tx - 10, y + h - 62, x + tx + 16, y + h - 36],
                  fill=(40, 110, 60))
    # ground strip + guardhouse fill the empty middle
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(140, 148, 158))
    d.rectangle([x + 108, y + 56, x + 146, y + h - 10], fill=(150, 140, 120))
    d.polygon([(x + 108, y + 56), (x + 127, y + 44), (x + 146, y + 56)],
              fill=(120, 40, 40))
    d.rectangle([x + 122, y + 66, x + 136, y + h - 10], fill=(60, 55, 45))
    # base gate
    gy = y + h - 34
    d.rectangle([x + 150, gy, x + w - 16, y + h - 6], fill=(190, 180, 160))
    d.rectangle([x + 162, gy + 8, x + w - 28, y + h - 6], fill=(120, 110, 95))
    d.text((x + 168, gy + 11), "FORT HOOD", font=font(SANS_B, 13),
           fill=(240, 235, 220))
    # clock badge
    cx, cy, r = x + w - 52, y + 34, 24
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
              outline=(30, 30, 30), width=2)
    d.line([cx, cy, cx, cy - 14], fill=(30, 30, 30), width=2)
    d.line([cx, cy, cx + 10, cy + 5], fill=(30, 30, 30), width=2)
    f = font(SANS_B, 13)
    d.text((x + 8, y + h - 20), "1 P.M. CT", font=f, fill=(20, 30, 55))


def scene_sarov(d, x, y, w, h):
    """v6: deeper rendering — annex building left, chimney + smoke,
    taller lit windows, all inside the scene (v5's windows spilled
    12px below the scene onto the kicker — fixed here)."""
    d.rectangle([x, y, x + w, y + h], fill=(52, 58, 74))
    # stars (clear of the title text, which spans x+34..x+144)
    for sx, sy in [(24, 12), (216, 8), (290, 10), (268, 20)]:
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3],
                  fill=(220, 220, 200))
    # annex building, left
    d.rectangle([x + 8, y + 68, x + 92, y + h - 2], fill=(100, 104, 114))
    d.rectangle([x + 8, y + 68, x + 92, y + 76], fill=(80, 84, 94))
    for wx in range(x + 16, x + 84, 18):
        d.rectangle([wx, y + 79, wx + 10, y + 86], fill=(200, 180, 90))
    # chimney + smoke column, right
    d.rectangle([x + w - 34, y + 30, x + w - 22, y + h - 2],
                fill=(90, 94, 104))
    d.rectangle([x + w - 36, y + 26, x + w - 20, y + 32], fill=(70, 74, 84))
    d.ellipse([x + w - 40, y + 8, x + w - 16, y + 26], fill=(190, 190, 190))
    d.ellipse([x + w - 48, y + 0, x + w - 24, y + 14], fill=(170, 170, 170))
    # facility block
    d.rectangle([x + 96, y + 52, x + w - 18, y + h - 2],
                fill=(120, 124, 132))
    d.rectangle([x + 96, y + 52, x + w - 18, y + 62], fill=(90, 94, 104))
    for wx in range(x + 108, x + w - 30, 26):
        d.rectangle([wx, y + 66, wx + 14, y + 82], fill=(250, 220, 90))
    # flame burst
    cx, cy = x + w // 2, y + 44
    d.polygon([(cx - 46, cy + 22), (cx - 30, cy - 6), (cx - 14, cy + 12),
               (cx, cy - 26), (cx + 14, cy + 10), (cx + 30, cy - 8),
               (cx + 46, cy + 22)], fill=(240, 120, 30))
    d.polygon([(cx - 24, cy + 22), (cx - 12, cy + 2), (cx, cy + 16),
               (cx + 12, cy + 0), (cx + 24, cy + 22)], fill=(250, 200, 60))
    # smoke (kept below the title line, which ends at y+19)
    d.ellipse([cx - 58, cy - 22, cx - 22, cy - 4], fill=(200, 200, 200))
    d.ellipse([cx + 6, cy - 44, cx + 48, cy - 12], fill=(180, 180, 180))
    f = font(SANS_B, 13)
    d.text((x + 34, y + 6), "SAROV, RUSSIA", font=f, fill=(255, 255, 255))


def scene_spicejet(d, x, y, w, h):
    """Grounded airliner on the tarmac under a red halt sign.

    v6: deeper rendering — terminal building with windows, clouds,
    runway dashes, service vehicle, second distant tail."""
    d.rectangle([x, y, x + w, y + h], fill=(186, 214, 228))
    d.ellipse([x + w - 52, y + 6, x + w - 16, y + 42], fill=(245, 224, 130))
    # clouds
    d.ellipse([x + 12, y + 6, x + 58, y + 20], fill=(235, 242, 248))
    d.ellipse([x + 40, y + 2, x + 84, y + 14], fill=(240, 245, 250))
    # terminal building, left — behind the fuselage
    d.rectangle([x + 8, y + 52, x + 96, y + h - 16], fill=(150, 160, 175))
    d.rectangle([x + 8, y + 52, x + 96, y + 60], fill=(120, 130, 148))
    for wy in range(y + 66, y + h - 22, 10):
        for wx in (16, 36, 56, 76):
            d.rectangle([x + wx, wy, x + wx + 12, wy + 6],
                        fill=(200, 215, 230))
    # tarmac
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(90, 96, 104))
    # runway dashes
    for rx in range(x + 110, x + w - 20, 26):
        d.rectangle([rx, y + h - 9, rx + 14, y + h - 7], fill=(230, 230, 220))
    # fuselage
    d.ellipse([x + 18, y + 26, x + w - 60, y + 50], fill=(255, 255, 255))
    d.rectangle([x + 60, y + 26, x + w - 90, y + 50], fill=(255, 255, 255))
    d.rectangle([x + 60, y + 40, x + w - 90, y + 46], fill=(200, 30, 30))
    for wx in range(x + 70, x + w - 100, 16):
        d.rectangle([wx, y + 30, wx + 8, y + 36], fill=(40, 70, 110))
    # tail
    d.polygon([(x + w - 88, y + 26), (x + w - 64, y + 4),
               (x + w - 52, y + 4), (x + w - 66, y + 28)], fill=(200, 30, 30))
    # wing
    d.polygon([(x + 96, y + 46), (x + 128, y + h - 16),
               (x + 146, y + h - 16), (x + 122, y + 46)], fill=(210, 210, 210))
    # service vehicle under the wing
    d.rectangle([x + 150, y + h - 34, x + 176, y + h - 22], fill=(250, 200, 40))
    d.rectangle([x + 162, y + h - 40, x + 176, y + h - 34], fill=(220, 170, 30))
    d.ellipse([x + 154, y + h - 22, x + 162, y + h - 14], fill=(30, 30, 30))
    d.ellipse([x + 166, y + h - 22, x + 174, y + h - 14], fill=(30, 30, 30))
    # red halt sign, right
    cx, cy, r = x + w - 26, y + h - 34, 15
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(200, 30, 30),
              outline=(255, 255, 255), width=2)
    d.rectangle([cx - 9, cy - 2, cx + 9, cy + 2], fill=(255, 255, 255))


def scene_doha(d, x, y, w, h):
    """Doha skyline at dusk: towers, dome, flags.

    v6: deeper rendering — two more towers with lit windows, flag row,
    Corniche water strip with reflections, stars, dhow silhouette."""
    d.rectangle([x, y, x + w, y + h], fill=(250, 214, 150))
    d.ellipse([x + w - 56, y + 6, x + w - 14, y + 48], fill=(245, 190, 90))
    # stars in the dusk sky
    for sx, sy in [(60, 10), (70, 14), (140, 6), (200, 12)]:
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3],
                  fill=(255, 250, 220))
    # towers
    d.rectangle([x + 14, y + 22, x + 44, y + h - 12], fill=(90, 80, 100))
    d.polygon([(x + 14, y + 22), (x + 29, y + 8), (x + 44, y + 22)],
              fill=(70, 60, 85))
    for wy in range(y + 28, y + h - 16, 10):
        d.rectangle([x + 22, wy, x + 36, wy + 4], fill=(250, 210, 90))
    d.rectangle([x + 52, y + 34, x + 78, y + h - 12], fill=(120, 100, 110))
    for wy in range(y + 40, y + h - 16, 12):
        d.rectangle([x + 60, wy, x + 70, wy + 4], fill=(250, 210, 90))
    d.rectangle([x + 86, y + 16, x + 118, y + h - 12], fill=(60, 70, 95))
    for wy in range(y + 24, y + h - 16, 10):
        d.rectangle([x + 94, wy, x + 110, wy + 4], fill=(250, 210, 90))
    # dome hall, right — narrowed so the fourth tower shows
    d.rectangle([x + 130, y + 40, x + w - 58, y + h - 12], fill=(245, 240, 225))
    d.pieslice([x + 150, y + 22, x + 196, y + 52], 180, 360, fill=(24, 90, 160))
    d.line([x + 173, y + 14, x + 173, y + 22], fill=(24, 90, 160), width=2)
    d.rectangle([x + 138, y + 52, x + w - 58, y + 56], fill=(24, 90, 160))
    # slim fourth tower, right of the dome (in front of the sun)
    d.rectangle([x + w - 52, y + 30, x + w - 30, y + h - 12],
                fill=(80, 90, 115))
    for wy in range(y + 36, y + h - 16, 10):
        d.rectangle([x + w - 46, wy, x + w - 36, wy + 4],
                    fill=(250, 210, 90))
    # flag row on the dome hall
    for fx, fc in enumerate([(200, 90, 160), (178, 34, 34), (0, 122, 61)]):
        px = x + 140 + fx * 22
        d.line([px, y + 56, px, y + 68], fill=(60, 60, 60), width=2)
        d.rectangle([px, y + 56, px + 14, y + 64], fill=fc)
    # Corniche water strip + reflections at the bottom
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(70, 120, 150))
    for rx in range(x + 20, x + w - 20, 34):
        d.rectangle([rx, y + h - 8, rx + 18, y + h - 6], fill=(150, 200, 220))
    # dhow silhouette on the water
    d.polygon([(x + 236, y + h - 12), (x + 248, y + h - 26),
               (x + 260, y + h - 12)], fill=(40, 50, 70))

# ---------------------------------------------------------------- mini scenes
# Small drawn scenes for briefs 7-12 (H6a). Each is drawn at 158x42 in
# the briefs strip; captions (number + label + one line) sit below.

def mini_sydney(d, x, y, w, h):
    """Sydney fire bans: sun, flame, gum tree, dry grass."""
    d.rectangle([x, y, x + w, y + h], fill=(250, 180, 90))
    d.ellipse([x + w - 40, y + 2, x + w - 8, y + 34], fill=(250, 230, 120))
    # dry grass ground
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(200, 170, 90))
    # gum tree, left
    d.rectangle([x + 10, y + 12, x + 14, y + h - 12], fill=(90, 60, 40))
    d.ellipse([x + 2, y + 2, x + 24, y + 18], fill=(60, 120, 60))
    # flame tongues, centre
    cx = x + w // 2
    d.polygon([(cx - 22, y + h - 12), (cx - 14, y + 8), (cx - 6, y + h - 12),
               (cx + 2, y + 4), (cx + 10, y + h - 12), (cx + 18, y + 10),
               (cx + 26, y + h - 12)], fill=(240, 110, 20))
    d.polygon([(cx - 10, y + h - 12), (cx - 4, y + 18), (cx + 2, y + h - 12),
               (cx + 8, y + 20), (cx + 14, y + h - 12)], fill=(250, 200, 60))


def mini_bolivia(d, x, y, w, h):
    """Bolivia diesel strike: stopped bus, road blockade."""
    d.rectangle([x, y, x + w, y + h], fill=(190, 210, 225))
    # road
    d.rectangle([x, y + 22, x + w, y + h], fill=(90, 90, 95))
    for rx in range(x + 4, x + w - 8, 18):
        d.rectangle([rx, y + 31, rx + 10, y + 34], fill=(230, 230, 220))
    # stopped bus, left
    d.rectangle([x + 12, y + 6, x + 66, y + 24], fill=(30, 90, 160))
    for wx in range(x + 18, x + 62, 12):
        d.rectangle([wx, y + 10, wx + 8, y + 16], fill=(200, 220, 240))
    d.ellipse([x + 20, y + 24, x + 28, y + 30], fill=(30, 30, 30))
    d.ellipse([x + 50, y + 24, x + 58, y + 30], fill=(30, 30, 30))
    # blockade barrier + cones, right
    d.rectangle([x + 92, y + 24, x + w - 8, y + 30], fill=(230, 120, 20))
    for sx in range(x + 96, x + w - 12, 14):
        d.rectangle([sx, y + 24, sx + 7, y + 30], fill=(255, 255, 255))
    for cx0 in (x + 84, x + w - 18):
        d.polygon([(cx0, y + 18), (cx0 + 4, y + 30), (cx0 + 8, y + 18)],
                  fill=(230, 120, 20))
    f = font(SANS_B, 10)
    d.text((x + 96, y + 6), "DAY 6", font=f, fill=(120, 30, 20))


def mini_venezuela(d, x, y, w, h):
    """Venezuela: pilgrims at the Coromoto basilica."""
    d.rectangle([x, y, x + w, y + h], fill=(200, 225, 240))
    d.ellipse([x + w - 34, y + 2, x + w - 8, y + 26], fill=(250, 226, 140))
    # basilica: dome + hall
    d.rectangle([x + 52, y + 16, x + 112, y + h - 8], fill=(245, 240, 225))
    d.pieslice([x + 66, y + 4, x + 98, y + 22], 180, 360, fill=(24, 90, 160))
    d.line([x + 82, y + 0, x + 82, y + 6], fill=(24, 90, 160), width=2)
    d.rectangle([x + 76, y + 24, x + 88, y + h - 8], fill=(90, 70, 50))
    # pilgrims, bottom
    for i, (vx, c) in enumerate([(16, (178, 34, 34)), (30, (24, 90, 160)),
                                 (44, (0, 122, 61)), (120, (210, 130, 30)),
                                 (134, (120, 60, 140))]):
        d.ellipse([x + vx, y + h - 16, x + vx + 9, y + h - 8],
                  fill=(60, 45, 35))
        d.rectangle([x + vx - 1, y + h - 8, x + vx + 10, y + h],
                    fill=c)
    # small flags
    for fx, fc in enumerate([(200, 40, 40), (30, 80, 160)]):
        px = x + 118 + fx * 16
        d.line([px, y + 14, px, y + 26], fill=(60, 60, 60), width=1)
        d.rectangle([px, y + 14, px + 11, y + 20], fill=fc)


def mini_meloni(d, x, y, w, h):
    """Meloni at Atreju: Roman arches, tricolour, crowd."""
    d.rectangle([x, y, x + w, y + h], fill=(245, 220, 180))
    # tricolour stripes across the top
    for i, c in enumerate([(0, 140, 70), (255, 255, 255), (200, 40, 40)]):
        x0 = x + i * (w // 3)
        x1 = x + w if i == 2 else x + (i + 1) * (w // 3)
        d.rectangle([x0, y, x1, y + 5], fill=c)
    # Colosseum-style arched wall
    d.rectangle([x + 8, y + 12, x + w - 8, y + h - 8], fill=(180, 140, 90))
    d.rectangle([x + 8, y + 12, x + w - 8, y + 17], fill=(150, 110, 70))
    for ax in range(x + 16, x + w - 20, 24):
        d.rectangle([ax, y + 22, ax + 12, y + h - 8], fill=(90, 60, 40))
        d.pieslice([ax - 1, y + 16, ax + 13, y + 26], 180, 360,
                   fill=(90, 60, 40))
    # crowd dots at the base
    for i, c in enumerate([(178, 34, 34), (24, 90, 160), (0, 122, 61),
                           (210, 130, 30), (120, 60, 140)]):
        cx0 = x + 24 + i * 24
        d.ellipse([cx0, y + h - 8, cx0 + 7, y + h - 1], fill=c)


def mini_uefa(d, x, y, w, h):
    """UEFA deciders: pitch, goal, ball."""
    d.rectangle([x, y, x + w, y + h], fill=(40, 140, 70))
    # mowing stripes
    for sx in range(0, w, 32):
        d.rectangle([x + sx, y, x + sx + 16, y + h], fill=(50, 155, 80))
    # pitch lines
    d.line([x + w // 2, y, x + w // 2, y + h], fill=(255, 255, 255), width=2)
    d.ellipse([x + w // 2 - 16, y + h // 2 - 12, x + w // 2 + 16,
               y + h // 2 + 12], outline=(255, 255, 255), width=2)
    # goal, right
    d.rectangle([x + w - 30, y + 8, x + w - 6, y + h - 8], outline=(255, 255, 255),
                width=2)
    for gy in range(y + 10, y + h - 10, 6):
        d.line([x + w - 30, gy, x + w - 6, gy], fill=(255, 255, 255), width=1)
    # ball, left of centre
    bx, by = x + 58, y + h // 2 + 3
    d.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=(255, 255, 255),
              outline=(30, 30, 30), width=1)
    d.polygon([(bx, by - 5), (bx + 5, by - 1), (bx + 3, by + 5),
               (bx - 3, by + 5), (bx - 5, by - 1)], fill=(30, 30, 30))
    f = font(SANS_B, 11)
    d.text((x + 8, y + 4), "8 LEGS", font=f, fill=(255, 255, 255))


def mini_chess(d, x, y, w, h):
    """Chess rest day: board, two kings, score."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 230, 210))
    # 4x4 board, left
    bs = 8
    bx0, by0 = x + 8, y + 5
    for r in range(4):
        for c in range(4):
            fill = (40, 40, 40) if (r + c) % 2 == 0 else (245, 240, 225)
            d.rectangle([bx0 + c * bs, by0 + r * bs,
                         bx0 + (c + 1) * bs, by0 + (r + 1) * bs], fill=fill)
    # white king on a dark square, black king on a light one
    d.ellipse([bx0 + 2, by0 + 2, bx0 + 14, by0 + 14], fill=(255, 255, 255),
              outline=(30, 30, 30), width=1)
    d.ellipse([bx0 + 18, by0 + 18, bx0 + 30, by0 + 30], fill=(30, 30, 30),
              outline=(200, 200, 200), width=1)
    f = font(SANS_B, 12)
    d.text((x + 48, y + 6), "5.5–3.5", font=f, fill=(20, 20, 20))
    f2 = font(SANS, 9)
    d.text((x + 48, y + 22), "SINDAROV LEADS", font=f2, fill=(80, 70, 60))


# ---------------------------------------------------------------- world map

# Coarse continent outlines (lon, lat). Schematic but recognisable.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-65, 62), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
     (-81, 26), (-90, 21), (-97, 26), (-105, 20), (-110, 23), (-117, 33),
     (-125, 40), (-125, 49), (-135, 58), (-155, 58), (-168, 66)],
    # Greenland
    [(-58, 64), (-45, 60), (-32, 68), (-40, 76), (-58, 76), (-58, 64)],
    # South America
    [(-80, 9), (-72, 12), (-62, 11), (-52, 5), (-44, -3), (-35, -8),
     (-40, -20), (-48, -28), (-58, -38), (-65, -45), (-70, -54),
     (-74, -40), (-72, -20), (-80, -5), (-80, 9)],
    # Africa
    [(-17, 15), (-10, 31), (0, 36), (10, 37), (20, 32), (32, 31),
     (35, 28), (43, 12), (51, 11), (46, -1), (40, -15), (33, -26),
     (26, -34), (18, -35), (12, -18), (9, 4), (-8, 5), (-17, 15)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 58), (10, 62), (18, 69),
     (30, 70), (45, 68), (60, 69), (75, 72), (100, 76), (130, 72),
     (160, 70), (178, 65), (162, 60), (158, 52), (142, 50), (135, 43),
     (127, 40), (122, 31), (110, 20), (105, 9), (100, 8), (92, 16),
     (88, 22), (80, 13), (75, 8), (68, 22), (60, 25), (52, 26), (48, 30),
     (43, 36), (36, 36), (30, 36), (23, 40), (19, 42), (12, 44), (3, 43),
     (-2, 37), (-10, 36)],
    # South-East Asia islands
    [(95, 5), (105, -2), (115, -5), (120, -10), (110, -8), (100, 0),
     (95, 5)],
    # Australia
    [(113, -22), (114, -32), (120, -34), (130, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -27), (146, -19),
     (142, -11), (136, -12), (130, -13), (122, -17), (113, -22)],
]

# (story number, label, lon, lat, badge dx, badge dy) — pins are STORY
# numbers, matching the numbered cards 1-6 and the numbered brief list
# 7-44. dx/dy fan the crowded Eurasia badges apart; a dot marks the
# true spot and a leader line joins it to the badge.
PINS = [
    (1, "Gambia", -17, 13, -14, 10),
    (2, "Reko Diq", 62, 29, 18, 12),
    (3, "Fort Hood", -97, 31, 0, 0),
    (4, "Sarov", 43, 54, 16, -14),
    (5, "New Delhi", 77, 28, 14, -12),
    (6, "Doha", 51, 25, -16, 12),
    (7, "Sydney", 151, -34, 0, 0),
    (8, "La Paz", -68, -16, -16, 12),
    (9, "Guanare", -69, 9, 14, 12),
    (10, "Rome", 12, 42, 18, -12),
    (11, "Wembley", 0, 52, -26, -12),
    (12, "Geneva", 6, 46, 16, 14),
    (19, "Gaza", 34, 31, -8, 22),
    (42, "Tunisia", 10, 34, -16, 12),
]


def project(lon, lat, x, y, w, h):
    px = x + (lon + 180) / 360.0 * w
    py = y + (90 - lat) / 180.0 * h
    return px, py


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=OCEAN)
    # faint graticule, under the land (v6: one extra drawn element)
    for lon in (-120, -60, 0, 60, 120):
        px = x + 6 + (lon + 180) / 360.0 * (w - 12)
        d.line([px, y + 2, px, y + h - 2], fill=(195, 210, 220), width=1)
    for lat in (60, 30, 0, -30):
        py = y + 4 + (90 - lat) / 180.0 * (h - 8)
        d.line([x + 2, py, x + w - 2, py], fill=(195, 210, 220), width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat, x + 6, y + 4, w - 12, h - 8) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(140, 150, 138))
    # compass rose in the empty Pacific, bottom-left
    cx, cy, r = x + 34, y + h - 24, 12
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(90, 100, 110), width=1)
    d.polygon([(cx, cy - r), (cx - 4, cy + 2), (cx + 4, cy + 2)],
              fill=(178, 34, 34))
    d.polygon([(cx, cy + r), (cx - 4, cy - 2), (cx + 4, cy - 2)],
              fill=(90, 100, 110))
    f = font(SANS_B, 9)
    d.text((cx - 3, cy - r - 11), "N", font=f, fill=(90, 100, 110))
    for num, _label, lon, lat, dx, dy in PINS:
        px, py = project(lon, lat, x + 6, y + 4, w - 12, h - 8)
        bx, by = px + dx, py + dy
        if dx or dy:
            d.line([px, py, bx, by], fill=(120, 110, 100), width=1)
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED,
                      outline=(255, 255, 255), width=1)
        r = 8
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=RED,
                  outline=(255, 255, 255), width=2)
        f = font(SANS_B, 10)
        tw = d.textlength(str(num), font=f)
        d.text((bx - tw / 2, by - 7), str(num), font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- cards

def draw_lead(d, x, y, w, h, num, scene, kick, headline, deck):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=RULE, width=1)
    scene(d, x + 1, y + 1, w - 2, 124)
    num_badge(d, x + 16, y + 16, num)
    yy = y + 134
    yy = kicker(d, x + 10, yy, kick)
    hf = fit(d, headline, SERIF_B, 19, w - 20, 13)
    d.text((x + 10, yy), headline, font=hf, fill=INK)
    yy += hf.size + 4
    bf = font(SANS, 12)
    for line in wrap(d, deck, bf, w - 20)[:3]:
        d.text((x + 10, yy), line, font=bf, fill=(50, 48, 44))
        yy += 16


def draw_medium(d, x, y, w, h, num, scene, kick, headline, deck):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=RULE, width=1)
    scene(d, x + 1, y + 1, w - 2, 92)
    num_badge(d, x + 16, y + 16, num)
    yy = y + 102
    yy = kicker(d, x + 10, yy, kick)
    hf = fit(d, headline, SERIF_B, 16, w - 20, 12)
    d.text((x + 10, yy), headline, font=hf, fill=INK)
    yy += hf.size + 4
    bf = font(SANS, 11)
    for line in wrap(d, deck, bf, w - 20)[:3]:
        d.text((x + 10, yy), line, font=bf, fill=(50, 48, 44))
        yy += 15


# ---------------------------------------------------------------- build

LEADS = [
    (1, scene_gambia, "THE GAMBIA  •  ELECTION",
     "Gambia votes on a third term",
     "Over 1.1m voters pick among seven candidates; polls run "
     "08:00–17:00, marbles in drums."),
    (2, scene_reko, "PAKISTAN  •  SECURITY",
     "Hostages seized at Reko Diq mine",
     "Militants storm Barrick's copper-gold camp in Balochistan; "
     "foreigners among the hostages. Rescue operation under way."),
    (3, scene_forthood, "UNITED STATES  •  JUSTICE",
     "Firing squad execution set for today",
     "Supreme Court clears the way for Nidal Hasan's execution at "
     "Fort Hood — the military's first in 65 years."),
]

MEDIUMS = [
    (4, scene_sarov, "RUSSIA  •  BLAST",
     "Five killed at Sarov arms centre",
     "Gunpowder charge detonates at the secretive nuclear-weapons "
     "research city. Officials say no radiation risk."),
    (5, scene_spicejet, "INDIA  •  AVIATION",
     "SpiceJet grounds scheduled flights",
     "Halts scheduled flights 5–10 Dec; charters fly on, restart "
     "due 11 Dec."),
    (6, scene_doha, "QATAR  •  DIPLOMACY",
     "Doha Forum opens its 24th edition",
     "Guterres and Steinmeier join 6,750 delegates from 126 "
     "nations."),
]

# (number, label, one-line story) — pool stories 13-44 in pool order.
# Briefs 7-12 are pictured in the scene strip above this list (H6a).
# Texts shortened to fit the 3-column briefs block (322px per column).
BRIEFS = [
    (13, "UKRAINE POWER", "All-day cuts in most regions."),
    (14, "RBI", "Repo rate up 50bp to 6%."),
    (15, "US JOBS", "Jobs lost in Nov; jobless 4%."),
    (16, "NVIDIA", "Huang testimony out; hearing 10 Dec."),
    (17, "P-256", "Browsers drop the standard."),
    (18, "GERMANY", "Summons envoy over embassy hit."),
    (19, "GAZA", "Winter rain floods the camps."),
    (20, "LEBANON", "Grenade wounds 3 soldiers."),
    (21, "VANCE", "Iran outreach with Gulf states."),
    (22, "G20", "Trump: Putin to skip Florida."),
    (23, "UN CHIEF", "LatAm wants one of its own."),
    (24, "SYRIA", "Won't pay Assad-era debts."),
    (25, "BOLTON", "Ex-adviser jailed 6 months."),
    (26, "MADAGASCAR", "Warrant for ex-president."),
    (27, "HASINA", "Ex-PM plans return home."),
    (28, "KIM", "Ends China visit after Xi talks."),
    (29, "INDIA POLITICS", "Quota, delimitation bills pass."),
    (30, "AMARINDER", "Singh rejoins Congress."),
    (31, "MAMATA", "Apologises to Bengal voters."),
    (32, "HORN AID", "UN seeks $2.8bn for hunger."),
    (33, "BANGLADESH AID", "ADB gives $350m for schools."),
    (34, "EL NIÑO", "WMO: may run into 2027."),
    (35, "HONG KONG", "Wong appeals 10-year term."),
    (36, "WORLD SOIL DAY", "Also Volunteer Day today."),
    (37, "NARANG", "To lead Olympic body."),
    (38, "CHEETAH", "Four cubs born at Kuno."),
    (39, "CRICKET", "Andhra, Baroda reach final."),
    (40, "KASHMIR", "Rain, snow end dry spell."),
    (41, "NBA", "Cunningham out for Cup tie."),
    (42, "TUNISIA", "23 migrants die off coast."),
    (43, "BITCOIN", "Below $50,000; worst week since 2022."),
    (44, "KZN STORMS", "Storms sweep coast; alerts out."),
]

# (number, label, caption, scene) — briefs 7-12, pictured in the
# scene strip at the top of the briefs block (H6a). Captions must fit
# one line at font 10 in 158px (asserted in build()).
MINI_SCENES = [
    (7, "SYDNEY", "Fire bans hold today.", mini_sydney),
    (8, "BOLIVIA", "Diesel strike, day 6.", mini_bolivia),
    (9, "VENEZUELA", "González joins Machado.", mini_venezuela),
    (10, "MELONI", "Atreju opens in Rome.", mini_meloni),
    (11, "UEFA", "8 legs decide Brazil 2027.", mini_uefa),
    (12, "CHESS", "Sindarov leads 5.5–3.5.", mini_chess),
]

TIMELINE = [    ("00:37", "Grenade wounds soldiers"),
    ("08:00", "Gambia polls open"),
    ("MIDDAY", "Doha Forum opens"),
    ("17:00", "Gambia polls close"),
    ("17:30", "England v Ukraine"),
    ("19:00", "Fort Hood execution due"),
]

STATS = [
    ("GAMBIA VOTERS", "1,146,474"),
    ("SPICEJET HALT", "6 days"),
    ("SYDNEY HEAT", "40°C"),
    ("ZNPP BLACKOUT", "28th"),
    ("FORT HOOD", "65 yrs"),
    ("DOHA FORUM", "24th"),
]

DATECHECK_LINES = [
    "Seized-oil-tanker ruling: left out — could not verify in time.",
    "Kyiv embassy strike (2 Dec) counts only via its 4 Dec follow-up. "
    "Sydney's 40°C peak was 4 Dec; relief arrives 5 Dec.",
    "Fort Hood execution is SCHEDULED for 1 p.m. CT — not yet carried out.",
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 0

    # ---- masthead: the DATE is the headline (84)
    d.rectangle([0, 0, W, 80], fill=NAVY)
    d.rectangle([0, 80, W, 84], fill=GOLD)
    f3 = font(SANS_B, 11)
    d.text((14, 8), "THE WORLD TODAY", font=f3, fill=(255, 214, 120))
    tag = "44 STORIES  •  9 REGIONS"
    d.text((W - 14 - d.textlength(tag, font=f3), 8), tag, font=f3,
           fill=(190, 205, 230))
    f = fit(d, "SATURDAY 5 DECEMBER 2026", SERIF_B, 42, W - 28, 30)
    centre(d, 0, W, 24, "SATURDAY 5 DECEMBER 2026", f, (255, 255, 255))
    f2 = font(SANS, 12)
    centre(d, 0, W, 64,
           "Gambians vote for president  •  Ukraine cuts power all day  •  "
           "Fort Hood execution due  •  SpiceJet grounds its fleet",
           f2, (255, 214, 120))
    y = 84

    # ---- stats strip (34)
    d.rectangle([0, y, W, y + 34], fill=PAPER2)
    d.line([0, y + 34, W, y + 34], fill=RULE, width=1)
    seg = W / len(STATS)
    for i, (k, v) in enumerate(STATS):
        x = i * seg
        fk = font(SANS_B, 10)
        fv = font(SERIF_B, 14)
        d.text((x + 12, y + 3), k, font=fk, fill=RED)
        d.text((x + 12, y + 17), v, font=fv, fill=INK)
        if i:
            d.line([x, y + 4, x, y + 30], fill=RULE, width=1)
    y += 34

    # ---- timeline strip, promoted to the top (30)
    d.rectangle([0, y, W, y + 30], fill=NAVY2)
    lab_w = 128
    fl = font(SANS_B, 10)
    d.text((12, y + 9), "THE DAY IN UTC", font=fl, fill=(255, 214, 120))
    seg = (W - lab_w) / len(TIMELINE)
    ft = font(SANS_B, 10)
    fv = font(SANS, 10)
    for i, (t, s) in enumerate(TIMELINE):
        x = lab_w + i * seg
        d.text((x + 8, y + 3), t, font=ft, fill=(255, 214, 120))
        d.text((x + 8, y + 16), s, font=fv, fill=(255, 255, 255))
    y += 30

    # ---- leads (244; v6: scene 124, was 132 — frees 8px for the
    # briefs scene strip)
    gap = 12
    cw = (W - 24 - 2 * gap) // 3
    for i, (num, scene, kick, head, deck) in enumerate(LEADS):
        draw_lead(d, 12 + i * (cw + gap), y, cw, 244, num, scene, kick,
                  head, deck)
    y += 244 + 8

    # ---- mediums (184)
    for i, (num, scene, kick, head, deck) in enumerate(MEDIUMS):
        draw_medium(d, 12 + i * (cw + gap), y, cw, 184, num, scene, kick,
                    head, deck)
    y += 184 + 8

    # ---- map + story-numbered pin key (112; v6: was 120, frees 8px)
    d.rectangle([0, y, W, y + 112], fill=(255, 255, 255))
    d.line([0, y, W, y], fill=RULE, width=1)
    d.line([0, y + 112, W, y + 112], fill=RULE, width=1)
    f = font(SANS_B, 12)
    d.text((12, y + 4), "WHERE IT HAPPENED  —  PINS ARE STORY NUMBERS",
           font=f, fill=RED)
    draw_map(d, 12, y + 22, 620, 82)
    # pin key, three columns
    fk = font(SANS, 10)
    for i, (num, label, _lo, _la, _dx, _dy) in enumerate(PINS):
        col = i // 5
        row = i % 5
        kx = 650 + col * 122
        ky = y + 24 + row * 15
        d.ellipse([kx, ky + 1, kx + 13, ky + 14], fill=RED)
        fnum = font(SANS_B, 9)
        s = str(num)
        tw = d.textlength(s, font=fnum)
        d.text((kx + (13 - tw) / 2, ky + 3), s, font=fnum,
               fill=(255, 255, 255))
        d.text((kx + 18, ky + 2), label, font=fk, fill=INK)
    y += 112 + 4

    # ---- briefs: scene strip for 7-12, then list 13-44, 3 cols (252)
    f = font(SANS_B, 12)
    d.text((12, y + 2), "ALSO TODAY  —  38 MORE STORIES (7–12 IN PICTURES)",
           font=f, fill=RED)
    d.line([12, y + 19, W - 12, y + 19], fill=RULE, width=1)
    # scene strip: 6 mini scenes, 158 wide, 40 tall, captions below
    sw, sgap = 158, 10
    mf = font(SANS_B, 10)
    mf2 = font(SANS, 10)
    for i, (num, k, cap, scene) in enumerate(MINI_SCENES):
        sx = 12 + i * (sw + sgap)
        scene(d, sx, y + 23, sw, 40)
        d.rectangle([sx, y + 23, sx + sw, y + 63], outline=RULE, width=1)
        d.text((sx, y + 64), "%d. %s" % (num, k), font=mf, fill=RED)
        assert d.textlength(cap, font=mf2) <= sw, \
            "mini caption %d overflows: %r" % (num, cap)
        d.text((sx, y + 75), cap, font=mf2, fill=INK)
    bw = (W - 24 - 2 * 16) // 3
    bf = font(SANS, 11)
    bfb = font(SANS_B, 11)
    for i, (num, k, s) in enumerate(BRIEFS):
        col = i % 3
        row = i // 3
        bx = 12 + col * (bw + 16)
        by = y + 87 + row * 15
        head = "%d. %s  " % (num, k)
        d.text((bx, by), head, font=bfb, fill=RED)
        kw = d.textlength(head, font=bfb)
        assert d.textlength(s, font=bf) <= bw - kw, \
            "brief %d overflows: %r" % (num, s)
        d.text((bx + kw, by), s, font=bf, fill=INK)
    y += 252 + 4

    # ---- DATE CHECK strip (40)
    d.rectangle([0, y, W, y + 40], fill=NAVY)
    ff = font(SANS_B, 11)
    centre(d, 0, W, y + 3, "DATE CHECK  —  WHAT WAS LEFT OUT, AND WHY",
           ff, (255, 214, 120))
    ff2 = font(SANS, 10)
    l1 = DATECHECK_LINES[0] + "   " + DATECHECK_LINES[1]
    l2 = DATECHECK_LINES[2]
    assert d.textlength(l1, font=ff2) <= W - 24, "datecheck l1 overflows"
    assert d.textlength(l2, font=ff2) <= W - 24, "datecheck l2 overflows"
    centre(d, 0, W, y + 17, l1, ff2, (210, 220, 235))
    centre(d, 0, W, y + 29, l2, ff2, (210, 220, 235))
    y += 40

    # ---- footer (20)
    d.rectangle([0, y, W, H], fill=NAVY)
    assert y + 20 == H, "layout ends at %d, not %d" % (y + 20, H)
    ff3 = font(SANS, 9)
    centre(d, 0, W, y + 5,
           "Scenes are drawn illustrations, not photos.  Sources: Reuters, "
           "WSJ, BBC, CNN, AP, The Hindu, IEC, FIDE, UEFA, Doha Forum",
           ff3, (190, 205, 230))
    return img


def main():
    img = build()
    img.save(OUT, format="PNG", optimize=True)
    data = open(OUT, "rb").read()
    print("wrote %s: %d bytes, md5 %s, %s"
          % (OUT, len(data), hashlib.md5(data).hexdigest(), img.size))


if __name__ == "__main__":
    main()
