"""NI05 v18 — news-image-20261205 entry renderer.

Draws "THE WORLD TODAY — SATURDAY 5 DECEMBER 2026": 40 stories
(3 heroes + 10 mids + 27 briefs), numbers strip, UTC timeline,
144px world-map panel, DATE CHECK footer. v16 story content
verbatim; only the map panel is taller (v17 geometry).
Pillow only. Deterministic: no randomness, no timestamps.
Run: python3 build.py  -> writes entry.png (1024x1024) here.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 247, 238)
NAVY = (13, 32, 66)
RED = (200, 30, 30)
GOLD = (246, 207, 118)
BORDER = (150, 140, 120)
DARK = (20, 20, 20)
MUTED = (110, 105, 90)
SEA = (207, 227, 238)
LAND = (217, 200, 154)
LAND_EDGE = (183, 166, 126)
BLUE = (29, 78, 158)

FDIR = "/usr/share/fonts/truetype/liberation/"


def _font(name, size):
    return ImageFont.truetype(FDIR + name, size)


def serif_b(size):
    return _font("LiberationSerif-Bold.ttf", size)


def sans(size):
    return _font("LiberationSans-Regular.ttf", size)


def sans_b(size):
    return _font("LiberationSans-Bold.ttf", size)


_MEASURE = ImageDraw.Draw(Image.new("RGB", (8, 8)))


def tw(text, font):
    return _MEASURE.textlength(text, font=font)


def wrap(text, font, maxw):
    """Greedy word wrap; every returned line fits maxw (asserted)."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if tw(trial, font) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    for line in lines:
        assert tw(line, font) <= maxw, "wrap overflow: %r" % line
    return lines


def fit(text, font, maxw):
    assert tw(text, font) <= maxw, "fit overflow: %r (%d > %d)" % (
        text, tw(text, font), maxw)
    return text


PILLS = {
    "CONFIRMED": (30, 122, 52),
    "OFFICIAL": (29, 78, 158),
    "REPORTED": (185, 122, 10),
    "CLAIM": (123, 45, 139),
}


def pill(draw, x_right, y_top, label):
    f = sans_b(9)
    w = tw(label, f) + 12
    h = 14
    draw.rounded_rectangle([x_right - w, y_top, x_right, y_top + h],
                           radius=7, fill=PILLS[label])
    draw.text((x_right - w / 2, y_top + 2), label, font=f,
              fill="white", anchor="ma")


def pill_mid(draw, x_right, y_top, label):
    f = sans_b(8)
    w = tw(label, f) + 10
    h = 12
    draw.rounded_rectangle([x_right - w, y_top, x_right, y_top + h],
                           radius=6, fill=PILLS[label])
    draw.text((x_right - w / 2, y_top + 1), label, font=f,
              fill="white", anchor="ma")


def badge(draw, x, y, num, r):
    draw.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED)
    draw.text((x + r, y + r), str(num), font=sans_b(11 if r > 10 else 10),
              fill="white", anchor="mm")


def tag_chip(draw, x, y, w, text):
    f = sans_b(9)
    twd = tw(text, f) + 10
    draw.rounded_rectangle([x + w - 4 - twd, y + 4, x + w - 4, y + 18],
                           radius=4, fill=RED)
    draw.text((x + w - 4 - twd / 2, y + 5), text, font=f,
              fill="white", anchor="ma")


# ---------------------------------------------------------------- data

HEROES = [
    dict(num=1, kicker="UKRAINE \u2022 WAR",
         headline="Russian strikes kill at least 12",
         deck=("123 drones and 25 cruise missiles overnight; "
               "Kyiv hit, Kaniv dam on the Dnipro struck; "
               "power cuts run all day in most regions."),
         why="Winter blackouts for millions.",
         src="Reuters \u00b7 Al Jazeera", pill="CONFIRMED", tag="12 KILLED"),
    dict(num=2, kicker="UNITED STATES \u2022 JUSTICE",
         headline="Fort Hood gunman executed",
         deck=("Nidal Hasan, 56, shot dead at 1:17 p.m. CT "
               "by a 14-soldier firing squad at Fort Hood; "
               "first US military execution since 1961."),
         why="First military execution in 65 years.",
         src="Reuters \u00b7 AP \u00b7 US Army", pill="CONFIRMED",
         tag="1ST IN 65 YRS"),
    dict(num=3, kicker="PAKISTAN \u2022 SECURITY",
         headline="Reko Diq siege ends, 8 dead",
         deck=("Gunmen killed eight hostages \u2014 five Pakistanis, "
               "an Australian and two South Africans; "
               "troops kill all 7 attackers; 1,000+ evacuated."),
         why="A giant untapped copper-gold deposit.",
         src="AP \u00b7 Pakistan govt", pill="CONFIRMED",
         tag="8 HOSTAGES DEAD"),
]

