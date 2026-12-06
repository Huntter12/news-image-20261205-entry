#!/usr/bin/env python3
"""Build entry.png for make.fun news-image-20261205, version 13.

Blind rewrite from the v13 prose spec (transcribed from the v12 render
plus stories.md). H13: 32 stories (6 leads + 26 briefs), 12 drawn
scenes, brief type enlarged to 13px. No new facts; only whole-brief
removal, renumbering and type size changed versus v12.

Deterministic: the same code always writes byte-identical PNG bytes.
Run: python3 build.py  ->  entry.png (1024x1024) in this directory.
"""
import hashlib
import os
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = "#FAF7EE"
NAVY = "#0D2042"
RED = "#C81E1E"
GOLD = "#F6CF76"
BORDER = "#968C78"
DARK = "#1A1A1A"
MUTED = "#B9C0CC"
SKY = "#BFE3F0"
TAN = "#E8D9B0"
GROUND = "#C9B18A"
FONT_DIR = "/usr/share/fonts/truetype/liberation"

CARD_X = (10, 348, 686)
CARD_W = 326


def serif(size, bold=True):
    name = "LiberationSerif-Bold.ttf" if bold else "LiberationSerif-Regular.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def sans(size, bold=False):
    name = "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def text_w(font, text):
    return font.getlength(text)


