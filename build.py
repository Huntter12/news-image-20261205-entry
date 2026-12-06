#!/usr/bin/env python3
"""news-image-20261205 v17 — draws entry.png (1024x1024) with Pillow only.

Blind rewrite from hidden_files/news-image-20261205-v17-spec.md.
H17: mirror #1's mids — Sudan (25, verified 5-Dec report) / Uganda /
Chelsea / Hadjar promoted; Sarov / SpiceJet / Doha / Sydney demoted to
briefs; taller map panel (144px); numbers strip 12/8/25/570/1961/1,146,474.
Deterministic: no randomness, no timestamps, fixed draw order.
"""
import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FD = "/usr/share/fonts/truetype/liberation"

PAPER = (250, 247, 238)
NAVY = (13, 32, 66)
RED = (200, 30, 30)
GOLD = (246, 207, 118)
BORDER = (150, 140, 120)
DARK = (30, 30, 30)
MUTED = (110, 110, 105)
SEA = (207, 227, 238)
LAND = (217, 200, 154)
LAND_OUT = (183, 166, 126)
PILL = {"CONFIRMED": (30, 122, 52), "OFFICIAL": (29, 78, 158),
        "REPORTED": (185, 122, 10), "CLAIM": (123, 45, 139)}

_cache = {}


