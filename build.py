"""Render the 5 December 2026 front page, v10 (Pillow, deterministic).

v10 H10: v5's proven system EXACT (masthead, numbers strip, timeline,
map, DATE CHECK, 44-story pool, v5 story order and headlines for the 6
leads) BUT with 11 FULL illustrated cards instead of 6 — the five
strongest briefs (Sydney, Bolivia, Venezuela, Meloni, UEFA) promoted to
full medium cards with real drawn scenes (KZN stays a brief: weakest
dated story in the pool) — AND WHY IT MATTERS restored on the TOP 3
leads ONLY (v4's own WHY lines), AND the briefs re-cut to sourced rows
(single-line, bold label, one-line text, grey source tag right-aligned —
the #1/#10 pattern). NO source lines/badges on any card (H9 refuted
that apparatus on pictured cards). NO re-ordering (H7), NO density
(H6), NO re-headlining (H3/H4). Briefs are 3 columns, not 2: 33 briefs
in 2 columns = 17 rows, which needs 274px single-line / 442px deep
against the 150px the page has after the 11-card architecture — #1's
2 columns follow from its 16 briefs. Geometry is v4-proven: leads 214
(scene 88 + WHY), mediums 2x160 (scene 64), map 96, briefs 150.
Drawn from the verified stories in stories.md (incl. the v10 promoted
stories section) plus the v4/v5 run-log re-verifications; no new facts,
no copied wording.

Run:  python3 build.py            (writes ./entry.png)
      MAKEFUN_OUTPUT_DIR=out python3 main.py   (copies entry.png to out/)
"""

import hashlib
import math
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
    Drawn relative to h (v10: v5's version assumed h=132 and the
    voters' bodies inverted at the 80px lead scene)."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 238))
    # sun, top-right, clear of the voters' heads (heads start y+34)
    d.ellipse([x + w - 50, y + 4, x + w - 22, y + 32], fill=(245, 214, 120))
    # Gambian flag stripes across the top
    for i, c in enumerate([(206, 17, 38), (12, 35, 64), (0, 122, 61)]):
        d.rectangle([x, y + i * 5, x + w, y + i * 5 + 5], fill=c)
    # ground
    d.rectangle([x, y + h - 20, x + w, y + h], fill=(196, 178, 140))
    # ballot box, centre-left
    bx0, by0, bx1, by1 = x + 96, y + 20, x + 206, y + h - 14
    d.rectangle([bx0, by0, bx1, by1], fill=(245, 242, 232),
                outline=(90, 80, 60), width=3)
    for i, c in enumerate([(206, 17, 38), (12, 35, 64), (0, 122, 61)]):
        d.rectangle([bx0 + 8, by0 + 6 + i * 7, bx1 - 8,
                     by0 + 6 + (i + 1) * 7 - 1], fill=c)
    d.rectangle([bx0 + 38, by0 - 6, bx0 + 72, by0 + 2], fill=(40, 40, 40))
    f = font(SANS_B, 13)
    s = "VOTE"
    tw = d.textlength(s, font=f)
    d.text((bx0 + (bx1 - bx0 - tw) / 2, by1 - 18), s, font=f, fill=(30, 30, 30))
    # voters queuing, right
    for i, (vx, c) in enumerate([(228, (178, 34, 34)), (256, (24, 90, 160)),
                                 (284, (0, 122, 61))]):
        d.ellipse([x + vx, y + 34, x + vx + 16, y + 50], fill=(60, 45, 35))
        d.rectangle([x + vx - 2, y + 50, x + vx + 18, y + h - 20], fill=c)
    # NOTE: the "1,146,474 VOTERS" in-scene label is dropped in v10 —
    # at the 80px lead scene it collided with VOTE; the number already
    # leads the stats strip directly above.


def scene_reko(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 196, 130))
    d.ellipse([x + w - 62, y + 8, x + w - 14, y + 56], fill=(245, 214, 120))
    # mountains: right slope ends clear of the truck zone
    d.polygon([(x, y + h), (x + 60, y + 55), (x + 130, y + h)], fill=(170, 120, 70))
    d.polygon([(x + 90, y + h), (x + 180, y + 30), (x + 250, y + h)],
              fill=(150, 100, 55))
    d.polygon([(x + 150, y + 62), (x + 180, y + 30), (x + 205, y + 60)],
              fill=(250, 244, 230))
    # mine headframe, left
    d.line([x + 46, y + h - 8, x + 66, y + 58], fill=(60, 45, 30), width=4)
    d.line([x + 86, y + h - 8, x + 66, y + 58], fill=(60, 45, 30), width=4)
    d.line([x + 46, y + h - 8, x + 86, y + h - 8], fill=(60, 45, 30), width=4)
    d.ellipse([x + 58, y + 48, x + 74, y + 64], fill=(60, 45, 30))
    # flat foreground ground strip, then the haul truck fully on it
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(120, 82, 45))
    d.rectangle([x + 218, y + h - 58, x + 306, y + h - 30], fill=(200, 90, 40))
    d.rectangle([x + 272, y + h - 76, x + 306, y + h - 58], fill=(170, 70, 30))
    d.rectangle([x + 278, y + h - 72, x + 300, y + h - 62], fill=(180, 220, 235))
    d.ellipse([x + 230, y + h - 30, x + 250, y + h - 12], fill=(30, 30, 30))
    d.ellipse([x + 276, y + h - 30, x + 296, y + h - 12], fill=(30, 30, 30))
    f = font(SANS_B, 13)
    d.text((x + 34, y + 6), "REKO DIQ, BALOCHISTAN", font=f, fill=(70, 45, 20))


