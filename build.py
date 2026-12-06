#!/usr/bin/env python3
"""NI05 v19 — "Bitcoin mid replaces Sarov mid".

Draws entry.png (1024x1024) for the news-image-20261205 campaign from
the v19 prose spec. Pillow only, deterministic: no randomness, no
timestamps, fixed draw order. Run: python3 build.py  (writes entry.png
next to this file).

Layout (v16 frame, verbatim): masthead 0-76, gold rule 76-79, numbers
strip 79-112, UTC timeline 112-136, heroes 136-362, mids row 1
366-508, mids row 2 512-654, map 658-784, briefs 788-959, footer
959-1024. The ONLY content change vs v16 is mid 5 Sarov -> Bitcoin
markets mid, and Sarov demoted to brief 30.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = "#FAF7EE"
NAVY = "#0D2042"
RED = "#C81E1E"
GOLD = "#F6CF76"
BORDER = "#968C78"
SEA = "#CFE3EE"
LAND = "#D9C89A"
LAND_OUT = "#B7A67E"
MUTED = "#6B6355"
DARK = "#1A1A1A"
PILLS = {
    "CONFIRMED": "#1E7A34",
    "OFFICIAL": "#1D4E9E",
    "REPORTED": "#B97A0A",
    "CLAIM": "#7B2D8B",
}
FONT_DIR = "/usr/share/fonts/truetype/liberation"
SERIF_B = "LiberationSerif-Bold.ttf"
SANS = "LiberationSans-Regular.ttf"
SANS_B = "LiberationSans-Bold.ttf"

_FONTS = {}


def font(name, size):
    key = (name, size)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    return _FONTS[key]


def tw(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines, each <= max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if tw(draw, trial, fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def vgrad(draw, x0, y0, x1, y1, top, bottom):
    """Vertical gradient band, drawn as 1px-high strips."""
    import colorsys

    def rgb(hexcol):
        hexcol = hexcol.lstrip("#")
        return tuple(int(hexcol[i : i + 2], 16) for i in (0, 2, 4))

    t, b = rgb(top), rgb(bottom)
    height = max(1, y1 - y0)
    for i in range(height):
        f = i / height
        col = tuple(round(t[j] + (b[j] - t[j]) * f) for j in range(3))
        draw.line([(x0, y0 + i), (x1, y0 + i)], fill=col)


def badge(draw, cx, cy, r, number):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    draw.text((cx, cy), str(number), font=font(SANS_B, 11 if r >= 11 else 10),
              fill="white", anchor="mm")


def tag_chip(draw, x_right, y, text):
    """Red scene-tag chip, right-aligned at x_right, top y."""
    fnt = font(SANS_B, 9)
    w = int(tw(draw, text, fnt)) + 10
    x0 = x_right - w
    draw.rounded_rectangle([x0, y, x_right, y + 15], radius=4, fill=RED)
    draw.text((x0 + w / 2, y + 8), text, font=fnt, fill="white", anchor="mm")
    return x0


def pill(draw, x_right, y, text, height=14, size=9):
    fnt = font(SANS_B, size)
    w = int(tw(draw, text, fnt)) + 12
    x0 = x_right - w
    draw.rounded_rectangle([x0, y, x_right, y + height], radius=height // 2,
                           fill=PILLS[text])
    draw.text((x0 + w / 2, y + height / 2 + 1), text, font=fnt,
              fill="white", anchor="mm")
    return x0


# ---------------------------------------------------------------- data
HEROES = [
    {
        "n": 1, "kicker": "UKRAINE • WAR",
        "headline": "Russian strikes kill at least 12",
        "deck": ["123 drones and 25 cruise missiles overnight;",
                 "Kyiv hit, Kaniv dam on the Dnipro struck;",
                 "power cuts run all day in most regions."],
        "why": "Winter blackouts for millions.",
        "source": "Reuters · Al Jazeera", "pill": "CONFIRMED",
        "tag": "12 KILLED",
    },
    {
        "n": 2, "kicker": "UNITED STATES • JUSTICE",
        "headline": "Fort Hood gunman executed",
        "deck": ["Nidal Hasan, 56, shot dead at 1:17 p.m. CT",
                 "by a 14-soldier firing squad at Fort Hood;",
                 "first US military execution since 1961."],
        "why": "First military execution in 65 years.",
        "source": "Reuters · AP · US Army", "pill": "CONFIRMED",
        "tag": "1ST IN 65 YRS",
    },
    {
        "n": 3, "kicker": "PAKISTAN • SECURITY",
        "headline": "Reko Diq siege ends, 8 dead",
        "deck": ["Gunmen killed eight hostages — five Pakistanis,",
                 "an Australian and two South Africans;",
                 "troops kill all 7 attackers; 1,000+ evacuated."],
        "why": "A giant untapped copper-gold deposit.",
        "source": "AP · Pakistan govt", "pill": "CONFIRMED",
        "tag": "8 HOSTAGES DEAD",
    },
]

MIDS = [
    {"n": 4, "kicker": "THE GAMBIA • ELECTION",
     "headline": "Gambia votes on a third term",
     "deck": ["Seven candidates; 1.1m voters",
              "vote by marbles; results due."],
     "source": "IEC · Reuters", "pill": "CONFIRMED", "tag": "7 CANDIDATES"},
    {"n": 5, "kicker": "MARKETS • CRYPTO",
     "headline": "Bitcoin sinks below $50,000",
     "deck": ["Worst week since Nov 2022;",
              "Fear & Greed record low 4/100."],
     "source": "WSJ · Reuters", "pill": "CONFIRMED", "tag": "-18.5% WEEK"},
    {"n": 6, "kicker": "INDIA • AVIATION",
     "headline": "SpiceJet grounds scheduled flights",
     "deck": ["Halts flights 5–10 Dec;",
              "restart due 11 Dec."],
     "source": "Reuters · PTI", "pill": "CONFIRMED", "tag": "6-DAY HALT"},
    {"n": 7, "kicker": "QATAR • DIPLOMACY",
     "headline": "Doha Forum opens its 24th edition",
     "deck": ["6,750 delegates; 126 nations",
              "gather in Doha."],
     "source": "QNA · Doha Forum", "pill": "OFFICIAL", "tag": "24TH FORUM"},
    {"n": 8, "kicker": "AUSTRALIA • WEATHER",
     "headline": "Sydney cools after 40° heat",
     "deck": ["Fire bans hold; cooler air",
              "arrives after 40°C peak."],
     "source": "BoM · NSW RFS", "pill": "OFFICIAL", "tag": "40°C"},
    {"n": 9, "kicker": "GAZA • HUMANITARIAN",
     "headline": "Rain floods Gaza camps",
     "deck": ["Winter rain floods the camps;",
              "WHO: 570 meningitis cases."],
     "source": "Al Jazeera · WHO", "pill": "REPORTED", "tag": "FLOODED"},
    {"n": 10, "kicker": "SAUDI ARABIA • DEFENCE",
     "headline": "Saudis down Houthi missile",
     "deck": ["Coalition destroys missile",
              "aimed at Riyadh region."],
     "source": "Reuters · Coalition", "pill": "OFFICIAL",
     "tag": "INTERCEPTED"},
    {"n": 11, "kicker": "IRAN • GULF",
     "headline": "Iran says 5 tankers exploded",
     "deck": ["IRGC claims five tankers",
              "ablaze; no ship named."],
     "source": "IRNA · AP", "pill": "CLAIM", "tag": "IRAN'S CLAIM"},
    {"n": 12, "kicker": "CHINA • SPACE",
     "headline": "Tianwen-2 collects asteroid samples",
     "deck": ["Probe touches Kamo'oalewa",
              "at 03:59 UTC; first samples."],
     "source": "CNSA · Xinhua", "pill": "OFFICIAL", "tag": "FIRST SAMPLES"},
    {"n": 13, "kicker": "VENEZUELA • POLITICS",
     "headline": "Stones thrown at Machado convoy",
     "deck": ["Pro-government crowd pelts",
              "convoy; en route, unhurt."],
     "source": "Reuters · SNTP", "pill": "CONFIRMED", "tag": "CONVOY HIT"},
]

# briefs: (number, TAG, rest, source-tag). Text measured as bold prefix
# ("N. TAG ") + regular rest; source tag right-aligned at column edge.
BRIEFS = [
    (14, "BOLIVIA", "Diesel strike enters day six.", "Infobae"),
    (15, "MELONI", "Opens Atreju festival in Rome.", "Guardian"),
    (16, "UEFA", "Second legs decide Brazil 2027.", "UEFA"),
    (17, "US JOBS", "Jobs lost in Nov; jobless 4%.", "Reuters"),
    (18, "NVIDIA", "Huang testimony out.", "Reuters"),
    (19, "GERMANY", "Summons Russian envoy.", "BBC"),
    (20, "LEBANON", "Grenade wounds 3 soldiers.", "Al Jazeera"),
    (21, "VANCE", "Iran outreach with Gulf states.", "NDTV"),
    (22, "G20", "Trump: Putin to skip Florida.", "Reuters"),
    (23, "SYRIA", "Won't pay Assad-era debts.", "Jagran Josh"),
    (24, "BOLTON", "Ex-adviser jailed 6 months.", "NDTV"),
    (25, "MADAGASCAR", "Warrant for ex-president.", "Reuters"),
    (26, "INDIA", "Quota, delimitation pass.", "Studmentor"),
    (27, "HORN AID", "UN seeks $2.8bn for hunger.", "UN"),
    (28, "BANGLADESH AID", "ADB $350m for schools.", "ADB"),
    (29, "EL NIÑO", "WMO: may run into 2027.", "WMO"),
    (30, "SAROV", "Blast kills five at arms centre.", "Reuters · WSJ"),
    (31, "CHESS", "Sindarov leads Gukesh 5.5–3.5.", "FIDE"),
    (32, "RBI", "Repo rate up to 6%, biggest since 2022.", "WSJ"),
    (33, "P-256", "Dropped after NSA warning.", "Reuters"),
    (34, "TUNISIA", "23 migrants die as boat sinks.", "Reuters"),
    (35, "UGANDA", "Bus, taxi collide; 10 killed.", "Pearl Times"),
    (36, "CHELSEA", "Beat Liverpool 3-0 at home.", "Reuters"),
    (37, "F1", "Hadjar takes maiden pole in Abu Dhabi.", "F1"),
    (38, "HASINA", "Ex-PM plans return to Bangladesh.", "Jagran Josh"),
    (39, "NARANG", "Takes over Indian Olympic body.", "Jagran Josh"),
    (40, "CHEETAH", "Four cubs born at Kuno.", "Jagran Josh"),
]

STRIP = [
    ("UKRAINE KILLED", "12", 1),
    ("HOSTAGES DEAD", "8", 3),
    ("GAZA MENINGITIS", "570", 9),
    ("LAST US EXECUTION", "1961", 2),
    ("GAMBIA VOTERS", "1,146,474", 4),
    ("UGANDA KILLED", "10", 35),
]

TIMELINE = [
    ("00:37", "Grenade wounds soldiers"),
    ("03:59", "Tianwen-2 touches asteroid"),
    ("08:00", "Gambia polls open"),
    ("12:30", "Chelsea v Liverpool"),
    ("17:00", "Gambia polls close"),
    ("19:17", "Hasan pronounced dead"),
]

FOOTER_L1 = ("Not 5 Dec: Fujian fire 4 Dec · US F-16 crash 4 Dec · "
             "Nigeria Plateau 3–4 Dec · Sydney heat peak 4 Dec · "
             "Greek cyberattack 4 Dec · Mauritania boat 1 Dec.")
FOOTER_L2 = ("A RECORD, NOT A FORECAST: compiled 6 Dec 2026 from reports "
             "filed after 5 Dec ended in every time zone.")
FOOTER_L3 = ("Scenes are drawn illustrations, not photos. CONFIRMED 2+ "
             "outlets · OFFICIAL govt/agency · REPORTED single source · "
             "CLAIM unverified.")

# ---------------------------------------------------------------- scenes
# Every scene draws on its own RGB layer exactly the scene size, so no
# scene art can spill into a text block or a neighbouring card.

def scene_ukraine():
    w, h = 326, 106
    img = Image.new("RGB", (w, h), "#0A1633")
    d = ImageDraw.Draw(img)
    vgrad(d, 0, 0, w, 60, "#0A1633", "#1B2F5E")
    for sx, sy in [(30, 12), (70, 22), (110, 8), (150, 18), (190, 10),
                   (230, 20), (260, 8), (290, 16), (45, 30), (130, 28),
                   (205, 30), (275, 28)]:
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill="white")
    # explosion glow bottom-right + smoke plume
    d.ellipse([225, 45, 325, 105], fill="#E86A1E")
    d.ellipse([250, 60, 310, 100], fill="#F6CF76")
    d.ellipse([235, 30, 275, 62], fill="#5A5A5A")
    d.ellipse([255, 22, 290, 52], fill="#6E6E6E")
    # two power pylons with cross-arms and sagging cables
    for px in (60, 120):
        d.line([(px, 45), (px, 95)], fill="black", width=4)
        d.line([(px - 16, 50), (px + 16, 50)], fill="black", width=3)
        d.line([(px - 12, 62), (px + 12, 62)], fill="black", width=3)
    d.arc([44, 45, 136, 85], start=20, end=160, fill="black", width=2)
    # dark buildings with 6 lit windows
    d.rectangle([150, 68, 230, 95], fill="#111111")
    d.rectangle([20, 75, 55, 95], fill="#111111")
    for wx in (160, 175, 190, 205, 220, 30):
        d.rectangle([wx, 74, wx + 6, 82], fill="#F6CF76")
    d.rectangle([0, 95, w, h], fill="#0D0D0D")
    d.text((8, 88), "KYIV, UKRAINE", font=font(SANS_B, 12), fill="white")
    check(tw(d, "KYIV, UKRAINE", font(SANS_B, 12)) <= w - 16,
          "ukraine caption too wide")
    return img


def scene_forthood():
    w, h = 326, 106
    img = Image.new("RGB", (w, h), "#3B2A5E")
    d = ImageDraw.Draw(img)
    vgrad(d, 0, 0, w, h, "#4A2E6B", "#E8833A")
    # US flag on pole, left
    d.line([(42, 12), (42, 78)], fill="#5A4632", width=4)
    for i in range(7):
        col = "#B22234" if i % 2 == 0 else "white"
        d.rectangle([46, 14 + i * 5, 116, 18 + i * 5], fill=col)
    d.rectangle([46, 14, 76, 29], fill="#3C3B6E")
    for sx in range(50, 74, 6):
        for sy in range(16, 28, 5):
            d.ellipse([sx, sy, sx + 1, sy + 1], fill="white")
    # low block building with lit windows + plaque
    d.rectangle([150, 62, 290, 92], fill="#6B5A44")
    d.rectangle([150, 62, 290, 68], fill="#4A3E2E")
    for wx in range(160, 282, 18):
        d.rectangle([wx, 72, wx + 9, 82], fill="#F6CF76")
    d.rectangle([205, 84, 255, 92], fill="#D8CDB2")
    d.text((230, 86), "FORT HOOD", font=font(SANS_B, 7), fill=NAVY,
           anchor="mm")
    # fence line
    d.line([(0, 92), (w, 92)], fill="#3A2E22", width=2)
    for fx in range(8, w, 22):
        d.line([(fx, 88), (fx, 96)], fill="#3A2E22", width=2)
    # two narrow floodlight rays (left pole at x+170) — thin lines, not
    # solid triangles: a solid cone covers the building and its plaque
    for px in (170, 265):
        d.line([(px, 30), (px, 78)], fill="#3A3A3A", width=3)
        d.ellipse([px - 4, 26, px + 4, 34], fill="#F6CF76")
        for gx in (-10, 0, 10):
            d.line([(px, 34), (px + gx, 92)], fill="#E8C86A", width=2)
    # clock face, hands 1:17, at scene x+124 (clear of the tag chip)
    d.ellipse([112, 18, 136, 42], fill="white", outline=NAVY, width=2)
    d.line([(124, 30), (133, 32)], fill=NAVY, width=2)  # minute ~17m
    d.line([(124, 30), (128, 25)], fill=NAVY, width=2)  # hour ~1
    d.ellipse([122, 28, 126, 32], fill=NAVY)
    # two green trees + grey ground
    for tx in (300, 20):
        d.line([(tx, 78), (tx, 92)], fill="#3A2E22", width=3)
        d.ellipse([tx - 9, 62, tx + 9, 80], fill="#2E6B34")
    d.rectangle([0, 92, w, h], fill="#8A8A8A")
    d.rectangle([8, 88, 108, 104], fill="#F2E8C9")
    d.text((58, 96), "1:17 P.M. CT", font=font(SANS_B, 11), fill=NAVY,
           anchor="mm")
    return img


def scene_reko():
    w, h = 326, 106
    img = Image.new("RGB", (w, h), "#7A4A2E")
    d = ImageDraw.Draw(img)
    vgrad(d, 0, 0, w, 70, "#E8833A", "#7A4A6B")
    d.ellipse([250, 12, 274, 36], fill="#F6CF76")
    # two brown mountain ridges with white peaks
    d.polygon([(0, 70), (60, 30), (120, 70)], fill="#5E3A22")
    d.polygon([(48, 38), (60, 30), (72, 38), (66, 44), (54, 44)],
              fill="white")
    d.polygon([(90, 70), (170, 22), (250, 70)], fill="#6B4426")
    d.polygon([(158, 32), (170, 22), (182, 32), (176, 40), (164, 40)],
              fill="white")
    # tripod headframe with cross-bracing
    d.line([(300, 40), (288, 80)], fill="#2E2E2E", width=4)
    d.line([(300, 40), (312, 80)], fill="#2E2E2E", width=4)
    d.line([(294, 55), (306, 55)], fill="#2E2E2E", width=3)
    d.line([(292, 68), (308, 68)], fill="#2E2E2E", width=3)
    # two camp huts with roofs
    for hx in (30, 90):
        d.polygon([(hx, 78), (hx + 14, 66), (hx + 28, 78)], fill="#8A5A2E")
        d.rectangle([hx + 2, 78, hx + 26, 94], fill="#A8763E")
    # two orange trucks, right of the caption band
    for tx in (205, 265):
        d.rectangle([tx, 76, tx + 34, 90], fill="#E86A1E")
        d.rectangle([tx + 24, 68, tx + 34, 78], fill="#E86A1E")
        d.ellipse([tx + 6, 88, tx + 12, 94], fill="black")
        d.ellipse([tx + 24, 88, tx + 30, 94], fill="black")
    # dust puffs near the trucks
    for dx, dy in [(200, 90), (260, 92), (300, 90)]:
        d.ellipse([dx, dy, dx + 10, dy + 6], fill="#C9A86A")
    # one narrow floodlight cone
    d.line([(150, 40), (150, 80)], fill="#3A3A3A", width=3)
    d.polygon([(145, 40), (155, 40), (166, 92), (134, 92)],
              fill="#D9A441")
    d.rectangle([0, 94, w, h], fill="#2E2118")
    # caption on a dark band, drawn last
    d.rectangle([30, 88, 175, 104], fill="#1A1A1A")
    d.text((34, 96), "REKO DIQ, BALOCHISTAN", font=font(SANS_B, 10),
           fill=GOLD, anchor="lm")
    check(tw(d, "REKO DIQ, BALOCHISTAN", font(SANS_B, 10)) <= 175 - 34 - 4,
          "reko caption too wide")
    return img

def scene_gambia():
    w, h = 194, 64
    img = Image.new("RGB", (w, h), "#F2E8D5")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 4], fill=RED)
    d.rectangle([0, 4, w, 8], fill=NAVY)
    d.rectangle([0, 8, w, 12], fill="#1E7A34")
    d.ellipse([32, 12, 44, 24], fill="#F6CF76")  # sun, clear of the badge
    # ballot box with flag stripes + VOTE
    d.rectangle([28, 30, 66, 54], fill="white", outline="#968C78")
    d.rectangle([28, 30, 66, 36], fill=RED)
    d.rectangle([28, 36, 66, 42], fill=NAVY)
    d.rectangle([28, 42, 66, 48], fill="#1E7A34")
    d.text((47, 51), "VOTE", font=font(SANS_B, 7), fill=NAVY, anchor="mm")
    # seven voters in a row
    cols = [RED, "#1D4E9E", "#1E7A34", "#E8B400", "#7B2D8B", "#E86A1E",
            "#0E7A7A"]
    for i, col in enumerate(cols):
        vx = 76 + i * 14
        d.ellipse([vx, 28, vx + 8, 36], fill="#C98A5A")
        d.rectangle([vx - 1, 37, vx + 9, 54], fill=col)
    # striped polling canopy on two poles at the right
    d.line([(168, 16), (168, 54)], fill="#5A4632", width=2)
    d.line([(188, 16), (188, 54)], fill="#5A4632", width=2)
    for i, col in enumerate([RED, "white", NAVY, "white", "#1E7A34"]):
        d.rectangle([160 + i * 7, 10, 167 + i * 7, 18], fill=col)
    d.rectangle([0, 54, w, h], fill="#D9C89A")
    d.text((8, 59), "1,146,474 VOTERS", font=font(SANS_B, 9), fill=NAVY,
           anchor="lm")
    check(tw(d, "1,146,474 VOTERS", font(SANS_B, 9)) <= w - 16,
          "gambia caption too wide")
    return img


def scene_bitcoin():
    """NEW in v19. Dark market board; red chart plunges below the
    dashed gold $50K line; the WHY fact (NSA warning rattled crypto)
    rides as the scene caption."""
    w, h = 194, 64
    img = Image.new("RGB", (w, h), "#0B1220")
    d = ImageDraw.Draw(img)
    for gy in (14, 34, 54):
        d.line([(0, gy), (w, gy)], fill="#1E2A3A", width=1)
    for gx in (50, 100, 150):
        d.line([(gx, 0), (gx, h)], fill="#1E2A3A", width=1)
    # dashed gold $50K line at y+34
    for dx in range(4, w - 4, 10):
        d.line([(dx, 34), (dx + 6, 34)], fill=GOLD, width=2)
    d.text((168, 25), "$50K", font=font(SANS_B, 9), fill=GOLD)
    check(tw(d, "$50K", font(SANS_B, 9)) <= w - 168 - 4, "$50K label wide")
    # red chart: high top-left, plunging below $50K, to bottom-right
    pts = [(30, 14), (55, 16), (80, 20), (105, 26), (125, 33), (145, 42),
           (165, 50), (186, 57)]
    d.line(pts, fill="#E5484D", width=2, joint="curve")
    for px, py in pts:
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill="#E5484D")
    # caption band bottom-left, below the chart line at every x it covers
    d.rectangle([4, 52, 150, 62], fill="#05080F")
    d.text((8, 57), "NSA WARNING RATTLED CRYPTO", font=font(SANS_B, 8),
           fill="white", anchor="lm")
    check(tw(d, "NSA WARNING RATTLED CRYPTO", font(SANS_B, 8)) <= 150 - 8 - 4,
          "bitcoin caption too wide")
    return img


def scene_spicejet():
    w, h = 194, 64
    img = Image.new("RGB", (w, h), "#DCE9F2")
    d = ImageDraw.Draw(img)
    d.ellipse([14, 12, 28, 26], fill="#F6CF76")
    d.ellipse([120, 8, 150, 16], fill="white")
    d.ellipse([140, 12, 168, 20], fill="white")
    # white plane: fuselage, red stripe, blue windows, red tail
    d.ellipse([30, 30, 152, 46], fill="white")
    d.line([(40, 40), (140, 40)], fill=RED, width=3)
    for wx in range(60, 130, 14):
        d.rectangle([wx, 34, wx + 7, 38], fill="#1D4E9E")
    d.polygon([(138, 26), (150, 26), (146, 44), (136, 44)], fill=RED)
    # red no-entry circle
    d.ellipse([166, 40, 182, 56], outline=RED, width=3)
    d.line([(169, 53), (179, 43)], fill=RED, width=3)
    d.rectangle([0, 56, w, h], fill="#9A9A9A")
    return img


def scene_doha():
    w, h = 194, 64
    img = Image.new("RGB", (w, h), "#E8D9B0")
    d = ImageDraw.Draw(img)
    d.ellipse([160, 8, 176, 24], fill="#F6CF76")
    # purple/grey towers with yellow windows
    for tx, th, col in [(14, 34, "#6B5A8A"), (38, 44, "#8A8A8A"),
                        (120, 40, "#6B5A8A"), (148, 30, "#8A8A8A")]:
        d.rectangle([tx, 56 - th, tx + 20, 56], fill=col)
        for wy in range(56 - th + 5, 52, 9):
            d.rectangle([tx + 4, wy, tx + 8, wy + 4], fill="#F6CF76")
            d.rectangle([tx + 12, wy, tx + 16, wy + 4], fill="#F6CF76")
    # white building, blue dome + blue stripe
    d.rectangle([66, 36, 112, 56], fill="white")
    d.pieslice([80, 22, 98, 40], start=180, end=360, fill="#1D4E9E")
    d.rectangle([66, 48, 112, 52], fill="#1D4E9E")
    # two small flags
    for fx in (70, 104):
        d.line([(fx, 28), (fx, 36)], fill="#5A4632", width=1)
        d.polygon([(fx, 28), (fx + 8, 30), (fx, 33)], fill=RED)
    d.rectangle([0, 56, w, h], fill="#C9B98A")
    return img


def scene_sydney():
    w, h = 194, 64
    img = Image.new("RGB", (w, h), "#E8833A")
    d = ImageDraw.Draw(img)
    d.ellipse([150, 6, 178, 34], fill="#F6CF76")
    # thermometer with red mercury near the top
    d.rounded_rectangle([18, 10, 30, 50], radius=6, fill="white",
                        outline="#5A4632")
    d.rectangle([22, 14, 26, 46], fill=RED)
    d.ellipse([16, 46, 32, 58], fill=RED)
    # gum-tree silhouette
    d.line([(120, 34), (120, 56)], fill="#3A2E22", width=4)
    d.ellipse([106, 18, 134, 36], fill="#2E5B34")
    # 3 heat shimmer lines (drawn BEFORE the sign)
    for sx in (60, 90, 150):
        d.line([(sx, 20), (sx + 6, 32), (sx, 44), (sx + 6, 54)],
               fill="#F2C078", width=2)
    d.rectangle([0, 56, w, h], fill="#C9A86A")
    # red FIRE BAN sign, drawn after the shimmer lines
    d.rectangle([58, 40, 108, 54], fill=RED)
    d.text((83, 47), "FIRE BAN", font=font(SANS_B, 8), fill="white",
           anchor="mm")
    check(tw(d, "FIRE BAN", font(SANS_B, 8)) <= 108 - 58 - 4,
          "sydney sign too wide")
    return img


def scene_gaza():
    w, h = 194, 64
    img = Image.new("RGB", (w, h), "#8A94A0")
    d = ImageDraw.Draw(img)
    # 10 diagonal rain streaks
    for i in range(10):
        rx = 12 + i * 18
        d.line([(rx, 6), (rx - 5, 22)], fill="#C9D2DC", width=1)
    # two tents in blue flood water
    for tx, col in [(30, "#E8E0C8"), (110, "#D8CDB2")]:
        d.polygon([(tx, 44), (tx + 28, 20), (tx + 56, 44)], fill=col)
        d.line([(tx + 28, 20), (tx + 28, 44)], fill="#968C78", width=1)
    d.rectangle([0, 44, w, h], fill="#3E6E9E")
    d.ellipse([40, 50, 80, 56], fill="#7AA8CC")
    d.ellipse([120, 52, 160, 57], fill="#7AA8CC")
    return img


def scene_saudi():
    w, h = 194, 64
    img = Image.new("RGB", (w, h), "#0A1633")
    d = ImageDraw.Draw(img)
    for sx, sy in [(20, 10), (60, 16), (100, 8), (150, 14), (180, 8),
                   (40, 24), (130, 22)]:
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill="white")
    # missile arc (white-grey trail) broken by an orange starburst
    d.line([(10, 52), (50, 30), (92, 22)], fill="#C9D2DC", width=2)
    # starburst: 8 radiating spikes around (96, 22)
    cx, cy = 96, 22
    for k in range(8):
        a = k * math.pi / 4
        r = 12 if k % 2 == 0 else 5
        d.line([(cx, cy), (cx + int(r * math.cos(a)),
                           cy + int(r * math.sin(a)))],
               fill="#E86A1E", width=2)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill="#F6CF76")
    # low city skyline, one tall tower with lit windows
    for tx, th in [(10, 14), (30, 20), (120, 16), (140, 22), (165, 12)]:
        d.rectangle([tx, 56 - th, tx + 16, 56], fill="#111111")
    d.rectangle([52, 22, 68, 56], fill="#111111")
    for wy in range(26, 54, 7):
        d.rectangle([56, wy, 60, wy + 3], fill="#F6CF76")
        d.rectangle([62, wy, 64, wy + 3], fill="#F6CF76")
    # pale radar arc sweeping from the right
    d.arc([130, 8, 210, 64], start=200, end=340, fill="#7AA8CC", width=2)
    d.rectangle([0, 56, w, h], fill="#0D0D0D")
    d.rectangle([24, 52, 104, 62], fill="#05080F")
    d.text((28, 57), "RIYADH REGION", font=font(SANS_B, 9), fill="white",
           anchor="lm")
    check(tw(d, "RIYADH REGION", font(SANS_B, 9)) <= 104 - 28 - 4,
          "saudi caption too wide")
    return img


def scene_iran():
    w, h = 194, 64
    img = Image.new("RGB", (w, h), "#0E3A44")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 14], fill="#C96A3A")
    d.rectangle([0, 14, w, 18], fill="#E8833A")
    # five small dark tankers, each with fire plume + smoke
    for i in range(5):
        tx = 12 + i * 36
        d.rectangle([tx, 36, tx + 28, 46], fill="#111111")
        d.rectangle([tx + 18, 28, tx + 24, 36], fill="#111111")
        d.polygon([(tx + 8, 28), (tx + 13, 16), (tx + 18, 28)],
                  fill="#E86A1E")
        d.ellipse([tx + 10, 8, tx + 18, 16], fill="#8A8A8A")
    for wy in (48, 54, 60):
        for wx in range(0, w, 24):
            d.arc([wx, wy, wx + 22, wy + 6], start=200, end=340,
                  fill="#2E6B7A", width=1)
    d.rectangle([24, 52, 128, 62], fill="#05080F")
    d.text((28, 57), "STRAIT OF HORMUZ", font=font(SANS_B, 9),
           fill="white", anchor="lm")
    check(tw(d, "STRAIT OF HORMUZ", font(SANS_B, 9)) <= 128 - 28 - 4,
          "iran caption too wide")
    return img


def scene_tianwen():
    w, h = 194, 64
    img = Image.new("RGB", (w, h), "black")
    d = ImageDraw.Draw(img)
    for sx, sy in [(16, 8), (60, 14), (120, 6), (170, 18), (40, 22),
                   (150, 26)]:
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill="white")
    # cratered asteroid filling the lower half, clipped to the scene
    d.ellipse([-30, 30, 224, 84], fill="#8A8A8A")
    for cx, cy, cr in [(40, 52, 7), (90, 58, 5), (140, 50, 8),
                       (170, 58, 5), (60, 60, 4)]:
        d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill="#6E6E6E")
    # tiny blue Earth dot, clear of the badge and the chip
    d.ellipse([32, 10, 38, 16], fill="#3E7AC9")
    # small white probe above the asteroid, sampling arm touching down
    d.rectangle([92, 18, 104, 26], fill="white")
    d.line([(98, 26), (98, 44)], fill="white", width=2)
    d.ellipse([95, 42, 101, 48], fill="#F6CF76")
    d.rectangle([24, 52, 158, 62], fill="black")
    d.text((28, 57), "KAMO'OALEWA · 03:59 UTC", font=font(SANS_B, 9),
           fill="white", anchor="lm")
    check(tw(d, "KAMO'OALEWA · 03:59 UTC", font(SANS_B, 9)) <= 158 - 28 - 4,
          "tianwen caption too wide")
    return img


def scene_machado():
    w, h = 194, 64
    img = Image.new("RGB", (w, h), "#BFD9E8")
    d = ImageDraw.Draw(img)
    d.polygon([(0, 64), (0, 44), (90, 30), (194, 44), (194, 64)],
              fill="#5E8A4A")
    # small white church/shrine with dome at the right (dome below chip)
    d.rectangle([150, 30, 178, 48], fill="white")
    d.pieslice([154, 20, 174, 38], start=180, end=360, fill="#C81E1E")
    d.rectangle([162, 36, 166, 48], fill=NAVY)
    # road across the scene with two cars in convoy
    d.rectangle([0, 38, w, 48], fill="#5A5A5A")
    d.line([(0, 38), (w, 38)], fill="white", width=1)
    for cx, col in [(50, "white"), (95, "#222222")]:
        d.rectangle([cx, 40, cx + 26, 47], fill=col)
        d.rectangle([cx + 5, 36, cx + 18, 41], fill=col)
        d.ellipse([cx + 4, 46, cx + 9, 50], fill="black")
        d.ellipse([cx + 18, 46, cx + 23, 50], fill="black")
    # roadside crowd of small red figures below the road, at the right
    for i in range(6):
        fx = 140 + i * 8
        d.ellipse([fx, 50, fx + 4, 54], fill=RED)
        d.rectangle([fx, 54, fx + 4, 60], fill=RED)
    # 4 small grey stone dots in the air above the cars
    for sx, sy in [(58, 30), (72, 26), (104, 28), (118, 31)]:
        d.ellipse([sx, sy, sx + 3, sy + 3], fill="#6E6E6E")
    # caption band sized to the text only, never over cars or crowd
    d.rectangle([4, 52, 138, 62], fill="#1A1A1A")
    d.text((28, 57), "GUANARE, VENEZUELA", font=font(SANS_B, 9),
           fill="white", anchor="lm")
    check(tw(d, "GUANARE, VENEZUELA", font(SANS_B, 9)) <= 138 - 28 - 4,
          "machado caption too wide")
    return img


SCENES = {
    1: scene_ukraine, 2: scene_forthood, 3: scene_reko, 4: scene_gambia,
    5: scene_bitcoin, 6: scene_spicejet, 7: scene_doha, 8: scene_sydney,
    9: scene_gaza, 10: scene_saudi, 11: scene_iran, 12: scene_tianwen,
    13: scene_machado,
}

# ---------------------------------------------------------------- cards

def draw_hero(draw, img, card, x):
    n = card["n"]
    draw.rectangle([x, 136, x + 326, 362], fill="white", outline=BORDER)
    img.paste(SCENES[n](), (x, 136))
    badge(draw, x + 17, 136 + 17, 11, n)
    tag_chip(draw, x + 326 - 4, 136 + 4, card["tag"])
    draw.text((x + 10, 248), card["kicker"], font=font(SANS_B, 11), fill=RED)
    check(tw(draw, card["kicker"], font(SANS_B, 11)) <= 306,
          f"hero {n} kicker too wide")
    hfont = font(SERIF_B, 19)
    check(tw(draw, card["headline"], hfont) <= 306,
          f"hero {n} headline too wide")
    draw.text((x + 10, 263), card["headline"], font=hfont, fill=DARK)
    dfont = font(SANS, 13)
    check(len(card["deck"]) <= 3, f"hero {n} deck over 3 lines")
    for i, line in enumerate(card["deck"]):
        check(tw(draw, line, dfont) <= 306, f"hero {n} deck line {i} wide")
        draw.text((x + 10, 287 + i * 14), line, font=dfont, fill=DARK)
    why_b = font(SANS_B, 11)
    why_r = font(SANS, 11)
    why_full = "WHY IT MATTERS: " + card["why"]
    check(tw(draw, "WHY IT MATTERS: ", why_b) +
          tw(draw, card["why"], why_r) <= 306, f"hero {n} WHY too wide")
    draw.text((x + 10, 331), "WHY IT MATTERS: ", font=why_b, fill=RED)
    draw.text((x + 10 + tw(draw, "WHY IT MATTERS: ", why_b), 331),
              card["why"], font=why_r, fill=DARK)
    draw.text((x + 10, 347), card["source"], font=font(SANS, 10), fill=DARK)
    pill(draw, x + 326 - 10, 345, card["pill"], height=14, size=9)


def draw_mid(draw, img, card, x, text_y):
    n = card["n"]
    scene_y = text_y - 64
    draw.rectangle([x, scene_y, x + 194, text_y + 78], fill="white",
                   outline=BORDER)
    img.paste(SCENES[n](), (x, scene_y))
    badge(draw, x + 16, scene_y + 16, 10, n)
    tag_chip(draw, x + 194 - 4, scene_y + 4, card["tag"])
    draw.text((x + 8, text_y + 2), card["kicker"], font=font(SANS_B, 10),
              fill=RED)
    check(tw(draw, card["kicker"], font(SANS_B, 10)) <= 178,
          f"mid {n} kicker too wide")
    hfont = font(SERIF_B, 14)
    lines = wrap(draw, card["headline"], hfont, 178)
    check(1 <= len(lines) <= 2, f"mid {n} headline wraps to {len(lines)}")
    for i, line in enumerate(lines):
        draw.text((x + 8, text_y + 12 + i * 14), line, font=hfont, fill=DARK)
    dfont = font(SANS, 11)
    check(len(card["deck"]) <= 2, f"mid {n} deck over 2 lines")
    for i, line in enumerate(card["deck"]):
        check(tw(draw, line, dfont) <= 178, f"mid {n} deck line {i} wide")
        draw.text((x + 8, text_y + 41 + i * 11), line, font=dfont, fill=DARK)
    draw.text((x + 8, text_y + 66), card["source"], font=font(SANS, 9),
              fill=DARK)  # top-anchored at +66: clears deck line 2 (ends +65)
    pill(draw, x + 194 - 8, text_y + 64, card["pill"], height=12, size=8)


# ---------------------------------------------------------------- map
CONTINENTS = [
    [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60),
     (-135, 58), (-130, 54), (-125, 49), (-124, 42), (-120, 34),
     (-114, 29), (-110, 24), (-105, 20), (-97, 16), (-94, 17), (-90, 14),
     (-86, 12), (-83, 9), (-80, 8), (-79, 9), (-81, 13), (-84, 16),
     (-87, 16), (-88, 18), (-90, 21), (-91, 19), (-97, 26), (-93, 30),
     (-89, 30), (-84, 30), (-81, 26), (-80, 32), (-76, 35), (-74, 40),
     (-70, 42), (-68, 44), (-65, 44), (-60, 47), (-55, 52), (-60, 55),
     (-65, 58), (-68, 58), (-72, 62), (-78, 62), (-85, 66), (-92, 66),
     (-95, 69), (-110, 68), (-125, 70), (-140, 70), (-155, 71), (-165, 68)],
    [(-58, 64), (-52, 60), (-44, 60), (-40, 64), (-32, 68), (-22, 70),
     (-25, 76), (-35, 78), (-50, 76), (-58, 72)],
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-70, -50),
     (-68, -55), (-65, -55), (-68, -50), (-65, -45), (-62, -41),
     (-57, -38), (-48, -28), (-41, -23), (-39, -17), (-35, -8),
     (-35, -5), (-40, -3), (-44, -2), (-50, 0), (-53, 4), (-58, 6),
     (-62, 9), (-68, 11), (-72, 12), (-75, 11)],
    [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36),
     (10, 37), (11, 34), (20, 32), (25, 32), (32, 31), (34, 28),
     (35, 24), (37, 20), (39, 18), (43, 12), (46, 11), (51, 12),
     (51, 10), (48, 5), (44, 0), (41, -3), (40, -8), (40, -15),
     (36, -20), (33, -26), (28, -33), (20, -35), (17, -32), (15, -27),
     (13, -20), (12, -15), (13, -10), (9, -1), (9, 4), (4, 6), (-8, 5),
     (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50), (4, 52),
     (8, 54), (8, 57), (12, 56), (18, 56), (21, 55), (23, 58), (25, 60),
     (28, 61), (30, 65), (28, 70), (22, 70), (18, 69), (14, 67),
     (12, 64), (8, 62), (5, 59), (5, 57), (2, 55), (-2, 53), (-5, 50),
     (-5, 48), (-8, 44), (-10, 40)],
    [(30, 70), (40, 68), (55, 69), (70, 72), (85, 74), (100, 77),
     (115, 74), (130, 73), (145, 72), (158, 70), (162, 62), (158, 56),
     (150, 59), (142, 53), (140, 44), (134, 42), (129, 38), (126, 35),
     (122, 38), (120, 31), (119, 26), (111, 21), (108, 17), (105, 9),
     (103, 6), (100, 8), (98, 12), (96, 16), (93, 17), (91, 22),
     (88, 22), (85, 19), (82, 16), (80, 13), (77, 8), (74, 13),
     (71, 20), (67, 24), (62, 25), (58, 26), (55, 26), (52, 27),
     (49, 30), (47, 30), (43, 28), (40, 25), (37, 22), (35, 20),
     (34, 17), (36, 15), (39, 12), (42, 12), (45, 12), (48, 14),
     (51, 15), (55, 17), (58, 21), (59, 23), (57, 26), (54, 26),
     (51, 28), (48, 29), (44, 29), (40, 27), (37, 25), (35, 28),
     (33, 31), (30, 36), (28, 40), (27, 45), (28, 52), (30, 60)],
    [(114, -22), (113, -26), (115, -32), (118, -35), (124, -33),
     (129, -32), (132, -32), (136, -35), (140, -38), (145, -38),
     (150, -37), (153, -32), (153, -27), (150, -23), (146, -19),
     (142, -15), (142, -11), (137, -12), (135, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20)],
    [(-5, 50), (-3, 53), (-1, 51), (-1, 53), (-3, 55), (-5, 54)],
    [(130, 31), (132, 33), (134, 34), (137, 35), (139, 37), (141, 40),
     (142, 43), (140, 44), (138, 40), (136, 37), (133, 35), (131, 33)],
    [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38),
     (175, -41), (172, -43), (168, -46)],
]

# (number, place, x, y) — 16 pins; NO pin 5 (Sarov removed in v19).
PINS = [
    (1, "Kyiv", 362, 701), (2, "Fort Hood", 138, 716),
    (3, "Reko Diq", 424, 711), (4, "Gambia", 280, 729),
    (6, "New Delhi", 443, 718), (7, "Doha", 400, 715),
    (8, "Sydney", 572, 766), (9, "Gaza", 369, 716),
    (10, "Riyadh", 384, 729), (11, "Hormuz", 414, 725),
    (12, "Kamo'oalewa", 30, 773), (13, "Guanare", 187, 733),
    (14, "La Paz", 190, 752), (15, "Geneva", 319, 704),
    (16, "Rome", 336, 713), (17, "Kassanda", 364, 739),
]

MAP_KEY = [
    [(1, "Kyiv"), (2, "Fort Hood"), (3, "Reko Diq"), (4, "Gambia"),
     (6, "New Delhi")],
    [(7, "Doha"), (8, "Sydney"), (9, "Gaza"), (10, "Riyadh"),
     (11, "Hormuz"), (12, "Kamo'oalewa *")],
    [(13, "Guanare"), (14, "La Paz"), (15, "Geneva"), (16, "Rome"),
     (17, "Kassanda")],
]


def project(lon, lat):
    return (12 + (lon + 170) / 360 * 628, 680 + (78 - lat) / 136 * 104)


def draw_map(draw):
    draw.rectangle([12, 680, 640, 784], fill=SEA, outline=BORDER)
    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_OUT)
    for n, place, px, py in PINS:
        check(12 <= px <= 640 and 680 <= py <= 784,
              f"pin {n} outside map rect")
        col = RED if n <= 3 else "#1D4E9E"
        draw.ellipse([px - 7, py - 7, px + 7, py + 7], fill=col)
        draw.text((px, py), str(n), font=font(SANS_B, 8), fill="white",
                  anchor="mm")
    for i, (n1, _, x1, y1) in enumerate(PINS):
        for n2, _, x2, y2 in PINS[i + 1:]:
            dist = math.hypot(x1 - x2, y1 - y2)
            check(dist >= 15, f"pins {n1}/{n2} only {dist:.1f}px apart")
    check(len(PINS) == 16, "map must carry 16 pins (no pin 5)")
    check(sorted(n for n, _, _, _ in PINS) ==
          [1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17],
          "pin numbers wrong")
    # key, right of the map
    kfont_b = font(SANS_B, 10)
    kfont = font(SANS, 10)
    for ci, col in enumerate(MAP_KEY):
        kx = 652 + ci * 120
        for ri, (n, place) in enumerate(col):
            ky = 686 + ri * 13
            draw.text((kx, ky), str(n), font=kfont_b, fill=RED)
            draw.text((kx + 16, ky), place, font=kfont, fill=DARK)
            check(16 + tw(draw, place, kfont) <= 118,
                  f"map key '{place}' too wide")
    draw.text((652, 769), "* asteroid, off Earth", font=font(SANS, 10),
              fill=MUTED)


# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # masthead 0-76
    draw.rectangle([0, 0, W, 76], fill=NAVY)
    draw.text((10, 9), "THE WORLD TODAY", font=font(SANS_B, 15), fill=GOLD)
    draw.text((1014, 9), "40 STORIES • 10 REGIONS", font=font(SANS_B, 14),
              fill="white", anchor="ra")
    title = "SATURDAY 5 DECEMBER 2026"
    tfont = font(SERIF_B, 40)
    check(tw(draw, title, tfont) <= 1004, "masthead title too wide")
    draw.text((512, 20), title, font=tfont, fill="white", anchor="ma")
    sub = ("Russian strikes kill 12 in Ukraine • Fort Hood gunman "
           "executed • Reko siege ends • Gambia votes")
    sfont = font(SANS, 13)
    check(tw(draw, sub, sfont) <= 1004, "masthead subline too wide")
    draw.text((512, 63), sub, font=sfont, fill=GOLD, anchor="ma")
    draw.rectangle([0, 76, W, 79], fill=GOLD)

    # numbers strip 79-112 (OWN row)
    cell_w = (W - 20) / 6
    for i, (label, value, ref) in enumerate(STRIP):
        cx = 10 + i * cell_w
        lfont = font(SANS_B, 11)
        check(tw(draw, label, lfont) <= cell_w - 4, f"strip label {label}")
        draw.text((cx, 81), label, font=lfont, fill=RED)
        vfont = font(SERIF_B, 18)
        vw = tw(draw, value, vfont)
        rfont = font(SANS_B, 8)
        check(vw + 2 + tw(draw, str(ref), rfont) <= cell_w - 4,
              f"strip value {value} too wide")
        draw.text((cx, 94), value, font=vfont, fill=DARK)
        draw.text((cx + vw + 2, 92), str(ref), font=rfont, fill=RED)

    # UTC timeline 112-136 (OWN row, separate from the strip)
    draw.rectangle([0, 112, W, 136], fill=NAVY)
    draw.text((10, 113), "THE DAY IN UTC", font=font(SANS_B, 12), fill=GOLD)
    for i, (t, label) in enumerate(TIMELINE):
        bx = 160 + i * 143
        draw.text((bx, 113), t, font=font(SANS_B, 12), fill=GOLD)
        lfont = font(SANS, 10)
        check(tw(draw, label, lfont) <= 140, f"timeline label {label!r}")
        draw.text((bx, 123), label, font=lfont, fill="white")

    # heroes 136-362
    for card, x in zip(HEROES, (10, 348, 686)):
        draw_hero(draw, img, card, x)

    # mids row 1: cards 4-8, text_y 430; row 2: cards 9-13, text_y 576
    for card, x in zip(MIDS[:5], (12, 214, 416, 618, 820)):
        draw_mid(draw, img, card, x, 430)
    for card, x in zip(MIDS[5:], (12, 214, 416, 618, 820)):
        draw_mid(draw, img, card, x, 576)

    # map 658-784
    draw.text((10, 662), "WHERE IT HAPPENED — PINS ARE STORY NUMBERS · "
              "RED = LEAD", font=font(SANS_B, 13), fill=RED)
    draw_map(draw)

    # briefs 788-959
    draw.text((10, 792), "ALSO TODAY — 27 MORE STORIES",
              font=font(SANS_B, 13), fill=RED)
    draw.line([(10, 808), (1014, 808)], fill=BORDER, width=1)
    bfont_b = font(SANS_B, 12)
    bfont = font(SANS, 12)
    tfont = font(SANS_B, 10)
    for i, (n, tag, rest, src) in enumerate(BRIEFS):
        col = i // 9
        row = i % 9
        bx = 10 + col * 338
        by = 814 + row * 16
        prefix = f"{n}. {tag} "
        tw_tag = tw(draw, src, tfont)
        check(tw(draw, prefix, bfont_b) + tw(draw, rest, bfont) <=
              326 - tw_tag - 10, f"brief {n} too wide")
        draw.text((bx, by), prefix, font=bfont_b, fill=RED)
        draw.text((bx + tw(draw, prefix, bfont_b), by), rest, font=bfont,
                  fill=DARK)
        draw.text((bx + 326, by), src, font=tfont, fill=MUTED, anchor="ra")

    # footer 959-1024
    draw.rectangle([0, 959, W, H], fill=NAVY)
    ftitle = "DATE CHECK — WHAT WAS LEFT OUT, AND WHY"
    draw.text((512, 965), ftitle, font=font(SANS_B, 13), fill=GOLD,
              anchor="ma")
    for y, line, fnt in ((980, FOOTER_L1, font(SANS, 12)),
                         (993, FOOTER_L2, font(SANS, 12)),
                         (1006, FOOTER_L3, font(SANS, 10))):
        check(tw(draw, line, fnt) <= 1004, f"footer line at y{y} too wide")
        draw.text((512, y), line, font=fnt,
                  fill="white" if y < 1006 else "#B9B2A4", anchor="ma")

    # global asserts
    pictured = {c["n"] for c in HEROES} | {c["n"] for c in MIDS}
    briefed = {n for n, _, _, _ in BRIEFS}
    check(pictured & briefed == set(), "pictured ∩ briefs not empty")
    check(pictured | briefed == set(range(1, 41)),
          "story numbers 1-40 not each exactly once")
    check(len(pictured) == 13 and len(briefed) == 27, "story counts wrong")
    return img


def main():
    img = build()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out)
    print(f"wrote {out} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