def F(name, size):
    key = (name, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(os.path.join(FD, name), size)
    return _cache[key]


def serif_b(s):
    return F("LiberationSerif-Bold.ttf", s)


def sans(s):
    return F("LiberationSans-Regular.ttf", s)


def sans_b(s):
    return F("LiberationSans-Bold.ttf", s)


def tw(font, s):
    return font.getlength(s)


def chk(cond, msg):
    if not cond:
        raise AssertionError(msg)


def wrap(text, font, width):
    """Greedy word wrap; returns list of lines, each <= width."""
    words = text.split(" ")
    lines, cur = [], ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if tw(font, trial) <= width:
            cur = trial
        else:
            chk(cur != "", "single word too wide: %r" % wd)
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def pill(d, x_right, y, text, color, fsize=9, h=14):
    font = sans_b(fsize)
    w = tw(font, text) + 12
    d.rounded_rectangle([x_right - w, y, x_right, y + h], radius=h // 2,
                        fill=color)
    d.text((x_right - w / 2, y + h / 2), text, font=font, fill="white",
           anchor="mm")
    return w


def tag_chip(d, sx, sy, w, text):
    """Red scene-tag chip, top-right inset 4px; returns its left edge."""
    font = sans_b(9)
    cw = tw(font, text) + 10
    x0 = sx + w - 4 - cw
    d.rounded_rectangle([x0, sy + 4, sx + w - 4, sy + 18], radius=4, fill=RED)
    d.text(((x0 + sx + w - 4) / 2, sy + 11), text, font=font, fill="white",
           anchor="mm")
    return x0


def badge(d, sx, sy, num, r):
    cx, cy = sx + 6 + r, sy + 6 + r
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    d.text((cx, cy), str(num), font=sans_b(13 if r >= 11 else 11),
           fill="white", anchor="mm")


def caption_band(d, sx, sy, w, h, text, fsize=9, x0off=24, textoff=28):
    """Dark band sized to the caption text; drawn last. Returns band rect."""
    font = sans_b(fsize)
    bw = tw(font, text) + 16
    x0 = sx + x0off
    x1 = sx + textoff + tw(font, text) + 4
    chk(x1 <= sx + w - 4, "caption band overflows scene: %s" % text)
    d.rectangle([x0, sy + h - 10, x1, sy + h - 1], fill=(0, 0, 0))
    d.text((sx + textoff, sy + h - 9), text, font=font, fill="white",
           anchor="lt")
    return (x0, sy + h - 10, x1, sy + h - 1)


# ---------------------------------------------------------------- data
HEROES = [
    dict(num=1, kicker="UKRAINE • WAR", headline="Russian strikes kill at least 12",
         deck=["123 drones and 25 cruise missiles overnight;",
               "Kyiv hit, Kaniv dam on the Dnipro struck;",
               "power cuts run all day in most regions."],
         why="Winter blackouts for millions.",
         source="Reuters · Al Jazeera", pill="CONFIRMED", tag="12 KILLED"),
    dict(num=2, kicker="UNITED STATES • JUSTICE", headline="Fort Hood gunman executed",
         deck=["Nidal Hasan, 56, shot dead at 1:17 p.m. CT",
               "by a 14-soldier firing squad at Fort Hood;",
               "first US military execution since 1961."],
         why="First military execution in 65 years.",
         source="Reuters · AP · US Army", pill="CONFIRMED", tag="1ST IN 65 YRS"),
    dict(num=3, kicker="PAKISTAN • SECURITY", headline="Reko Diq siege ends, 8 dead",
         deck=["Gunmen killed eight hostages — five Pakistanis,",
               "an Australian and two South Africans;",
               "troops kill all 7 attackers; 1,000+ evacuated."],
         why="A giant untapped copper-gold deposit.",
         source="AP · Pakistan govt", pill="CONFIRMED", tag="8 HOSTAGES DEAD"),
]

MIDS = [
    dict(num=4, kicker="THE GAMBIA • ELECTION", headline="Gambia votes on a third term",
         deck=["Seven candidates; 1.1m voters", "vote by marbles; results due."],
         source="IEC · Reuters", pill="CONFIRMED", tag="7 CANDIDATES"),
    dict(num=5, kicker="SUDAN • WAR", headline="Drone strike kills 25 of one family",
         deck=["Family returning from a gathering;",
               "in West Kordofan; 27 wounded."],
         source="Sudan War Monitor", pill="REPORTED", tag="25 KILLED"),
    dict(num=6, kicker="SAUDI ARABIA • DEFENCE", headline="Saudis down Houthi missile",
         deck=["Coalition destroys missile", "aimed at Riyadh region."],
         source="Reuters · Coalition", pill="OFFICIAL", tag="INTERCEPTED"),
    dict(num=7, kicker="IRAN • GULF", headline="Iran says 5 tankers exploded",
         deck=["IRGC claims five tankers", "ablaze; no ship named."],
         source="IRNA · AP", pill="CLAIM", tag="IRAN'S CLAIM"),
    dict(num=8, kicker="GAZA • HUMANITARIAN", headline="Rain floods Gaza camps",
         deck=["Winter rain floods the camps;", "WHO: 570 meningitis cases."],
         source="Al Jazeera · WHO", pill="REPORTED", tag="FLOODED"),
    dict(num=9, kicker="CHINA • SPACE", headline="Tianwen-2 collects asteroid samples",
         deck=["Probe touches Kamo'oalewa", "at 03:59 UTC; first samples."],
         source="CNSA · Xinhua", pill="OFFICIAL", tag="FIRST SAMPLES"),
    dict(num=10, kicker="VENEZUELA • POLITICS", headline="Stones thrown at Machado convoy",
         deck=["Pro-government crowd pelts", "convoy; en route, unhurt."],
         source="Reuters · SNTP", pill="CONFIRMED", tag="CONVOY HIT"),
    dict(num=11, kicker="UGANDA • ROADS", headline="Bus and taxi collide, killing 10",
         deck=["School bus swerves into taxi;", "at Nalutuntu; 6 badly hurt."],
         source="Pearl Times · Police", pill="CONFIRMED", tag="10 KILLED"),
    dict(num=12, kicker="ENGLAND • FOOTBALL", headline="Chelsea beat Liverpool 3-0",
         deck=["Caicedo 17', Emegha 82',", "Estevão 87'; Barcola sent off."],
         source="Reuters · Sky", pill="CONFIRMED", tag="CHE 3-0 LIV"),
    dict(num=13, kicker="ABU DHABI • F1", headline="Hadjar takes first F1 pole",
         deck=["Red Bull rookie tops all three", "sessions; 1:23.956 in Q3."],
         source="F1 · Reuters", pill="CONFIRMED", tag="POLE"),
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
    (35, "SAROV", "Blast kills five at arms centre.", "Reuters"),
    (36, "SPICEJET", "Flights halt 5–10 Dec; back 11 Dec.", "Reuters"),
    (37, "DOHA", "Forum opens its 24th edition.", "QNA"),
    (38, "SYDNEY", "Cools after 40° heat; fire bans hold.", "BoM"),
    (39, "HASINA", "Ex-PM plans return home.", "Jagran Josh"),
    (40, "NARANG", "Takes over Indian Olympic body.", "Jagran Josh"),
]

NUMBERS = [("UKRAINE KILLED", "12", "1"), ("HOSTAGES DEAD", "8", "3"),
           ("SUDAN CIVILIANS", "25", "5"), ("GAZA MENINGITIS", "570", "8"),
           ("LAST US EXECUTION", "1961", "2"),
           ("GAMBIA VOTERS", "1,146,474", "4")]

TIMELINE = [("00:37", "Grenade wounds soldiers"),
            ("03:59", "Tianwen-2 touches asteroid"),
            ("08:00", "Gambia polls open"),
            ("12:30", "Chelsea v Liverpool"),
            ("17:00", "Gambia polls close"),
            ("19:17", "Hasan pronounced dead")]

# Map: lon/lat polygons (simplified but recognisable).
CONTINENTS = [
    [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60), (-135, 58),
     (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24),
     (-105, 20), (-97, 16), (-94, 17), (-90, 14), (-86, 12), (-83, 9),
     (-80, 8), (-79, 9), (-81, 13), (-84, 16), (-87, 16), (-88, 18),
     (-90, 21), (-91, 19), (-97, 26), (-93, 30), (-89, 30), (-84, 30),
     (-81, 26), (-80, 32), (-76, 35), (-74, 40), (-70, 42), (-68, 44),
     (-65, 44), (-60, 47), (-55, 52), (-60, 55), (-65, 58), (-68, 58),
     (-72, 62), (-78, 62), (-85, 66), (-92, 66), (-95, 69), (-110, 68),
     (-125, 70), (-140, 70), (-155, 71), (-165, 68)],
    [(-58, 64), (-52, 60), (-44, 60), (-40, 64), (-32, 68), (-22, 70),
     (-25, 76), (-35, 78), (-50, 76), (-58, 72)],
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-70, -50), (-68, -55),
     (-65, -55), (-68, -50), (-65, -45), (-62, -41), (-57, -38), (-48, -28),
     (-41, -23), (-39, -17), (-35, -8), (-35, -5), (-40, -3), (-44, -2),
     (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12), (-75, 11)],
    [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36),
     (10, 37), (11, 34), (20, 32), (25, 32), (32, 31), (34, 28), (35, 24),
     (37, 20), (39, 18), (43, 12), (46, 11), (51, 12), (51, 10), (48, 5),
     (44, 0), (41, -3), (40, -8), (40, -15), (36, -20), (33, -26),
     (28, -33), (20, -35), (17, -32), (15, -27), (13, -20), (12, -15),
     (13, -10), (9, -1), (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50), (4, 52),
     (8, 54), (8, 57), (12, 56), (18, 56), (21, 55), (23, 58), (25, 60),
     (28, 61), (30, 65), (28, 70), (22, 70), (18, 69), (14, 67), (12, 64),
     (8, 62), (5, 59), (5, 57), (2, 55), (-2, 53), (-5, 50), (-5, 48),
     (-8, 44), (-10, 40)],
    [(30, 70), (40, 68), (55, 69), (70, 72), (85, 74), (100, 77), (115, 74),
     (130, 73), (145, 72), (158, 70), (162, 62), (158, 56), (150, 59),
     (142, 53), (140, 44), (134, 42), (129, 38), (126, 35), (122, 38),
     (120, 31), (119, 26), (111, 21), (108, 17), (105, 9), (103, 6),
     (100, 8), (98, 12), (96, 16), (93, 17), (91, 22), (88, 22), (85, 19),
     (82, 16), (80, 13), (77, 8), (74, 13), (71, 20), (67, 24), (62, 25),
     (58, 26), (55, 26), (52, 27), (49, 30), (47, 30), (43, 28), (40, 25),
     (37, 22), (35, 20), (34, 17), (36, 15), (39, 12), (42, 12), (45, 12),
     (48, 14), (51, 15), (55, 17), (58, 21), (59, 23), (57, 26), (54, 26),
     (51, 28), (48, 29), (44, 29), (40, 27), (37, 25), (35, 28), (33, 31),
     (30, 36), (28, 40), (27, 45), (28, 52), (30, 60)],
    [(114, -22), (113, -26), (115, -32), (118, -35), (124, -33), (129, -32),
     (132, -32), (136, -35), (140, -38), (145, -38), (150, -37), (153, -32),
     (153, -27), (150, -23), (146, -19), (142, -15), (142, -11), (137, -12),
     (135, -15), (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    [(-5, 50), (-3, 53), (-1, 51), (-1, 53), (-3, 55), (-5, 54)],
    [(130, 31), (132, 33), (134, 34), (137, 35), (139, 37), (141, 40),
     (142, 43), (140, 44), (138, 40), (136, 37), (133, 35), (131, 33)],
    [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38), (175, -41),
     (172, -43), (168, -46)],
]