def scene_forthood(d, x, y, w, h):
    """Fort Hood gate, drawn relative to h (v4 fix for the sparse sky)."""
    d.rectangle([x, y, x + w, y + h], fill=(168, 190, 214))
    # sky + clouds
    d.ellipse([x + 20, y + 10, x + 90, y + 32], fill=(235, 240, 245))
    d.ellipse([x + 60, y + 6, x + 130, y + 28], fill=(240, 244, 248))
    # flag pole + US flag (schematic)
    d.line([x + 30, y + 16, x + 30, y + h - 8], fill=(60, 60, 60), width=3)
    d.rectangle([x + 30, y + 18, x + 96, y + 52], fill=(178, 34, 52))
    for sy in range(y + 24, y + 50, 9):
        d.rectangle([x + 30, sy, x + 96, sy + 3], fill=(255, 255, 255))
    d.rectangle([x + 30, y + 18, x + 58, y + 38], fill=(30, 50, 110))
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
    """Sarov blast, drawn relative to h (v10: v5's version assumed h=92
    and its window row overflowed the scene at h=64). In-scene label
    dropped: the kicker + headline already name Sarov (v4 precedent)."""
    d.rectangle([x, y, x + w, y + h], fill=(52, 58, 74))
    # facility block, lower part of the scene
    fy = y + h - 24
    d.rectangle([x + 18, fy, x + w - 18, y + h - 6], fill=(120, 124, 132))
    d.rectangle([x + 18, fy, x + w - 18, fy + 6], fill=(90, 94, 104))
    for wx in range(x + 30, x + w - 30, 26):
        d.rectangle([wx, fy + 10, wx + 14, fy + 18], fill=(250, 220, 90))
    # flame burst above the facility
    cx, cy = x + w // 2, y + h // 2 - 2
    d.polygon([(cx - 40, cy + 16), (cx - 26, cy - 4), (cx - 12, cy + 10),
               (cx, cy - 18), (cx + 12, cy + 8), (cx + 26, cy - 6),
               (cx + 40, cy + 16)], fill=(240, 120, 30))
    d.polygon([(cx - 20, cy + 16), (cx - 10, cy + 2), (cx, cy + 12),
               (cx + 10, cy + 0), (cx + 20, cy + 16)], fill=(250, 200, 60))
    # smoke
    d.ellipse([cx - 52, cy - 24, cx - 18, cy - 6], fill=(200, 200, 200))
    d.ellipse([cx + 6, cy - 28, cx + 44, cy - 8], fill=(180, 180, 180))


def scene_spicejet(d, x, y, w, h):
    """Grounded airliner on the tarmac under a red halt sign."""
    d.rectangle([x, y, x + w, y + h], fill=(186, 214, 228))
    d.ellipse([x + w - 52, y + 6, x + w - 16, y + 42], fill=(245, 224, 130))
    # tarmac
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(90, 96, 104))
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
    # red halt sign, right
    cx, cy, r = x + w - 26, y + h - 34, 15
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(200, 30, 30),
              outline=(255, 255, 255), width=2)
    d.rectangle([cx - 9, cy - 2, cx + 9, cy + 2], fill=(255, 255, 255))