MIDS = [
    dict(num=4, kicker="THE GAMBIA \u2022 ELECTION",
         headline="Gambia votes on a third term",
         deck="Seven candidates; 1.1m voters vote by marbles; results due.",
         src="IEC \u00b7 Reuters", pill="CONFIRMED", tag="7 CANDIDATES"),
    dict(num=5, kicker="RUSSIA \u2022 BLAST",
         headline="Five killed at Sarov arms centre",
         deck="Gunpowder charge detonates; no radiation leak reported.",
         src="Reuters \u00b7 WSJ", pill="CONFIRMED", tag="5 KILLED"),
    dict(num=6, kicker="INDIA \u2022 AVIATION",
         headline="SpiceJet grounds scheduled flights",
         deck="Halts flights 5\u201310 Dec; restart due 11 Dec.",
         src="Reuters \u00b7 PTI", pill="CONFIRMED", tag="6-DAY HALT"),
    dict(num=7, kicker="QATAR \u2022 DIPLOMACY",
         headline="Doha Forum opens its 24th edition",
         deck="6,750 delegates; 126 nations gather in Doha.",
         src="QNA \u00b7 Doha Forum", pill="OFFICIAL", tag="24TH FORUM"),
    dict(num=8, kicker="AUSTRALIA \u2022 WEATHER",
         headline="Sydney cools after 40\u00b0 heat",
         deck="Fire bans hold; cooler air arrives after 40\u00b0C peak.",
         src="BoM \u00b7 NSW RFS", pill="OFFICIAL", tag="40\u00b0C"),
    dict(num=9, kicker="GAZA \u2022 HUMANITARIAN",
         headline="Rain floods Gaza camps",
         deck="Winter rain floods the camps; WHO: 570 meningitis cases.",
         src="Al Jazeera \u00b7 WHO", pill="REPORTED", tag="FLOODED"),
    dict(num=10, kicker="SAUDI ARABIA \u2022 DEFENCE",
         headline="Saudis down Houthi missile",
         deck="Coalition destroys missile aimed at Riyadh region.",
         src="Reuters \u00b7 Coalition", pill="OFFICIAL",
         tag="INTERCEPTED"),
    dict(num=11, kicker="IRAN \u2022 GULF",
         headline="Iran says 5 tankers exploded",
         deck="IRGC claims five tankers ablaze; no ship named.",
         src="IRNA \u00b7 AP", pill="CLAIM", tag="IRAN'S CLAIM"),
    dict(num=12, kicker="CHINA \u2022 SPACE",
         headline="Tianwen-2 collects asteroid samples",
         deck="Probe touches Kamo'oalewa at 03:59 UTC; first samples.",
         src="CNSA \u00b7 Xinhua", pill="OFFICIAL", tag="FIRST SAMPLES"),
    dict(num=13, kicker="VENEZUELA \u2022 POLITICS",
         headline="Stones thrown at Machado convoy",
         deck="Pro-government crowd pelts convoy; en route, unhurt.",
         src="Reuters \u00b7 SNTP", pill="CONFIRMED", tag="CONVOY HIT"),
]

# (number, TAG, rest, source)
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
    (29, "EL NI\u00d1O", "WMO: may run into 2027.", "WMO"),
    (30, "BITCOIN", "Below $50k; worst since 2022.", "WSJ"),
    (31, "CHESS", "Sindarov leads Gukesh 5.5\u20133.5.", "FIDE"),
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

STRIP = [
    ("UKRAINE KILLED", "12", 1),
    ("HOSTAGES DEAD", "8", 3),
    ("GAZA MENINGITIS", "570", 9),
    ("LAST US EXECUTION", "1961", 2),
    ("GAMBIA VOTERS", "1,146,474", 4),
    ("UGANDA KILLED", "10", 35),
]
STRIP_X = [10, 180, 350, 520, 690, 860]

TIMELINE = [
    ("00:37", "Grenade wounds soldiers"),
    ("03:59", "Tianwen-2 touches asteroid"),
    ("08:00", "Gambia polls open"),
    ("12:30", "Chelsea v Liverpool"),
    ("17:00", "Gambia polls close"),
    ("19:17", "Hasan pronounced dead"),
]
BEAT_X = [150, 295, 440, 585, 730, 875]

FOOTER_L1 = ("Not 5 Dec: Fujian fire 4 Dec \u00b7 US F-16 crash 4 Dec "
             "\u00b7 Nigeria Plateau 3\u20134 Dec \u00b7 Sydney heat peak "
             "4 Dec \u00b7 Greek cyberattack 4 Dec \u00b7 Mauritania "
             "boat 1 Dec.")
FOOTER_L2 = ("A RECORD, NOT A FORECAST: compiled 6 Dec 2026 from "
             "reports filed after 5 Dec ended in every time zone.")
FOOTER_L3 = ("Scenes are drawn illustrations, not photos. CONFIRMED "
             "2+ outlets \u00b7 OFFICIAL govt/agency \u00b7 REPORTED "
             "single source \u00b7 CLAIM unverified.")

# Map: lon/lat polygons (v16 shapes, v17 144px projection).
CONTINENTS = [
    [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60),
     (-135, 58), (-130, 54), (-125, 49), (-124, 42), (-120, 34),
     (-114, 29), (-110, 24), (-105, 20), (-97, 16), (-94, 17),
     (-90, 14), (-86, 12), (-83, 9), (-80, 8), (-79, 9), (-81, 13),
     (-84, 16), (-87, 16), (-88, 18), (-90, 21), (-91, 19), (-97, 26),
     (-93, 30), (-89, 30), (-84, 30), (-81, 26), (-80, 32), (-76, 35),
     (-74, 40), (-70, 42), (-68, 44), (-65, 44), (-60, 47), (-55, 52),
     (-60, 55), (-65, 58), (-68, 58), (-72, 62), (-78, 62), (-85, 66),
     (-92, 66), (-95, 69), (-110, 68), (-125, 70), (-140, 70),
     (-155, 71), (-165, 68)],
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
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50),
     (4, 52), (8, 54), (8, 57), (12, 56), (18, 56), (21, 55), (23, 58),
     (25, 60), (28, 61), (30, 65), (28, 70), (22, 70), (18, 69),
     (14, 67), (12, 64), (8, 62), (5, 59), (5, 57), (2, 55), (-2, 53),
     (-5, 50), (-5, 48), (-8, 44), (-10, 40)],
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