# Pins: (number, x, y) — nudged from true lon/lat only where circles overlap.
PINS = [(1, 362, 685), (2, 138, 706), (3, 426, 718), (4, 280, 724),
        (5, 352, 728), (6, 443, 708), (7, 400, 726), (8, 572, 774),
        (9, 366, 703), (10, 384, 720), (11, 412, 708), (12, 30, 789),
        (13, 187, 729), (14, 190, 756), (15, 316, 688), (16, 332, 700),
        (17, 364, 742)]
MAP_KEY = [["1 Kyiv", "2 Fort Hood", "3 Reko Diq", "4 Gambia", "5 Kordofan",
            "6 New Delhi"],
           ["7 Doha", "8 Sydney", "9 Gaza", "10 Riyadh", "11 Hormuz",
            "12 Kamo'oalewa *"],
           ["13 Guanare", "14 La Paz", "15 Geneva", "16 Rome", "17 Kassanda"]]

# ---------------------------------------------------------------- scenes
def scene_ukraine(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(10, 26, 58))
    for (x, y) in [(20, 12), (60, 8), (100, 16), (150, 10), (190, 14),
                   (230, 8), (270, 15), (300, 10), (40, 25), (120, 22),
                   (210, 26), (290, 24)]:
        d.ellipse([sx + x - 1, sy + y - 1, sx + x + 1, sy + y + 1],
                  fill="white")
    # explosion glow bottom-right + smoke
    d.ellipse([sx + 225, sy + 48, sx + 315, sy + 92], fill=(230, 110, 30))
    d.ellipse([sx + 245, sy + 58, sx + 295, sy + 88], fill=(250, 190, 60))
    for (x, y, r) in [(255, 45, 12), (272, 36, 14), (290, 44, 10)]:
        d.ellipse([sx + x - r, sy + y - r, sx + x + r, sy + y + r],
                  fill=(90, 90, 95))
    # two power pylons with sagging cables
    for px in (45, 105):
        d.line([sx + px, sy + 32, sx + px, sy + 88], fill="black", width=3)
        d.line([sx + px - 14, sy + 36, sx + px + 14, sy + 36], fill="black",
               width=2)
        d.line([sx + px - 10, sy + 46, sx + px + 10, sy + 46], fill="black",
               width=2)
    for (x0, y0, x1, y1) in [(31, 36, 91, 36), (35, 46, 95, 46),
                             (119, 36, 210, 36)]:
        d.arc([sx + x0, sy + y0, sx + x1, sy + y1 + 14], 0, 180, fill="black",
              width=1)
    # dark buildings with lit windows
    for (bx, bw, bh) in [(150, 45, 30), (200, 30, 22), (235, 40, 26)]:
        d.rectangle([sx + bx, sy + h - 12 - bh, sx + bx + bw, sy + h - 12],
                    fill=(15, 15, 20))
    for (wx, wy) in [(160, 62), (175, 62), (160, 74), (210, 68), (245, 64),
                     (260, 72)]:
        d.rectangle([sx + wx, sy + wy, sx + wx + 6, sy + wy + 7],
                    fill=(250, 210, 90))
    d.rectangle([sx, sy + h - 12, sx + w, sy + h], fill=(12, 12, 16))
    d.text((sx + 10, sy + h - 11), "KYIV, UKRAINE", font=sans_b(11),
           fill="white", anchor="lt")


def scene_forthood(d, sx, sy, w, h):
    # dusk gradient: purple top -> orange bottom
    top, bot = (107, 74, 122), (232, 149, 90)
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[j] + (bot[j] - top[j]) * t) for j in range(3))
        d.line([sx, sy + i, sx + w, sy + i], fill=c)
    # flag on pole, left of the clock
    d.line([sx + 30, sy + 12, sx + 30, sy + 78], fill=(60, 45, 30), width=3)
    for i in range(7):
        col = (178, 34, 34) if i % 2 == 0 else (240, 240, 240)
        d.rectangle([sx + 34, sy + 14 + i * 4, sx + 105, sy + 18 + i * 4],
                    fill=col)
    d.rectangle([sx + 34, sy + 14, sx + 62, sy + 30], fill=(30, 50, 110))
    for (x, y) in [(38, 17), (46, 17), (54, 17), (42, 22), (50, 22),
                   (58, 22), (38, 27), (46, 27), (54, 27)]:
        d.ellipse([sx + x - 1, sy + y - 1, sx + x + 1, sy + y + 1],
                  fill="white")
    # clock, hands 1:17, clear of the tag chip
    cx, cy = sx + 124, sy + 30
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill="white",
              outline=(40, 40, 40), width=2)
    d.line([cx, cy, cx + 7, cy - 7], fill="black", width=2)
    d.line([cx, cy, cx - 2, cy + 9], fill="black", width=2)
    # low block building with plaque + lit windows
    d.rectangle([sx + 150, sy + 58, sx + 300, sy + 88], fill=(120, 100, 70))
    d.rectangle([sx + 150, sy + 58, sx + 300, sy + 64], fill=(90, 75, 55))
    for wx in (165, 190, 215, 240, 265):
        d.rectangle([sx + wx, sy + 68, sx + wx + 12, sy + 78],
                    fill=(250, 210, 90))
    d.rectangle([sx + 205, sy + 52, sx + 255, sy + 60], fill=(40, 40, 45))
    d.text((sx + 230, sy + 56), "FORT HOOD", font=sans_b(8), fill="white",
           anchor="mm")
    # fence line
    d.line([sx, sy + 88, sx + w, sy + 88], fill=(70, 60, 50), width=2)
    # two floodlight poles, NARROW gold cones (read as light, not pyramids)
    for px in (170, 285):
        d.line([sx + px, sy + 42, sx + px, sy + 88], fill=(50, 45, 40),
               width=3)
        d.polygon([(sx + px - 3, sy + 42), (sx + px + 3, sy + 42),
                   (sx + px + 8, sy + 88), (sx + px - 8, sy + 88)],
                  fill=(200, 160, 60))
    # two trees, grey ground
    for tx in (140, 312):
        d.ellipse([sx + tx - 9, sy + 62, sx + tx + 9, sy + 84],
                  fill=(40, 110, 50))
    d.rectangle([sx, sy + 88, sx + w, sy + h], fill=(120, 120, 118))
    d.rectangle([sx + 10, sy + h - 16, sx + 95, sy + h - 2],
                fill=(240, 235, 220))
    d.text((sx + 12, sy + h - 15), "1:17 P.M. CT", font=sans_b(11),
           fill=NAVY, anchor="lt")


