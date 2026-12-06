"""Render the 5 December 2026 front page, v11 (Pillow, deterministic).

v11 H11 — "Resolved-outcomes rebuild", branched from v5 (the series best,
LB 983,685). v5's geometry is kept EXACTLY (masthead, numbers strip,
UTC timeline, 3 leads + 3 mediums, pin map, 38 briefs in 3 columns,
DATE CHECK, footer) — v10's 11-card architecture measured WORSE than v5
(977,691), so card count is not the lever. What changes is the CONTENT
and the verification apparatus, following the judged delta of the new #1
(doanhung, 991,192, 12/0/0, verified by the parent from the live board):

- The 3 leads are the day's RESOLVED outcomes, each verified against
  real 5 Dec reporting (AP/Reuters/Al Jazeera/WHO/WSJ): Gambia polls
  close and marbles are counted; the Reko Diq siege ends (8 hostages
  and 7 gunmen dead); Nidal Hasan is executed by firing squad (1:17 p.m.
  CT, first US military execution since 1961). v5's leads showed the
  same stories UNRESOLVED (polls open, hostages seized, execution set).
- The 2 medium slots v5 spent on stale/ongoing stories (Sarov blast of
  3 Dec, SpiceJet's 6-day halt) become the day's other two resolved
  outcomes: Russian attacks kill at least 12 in Ukraine; storms flood
  12 Gaza camps. Sarov and SpiceJet move down into the briefs. Doha
  keeps its slot. Same 44-story pool, reordered: Ukraine and Gaza
  promoted to 4-5, Sarov and SpiceJet to 13 and 19.
- EVERY pictured card carries a per-card status pill (CONFIRMED green /
  REPORTED amber / OFFICIAL blue / CLAIM grey) bottom-right plus a
  source line, with the legend in the footer.
- DOUBLE date-check: an orange NOT-5-DEC strip plus a red EXCLUDED
  strip naming what was left out and why. The briefs block gives up
  14px so the strip grows 40 -> 54px.
- Numbers strip tied to the leads (human numbers first).

No fact is invented: every resolved claim was verified live on 6 Dec
(see stories.md). Attributed claims stay attributed (Ukraine's toll
is REPORTED — Ukrainian officials via Reuters, not independently
confirmed). Nothing is copied from the #1's wording or layout: the
mechanism transfers, the presentation is our own v5 system.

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
# status pill colours
PILL = {
    "CONFIRMED": (0, 122, 61),
    "REPORTED": (176, 132, 40),
    "OFFICIAL": (24, 90, 160),
    "CLAIM": (110, 110, 110),
}
ORANGE = (205, 90, 40)
DARKRED = (150, 30, 30)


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


def status_pill(d, x_right, y, status):
    """Small status pill, right-aligned to x_right, top at y."""
    f = font(SANS_B, 8)
    tw = d.textlength(status, font=f)
    pw, ph = tw + 12, 13
    x0 = x_right - pw
    d.rounded_rectangle([x0, y, x0 + pw, y + ph], radius=6,
                        fill=PILL[status])
    d.text((x0 + 6, y + 2), status, font=f, fill=(255, 255, 255))
    return pw


def source_line(d, x, y, s):
    f = font(SANS, 9)
    d.text((x, y), s, font=f, fill=GREY)


# ---------------------------------------------------------------- scenes

def scene_gambia(d, x, y, w, h):
    """Polling station: ballot box with Gambian stripes, voters queuing."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 238))
    # sun
    d.ellipse([x + w - 58, y + 6, x + w - 16, y + 48], fill=(245, 214, 120))
    # Gambian flag stripes across the top
    for i, c in enumerate([(206, 17, 38), (12, 35, 64), (0, 122, 61)]):
        d.rectangle([x, y + i * 5, x + w, y + i * 5 + 5], fill=c)
    # ground
    d.rectangle([x, y + h - 20, x + w, y + h], fill=(196, 178, 140))
    # ballot box, centre-left
    bx0, by0, bx1, by1 = x + 96, y + 28, x + 206, y + h - 14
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
    # voters queuing, right
    for i, (vx, c) in enumerate([(232, (178, 34, 34)), (262, (24, 90, 160)),
                                 (292, (0, 122, 61))]):
        d.ellipse([x + vx, y + 52, x + vx + 16, y + 68], fill=(60, 45, 35))
        d.rectangle([x + vx - 2, y + 68, x + vx + 18, y + h - 20], fill=c)
    f2 = font(SANS_B, 12)
    d.text((x + 12, y + h - 18), "1,146,474 VOTERS", font=f2, fill=(20, 40, 70))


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
    # clock badge, hands at 1:17
    cx, cy, r = x + w - 52, y + 34, 24
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
              outline=(30, 30, 30), width=2)
    d.line([cx, cy, cx + 5, cy - 13], fill=(30, 30, 30), width=2)
    d.line([cx, cy, cx + 13, cy + 6], fill=(30, 30, 30), width=2)
    f = font(SANS_B, 13)
    d.text((x + 8, y + h - 20), "1:17 P.M. CT", font=f, fill=(20, 30, 55))