# (number, place, x, y) in the 144px map rect (x12-640, y656-800).
PINS = [
    (1, "Kyiv", 362, 685), (2, "Fort Hood", 138, 706),
    (3, "Reko Diq", 426, 718), (4, "Gambia", 280, 724),
    (5, "Sarov", 384, 680), (6, "New Delhi", 443, 708),
    (7, "Doha", 400, 726), (8, "Sydney", 572, 774),
    (9, "Gaza", 366, 703), (10, "Riyadh", 384, 720),
    (11, "Hormuz", 412, 708), (12, "Kamo'oalewa *", 30, 789),
    (13, "Guanare", 187, 729), (14, "La Paz", 190, 756),
    (15, "Geneva", 316, 688), (16, "Rome", 332, 700),
    (17, "Kassanda", 364, 742),
]
MAP_KEY = [
    ["1 Kyiv", "2 Fort Hood", "3 Reko Diq", "4 Gambia", "5 Sarov",
     "6 New Delhi"],
    ["7 Doha", "8 Sydney", "9 Gaza", "10 Riyadh", "11 Hormuz",
     "12 Kamo'oalewa *"],
    ["13 Guanare", "14 La Paz", "15 Geneva", "16 Rome", "17 Kassanda"],
]

# ---------------------------------------------------------------- scenes
# Each scene draws on its own tile (w x h) so art can never spill
# into the text block or a neighbouring card.

def new_tile(w, h):
    img = Image.new("RGB", (w, h))
    return img, ImageDraw.Draw(img)


def stars(d, w, h, seeds):
    for sx, sy, r in seeds:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill="white")


def caption_band(d, w, h, x0, x1, text, fill, fg, size=9):
    f = sans_b(size)
    fit(text, f, x1 - x0 - 8)
    d.rectangle([x0, h - 15, x1, h - 2], fill=fill)
    d.text((x0 + 4, h - 14), text, font=f, fill=fg)


def scene_ukraine(w, h):
    img, d = new_tile(w, h)
    d.rectangle([0, 0, w, h], fill=(11, 27, 58))
    stars(d, w, h, [(20, 12, 1), (60, 8, 1), (110, 15, 1), (160, 9, 1),
                    (210, 14, 1), (260, 8, 1), (300, 16, 1), (40, 28, 1),
                    (140, 24, 1), (230, 26, 1), (280, 30, 1), (90, 20, 1)])
    # explosion glow bottom-right
    d.ellipse([w - 120, h - 55, w - 10, h + 10], fill=(230, 110, 20))
    d.ellipse([w - 95, h - 40, w - 30, h + 5], fill=(250, 190, 60))
    d.ellipse([w - 70, h - 45, w - 45, h - 20], fill=(120, 120, 120))
    d.ellipse([w - 55, h - 60, w - 35, h - 35], fill=(90, 90, 90))
    # buildings with lit windows
    d.rectangle([8, 62, 90, h - 12], fill=(8, 10, 18))
    d.rectangle([100, 70, 170, h - 12], fill=(10, 12, 22))
    for wx in (18, 38, 58, 112, 132, 152):
        d.rectangle([wx, 72, wx + 7, 80], fill=(250, 210, 90))
    # two power pylons with sagging cables
    for px in (200, 265):
        d.line([px, 30, px, h - 12], fill="black", width=4)
        d.line([px - 22, 38, px + 22, 38], fill="black", width=3)
        d.line([px - 22, 48, px + 22, 48], fill="black", width=3)
    d.arc([200, 38, 265, 70], 0, 180, fill="black", width=2)
    d.rectangle([0, h - 12, w, h], fill=(5, 5, 10))
    d.text((10, h - 24), "KYIV, UKRAINE", font=sans_b(10), fill="white")
    return img


