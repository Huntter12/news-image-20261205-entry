#!/usr/bin/env python3
"""NI05 v16 — "Saturday 5 December 2026" one-day world news image.

Blind rewrite from the v16 prose spec. Pillow only. Deterministic:
no randomness, no timestamps, fixed draw order.
Build: python3 build.py  ->  entry.png (1024x1024).
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTDIR = "/usr/share/fonts/truetype/liberation"

W, H = 1024, 1024
PAPER = "#FAF7EE"
NAVY = "#0D2042"
RED = "#C81E1E"
GOLD = "#F6CF76"
BORDER = "#968C78"
DARK = "#1A1A1A"
MUTED = "#6B6353"
SEA = "#CFE3EE"
LAND = "#D9C89A"
LANDLINE = "#B7A67E"
PILL = {"CONFIRMED": "#1E7A34", "OFFICIAL": "#1D4E9E",
        "REPORTED": "#B97A0A", "CLAIM": "#7B2D8B"}


def F(name, size):
    return ImageFont.truetype(os.path.join(FONTDIR, name), size)


SERIF = lambda s: F("LiberationSerif-Bold.ttf", s)
SANS = lambda s: F("LiberationSans-Regular.ttf", s)
SANSB = lambda s: F("LiberationSans-Bold.ttf", s)


def tw(draw, text, font):
    return draw.textlength(text, font=font)


def fit(draw, text, font, maxw, what):
    w = tw(draw, text, font)
    assert w <= maxw, "%s too wide: %.1f > %d: %r" % (what, w, maxw, text)
    return w


def wrap(draw, text, font, maxw):
    """Greedy word wrap; returns list of lines, each fitting maxw."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if tw(draw, trial, font) <= maxw:
            cur = trial
        else:
            assert cur, "single word too wide: %r" % word
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def wrap_lines(draw, text, font, maxw, maxlines, what):
    lines = wrap(draw, text, font, maxw)
    assert len(lines) <= maxlines, "%s wraps to %d lines: %r" % (
        what, len(lines), text)
    for ln in lines:
        fit(draw, ln, font, maxw, what)
    return lines


def badge(draw, x, y, num, r=11):
    draw.ellipse([x + 6, y + 6, x + 6 + 2 * r, y + 6 + 2 * r], fill=RED)
    f = SANSB(11 if r == 11 else 10)
    t = str(num)
    draw.text((x + 6 + r - tw(draw, t, f) / 2, y + 6 + r - 7),
              t, font=f, fill="white")


def tag_chip(draw, x, y, w_scene, text):
    """Red scene-tag chip, top-right inset 4px. Returns nothing."""
    f = SANSB(9)
    twd = tw(draw, text, f)
    cw = int(twd) + 10
    x0 = x + w_scene - 4 - cw
    draw.rounded_rectangle([x0, y + 4, x0 + cw, y + 4 + 15],
                           radius=3, fill=RED)
    draw.text((x0 + 5, y + 7), text, font=f, fill="white")
    return x0  # left edge of chip (labels must clear it)


# ---------------------------------------------------------------- data
HEROES = [
    dict(num=1, kicker="UKRAINE • WAR",
         headline="Russian strikes kill at least 12",
         deck=["123 drones and 25 cruise missiles overnight;",
               "Kyiv hit, Kaniv dam on the Dnipro struck;",
               "power cuts run all day in most regions."],
         why="Winter blackouts for millions.",
         source="Reuters · Al Jazeera", pill="CONFIRMED",
         tag="12 KILLED"),
    dict(num=2, kicker="UNITED STATES • JUSTICE",
         headline="Fort Hood gunman executed",
         deck=["Nidal Hasan, 56, shot dead at 1:17 p.m. CT",
               "by a 14-soldier firing squad at Fort Hood;",
               "first US military execution since 1961."],
         why="First military execution in 65 years.",
         source="Reuters · AP · US Army", pill="CONFIRMED",
         tag="1ST IN 65 YRS"),
    dict(num=3, kicker="PAKISTAN • SECURITY",
         headline="Reko Diq siege ends, 8 dead",
         deck=["Gunmen killed eight hostages — five Pakistanis,",
               "an Australian and two South Africans;",
               "troops kill all 7 attackers; 1,000+ evacuated."],
         why="A giant untapped copper-gold deposit.",
         source="AP · Pakistan govt", pill="CONFIRMED",
         tag="8 HOSTAGES DEAD"),
]