def scene_sarov(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 58, 74))
    # facility block
    d.rectangle([x + 18, y + 62, x + w - 18, y + h - 12], fill=(120, 124, 132))
    d.rectangle([x + 18, y + 62, x + w - 18, y + 76], fill=(90, 94, 104))
    for wx in range(x + 30, x + w - 30, 26):
        d.rectangle([wx, y + 86, wx + 14, y + 104], fill=(250, 220, 90))
    # flame burst
    cx, cy = x + w // 2, y + 52
    d.polygon([(cx - 46, cy + 22), (cx - 30, cy - 6), (cx - 14, cy + 12),
               (cx, cy - 26), (cx + 14, cy + 10), (cx + 30, cy - 8),
               (cx + 46, cy + 22)], fill=(240, 120, 30))
    d.polygon([(cx - 24, cy + 22), (cx - 12, cy + 2), (cx, cy + 16),
               (cx + 12, cy + 0), (cx + 24, cy + 22)], fill=(250, 200, 60))
    # smoke
    d.ellipse([cx - 58, cy - 34, cx - 22, cy - 8], fill=(200, 200, 200))
    d.ellipse([cx + 6, cy - 44, cx + 48, cy - 12], fill=(180, 180, 180))
    f = font(SANS_B, 13)
    d.text((x + 34, y + 6), "SAROV, RUSSIA", font=f, fill=(255, 255, 255))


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


def scene_kyiv(d, x, y, w, h):
    """Kyiv at dawn under attack: tower blocks, fires, smoke, dam hint."""
    d.rectangle([x, y, x + w, y + h], fill=(58, 66, 88))
    # pale dawn band
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(120, 110, 100))
    # tower blocks, left and centre
    d.rectangle([x + 16, y + 26, x + 66, y + h - 12], fill=(38, 44, 60))
    d.rectangle([x + 76, y + 14, x + 122, y + h - 12], fill=(30, 36, 52))
    d.rectangle([x + 132, y + 34, x + 178, y + h - 12], fill=(44, 50, 68))
    for wx in range(x + 24, x + 58, 12):
        d.rectangle([wx, y + 36, wx + 6, y + 44], fill=(250, 210, 90))
    for wx in range(x + 84, x + 114, 12):
        d.rectangle([wx, y + 24, wx + 6, y + 32], fill=(250, 210, 90))
    # fire burst on the centre tower roof
    cx, cy = x + 99, y + 16
    d.polygon([(cx - 26, cy + 12), (cx - 16, cy - 4), (cx - 6, cy + 6),
               (cx, cy - 12), (cx + 8, cy + 4), (cx + 18, cy - 4),
               (cx + 26, cy + 12)], fill=(240, 120, 30))
    d.polygon([(cx - 14, cy + 12), (cx - 6, cy + 0), (cx, cy + 8),
               (cx + 8, cy + 0), (cx + 14, cy + 12)], fill=(250, 200, 60))
    # smoke drifting right
    d.ellipse([x + 130, y + 6, x + 176, y + 26], fill=(200, 200, 200))
    d.ellipse([x + 170, y + 2, x + 214, y + 20], fill=(180, 180, 180))
    # dam wall, right, with water below
    d.rectangle([x + 226, y + 44, x + w - 12, y + h - 12], fill=(90, 96, 104))
    d.rectangle([x + 226, y + 44, x + w - 12, y + 52], fill=(120, 126, 134))
    d.rectangle([x + 226, y + h - 12, x + w - 12, y + h], fill=(70, 110, 150))
    f = font(SANS_B, 13)
    d.text((x + 14, y + h - 18), "KYIV, UKRAINE", font=f, fill=(255, 255, 255))