def scene_reko(d, sx, sy, w, h):
    top, bot = (200, 110, 70), (120, 70, 110)
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[j] + (bot[j] - top[j]) * t) for j in range(3))
        d.line([sx, sy + i, sx + w, sy + i], fill=c)
    d.ellipse([sx + 52, sy + 14, sx + 72, sy + 34], fill=(250, 220, 140))
    # mountain ridges with white peaks
    d.polygon([(sx, sy + 55), (sx + 60, sy + 30), (sx + 120, sy + 55),
               (sx + 180, sy + 32), (sx + 240, sy + 55), (sx + 326, sy + 45),
               (sx + 326, sy + h), (sx, sy + h)], fill=(110, 70, 45))
    d.polygon([(sx + 52, sy + 34), (sx + 60, sy + 30), (sx + 68, sy + 34)],
              fill="white")
    d.polygon([(sx + 172, sy + 36), (sx + 180, sy + 32), (sx + 188, sy + 36)],
              fill="white")
    # tripod headframe with cross-bracing
    ax, ay = sx + 110, sy + 16
    d.line([ax, ay, sx + 85, sy + 82], fill=(50, 35, 20), width=3)
    d.line([ax, ay, sx + 135, sy + 82], fill=(50, 35, 20), width=3)
    d.line([ax, ay, sx + 110, sy + 82], fill=(50, 35, 20), width=2)
    d.line([sx + 97, sy + 50, sx + 123, sy + 50], fill=(50, 35, 20), width=2)
    d.line([sx + 91, sy + 66, sx + 129, sy + 66], fill=(50, 35, 20), width=2)
    # two camp huts with roofs
    for hx in (165, 205):
        d.rectangle([sx + hx, sy + 66, sx + hx + 32, sy + 86],
                    fill=(150, 110, 70))
        d.polygon([(sx + hx - 3, sy + 66), (sx + hx + 16, sy + 54),
                   (sx + hx + 35, sy + 66)], fill=(90, 60, 40))
    # two orange trucks, right of the caption band
    for tx in (252, 288):
        d.rectangle([sx + tx, sy + 70, sx + tx + 26, sy + 84],
                    fill=(220, 110, 30))
        d.rectangle([sx + tx + 18, sy + 62, sx + tx + 26, sy + 70],
                    fill=(220, 110, 30))
        for wx in (tx + 5, tx + 19):
            d.ellipse([sx + wx - 4, sy + 82, sx + wx + 4, sy + 90],
                      fill=(20, 20, 20))
    for (x, y, r) in [(248, 88, 4), (284, 89, 4), (318, 88, 3)]:
        d.ellipse([sx + x - r, sy + y - r, sx + x + r, sy + y + r],
                  fill=(210, 190, 160))
    # one narrow floodlight cone, left, ending behind the caption band
    d.line([sx + 30, sy + 40, sx + 30, sy + 86], fill=(50, 45, 40), width=2)
    d.polygon([(sx + 27, sy + 40), (sx + 33, sy + 40), (sx + 38, sy + 86),
               (sx + 22, sy + 86)], fill=(200, 160, 60))
    d.rectangle([sx, sy + h - 10, sx + w, sy + h], fill=(40, 30, 25))
    d.rectangle([sx + 30, sy + h - 16, sx + 175, sy + h - 2],
                fill=(0, 0, 0))
    d.text((sx + 34, sy + h - 15), "REKO DIQ, BALOCHISTAN",
           font=sans_b(11), fill=GOLD, anchor="lt")


def scene_gambia(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(242, 232, 201))
    # top red/navy/green stripe
    for i, col in enumerate([(200, 30, 30), NAVY, (30, 140, 60)]):
        d.rectangle([sx, sy + i * 4, sx + w, sy + i * 4 + 4], fill=col)
    # ballot box at the LEFT, clear of the voters; VOTE fully visible
    d.rectangle([sx + 8, sy + 20, sx + 50, sy + 44], fill="white",
                outline=(60, 60, 60))
    for i, col in enumerate([(200, 30, 30), NAVY, (30, 140, 60)]):
        d.rectangle([sx + 8, sy + 20 + i * 4, sx + 50, sy + 24 + i * 4],
                    fill=col)
    d.text((sx + 29, sy + 34), "VOTE", font=sans_b(9), fill=NAVY,
           anchor="mm")
    # seven voters in a row right of the box, clear of the caption
    cols = [(200, 30, 30), (30, 80, 180), (30, 140, 60), (230, 180, 30),
            (123, 45, 139), (230, 120, 30), (0, 150, 150)]
    for i, col in enumerate(cols):
        vx = sx + 62 + i * 18
        d.ellipse([vx - 4, sy + 28, vx + 4, sy + 36], fill=(60, 40, 30))
        d.rectangle([vx - 5, sy + 36, vx + 5, sy + 46], fill=col)
    # yellow sun, clear of the tag chip and the box
    d.ellipse([sx + 56, sy + 14, sx + 66, sy + 24], fill=(250, 200, 60))
    d.rectangle([sx, sy + h - 10, sx + w, sy + h], fill=(217, 200, 154))
    d.text((sx + 8, sy + h - 10), "1,146,474 VOTERS", font=sans_b(10),
           fill=NAVY, anchor="lt")