def scene_forthood(w, h):
    img, d = new_tile(w, h)
    for y in range(h):
        t = y / h
        r = int(90 + 90 * t)
        g = int(60 + 60 * t)
        b = int(110 - 40 * t)
        d.line([0, y, w, y], fill=(r, g, b))
    # US flag on pole, left
    d.line([34, 12, 34, 78], fill=(40, 40, 40), width=3)
    for i in range(7):
        d.rectangle([38, 14 + i * 4, 108, 17 + i * 4],
                    fill=(178, 34, 52) if i % 2 == 0 else "white")
    d.rectangle([38, 14, 62, 30], fill=(30, 50, 110))
    for sx in (44, 50, 56):
        for sy in (18, 24):
            d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill="white")
    # clock face, hands 1:17, clear of the tag chip
    cx, cy = 124, 30
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill="white",
              outline=(40, 40, 40))
    d.line([cx, cy, cx + 6, cy - 7], fill="black", width=2)
    d.line([cx, cy, cx + 8, cy + 3], fill="black", width=2)
    # low block building with plaque
    d.rectangle([150, 58, 300, 86], fill=(120, 110, 95))
    for wx in range(160, 295, 18):
        d.rectangle([wx, 64, wx + 9, 74], fill=(250, 210, 90))
    d.rectangle([200, 52, 250, 58], fill=(60, 55, 50))
    d.text((208, 53), "FORT HOOD", font=sans_b(7), fill="white")
    # fence line
    d.line([0, 86, w, 86], fill=(60, 60, 60), width=2)
    # two floodlight poles, NARROW gold cones
    for px in (170, 290):
        d.line([px, 20, px, 86], fill=(50, 50, 50), width=3)
        d.polygon([(px - 5, 22), (px + 5, 22), (px + 16, 86),
                   (px - 16, 86)], fill=(200, 170, 60))
    # two green trees
    for tx in (120, 310):
        d.ellipse([tx - 8, 62, tx + 8, 78], fill=(30, 110, 50))
        d.line([tx, 78, tx, 86], fill=(60, 40, 20), width=3)
    d.rectangle([0, 86, w, h], fill=(140, 140, 140))
    d.rectangle([8, h - 16, 96, h - 3], fill=(250, 247, 238))
    d.text((12, h - 15), "1:17 P.M. CT", font=sans_b(10), fill=NAVY)
    return img


def scene_reko(w, h):
    img, d = new_tile(w, h)
    for y in range(h):
        t = y / h
        d.line([0, y, w, y],
               fill=(int(200 - 60 * t), int(110 + 20 * t),
                     int(60 + 60 * t)))
    d.ellipse([250, 8, 278, 36], fill=(250, 220, 130))
    # two mountain ridges with white peaks
    d.polygon([(0, h), (0, 55), (70, 20), (140, 55), (140, h)],
              fill=(120, 80, 50))
    d.polygon([(55, 32), (70, 20), (85, 32)], fill="white")
    d.polygon([(120, h), (120, 60), (200, 28), (280, 60), (280, h)],
              fill=(100, 65, 40))
    d.polygon([(188, 40), (200, 28), (212, 40)], fill="white")
    # tripod headframe with cross-bracing
    d.line([60, 88, 78, 30], fill=(40, 30, 20), width=4)
    d.line([96, 88, 78, 30], fill=(40, 30, 20), width=4)
    d.line([60, 88, 96, 88], fill=(40, 30, 20), width=3)
    d.line([66, 70, 90, 70], fill=(40, 30, 20), width=2)
    d.line([68, 55, 88, 55], fill=(40, 30, 20), width=2)
    # two camp huts
    for hx in (140, 175):
        d.rectangle([hx, 68, hx + 26, 88], fill=(150, 120, 80))
        d.polygon([(hx - 3, 68), (hx + 13, 56), (hx + 29, 68)],
                  fill=(90, 60, 40))
    # narrow floodlight cone, left
    d.line([20, 30, 20, 88], fill=(50, 50, 50), width=3)
    d.polygon([(15, 32), (25, 32), (36, 88), (4, 88)],
              fill=(200, 170, 60))
    # two orange trucks, right of the caption band
    for tx in (205, 265):
        d.rectangle([tx, 66, tx + 34, 84], fill=(220, 110, 30))
        d.rectangle([tx + 22, 58, tx + 34, 66], fill=(220, 110, 30))
        d.ellipse([tx + 4, 80, tx + 12, 88], fill="black")
        d.ellipse([tx + 22, 80, tx + 30, 88], fill="black")
        d.ellipse([tx + 40, 82, tx + 46, 88], fill=(200, 190, 170))
    d.rectangle([0, 88, w, h], fill=(40, 30, 22))
    caption_band(d, w, h, 30, 175, "REKO DIQ, BALOCHISTAN",
                 (10, 10, 16), GOLD, size=10)
    return img


def scene_gambia(w, h):
    img, d = new_tile(w, h)
    d.rectangle([0, 0, w, h], fill=(245, 240, 220))
    # top red/navy/green stripe
    d.rectangle([0, 0, w, 6], fill=RED)
    d.rectangle([0, 6, w, 12], fill=NAVY)
    d.rectangle([0, 12, w, 18], fill=(30, 140, 60))
    # ballot box with flag stripes, left (no VOTE text: it collided
    # with the number badge)
    d.rectangle([10, 28, 46, 46], fill="white", outline=(60, 60, 60))
    d.rectangle([10, 28, 46, 34], fill=RED)
    d.rectangle([10, 34, 46, 40], fill=NAVY)
    d.rectangle([10, 40, 46, 46], fill=(30, 140, 60))
    # seven voters in a row right of the box
    cols = [RED, BLUE, (30, 140, 60), (220, 180, 30), (123, 45, 139),
            (230, 110, 20), (0, 150, 150)]
    for i, c in enumerate(cols):
        vx = 56 + i * 13
        d.ellipse([vx - 4, 28, vx + 4, 36], fill=c)
        d.rectangle([vx - 4, 36, vx + 4, 48], fill=c)
    # striped polling canopy on two poles, right
    d.line([150, 18, 150, 50], fill=(60, 60, 60), width=2)
    d.line([186, 18, 186, 50], fill=(60, 60, 60), width=2)
    for i in range(6):
        d.rectangle([148 + i * 7, 18, 155 + i * 7, 24],
                    fill=RED if i % 2 == 0 else "white")
    # yellow sun, clear of the tag chip (below it)
    d.ellipse([168, 30, 180, 42], fill=(250, 210, 60))
    d.rectangle([0, 52, w, h], fill=(210, 190, 140))
    d.text((10, h - 13), "1,146,474 VOTERS", font=sans_b(9), fill=NAVY)
    return img