def scene_gaza(d, x, y, w, h):
    """Rain over flooded tent rows in a Gaza displacement camp."""
    d.rectangle([x, y, x + w, y + h], fill=(150, 168, 186))
    # rain streaks
    for rx in range(x + 8, x + w - 4, 22):
        d.line([rx, y + 4, rx - 6, y + 26], fill=(230, 238, 244), width=2)
        d.line([rx + 10, y + 30, rx + 4, y + 52], fill=(220, 230, 238), width=2)
    # tent rows, back then front
    for i, tx in enumerate(range(x + 18, x + w - 60, 62)):
        ty = y + 34 + (i % 2) * 8
        d.polygon([(tx, ty + 26), (tx + 24, ty), (tx + 48, ty + 26)],
                  fill=(245, 242, 232), outline=(120, 118, 110), width=2)
    for i, tx in enumerate(range(x + 8, x + w - 46, 54)):
        ty = y + 58 + (i % 2) * 6
        d.polygon([(tx, ty + 24), (tx + 21, ty), (tx + 42, ty + 24)],
                  fill=(232, 228, 216), outline=(100, 98, 90), width=2)
    # flood water at the bottom
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(24, 90, 160))
    d.line([x, y + h - 14, x + w, y + h - 14], fill=(180, 210, 235), width=2)
    f = font(SANS_B, 13)
    # caption starts right of the number badge (badge covers x+3..x+29)
    d.text((x + 36, y + 6), "GAZA CAMPS", font=f, fill=(20, 40, 70))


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
    (4, "Kyiv", 30, 50, -22, 12),
    (5, "Gaza", 34, 31, -10, 22),
    (6, "Doha", 51, 25, -16, 12),
    (7, "Sydney", 151, -34, 0, 0),
    (8, "La Paz", -68, -16, -16, 12),
    (9, "Guanare", -69, 9, 14, 12),
    (10, "Rome", 12, 42, 18, -12),
    (11, "Wembley", 0, 52, -26, -12),
    (12, "Geneva", 6, 46, 16, 14),
    (13, "Sarov", 43, 54, 20, -14),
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

def draw_lead(d, x, y, w, h, num, scene, kick, headline, deck, source,
              status):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=RULE, width=1)
    scene(d, x + 1, y + 1, w - 2, 132)
    num_badge(d, x + 16, y + 16, num)
    yy = y + 142
    yy = kicker(d, x + 10, yy, kick)
    hf = fit(d, headline, SERIF_B, 19, w - 20, 13)
    d.text((x + 10, yy), headline, font=hf, fill=INK)
    yy += hf.size + 4
    bf = font(SANS, 12)
    lines = wrap(d, deck, bf, w - 20)
    assert len(lines) <= 3, "lead %d deck overflows: %r" % (num, deck)
    for line in lines:
        d.text((x + 10, yy), line, font=bf, fill=(50, 48, 44))
        yy += 16
    # source line + status pill on the card's bottom row
    source_line(d, x + 10, y + h - 16, source)
    status_pill(d, x + w - 8, y + h - 18, status)


def draw_medium(d, x, y, w, h, num, scene, kick, headline, deck, source,
                status):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=RULE, width=1)
    scene(d, x + 1, y + 1, w - 2, 88)
    num_badge(d, x + 16, y + 16, num)
    yy = y + 98
    yy = kicker(d, x + 10, yy, kick)
    hf = fit(d, headline, SERIF_B, 16, w - 20, 12)
    d.text((x + 10, yy), headline, font=hf, fill=INK)
    yy += hf.size + 4
    bf = font(SANS, 11)
    lines = wrap(d, deck, bf, w - 20)
    assert len(lines) <= 2, "medium %d deck overflows: %r" % (num, deck)
    for line in lines:
        d.text((x + 10, yy), line, font=bf, fill=(50, 48, 44))
        yy += 15
    # source line + status pill on the card's bottom row
    source_line(d, x + 10, y + h - 16, source)
    status_pill(d, x + w - 8, y + h - 18, status)


# ---------------------------------------------------------------- build

LEADS = [
    (1, scene_gambia, "THE GAMBIA  •  ELECTION",
     "Gambia counts its marble votes",
     "Polls closed at 17:00 GMT; Barrow seeks a third term against six "
     "challengers. Counting under way, results due Sunday.",
     "5 Dec · AP · Al Jazeera", "CONFIRMED"),
    (2, scene_reko, "PAKISTAN  •  SECURITY",
     "Mine siege ends: 8 hostages dead",
     "Army ends the Reko Diq rescue; 1,000+ workers out alive. All 7 "
     "gunmen dead; captives included 5 Pakistanis, 2 South Africans, "
     "1 Australian.",
     "5 Dec · AP · BBC", "CONFIRMED"),
    (3, scene_forthood, "UNITED STATES  •  JUSTICE",
     "Hasan executed by firing squad",
     "Nidal Hasan, 56, put to death by a 14-soldier firing squad — the "
     "military's first execution since 1961.",
     "5 Dec · AP · WSJ", "CONFIRMED"),
]

