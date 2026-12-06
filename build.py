"""Draw the 5 December 2026 front page, version 11 (Pillow).

H11 — "Resolved-outcomes rebuild", built on the v5 page that scored
best in the series (LB 983,685). The v10 rebuild (11 illustrated cards)
scored lower (977,691), so v11 keeps v5's page shape exactly: masthead,
numbers strip, UTC timeline, three leads plus three mediums, pin map,
38 briefs, DATE CHECK, footer. What v11 changes is the news itself and
how the page vouches for it — the judged difference the new #1
(doanhung, 991,192) demonstrates:

* The three leads are the day's RESOLVED outcomes, each checked against
  live 5 Dec reporting: Gambia's polls close and the marbles are
  counted; the Reko Diq siege ends with 8 hostages and 7 gunmen dead;
  Nidal Hasan is executed by firing squad at 1:17 p.m. CT. The v5 leads
  showed the same stories still open (polls open, hostages seized,
  execution set for later).
* The two medium slots v5 gave to stale stories (Sarov's 3 Dec blast,
  SpiceJet's halt) now carry the day's other resolved outcomes: at
  least 12 killed in Russian attacks on Ukraine; storms flood 12 Gaza
  camps. Sarov and SpiceJet drop into the briefs. The pool stays 44.
* Every pictured card wears a status pill (CONFIRMED / REPORTED /
  OFFICIAL / CLAIM) and a source line; the footer explains the pills.
* The date-check is doubled: an orange NOT-5-DEC strip plus a red
  EXCLUDED strip that names what was left out and why. The briefs give
  up 14px so the strip grows from 40 to 54px.
* The numbers strip is tied to the leads, human numbers first.

Nothing here is invented. Every resolved claim was checked live on
6 Dec (see stories.md). Attributed claims stay attributed — Ukraine's
toll is REPORTED (Ukrainian officials via Reuters), not confirmed.
Nothing copies the #1's wording or layout: the mechanism transfers,
the presentation stays our own v5 system.

Usage:  python3 build.py             (writes ./entry.png)
        MAKEFUN_OUTPUT_DIR=out python3 main.py   (delivers entry.png)
"""

import hashlib as _hashlib
import os as _os
from PIL import Image as _Image, ImageDraw as _ImageDraw, \
    ImageFont as _ImageFont

W = H = 1024
OUT = _os.environ.get("BUILD_OUT", "entry.png")

_SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
_SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

NAVY = (13, 32, 66)
NAVY2 = (24, 52, 96)
INK = (18, 18, 20)
PAPER = (250, 247, 238)
PAPER2 = (242, 236, 224)
RULE = (150, 140, 120)
RED = (178, 34, 34)
GOLD = (176, 132, 40)
GREY = (90, 88, 82)
OCEAN = (214, 230, 238)
LAND = (196, 205, 190)
# pill fill per status
PILL = {"CONFIRMED": (0, 122, 61), "REPORTED": (176, 132, 40),
        "OFFICIAL": (24, 90, 160), "CLAIM": (110, 110, 110)}
ORANGE = (205, 90, 40)
DARKRED = (150, 30, 30)


def load_font(path, size):
    return _ImageFont.truetype(path, size)


def fit_font(g, text, path, size, max_w, floor=9):
    """Biggest size (<= size) at which text fits max_w on one line."""
    for s in range(size, floor - 1, -1):
        f = load_font(path, s)
        if g.textlength(text, font=f) <= max_w:
            return f
    return load_font(path, floor)


def centre(g, x0, x1, y, text, f, fill):
    w = g.textlength(text, font=f)
    g.text(((x0 + x1 - w) / 2, y), text, font=f, fill=fill)


def split_lines(g, text, f, max_w):
    """Greedy word wrap into lines no wider than max_w."""
    out, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if g.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def kick_line(g, x, y, text):
    f = load_font(_SANSB, 11)
    g.text((x, y), text.upper(), font=f, fill=RED)
    return y + 15


def story_badge(g, cx, cy, n):
    """Red numbered disc on a scene corner."""
    r = 13
    g.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=(255, 255, 255), width=2)
    f = load_font(_SANSB, 13)
    s = str(n)
    tw = g.textlength(s, font=f)
    g.text((cx - tw / 2, cy - 9), s, font=f, fill=(255, 255, 255))


def pill(g, x_right, y, status):
    """Status pill, right edge at x_right, top at y."""
    f = load_font(_SANSB, 8)
    tw = g.textlength(status, font=f)
    pw, ph = tw + 12, 13
    x0 = x_right - pw
    g.rounded_rectangle([x0, y, x0 + pw, y + ph], radius=6,
                        fill=PILL[status])
    g.text((x0 + 6, y + 2), status, font=f, fill=(255, 255, 255))


def src_line(g, x, y, text):
    f = load_font(_SANS, 9)
    g.text((x, y), text, font=f, fill=GREY)


# ---------------------------------------------------------------- scenes