def scene_sarov(w, h):
    img, d = new_tile(w, h)
    d.rectangle([0, 0, w, h], fill=(11, 27, 58))
    stars(d, w, h, [(30, 10, 1), (70, 14, 1), (120, 8, 1), (160, 12, 1)])
    # grey smoke circles on the RIGHT side only
    for sx, sy, r in [(150, 18, 12), (170, 12, 9), (185, 22, 10)]:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(140, 140, 140))
    # label drawn AFTER the smoke, on top
    d.text((30, 8), "SAROV, RUSSIA", font=sans_b(10), fill="white")
    # big orange/yellow flames
    d.polygon([(70, 58), (95, 18), (120, 58)], fill=(230, 110, 20))
    d.polygon([(85, 58), (100, 28), (115, 58)], fill=(250, 200, 60))
    d.polygon([(95, 58), (105, 38), (112, 58)], fill=(250, 230, 120))
    # grey building with yellow windows row
    d.rectangle([8, 44, 60, 58], fill=(90, 90, 95))
    for wx in (14, 26, 38, 50):
        d.rectangle([wx, 48, wx + 6, 54], fill=(250, 210, 90))
    d.rectangle([0, 58, w, h], fill=(10, 10, 14))
    return img


def scene_spicejet(w, h):
    img, d = new_tile(w, h)
    d.rectangle([0, 0, w, h], fill=(220, 235, 245))
    d.ellipse([120, 8, 160, 20], fill="white")
    d.ellipse([20, 16, 55, 26], fill="white")
    # yellow sun top-left, clear of the badge
    d.ellipse([34, 10, 46, 22], fill=(250, 210, 60))
    # white plane, red tail top at scene y+26
    d.ellipse([40, 28, 150, 46], fill="white")
    d.polygon([(140, 26), (155, 26), (150, 40), (140, 40)], fill=RED)
    d.rectangle([45, 34, 145, 38], fill=RED)
    for wx in range(60, 135, 12):
        d.ellipse([wx, 30, wx + 6, 34], fill=BLUE)
    d.polygon([(40, 30), (52, 36), (40, 44)], fill="white")
    # red no-entry circle, bottom-right
    d.ellipse([168, 38, 186, 56], fill=RED)
    d.rectangle([170, 45, 184, 49], fill="white")
    d.rectangle([0, 56, w, h], fill=(150, 150, 150))
    return img


def scene_doha(w, h):
    img, d = new_tile(w, h)
    d.rectangle([0, 0, w, h], fill=(230, 210, 170))
    d.ellipse([160, 6, 176, 22], fill=(250, 220, 120))
    # purple/grey towers with yellow windows
    d.rectangle([12, 22, 40, 58], fill=(110, 80, 140))
    d.rectangle([46, 12, 72, 58], fill=(120, 120, 130))
    d.rectangle([78, 28, 100, 58], fill=(110, 80, 140))
    for tx in (18, 52, 84):
        for ty in (28, 38, 48):
            d.rectangle([tx, ty, tx + 6, ty + 5], fill=(250, 210, 90))
    # white building, blue dome + blue stripe
    d.rectangle([110, 38, 180, 58], fill="white")
    d.rectangle([110, 52, 180, 56], fill=BLUE)
    d.pieslice([128, 22, 162, 44], 180, 360, fill=BLUE)
    d.line([110, 20, 110, 38], fill=(60, 60, 60), width=2)
    d.line([182, 20, 182, 38], fill=(60, 60, 60), width=2)
    d.rectangle([110, 14, 122, 20], fill=RED)
    d.rectangle([182, 14, 194, 20], fill=(30, 140, 60))
    d.rectangle([0, 58, w, h], fill=(200, 180, 140))
    return img


def scene_sydney(w, h):
    img, d = new_tile(w, h)
    d.rectangle([0, 0, w, h], fill=(240, 150, 60))
    d.ellipse([150, 4, 186, 40], fill=(250, 200, 60))
    # thermometer with red mercury near the top (clear of the badge)
    d.rectangle([32, 14, 42, 52], fill="white", outline=(60, 60, 60))
    d.rectangle([35, 18, 39, 52], fill=RED)
    d.ellipse([28, 48, 46, 58], fill=RED)
    # gum-tree silhouette
    d.line([60, 30, 60, 58], fill=(60, 50, 30), width=4)
    d.ellipse([44, 14, 76, 34], fill=(40, 90, 40))
    # 3 heat shimmer lines, drawn BEFORE the sign
    for sx in (90, 110, 130):
        d.line([(sx, 44), (sx + 6, 34), (sx, 24)], fill=(255, 220, 150),
               width=2)
    # FIRE BAN sign drawn AFTER the shimmer
    d.rectangle([88, 30, 150, 46], fill=RED)
    d.text((92, 33), "FIRE BAN", font=sans_b(9), fill="white")
    d.rectangle([0, 56, w, h], fill=(190, 160, 90))
    for gx in range(0, w, 14):
        d.line([gx, 58, gx + 4, 54], fill=(140, 110, 50), width=1)
    return img