MIDS = [
    dict(num=4, kicker="THE GAMBIA • ELECTION",
         headline="Gambia votes on a third term",
         deck=["Seven candidates; 1.1m voters",
               "vote by marbles; results due."],
         source="IEC · Reuters", pill="CONFIRMED", tag="7 CANDIDATES"),
    dict(num=5, kicker="RUSSIA • BLAST",
         headline="Five killed at Sarov arms centre",
         deck=["Gunpowder charge detonates;",
               "no radiation leak reported."],
         source="Reuters · WSJ", pill="CONFIRMED", tag="5 KILLED"),
    dict(num=6, kicker="INDIA • AVIATION",
         headline="SpiceJet grounds scheduled flights",
         deck=["Halts flights 5–10 Dec;",
               "restart due 11 Dec."],
         source="Reuters · PTI", pill="CONFIRMED", tag="6-DAY HALT"),
    dict(num=7, kicker="QATAR • DIPLOMACY",
         headline="Doha Forum opens its 24th edition",
         deck=["6,750 delegates; 126 nations",
               "gather in Doha."],
         source="QNA · Doha Forum", pill="OFFICIAL", tag="24TH FORUM"),
    dict(num=8, kicker="AUSTRALIA • WEATHER",
         headline="Sydney cools after 40° heat",
         deck=["Fire bans hold; cooler air",
               "arrives after 40°C peak."],
         source="BoM · NSW RFS", pill="OFFICIAL", tag="40°C"),
    dict(num=9, kicker="GAZA • HUMANITARIAN",
         headline="Rain floods Gaza camps",
         deck=["Winter rain floods the camps;",
               "WHO: 570 meningitis cases."],
         source="Al Jazeera · WHO", pill="REPORTED", tag="FLOODED"),
    dict(num=10, kicker="SAUDI ARABIA • DEFENCE",
         headline="Saudis down Houthi missile",
         deck=["Coalition destroys missile",
               "aimed at Riyadh region."],
         source="Reuters · Coalition", pill="OFFICIAL",
         tag="INTERCEPTED"),
    dict(num=11, kicker="IRAN • GULF",
         headline="Iran says 5 tankers exploded",
         deck=["IRGC claims five tankers",
               "ablaze; no ship named."],
         source="IRNA · AP", pill="CLAIM", tag="IRAN'S CLAIM"),
    dict(num=12, kicker="CHINA • SPACE",
         headline="Tianwen-2 collects asteroid samples",
         deck=["Probe touches Kamo'oalewa",
               "at 03:59 UTC; first samples."],
         source="CNSA · Xinhua", pill="OFFICIAL", tag="FIRST SAMPLES"),
    dict(num=13, kicker="VENEZUELA • POLITICS",
         headline="Stones thrown at Machado convoy",
         deck=["Pro-government crowd pelts",
               "convoy; en route, unhurt."],
         source="Reuters · SNTP", pill="CONFIRMED", tag="CONVOY HIT"),
]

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
    (30, "BITCOIN", "Below $50k; worst since 2022.", "WSJ"),
    (31, "CHESS", "Sindarov leads Gukesh 5.5–3.5.", "FIDE"),
    (32, "RBI", "Repo rate up to 6%, biggest since 2022.", "WSJ"),
    (33, "P-256", "Dropped after NSA warning.", "Reuters"),
    (34, "TUNISIA", "23 migrants die as boat sinks.", "Reuters"),
    (35, "UGANDA", "Bus, taxi collide; 10 killed.", "Pearl Times"),
    (36, "CHELSEA", "Beat Liverpool 3-0 at home.", "Reuters"),
    (37, "F1", "Hadjar takes maiden pole in Abu Dhabi.", "F1"),
    (38, "HASINA", "Ex-PM plans return home.", "Jagran Josh"),
    (39, "NARANG", "Takes over Indian Olympic body.", "Jagran Josh"),
    (40, "CHEETAH", "Four cubs born at Kuno.", "Jagran Josh"),
]

NUMBERS = [
    ("UKRAINE KILLED", "12", "1"),
    ("HOSTAGES DEAD", "8", "3"),
    ("GAZA MENINGITIS", "570", "9"),
    ("LAST US EXECUTION", "1961", "2"),
    ("GAMBIA VOTERS", "1,146,474", "4"),
    ("UGANDA KILLED", "10", "35"),
]

TIMELINE = [
    ("00:37", "Grenade wounds soldiers"),
    ("03:59", "Tianwen-2 touches asteroid"),
    ("08:00", "Gambia polls open"),
    ("12:30", "Chelsea v Liverpool"),
    ("17:00", "Gambia polls close"),
    ("19:17", "Hasan pronounced dead"),
]