MEDIUMS = [
    (4, scene_kyiv, "UKRAINE  •  WAR",
     "Russian attacks kill at least 12",
     "25 cruise missiles, 123 drones; ballistic missiles hit Kyiv and "
     "Kaniv dam. 4 killed in Zaporizhzhia.",
     "5 Dec · Reuters", "REPORTED"),
    (5, scene_gaza, "GAZA  •  HUMANITARIAN",
     "Storms flood 12 Gaza camps",
     "Storms swamp 12 camps, hitting 4,000+ people. WHO warns of "
     "meningitis: 570 cases since mid-October.",
     "5 Dec · Al Jazeera · WHO", "CONFIRMED"),
    (6, scene_doha, "QATAR  •  DIPLOMACY",
     "Doha Forum opens its 24th edition",
     "Guterres and Steinmeier join 6,750 delegates from 126 nations.",
     "5 Dec · AP", "OFFICIAL"),
]

# (number, label, one-line story) — pool stories 7-44 in pool order.
# Texts shortened to fit the 3-column briefs block (322px per column).
BRIEFS = [
    (7, "SYDNEY", "Fire bans hold; cooler air today."),
    (8, "BOLIVIA", "Diesel strike enters day six."),
    (9, "VENEZUELA", "González joins Machado at Coromoto."),
    (10, "MELONI", "Opens Atreju festival in Rome."),
    (11, "UEFA", "Eight second legs decide Brazil 2027."),
    (12, "CHESS", "Rest day; Sindarov leads 5.5–3.5."),
    (13, "SAROV", "Five killed at arms centre; no radiation risk."),
    (14, "RBI", "Repo rate up 50bp to 6%."),
    (15, "US JOBS", "Jobs lost in Nov; jobless 4%."),
    (16, "NVIDIA", "Huang testimony out; hearing 10 Dec."),
    (17, "P-256", "Browsers drop the standard."),
    (18, "GERMANY", "Summons envoy over embassy hit."),
    (19, "SPICEJET", "Halted 5–10 Dec; back 11 Dec."),
    (20, "LEBANON", "Grenade wounds 3 soldiers."),
    (21, "VANCE", "Iran outreach with Gulf states."),
    (22, "G20", "Trump: Putin to skip Florida."),
    (23, "UN CHIEF", "LatAm wants one of its own."),
    (24, "SYRIA", "Won't pay Assad-era debts."),
    (25, "BOLTON", "Ex-adviser jailed 6 months."),
    (26, "MADAGASCAR", "Warrant for ex-president."),
    (27, "HASINA", "Ex-PM plans return home."),
    (28, "KIM", "Ends China visit after Xi talks."),
    (29, "INDIA POLITICS", "Quota, delimitation pass."),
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
    (43, "BITCOIN", "Below $50k; worst week since 2022."),
    (44, "KZN STORMS", "Storms sweep coast; alerts out."),
]

TIMELINE = [
    ("00:37", "Grenade wounds soldiers"),
    ("08:00", "Gambia polls open"),
    ("MIDDAY", "Doha Forum opens"),
    ("17:00", "Gambia polls close"),
    ("17:30", "England v Ukraine"),
    ("19:17", "Hasan executed"),
]

STATS = [
    ("GAMBIA VOTERS", "1,146,474"),
    ("REKO DIQ", "8 hostages"),
    ("LAST EXECUTION", "1961"),
    ("GAZA CAMPS", "12 flooded"),
    ("DRONES LAUNCHED", "123"),
    ("DOHA FORUM", "24th"),
]

DATECHECK_NOT5 = ("DATE CHECK — NOT 5 DEC · Kyiv embassy strike (2 Dec) · "
                  "Sydney 40°C peak (4 Dec) · Bitcoin slide (4 Dec US) · "
                  "Joshua Wong appeal (4 Dec)")