def scene_sudan(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(10, 26, 58))
    for (x, y) in [(15, 10), (45, 7), (80, 12), (120, 8), (150, 13),
                   (180, 9), (30, 20), (100, 18), (165, 20)]:
        d.ellipse([sx + x - 1, sy + y - 1, sx + x + 1, sy + y + 1],
                  fill="white")
    # explosion glow on the horizon, right, with smoke
    d.ellipse([sx + 148, sy + 28, sx + 190, sy + 48], fill=(230, 110, 30))
    d.ellipse([sx + 158, sy + 33, sx + 180, sy + 46], fill=(250, 190, 60))
    for (x, y, r) in [(162, 26, 8), (172, 19, 9), (180, 25, 6)]:
        d.ellipse([sx + x - r, sy + y - r, sx + x + r, sy + y + r],
                  fill=(90, 90, 95))
    # pale dirt road across the lower scene
    d.polygon([(sx, sy + 44), (sx + w, sy + 50), (sx + w, sy + h),
               (sx, sy + h)], fill=(201, 177, 138))
    # dark truck on the road, dust cloud behind it
    for (x, y, r) in [(52, 40, 5), (60, 36, 6), (68, 41, 4)]:
        d.ellipse([sx + x - r, sy + y - r, sx + x + r, sy + y + r],
                  fill=(200, 190, 175))
    d.rectangle([sx + 72, sy + 30, sx + 112, sy + 44], fill=(25, 25, 30))
    d.rectangle([sx + 100, sy + 24, sx + 112, sy + 30], fill=(25, 25, 30))
    for wx in (80, 104):
        d.ellipse([sx + wx - 4, sy + 42, sx + wx + 4, sy + 50],
                  fill=(15, 15, 18))
    # scrub bushes
    for bx in (18, 140):
        d.polygon([(sx + bx, sy + 52), (sx + bx + 5, sy + 44),
                   (sx + bx + 10, sy + 52)], fill=(30, 70, 40))
    caption_band(d, sx, sy, w, h, "AL-DABAB, W. KORDOFAN")


def scene_saudi(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(10, 26, 58))
    for (x, y) in [(15, 10), (40, 14), (70, 8), (130, 10), (160, 14),
                   (185, 8), (25, 24), (150, 24)]:
        d.ellipse([sx + x - 1, sy + y - 1, sx + x + 1, sy + y + 1],
                  fill="white")
    # missile arc (thick, bright) broken by a SMALL orange starburst
    pts = []
    for i in range(21):
        t = i / 20
        x = sx + 20 + t * 80
        y = sy + 52 - 38 * math.sin(t * math.pi * 0.85)
        pts.append((x, y))
    d.line(pts, fill=(235, 235, 240), width=3)
    bx, by = sx + 100, sy + 16
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        d.line([bx, by, bx + 8 * math.cos(a), by + 8 * math.sin(a)],
               fill=(250, 160, 40), width=2)
    d.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=(250, 210, 90))
    # low city skyline, one tall tower with lit windows
    for (bx0, bw, bh) in [(10, 30, 16), (45, 24, 12), (75, 34, 18),
                           (115, 22, 14), (140, 26, 20), (170, 20, 12)]:
        d.rectangle([sx + bx0, sy + h - 12 - bh, sx + bx0 + bw, sy + h - 12],
                    fill=(15, 15, 22))
    d.rectangle([sx + 128, sy + 18, sx + 140, sy + h - 12],
                fill=(15, 15, 22))
    for (wx, wy) in [(131, 24), (131, 34), (136, 24), (136, 34), (50, 40),
                     (82, 38), (150, 42)]:
        d.rectangle([sx + wx, sy + wy, sx + wx + 3, sy + wy + 4],
                    fill=(250, 210, 90))
    # pale radar arc sweeping from the right
    d.arc([sx + 150, sy + 8, sx + 210, sy + 58], 90, 200,
          fill=(200, 210, 220), width=2)
    d.rectangle([sx, sy + h - 12, sx + w, sy + h], fill=(12, 12, 16))
    caption_band(d, sx, sy, w, h, "RIYADH REGION")


def scene_iran(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + 18], fill=(200, 90, 50))
    d.rectangle([sx, sy + 18, sx + w, sy + h], fill=(20, 66, 79))
    for i in range(5):
        wy = sy + 24 + i * 7
        d.arc([sx + 8, wy - 3, sx + 60, wy + 3], 200, 340,
              fill=(120, 170, 180), width=1)
        d.arc([sx + 120, wy - 3, sx + 186, wy + 3], 200, 340,
              fill=(120, 170, 180), width=1)
    # five tankers with fire plumes and smoke
    for i in range(5):
        tx = sx + 10 + i * 38
        d.rectangle([tx, sy + 32, tx + 30, sy + 42], fill=(15, 15, 20))
        d.rectangle([tx + 20, sy + 26, tx + 25, sy + 32], fill=(15, 15, 20))
        d.polygon([(tx + 8, sy + 32), (tx + 13, sy + 20), (tx + 18, sy + 32)],
                  fill=(240, 130, 30))
        d.ellipse([tx + 10, sy + 12, tx + 18, sy + 20], fill=(120, 120, 125))
    caption_band(d, sx, sy, w, h, "STRAIT OF HORMUZ")


def scene_gaza(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(138, 148, 160))
    for i in range(10):
        x = sx + 12 + i * 18
        d.line([x, sy + 4, x - 6, sy + 22], fill=(220, 225, 230), width=1)
    # two tents in blue flood water
    for tx in (28, 108):
        d.polygon([(sx + tx, sy + 44), (sx + tx + 26, sy + 18),
                   (sx + tx + 52, sy + 44)], fill=(230, 225, 200))
        d.polygon([(sx + tx + 26, sy + 18), (sx + tx + 40, sy + 44),
                   (sx + tx + 52, sy + 44)], fill=(200, 195, 170))
    d.rectangle([sx, sy + 44, sx + w, sy + h], fill=(70, 130, 180))
    for (x, y, ln) in [(40, 50, 30), (120, 52, 34), (80, 55, 24)]:
        d.line([sx + x, sy + y, sx + x + ln, sy + y], fill=(180, 210, 235),
               width=2)


def scene_tianwen(d, sx, sy, w, h):
    # asteroid clipped to the scene rect via a temp layer (paste is
    # scene-sized, so the ellipse can never spill into the text block)
    d.rectangle([sx, sy, sx + w, sy + h], fill=(0, 0, 0))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([5, 20, w - 5, h + 45], fill=(150, 150, 155, 255))
    for (x, y, r) in [(45, 42, 6), (90, 50, 8), (140, 40, 5), (120, 54, 6),
                      (65, 54, 4)]:
        ld.ellipse([x - r, y - r, x + r, y + r], fill=(115, 115, 120, 255))
    BASE_IMG.paste(layer, (sx, sy), layer)
    for (x, y) in [(20, 8), (55, 6), (90, 10), (150, 6), (180, 12),
                   (35, 22), (170, 22)]:
        d.ellipse([sx + x - 1, sy + y - 1, sx + x + 1, sy + y + 1],
                  fill="white")
    # tiny blue Earth dot, clear of the badge and the tag chip
    d.ellipse([sx + 33, sy + 6, sx + 39, sy + 12], fill=(70, 130, 220))
    # small white probe above the asteroid, arm reaching down to the surface
    d.rectangle([sx + 112, sy + 6, sx + 126, sy + 14], fill="white")
    d.line([sx + 119, sy + 14, sx + 119, sy + 20], fill="white", width=2)
    d.line([sx + 119, sy + 20, sx + 128, sy + 24], fill="white", width=2)
    caption_band(d, sx, sy, w, h, "KAMO'OALEWA · 03:59 UTC")