def scene_gambia(g, ox, oy, sw, sh):
    """Polling station: ballot box in Gambian stripes, voters queuing."""
    g.rectangle([ox, oy, ox + sw, oy + sh], fill=(214, 232, 238))
    g.ellipse([ox + sw - 58, oy + 6, ox + sw - 16, oy + 48],
              fill=(245, 214, 120))
    # Gambian flag stripes across the top
    for i, c in enumerate([(206, 17, 38), (12, 35, 64), (0, 122, 61)]):
        g.rectangle([ox, oy + i * 5, ox + sw, oy + i * 5 + 5], fill=c)
    g.rectangle([ox, oy + sh - 20, ox + sw, oy + sh], fill=(196, 178, 140))
    # ballot box, centre-left
    bx0, by0, bx1, by1 = ox + 96, oy + 28, ox + 206, oy + sh - 14
    g.rectangle([bx0, by0, bx1, by1], fill=(245, 242, 232),
                outline=(90, 80, 60), width=3)
    for i, c in enumerate([(206, 17, 38), (12, 35, 64), (0, 122, 61)]):
        g.rectangle([bx0 + 8, by0 + 8 + i * 8, bx1 - 8,
                     by0 + 8 + (i + 1) * 8 - 1], fill=c)
    g.rectangle([bx0 + 38, by0 - 6, bx0 + 72, by0 + 2], fill=(40, 40, 40))
    f = load_font(_SANSB, 13)
    s = "VOTE"
    tw = g.textlength(s, font=f)
    g.text((bx0 + (bx1 - bx0 - tw) / 2, by1 - 19), s, font=f,
           fill=(30, 30, 30))
    # voters queuing, right
    for i, (vx, c) in enumerate([(232, (178, 34, 34)), (262, (24, 90, 160)),
                                 (292, (0, 122, 61))]):
        g.ellipse([ox + vx, oy + 52, ox + vx + 16, oy + 68],
                  fill=(60, 45, 35))
        g.rectangle([ox + vx - 2, oy + 68, ox + vx + 18, oy + sh - 20],
                    fill=c)
    f2 = load_font(_SANSB, 12)
    g.text((ox + 12, oy + sh - 18), "1,146,474 VOTERS", font=f2,
           fill=(20, 40, 70))


def scene_reko(g, ox, oy, sw, sh):
    g.rectangle([ox, oy, ox + sw, oy + sh], fill=(232, 196, 130))
    g.ellipse([ox + sw - 62, oy + 8, ox + sw - 14, oy + 56],
              fill=(245, 214, 120))
    # mountains: right slope ends clear of the truck zone
    g.polygon([(ox, oy + sh), (ox + 60, oy + 55), (ox + 130, oy + sh)],
              fill=(170, 120, 70))
    g.polygon([(ox + 90, oy + sh), (ox + 180, oy + 30), (ox + 250, oy + sh)],
              fill=(150, 100, 55))
    g.polygon([(ox + 150, oy + 62), (ox + 180, oy + 30), (ox + 205, oy + 60)],
              fill=(250, 244, 230))
    # mine headframe, left
    g.line([ox + 46, oy + sh - 8, ox + 66, oy + 58], fill=(60, 45, 30),
           width=4)
    g.line([ox + 86, oy + sh - 8, ox + 66, oy + 58], fill=(60, 45, 30),
           width=4)
    g.line([ox + 46, oy + sh - 8, ox + 86, oy + sh - 8], fill=(60, 45, 30),
           width=4)
    g.ellipse([ox + 58, oy + 48, ox + 74, oy + 64], fill=(60, 45, 30))
    # flat foreground ground strip, then the haul truck fully on it
    g.rectangle([ox, oy + sh - 26, ox + sw, oy + sh], fill=(120, 82, 45))
    g.rectangle([ox + 218, oy + sh - 58, ox + 306, oy + sh - 30],
                fill=(200, 90, 40))
    g.rectangle([ox + 272, oy + sh - 76, ox + 306, oy + sh - 58],
                fill=(170, 70, 30))
    g.rectangle([ox + 278, oy + sh - 72, ox + 300, oy + sh - 62],
                fill=(180, 220, 235))
    g.ellipse([ox + 230, oy + sh - 30, ox + 250, oy + sh - 12],
              fill=(30, 30, 30))
    g.ellipse([ox + 276, oy + sh - 30, ox + 296, oy + sh - 12],
              fill=(30, 30, 30))
    f = load_font(_SANSB, 13)
    g.text((ox + 34, oy + 6), "REKO DIQ, BALOCHISTAN", font=f,
           fill=(70, 45, 20))