def scene_gaza(w, h):
    img, d = new_tile(w, h)
    d.rectangle([0, 0, w, h], fill=(140, 150, 160))
    for i in range(10):
        rx = 12 + i * 18
        d.line([rx, 6, rx - 6, 22], fill=(200, 210, 220), width=2)
    # flood water
    d.rectangle([0, 40, w, h], fill=(70, 120, 170))
    # two tents in the water
    for tx in (20, 105):
        d.polygon([(tx, 44), (tx + 28, 20), (tx + 56, 44)],
                  fill=(230, 230, 220))
        d.polygon([(tx + 22, 44), (tx + 28, 20), (tx + 34, 44)],
                  fill=(120, 120, 110))
        d.rectangle([tx + 6, 44, tx + 50, 48], fill=(50, 90, 130))
    # puddle reflections
    d.line([30, 52, 70, 52], fill=(200, 220, 240), width=2)
    d.line([120, 52, 160, 52], fill=(200, 220, 240), width=2)
    return img


def scene_saudi(w, h):
    img, d = new_tile(w, h)
    d.rectangle([0, 0, w, h], fill=(11, 27, 58))
    stars(d, w, h, [(20, 10, 1), (60, 14, 1), (120, 8, 1), (170, 12, 1)])
    # missile arc (white-grey trail) broken by an intercept starburst
    pts = []
    for i in range(21):
        t = i / 20
        pts.append((20 + t * 150, 46 - 34 * 4 * t * (1 - t) * 0.9 - 6))
    d.line(pts, fill=(220, 220, 220), width=3)
    bx, by = 95, 18
    for ang in range(0, 360, 45):
        import math
        r = 12
        x2 = bx + r * math.cos(math.radians(ang))
        y2 = by + r * math.sin(math.radians(ang))
        d.line([bx, by, x2, y2], fill=(250, 160, 40), width=3)
    d.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=(250, 200, 60))
    # Riyadh skyline, one tall tower with lit windows
    d.rectangle([10, 44, 40, 58], fill=(20, 20, 30))
    d.rectangle([46, 30, 66, 58], fill=(25, 25, 35))
    d.rectangle([72, 46, 110, 58], fill=(20, 20, 30))
    d.rectangle([120, 40, 160, 58], fill=(25, 25, 35))
    d.rectangle([166, 48, 190, 58], fill=(20, 20, 30))
    for wx in (52, 58, 130, 140, 150):
        d.rectangle([wx, 36, wx + 4, 42], fill=(250, 210, 90))
    # pale radar arc sweeping from the right
    d.arc([140, -10, 220, 50], 200, 340, fill=(180, 200, 220), width=2)
    caption_band(d, w, h, 24, 104, "RIYADH REGION", (10, 10, 16),
                 "white", size=9)
    return img


def scene_iran(w, h):
    img, d = new_tile(w, h)
    d.rectangle([0, 0, w, 16], fill=(220, 110, 50))
    d.rectangle([0, 16, w, h], fill=(20, 90, 100))
    # five tanker silhouettes with fire plumes and smoke
    for i in range(5):
        tx = 8 + i * 37
        d.rectangle([tx, 34, tx + 30, 46], fill=(15, 15, 20))
        d.rectangle([tx + 20, 26, tx + 26, 34], fill=(15, 15, 20))
        d.polygon([(tx + 8, 34), (tx + 14, 20), (tx + 20, 34)],
                  fill=(250, 140, 30))
        d.polygon([(tx + 11, 30), (tx + 14, 22), (tx + 17, 30)],
                  fill=(250, 210, 60))
        d.ellipse([tx + 10, 12, tx + 18, 20], fill=(150, 150, 150))
    # wave lines
    for wy in (50, 54):
        for wx in range(0, w, 24):
            d.arc([wx, wy, wx + 16, wy + 8], 0, 180,
                  fill=(180, 220, 230), width=1)
    caption_band(d, w, h, 24, 126, "STRAIT OF HORMUZ", (10, 10, 16),
                 "white", size=9)
    return img


def scene_tianwen(w, h):
    img, d = new_tile(w, h)
    d.rectangle([0, 0, w, h], fill="black")
    stars(d, w, h, [(16, 10, 1), (50, 8, 1), (90, 12, 1), (130, 8, 1),
                    (170, 12, 1), (30, 20, 1), (110, 20, 1)])
    # cratered asteroid, CLIPPED to the tile (bottom = scene bottom)
    d.ellipse([-30, 26, w + 30, h + 40], fill=(150, 150, 150))
    for cx, cy, r in [(40, 44, 6), (90, 52, 8), (140, 46, 5),
                      (170, 54, 6), (65, 56, 4)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(110, 110, 110))
    # small white probe with a thin sampling arm touching the surface
    d.rectangle([88, 12, 106, 20], fill="white")
    d.rectangle([92, 20, 102, 26], fill="white")
    d.line([97, 26, 97, 40], fill="white", width=1)
    d.ellipse([94, 38, 100, 44], fill="white")
    # tiny blue Earth dot, top-right, clear of the tag chip
    d.ellipse([160, 30, 166, 36], fill=(80, 140, 230))
    caption_band(d, w, h, 24, 156, "KAMO'OALEWA \u00b7 03:59 UTC",
                 (0, 0, 0), "white", size=9)
    return img