def scene_machado(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(191, 217, 232))
    d.polygon([(sx, sy + 44), (sx + 60, sy + 30), (sx + 120, sy + 44),
               (sx + w, sy + 36), (sx + w, sy + h), (sx, sy + h)],
              fill=(90, 160, 80))
    # shrine with dome at the right, dome top below the tag chip
    d.rectangle([sx + 150, sy + 26, sx + 182, sy + 46], fill="white",
                outline=(120, 120, 120))
    d.pieslice([sx + 152, sy + 16, sx + 180, sy + 32], 180, 360,
               fill=(200, 60, 60))
    d.rectangle([sx + 162, sy + 36, sx + 170, sy + 46], fill=(60, 60, 70))
    # road across the scene with two cars in convoy
    d.rectangle([sx, sy + 38, sx + w, sy + 48], fill=(110, 110, 112))
    for cx, col in [(60, "white"), (95, (40, 40, 50))]:
        d.rectangle([sx + cx, sy + 34, sx + cx + 26, sy + 44], fill=col,
                    outline=(60, 60, 60))
        for wx in (cx + 6, cx + 20):
            d.ellipse([sx + wx - 3, sy + 42, sx + wx + 3, sy + 48],
                      fill=(15, 15, 18))
    # stones in the air above the cars
    for (x, y) in [(72, 26), (84, 22), (98, 27), (110, 23)]:
        d.ellipse([sx + x - 2, sy + y - 2, sx + x + 2, sy + y + 2],
                  fill=(120, 120, 125))
    # roadside crowd of small red figures below the road, right
    for i in range(6):
        cx = sx + 142 + i * 8
        d.ellipse([cx - 2, sy + 50, cx + 2, sy + 54], fill=(200, 30, 30))
        d.rectangle([cx - 2, sy + 54, cx + 2, sy + 59], fill=(200, 30, 30))
    caption_band(d, sx, sy, w, h, "GUANARE, VENEZUELA", x0off=4)


def scene_uganda(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(191, 217, 232))
    d.rectangle([sx, sy + 45, sx + w, sy + h], fill=(110, 170, 90))
    # grey road across the scene
    d.rectangle([sx, sy + 36, sx + w, sy + 52], fill=(110, 110, 112))
    d.line([sx, sy + 44, sx + w, sy + 44], fill=(240, 240, 230), width=1)
    # white school bus, left, front crumpled toward the taxi
    d.polygon([(sx + 14, sy + 28), (sx + 72, sy + 28), (sx + 78, sy + 36),
               (sx + 72, sy + 46), (sx + 14, sy + 46)], fill="white",
              outline=(60, 60, 60))
    for wx in (24, 40, 56):
        d.rectangle([sx + wx, sy + 32, sx + wx + 10, sy + 38],
                    fill=(90, 140, 200))
    d.ellipse([sx + 22, sy + 44, sx + 30, sy + 52], fill=(15, 15, 18))
    d.ellipse([sx + 62, sy + 44, sx + 70, sy + 52], fill=(15, 15, 18))
    # silver taxi, right, front crumpled toward the bus
    d.polygon([(sx + 118, sy + 30), (sx + 168, sy + 30), (sx + 168, sy + 46),
               (sx + 124, sy + 46), (sx + 118, sy + 38)], fill=(190, 190, 195),
              outline=(60, 60, 60))
    d.rectangle([sx + 138, sy + 33, sx + 150, sy + 39], fill=(90, 140, 200))
    d.ellipse([sx + 130, sy + 44, sx + 138, sy + 52], fill=(15, 15, 18))
    d.ellipse([sx + 156, sy + 44, sx + 164, sy + 52], fill=(15, 15, 18))
    # skid marks + dust puffs at the impact point
    d.line([sx + 80, sy + 50, sx + 100, sy + 47], fill=(40, 40, 40), width=2)
    d.line([sx + 116, sy + 50, sx + 100, sy + 47], fill=(40, 40, 40), width=2)
    for (x, y, r) in [(92, 40, 4), (100, 36, 5), (108, 41, 4)]:
        d.ellipse([sx + x - r, sy + y - r, sx + x + r, sy + y + r],
                  fill=(200, 190, 175))
    caption_band(d, sx, sy, w, h, "NALUTUNTU, KASSANDA")


def scene_chelsea(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(46, 139, 58))
    # stadium crowd band at the top
    d.rectangle([sx, sy, sx + w, sy + 10], fill=(30, 30, 45))
    for i in range(24):
        x = sx + 6 + i * 8
        col = [(230, 60, 60), (240, 240, 240), (60, 120, 230),
               (250, 200, 60)][i % 4]
        d.ellipse([x - 2, sy + 3, x + 2, sy + 7], fill=col)
    # pitch markings: mid line + centre circle
    d.line([sx + 97, sy + 12, sx + 97, sy + h], fill="white", width=1)
    d.ellipse([sx + 82, sy + 26, sx + 112, sy + 56], outline="white", width=1)
    # white goal with net at the right
    d.rectangle([sx + 152, sy + 16, sx + 186, sy + 42], outline="white",
                width=3)
    for gx in (160, 168, 176, 184):
        d.line([sx + gx, sy + 16, sx + gx, sy + 42], fill="white", width=1)
    for gy in (24, 32):
        d.line([sx + 152, sy + gy, sx + 186, sy + gy], fill="white", width=1)
    # ball near the goal
    d.ellipse([sx + 138, sy + 42, sx + 146, sy + 50], fill="white",
              outline=(20, 20, 20))
    d.ellipse([sx + 141, sy + 45, sx + 143, sy + 47], fill=(20, 20, 20))
    # blue celebrating player, arms up, at the left
    px = sx + 42
    d.ellipse([px - 5, sy + 26, px + 5, sy + 36], fill=(220, 180, 140))
    d.rectangle([px - 6, sy + 36, px + 6, sy + 50], fill=(30, 60, 200))
    d.line([px - 5, sy + 38, px - 13, sy + 28], fill=(30, 60, 200), width=3)
    d.line([px + 5, sy + 38, px + 13, sy + 28], fill=(30, 60, 200), width=3)
    d.line([px - 3, sy + 50, px - 5, sy + 58], fill=(20, 20, 30), width=3)
    d.line([px + 3, sy + 50, px + 5, sy + 58], fill=(20, 20, 30), width=3)
    caption_band(d, sx, sy, w, h, "STAMFORD BRIDGE")