def scene_forthood(g, ox, oy, sw, sh):
    """Fort Hood gate, drawn relative to sh (v4 fix for the sparse sky)."""
    g.rectangle([ox, oy, ox + sw, oy + sh], fill=(168, 190, 214))
    # sky + clouds
    g.ellipse([ox + 20, oy + 10, ox + 90, oy + 32], fill=(235, 240, 245))
    g.ellipse([ox + 60, oy + 6, ox + 130, oy + 28], fill=(240, 244, 248))
    # flag pole + US flag (schematic)
    g.line([ox + 30, oy + 16, ox + 30, oy + sh - 8], fill=(60, 60, 60),
           width=3)
    g.rectangle([ox + 30, oy + 18, ox + 96, oy + 52], fill=(178, 34, 52))
    for sy in range(oy + 24, oy + 50, 9):
        g.rectangle([ox + 30, sy, ox + 96, sy + 3], fill=(255, 255, 255))
    g.rectangle([ox + 30, oy + 18, ox + 58, oy + 38], fill=(30, 50, 110))
    # ground strip + guardhouse fill the empty middle
    g.rectangle([ox, oy + sh - 10, ox + sw, oy + sh], fill=(140, 148, 158))
    g.rectangle([ox + 108, oy + 56, ox + 146, oy + sh - 10],
                fill=(150, 140, 120))
    g.polygon([(ox + 108, oy + 56), (ox + 127, oy + 44), (ox + 146, oy + 56)],
              fill=(120, 40, 40))
    g.rectangle([ox + 122, oy + 66, ox + 136, oy + sh - 10],
                fill=(60, 55, 45))
    # base gate
    gy = oy + sh - 34
    g.rectangle([ox + 150, gy, ox + sw - 16, oy + sh - 6],
                fill=(190, 180, 160))
    g.rectangle([ox + 162, gy + 8, ox + sw - 28, oy + sh - 6],
                fill=(120, 110, 95))
    g.text((ox + 168, gy + 11), "FORT HOOD", font=load_font(_SANSB, 13),
           fill=(240, 235, 220))
    # clock badge, hands at 1:17
    cx, cy, r = ox + sw - 52, oy + 34, 24
    g.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
              outline=(30, 30, 30), width=2)
    g.line([cx, cy, cx + 5, cy - 13], fill=(30, 30, 30), width=2)
    g.line([cx, cy, cx + 13, cy + 6], fill=(30, 30, 30), width=2)
    f = load_font(_SANSB, 13)
    g.text((ox + 8, oy + sh - 20), "1:17 P.M. CT", font=f, fill=(20, 30, 55))

def scene_sarov(g, ox, oy, sw, sh):
    g.rectangle([ox, oy, ox + sw, oy + sh], fill=(52, 58, 74))
    # facility block
    g.rectangle([ox + 18, oy + 62, ox + sw - 18, oy + sh - 12],
                fill=(120, 124, 132))
    g.rectangle([ox + 18, oy + 62, ox + sw - 18, oy + 76],
                fill=(90, 94, 104))
    for wx in range(ox + 30, ox + sw - 30, 26):
        g.rectangle([wx, oy + 86, wx + 14, oy + 104], fill=(250, 220, 90))
    # flame burst
    cx, cy = ox + sw // 2, oy + 52
    g.polygon([(cx - 46, cy + 22), (cx - 30, cy - 6), (cx - 14, cy + 12),
               (cx, cy - 26), (cx + 14, cy + 10), (cx + 30, cy - 8),
               (cx + 46, cy + 22)], fill=(240, 120, 30))
    g.polygon([(cx - 24, cy + 22), (cx - 12, cy + 2), (cx, cy + 16),
               (cx + 12, cy + 0), (cx + 24, cy + 22)], fill=(250, 200, 60))
    # smoke
    g.ellipse([cx - 58, cy - 34, cx - 22, cy - 8], fill=(200, 200, 200))
    g.ellipse([cx + 6, cy - 44, cx + 48, cy - 12], fill=(180, 180, 180))
    f = load_font(_SANSB, 13)
    g.text((ox + 34, oy + 6), "SAROV, RUSSIA", font=f,
           fill=(255, 255, 255))


def scene_spicejet(g, ox, oy, sw, sh):
    """Grounded airliner on the tarmac under a red halt sign."""
    g.rectangle([ox, oy, ox + sw, oy + sh], fill=(186, 214, 228))
    g.ellipse([ox + sw - 52, oy + 6, ox + sw - 16, oy + 42],
              fill=(245, 224, 130))
    # tarmac
    g.rectangle([ox, oy + sh - 16, ox + sw, oy + sh], fill=(90, 96, 104))
    # fuselage
    g.ellipse([ox + 18, oy + 26, ox + sw - 60, oy + 50],
              fill=(255, 255, 255))
    g.rectangle([ox + 60, oy + 26, ox + sw - 90, oy + 50],
                fill=(255, 255, 255))
    g.rectangle([ox + 60, oy + 40, ox + sw - 90, oy + 46],
                fill=(200, 30, 30))
    for wx in range(ox + 70, ox + sw - 100, 16):
        g.rectangle([wx, oy + 30, wx + 8, oy + 36], fill=(40, 70, 110))
    # tail
    g.polygon([(ox + sw - 88, oy + 26), (ox + sw - 64, oy + 4),
               (ox + sw - 52, oy + 4), (ox + sw - 66, oy + 28)],
              fill=(200, 30, 30))
    # wing
    g.polygon([(ox + 96, oy + 46), (ox + 128, oy + sh - 16),
               (ox + 146, oy + sh - 16), (ox + 122, oy + 46)],
              fill=(210, 210, 210))
    # red halt sign, right
    cx, cy, r = ox + sw - 26, oy + sh - 34, 15
    g.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(200, 30, 30),
              outline=(255, 255, 255), width=2)
    g.rectangle([cx - 9, cy - 2, cx + 9, cy + 2], fill=(255, 255, 255))