def scene_machado(w, h):
    img, d = new_tile(w, h)
    d.rectangle([0, 0, w, h], fill=(190, 215, 240))
    # green hills
    d.ellipse([-20, 34, 110, 62], fill=(90, 160, 90))
    d.ellipse([90, 38, 220, 66], fill=(70, 140, 70))
    # small white church/shrine with dome at the right, dome below chip
    d.rectangle([150, 30, 178, 48], fill="white")
    d.pieslice([152, 18, 176, 36], 180, 360, fill=(220, 220, 220))
    d.rectangle([162, 14, 166, 20], fill=(120, 120, 120))
    # road across the scene
    d.rectangle([0, 36, w, 46], fill=(90, 90, 90))
    d.line([0, 41, w, 41], fill=(250, 220, 60), width=1)
    # two cars in convoy
    for cx, col in [(30, "white"), (75, (40, 40, 50))]:
        d.rectangle([cx, 30, cx + 30, 40], fill=col)
        d.rectangle([cx + 6, 26, cx + 22, 30], fill=col)
        d.ellipse([cx + 4, 38, cx + 10, 44], fill="black")
        d.ellipse([cx + 20, 38, cx + 26, 44], fill="black")
    # roadside crowd of small red figures below the road, right
    for i in range(5):
        fx = 140 + i * 9
        d.ellipse([fx - 2, 48, fx + 2, 52], fill=RED)
        d.rectangle([fx - 2, 52, fx + 2, 56], fill=RED)
    # 4 small grey stone dots in the air above the cars
    for sx, sy in [(50, 24), (62, 20), (86, 22), (98, 18)]:
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(120, 120, 120))
    caption_band(d, w, h, 4, 125, "GUANARE, VENEZUELA",
                 (10, 10, 16), "white", size=9)
    return img


SCENES = {
    1: scene_ukraine, 2: scene_forthood, 3: scene_reko,
    4: scene_gambia, 5: scene_sarov, 6: scene_spicejet,
    7: scene_doha, 8: scene_sydney, 9: scene_gaza,
    10: scene_saudi, 11: scene_iran, 12: scene_tianwen,
    13: scene_machado,
}

# ---------------------------------------------------------------- layout

def draw_hero_card(img, d, x, hero):
    y0, y1 = 130, 350
    d.rectangle([x, y0, x + 326, y1], fill="white", outline=BORDER)
    tile = SCENES[hero["num"]](326, 100)
    img.paste(tile, (x, 130))
    badge(d, x + 6, 136, hero["num"], 11)
    tag_chip(d, x, 130, 326, hero["tag"])
    tx = x + 10
    d.text((tx, 236), hero["kicker"], font=sans_b(11), fill=RED)
    fit(hero["headline"], serif_b(19), 306)
    d.text((tx, 251), hero["headline"], font=serif_b(19), fill=DARK)
    deck = wrap(hero["deck"], sans(13), 306)
    assert len(deck) <= 3, "hero deck too long: %r" % deck
    for i, line in enumerate(deck):
        d.text((tx, 275 + i * 14), line, font=sans(13), fill=DARK)
    why_pre, why_rest = "WHY IT MATTERS: ", hero["why"]
    fit(why_pre + why_rest, sans(11), 306)
    d.text((tx, 319), why_pre, font=sans_b(11), fill=RED)
    d.text((tx + tw(why_pre, sans_b(11)), 319), why_rest,
           font=sans(11), fill=DARK)
    d.text((tx, 335), hero["src"], font=sans(10), fill=DARK)
    pill(d, x + 316, 333, hero["pill"])


def draw_mid_card(img, d, x, y0, mid):
    y1 = y0 + 136
    d.rectangle([x, y0, x + 194, y1], fill="white", outline=BORDER)
    tile = SCENES[mid["num"]](194, 60)
    img.paste(tile, (x, y0))
    badge(d, x + 6, y0 + 6, mid["num"], 10)
    tag_chip(d, x, y0, 194, mid["tag"])
    ty = y0 + 60
    tx = x + 8
    d.text((tx, ty + 2), mid["kicker"], font=sans_b(10), fill=RED)
    head = wrap(mid["headline"], serif_b(14), 178)
    assert len(head) <= 2, "mid headline too long: %r" % head
    for i, line in enumerate(head):
        d.text((tx, ty + 12 + i * 14), line, font=serif_b(14), fill=DARK)
    deck = wrap(mid["deck"], sans(11), 178)
    assert len(deck) <= 2, "mid deck too long: %r" % deck
    for i, line in enumerate(deck):
        d.text((tx, ty + 41 + i * 11), line, font=sans(11), fill=DARK)
    d.text((tx, ty + 66), mid["src"], font=sans(9), fill=DARK)
    pill_mid(d, x + 186, ty + 64, mid["pill"])