def scene_hadjar(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(10, 20, 48))
    # floodlight beams: thin slivers from the top corners, dark steel-blue
    d.polygon([(sx + 10, sy), (sx + 22, sy), (sx + 50, sy + 44),
               (sx + 38, sy + 44)], fill=(60, 70, 110))
    d.polygon([(sx + w - 10, sy), (sx + w - 22, sy), (sx + w - 50, sy + 44),
               (sx + w - 38, sy + 44)], fill=(60, 70, 110))
    # chequered flag on a pole at the right
    d.line([sx + 172, sy + 8, sx + 172, sy + 44], fill=(200, 200, 200),
           width=2)
    for r in range(3):
        for c in range(4):
            col = "white" if (r + c) % 2 == 0 else (15, 15, 15)
            d.rectangle([sx + 174 + c * 5, sy + 8 + r * 5,
                         sx + 179 + c * 5, sy + 13 + r * 5], fill=col)
    # red F1 car speeding left-to-right with motion lines
    for (x0, x1, yy) in [(12, 46, 32), (16, 40, 38), (20, 48, 26)]:
        d.line([sx + x0, sy + yy, sx + x1, sy + yy], fill="white", width=1)
    d.rectangle([sx + 52, sy + 34, sx + 132, sy + 44], fill=(200, 25, 25))
    d.polygon([(sx + 88, sy + 34), (sx + 96, sy + 26), (sx + 108, sy + 26),
               (sx + 112, sy + 34)], fill=(200, 25, 25))
    d.rectangle([sx + 52, sy + 30, sx + 58, sy + 40], fill=(160, 20, 20))
    for wx in (64, 120):
        d.ellipse([sx + wx - 6, sy + 40, sx + wx + 6, sy + 52],
                  fill=(15, 15, 18))
    # red/white kerb right of the caption band
    for i in range(4):
        col = (200, 30, 30) if i % 2 == 0 else "white"
        d.rectangle([sx + 156 + i * 9, sy + h - 5, sx + 165 + i * 9, sy + h],
                    fill=col)
    caption_band(d, sx, sy, w, h, "YAS MARINA · 1:23.956")


SCENES = {1: scene_ukraine, 2: scene_forthood, 3: scene_reko,
          4: scene_gambia, 5: scene_sudan, 6: scene_saudi, 7: scene_iran,
          8: scene_gaza, 9: scene_tianwen, 10: scene_machado,
          11: scene_uganda, 12: scene_chelsea, 13: scene_hadjar}

# ---------------------------------------------------------------- layout
BASE_IMG = None


def draw_hero(d, x, y, hero):
    w, hh = 326, 220
    d.rectangle([x, y, x + w, y + hh], fill="white", outline=BORDER)
    sx, sy, sw, sh = x, y, w, 100
    SCENES[hero["num"]](d, sx, sy, sw, sh)
    badge(d, sx, sy, hero["num"], 11)
    tag_chip(d, sx, sy, sw, hero["tag"])
    tx = x + 10
    d.text((tx, y + 106), hero["kicker"], font=sans_b(11), fill=RED,
           anchor="lt")
    hl = hero["headline"]
    chk(tw(serif_b(19), hl) <= 306, "hero headline too wide: %s" % hl)
    d.text((tx, y + 121), hl, font=serif_b(19), fill=DARK, anchor="lt")
    for i, line in enumerate(hero["deck"]):
        chk(tw(sans(13), line) <= 306, "hero deck too wide: %s" % line)
        d.text((tx, y + 145 + i * 14), line, font=sans(13), fill=DARK,
               anchor="lt")
    why_full = "WHY IT MATTERS: " + hero["why"]
    chk(sans_b(11).getlength("WHY IT MATTERS: ") +
        sans(11).getlength(hero["why"]) <= 306, "WHY too wide: %s" % why_full)
    d.text((tx, y + 189), "WHY IT MATTERS: ", font=sans_b(11), fill=RED,
           anchor="lt")
    d.text((tx + sans_b(11).getlength("WHY IT MATTERS: "), y + 189),
           hero["why"], font=sans(11), fill=DARK, anchor="lt")
    d.text((tx, y + 205), hero["source"], font=sans(10), fill=DARK,
           anchor="lt")
    pill(d, x + 316, y + 203, hero["pill"], PILL[hero["pill"]])


def draw_mid(d, x, y, mid):
    w, hh = 194, 136
    d.rectangle([x, y, x + w, y + hh], fill="white", outline=BORDER)
    sx, sy, sw, sh = x, y, w, 60
    SCENES[mid["num"]](d, sx, sy, sw, sh)
    badge(d, sx, sy, mid["num"], 10)
    tag_chip(d, sx, sy, sw, mid["tag"])
    ty = y + 60  # text block top
    d.text((x + 8, ty + 2), mid["kicker"], font=sans_b(10), fill=RED,
           anchor="lt")
    lines = wrap(mid["headline"], serif_b(14), 178)
    chk(len(lines) <= 2, "mid headline >2 lines: %s" % mid["headline"])
    for i, line in enumerate(lines):
        d.text((x + 8, ty + 12 + i * 14), line, font=serif_b(14), fill=DARK,
               anchor="lt")
    dlines = []
    for part in mid["deck"]:
        dlines.extend(wrap(part, sans(11), 178))
    chk(len(dlines) <= 2, "mid deck >2 lines: %s" % mid["deck"])
    for i, line in enumerate(dlines):
        chk(tw(sans(11), line) <= 178, "mid deck line too wide: %s" % line)
        d.text((x + 8, ty + 41 + i * 11), line, font=sans(11), fill=DARK,
               anchor="lt")
    d.text((x + 8, ty + 66), mid["source"], font=sans(9), fill=DARK,
           anchor="lt")
    pill(d, x + 186, ty + 64, mid["pill"], PILL[mid["pill"]], fsize=8, h=12)


def proj(lon, lat):
    return (12 + (lon + 170) / 360 * 628, 656 + (78 - lat) / 136 * 144)