def scene_doha(g, ox, oy, sw, sh):
    """Doha skyline at dusk: towers, dome, flags."""
    g.rectangle([ox, oy, ox + sw, oy + sh], fill=(250, 214, 150))
    g.ellipse([ox + sw - 56, oy + 6, ox + sw - 14, oy + 48],
              fill=(245, 190, 90))
    # towers
    g.rectangle([ox + 14, oy + 22, ox + 44, oy + sh - 12],
                fill=(90, 80, 100))
    g.polygon([(ox + 14, oy + 22), (ox + 29, oy + 8), (ox + 44, oy + 22)],
              fill=(70, 60, 85))
    g.rectangle([ox + 52, oy + 34, ox + 78, oy + sh - 12],
                fill=(120, 100, 110))
    g.rectangle([ox + 86, oy + 16, ox + 118, oy + sh - 12],
                fill=(60, 70, 95))
    for wy in range(oy + 24, oy + sh - 16, 10):
        g.rectangle([ox + 94, wy, ox + 110, wy + 4], fill=(250, 210, 90))
    # dome hall, right
    g.rectangle([ox + 130, oy + 40, ox + sw - 14, oy + sh - 12],
                fill=(245, 240, 225))
    g.pieslice([ox + 150, oy + 22, ox + 196, oy + 52], 180, 360,
               fill=(24, 90, 160))
    g.line([ox + 173, oy + 14, ox + 173, oy + 22], fill=(24, 90, 160),
           width=2)
    g.rectangle([ox + 138, oy + 52, ox + sw - 22, oy + 56],
                fill=(24, 90, 160))


def scene_kyiv(g, ox, oy, sw, sh):
    """Kyiv at dawn under attack: tower blocks, fires, smoke, dam hint."""
    g.rectangle([ox, oy, ox + sw, oy + sh], fill=(58, 66, 88))
    # pale dawn band
    g.rectangle([ox, oy + sh - 34, ox + sw, oy + sh], fill=(120, 110, 100))
    # tower blocks, left and centre
    g.rectangle([ox + 16, oy + 26, ox + 66, oy + sh - 12],
                fill=(38, 44, 60))
    g.rectangle([ox + 76, oy + 14, ox + 122, oy + sh - 12],
                fill=(30, 36, 52))
    g.rectangle([ox + 132, oy + 34, ox + 178, oy + sh - 12],
                fill=(44, 50, 68))
    for wx in range(ox + 24, ox + 58, 12):
        g.rectangle([wx, oy + 36, wx + 6, oy + 44], fill=(250, 210, 90))
    for wx in range(ox + 84, ox + 114, 12):
        g.rectangle([wx, oy + 24, wx + 6, oy + 32], fill=(250, 210, 90))
    # fire burst on the centre tower roof
    cx, cy = ox + 99, oy + 16
    g.polygon([(cx - 26, cy + 12), (cx - 16, cy - 4), (cx - 6, cy + 6),
               (cx, cy - 12), (cx + 8, cy + 4), (cx + 18, cy - 4),
               (cx + 26, cy + 12)], fill=(240, 120, 30))
    g.polygon([(cx - 14, cy + 12), (cx - 6, cy + 0), (cx, cy + 8),
               (cx + 8, cy + 0), (cx + 14, cy + 12)], fill=(250, 200, 60))
    # smoke drifting right
    g.ellipse([ox + 130, oy + 6, ox + 176, oy + 26], fill=(200, 200, 200))
    g.ellipse([ox + 170, oy + 2, ox + 214, oy + 20], fill=(180, 180, 180))
    # dam wall, right, with water below
    g.rectangle([ox + 226, oy + 44, ox + sw - 12, oy + sh - 12],
                fill=(90, 96, 104))
    g.rectangle([ox + 226, oy + 44, ox + sw - 12, oy + 52],
                fill=(120, 126, 134))
    g.rectangle([ox + 226, oy + sh - 12, ox + sw - 12, oy + sh],
                fill=(70, 110, 150))
    f = load_font(_SANSB, 13)
    g.text((ox + 14, oy + sh - 18), "KYIV, UKRAINE", font=f,
           fill=(255, 255, 255))


def scene_gaza(g, ox, oy, sw, sh):
    """Rain over flooded tent rows in a Gaza displacement camp."""
    g.rectangle([ox, oy, ox + sw, oy + sh], fill=(150, 168, 186))
    # rain streaks
    for rx in range(ox + 8, ox + sw - 4, 22):
        g.line([rx, oy + 4, rx - 6, oy + 26], fill=(230, 238, 244), width=2)
        g.line([rx + 10, oy + 30, rx + 4, oy + 52], fill=(220, 230, 238),
               width=2)
    # tent rows, back then front
    for i, tx in enumerate(range(ox + 18, ox + sw - 60, 62)):
        ty = oy + 34 + (i % 2) * 8
        g.polygon([(tx, ty + 26), (tx + 24, ty), (tx + 48, ty + 26)],
                  fill=(245, 242, 232), outline=(120, 118, 110), width=2)
    for i, tx in enumerate(range(ox + 8, ox + sw - 46, 54)):
        ty = oy + 58 + (i % 2) * 6
        g.polygon([(tx, ty + 24), (tx + 21, ty), (tx + 42, ty + 24)],
                  fill=(232, 228, 216), outline=(100, 98, 90), width=2)
    # flood water at the bottom
    g.rectangle([ox, oy + sh - 14, ox + sw, oy + sh], fill=(24, 90, 160))
    g.line([ox, oy + sh - 14, ox + sw, oy + sh - 14], fill=(180, 210, 235),
           width=2)
    f = load_font(_SANSB, 13)
    # caption starts right of the number badge (badge covers ox+3..ox+29)
    g.text((ox + 36, oy + 6), "GAZA CAMPS", font=f, fill=(20, 40, 70))