def scene_doha(d, x, y, w, h):
    """Doha skyline at dusk: towers, dome, flags."""
    d.rectangle([x, y, x + w, y + h], fill=(250, 214, 150))
    d.ellipse([x + w - 56, y + 6, x + w - 14, y + 48], fill=(245, 190, 90))
    # towers
    d.rectangle([x + 14, y + 22, x + 44, y + h - 12], fill=(90, 80, 100))
    d.polygon([(x + 14, y + 22), (x + 29, y + 8), (x + 44, y + 22)],
              fill=(70, 60, 85))
    d.rectangle([x + 52, y + 34, x + 78, y + h - 12], fill=(120, 100, 110))
    d.rectangle([x + 86, y + 16, x + 118, y + h - 12], fill=(60, 70, 95))
    for wy in range(y + 24, y + h - 16, 10):
        d.rectangle([x + 94, wy, x + 110, wy + 4], fill=(250, 210, 90))
    # dome hall, right
    d.rectangle([x + 130, y + 40, x + w - 14, y + h - 12], fill=(245, 240, 225))
    d.pieslice([x + 150, y + 22, x + 196, y + 52], 180, 360, fill=(24, 90, 160))
    d.line([x + 173, y + 14, x + 173, y + 22], fill=(24, 90, 160), width=2)
    d.rectangle([x + 138, y + 52, x + w - 22, y + 56], fill=(24, 90, 160))


def scene_sydney(d, x, y, w, h):
    """Blazing sun, thermometer at 40, harbour skyline (from v4)."""
    d.rectangle([x, y, x + w, y + h], fill=(250, 200, 120))
    # big sun (kept inside the 64px scene: v4's rays clipped 12px
    # above the card top)
    cx, cy, r = x + 52, y + 32, 18
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 90, 30))
    for a in range(0, 360, 30):
        x1 = cx + int(24 * math.cos(math.radians(a)))
        y1 = cy + int(24 * math.sin(math.radians(a)))
        x2 = cx + int(30 * math.cos(math.radians(a)))
        y2 = cy + int(30 * math.sin(math.radians(a)))
        d.line([x1, y1, x2, y2], fill=(240, 90, 30), width=3)
    # thermometer, right
    tx = x + w - 66
    d.rounded_rectangle([tx, y + 8, tx + 16, y + h - 18], 8, fill=(255, 255, 255),
                        outline=(120, 30, 30), width=2)
    d.rectangle([tx + 6, y + 14, tx + 10, y + h - 26], fill=(220, 60, 40))
    d.ellipse([tx - 3, y + h - 30, tx + 19, y + h - 8], fill=(220, 60, 40))
    f = font(SANS_B, 15)
    d.text((tx + 22, y + 10), "40°C", font=f, fill=(150, 20, 20))
    # harbour skyline + water
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(40, 110, 150))
    d.polygon([(x + 12, y + h - 18), (x + 30, y + h - 34), (x + 48, y + h - 18)],
              fill=(90, 90, 100))
    d.rectangle([x + 60, y + h - 30, x + 84, y + h - 18], fill=(90, 90, 100))
    f2 = font(SANS_B, 11)
    d.text((x + 96, y + h - 16), "FIRE BAN", font=f2, fill=(255, 255, 255))


def scene_bolivia(d, x, y, w, h):
    """Blue bus stopped at a striped roadblock, Andes behind (from v4)."""
    d.rectangle([x, y, x + w, y + h], fill=(220, 226, 232))
    d.polygon([(x, y + h), (x + 50, y + 22), (x + 110, y + h)], fill=(140, 150, 160))
    d.polygon([(x + 90, y + h), (x + 160, y + 14), (x + 220, y + h)],
              fill=(120, 130, 142))
    d.polygon([(x + 146, y + 30), (x + 160, y + 14), (x + 172, y + 28)],
              fill=(250, 244, 230))
    # road
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(80, 80, 80))
    # bus, left
    d.rounded_rectangle([x + 12, y + 24, x + 118, y + h - 16], 6, fill=(24, 90, 160))
    for wx in range(x + 22, x + 108, 20):
        d.rectangle([wx, y + 30, wx + 12, y + 40], fill=(180, 220, 235))
    d.ellipse([x + 28, y + h - 22, x + 46, y + h - 8], fill=(30, 30, 30))
    d.ellipse([x + 88, y + h - 22, x + 106, y + h - 8], fill=(30, 30, 30))
    # striped barrier, right
    d.rectangle([x + 150, y + 34, x + 158, y + h - 14], fill=(60, 60, 60))
    d.rectangle([x + 208, y + 34, x + 216, y + h - 14], fill=(60, 60, 60))
    for i in range(4):
        c = (220, 40, 40) if i % 2 == 0 else (255, 255, 255)
        d.rectangle([x + 150 + i * 16, y + 34, x + 166 + i * 16, y + 44], fill=c)
    f = font(SANS_B, 11)
    d.text((x + w - 52, y + 6), "DAY 6", font=f, fill=(150, 20, 20))