def draw_map(d):
    d.text((12, 638), "WHERE IT HAPPENED — PINS ARE STORY NUMBERS · RED = LEAD",
           font=sans_b(13), fill=RED, anchor="lt")
    d.rectangle([12, 656, 640, 800], fill=SEA, outline=BORDER)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_OUT)
    for (n, px, py) in PINS:
        chk(12 + 7 <= px <= 640 - 7 and 656 + 7 <= py <= 800 - 7,
            "pin %d outside map rect" % n)
    for i, (n1, x1, y1) in enumerate(PINS):
        for (n2, x2, y2) in PINS[i + 1:]:
            chk(math.dist((x1, y1), (x2, y2)) >= 15,
                "pins %d/%d too close" % (n1, n2))
    for (n, px, py) in PINS:
        col = RED if n <= 3 else (29, 78, 158)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=col)
        d.text((px, py), str(n), font=sans_b(8), fill="white", anchor="mm")
    for ci, col in enumerate(MAP_KEY):
        for ri, entry in enumerate(col):
            num, _, place = entry.partition(" ")
            kx = 652 + ci * 120
            ky = 664 + ri * 16
            d.text((kx, ky), num, font=sans_b(10), fill=RED, anchor="lt")
            d.text((kx + 20, ky), place, font=sans(10), fill=DARK,
                   anchor="lt")
    d.text((652, 762), "* asteroid, off Earth", font=sans(10), fill=MUTED,
           anchor="lt")


def draw_briefs(d):
    d.text((10, 808), "ALSO TODAY — 27 MORE STORIES", font=sans_b(13),
           fill=RED, anchor="lt")
    d.line([10, 822, 1014, 822], fill=BORDER, width=1)
    for idx, (n, tag, rest, src) in enumerate(BRIEFS):
        col = idx // 9
        row = idx % 9
        x = 10 + col * 338
        y = 828 + row * 15
        tagw = tw(sans_b(10), "[%s]" % src)
        prefix = "%d. %s " % (n, tag)
        chk(tw(sans_b(12), prefix) + tw(sans(12), rest) <= 326 - tagw - 10,
            "brief too wide: %d %s" % (n, tag))
        d.text((x, y), prefix, font=sans_b(12), fill=RED, anchor="lt")
        d.text((x + tw(sans_b(12), prefix), y), rest, font=sans(12),
               fill=DARK, anchor="lt")
        d.text((x + 326, y), "[%s]" % src, font=sans_b(10), fill=MUTED,
               anchor="rt")


def build():
    global BASE_IMG
    img = Image.new("RGB", (W, H), PAPER)
    BASE_IMG = img
    d = ImageDraw.Draw(img)
    # masthead 0-74 + gold rule 74-77
    d.rectangle([0, 0, W, 74], fill=NAVY)
    d.text((10, 8), "THE WORLD TODAY", font=sans_b(15), fill=GOLD,
           anchor="lt")
    d.text((1014, 8), "40 STORIES • 10 REGIONS", font=sans_b(14),
           fill="white", anchor="rt")
    d.text((512, 19), "SATURDAY 5 DECEMBER 2026", font=serif_b(40),
           fill="white", anchor="mt")
    d.text((512, 61),
           "Russian strikes kill 12 in Ukraine • Fort Hood gunman executed • "
           "Reko siege ends • Gambia votes",
           font=sans(13), fill=GOLD, anchor="mt")
    d.rectangle([0, 74, W, 77], fill=GOLD)
    # numbers strip 77-108 (own row)
    for i, (label, value, ref) in enumerate(NUMBERS):
        cx = [10, 180, 350, 520, 690, 860][i]
        d.text((cx, 78), label, font=sans_b(11), fill=RED, anchor="lt")
        vw = tw(serif_b(18), value)
        chk(vw + tw(sans_b(8), ref) + 2 <= 165, "numbers value too wide")
        d.text((cx, 90), value, font=serif_b(18), fill=DARK, anchor="lt")
        d.text((cx + vw + 2, 90), ref, font=sans_b(8), fill=RED, anchor="lt")
    # timeline 108-130 navy (own row, separate from numbers strip)
    d.rectangle([0, 108, W, 130], fill=NAVY)
    d.text((10, 109), "THE DAY IN UTC", font=sans_b(12), fill=GOLD,
           anchor="lt")
    for i, (t, label) in enumerate(TIMELINE):
        bx = 140 + i * 150
        d.text((bx, 109), t, font=sans_b(12), fill=GOLD, anchor="lt")
        chk(tw(sans(10), label) <= 145, "timeline label too wide: %s" % label)
        d.text((bx, 120), label, font=sans(10), fill="white", anchor="lt")
    # heroes 130-350
    for i, hero in enumerate(HEROES):
        draw_hero(d, 10 + i * 338, 130, hero)
    # mids rows 1+2
    for i, mid in enumerate(MIDS[:5]):
        draw_mid(d, 12 + i * 202, 354, mid)
    for i, mid in enumerate(MIDS[5:]):
        draw_mid(d, 12 + i * 202, 494, mid)
    # map 634-800
    draw_map(d)
    # briefs 804-958
    draw_briefs(d)
    # footer 958-1024 navy
    d.rectangle([0, 958, W, H], fill=NAVY)
    d.text((512, 964), "DATE CHECK — WHAT WAS LEFT OUT, AND WHY",
           font=sans_b(13), fill=GOLD, anchor="mt")
    l1 = ("Not 5 Dec: Fujian fire 4 Dec · US F-16 crash 4 Dec · "
          "Nigeria Plateau 3–4 Dec · Sydney heat peak 4 Dec · "
          "Greek cyberattack 4 Dec · Mauritania boat 1 Dec.")
    l2 = ("A RECORD, NOT A FORECAST: compiled 6 Dec 2026 from reports "
          "filed after 5 Dec ended in every time zone.")
    l3 = ("Scenes are drawn illustrations, not photos. CONFIRMED 2+ "
          "outlets · OFFICIAL govt/agency · REPORTED single source · "
          "CLAIM unverified.")
    for y, line, font, fill in [(979, l1, sans(12), "white"),
                             (992, l2, sans(12), "white"),
                             (1005, l3, sans(10), (170, 170, 160))]:
        chk(tw(font, line) <= 1004, "footer line too wide")
        d.text((512, y), line, font=font, fill=fill, anchor="mt")
    # structural asserts
    pictured = {h["num"] for h in HEROES} | {m["num"] for m in MIDS}
    briefed = {n for n, _, _, _ in BRIEFS}
    chk(pictured & briefed == set(), "pictured ∩ briefs not empty")
    chk(pictured | briefed == set(range(1, 41)),
        "story numbers 1-40 not each exactly once")
    return img


def main():
    img = build()
    out = Path(__file__).resolve().parent / "entry.png"
    img.save(out)
    print("wrote %s (%d bytes)" % (out, out.stat().st_size))


if __name__ == "__main__":
    main()