# ---------------------------------------------------------------- world map

# Coarse continent outlines. Schematic but recognisable. Kept as a
# name-keyed map so the draw order (insertion order) stays fixed.
CONTINENTS = {
    "North America": [(-168, 66), (-140, 70), (-125, 71), (-110, 68),
                      (-95, 69), (-85, 66), (-80, 73), (-65, 62),
                      (-55, 52), (-60, 46), (-70, 42), (-75, 35),
                      (-81, 26), (-90, 21), (-97, 26), (-105, 20),
                      (-110, 23), (-117, 33), (-125, 40), (-125, 49),
                      (-135, 58), (-155, 58), (-168, 66)],
    "Greenland": [(-58, 64), (-45, 60), (-32, 68), (-40, 76),
                  (-58, 76), (-58, 64)],
    "South America": [(-80, 9), (-72, 12), (-62, 11), (-52, 5),
                      (-44, -3), (-35, -8), (-40, -20), (-48, -28),
                      (-58, -38), (-65, -45), (-70, -54), (-74, -40),
                      (-72, -20), (-80, -5), (-80, 9)],
    "Africa": [(-17, 15), (-10, 31), (0, 36), (10, 37), (20, 32),
               (32, 31), (35, 28), (43, 12), (51, 11), (46, -1),
               (40, -15), (33, -26), (26, -34), (18, -35), (12, -18),
               (9, 4), (-8, 5), (-17, 15)],
    "Eurasia": [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 58),
                (10, 62), (18, 69), (30, 70), (45, 68), (60, 69),
                (75, 72), (100, 76), (130, 72), (160, 70), (178, 65),
                (162, 60), (158, 52), (142, 50), (135, 43), (127, 40),
                (122, 31), (110, 20), (105, 9), (100, 8), (92, 16),
                (88, 22), (80, 13), (75, 8), (68, 22), (60, 25),
                (52, 26), (48, 30), (43, 36), (36, 36), (30, 36),
                (23, 40), (19, 42), (12, 44), (3, 43), (-2, 37),
                (-10, 36)],
    "South-East Asia islands": [(95, 5), (105, -2), (115, -5),
                                (120, -10), (110, -8), (100, 0), (95, 5)],
    "Australia": [(113, -22), (114, -32), (120, -34), (130, -32),
                  (137, -35), (140, -38), (147, -39), (150, -37),
                  (153, -27), (146, -19), (142, -11), (136, -12),
                  (130, -13), (122, -17), (113, -22)],
}

# Pins are STORY numbers, matching the numbered cards 1-6 and the
# numbered brief list 7-44. dx/dy fan the crowded Eurasia badges apart;
# a dot marks the true spot and a leader line joins it to the badge.
PINS = [
    {"n": 1, "label": "Gambia", "lon": -17, "lat": 13, "dx": -14, "dy": 10},
    {"n": 2, "label": "Reko Diq", "lon": 62, "lat": 29, "dx": 18, "dy": 12},
    {"n": 3, "label": "Fort Hood", "lon": -97, "lat": 31, "dx": 0, "dy": 0},
    {"n": 4, "label": "Kyiv", "lon": 30, "lat": 50, "dx": -22, "dy": 12},
    {"n": 5, "label": "Gaza", "lon": 34, "lat": 31, "dx": -10, "dy": 22},
    {"n": 6, "label": "Doha", "lon": 51, "lat": 25, "dx": -16, "dy": 12},
    {"n": 7, "label": "Sydney", "lon": 151, "lat": -34, "dx": 0, "dy": 0},
    {"n": 8, "label": "La Paz", "lon": -68, "lat": -16, "dx": -16, "dy": 12},
    {"n": 9, "label": "Guanare", "lon": -69, "lat": 9, "dx": 14, "dy": 12},
    {"n": 10, "label": "Rome", "lon": 12, "lat": 42, "dx": 18, "dy": -12},
    {"n": 11, "label": "Wembley", "lon": 0, "lat": 52, "dx": -26, "dy": -12},
    {"n": 12, "label": "Geneva", "lon": 6, "lat": 46, "dx": 16, "dy": 14},
    {"n": 13, "label": "Sarov", "lon": 43, "lat": 54, "dx": 20, "dy": -14},
    {"n": 42, "label": "Tunisia", "lon": 10, "lat": 34, "dx": -16, "dy": 12},
]