def draw_map(d):
    # header
    d.text((10, 638), "WHERE IT HAPPENED \u2014 PINS ARE STORY "
           "NUMBERS \u00b7 RED = LEAD", font=sans_b(13), fill=RED)
    # sea
    d.rectangle([12, 656, 640, 800], fill=SEA, outline=BORDER)
    # continents
    for poly in CONTINENTS:
        pts = [(12 + (lon + 170) / 360 * 628,
                656 + (78 - lat) / 136 * 144) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    # pins
    for i, (num, _place, px, py) in enumerate(PINS):
        assert 12 <= px <= 640 and 656 <= py <= 800, "pin outside map"
        for j in range(i):
            qx, qy = PINS[j][2], PINS[j][3]
            dist = ((px - qx) ** 2 + (py - qy) ** 2) ** 0.5
            assert dist >= 15, "pins %d/%d too close (%.1f)" % (
                num, PINS[j][0], dist)
        col = RED if num <= 3 else BLUE
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=col)
        d.text((px, py), str(num), font=sans_b(8), fill="white",
               anchor="mm")
    # key, right of the map
    key_rows = [664, 680, 696, 712, 728, 744]
    for ci, col in enumerate(MAP_KEY):
        kx = 652 + ci * 120
        for ri, item in enumerate(col):
            num_s, place = item.split(" ", 1)
            y = key_rows[ri]
            d.text((kx, y), num_s, font=sans_b(10), fill=RED)
            d.text((kx + tw(num_s + " ", sans_b(10)), y), place,
                   font=sans(10), fill=DARK)
    d.text((652, 762), "* asteroid, off Earth", font=sans(10),
           fill=MUTED)


def draw_briefs(d):
    d.text((10, 808), "ALSO TODAY \u2014 27 MORE STORIES",
           font=sans_b(13), fill=RED)
    d.line([10, 822, 1014, 822], fill=BORDER, width=1)
    tops = [826 + i * 14 for i in range(9)]
    for ci in range(3):
        cx = 10 + ci * 338
        for ri in range(9):
            num, tag, rest, src = BRIEFS[ci * 9 + ri]
            y = tops[ri]
            prefix = "%d. %s " % (num, tag)
            tagw = tw("[%s]" % src, sans_b(10))
            fit(prefix + rest, sans(12), 326 - tagw - 10)
            d.text((cx, y), prefix, font=sans_b(12), fill=RED)
            d.text((cx + tw(prefix, sans_b(12)), y), rest,
                   font=sans(12), fill=DARK)
            d.text((cx + 326 - tagw, y), "[%s]" % src,
                   font=sans_b(10), fill=MUTED)


def build():
    # story-number integrity: pictured 1-13, briefs 14-40, each once
    pictured = {h["num"] for h in HEROES} | {m["num"] for m in MIDS}
    briefed = {b[0] for b in BRIEFS}
    assert pictured == set(range(1, 14)), pictured
    assert briefed == set(range(14, 41)), briefed
    assert not (pictured & briefed)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # masthead 0-74
    d.rectangle([0, 0, W, 74], fill=NAVY)
    d.text((10, 8), "THE WORLD TODAY", font=sans_b(15), fill=GOLD)
    right = "40 STORIES \u2022 10 REGIONS"
    d.text((W - 10 - tw(right, sans_b(14)), 8), right,
           font=sans_b(14), fill="white")
    title = "SATURDAY 5 DECEMBER 2026"
    d.text((W / 2, 19), title, font=serif_b(40), fill="white",
           anchor="ma")
    sub = ("Russian strikes kill 12 in Ukraine \u00b7 Fort Hood gunman "
           "executed \u00b7 Reko siege ends \u00b7 Gambia votes")
    d.text((W / 2, 59), sub, font=sans(13), fill=GOLD, anchor="ma")
    d.rectangle([0, 74, W, 77], fill=GOLD)

    # numbers strip 77-108 (own row)
    for (label, value, ref), cx in zip(STRIP, STRIP_X):
        d.text((cx, 79), label, font=sans_b(11), fill=RED)
        fit(value, serif_b(18), 170)
        d.text((cx, 90), value, font=serif_b(18), fill=DARK)
        d.text((cx + tw(value, serif_b(18)) + 2, 90),
               str(ref), font=sans_b(8), fill=RED)

    # timeline 108-130 (own row, separate from the strip)
    d.rectangle([0, 108, W, 130], fill=NAVY)
    d.text((10, 109), "THE DAY IN UTC", font=sans_b(12), fill=GOLD)
    for (t, label), bx in zip(TIMELINE, BEAT_X):
        d.text((bx, 109), t, font=sans_b(12), fill=GOLD)
        fit(label, sans(10), 140)
        d.text((bx, 118), label, font=sans(10), fill="white")

    # heroes 130-350
    for hero, hx in zip(HEROES, [10, 348, 686]):
        draw_hero_card(img, d, hx, hero)

    # mids rows 1+2
    for mid, mx in zip(MIDS[:5], [12, 214, 416, 618, 820]):
        draw_mid_card(img, d, mx, 354, mid)
    for mid, mx in zip(MIDS[5:], [12, 214, 416, 618, 820]):
        draw_mid_card(img, d, mx, 494, mid)

    # map 634-800 (144px panel)
    draw_map(d)

    # briefs 804-958
    draw_briefs(d)

    # footer 958-1024
    d.rectangle([0, 958, W, 1024], fill=NAVY)
    d.text((W / 2, 964), "DATE CHECK \u2014 WHAT WAS LEFT OUT, AND WHY",
           font=sans_b(13), fill=GOLD, anchor="ma")
    for y, text, f in [(979, FOOTER_L1, sans(12)),
                       (992, FOOTER_L2, sans(12)),
                       (1005, FOOTER_L3, sans(10))]:
        fit(text, f, 1004)
        d.text((W / 2, y), text, font=f,
               fill="white" if y < 1005 else (170, 170, 160),
               anchor="ma")

    assert H == 1024
    img.save("entry.png")
    print("wrote entry.png")


if __name__ == "__main__":
    build()