def scene_venezuela(d, x, y, w, h):
    """Basilica of Coromoto with dome and crowd below (from v4)."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 228, 200))
    d.ellipse([x + w - 50, y + 6, x + w - 12, y + 44], fill=(245, 214, 120))
    # basilica
    d.rectangle([x + 70, y + 30, x + w - 70, y + h - 14], fill=(250, 248, 240),
                outline=(140, 130, 110), width=2)
    d.pieslice([x + 96, y + 10, x + 144, y + 44], 180, 360, fill=(24, 90, 160))
    d.line([x + 120, y + 2, x + 120, y + 10], fill=(120, 90, 40), width=3)
    d.line([x + 114, y + 6, x + 126, y + 6], fill=(120, 90, 40), width=3)
    d.rectangle([x + 112, y + 46, x + 128, y + h - 14], fill=(120, 90, 40))
    for wx in (x + 82, x + 152):
        d.rectangle([wx, y + 40, wx + 14, y + 54], fill=(180, 220, 235))
    # crowd dots
    for i, cx in enumerate(range(x + 16, x + w - 16, 18)):
        c = (178, 34, 34) if i % 3 == 0 else (24, 90, 160) if i % 3 == 1 else (0, 122, 61)
        d.ellipse([cx, y + h - 12, cx + 10, y + h - 2], fill=c)
    # tricolor stripes top
    for i, c in enumerate([(250, 210, 0), (0, 60, 160), (220, 40, 40)]):
        d.rectangle([x, y + i * 4, x + w, y + i * 4 + 4], fill=c)


def scene_meloni(d, x, y, w, h):
    """Circus Maximus arches, stage and Italian flag (from v4)."""
    d.rectangle([x, y, x + w, y + h], fill=(244, 232, 210))
    # arches
    d.rectangle([x + 10, y + 26, x + w - 10, y + h - 12], fill=(190, 160, 120))
    for i in range(4):
        ax = x + 22 + i * 52
        d.pieslice([ax, y + 32, ax + 36, y + 62], 180, 360, fill=(60, 50, 40))
        d.rectangle([ax, y + 46, ax + 36, y + h - 12], fill=(60, 50, 40))
    # stage + podium
    d.rectangle([x + 88, y + 44, x + 152, y + h - 12], fill=(120, 30, 30))
    d.rectangle([x + 96, y + 36, x + 144, y + 44], fill=(150, 40, 40))
    d.ellipse([x + 112, y + 22, x + 128, y + 38], fill=(60, 45, 35))
    # Italian flag, right
    fx = x + w - 46
    for i, c in enumerate([(0, 140, 70), (255, 255, 255), (205, 40, 40)]):
        d.rectangle([fx + i * 12, y + 8, fx + i * 12 + 12, y + 34], fill=c)
    d.line([fx, y + 8, fx, y + h - 12], fill=(60, 60, 60), width=2)


def scene_uefa(d, x, y, w, h):
    """Football pitch, goal and ball (from v4)."""
    d.rectangle([x, y, x + w, y + h], fill=(30, 140, 70))
    # stripes
    for i in range(6):
        if i % 2 == 0:
            d.rectangle([x + i * (w // 6), y, x + (i + 1) * (w // 6), y + h],
                        fill=(36, 155, 78))
    # pitch lines
    d.rectangle([x + 10, y + 8, x + w - 10, y + h - 8], outline=(255, 255, 255),
                width=2)
    d.line([x + w // 2, y + 8, x + w // 2, y + h - 8], fill=(255, 255, 255),
           width=2)
    d.ellipse([x + w // 2 - 14, y + h // 2 - 14, x + w // 2 + 14,
               y + h // 2 + 14], outline=(255, 255, 255), width=2)
    # goal, right
    d.rectangle([x + w - 52, y + 14, x + w - 12, y + h - 20],
                outline=(255, 255, 255), width=3)
    for gy in range(y + 20, y + h - 22, 8):
        d.line([x + w - 52, gy, x + w - 12, gy], fill=(255, 255, 255), width=1)
    # ball
    bx, by, r = x + 56, y + h - 22, 10
    d.ellipse([bx - r, by - r, bx + r, by + r], fill=(255, 255, 255),
              outline=(30, 30, 30), width=2)
    d.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=(30, 30, 30))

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
    for poly in CONTINENTS:
        pts = [project(lon, lat, x + 6, y + 4, w - 12, h - 8) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(140, 150, 138))
    for num, _label, lon, lat, dx, dy in PINS:
        px, py = project(lon, lat, x + 6, y + 4, w - 12, h - 8)
        # v10: map is 70px tall (v5: 92px) — scale the vertical fan-out
        # down and clamp badges inside the map rect, or Sarov/Rome/
        # Wembley float above the map's top edge.
        bx, by = px + dx, py + dy * 0.6
        bx = min(max(bx, x + 10), x + w - 10)
        by = min(max(by, y + 10), y + h - 10)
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

def draw_lead(d, x, y, w, h, num, scene, kick, headline, deck, why):
    """Lead card, h=214: scene 80, kicker, 1-line headline, deck up to
    3 lines, WHY IT MATTERS (label + 2 lines) on the top 3 leads only."""
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=RULE, width=1)
    scene(d, x + 1, y + 1, w - 2, 80)
    num_badge(d, x + 16, y + 16, num)
    yy = y + 88
    yy = kicker(d, x + 10, yy, kick)
    hf = fit(d, headline, SERIF_B, 19, w - 20, 13)
    d.text((x + 10, yy), headline, font=hf, fill=INK)
    yy += hf.size + 4
    bf = font(SANS, 11)
    lines = wrap(d, deck, bf, w - 20)
    assert len(lines) <= 3, "lead %d deck wraps to %d lines" % (num, len(lines))
    for line in lines:
        d.text((x + 10, yy), line, font=bf, fill=(50, 48, 44))
        yy += 14
    yy += 3
    wf = font(SANS_B, 10)
    d.text((x + 10, yy), "WHY IT MATTERS", font=wf, fill=RED)
    yy += 13
    bf2 = font(SANS, 11)
    wlines = wrap(d, why, bf2, w - 20)
    assert len(wlines) <= 2, "lead %d WHY wraps to %d lines" % (num, len(wlines))
    for line in wlines:
        d.text((x + 10, yy), line, font=bf2, fill=(50, 48, 44))
        yy += 12
    assert yy <= y + h - 3, "lead %d overflows: %d > %d" % (num, yy, y + h - 3)


def draw_medium(d, x, y, w, h, num, scene, kick, headline, deck):
    """Medium card, h=160: scene 64, kicker, headline wrapped to <=2
    lines, deck wrapped to <=3 lines. No source row, no badge, no WHY."""
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=RULE, width=1)
    scene(d, x + 1, y + 1, w - 2, 64)
    num_badge(d, x + 16, y + 16, num)
    yy = y + 69
    yy = kicker(d, x + 10, yy, kick)
    hf = font(SERIF_B, 15)
    hlines = wrap(d, headline, hf, w - 20)
    assert len(hlines) <= 2, "medium %d headline wraps to %d lines" % (num, len(hlines))
    for line in hlines:
        d.text((x + 10, yy), line, font=hf, fill=INK)
        yy += 17
    yy += 2
    bf = font(SANS, 11)
    dlines = wrap(d, deck, bf, w - 20)
    assert len(dlines) <= 3, "medium %d deck wraps to %d lines" % (num, len(dlines))
    for line in dlines:
        d.text((x + 10, yy), line, font=bf, fill=(50, 48, 44))
        yy += 12
    assert yy <= y + h - 3, "medium %d overflows: %d > %d" % (num, yy, y + h - 3)


# ---------------------------------------------------------------- build

LEADS = [
    (1, scene_gambia, "THE GAMBIA  •  ELECTION",
     "Gambia votes on a third term",
     "Over 1.1m voters pick among seven candidates; polls run "
     "08:00–17:00, marbles in drums.",
     "A third term would test the term-limit promise made after "
     "Jammeh's fall."),
    (2, scene_reko, "PAKISTAN  •  SECURITY",
     "Hostages seized at Reko Diq mine",
     "Militants storm Barrick's copper-gold camp in Balochistan; "
     "foreigners among the hostages. Rescue operation under way.",
     "An attack on Pakistan's flagship mine project, with the "
     "hostage count still disputed."),
    (3, scene_forthood, "UNITED STATES  •  JUSTICE",
     "Firing squad execution set for today",
     "Supreme Court clears the way for Nidal Hasan's execution at "
     "Fort Hood — the military's first in 65 years.",
     "First US military execution in 65 years, and the first by "
     "firing squad since WWII."),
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
    (7, scene_sydney, "AUSTRALIA  •  WEATHER",
     "Sydney swelters as fire bans bite",
     "Western suburbs top 40°C; cooler air arrives Saturday."),
    (8, scene_bolivia, "BOLIVIA  •  UNREST",
     "Bolivia's diesel strike enters day six",
     "Unions keep highways blocked after talks with President Paz "
     "fail."),
    (9, scene_venezuela, "VENEZUELA  •  POLITICS",
     "González joins Machado at Coromoto",
     "Fresh from exile, González appears at Guanare's pilgrimage."),
    (10, scene_meloni, "ITALY  •  EUROPE",
     "Meloni opens Atreju festival in Rome",
     "PM addresses her party at Circus Maximus; Le Pen follows "
     "Sunday."),
    (11, scene_uefa, "EUROPE  •  FOOTBALL",
     "Europe's last World Cup places decided",
     "Eight second legs settle Brazil 2027 — Ukraine v England at "
     "Wembley."),
]

# (number, label, one-line story, source) — pool stories 12-44 in pool
# order. Texts shortened to fit the 3-column sourced briefs block
# (322px per column, source tag at right); trims vs v5, facts kept:
# 12 drops "Gukesh"; 13 drops "All-day" (on the masthead deck line);
# 29 "bills pass" -> "pass"; 33 "gives $350m for schools" -> "$350m
# for schools". Sources are our own verified outlets only.
BRIEFS = [
    (12, "CHESS", "Rest day; Sindarov leads 5.5–3.5.", "Hindu"),
    (13, "UKRAINE POWER", "Cuts in most regions.", "Ukrenergo · IAEA"),
    (14, "RBI", "Repo rate up 50bp to 6%.", "Hindu BusinessLine"),
    (15, "US JOBS", "Jobs lost in Nov; jobless 4%.", "Reuters"),
    (16, "NVIDIA", "Huang testimony out; hearing 10 Dec.", "Reuters"),
    (17, "P-256", "Browsers drop the standard.", "Reuters"),
    (18, "GERMANY", "Summons envoy over embassy hit.", "BBC"),
    (19, "GAZA", "Winter rain floods the camps.", "Al Jazeera"),
    (20, "LEBANON", "Grenade wounds 3 soldiers.", "Al Jazeera"),
    (21, "VANCE", "Iran outreach with Gulf states.", "NDTV"),
    (22, "G20", "Trump: Putin to skip Florida.", "Reuters"),
    (23, "UN CHIEF", "LatAm wants one of its own.", "Reuters"),
    (24, "SYRIA", "Won't pay Assad-era debts.", "Jagran Josh"),
    (25, "BOLTON", "Ex-adviser jailed 6 months.", "NDTV"),
    (26, "MADAGASCAR", "Warrant for ex-president.", "Reuters"),
    (27, "HASINA", "Ex-PM plans return home.", "Jagran Josh"),
    (28, "KIM", "Ends China visit after Xi talks.", "Studmentor"),
    (29, "INDIA POLITICS", "Quota, delimitation pass.", "Studmentor"),
    (30, "AMARINDER", "Singh rejoins Congress.", "Times of India"),
    (31, "MAMATA", "Apologises to Bengal voters.", "NDTV"),
    (32, "HORN AID", "UN seeks $2.8bn for hunger.", "Studmentor"),
    (33, "BANGLADESH AID", "ADB $350m for schools.", "Studmentor"),
    (34, "EL NIÑO", "WMO: may run into 2027.", "Studmentor"),
    (35, "HONG KONG", "Wong appeals 10-year term.", "Jagran Josh"),
    (36, "WORLD SOIL DAY", "Also Volunteer Day today.", "Round-ups"),
    (37, "NARANG", "To lead Olympic body.", "Jagran Josh"),
    (38, "CHEETAH", "Four cubs born at Kuno.", "Jagran Josh"),
    (39, "CRICKET", "Andhra, Baroda reach final.", "Cricbuzz"),
    (40, "KASHMIR", "Rain, snow end dry spell.", "Newsmriti"),
    (41, "NBA", "Cunningham out for Cup tie.", "Reuters"),
    (42, "TUNISIA", "23 migrants die off coast.", "Reuters"),
    (43, "BITCOIN", "Below $50,000; worst week since 2022.", "WSJ"),
    (44, "KZN STORMS", "Storms sweep coast; alerts out.", "SAWS"),
]

TIMELINE = [
    ("00:37", "Grenade wounds soldiers"),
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

    # ---- leads (214), WHY IT MATTERS on the top 3 only
    gap = 12
    cw = (W - 24 - 2 * gap) // 3
    for i, (num, scene, kick, head, deck, why) in enumerate(LEADS):
        draw_lead(d, 12 + i * (cw + gap), y, cw, 214, num, scene, kick,
                  head, deck, why)
    y += 214 + 8

    # ---- mediums (160), 2 rows of 4: cards 4-11
    mgap = 12
    mcw = (W - 24 - 3 * mgap) // 4
    for i, (num, scene, kick, head, deck) in enumerate(MEDIUMS):
        row, col = divmod(i, 4)
        draw_medium(d, 12 + col * (mcw + mgap), y + row * (160 + 8),
                    mcw, 160, num, scene, kick, head, deck)
    y += 160 + 8 + 160 + 8

    # ---- map + story-numbered pin key (96)
    d.rectangle([0, y, W, y + 96], fill=(255, 255, 255))
    d.line([0, y, W, y], fill=RULE, width=1)
    d.line([0, y + 96, W, y + 96], fill=RULE, width=1)
    f = font(SANS_B, 12)
    d.text((12, y + 4), "WHERE IT HAPPENED  —  PINS ARE STORY NUMBERS",
           font=f, fill=RED)
    draw_map(d, 12, y + 20, 620, 70)
    # pin key, three columns
    fk = font(SANS, 10)
    for i, (num, label, _lo, _la, _dx, _dy) in enumerate(PINS):
        col = i // 5
        row = i % 5
        kx = 650 + col * 122
        ky = y + 22 + row * 14
        d.ellipse([kx, ky + 1, kx + 13, ky + 14], fill=RED)
        fnum = font(SANS_B, 9)
        s = str(num)
        tw = d.textlength(s, font=fnum)
        d.text((kx + (13 - tw) / 2, ky + 3), s, font=fnum,
               fill=(255, 255, 255))
        d.text((kx + 18, ky + 2), label, font=fk, fill=INK)
    y += 96 + 8

    # ---- brief list, numbered 12-44, 3 columns, sourced (150)
    f = font(SANS_B, 12)
    d.text((12, y + 2), "ALSO TODAY  —  33 MORE STORIES", font=f, fill=RED)
    d.line([12, y + 18, W - 12, y + 18], fill=RULE, width=1)
    bw = (W - 24 - 2 * 16) // 3
    bf = font(SANS, 10)
    bfb = font(SANS_B, 10)
    sf = font(SANS, 9)
    for i, (num, k, s, src) in enumerate(BRIEFS):
        col = i % 3
        row = i // 3
        bx = 12 + col * (bw + 16)
        by = y + 21 + row * 11
        head = "%d. %s  " % (num, k)
        d.text((bx, by), head, font=bfb, fill=RED)
        kw = d.textlength(head, font=bfb)
        sw = d.textlength(src, font=sf)
        assert d.textlength(s, font=bf) <= bw - kw - sw - 6, \
            "brief %d overflows: %r" % (num, s)
        d.text((bx + kw, by), s, font=bf, fill=INK)
        d.text((bx + bw - sw, by), src, font=sf, fill=GREY)
    y += 150 + 4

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