def project(lon, lat, ox, oy, sw, sh):
    px = ox + (lon + 180) / 360.0 * sw
    py = oy + (90 - lat) / 180.0 * sh
    return px, py


def draw_map(g, ox, oy, sw, sh):
    g.rectangle([ox, oy, ox + sw, oy + sh], fill=OCEAN)
    for poly in CONTINENTS.values():
        pts = [project(lon, lat, ox + 6, oy + 4, sw - 12, sh - 8)
               for lon, lat in poly]
        g.polygon(pts, fill=LAND, outline=(140, 150, 138))
    for pin in PINS:
        num = pin["n"]
        px, py = project(pin["lon"], pin["lat"], ox + 6, oy + 4,
                         sw - 12, sh - 8)
        bx, by = px + pin["dx"], py + pin["dy"]
        if pin["dx"] or pin["dy"]:
            g.line([px, py, bx, by], fill=(120, 110, 100), width=1)
            g.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED,
                      outline=(255, 255, 255), width=1)
        r = 8
        g.ellipse([bx - r, by - r, bx + r, by + r], fill=RED,
                  outline=(255, 255, 255), width=2)
        f = load_font(_SANSB, 10)
        tw = g.textlength(str(num), font=f)
        g.text((bx - tw / 2, by - 7), str(num), font=f,
               fill=(255, 255, 255))

# ---------------------------------------------------------------- cards

def draw_card(g, ox, oy, cw, ch, num, scene, kick, head, deck, src,
              status, large):
    """One pictured story card. large=True: lead size, else medium."""
    g.rectangle([ox, oy, ox + cw, oy + ch], fill=(255, 255, 255),
                outline=RULE, width=1)
    scene_h = 132 if large else 88
    scene(g, ox + 1, oy + 1, cw - 2, scene_h)
    story_badge(g, ox + 16, oy + 16, num)
    yy = oy + scene_h + 10
    yy = kick_line(g, ox + 10, yy, kick)
    head_size = 19 if large else 16
    head_floor = 13 if large else 12
    hf = fit_font(g, head, _SERIFB, head_size, cw - 20, head_floor)
    g.text((ox + 10, yy), head, font=hf, fill=INK)
    yy += hf.size + 4
    deck_size = 12 if large else 11
    deck_step = 16 if large else 15
    max_deck = 3 if large else 2
    bf = load_font(_SANS, deck_size)
    lines = split_lines(g, deck, bf, cw - 20)
    assert len(lines) <= max_deck, \
        "card %d deck overflows: %r" % (num, deck)
    for line in lines:
        g.text((ox + 10, yy), line, font=bf, fill=(50, 48, 44))
        yy += deck_step
    # source line + status pill on the card's bottom row
    src_line(g, ox + 10, oy + ch - 16, src)
    pill(g, ox + cw - 8, oy + ch - 18, status)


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

# Pool stories 7-44 in pool order, as named records. Texts shortened
# to fit the 3-column briefs block (322px per column).
BRIEFS = [
    {"n": 7, "k": "SYDNEY", "s": "Fire bans hold; cooler air today."},
    {"n": 8, "k": "BOLIVIA", "s": "Diesel strike enters day six."},
    {"n": 9, "k": "VENEZUELA", "s": "González joins Machado at Coromoto."},
    {"n": 10, "k": "MELONI", "s": "Opens Atreju festival in Rome."},
    {"n": 11, "k": "UEFA", "s": "Eight second legs decide Brazil 2027."},
    {"n": 12, "k": "CHESS", "s": "Rest day; Sindarov leads 5.5–3.5."},
    {"n": 13, "k": "SAROV", "s": "Five killed at arms centre; no radiation risk."},
    {"n": 14, "k": "RBI", "s": "Repo rate up 50bp to 6%."},
    {"n": 15, "k": "US JOBS", "s": "Jobs lost in Nov; jobless 4%."},
    {"n": 16, "k": "NVIDIA", "s": "Huang testimony out; hearing 10 Dec."},
    {"n": 17, "k": "P-256", "s": "Browsers drop the standard."},
    {"n": 18, "k": "GERMANY", "s": "Summons envoy over embassy hit."},
    {"n": 19, "k": "SPICEJET", "s": "Halted 5–10 Dec; back 11 Dec."},
    {"n": 20, "k": "LEBANON", "s": "Grenade wounds 3 soldiers."},
    {"n": 21, "k": "VANCE", "s": "Iran outreach with Gulf states."},
    {"n": 22, "k": "G20", "s": "Trump: Putin to skip Florida."},
    {"n": 23, "k": "UN CHIEF", "s": "LatAm wants one of its own."},
    {"n": 24, "k": "SYRIA", "s": "Won't pay Assad-era debts."},
    {"n": 25, "k": "BOLTON", "s": "Ex-adviser jailed 6 months."},
    {"n": 26, "k": "MADAGASCAR", "s": "Warrant for ex-president."},
    {"n": 27, "k": "HASINA", "s": "Ex-PM plans return home."},
    {"n": 28, "k": "KIM", "s": "Ends China visit after Xi talks."},
    {"n": 29, "k": "INDIA POLITICS", "s": "Quota, delimitation pass."},
    {"n": 30, "k": "AMARINDER", "s": "Singh rejoins Congress."},
    {"n": 31, "k": "MAMATA", "s": "Apologises to Bengal voters."},
    {"n": 32, "k": "HORN AID", "s": "UN seeks $2.8bn for hunger."},
    {"n": 33, "k": "BANGLADESH AID", "s": "ADB gives $350m for schools."},
    {"n": 34, "k": "EL NIÑO", "s": "WMO: may run into 2027."},
    {"n": 35, "k": "HONG KONG", "s": "Wong appeals 10-year term."},
    {"n": 36, "k": "WORLD SOIL DAY", "s": "Also Volunteer Day today."},
    {"n": 37, "k": "NARANG", "s": "To lead Olympic body."},
    {"n": 38, "k": "CHEETAH", "s": "Four cubs born at Kuno."},
    {"n": 39, "k": "CRICKET", "s": "Andhra, Baroda reach final."},
    {"n": 40, "k": "KASHMIR", "s": "Rain, snow end dry spell."},
    {"n": 41, "k": "NBA", "s": "Cunningham out for Cup tie."},
    {"n": 42, "k": "TUNISIA", "s": "23 migrants die off coast."},
    {"n": 43, "k": "BITCOIN", "s": "Below $50k; worst week since 2022."},
    {"n": 44, "k": "KZN STORMS", "s": "Storms sweep coast; alerts out."},
]

