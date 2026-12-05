"""Render the 5 December 2026 front page, v2 (Pillow, deterministic).

v2 H2: one numbered, date-first story system. The date is the giant
masthead headline; every pictured card carries a red number badge 1-6;
the brief list is numbered 7-34 in pool order so all 34 stories are
visible and countable; the map is re-pinned to story numbers; the
six-beat timeline moves up under the numbers strip; DATE CHECK is a
full content strip; the Bitcoin lead is a trading-floor scene with the
candle chart embedded inside a wall screen. Drawn from the verified
stories in stories.md; no new facts.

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

def scene_bitcoin(d, x, y, w, h):
    """Trading floor at night: the candle chart lives INSIDE a wall screen."""
    d.rectangle([x, y, x + w, y + h], fill=(14, 24, 44))
    # back wall + floor
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(30, 44, 66))
    # window with skyline, left (clear of badge 1)
    d.rectangle([x + 36, y + 10, x + 100, y + 58], fill=(24, 40, 66),
                outline=(70, 88, 116), width=2)
    for bx, bh in [(42, 22), (58, 32), (74, 18), (86, 28)]:
        d.rectangle([x + bx, y + 58 - bh, x + bx + 10, y + 58],
                    fill=(10, 18, 34))
        for wy in (y + 58 - bh + 4, y + 58 - bh + 12):
            d.rectangle([x + bx + 2, wy, x + bx + 8, wy + 3],
                        fill=(250, 210, 90))
    # wall screen with the chart inside it
    sx0, sy0, sx1, sy1 = x + 112, y + 8, x + w - 10, y + h - 28
    d.rectangle([sx0, sy0, sx1, sy1], fill=(8, 14, 28),
                outline=(96, 110, 134), width=3)
    for gy in range(sy0 + 12, sy1 - 8, 14):
        d.line([sx0 + 6, gy, sx1 - 6, gy], fill=(38, 52, 78), width=1)
    candles = [(0.55, 0.62), (0.52, 0.60), (0.48, 0.56), (0.50, 0.57),
               (0.44, 0.52), (0.40, 0.47), (0.36, 0.44), (0.30, 0.38),
               (0.26, 0.33), (0.20, 0.28)]
    n = len(candles)
    cw = (sx1 - sx0 - 20) / n
    for i, (o, c) in enumerate(candles):
        cx = sx0 + 10 + i * cw + cw / 2
        yo, yc = sy0 + (sy1 - sy0) * (1 - o), sy0 + (sy1 - sy0) * (1 - c)
        d.line([cx, sy0 + (sy1 - sy0) * (1 - max(o, c)) - 4,
                cx, sy0 + (sy1 - sy0) * (1 - min(o, c)) + 4],
               fill=(220, 80, 70), width=2)
        d.rectangle([cx - cw * 0.28, min(yo, yc), cx + cw * 0.28, max(yo, yc)],
                    fill=(220, 80, 70))
    ly = sy0 + (sy1 - sy0) * 0.62
    for lx in range(sx0 + 5, sx1 - 5, 9):
        d.line([lx, ly, lx + 5, ly], fill=(255, 210, 90), width=2)
    f = font(SANS_B, 11)
    d.text((sx0 + 6, ly - 16), "$50,000", font=f, fill=(255, 210, 90))
    # big down arrow inside the screen
    ax, ay = sx1 - 44, sy0 + 8
    d.polygon([(ax, ay), (ax + 26, ay), (ax + 26, ay + 18), (ax + 36, ay + 18),
               (ax + 13, ay + 42), (ax - 10, ay + 18), (ax, ay + 18)],
              fill=(220, 60, 50))
    f2 = font(SANS_B, 13)
    d.text((x + 12, y + h - 20), "BELOW $50,000", font=f2, fill=(255, 255, 255))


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
    d.rectangle([x, y, x + w, y + h], fill=(168, 190, 214))
    # sky + clouds
    d.ellipse([x + 20, y + 14, x + 90, y + 40], fill=(235, 240, 245))
    d.ellipse([x + 60, y + 8, x + 130, y + 34], fill=(240, 244, 248))
    # flag pole + US flag (schematic)
    d.line([x + 30, y + 20, x + 30, y + h - 10], fill=(60, 60, 60), width=3)
    d.rectangle([x + 30, y + 22, x + 96, y + 62], fill=(178, 34, 52))
    for sy in range(y + 28, y + 60, 10):
        d.rectangle([x + 30, sy, x + 96, sy + 4], fill=(255, 255, 255))
    d.rectangle([x + 30, y + 22, x + 58, y + 44], fill=(30, 50, 110))
    # base gate
    d.rectangle([x + 150, y + 70, x + w - 16, y + h - 8], fill=(190, 180, 160))
    d.rectangle([x + 162, y + 82, x + w - 28, y + h - 8], fill=(120, 110, 95))
    d.text((x + 168, y + 88), "FORT HOOD", font=font(SANS_B, 15), fill=(240, 235, 220))
    d.text((x + 168, y + 110), "TEXAS", font=font(SANS_B, 12), fill=(220, 215, 200))
    # clock badge
    cx, cy, r = x + w - 52, y + 40, 26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
              outline=(30, 30, 30), width=2)
    d.line([cx, cy, cx, cy - 16], fill=(30, 30, 30), width=2)
    d.line([cx, cy, cx + 11, cy + 6], fill=(30, 30, 30), width=2)
    f = font(SANS_B, 13)
    d.text((x + 8, y + h - 24), "1 P.M. CT", font=f, fill=(20, 30, 55))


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


def scene_rbi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 228, 200))
    # bank building, top half only
    d.polygon([(x + 30, y + 34), (x + w // 2, y + 18), (x + w - 30, y + 34)],
              fill=(150, 40, 40))
    d.rectangle([x + 34, y + 34, x + w - 34, y + 58], fill=(210, 190, 150))
    for i in range(5):
        cx = x + 52 + i * ((w - 104) // 4)
        d.rectangle([cx - 7, y + 40, cx + 7, y + 54], fill=(245, 240, 225))
    d.rectangle([x + 30, y + 54, x + w - 30, y + 60], fill=(150, 40, 40))
    f = font(SERIF_B, 26)
    s = "6%"
    tw = d.textlength(s, font=f)
    d.text((x + (w - tw) / 2, y + 62), s, font=f, fill=(150, 40, 40))
    f2 = font(SANS_B, 12)
    d.text((x + 34, y + 6), "RESERVE BANK OF INDIA", font=f2, fill=(120, 30, 30))


def scene_crypto(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 36, 52))
    # browser window
    d.rectangle([x + 16, y + 18, x + w - 16, y + h - 16], fill=(240, 242, 245),
                outline=(120, 130, 140), width=2)
    d.rectangle([x + 16, y + 18, x + w - 16, y + 40], fill=(200, 208, 216))
    for i, c in enumerate([(205, 60, 50), (230, 180, 60), (70, 170, 90)]):
        d.ellipse([x + 44 + i * 18, y + 25, x + 56 + i * 18, y + 37], fill=c)
    # padlock, cracked (compact, stays inside the 96px scene)
    lx, ly = x + w // 2 - 17, y + 40
    d.arc([lx, ly, lx + 34, ly + 26], 180, 360, fill=(40, 60, 90), width=4)
    d.line([lx + 27, ly + 5, lx + 34, ly + 14], fill=(205, 60, 50), width=3)
    d.rounded_rectangle([lx - 4, ly + 20, lx + 38, ly + 42], 5, fill=(40, 60, 90))
    d.ellipse([lx + 11, ly + 26, lx + 23, ly + 38], fill=(250, 210, 90))
    f = font(SANS_B, 13)
    centre(d, x, x + w, y + h - 20, "P-256 DROPPED", f, (255, 255, 255))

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
# 7-34. dx/dy fan the crowded Eurasia badges apart; a dot marks the
# true spot and a leader line joins it to the badge.
PINS = [
    (2, "Reko Diq", 62, 29, 20, 14),
    (3, "Fort Hood", -97, 31, 0, 0),
    (4, "Sarov", 43, 54, 16, -14),
    (5, "India", 78, 21, 14, 14),
    (9, "Kyiv", 31, 50, -16, -14),
    (10, "Gaza", 34, 31, -20, 14),
    (11, "Lebanon", 36, 34, 0, 18),
    (17, "Madagascar", 47, -19, 0, 0),
    (19, "Beijing", 116, 40, 10, -14),
    (24, "Bangladesh", 90, 24, 16, -12),
    (26, "Hong Kong", 114, 22, 0, 14),
    (32, "Kashmir", 75, 34, 0, -16),
    (34, "Tunisia", 10, 34, 0, 0),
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

def draw_lead(d, x, y, w, h, num, scene, kick, headline, deck):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=RULE, width=1)
    scene(d, x + 1, y + 1, w - 2, 132)
    num_badge(d, x + 16, y + 16, num)
    yy = y + 142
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
    (1, scene_bitcoin, "MARKETS  •  CRYPTO",
     "Bitcoin sinks below $50,000",
     "Worst week since 2022 as an NSA warning on AI and encryption "
     "shakes crypto. Fear index hits a record low of 4."),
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
    (5, scene_rbi, "INDIA  •  ECONOMY",
     "RBI lifts rates to 6% in jumbo hike",
     "Repo rate up 50 points — the biggest rise since 2022 — as "
     "inflation tops 6%. Loans set to get dearer."),
    (6, scene_crypto, "TECH  •  ENCRYPTION",
     "Browsers ditch P-256 encryption",
     "Google and Mozilla move off the widely used standard after the "
     "NSA warns AI advances threaten today's cryptography."),
]

# (number, label, one-line story) — pool stories 6,7,9..34 in pool order.
BRIEFS = [
    (7, "US JOBS", "US sheds jobs in November; jobless rate falls to 4%."),
    (8, "NVIDIA", "Huang's China-chip testimony out; hearing 10 Dec."),
    (9, "UKRAINE", "Germany summons Russia's envoy over embassy hit."),
    (10, "GAZA", "Winter rain floods camps for displaced families."),
    (11, "LEBANON", "Grenade attack wounds three soldiers amid protests."),
    (12, "VANCE", "Coordinates Iran outreach with Gulf states."),
    (13, "G20", "Trump: Putin will skip the Florida summit."),
    (14, "UN CHIEF", "LatAm bloc urges quick pick; wants one of its own."),
    (15, "SYRIA", "Damascus will not pay Assad-era debts to Russia, Iran."),
    (16, "BOLTON", "Ex-Trump adviser jailed for six months."),
    (17, "MADAGASCAR", "Warrant issued for ex-president Rajoelina."),
    (18, "HASINA", "Ex-PM says she plans to return home."),
    (19, "KOREA", "Kim Jong Un ends China visit after meeting Xi."),
    (20, "INDIA POLITICS", "Parliament passes women's quota, delimitation bills."),
    (21, "AMARINDER", "Singh rejoins Congress ahead of Punjab polls."),
    (22, "MAMATA", "Banerjee apologises to Bengal voters."),
    (23, "HORN AID", "UN appeals for $2.8bn to fight hunger."),
    (24, "BANGLADESH AID", "ADB approves $350m for education."),
    (25, "EL NIÑO", "WMO warns it may persist into 2027."),
    (26, "HONG KONG", "Joshua Wong appeals 10-year sentence."),
    (27, "WORLD SOIL DAY", "Also International Volunteer Day today."),
    (28, "CHESS", "Game 9 drawn; Sindarov leads Gukesh by two."),
    (29, "INDIA SPORT", "Narang to lead Indian Olympic body."),
    (30, "CHEETAH", "Four cubs born at Kuno National Park."),
    (31, "CRICKET", "Andhra and Baroda reach T20 final."),
    (32, "KASHMIR", "Rain and snow end prolonged dry spell."),
    (33, "NBA", "Cunningham out for Cup quarter-final."),
    (34, "MIGRANTS", "At least 23 die as boat sinks off Tunisia."),
]

TIMELINE = [
    ("DAWN", "Grenade wounds soldiers"),
    ("MORNING", "RBI hikes rates to 6%"),
    ("MIDDAY", "Sarov: five killed"),
    ("AFTERNOON", "Fort Hood execution cleared"),
    ("EVENING", "Hostages at Reko Diq"),
    ("NIGHT", "Bitcoin below $50,000"),
]

STATS = [
    ("BITCOIN", "below $50,000"),
    ("SAROV BLAST", "5 killed"),
    ("RBI RATE", "6.00%  (+50bp)"),
    ("TUNISIA BOAT", "23 dead"),
    ("FEAR INDEX", "4 / 100"),
    ("HORN AID", "$2.8bn"),
]

DATECHECK_LINES = [
    "Seized-oil-tanker ruling: left out — could not verify in time.",
    "Kyiv embassy strike (2 Dec) counts only via its 4 Dec follow-up.",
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
    tag = "34 STORIES  •  5 CONTINENTS"
    d.text((W - 14 - d.textlength(tag, font=f3), 8), tag, font=f3,
           fill=(190, 205, 230))
    f = fit(d, "SATURDAY 5 DECEMBER 2026", SERIF_B, 42, W - 28, 30)
    centre(d, 0, W, 24, "SATURDAY 5 DECEMBER 2026", f, (255, 255, 255))
    f2 = font(SANS, 12)
    centre(d, 0, W, 64,
           "Bitcoin below $50,000  •  Hostages seized at Reko Diq  •  "
           "Fort Hood execution set for today",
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
    for i, (num, scene, kick, head, deck) in enumerate(LEADS):
        draw_lead(d, 12 + i * (cw + gap), y, cw, 252, num, scene, kick,
                  head, deck)
    y += 252 + 8

    # ---- mediums (184)
    for i, (num, scene, kick, head, deck) in enumerate(MEDIUMS):
        draw_medium(d, 12 + i * (cw + gap), y, cw, 184, num, scene, kick,
                    head, deck)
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

    # ---- brief list, numbered 7-34 (232)
    f = font(SANS_B, 12)
    d.text((12, y + 2), "ALSO TODAY  —  28 MORE STORIES", font=f, fill=RED)
    d.line([12, y + 19, W - 12, y + 19], fill=RULE, width=1)
    bw = (W - 24 - 16) // 2
    bf = font(SANS, 11)
    bfb = font(SANS_B, 11)
    for i, (num, k, s) in enumerate(BRIEFS):
        col = i % 2
        row = i // 2
        bx = 12 + col * (bw + 16)
        by = y + 23 + row * 15
        head = "%d. %s  " % (num, k)
        d.text((bx, by), head, font=bfb, fill=RED)
        kw = d.textlength(head, font=bfb)
        assert d.textlength(s, font=bf) <= bw - kw, \
            "brief %d overflows: %r" % (num, s)
        d.text((bx + kw, by), s, font=bf, fill=INK)
    y += 232 + 4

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
           "WSJ, BBC, CNN, AP, The Hindu",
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