def wrap(text, font, limit):
    """Greedy word wrap; returns a list of lines, each within limit."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(font, trial) <= limit:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- data
@dataclass
class LeadCard:
    number: int
    kicker: str
    headline: str
    deck: str
    scene: str
    headline_size: int = 19


@dataclass
class MiniScene:
    number: int
    tag: str
    caption: str
    scene: str


@dataclass
class Brief:
    number: int
    tag: str
    text: str


@dataclass
class Stat:
    label: str
    value: str


@dataclass
class Beat:
    time: str
    label: str


@dataclass
class Pin:
    number: int
    name: str
    x: int
    y: int


LEADS = [
    LeadCard(1, "THE GAMBIA \u2022 ELECTION", "Gambia votes on a third term",
             "Over 1.1m voters pick among seven candidates; polls run "
             "08:00\u201317:00, marbles in drums.", "gambia", 19),
    LeadCard(2, "PAKISTAN \u2022 SECURITY", "Hostages seized at Reko Diq mine",
             "Militants storm Barrick's copper-gold camp in Balochistan; "
             "foreigners among the hostages. Rescue operation under way.",
             "rekodiq", 19),
    LeadCard(3, "UNITED STATES \u2022 JUSTICE",
             "Firing squad execution set for today",
             "Supreme Court clears the way for Nidal Hasan's execution at "
             "Fort Hood \u2014 the military's first in 65 years.",
             "forthood", 19),
    LeadCard(4, "RUSSIA \u2022 BLAST", "Five killed at Sarov arms centre",
             "Gunpowder charge detonates at the secretive nuclear-weapons "
             "research city. Officials say no radiation risk.", "sarov", 18),
    LeadCard(5, "INDIA \u2022 AVIATION", "SpiceJet grounds scheduled flights",
             "Halts scheduled flights 5\u201310 Dec; charters fly on, "
             "restart due 11 Dec.", "spicejet", 18),
    LeadCard(6, "QATAR \u2022 DIPLOMACY", "Doha Forum opens its 24th edition",
             "Guterres and Steinmeier join 6,750 delegates from 126 "
             "nations.", "doha", 18),
]

MINIS = [
    MiniScene(12, "CHESS", "Sindarov leads 5.5\u20133.5", "chess"),
    MiniScene(14, "RBI", "Rate up 50bp to 6%", "rbi"),
    MiniScene(17, "P-256", "Browsers drop the standard", "p256"),
    MiniScene(19, "GAZA", "Rain floods the camps", "gaza"),
    MiniScene(30, "CHEETAH", "Four cubs born at Kuno", "cheetah"),
    MiniScene(31, "TUNISIA", "23 migrants die off coast", "tunisia"),
]

BRIEFS = [
    Brief(7, "SYDNEY", "Fire bans hold; cooler air arrives today."),
    Brief(8, "BOLIVIA", "Diesel strike enters day six."),
    Brief(9, "VENEZUELA", "Gonz\u00e1lez joins Machado at Coromoto."),
    Brief(10, "MELONI", "Opens Atreju festival in Rome."),
    Brief(11, "UEFA", "Eight second legs decide Brazil 2027."),
    Brief(12, "CHESS", "Rest day; Sindarov leads Gukesh 5.5\u20133.5."),
    Brief(13, "UKRAINE POWER", "All-day cuts in most regions."),
    Brief(14, "RBI", "Repo rate up 50bp to 6%."),
    Brief(15, "US JOBS", "Jobs lost in Nov; jobless 4%."),
    Brief(16, "NVIDIA", "Huang testimony out; hearing 10 Dec."),
    Brief(17, "P-256", "Browsers drop the standard."),
    Brief(18, "GERMANY", "Summons envoy over embassy hit."),
    Brief(19, "GAZA", "Winter rain floods the camps."),
    Brief(20, "LEBANON", "Grenade wounds 3 soldiers."),
    Brief(21, "VANCE", "Iran outreach with Gulf states."),
    Brief(22, "G20", "Trump: Putin to skip Florida."),
    Brief(23, "SYRIA", "Won't pay Assad-era debts."),
    Brief(24, "BOLTON", "Ex-adviser jailed 6 months."),
    Brief(25, "MADAGASCAR", "Warrant for ex-president."),
    Brief(26, "INDIA POLITICS", "Quota, delimitation bills pass."),
    Brief(27, "HORN AID", "UN seeks $2.8bn for hunger."),
    Brief(28, "BANGLADESH AID", "ADB gives $350m for schools."),
    Brief(29, "EL NI\u00d1O", "WMO: may run into 2027."),
    Brief(30, "CHEETAH", "Four cubs born at Kuno."),
    Brief(31, "TUNISIA", "23 migrants die off coast."),
    Brief(32, "BITCOIN", "Below $50,000; worst week since 2022."),
]

STATS = [
    Stat("GAMBIA VOTERS", "1,146,474"),
    Stat("SPICEJET HALT", "6 days"),
    Stat("SYDNEY HEAT", "40\u00b0C"),
    Stat("ZNPP BLACKOUT", "28th"),
    Stat("FORT HOOD", "65 yrs"),
    Stat("DOHA FORUM", "24th"),
]

BEATS = [
    Beat("00:37", "Grenade wounds soldiers"),
    Beat("08:00", "Gambia polls open"),
    Beat("MIDDAY", "Doha Forum opens"),
    Beat("17:00", "Gambia polls close"),
    Beat("17:30", "England v Ukraine"),
    Beat("19:00", "Fort Hood execution due"),
]

PINS = [
    Pin(1, "Gambia", 296, 708), Pin(2, "Reko Diq", 424, 700),
    Pin(3, "Fort Hood", 140, 701), Pin(4, "Sarov", 392, 686),
    Pin(5, "New Delhi", 452, 700), Pin(6, "Doha", 404, 706),
    Pin(7, "Sydney", 581, 735), Pin(8, "La Paz", 206, 736),
    Pin(9, "Guanare", 186, 720), Pin(10, "Rome", 340, 686),
    Pin(11, "Wembley", 296, 684), Pin(12, "Geneva", 314, 696),
    Pin(13, "Gaza", 372, 694), Pin(14, "Tunisia", 328, 708),
]

FOOTER_L1 = ("Seized-oil-tanker ruling: left out \u2014 could not verify in "
             "time. Kyiv embassy strike (2 Dec) counts only via its 4 Dec "
             "follow-up. Sydney's 40\u00b0C peak was 4 Dec; relief arrives "
             "5 Dec.")
FOOTER_L2 = ("Fort Hood execution is SCHEDULED for 1 p.m. CT \u2014 not yet "
             "carried out.")
FOOTER_L3 = ("Scenes are drawn illustrations, not photos. Sources: Reuters, "
             "WSJ, BBC, CNN, AP, The Hindu, IEC, FIDE, UEFA, Doha Forum")


# ------------------------------------------------------- scene painters
def badge(d, cx, cy, r, number, size):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline="white",
              width=1)
    d.text((cx, cy), str(number), font=sans(size, bold=True), fill="white",
           anchor="mm")


def person(d, cx, ground_y, color, scale=1.0):
    """Simple standing voter: round head, trapezoid body."""
    head_r = int(6 * scale)
    d.ellipse([cx - head_r, ground_y - int(34 * scale),
               cx + head_r, ground_y - int(22 * scale)], fill=color)
    d.polygon([(cx - int(9 * scale), ground_y),
               (cx + int(9 * scale), ground_y),
               (cx + int(6 * scale), ground_y - int(22 * scale)),
               (cx - int(6 * scale), ground_y - int(22 * scale))],
              fill=color)


def paint_gambia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    for i, col in enumerate((RED, NAVY, "#1E7A34")):
        d.rectangle([x, y + i * 6, x + w, y + i * 6 + 6], fill=col)
    d.ellipse([x + w - 46, y + 24, x + w - 18, y + 52], fill="#F2D13D")
    d.rectangle([x, y + h - 18, x + w, y + h], fill=GROUND)
    bx, by, bw, bh = x + 36, y + 52, 96, 46
    d.rectangle([bx, by, bx + bw, by + bh], fill="white", outline=NAVY,
                width=2)
    for i, col in enumerate((RED, NAVY, "#1E7A34")):
        d.rectangle([bx + 6, by + 6 + i * 7, bx + bw - 6, by + 6 + i * 7 + 5],
                    fill=col)
    d.text((bx + bw // 2, by + bh - 12), "VOTE", font=sans(12, bold=True),
           fill=NAVY, anchor="ma")
    gy = y + h - 18
    person(d, x + 175, gy, RED)
    person(d, x + 205, gy, "#2B5EA7")
    person(d, x + 235, gy, "#1E7A34")
    d.text((x + 10, y + h - 17), "1,146,474 VOTERS",
           font=sans(13, bold=True), fill=NAVY)


def paint_rekodiq(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=TAN)
    d.ellipse([x + w - 60, y + 12, x + w - 24, y + 48], fill="#F2D13D")
    d.text((x + 10, y + 8), "REKO DIQ, BALOCHISTAN",
           font=sans(13, bold=True), fill="#6B3A1F")
    d.rectangle([x, y + h - 20, x + w, y + h], fill="#5A4632")
    apex = (x + 92, y + 30)
    d.line([apex, (x + 58, y + h - 20)], fill="#4A3220", width=3)
    d.line([apex, (x + 126, y + h - 20)], fill="#4A3220", width=3)
    d.line([(x + 70, y + 62), (x + 114, y + 62)], fill="#4A3220", width=3)
    d.polygon([(x + 150, y + h - 20), (x + 225, y + 34), (x + 300, y + h - 20)],
              fill="#8B5A2B")
    d.polygon([(x + 212, y + 44), (x + 225, y + 34), (x + 238, y + 44)],
              fill="white")
    tx, ty = x + 236, y + h - 38
    d.rectangle([tx, ty, tx + 62, ty + 18], fill="#E8641B")
    d.rectangle([tx + 62, ty + 4, tx + 78, ty + 18], fill="#E8641B")
    for wx in (tx + 12, tx + 44, tx + 68):
        d.ellipse([wx, ty + 14, wx + 10, ty + 24], fill=DARK)


def paint_forthood(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.ellipse([x + 130, y + 10, x + 180, y + 26], fill="white")
    d.ellipse([x + 155, y + 4, x + 200, y + 22], fill="white")
    d.rectangle([x, y + h - 16, x + w, y + h], fill="#C8C8C8")
    px = x + 28
    d.line([(px, y + 14), (px, y + 72)], fill="#6B6B6B", width=3)
    fx, fy = px + 2, y + 14
    for i in range(7):
        col = RED if i % 2 == 0 else "white"
        d.rectangle([fx, fy + i * 4, fx + 56, fy + i * 4 + 4], fill=col)
    d.rectangle([fx, fy, fx + 24, fy + 16], fill="#2B3A67")
    gx, gy = x + 205, y + 58
    d.rectangle([gx, gy, gx + 84, gy + 44], fill="#B9B9B9", outline="#6B6B6B")
    d.polygon([(gx - 6, gy), (gx + 42, gy - 16), (gx + 90, gy)],
              fill="#A33B2E")
    d.rectangle([gx + 32, gy + 22, gx + 52, gy + 44], fill="#6B5A44")
    d.text((gx + 42, gy + 46), "FORT HOOD", font=sans(10, bold=True),
           fill="#4A3220", anchor="ma")
    cx, cy, r = x + 292, y + 30, 16
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill="white",
              outline=DARK, width=2)
    import math
    for ang, ln in ((30, 9), (102, 13)):
        rad = math.radians(ang - 90)
        d.line([(cx, cy), (cx + ln * math.cos(rad), cy + ln * math.sin(rad))],
               fill=DARK, width=2)
    d.text((x + 10, y + h - 26), "1 P.M. CT", font=sans(14, bold=True),
           fill=NAVY)


def paint_sarov(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    d.text((x + 42, y + 8), "SAROV, RUSSIA", font=sans(13, bold=True),
           fill="white")
    for cx, cy, r in ((x + 60, y + 36, 12), (x + 110, y + 32, 15),
                      (x + 160, y + 38, 11), (x + 230, y + 32, 13)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill="#9AA0A6")
    fx = x + w // 2
    d.polygon([(fx - 34, y + h - 32), (fx, y + 26), (fx + 34, y + h - 32)],
              fill="#F07A1A")
    d.polygon([(fx - 18, y + h - 32), (fx, y + 44), (fx + 18, y + h - 32)],
              fill="#F6CF76")
    d.rectangle([x + 16, y + h - 32, x + w - 16, y + h - 6], fill="#8A8F94")
    for i in range(8):
        d.rectangle([x + 28 + i * 34, y + h - 26, x + 40 + i * 34,
                     y + h - 14], fill="#F6CF76")


def paint_spicejet(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.ellipse([x + w - 52, y + 10, x + w - 24, y + 38], fill="#F2D13D")
    d.rectangle([x, y + h - 14, x + w, y + h], fill="#C8C8C8")
    fy = y + 34
    d.polygon([(x + 34, fy), (x + 250, fy), (x + 282, fy + 9),
               (x + 250, fy + 18), (x + 34, fy + 18)], fill="white",
              outline="#8A8F94")
    d.rectangle([x + 40, fy + 8, x + 250, fy + 12], fill=RED)
    for i in range(9):
        d.rectangle([x + 52 + i * 20, fy + 3, x + 60 + i * 20, fy + 7],
                    fill="#2B5EA7")
    d.polygon([(x + 238, fy - 2), (x + 252, fy - 22), (x + 262, fy - 2)],
              fill=RED)
    d.polygon([(x + 120, fy + 18), (x + 150, fy + 34), (x + 165, fy + 18)],
              fill="#D8D8D8", outline="#8A8F94")
    cx, cy, r = x + w - 34, y + 52, 13
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline="white",
              width=2)
    d.rectangle([cx - r + 3, cy - 3, cx + r - 3, cy + 3], fill="white")


def paint_doha(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=TAN)
    d.ellipse([x + w - 56, y + 12, x + w - 26, y + 42], fill="#F2D13D")
    d.rectangle([x, y + h - 12, x + w, y + h], fill="#8A7A5A")
    d.rectangle([x + 28, y + 26, x + 62, y + h - 12], fill="#7A5FA0")
    d.rectangle([x + 74, y + 42, x + 104, y + h - 12], fill="#8A8F94")
    d.rectangle([x + 116, y + 16, x + 144, y + h - 12], fill="#5A5A6E")
    for bx, bw in ((28, 62), (74, 104), (116, 144)):
        for row in range(4):
            yy = y + 34 + row * 12
            if yy < y + h - 20:
                d.rectangle([x + bx + 6, yy, x + bx + 14, yy + 6],
                            fill="#F6CF76")
                d.rectangle([x + bw - 14, yy, x + bw - 6, yy + 6],
                            fill="#F6CF76")
    d.rectangle([x + 180, y + 62, x + 292, y + h - 12], fill="white",
                outline="#8A8F94")
    d.pieslice([x + 216, y + 38, x + 256, y + 66], 180, 360, fill="#2B5EA7")
    d.rectangle([x + 180, y + 74, x + 292, y + 80], fill="#2B5EA7")


def paint_chess(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#2E7D32")
    bs, ox, oy = 7, x + (w - 56) // 2, y + 6
    for r in range(8):
        for c in range(8):
            col = "#F0D9B5" if (r + c) % 2 == 0 else "#B58863"
            d.rectangle([ox + c * bs, oy + r * bs,
                         ox + c * bs + bs, oy + r * bs + bs], fill=col)
    kx, ky = ox + 14, oy + 14
    d.ellipse([kx - 8, ky - 8, kx + 8, ky + 8], fill="white",
              outline=DARK, width=1)
    qx, qy = ox + 42, oy + 42
    d.ellipse([qx - 8, qy - 8, qx + 8, qy + 8], fill=DARK, outline="white",
              width=1)


def paint_rbi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#E5DCC8")
    d.polygon([(x + 30, y + 6), (x + w - 30, y + 6), (x + w // 2, y + 26)],
              fill="#8A7A5A")
    for cx in (int(x + w * 0.22), int(x + w * 0.78)):
        d.rectangle([cx - 5, y + 28, cx + 5, y + h - 8], fill="#8A7A5A")
    d.rectangle([x + 24, y + h - 8, x + w - 24, y + h - 4], fill="#8A7A5A")
    d.text((x + w // 2, y + int(h * 0.38)), "6%",
           font=sans(15, bold=True), fill=DARK, anchor="mm")


def paint_p256(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#DCE9F2")
    d.rectangle([x + 18, y + 8, x + w - 18, y + h - 8], fill="white",
                outline="#8A8F94")
    d.rectangle([x + 18, y + 8, x + w - 18, y + 20], fill="#C8D2DC")
    for i, cx in enumerate((x + 28, x + 40, x + 52)):
        d.ellipse([cx - 3, y + 11, cx + 3, y + 17],
                  fill=(RED if i == 0 else "#F6CF76" if i == 1 else "#2E7D32"))
    cx, cy = x + w // 2, y + 42
    d.rectangle([cx - 13, cy - 4, cx + 13, cy + 12], fill="#F6CF76",
                outline="#8A6D1F")
    d.arc([cx - 9, cy - 16, cx + 9, cy + 2], 180, 360, fill="#8A6D1F",
          width=3)
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], outline=RED, width=3)
    d.line([(cx - 11, cy + 11), (cx + 11, cy - 11)], fill=RED, width=3)


def paint_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#9AA5AD")
    d.rectangle([x, y + 40, x + w, y + h], fill="#4A7FA5")
    for i in range(7):
        sx = x + 10 + i * 22
        d.line([(sx, y + 4), (sx - 8, y + 30)], fill="#5E7A8A", width=2)
    for tx in (x + 34, x + 96):
        d.polygon([(tx, y + 42), (tx + 14, y + 20), (tx + 28, y + 42)],
                  fill="#E8DCC0", outline="#8A7A5A")
        d.rectangle([tx + 2, y + 42, tx + 26, y + 46], fill="#8A7A5A")
    for wy in (y + 54, y + 62):
        d.arc([x + 8, wy - 4, x + 40, wy + 6], 180, 360, fill="white",
              width=2)
        d.arc([x + 110, wy - 4, x + 142, wy + 6], 180, 360, fill="white",
              width=2)


def paint_cheetah(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#F2E3B0")
    d.ellipse([x + w - 40, y + 6, x + w - 16, y + 30], fill="#F2D13D")
    d.rectangle([x, y + h - 22, x + w, y + h], fill="#D9B36A")
    gy = y + h - 22

    def cat(cx, cy, s):
        d.ellipse([cx - 16 * s, cy - 7 * s, cx + 16 * s, cy + 7 * s],
                  fill="#D9A45B")
        d.ellipse([cx + 14 * s, cy - 11 * s, cx + 24 * s, cy - 1 * s],
                  fill="#D9A45B")
        for dx, dy in ((-8, -3), (0, 2), (8, -2), (-2, -5), (6, 4)):
            d.ellipse([cx + dx * s - 1, cy + dy * s - 1,
                       cx + dx * s + 1, cy + dy * s + 1], fill="#4A3220")

    cat(x + 62, gy - 10, 1.0)
    d.arc([x + 40, gy - 22, x + 54, gy - 8], 90, 270, fill="#D9A45B",
          width=3)
    for cx in (x + 112, x + 128, x + 144):
        cat(cx, gy - 5, 0.45)


def paint_tunisia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#B0B8BE")
    d.rectangle([x, y + 24, x + w, y + h], fill="#5E7A8A")
    cx, cy = x + w // 2, y + 40
    d.line([(cx, cy - 18), (cx, cy)], fill="#4A3220", width=2)
    d.polygon([(cx + 2, cy - 17), (cx + 2, cy - 2), (cx + 20, cy - 2)],
              fill="white")
    d.polygon([(cx - 22, cy), (cx + 22, cy), (cx + 14, cy + 9),
               (cx - 14, cy + 9)], fill="#6B4A2F")
    for wy in (y + 54, y + 62):
        d.arc([x + 6, wy - 4, x + 52, wy + 6], 180, 360, fill="white",
              width=2)
        d.arc([x + 108, wy - 4, x + 154, wy + 6], 180, 360, fill="white",
              width=2)


LEAD_SCENES = {"gambia": paint_gambia, "rekodiq": paint_rekodiq,
               "forthood": paint_forthood, "sarov": paint_sarov,
               "spicejet": paint_spicejet, "doha": paint_doha}
MINI_SCENES = {"chess": paint_chess, "rbi": paint_rbi, "p256": paint_p256,
               "gaza": paint_gaza, "cheetah": paint_cheetah,
               "tunisia": paint_tunisia}


# ------------------------------------------------------------- layout
def draw_masthead(d):
    d.rectangle([0, 0, W, 76], fill=NAVY)
    d.text((10, 9), "THE WORLD TODAY", font=sans(15, bold=True), fill=GOLD)
    d.text((1014, 9), "32 STORIES \u2022 9 REGIONS", font=sans(14, bold=True),
           fill="white", anchor="ra")
    d.text((W // 2, 20), "SATURDAY 5 DECEMBER 2026",
           font=serif(40, bold=True), fill="white", anchor="ma")
    d.text((W // 2, 63),
           "Gambians vote for president \u2022 Ukraine cuts power all day "
           "\u2022 Fort Hood execution due \u2022 SpiceJet grounds its fleet",
           font=sans(13), fill=GOLD, anchor="ma")
    d.rectangle([0, 76, W, 79], fill=GOLD)


def draw_stats(d):
    cell = (W - 20) // 6
    for i, stat in enumerate(STATS):
        cx = 10 + i * cell
        d.text((cx, 81), stat.label, font=sans(11, bold=True), fill=RED)
        d.text((cx, 94), stat.value, font=serif(18, bold=True), fill=DARK)
        if i:
            d.line([(cx - 4, 82), (cx - 4, 108)], fill="#D8D2C0", width=1)


def draw_timeline(d):
    d.rectangle([0, 112, W, 136], fill=NAVY)
    d.text((10, 113), "THE DAY IN UTC", font=sans(12, bold=True), fill=GOLD)
    for i, beat in enumerate(BEATS):
        bx = 180 + i * 140
        d.text((bx, 113), beat.time, font=sans(12, bold=True), fill=GOLD)
        d.text((bx, 124), beat.label, font=sans(10), fill="white")
        assert text_w(sans(10), beat.label) <= 135, beat.label


def draw_card(d, card, x, y0, scene_h, headline_size):
    d.rectangle([x, y0, x + CARD_W, y0 + (228 if scene_h == 118 else 174)],
                fill=PAPER, outline=BORDER, width=1)
    LEAD_SCENES[card.scene](d, x + 1, y0 + 1, CARD_W - 2, scene_h)
    badge(d, x + 17, y0 + 17, 13, card.number, 13)
    ty = y0 + scene_h + 6
    d.text((x + 10, ty), card.kicker, font=sans(11, bold=True), fill=RED)
    head_font = serif(headline_size, bold=True)
    assert text_w(head_font, card.headline) <= CARD_W - 20, card.headline
    d.text((x + 10, ty + 16), card.headline, font=head_font, fill=DARK)
    deck_font = sans(13)
    lines = wrap(card.deck, deck_font, CARD_W - 20)
    assert len(lines) <= 3, (card.number, lines)
    for j, line in enumerate(lines):
        d.text((x + 10, ty + 40 + j * (17 if scene_h == 118 else 16)),
               line, font=deck_font, fill=DARK)


def draw_minis(d):
    d.text((10, 544), "ALSO PICTURED \u2014 SIX MORE STORIES, DRAWN",
           font=sans(13, bold=True), fill=RED)
    d.text((1014, 546), "STORIES 12 \u00b7 14 \u00b7 17 \u00b7 19 \u00b7 30 \u00b7 31",
           font=sans(11, bold=True), fill=RED, anchor="ra")
    for i, mini in enumerate(MINIS):
        x = 12 + i * 168
        MINI_SCENES[mini.scene](d, x, 562, 160, 68)
        badge(d, x + 11, 573, 10, mini.number, 10)
        d.text((x, 632), f"{mini.number} \u00b7 {mini.tag}",
               font=sans(12, bold=True), fill=RED)
        d.text((x, 644), mini.caption, font=sans(12), fill=DARK)


def draw_map(d):
    d.text((10, 660), "WHERE IT HAPPENED \u2014 PINS ARE STORY NUMBERS",
           font=sans(13, bold=True), fill=RED)
    d.rectangle([10, 678, 650, 746], fill="#DCE9F2", outline=BORDER, width=1)
    land = "#C9D2B8"
    d.polygon([(25, 684), (120, 682), (185, 686), (200, 696), (175, 712),
               (140, 718), (80, 716), (30, 704)], fill=land)
    d.polygon([(180, 714), (215, 714), (228, 730), (208, 744), (186, 742),
               (172, 726)], fill=land)
    d.polygon([(282, 700), (350, 698), (368, 712), (356, 732), (330, 743),
               (302, 732), (282, 714)], fill=land)
    d.polygon([(296, 684), (352, 682), (362, 691), (340, 697), (306, 695)],
              fill=land)
    d.polygon([(362, 684), (640, 682), (640, 702), (580, 714), (520, 717),
               (470, 712), (420, 708), (380, 697)], fill=land)
    d.polygon([(552, 724), (618, 722), (628, 734), (600, 743), (558, 737)],
              fill=land)
    for pin in PINS:
        d.ellipse([pin.x - 7, pin.y - 7, pin.x + 7, pin.y + 7], fill=RED,
                  outline="white", width=1)
        d.text((pin.x, pin.y), str(pin.number), font=sans(9, bold=True),
               fill="white", anchor="mm")
    for i, pin in enumerate(PINS):
        col, row = divmod(i, 5)
        kx, ky = 660 + col * 135, 678 + row * 14
        d.text((kx, ky), str(pin.number), font=sans(11, bold=True),
               fill=RED)
        d.text((kx + 20, ky), pin.name, font=sans(11), fill=DARK)


def draw_briefs(d):
    d.text((10, 752), "ALSO TODAY \u2014 26 MORE STORIES",
           font=sans(13, bold=True), fill=RED)
    d.line([(10, 772), (1014, 772)], fill=BORDER, width=1)
    font = sans(13)
    bold = sans(13, bold=True)
    for i, brief in enumerate(BRIEFS):
        col, row = divmod(i, 9)
        bx, by = CARD_X[col], 784 + row * 20
        head = f"{brief.number}. {brief.tag} "
        assert text_w(bold, head) + text_w(font, brief.text) <= CARD_W, brief
        d.text((bx, by), head, font=bold, fill=RED)
        d.text((bx + text_w(bold, head), by), brief.text, font=font,
               fill=DARK)


def draw_footer(d):
    d.rectangle([0, 960, W, H], fill=NAVY)
    d.text((W // 2, 966), "DATE CHECK \u2014 WHAT WAS LEFT OUT, AND WHY",
           font=sans(13, bold=True), fill=GOLD, anchor="ma")
    for y, line, size in ((982, FOOTER_L1, 12), (996, FOOTER_L2, 12),
                          (1010, FOOTER_L3, 11)):
        font = sans(size)
        assert text_w(font, line) <= 1004, line[:40]
        d.text((W // 2, y), line, font=font,
               fill="white" if size == 12 else MUTED, anchor="ma")


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_stats(d)
    draw_timeline(d)
    for i, card in enumerate(LEADS[:3]):
        draw_card(d, card, CARD_X[i], 136, 118, card.headline_size)
    for i, card in enumerate(LEADS[3:]):
        draw_card(d, card, CARD_X[i], 364, 82, card.headline_size)
    draw_minis(d)
    draw_map(d)
    draw_briefs(d)
    draw_footer(d)
    return img


def main():
    img = build()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, "PNG")
    data = open(out, "rb").read()
    print(f"wrote {out} {len(data)} bytes "
          f"md5={hashlib.md5(data).hexdigest()}")


if __name__ == "__main__":
    main()