TIMELINE = [
    {"t": "00:37", "s": "Grenade wounds soldiers"},
    {"t": "08:00", "s": "Gambia polls open"},
    {"t": "MIDDAY", "s": "Doha Forum opens"},
    {"t": "17:00", "s": "Gambia polls close"},
    {"t": "17:30", "s": "England v Ukraine"},
    {"t": "19:17", "s": "Hasan executed"},
]

STATS = [
    {"k": "GAMBIA VOTERS", "v": "1,146,474"},
    {"k": "REKO DIQ", "v": "8 hostages"},
    {"k": "LAST EXECUTION", "v": "1961"},
    {"k": "GAZA CAMPS", "v": "12 flooded"},
    {"k": "DRONES LAUNCHED", "v": "123"},
    {"k": "DOHA FORUM", "v": "24th"},
]

DATECHECK_NOT5 = ("DATE CHECK — NOT 5 DEC · Kyiv embassy strike (2 Dec) · "
                  "Sydney 40°C peak (4 Dec) · Bitcoin slide (4 Dec US) · "
                  "Joshua Wong appeal (4 Dec)")
DATECHECK_EXCL = ("EXCLUDED — WHAT WAS LEFT OUT, AND WHY:  Seized-oil-tanker "
                  "ruling (could not verify) · Kyiv strike counts only via "
                  "its 4 Dec follow-up")