CONTINENTS = {
    "North America": [(-168, 66), (-165, 60), (-158, 58), (-152, 60),
        (-140, 60), (-135, 58), (-130, 54), (-125, 49), (-124, 42),
        (-120, 34), (-114, 29), (-110, 24), (-105, 20), (-97, 16),
        (-94, 17), (-90, 14), (-86, 12), (-83, 9), (-80, 8), (-79, 9),
        (-81, 13), (-84, 16), (-87, 16), (-88, 18), (-90, 21),
        (-91, 19), (-97, 26), (-93, 30), (-89, 30), (-84, 30),
        (-81, 26), (-80, 32), (-76, 35), (-74, 40), (-70, 42),
        (-68, 44), (-65, 44), (-60, 47), (-55, 52), (-60, 55),
        (-65, 58), (-68, 58), (-72, 62), (-78, 62), (-85, 66),
        (-92, 66), (-95, 69), (-110, 68), (-125, 70), (-140, 70),
        (-155, 71), (-165, 68)],
    "Greenland": [(-58, 64), (-52, 60), (-44, 60), (-40, 64), (-32, 68),
        (-22, 70), (-25, 76), (-35, 78), (-50, 76), (-58, 72)],
    "South America": [(-79, 9), (-77, 4), (-80, -3), (-81, -6),
        (-77, -12), (-72, -18), (-70, -23), (-70, -30), (-72, -37),
        (-73, -44), (-70, -50), (-68, -55), (-65, -55), (-68, -50),
        (-65, -45), (-62, -41), (-57, -38), (-48, -28), (-41, -23),
        (-39, -17), (-35, -8), (-35, -5), (-40, -3), (-44, -2),
        (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12),
        (-75, 11)],
    "Africa": [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35),
        (0, 36), (10, 37), (11, 34), (20, 32), (25, 32), (32, 31),
        (34, 28), (35, 24), (37, 20), (39, 18), (43, 12), (46, 11),
        (51, 12), (51, 10), (48, 5), (44, 0), (41, -3), (40, -8),
        (40, -15), (36, -20), (33, -26), (28, -33), (20, -35),
        (17, -32), (15, -27), (13, -20), (12, -15), (13, -10), (9, -1),
        (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 12)],
    "Europe": [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
        (0, 50), (4, 52), (8, 54), (8, 57), (12, 56), (18, 56),
        (21, 55), (23, 58), (25, 60), (28, 61), (30, 65), (28, 70),
        (22, 70), (18, 69), (14, 67), (12, 64), (8, 62), (5, 59),
        (5, 57), (2, 55), (-2, 53), (-5, 50), (-5, 48), (-8, 44),
        (-10, 40)],
    "Asia": [(30, 70), (40, 68), (55, 69), (70, 72), (85, 74),
        (100, 77), (115, 74), (130, 73), (145, 72), (158, 70),
        (162, 62), (158, 56), (150, 59), (142, 53), (140, 44),
        (134, 42), (129, 38), (126, 35), (122, 38), (120, 31),
        (119, 26), (111, 21), (108, 17), (105, 9), (103, 6), (100, 8),
        (98, 12), (96, 16), (93, 17), (91, 22), (88, 22), (85, 19),
        (82, 16), (80, 13), (77, 8), (74, 13), (71, 20), (67, 24),
        (62, 25), (58, 26), (55, 26), (52, 27), (49, 30), (47, 30),
        (43, 28), (40, 25), (37, 22), (35, 20), (34, 17), (36, 15),
        (39, 12), (42, 12), (45, 12), (48, 14), (51, 15), (55, 17),
        (58, 21), (59, 23), (57, 26), (54, 26), (51, 28), (48, 29),
        (44, 29), (40, 27), (37, 25), (35, 28), (33, 31), (30, 36),
        (28, 40), (27, 45), (28, 52), (30, 60)],
    "Australia": [(114, -22), (113, -26), (115, -32), (118, -35),
        (124, -33), (129, -32), (132, -32), (136, -35), (140, -38),
        (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
        (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
        (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    "UK": [(-5, 50), (-3, 53), (-1, 51), (-1, 53), (-3, 55), (-5, 54)],
    "Japan": [(130, 31), (132, 33), (134, 34), (137, 35), (139, 37),
        (141, 40), (142, 43), (140, 44), (138, 40), (136, 37),
        (133, 35), (131, 33)],
    "New Zealand": [(167, -45), (170, -42), (173, -40), (175, -38),
        (177, -38), (175, -41), (172, -43), (168, -46)],
}

# pins: num -> (x, y); heroes red, others navy; 12 = off-Earth circle
PINS = {1: (362, 701), 2: (138, 716), 3: (424, 711), 4: (280, 729),
        5: (384, 698), 6: (443, 718), 7: (400, 715), 8: (572, 766),
        9: (369, 716), 10: (384, 729), 11: (414, 725), 12: (30, 773),
        13: (187, 733), 14: (190, 752), 15: (319, 704), 16: (336, 713),
        17: (364, 739)}
MAP_KEY = [
    [(1, "Kyiv"), (2, "Fort Hood"), (3, "Reko Diq"), (4, "Gambia"),
     (5, "Sarov"), (6, "New Delhi")],
    [(7, "Doha"), (8, "Sydney"), (9, "Gaza"), (10, "Riyadh"),
     (11, "Hormuz"), (12, "Kamo'oalewa *")],
    [(13, "Guanare"), (14, "La Paz"), (15, "Geneva"), (16, "Rome"),
     (17, "Kassanda")],
]

# ---------------------------------------------------------------- scenes
def scene_ukraine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#0A1630")
    for sx, sy in [(30, 12), (70, 22), (120, 10), (170, 18), (210, 8),
                   (250, 20), (290, 12), (40, 34), (150, 30), (200, 34),
                   (260, 36), (310, 30)]:
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                  fill="white")
    d.ellipse([x + w - 130, y + h - 70, x + w - 10, y + h - 5],
              fill="#E86A1C")
    d.ellipse([x + w - 110, y + h - 55, x + w - 30, y + h - 12],
              fill="#F6CF76")
    for cx, cy, r in [(250, 55, 14), (268, 45, 18), (286, 58, 12)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r],
                  fill="#5A5A5A")
    # two power pylons with sagging cables
    for px in (90, 190):
        d.line([x + px, y + 28, x + px, y + h - 14], fill="black", width=4)
        d.line([x + px - 22, y + 34, x + px + 22, y + 34], fill="black",
               width=3)
        d.line([x + px - 16, y + 44, x + px + 16, y + 44], fill="black",
               width=3)
    d.arc([x + 68, y + 30, x + 212, y + 70], 20, 160, fill="black", width=2)
    # dark buildings with lit windows
    d.rectangle([x + 8, y + 62, x + 70, y + h - 14], fill="#101418")
    d.rectangle([x + 230, y + 70, x + 300, y + h - 14], fill="#101418")
    for wx, wy in [(20, 70), (38, 70), (56, 78), (20, 86), (44, 86),
                   (245, 78), (262, 86)]:
        d.rectangle([x + wx, y + wy, x + wx + 7, y + wy + 6], fill="#F6CF76")
    d.rectangle([x, y + h - 14, x + w, y + h], fill="#05080F")
    d.text((x + 10, y + h - 20), "KYIV, UKRAINE", font=SANSB(11),
           fill="white")


def scene_forthood(d, x, y, w, h):
    for i in range(5):
        d.rectangle([x, y + i * h // 5, x + w, y + (i + 1) * h // 5],
                    fill=["#3B2A5E", "#7A3B5E", "#C65A3C", "#E8863C",
                          "#F6CF76"][i])
    # US flag on pole, left
    d.line([x + 40, y + 8, x + 40, y + h - 16], fill="#3A2A1A", width=3)
    for i in range(7):
        d.rectangle([x + 40, y + 10 + i * 5, x + 118, y + 10 + i * 5 + 3],
                    fill=RED if i % 2 == 0 else "white")
    d.rectangle([x + 40, y + 10, x + 72, y + 28], fill="#1D4E9E")
    for sx in range(44, 70, 7):
        for sy in range(13, 27, 6):
            d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill="white")
    # low block building with plaque
    d.rectangle([x + 150, y + 52, x + 300, y + h - 16], fill="#4A4038")
    for wx in range(160, 296, 18):
        d.rectangle([x + wx, y + 60, x + wx + 9, y + 68], fill="#F6CF76")
    d.rectangle([x + 205, y + 72, x + 245, y + 82], fill="#D9C89A")
    d.text((x + 208, y + 73), "FORT HOOD", font=SANSB(7), fill="#1A1A1A")
    # fence line
    d.line([x + 8, y + h - 22, x + w - 8, y + h - 22], fill="#2A2A2A",
           width=2)
    for fx in range(16, w - 8, 16):
        d.line([x + fx, y + h - 30, x + fx, y + h - 16], fill="#2A2A2A",
               width=2)
    # two floodlight poles with cones (narrow, short of the ground)
    for px in (170, 305):
        d.line([x + px, y + 30, x + px, y + h - 16], fill="#2A2A2A", width=3)
        d.polygon([(x + px - 5, y + 32), (x + px + 5, y + 32),
                   (x + px + 16, y + h - 16), (x + px - 16, y + h - 16)],
                  fill="#E9C46A")
    # clock face, hands 1:17 (left of the flag's right edge, clear of chip)
    d.ellipse([x + 124, y + 10, x + 148, y + 34], fill="white",
              outline="#1A1A1A")
    d.line([x + 136, y + 22, x + 136, y + 14], fill="#1A1A1A", width=2)
    d.line([x + 136, y + 22, x + 142, y + 27], fill="#1A1A1A", width=2)
    # two trees + ground
    for tx in (130, 318):
        d.ellipse([x + tx - 9, y + 58, x + tx + 9, y + 76], fill="#2E5E2E")
        d.line([x + tx, y + 76, x + tx, y + h - 16], fill="#3A2A1A", width=3)
    d.rectangle([x, y + h - 16, x + w, y + h], fill="#6B6B6B")
    d.rectangle([x + 8, y + h - 20, x + 108, y + h - 4], fill="#FAF7EE")
    d.text((x + 12, y + h - 18), "1:17 P.M. CT", font=SANSB(11),
           fill=NAVY)


def scene_reko(d, x, y, w, h):
    for i in range(4):
        d.rectangle([x, y + i * h // 4, x + w, y + (i + 1) * h // 4],
                    fill=["#7A3B5E", "#C65A3C", "#E8863C", "#8A5A3C"][i])
    d.ellipse([x + w - 70, y + 12, x + w - 40, y + 42], fill="#F6CF76")
    # two mountain ridges with white peaks
    d.polygon([(x, y + h), (x + 90, y + 30), (x + 170, y + h)], fill="#5E3A22")
    d.polygon([(x + 60, y + 58), (x + 90, y + 30), (x + 120, y + 58)],
              fill="white")
    d.polygon([(x + 140, y + h), (x + 240, y + 38), (x + w, y + h)],
              fill="#4A2E1A")
    d.polygon([(x + 215, y + 62), (x + 240, y + 38), (x + 265, y + 62)],
              fill="white")
    # tripod headframe with cross-bracing
    d.line([x + 200, y + 20, x + 185, y + 78], fill="#1A1A1A", width=4)
    d.line([x + 200, y + 20, x + 215, y + 78], fill="#1A1A1A", width=4)
    d.line([x + 192, y + 40, x + 208, y + 40], fill="#1A1A1A", width=2)
    d.line([x + 189, y + 58, x + 211, y + 58], fill="#1A1A1A", width=2)
    # two camp huts
    for hx in (30, 90):
        d.rectangle([x + hx, y + 66, x + hx + 34, y + 86], fill="#C9A86A")
        d.polygon([(x + hx - 3, y + 66), (x + hx + 17, y + 54),
                   (x + hx + 37, y + 66)], fill="#7A3B2E")
    # two orange trucks (kept right of the caption band)
    for tx in (205, 265):
        d.rectangle([x + tx, y + 78, x + tx + 30, y + 88], fill="#E86A1C")
        d.rectangle([x + tx + 22, y + 70, x + tx + 32, y + 80],
                    fill="#E86A1C")
        d.ellipse([x + tx + 4, y + 86, x + tx + 11, y + 93], fill="black")
        d.ellipse([x + tx + 20, y + 86, x + tx + 27, y + 93], fill="black")
    # dust puffs + floodlight
    for cx, cy, r in [(195, 92, 5), (205, 90, 4), (300, 92, 5)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r],
                  fill="#D9C89A")
    d.line([x + 300, y + 40, x + 300, y + 88], fill="#1A1A1A", width=3)
    d.polygon([(x + 295, y + 40), (x + 305, y + 40), (x + 312, y + 88),
               (x + 288, y + 88)], fill="#E9C46A")
    d.rectangle([x, y + h - 12, x + w, y + h], fill="#2E1A0E")
    # caption on a dark band (gold text needs a flat dark ground)
    d.rectangle([x + 30, y + h - 22, x + 175, y + h - 4], fill="#2E1A0E")
    d.text((x + 34, y + h - 20), "REKO DIQ, BALOCHISTAN",
           font=SANSB(11), fill="#F6CF76")


def scene_gambia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#EFE6C8")
    for i, c in enumerate(["#C81E1E", "#0D2042", "#1E7A34"]):
        d.rectangle([x, y + i * 4, x + w, y + i * 4 + 4], fill=c)
    d.ellipse([x + 14, y + 16, x + 30, y + 32], fill="#F6CF76")
    # ballot box with flag stripes + VOTE
    d.rectangle([x + 70, y + 30, x + 108, y + 54], fill="white",
                outline="#1A1A1A")
    d.rectangle([x + 70, y + 30, x + 108, y + 36], fill=RED)
    d.rectangle([x + 70, y + 36, x + 108, y + 42], fill=NAVY)
    d.rectangle([x + 70, y + 42, x + 108, y + 48], fill="#1E7A34")
    d.text((x + 78, y + 50), "VOTE", font=SANSB(7), fill="#1A1A1A")
    # seven voters
    cols = ["#C81E1E", "#1D4E9E", "#1E7A34", "#E8B400", "#7B2D8B",
            "#E86A1C", "#0E7A7A"]
    for i, c in enumerate(cols):
        vx = x + 116 + i * 10
        d.ellipse([vx, y + 30, vx + 7, y + 37], fill=c)
        d.rectangle([vx - 1, y + 37, vx + 8, y + 52], fill=c)
    # striped polling canopy on two poles, right
    d.line([x + w - 34, y + 22, x + w - 34, y + 54], fill="#1A1A1A", width=2)
    d.line([x + w - 10, y + 22, x + w - 10, y + 54], fill="#1A1A1A", width=2)
    for i, c in enumerate(["#C81E1E", "white", "#1D4E9E", "white"]):
        d.rectangle([x + w - 36 + i * 7, y + 16, x + w - 36 + i * 7 + 7,
                     y + 23], fill=c)
    d.rectangle([x, y + h - 12, x + w, y + h], fill="#D9C89A")
    d.text((x + 8, y + h - 15), "1,146,474 VOTERS", font=SANSB(9),
           fill=NAVY)


def scene_sarov(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#0A1630")
    # grey smoke circles on the RIGHT side only
    for cx, cy, r in [(160, 16, 12), (175, 26, 15), (150, 30, 10),
                      (182, 12, 9)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r],
                  fill="#5A5A5A")
    # big flames
    d.polygon([(x + 60, y + h), (x + 85, y + 18), (x + 110, y + h)],
              fill="#E86A1C")
    d.polygon([(x + 72, y + h), (x + 90, y + 32), (x + 108, y + h)],
              fill="#F6CF76")
    d.polygon([(x + 82, y + h), (x + 92, y + 44), (x + 102, y + h)],
              fill="#FFD23F")
    # grey building + yellow windows
    d.rectangle([x + 8, y + 40, x + 56, y + h - 8], fill="#3A3A3A")
    for wx in range(14, 52, 12):
        d.rectangle([x + wx, y + 46, x + wx + 7, y + 52], fill="#F6CF76")
    d.rectangle([x, y + h - 8, x + w, y + h], fill="#05080F")
    # label drawn LAST, on top, clear of the badge
    d.text((x + 28, y + 8), "SAROV, RUSSIA", font=SANSB(10), fill="white")


def scene_spicejet(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#DCEBF5")
    d.ellipse([x + 14, y + 12, x + 26, y + 24], fill="#F6CF76")
    for cx, cy in [(60, 14), (140, 10)]:
        d.ellipse([x + cx, y + cy, x + cx + 26, y + cy + 9], fill="white")
        d.ellipse([x + cx + 8, y + cy - 4, x + cx + 20, y + cy + 5],
                  fill="white")
    # white plane, red stripe, blue windows, red tail (top at y+20)
    d.ellipse([x + 30, y + 34, x + 160, y + 50], fill="white")
    d.polygon([(x + 148, y + 26), (x + 162, y + 26), (x + 158, y + 38),
               (x + 146, y + 38)], fill=RED)
    d.rectangle([x + 40, y + 40, x + 150, y + 43], fill=RED)
    for wx in range(60, 140, 12):
        d.rectangle([x + wx, y + 36, x + wx + 6, y + 40], fill="#1D4E9E")
    d.polygon([(x + 30, y + 42), (x + 18, y + 50), (x + 30, y + 50)],
              fill="white")
    # red no-entry circle, bottom right
    d.ellipse([x + w - 26, y + h - 24, x + w - 8, y + h - 6],
              outline=RED, width=3)
    d.line([x + w - 23, y + h - 9, x + w - 11, y + h - 21], fill=RED,
           width=3)
    d.rectangle([x, y + h - 8, x + w, y + h], fill="#8A8A8A")


def scene_doha(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#E8D9B0")
    d.ellipse([x + 150, y + 6, x + 168, y + 24], fill="#F6CF76")
    # towers
    d.rectangle([x + 12, y + 22, x + 34, y + 56], fill="#6A4A8A")
    d.rectangle([x + 40, y + 14, x + 58, y + 56], fill="#7A7A7A")
    d.rectangle([x + 64, y + 28, x + 84, y + 56], fill="#6A4A8A")
    for tx in (16, 44, 68):
        for wy in (28, 38, 48):
            d.rectangle([x + tx, y + wy, x + tx + 6, y + wy + 5],
                        fill="#F6CF76")
    # white building, blue dome + stripe
    d.rectangle([x + 100, y + 34, x + 170, y + 56], fill="white")
    d.pieslice([x + 122, y + 20, x + 148, y + 40], 180, 360, fill="#1D4E9E")
    d.rectangle([x + 100, y + 48, x + 170, y + 52], fill="#1D4E9E")
    # two small flags
    for fx in (108, 162):
        d.line([x + fx, y + 22, x + fx, y + 34], fill="#1A1A1A", width=2)
        d.polygon([(x + fx, y + 22), (x + fx + 10, y + 25),
                   (x + fx, y + 28)], fill="#7A1E3C")
    d.rectangle([x, y + h - 8, x + w, y + h], fill="#C9B98A")


def scene_sydney(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#F5A83C")
    d.ellipse([x + 10, y + 8, x + 34, y + 32], fill="#F6CF76")
    # thermometer, mercury near the top
    d.rectangle([x + 52, y + 10, x + 60, y + 48], fill="white",
                outline="#1A1A1A")
    d.rectangle([x + 54, y + 14, x + 58, y + 46], fill=RED)
    d.ellipse([x + 50, y + 44, x + 62, y + 56], fill=RED)
    # gum-tree silhouette
    d.line([x + 150, y + 30, x + 150, y + 56], fill="#3A2A1A", width=4)
    d.ellipse([x + 132, y + 12, x + 168, y + 34], fill="#2E4A2E")
    d.ellipse([x + 140, y + 20, x + 176, y + 38], fill="#2E4A2E")
    # heat shimmer lines (drawn BEFORE the sign so the sign stays clean)
    for sx in (90, 110, 130):
        d.line([(x + sx, y + 56), (x + sx + 4, y + 50), (x + sx, y + 44),
                (x + sx + 4, y + 38)], fill="#FFF2C8", width=2)
    # FIRE BAN sign
    d.rectangle([x + 78, y + 40, x + 128, y + 52], fill=RED)
    d.text((x + 82, y + 42), "FIRE BAN", font=SANSB(8), fill="white")
    d.rectangle([x, y + h - 8, x + w, y + h], fill="#C9A86A")


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#8A94A0")
    for i in range(10):
        rx = x + 8 + i * 18
        d.line([rx, y + 4, rx - 6, y + 26], fill="#C8D4E0", width=2)
    # two tents in blue flood water
    d.rectangle([x, y + 34, x + w, y + h], fill="#3E6E9E")
    d.polygon([(x + 20, y + 52), (x + 45, y + 26), (x + 70, y + 52)],
              fill="#D9C89A")
    d.polygon([(x + 110, y + 52), (x + 135, y + 24), (x + 160, y + 52)],
              fill="#E8E0C8")
    d.ellipse([x + 30, y + 54, x + 60, y + 58], fill="#7FA8CC")
    d.ellipse([x + 120, y + 54, x + 150, y + 58], fill="#7FA8CC")
    d.line([x + 84, y + 56, x + 100, y + 56], fill="#BFD4E8", width=2)
    d.line([x + 164, y + 56, x + 180, y + 56], fill="#BFD4E8", width=2)


def scene_saudi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#0A1630")
    for sx, sy in [(20, 10), (60, 18), (100, 8), (150, 14), (180, 10),
                   (40, 28), (120, 26), (170, 26)]:
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                  fill="white")
    # missile arc, broken by an intercept starburst
    d.line([x + 20, y + 46, x + 84, y + 20], fill="#C8D4E0", width=3)
    d.line([x + 96, y + 16, x + 130, y + 30], fill="#C8D4E0", width=3)
    bx, by = x + 90, y + 18
    for dx, dy in [(0, -9), (7, -7), (9, 0), (7, 7), (0, 9), (-7, 7),
                   (-9, 0), (-7, -7)]:
        d.line([bx, by, bx + dx, by + dy], fill="#F6CF76", width=2)
    d.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill="#E86A1C")
    # Riyadh skyline, one tall tower with lit windows
    d.rectangle([x, y + 44, x + w, y + h], fill="#101418")
    d.rectangle([x + 30, y + 44, x + 46, y + 58], fill="#1E2A3A")
    d.rectangle([x + 60, y + 30, x + 74, y + 58], fill="#1E2A3A")
    d.rectangle([x + 90, y + 48, x + 116, y + 58], fill="#1E2A3A")
    d.rectangle([x + 140, y + 40, x + 160, y + 58], fill="#1E2A3A")
    for wx, wy in [(64, 34), (64, 42), (64, 50), (96, 50), (146, 44),
                   (146, 50), (34, 48)]:
        d.rectangle([x + wx, y + wy, x + wx + 5, y + wy + 4], fill="#F6CF76")
    # pale radar arc sweeping from the right
    d.arc([x + w - 70, y + 2, x + w + 10, y + 50], 90, 200, fill="#8FA8C8",
          width=2)
    d.arc([x + w - 56, y + 10, x + w + 2, y + 46], 90, 200, fill="#8FA8C8",
          width=2)
    # caption on a flat dark band (lit windows must not strike through it)
    d.rectangle([x + 24, y + h - 17, x + 104, y + h - 2], fill="#101418")
    d.text((x + 28, y + h - 15), "RIYADH REGION", font=SANSB(9),
           fill="white")


def scene_iran(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#E8863C")
    d.rectangle([x, y + 22, x + w, y + h], fill="#14424A")
    for i in range(5):
        tx = x + 12 + i * 36
        # tanker silhouette
        d.rectangle([tx, y + 38, tx + 28, y + 48], fill="#0A0A0A")
        d.rectangle([tx + 20, y + 32, tx + 26, y + 38], fill="#0A0A0A")
        # fire plume + smoke
        d.polygon([(tx + 6, y + 38), (tx + 12, y + 22), (tx + 18, y + 38)],
                  fill="#E86A1C")
        d.polygon([(tx + 9, y + 38), (tx + 12, y + 30), (tx + 15, y + 38)],
                  fill="#F6CF76")
        d.ellipse([tx + 8, y + 14, tx + 16, y + 22], fill="#5A5A5A")
    for wy in (52, 58):
        for wx in range(10, w - 10, 22):
            d.line([x + wx, y + wy, x + wx + 10, y + wy], fill="#7FA8B8",
                   width=2)
    # caption on a flat dark band (wave lines must not strike through it)
    d.rectangle([x + 24, y + h - 17, x + 120, y + h - 2], fill="#14424A")
    d.text((x + 28, y + h - 15), "STRAIT OF HORMUZ", font=SANSB(9),
           fill="white")


def scene_tianwen(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="black")
    for sx, sy in [(16, 10), (44, 20), (80, 8), (120, 16), (160, 10),
                   (30, 30), (100, 28), (150, 30), (180, 22)]:
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                  fill="white")
    # tiny blue Earth dot, top-right below the chip
    d.ellipse([x + w - 62, y + 30, x + w - 56, y + 36], fill="#3E7AC8")
    # cratered asteroid filling the lower half (clipped to the scene:
    # never past the card's left/right borders or below its bottom)
    d.ellipse([x, y + 36, x + w, y + h], fill="#8A8A8A")
    for cx, cy, r in [(50, 50, 7), (110, 54, 9), (160, 48, 6),
                      (80, 58, 5), (140, 56, 4)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r],
                  fill="#6A6A6A")
    # small probe with sampling arm touching the surface
    d.rectangle([x + 84, y + 22, x + 104, y + 32], fill="white")
    d.rectangle([x + 74, y + 25, x + 84, y + 29], fill="#C8D4E0")
    d.rectangle([x + 104, y + 25, x + 114, y + 29], fill="#C8D4E0")
    d.line([x + 94, y + 32, x + 94, y + 44], fill="white", width=2)
    d.ellipse([x + 90, y + 42, x + 98, y + 48], fill="#F6CF76")
    # caption on a black band (white text is unreadable on light grey)
    d.rectangle([x + 24, y + h - 17, x + 146, y + h - 2], fill="black")
    d.text((x + 28, y + h - 15), "KAMO'OALEWA · 03:59 UTC",
           font=SANSB(9), fill="white")


def scene_machado(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#BFD4E8")
    d.ellipse([x - 20, y + 26, x + 70, y + 52], fill="#5E8A4A")
    d.ellipse([x + 120, y + 30, x + w + 20, y + 52], fill="#4A7A3A")
    # small white shrine with dome, right (dome clears the tag chip)
    d.rectangle([x + 150, y + 26, x + 174, y + 36], fill="white")
    d.pieslice([x + 156, y + 20, x + 168, y + 30], 180, 360, fill="#1D4E9E")
    # road with dashed centre line
    d.rectangle([x, y + 32, x + w, y + 48], fill="#5A5A5A")
    for dx in range(6, w - 6, 18):
        d.line([x + dx, y + 40, x + dx + 9, y + 40], fill="white", width=2)
    # two cars in convoy
    for cx, col in [(40, "white"), (90, "#2A2A2A")]:
        d.rectangle([x + cx, y + 34, x + cx + 34, y + 44], fill=col)
        d.rectangle([x + cx + 5, y + 30, x + cx + 24, y + 35], fill=col)
        d.ellipse([x + cx + 5, y + 43, x + cx + 11, y + 48], fill="black")
        d.ellipse([x + cx + 24, y + 43, x + cx + 30, y + 48], fill="black")
    # stones in the air above the cars
    for sx, sy in [(60, 26), (76, 20), (104, 24), (118, 18)]:
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill="#3A3A3A")
    # roadside crowd of small red figures (right, clear of caption band)
    for i in range(5):
        fx = x + 140 + i * 9
        d.ellipse([fx, y + 50, fx + 5, y + 55], fill=RED)
        d.rectangle([fx, y + 55, fx + 5, y + 62], fill=RED)
    # caption band only behind the text (never over cars or crowd)
    d.rectangle([x + 4, y + 50, x + 125, y + 62], fill="#1A1A1A")
    d.text((x + 28, y + 51), "GUANARE, VENEZUELA", font=SANSB(9),
           fill="white")


SCENES = {1: scene_ukraine, 2: scene_forthood, 3: scene_reko,
          4: scene_gambia, 5: scene_sarov, 6: scene_spicejet,
          7: scene_doha, 8: scene_sydney, 9: scene_gaza,
          10: scene_saudi, 11: scene_iran, 12: scene_tianwen,
          13: scene_machado}

# ---------------------------------------------------------------- render
def draw_pill(d, x_right, y_top, text, pill):
    f = SANSB(9)
    wdt = int(tw(d, text, f)) + 12
    x0 = x_right - wdt
    d.rounded_rectangle([x0, y_top, x_right, y_top + 14], radius=7,
                        fill=PILL[pill])
    d.text((x0 + 6, y_top + 2), text, font=f, fill="white")
    return x0


def draw_pill_mid(d, x_right, y_top, text, pill):
    f = SANSB(8)
    # Pillow has no 8.5px; use 8px bold, height 12
    wdt = int(tw(d, text, f)) + 10
    x0 = x_right - wdt
    d.rounded_rectangle([x0, y_top, x_right, y_top + 12], radius=6,
                        fill=PILL[pill])
    d.text((x0 + 5, y_top + 2), text, font=f, fill="white")
    return x0


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead 0-76
    d.rectangle([0, 0, W, 76], fill=NAVY)
    d.text((10, 9), "THE WORLD TODAY", font=SANSB(15), fill=GOLD)
    rt = "40 STORIES • 10 REGIONS"
    d.text((W - 10 - tw(d, rt, SANSB(14)), 9), rt, font=SANSB(14),
           fill="white")
    title = "SATURDAY 5 DECEMBER 2026"
    fit(d, title, SERIF(40), 1004, "masthead title")
    d.text(((W - tw(d, title, SERIF(40))) / 2, 20), title,
           font=SERIF(40), fill="white")
    sub = ("Russian strikes kill 12 in Ukraine • Fort Hood gunman "
           "executed • Reko siege ends • Gambia votes")
    fit(d, sub, SANS(13), 1004, "masthead subline")
    d.text(((W - tw(d, sub, SANS(13))) / 2, 63), sub, font=SANS(13),
           fill=GOLD)
    d.rectangle([0, 76, W, 79], fill=GOLD)

    # ---- numbers strip 79-112 (OWN row)
    cell_w = 1004 / 6
    for i, (label, value, ref) in enumerate(NUMBERS):
        cx = 10 + i * cell_w
        fit(d, label, SANSB(11), cell_w - 8, "numbers label " + label)
        d.text((cx, 81), label, font=SANSB(11), fill=RED)
        vw = tw(d, value, SERIF(18))
        assert vw + 10 <= cell_w - 8, "numbers value too wide: " + value
        d.text((cx, 94), value, font=SERIF(18), fill=DARK)
        d.text((cx + vw + 2, 94), ref, font=SANSB(8), fill=RED)

    # ---- timeline 112-136 navy (OWN row)
    d.rectangle([0, 112, W, 136], fill=NAVY)
    d.text((10, 113), "THE DAY IN UTC", font=SANSB(12), fill=GOLD)
    slot_w = (W - 20 - 130) / 6
    for i, (t, label) in enumerate(TIMELINE):
        bx = 150 + i * slot_w
        fit(d, t, SANSB(12), slot_w - 6, "timeline time " + t)
        d.text((bx, 113), t, font=SANSB(12), fill=GOLD)
        fit(d, label, SANS(10), slot_w - 6, "timeline label " + label)
        d.text((bx, 123), label, font=SANS(10), fill="white")

    # ---- heroes 136-362
    for i, hero in enumerate(HEROES):
        x = 10 + i * 338
        d.rectangle([x, 136, x + 326, 362], fill="white", outline=BORDER)
        SCENES[hero["num"]](d, x, 136, 326, 106)
        badge(d, x, 136, hero["num"], r=11)
        tag_chip(d, x, 136, 326, hero["tag"])
        ix = x + 10
        d.text((ix, 248), hero["kicker"], font=SANSB(11), fill=RED)
        fit(d, hero["headline"], SERIF(19), 306, "hero headline")
        d.text((ix, 263), hero["headline"], font=SERIF(19), fill=DARK)
        assert len(hero["deck"]) <= 3
        for j, ln in enumerate(hero["deck"]):
            fit(d, ln, SANS(13), 306, "hero deck")
            d.text((ix, 287 + j * 14), ln, font=SANS(13), fill=DARK)
        why_full = "WHY IT MATTERS: " + hero["why"]
        fit(d, why_full, SANS(11), 306, "hero WHY")
        wl = tw(d, "WHY IT MATTERS: ", SANSB(11))
        d.text((ix, 331), "WHY IT MATTERS: ", font=SANSB(11), fill=RED)
        d.text((ix + wl, 331), hero["why"], font=SANS(11), fill=DARK)
        d.text((ix, 347), hero["source"], font=SANS(9), fill=DARK)
        draw_pill(d, x + 316, 345, hero["pill"], hero["pill"])

    # ---- mids rows 1-2
    for ri, row in enumerate((MIDS[:5], MIDS[5:])):
        y0 = 366 + ri * 146
        for ci, mid in enumerate(row):
            x = 12 + ci * 202
            d.rectangle([x, y0, x + 194, y0 + 142], fill="white",
                        outline=BORDER)
            SCENES[mid["num"]](d, x, y0, 194, 64)
            badge(d, x, y0, mid["num"], r=10)
            tag_chip(d, x, y0, 194, mid["tag"])
            ty = y0 + 64
            ix = x + 8
            d.text((ix, ty + 2), mid["kicker"], font=SANSB(10), fill=RED)
            lines = wrap_lines(d, mid["headline"], SERIF(14), 178, 2,
                               "mid headline %d" % mid["num"])
            for j, ln in enumerate(lines):
                d.text((ix, ty + 12 + j * 14), ln, font=SERIF(14),
                       fill=DARK)
            assert len(mid["deck"]) <= 2
            for j, ln in enumerate(mid["deck"]):
                fit(d, ln, SANS(11), 178, "mid deck")
                d.text((ix, ty + 41 + j * 11), ln, font=SANS(11),
                       fill=DARK)
            d.text((ix, ty + 66), mid["source"], font=SANS(9), fill=DARK)
            draw_pill_mid(d, x + 186, ty + 64, mid["pill"], mid["pill"])

    # ---- map 658-784
    d.text((12, 662), "WHERE IT HAPPENED — PINS ARE STORY NUMBERS · "
                      "RED = LEAD", font=SANSB(13), fill=RED)
    d.rectangle([12, 680, 640, 784], fill=SEA, outline=BORDER)

    def proj(lon, lat):
        return (12 + (lon + 170) / 360 * 628,
                680 + (78 - lat) / 136 * 104)

    for name, pts in CONTINENTS.items():
        xy = [proj(lon, lat) for lon, lat in pts]
        d.polygon(xy, fill=LAND, outline=LANDLINE)
    for num, (px, py) in PINS.items():
        assert 12 <= px <= 640 and 680 <= py <= 784, "pin outside map"
        color = RED if num in (1, 2, 3) else NAVY
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=color)
        t = str(num)
        f = SANSB(8)
        d.text((px - tw(d, t, f) / 2, py - 6), t, font=f, fill="white")
    pin_items = sorted(PINS.items())
    for i in range(len(pin_items)):
        for j in range(i + 1, len(pin_items)):
            (n1, (x1, y1)), (n2, (x2, y2)) = pin_items[i], pin_items[j]
            dist = ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5
            assert dist >= 15, "pins %d and %d too close: %.1f" % (
                n1, n2, dist)
    for ci, col in enumerate(MAP_KEY):
        kx = 652 + ci * 120
        for ri, (num, place) in enumerate(col):
            ky = 686 + ri * 13
            d.text((kx, ky), str(num), font=SANSB(9), fill=RED)
            d.text((kx + 16, ky), place, font=SANS(9), fill=DARK)
    d.text((652, 769), "* asteroid, off Earth", font=SANS(9), fill=MUTED)

    # ---- briefs 788-959
    d.text((10, 792), "ALSO TODAY — 27 MORE STORIES", font=SANSB(13),
           fill=RED)
    d.line([10, 808, 1014, 808], fill=BORDER, width=1)
    cols = [BRIEFS[i * 9:(i + 1) * 9] for i in range(3)]
    for ci, col in enumerate(cols):
        bx = 10 + ci * 338
        for ri, (num, tag, text, src) in enumerate(col):
            by = 814 + ri * 16
            tagw = tw(d, src, SANSB(9))
            body_w = (tw(d, "%d. " % num, SANSB(12))
                      + tw(d, tag + " ", SANSB(12))
                      + tw(d, text, SANS(12)))
            assert body_w <= 326 - tagw - 10, (
                "brief %d too wide: %.1f > %.1f" % (
                    num, body_w, 326 - tagw - 10))
            d.text((bx, by), "%d. " % num, font=SANSB(12), fill=RED)
            nx = bx + tw(d, "%d. " % num, SANSB(12))
            d.text((nx, by), tag + " ", font=SANSB(12), fill=RED)
            nx += tw(d, tag + " ", SANSB(12))
            d.text((nx, by), text, font=SANS(12), fill=DARK)
            d.text((bx + 326 - tagw, by), src, font=SANSB(9), fill=MUTED)

    # ---- footer 959-1024
    d.rectangle([0, 959, W, 1024], fill=NAVY)
    ft = "DATE CHECK — WHAT WAS LEFT OUT, AND WHY"
    fit(d, ft, SANSB(13), 1004, "footer title")
    d.text(((W - tw(d, ft, SANSB(13))) / 2, 965), ft, font=SANSB(13),
           fill=GOLD)
    l1 = ("Not 5 Dec: Fujian fire 4 Dec · US F-16 crash 4 Dec · "
          "Nigeria Plateau 3–4 Dec · Sydney heat peak 4 Dec · Greek "
          "cyberattack 4 Dec · Mauritania boat 1 Dec.")
    fit(d, l1, SANS(12), 1004, "footer L1")
    d.text(((W - tw(d, l1, SANS(12))) / 2, 980), l1, font=SANS(12),
           fill="white")
    l2 = ("A RECORD, NOT A FORECAST: compiled 6 Dec 2026 from reports "
          "filed after 5 Dec ended in every time zone.")
    fit(d, l2, SANS(12), 1004, "footer L2")
    d.text(((W - tw(d, l2, SANS(12))) / 2, 993), l2, font=SANS(12),
           fill="white")
    l3 = ("Scenes are drawn illustrations, not photos. CONFIRMED 2+ "
          "outlets · OFFICIAL govt/agency · REPORTED single source · "
          "CLAIM unverified.")
    fit(d, l3, SANS(10), 1004, "footer L3")
    d.text(((W - tw(d, l3, SANS(10))) / 2, 1006), l3, font=SANS(10),
           fill="#9AA5B5")

    # ---- global asserts
    pictured = {h["num"] for h in HEROES} | {m["num"] for m in MIDS}
    briefed = {b[0] for b in BRIEFS}
    assert pictured & briefed == set(), "pictured ∩ briefs non-empty"
    assert pictured | briefed == set(range(1, 41)), "story numbers != 1-40"
    assert len(pictured) == 13 and len(briefed) == 27
    return img


def main():
    img = render()
    assert img.size == (1024, 1024)
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    print("wrote %s %d bytes" % (out, os.path.getsize(out)))


if __name__ == "__main__":
    main()