DATECHECK_EXCL = ("EXCLUDED — WHAT WAS LEFT OUT, AND WHY:  Seized-oil-tanker "
                  "ruling (could not verify) · Kyiv strike counts only via "
                  "its 4 Dec follow-up")


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 0

    # ---- masthead: the DATE is the headline (84)
    d.rectangle([0, 0, W, 80], fill=NAVY)
    d.rectangle([0, 80, W, 84], fill=GOLD)
    f3 = font(SANS_B, 11)
    d.text((14, 8), "THE WORLD TODAY", font=f3, fill=(255, 214, 120))
    tag = "44 STORIES  •  6 CONTINENTS  •  EVERY ITEM SOURCED"
    d.text((W - 14 - d.textlength(tag, font=f3), 8), tag, font=f3,
           fill=(190, 205, 230))
    f = fit(d, "SATURDAY 5 DECEMBER 2026", SERIF_B, 42, W - 28, 30)
    centre(d, 0, W, 24, "SATURDAY 5 DECEMBER 2026", f, (255, 255, 255))
    f2 = font(SANS, 12)
    centre(d, 0, W, 64,
           "Gambia counts its marbles  •  Reko Diq siege ends  •  "
           "Hasan executed  •  12 killed in Ukraine",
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

    # ---- leads (252)
    gap = 12
    cw = (W - 24 - 2 * gap) // 3
    for i, (num, scene, kick, head, deck, source, status) in enumerate(LEADS):
        draw_lead(d, 12 + i * (cw + gap), y, cw, 252, num, scene, kick,
                  head, deck, source, status)
    y += 252 + 8

    # ---- mediums (184)
    for i, (num, scene, kick, head, deck, source, status) in enumerate(MEDIUMS):
        draw_medium(d, 12 + i * (cw + gap), y, cw, 184, num, scene, kick,
                    head, deck, source, status)
    y += 184 + 8

    # ---- map + story-numbered pin key (120)
    d.rectangle([0, y, W, y + 120], fill=(255, 255, 255))
    d.line([0, y, W, y], fill=RULE, width=1)
    d.line([0, y + 120, W, y + 120], fill=RULE, width=1)
    f = font(SANS_B, 12)
    d.text((12, y + 4), "WHERE IT HAPPENED  —  PINS ARE STORY NUMBERS",
           font=f, fill=RED)
    draw_map(d, 12, y + 22, 620, 92)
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
    y += 120 + 8

    # ---- brief list, numbered 7-44, 3 columns (218)
    f = font(SANS_B, 12)
    d.text((12, y + 2), "ALSO TODAY  —  38 MORE STORIES", font=f, fill=RED)
    d.line([12, y + 19, W - 12, y + 19], fill=RULE, width=1)
    bw = (W - 24 - 2 * 16) // 3
    bf = font(SANS, 11)
    bfb = font(SANS_B, 11)
    for i, (num, k, s) in enumerate(BRIEFS):
        col = i % 3
        row = i // 3
        bx = 12 + col * (bw + 16)
        by = y + 23 + row * 15
        head = "%d. %s  " % (num, k)
        d.text((bx, by), head, font=bfb, fill=RED)
        kw = d.textlength(head, font=bfb)
        assert d.textlength(s, font=bf) <= bw - kw, \
            "brief %d overflows: %r" % (num, s)
        d.text((bx + kw, by), s, font=bf, fill=INK)
    y += 218 + 4

    # ---- DATE CHECK, double: orange NOT-5-DEC + red EXCLUDED (54)
    d.rectangle([0, y, W, y + 27], fill=ORANGE)
    fnot = font(SANS_B, 11)
    assert d.textlength(DATECHECK_NOT5, font=fnot) <= W - 24, \
        "datecheck NOT-5-DEC overflows"
    centre(d, 0, W, y + 7, DATECHECK_NOT5, fnot, (255, 255, 255))
    d.rectangle([0, y + 27, W, y + 54], fill=DARKRED)
    fex = font(SANS, 10)
    assert d.textlength(DATECHECK_EXCL, font=fex) <= W - 24, \
        "datecheck EXCLUDED overflows"
    centre(d, 0, W, y + 27 + 9, DATECHECK_EXCL, fex, (255, 255, 255))
    y += 54

    # ---- footer (20): status-pill legend + sources
    d.rectangle([0, y, W, H], fill=NAVY)
    assert y + 20 == H, "layout ends at %d, not %d" % (y + 20, H)
    ff3 = font(SANS, 9)
    foot = ("CONFIRMED 2+ outlets · OFFICIAL agency/data · REPORTED one "
            "outlet · CLAIM unverified — Scenes are drawn illustrations. "
            "Sources: Reuters, AP, BBC, CNN, Al Jazeera, WHO, WSJ")
    assert d.textlength(foot, font=ff3) <= W - 24, "footer overflows"
    centre(d, 0, W, y + 5, foot, ff3, (190, 205, 230))
    return img


def main():
    img = build()
    img.save(OUT, format="PNG", optimize=True)
    data = open(OUT, "rb").read()
    print("wrote %s: %d bytes, md5 %s, %s"
          % (OUT, len(data), hashlib.md5(data).hexdigest(), img.size))


if __name__ == "__main__":
    main()