def render_page():
    img = _Image.new("RGB", (W, H), PAPER)
    g = _ImageDraw.Draw(img)
    yy = 0

    # ---- masthead: the DATE is the headline (84)
    g.rectangle([0, 0, W, 80], fill=NAVY)
    g.rectangle([0, 80, W, 84], fill=GOLD)
    f3 = load_font(_SANSB, 11)
    g.text((14, 8), "THE WORLD TODAY", font=f3, fill=(255, 214, 120))
    tag = "44 STORIES  •  6 CONTINENTS  •  EVERY ITEM SOURCED"
    g.text((W - 14 - g.textlength(tag, font=f3), 8), tag, font=f3,
           fill=(190, 205, 230))
    f = fit_font(g, "SATURDAY 5 DECEMBER 2026", _SERIFB, 42, W - 28, 30)
    centre(g, 0, W, 24, "SATURDAY 5 DECEMBER 2026", f, (255, 255, 255))
    f2 = load_font(_SANS, 12)
    centre(g, 0, W, 64,
           "Gambia counts its marbles  •  Reko Diq siege ends  •  "
           "Hasan executed  •  12 killed in Ukraine",
           f2, (255, 214, 120))
    yy = 84

    # ---- stats strip (34)
    g.rectangle([0, yy, W, yy + 34], fill=PAPER2)
    g.line([0, yy + 34, W, yy + 34], fill=RULE, width=1)
    seg = W / len(STATS)
    for i, stat in enumerate(STATS):
        xx = i * seg
        fk = load_font(_SANSB, 10)
        fv = load_font(_SERIFB, 14)
        g.text((xx + 12, yy + 3), stat["k"], font=fk, fill=RED)
        g.text((xx + 12, yy + 17), stat["v"], font=fv, fill=INK)
        if i:
            g.line([xx, yy + 4, xx, yy + 30], fill=RULE, width=1)
    yy += 34

    # ---- timeline strip, promoted to the top (30)
    g.rectangle([0, yy, W, yy + 30], fill=NAVY2)
    lab_w = 128
    fl = load_font(_SANSB, 10)
    g.text((12, yy + 9), "THE DAY IN UTC", font=fl, fill=(255, 214, 120))
    seg = (W - lab_w) / len(TIMELINE)
    ft = load_font(_SANSB, 10)
    fv = load_font(_SANS, 10)
    for i, beat in enumerate(TIMELINE):
        xx = lab_w + i * seg
        g.text((xx + 8, yy + 3), beat["t"], font=ft, fill=(255, 214, 120))
        g.text((xx + 8, yy + 16), beat["s"], font=fv, fill=(255, 255, 255))
    yy += 30

    # ---- leads (252) then mediums (184)
    gap = 12
    cw = (W - 24 - 2 * gap) // 3
    for i, (num, scene, kick, head, deck, src, status) in enumerate(LEADS):
        draw_card(g, 12 + i * (cw + gap), yy, cw, 252, num, scene, kick,
                  head, deck, src, status, True)
    yy += 252 + 8
    for i, (num, scene, kick, head, deck, src, status) in enumerate(MEDIUMS):
        draw_card(g, 12 + i * (cw + gap), yy, cw, 184, num, scene, kick,
                  head, deck, src, status, False)
    yy += 184 + 8

    # ---- map + story-numbered pin key (120)
    g.rectangle([0, yy, W, yy + 120], fill=(255, 255, 255))
    g.line([0, yy, W, yy], fill=RULE, width=1)
    g.line([0, yy + 120, W, yy + 120], fill=RULE, width=1)
    f = load_font(_SANSB, 12)
    g.text((12, yy + 4), "WHERE IT HAPPENED  —  PINS ARE STORY NUMBERS",
           font=f, fill=RED)
    draw_map(g, 12, yy + 22, 620, 92)
    # pin key, three columns
    fk = load_font(_SANS, 10)
    for i, pin in enumerate(PINS):
        num = pin["n"]
        label = pin["label"]
        col = i // 5
        row = i % 5
        kx = 650 + col * 122
        ky = yy + 24 + row * 15
        g.ellipse([kx, ky + 1, kx + 13, ky + 14], fill=RED)
        fnum = load_font(_SANSB, 9)
        s = str(num)
        tw = g.textlength(s, font=fnum)
        g.text((kx + (13 - tw) / 2, ky + 3), s, font=fnum,
               fill=(255, 255, 255))
        g.text((kx + 18, ky + 2), label, font=fk, fill=INK)
    yy += 120 + 8

    # ---- brief list, numbered 7-44, 3 columns (218)
    f = load_font(_SANSB, 12)
    g.text((12, yy + 2), "ALSO TODAY  —  38 MORE STORIES", font=f, fill=RED)
    g.line([12, yy + 19, W - 12, yy + 19], fill=RULE, width=1)
    bw = (W - 24 - 2 * 16) // 3
    bf = load_font(_SANS, 11)
    bfb = load_font(_SANSB, 11)
    for i, brief in enumerate(BRIEFS):
        num = brief["n"]
        k = brief["k"]
        s = brief["s"]
        col = i % 3
        row = i // 3
        bx = 12 + col * (bw + 16)
        by = yy + 23 + row * 15
        head = "%d. %s  " % (num, k)
        g.text((bx, by), head, font=bfb, fill=RED)
        kw = g.textlength(head, font=bfb)
        assert g.textlength(s, font=bf) <= bw - kw, \
            "brief %d overflows: %r" % (num, s)
        g.text((bx + kw, by), s, font=bf, fill=INK)
    yy += 218 + 4

    # ---- DATE CHECK, double: orange NOT-5-DEC + red EXCLUDED (54)
    g.rectangle([0, yy, W, yy + 27], fill=ORANGE)
    fnot = load_font(_SANSB, 11)
    assert g.textlength(DATECHECK_NOT5, font=fnot) <= W - 24, \
        "datecheck NOT-5-DEC overflows"
    centre(g, 0, W, yy + 7, DATECHECK_NOT5, fnot, (255, 255, 255))
    g.rectangle([0, yy + 27, W, yy + 54], fill=DARKRED)
    fex = load_font(_SANS, 10)
    assert g.textlength(DATECHECK_EXCL, font=fex) <= W - 24, \
        "datecheck EXCLUDED overflows"
    centre(g, 0, W, yy + 27 + 9, DATECHECK_EXCL, fex, (255, 255, 255))
    yy += 54

    # ---- footer (20): status-pill legend + sources
    g.rectangle([0, yy, W, H], fill=NAVY)
    assert yy + 20 == H, "layout ends at %d, not %d" % (yy + 20, H)
    ff3 = load_font(_SANS, 9)
    foot = ("CONFIRMED 2+ outlets · OFFICIAL agency/data · REPORTED one "
            "outlet · CLAIM unverified — Scenes are drawn illustrations. "
            "Sources: Reuters, AP, BBC, CNN, Al Jazeera, WHO, WSJ")
    assert g.textlength(foot, font=ff3) <= W - 24, "footer overflows"
    centre(g, 0, W, yy + 5, foot, ff3, (190, 205, 230))
    return img


def main():
    img = render_page()
    img.save(OUT, format="PNG", optimize=True)
    data = open(OUT, "rb").read()
    print("wrote %s: %d bytes, md5 %s, %s"
          % (OUT, len(data), _hashlib.md5(data).hexdigest(), img.size))


if __name__ == "__main__":
    main()
