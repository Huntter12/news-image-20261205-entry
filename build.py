#!/usr/bin/env python3
"""Render THE WORLD TODAY — Saturday 5 December 2026 (v12).

A broadsheet front page drawn with Pillow: masthead, stats strip, UTC
timeline, six pictured cards, a second band of six drawn mini scenes,
a pin map, 38 briefs and a DATE CHECK footer. Deterministic: the same
source always renders the same bytes.

Run:  python3 build.py   -> writes entry.png (1024x1024) next to this file.
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 10
GUTTER = 12
CARD_W = 326
CARD_X = [MARGIN, MARGIN + CARD_W + GUTTER, MARGIN + 2 * (CARD_W + GUTTER)]

# ---------------------------------------------------------------- palette
PAPER = (250, 247, 238)
NAVY = (13, 32, 66)
NAVY_SOFT = (24, 52, 96)
RED = (200, 30, 30)
GOLD = (246, 207, 118)
GOLD_DIM = (214, 190, 140)
INK = (24, 24, 22)
GREY = (94, 94, 96)
BORDER = (150, 140, 120)
SKY = (186, 214, 228)
SKY_PALE = (205, 225, 235)
TAN = (232, 196, 130)
MAP_SEA = (214, 230, 238)
MAP_LAND = (196, 205, 190)
MAP_LINE = (140, 150, 138)

FONT_DIR = "/usr/share/fonts/truetype"
SERIF_B = os.path.join(FONT_DIR, "liberation", "LiberationSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "liberation", "LiberationSans-Regular.ttf")
SANS_B = os.path.join(FONT_DIR, "liberation", "LiberationSans-Bold.ttf")

_FONT_CACHE = {}


def font(path, size):
    key = (path, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(path, size)
    return _FONT_CACHE[key]


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def wrap_lines(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that each fit max_w."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text(draw, xy, s, fnt, fill):
    draw.text(xy, s, font=fnt, fill=fill)


def draw_centred(draw, cx, y, s, fnt, fill):
    w = draw.textlength(s, font=fnt)
    draw.text((cx - w / 2, y), s, font=fnt, fill=fill)


# ---------------------------------------------------------------- data
MASTHEAD = {
    "brand": "THE WORLD TODAY",
    "count": "44 STORIES \u2022 9 REGIONS",
    "title": "SATURDAY 5 DECEMBER 2026",
    "subline": ("Gambians vote for president \u2022 Ukraine cuts power all day "
                "\u2022 Fort Hood execution due \u2022 SpiceJet grounds its fleet"),
}

STATS = [
    {"label": "GAMBIA VOTERS", "value": "1,146,474"},
    {"label": "SPICEJET HALT", "value": "6 days"},
    {"label": "SYDNEY HEAT", "value": "40\u00b0C"},
    {"label": "ZNPP BLACKOUT", "value": "28th"},
    {"label": "FORT HOOD", "value": "65 yrs"},
    {"label": "DOHA FORUM", "value": "24th"},
]

TIMELINE = [
    {"time": "00:37", "label": "Grenade wounds soldiers"},
    {"time": "08:00", "label": "Gambia polls open"},
    {"time": "MIDDAY", "label": "Doha Forum opens"},
    {"time": "17:00", "label": "Gambia polls close"},
    {"time": "17:30", "label": "England v Ukraine"},
    {"time": "19:00", "label": "Fort Hood execution due"},
]

CARDS = [
    {
        "num": 1, "scene": "gambia",
        "kicker": "THE GAMBIA \u2022 ELECTION",
        "headline": "Gambia votes on a third term",
        "deck": ("Over 1.1m voters pick among seven candidates; "
                 "polls run 08:00\u201317:00, marbles in drums."),
    },
    {
        "num": 2, "scene": "rekodiq",
        "kicker": "PAKISTAN \u2022 SECURITY",
        "headline": "Hostages seized at Reko Diq mine",
        "deck": ("Militants storm Barrick's copper-gold camp in Balochistan; "
                 "foreigners among the hostages. Rescue operation under way."),
    },
    {
        "num": 3, "scene": "forthood",
        "kicker": "UNITED STATES \u2022 JUSTICE",
        "headline": "Firing squad execution set for today",
        "deck": ("Supreme Court clears the way for Nidal Hasan's execution "
                 "at Fort Hood \u2014 the military's first in 65 years."),
    },
    {
        "num": 4, "scene": "sarov",
        "kicker": "RUSSIA \u2022 BLAST",
        "headline": "Five killed at Sarov arms centre",
        "deck": ("Gunpowder charge detonates at the secretive "
                 "nuclear-weapons research city. Officials say no "
                 "radiation risk."),
    },
    {
        "num": 5, "scene": "spicejet",
        "kicker": "INDIA \u2022 AVIATION",
        "headline": "SpiceJet grounds scheduled flights",
        "deck": ("Halts scheduled flights 5\u201310 Dec; charters fly on, "
                 "restart due 11 Dec."),
    },
    {
        "num": 6, "scene": "doha",
        "kicker": "QATAR \u2022 DIPLOMACY",
        "headline": "Doha Forum opens its 24th edition",
        "deck": ("Guterres and Steinmeier join 6,750 delegates "
                 "from 126 nations."),
    },
]

MINI_SCENES = [
    {"num": 12, "scene": "chess", "tag": "CHESS",
     "caption": "Sindarov leads 5.5\u20133.5"},
    {"num": 14, "scene": "rbi", "tag": "RBI",
     "caption": "Rate up 50bp to 6%"},
    {"num": 17, "scene": "p256", "tag": "P-256",
     "caption": "Browsers drop standard"},
    {"num": 19, "scene": "gaza", "tag": "GAZA",
     "caption": "Rain floods the camps"},
    {"num": 38, "scene": "cheetah", "tag": "CHEETAH",
     "caption": "Four cubs born at Kuno"},
    {"num": 42, "scene": "tunisia", "tag": "TUNISIA",
     "caption": "23 migrants die off coast"},
]

MAP_PINS = [
    {"num": 1, "name": "Gambia", "fx": 0.45, "fy": 0.52},
    {"num": 2, "name": "Reko Diq", "fx": 0.70, "fy": 0.42},
    {"num": 3, "name": "Fort Hood", "fx": 0.20, "fy": 0.30},
    {"num": 4, "name": "Sarov", "fx": 0.60, "fy": 0.16},
    {"num": 5, "name": "New Delhi", "fx": 0.73, "fy": 0.36},
    {"num": 6, "name": "Doha", "fx": 0.63, "fy": 0.50},
    {"num": 7, "name": "Sydney", "fx": 0.92, "fy": 0.68},
    {"num": 8, "name": "La Paz", "fx": 0.28, "fy": 0.68},
    {"num": 9, "name": "Guanare", "fx": 0.30, "fy": 0.58},
    {"num": 10, "name": "Rome", "fx": 0.51, "fy": 0.30},
    {"num": 11, "name": "Wembley", "fx": 0.48, "fy": 0.18},
    {"num": 12, "name": "Geneva", "fx": 0.52, "fy": 0.26},
    {"num": 13, "name": "Gaza", "fx": 0.58, "fy": 0.46},
    {"num": 14, "name": "Tunisia", "fx": 0.53, "fy": 0.42},
]

BRIEFS = [
    {"num": 7, "tag": "SYDNEY", "text": "Fire bans hold; cooler air arrives today."},
    {"num": 8, "tag": "BOLIVIA", "text": "Diesel strike enters day six."},
    {"num": 9, "tag": "VENEZUELA", "text": "Gonz\u00e1lez joins Machado at Coromoto."},
    {"num": 10, "tag": "MELONI", "text": "Opens Atreju festival in Rome."},
    {"num": 11, "tag": "UEFA", "text": "Eight second legs decide Brazil 2027."},
    {"num": 12, "tag": "CHESS", "text": "Rest day; Sindarov leads Gukesh 5.5\u20133.5."},
    {"num": 13, "tag": "UKRAINE POWER", "text": "All-day cuts in most regions."},
    {"num": 14, "tag": "RBI", "text": "Repo rate up 50bp to 6%."},
    {"num": 15, "tag": "US JOBS", "text": "Jobs lost in Nov; jobless 4%."},
    {"num": 16, "tag": "NVIDIA", "text": "Huang testimony out; hearing 10 Dec."},
    {"num": 17, "tag": "P-256", "text": "Browsers drop the standard."},
    {"num": 18, "tag": "GERMANY", "text": "Summons envoy over embassy hit."},
    {"num": 19, "tag": "GAZA", "text": "Winter rain floods the camps."},
    {"num": 20, "tag": "LEBANON", "text": "Grenade wounds 3 soldiers."},
    {"num": 21, "tag": "VANCE", "text": "Iran outreach with Gulf states."},
    {"num": 22, "tag": "G20", "text": "Trump: Putin to skip Florida."},
    {"num": 23, "tag": "UN CHIEF", "text": "LatAm wants one of its own."},
    {"num": 24, "tag": "SYRIA", "text": "Won't pay Assad-era debts."},
    {"num": 25, "tag": "BOLTON", "text": "Ex-adviser jailed 6 months."},
    {"num": 26, "tag": "MADAGASCAR", "text": "Warrant for ex-president."},
    {"num": 27, "tag": "HASINA", "text": "Ex-PM plans return home."},
    {"num": 28, "tag": "KIM", "text": "Ends China visit after Xi talks."},
    {"num": 29, "tag": "INDIA POLITICS", "text": "Quota, delimitation bills pass."},
    {"num": 30, "tag": "AMARINDER", "text": "Singh rejoins Congress."},
    {"num": 31, "tag": "MAMATA", "text": "Apologises to Bengal voters."},
    {"num": 32, "tag": "HORN AID", "text": "UN seeks $2.8bn for hunger."},
    {"num": 33, "tag": "BANGLADESH AID", "text": "ADB gives $350m for schools."},
    {"num": 34, "tag": "EL NI\u00d1O", "text": "WMO: may run into 2027."},
    {"num": 35, "tag": "HONG KONG", "text": "Wong appeals 10-year term."},
    {"num": 36, "tag": "WORLD SOIL DAY", "text": "Also Volunteer Day today."},
    {"num": 37, "tag": "NARANG", "text": "To lead Olympic body."},
    {"num": 38, "tag": "CHEETAH", "text": "Four cubs born at Kuno."},
    {"num": 39, "tag": "CRICKET", "text": "Andhra, Baroda reach final."},
    {"num": 40, "tag": "KASHMIR", "text": "Rain, snow end dry spell."},
    {"num": 41, "tag": "NBA", "text": "Cunningham out for Cup tie."},
    {"num": 42, "tag": "TUNISIA", "text": "23 migrants die off coast."},
    {"num": 43, "tag": "BITCOIN", "text": "Below $50,000; worst week since 2022."},
    {"num": 44, "tag": "KZN STORMS", "text": "Storms sweep coast; alerts out."},
]

FOOTER = {
    "title": "DATE CHECK \u2014 WHAT WAS LEFT OUT, AND WHY",
    "line1": ("Seized-oil-tanker ruling: left out \u2014 could not verify in time.  "
              "Kyiv embassy strike (2 Dec) counts only via its 4 Dec follow-up.  "
              "Sydney's 40\u00b0C peak was 4 Dec; relief arrives 5 Dec."),
    "line2": "Fort Hood execution is SCHEDULED for 1 p.m. CT \u2014 not yet carried out.",
    "line3": ("Scenes are drawn illustrations, not photos.  Sources: Reuters, WSJ, "
              "BBC, CNN, AP, The Hindu, IEC, FIDE, UEFA, Doha Forum"),
}

# ---------------------------------------------------------------- scenes
def badge(draw, x, y, num, r=11, size=13):
    draw.ellipse([x - r, y - r, x + r, y + r], fill=RED, outline=(255, 255, 255), width=2)
    fnt = font(SANS_B, size)
    s = str(num)
    w = draw.textlength(s, font=fnt)
    draw.text((x - w / 2, y - size / 2 - 1), s, font=fnt, fill=(255, 255, 255))


def scene_gambia(d, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=SKY_PALE)
    stripe = [(200, 30, 30), NAVY, (0, 122, 61)]
    for i, c in enumerate(stripe):
        d.rectangle([x0, y0 + i * 7, x1, y0 + i * 7 + 7], fill=c)
    d.ellipse([x0 + w * 0.68, y0 + h * 0.22, x0 + w * 0.88, y0 + h * 0.52], fill=(246, 207, 118))
    d.rectangle([x0, y0 + h * 0.82, x1, y1], fill=(198, 172, 128))
    bx0, by0 = x0 + w * 0.16, y0 + h * 0.30
    bx1, by1 = x0 + w * 0.52, y0 + h * 0.82
    d.rectangle([bx0, by0, bx1, by1], fill=(245, 240, 224), outline=(90, 80, 60), width=2)
    d.rectangle([x0 + w * 0.30, by0 - 8, x0 + w * 0.40, by0], fill=(40, 40, 40))
    for i, c in enumerate(stripe):
        d.rectangle([bx0 + 8, by0 + 10 + i * 9, bx1 - 8, by0 + 10 + i * 9 + 9], fill=c)
    fnt = font(SANS_B, max(11, int(w * 0.045)))
    draw_centred(d, (bx0 + bx1) / 2, by1 - 22, "VOTE", fnt, INK)
    for i, c in enumerate([(200, 30, 30), (30, 90, 160), (0, 122, 61)]):
        cx = x0 + w * (0.62 + i * 0.11)
        d.ellipse([cx - 9, y0 + h * 0.42, cx + 9, y0 + h * 0.42 + 18], fill=(60, 45, 35))
        d.rectangle([cx - 11, y0 + h * 0.58, cx + 11, y0 + h * 0.82], fill=c)
    fnt2 = font(SANS_B, max(11, int(w * 0.042)))
    draw_text(d, (x0 + 8, y1 - 18), "1,146,474 VOTERS", fnt2, NAVY)


def scene_rekodiq(d, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=TAN)
    d.ellipse([x0 + w * 0.72, y0 + h * 0.08, x0 + w * 0.90, y0 + h * 0.40], fill=(246, 207, 118))
    fnt = font(SANS_B, max(11, int(w * 0.048)))
    draw_text(d, (x0 + 34, y0 + 8), "REKO DIQ, BALOCHISTAN", fnt, (90, 60, 30))
    d.rectangle([x0, y0 + h * 0.78, x1, y1], fill=(110, 75, 40))
    d.polygon([(x0 + w * 0.42, y0 + h * 0.78), (x0 + w * 0.62, y0 + h * 0.30),
               (x0 + w * 0.82, y0 + h * 0.78)], fill=(150, 95, 50))
    d.polygon([(x0 + w * 0.62, y0 + h * 0.30), (x0 + w * 0.57, y0 + h * 0.44),
               (x0 + w * 0.67, y0 + h * 0.44)], fill=(255, 255, 255))
    cx, base = x0 + w * 0.22, y0 + h * 0.78
    d.line([cx, y0 + h * 0.42, cx - 26, base], fill=(60, 40, 25), width=4)
    d.line([cx, y0 + h * 0.42, cx + 26, base], fill=(60, 40, 25), width=4)
    d.line([cx, y0 + h * 0.42, cx, base], fill=(60, 40, 25), width=3)
    d.ellipse([cx - 8, y0 + h * 0.38, cx + 8, y0 + h * 0.38 + 16], fill=(60, 40, 25))
    tx0, ty0 = x0 + w * 0.68, y0 + h * 0.52
    d.rectangle([tx0, ty0, x1 - 8, y0 + h * 0.78], fill=(200, 90, 40))
    d.rectangle([x1 - 52, ty0 - 16, x1 - 8, ty0 + 6], fill=(200, 90, 40))
    d.rectangle([x1 - 46, ty0 - 12, x1 - 14, ty0], fill=SKY)
    for wx in (tx0 + 22, x1 - 34):
        d.ellipse([wx - 11, y0 + h * 0.74, wx + 11, y0 + h * 0.74 + 22], fill=(20, 20, 20))


def scene_forthood(d, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=SKY)
    d.ellipse([x0 + w * 0.55, y0 + h * 0.06, x0 + w * 0.85, y0 + h * 0.20], fill=(255, 255, 255))
    d.rectangle([x0, y0 + h * 0.88, x1, y1], fill=(170, 175, 185))
    px = x0 + w * 0.16
    d.line([px, y0 + h * 0.16, px, y0 + h * 0.88], fill=(40, 40, 40), width=3)
    fx0, fy0 = px + 3, y0 + h * 0.16
    fw, fh = w * 0.30, h * 0.30
    for i in range(7):
        c = (200, 30, 30) if i % 2 == 0 else (255, 255, 255)
        d.rectangle([fx0, fy0 + i * fh / 7, fx0 + fw, fy0 + (i + 1) * fh / 7], fill=c)
    d.rectangle([fx0, fy0, fx0 + fw * 0.42, fy0 + fh * 0.55], fill=(30, 60, 140))
    gx0, gy0 = x0 + w * 0.58, y0 + h * 0.44
    d.rectangle([gx0, gy0, gx0 + w * 0.16, y0 + h * 0.88], fill=(150, 135, 110))
    d.polygon([(gx0 - 6, gy0), (gx0 + w * 0.08, gy0 - h * 0.12),
               (gx0 + w * 0.16 + 6, gy0)], fill=(160, 40, 40))
    d.rectangle([gx0 + w * 0.05, y0 + h * 0.62, gx0 + w * 0.11, y0 + h * 0.88], fill=(50, 45, 40))
    ccx, ccy, cr = x0 + w * 0.86, y0 + h * 0.24, min(w, h) * 0.17
    d.ellipse([ccx - cr, ccy - cr, ccx + cr, ccy + cr], fill=(255, 255, 255),
              outline=(20, 20, 20), width=3)
    for ang_deg, ln in ((38.5, cr * 0.55), (102.0, cr * 0.85)):
        a = math.radians(ang_deg - 90)
        d.line([ccx, ccy, ccx + ln * math.cos(a), ccy + ln * math.sin(a)],
               fill=(20, 20, 20), width=3)
    fnt = font(SANS_B, max(11, int(w * 0.042)))
    draw_text(d, (x0 + 8, y1 - 18), "1 P.M. CT", fnt, NAVY)
    plaque = (x0 + w * 0.62, y1 - 24, x1 - 8, y1 - 6)
    d.rectangle(plaque, fill=(150, 135, 110))
    draw_centred(d, (plaque[0] + plaque[2]) / 2, plaque[1] + 2, "FORT HOOD",
                 font(SANS_B, max(10, int(w * 0.04))), (255, 255, 255))


def scene_sarov(d, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(38, 48, 74))
    fnt = font(SANS_B, max(11, int(w * 0.048)))
    draw_text(d, (x0 + 34, y0 + 8), "SAROV, RUSSIA", fnt, (255, 255, 255))
    d.ellipse([x0 + w * 0.30, y0 + h * 0.18, x0 + w * 0.46, y0 + h * 0.48], fill=(150, 150, 150))
    d.ellipse([x0 + w * 0.52, y0 + h * 0.10, x0 + w * 0.68, y0 + h * 0.40], fill=(170, 170, 170))
    d.rectangle([x0 + w * 0.08, y0 + h * 0.62, x1 - w * 0.08, y0 + h * 0.78], fill=(90, 95, 105))
    for fx, fhgt, c in [(0.30, 0.34, (240, 120, 30)), (0.42, 0.46, (240, 160, 40)),
                        (0.55, 0.30, (240, 120, 30)), (0.66, 0.40, (240, 180, 50))]:
        cx = x0 + w * fx
        d.polygon([(cx - 18, y0 + h * 0.78), (cx, y0 + h * (0.78 - fhgt)),
                   (cx + 18, y0 + h * 0.78)], fill=c)
    for i in range(9):
        wx0 = x0 + w * 0.08 + i * (w * 0.84 / 9)
        d.rectangle([wx0 + 3, y1 - 16, wx0 + w * 0.84 / 9 - 3, y1 - 4], fill=(246, 207, 118))


def scene_spicejet(d, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=SKY)
    d.ellipse([x0 + w * 0.74, y0 + h * 0.12, x0 + w * 0.90, y0 + h * 0.46], fill=(246, 207, 118))
    d.rectangle([x0, y0 + h * 0.80, x1, y1], fill=(110, 115, 125))
    fy = y0 + h * 0.42
    d.ellipse([x0 + w * 0.06, fy - 14, x0 + w * 0.86, fy + 14], fill=(255, 255, 255))
    d.rectangle([x0 + w * 0.10, fy + 2, x0 + w * 0.84, fy + 9], fill=RED)
    for i in range(9):
        wx0 = x0 + w * (0.20 + i * 0.065)
        d.rectangle([wx0, fy - 8, wx0 + 12, fy - 1], fill=NAVY_SOFT)
    d.polygon([(x0 + w * 0.80, fy - 12), (x0 + w * 0.88, fy - h * 0.42),
               (x0 + w * 0.92, fy - h * 0.42), (x0 + w * 0.88, fy - 10)], fill=RED)
    d.polygon([(x0 + w * 0.42, fy + 10), (x0 + w * 0.55, fy + h * 0.30),
               (x0 + w * 0.62, fy + h * 0.30), (x0 + w * 0.52, fy + 10)], fill=(200, 205, 210))
    nx, ny, nr = x0 + w * 0.88, y0 + h * 0.62, 13
    d.ellipse([nx - nr, ny - nr, nx + nr, ny + nr], fill=RED, outline=(255, 255, 255), width=2)
    d.rectangle([nx - nr + 4, ny - 3, nx + nr - 4, ny + 3], fill=(255, 255, 255))


def scene_doha(d, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=TAN)
    d.ellipse([x0 + w * 0.78, y0 + h * 0.10, x0 + w * 0.94, y0 + h * 0.44], fill=(246, 207, 118))
    d.rectangle([x0 + w * 0.06, y0 + h * 0.30, x0 + w * 0.16, y1], fill=(110, 95, 130))
    d.polygon([(x0 + w * 0.06, y0 + h * 0.30), (x0 + w * 0.11, y0 + h * 0.18),
               (x0 + w * 0.16, y0 + h * 0.30)], fill=(90, 75, 110))
    d.rectangle([x0 + w * 0.20, y0 + h * 0.48, x0 + w * 0.30, y1], fill=(140, 125, 135))
    d.rectangle([x0 + w * 0.34, y0 + h * 0.26, x0 + w * 0.44, y1], fill=(60, 70, 95))
    for i in range(5):
        d.rectangle([x0 + w * 0.36, y0 + h * (0.34 + i * 0.12),
                     x0 + w * 0.42, y0 + h * (0.34 + i * 0.12) + 6], fill=(246, 207, 118))
    d.rectangle([x0 + w * 0.48, y0 + h * 0.56, x1 - 8, y1], fill=(245, 240, 224))
    d.pieslice([x0 + w * 0.60, y0 + h * 0.28, x0 + w * 0.76, y0 + h * 0.62],
               180, 360, fill=(40, 90, 160))
    d.line([x0 + w * 0.68, y0 + h * 0.20, x0 + w * 0.68, y0 + h * 0.30], fill=(40, 90, 160), width=3)
    d.rectangle([x0 + w * 0.52, y0 + h * 0.68, x1 - 14, y0 + h * 0.76], fill=(40, 90, 160))


# ------------------------------------------------------- new mini scenes
def scene_chess(d, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(58, 110, 72))
    bs = min(w * 0.62, h * 0.86)
    bx0, by0 = x0 + (w - bs) / 2, y0 + (h - bs) / 2 + 2
    cell = bs / 8
    for r in range(8):
        for c in range(8):
            col = (240, 220, 180) if (r + c) % 2 == 0 else (120, 80, 50)
            d.rectangle([bx0 + c * cell, by0 + r * cell,
                         bx0 + (c + 1) * cell, by0 + (r + 1) * cell], fill=col)
    d.rectangle([bx0, by0, bx0 + bs, by0 + bs], outline=(60, 40, 20), width=2)
    for (cc, rr, colr, crown) in ((3, 1, (255, 255, 255), True), (4, 6, (30, 30, 30), False)):
        cx, cy = bx0 + (cc + 0.5) * cell, by0 + (rr + 0.5) * cell
        d.ellipse([cx - cell * 0.32, cy - cell * 0.32, cx + cell * 0.32, cy + cell * 0.32],
                  fill=colr, outline=(60, 40, 20), width=1)
        if crown:
            d.polygon([(cx - 5, cy - cell * 0.32), (cx, cy - cell * 0.55),
                       (cx + 5, cy - cell * 0.32)], fill=colr, outline=(60, 40, 20))
    d.rectangle([x0, y1 - 8, x1, y1], fill=(40, 80, 55))


def scene_rbi(d, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(238, 228, 200))
    d.rectangle([x0 + w * 0.14, y0 + h * 0.34, x1 - w * 0.14, y1 - 6], fill=(190, 185, 170))
    d.polygon([(x0 + w * 0.10, y0 + h * 0.34), (x0 + w * 0.50, y0 + h * 0.10),
               (x1 - w * 0.10, y0 + h * 0.34)], fill=(150, 140, 125))
    for i in range(2):
        cx = x0 + w * (0.22 + i * 0.56)
        d.rectangle([cx - 6, y0 + h * 0.40, cx + 6, y0 + h * 0.72], fill=(245, 240, 224))
    d.rectangle([x0 + w * 0.44, y0 + h * 0.62, x0 + w * 0.56, y0 + h * 0.78], fill=(60, 55, 45))
    fnt = font(SERIF_B, 15)
    draw_centred(d, x0 + w * 0.50, y0 + h * 0.38, "6%", fnt, NAVY)


def scene_p256(d, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=SKY)
    wx0, wy0 = x0 + w * 0.10, y0 + h * 0.14
    wx1, wy1 = x1 - w * 0.10, y1 - 6
    d.rectangle([wx0, wy0, wx1, wy1], fill=(255, 255, 255), outline=(120, 125, 135), width=2)
    d.rectangle([wx0, wy0, wx1, wy0 + 12], fill=(180, 185, 195))
    for i in range(3):
        d.ellipse([wx0 + 6 + i * 12, wy0 + 3, wx0 + 13 + i * 12, wy0 + 10],
                  fill=(255, 255, 255))
    px, py = (wx0 + wx1) / 2, (wy0 + wy1) / 2 + 4
    d.arc([px - 14, py - 26, px + 14, py - 2], 180, 360, fill=(200, 160, 60), width=5)
    d.rectangle([px - 20, py - 4, px + 20, py + 20], fill=(60, 65, 80))
    d.ellipse([px - 4, py + 2, px + 4, py + 10], fill=(246, 207, 118))
    d.line([px, py + 9, px, py + 16], fill=(246, 207, 118), width=3)
    d.ellipse([px - 26, py - 28, px + 26, py + 24], outline=RED, width=4)
    d.line([px - 18, py + 17, px + 18, py - 21], fill=RED, width=4)


def scene_gaza(d, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(150, 165, 180))
    for i in range(7):
        rx = x0 + w * (0.08 + i * 0.14)
        d.line([rx, y0 + 4, rx - 8, y0 + h * 0.30], fill=(200, 210, 220), width=2)
    d.rectangle([x0, y0 + h * 0.58, x1, y1], fill=(70, 110, 150))
    for i in range(3):
        wx = x0 + w * (0.20 + i * 0.28)
        d.arc([wx, y0 + h * 0.62, wx + 26, y0 + h * 0.78], 200, 340, fill=(220, 235, 245), width=2)
    for (tx, tw, thgt, c) in ((0.16, 0.30, 0.34, (210, 195, 160)),
                              (0.56, 0.28, 0.28, (170, 175, 165))):
        ax, ay = x0 + w * tx, y0 + h * 0.58
        d.polygon([(ax, ay), (ax + w * tw / 2, ay - h * thgt),
                   (ax + w * tw, ay)], fill=c, outline=(90, 85, 70))
        d.line([ax + w * tw / 2, ay - h * thgt, ax + w * tw / 2, ay], fill=(90, 85, 70), width=2)


def scene_cheetah(d, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(245, 215, 150))
    d.ellipse([x0 + w * 0.72, y0 + h * 0.06, x0 + w * 0.90, y0 + h * 0.34], fill=(250, 180, 80))
    d.rectangle([x0, y0 + h * 0.68, x1, y1], fill=(120, 160, 80))
    bx, by = x0 + w * 0.42, y0 + h * 0.52
    d.ellipse([bx - 34, by - 12, bx + 34, by + 12], fill=(220, 175, 110))
    d.ellipse([bx + 30, by - 22, bx + 52, by - 2], fill=(220, 175, 110))
    d.polygon([(bx + 34, by - 20), (bx + 38, by - 30), (bx + 44, by - 20)], fill=(220, 175, 110))
    d.polygon([(bx + 44, by - 20), (bx + 48, by - 30), (bx + 52, by - 20)], fill=(220, 175, 110))
    d.line([bx - 34, by + 2, bx - 52, by - 12], fill=(220, 175, 110), width=6)
    for lx in (-24, -8, 10, 24):
        d.line([bx + lx, by + 10, bx + lx, y0 + h * 0.68], fill=(220, 175, 110), width=5)
    for sx, sy in ((-20, -4), (0, 4), (18, -6), (40, -12)):
        d.ellipse([bx + sx - 2, by + sy - 2, bx + sx + 2, by + sy + 2], fill=(60, 45, 30))
    for i, cx in enumerate((0.16, 0.26, 0.68)):
        kx, ky = x0 + w * cx, y0 + h * 0.62
        d.ellipse([kx - 10, ky - 6, kx + 10, ky + 6], fill=(225, 185, 120))
        d.ellipse([kx + 8, ky - 11, kx + 18, ky - 1], fill=(225, 185, 120))
        d.ellipse([kx - 2, ky - 2, kx + 2, ky + 2], fill=(60, 45, 30))


def scene_tunisia(d, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(190, 200, 205))
    d.ellipse([x0 + w * 0.70, y0 + h * 0.06, x0 + w * 0.86, y0 + h * 0.30], fill=(220, 220, 210))
    d.rectangle([x0, y0 + h * 0.52, x1, y1], fill=(70, 110, 150))
    for i in range(4):
        wx = x0 + w * (0.06 + i * 0.24)
        d.arc([wx, y0 + h * 0.58, wx + 34, y0 + h * 0.80], 200, 340, fill=(220, 235, 245), width=2)
        d.arc([wx + 10, y0 + h * 0.76, wx + 40, y0 + h * 0.94], 200, 340, fill=(200, 220, 235), width=2)
    bx, by = x0 + w * 0.40, y0 + h * 0.42
    d.polygon([(bx - 26, by), (bx + 26, by), (bx + 18, by + 12), (bx - 18, by + 12)],
              fill=(90, 60, 40))
    d.line([bx, by - 26, bx, by], fill=(60, 45, 30), width=3)
    d.polygon([(bx + 2, by - 24), (bx + 2, by - 2), (bx + 22, by - 2)], fill=(245, 240, 224))


SCENES = {
    "gambia": scene_gambia, "rekodiq": scene_rekodiq,
    "forthood": scene_forthood, "sarov": scene_sarov,
    "spicejet": scene_spicejet, "doha": scene_doha,
    "chess": scene_chess, "rbi": scene_rbi, "p256": scene_p256,
    "gaza": scene_gaza, "cheetah": scene_cheetah, "tunisia": scene_tunisia,
}

# ---------------------------------------------------------------- sections
def paint_masthead(d):
    d.rectangle([0, 0, PAGE_W, 76], fill=NAVY)
    draw_text(d, (MARGIN, 9), MASTHEAD["brand"], font(SANS_B, 15), GOLD)
    fnt = font(SANS_B, 14)
    w = d.textlength(MASTHEAD["count"], font=fnt)
    draw_text(d, (PAGE_W - MARGIN - w, 9), MASTHEAD["count"], fnt, (255, 255, 255))
    draw_centred(d, PAGE_W / 2, 20, MASTHEAD["title"], font(SERIF_B, 40), (255, 255, 255))
    draw_centred(d, PAGE_W / 2, 63, MASTHEAD["subline"], font(SANS, 13), GOLD)
    d.rectangle([0, 76, PAGE_W, 79], fill=GOLD)


def paint_stats(d):
    cell = (PAGE_W - 2 * MARGIN) / len(STATS)
    for i, stat in enumerate(STATS):
        x = MARGIN + i * cell
        draw_text(d, (x + 4, 81), stat["label"], font(SANS_B, 11), RED)
        draw_text(d, (x + 4, 94), stat["value"], font(SERIF_B, 18), INK)
        if i:
            d.line([x, 82, x, 110], fill=(210, 205, 190), width=1)


def paint_timeline(d):
    d.rectangle([0, 112, PAGE_W, 136], fill=NAVY)
    draw_text(d, (MARGIN, 115), "THE DAY IN UTC", font(SANS_B, 12), GOLD)
    xs = [190, 350, 505, 655, 790, 895]
    for beat, x in zip(TIMELINE, xs):
        draw_text(d, (x, 113), beat["time"], font(SANS_B, 12), GOLD)
        draw_text(d, (x, 123), beat["label"], font(SANS, 10), (255, 255, 255))
        assert x + d.textlength(beat["label"], font=font(SANS, 10)) <= PAGE_W - MARGIN, \
            "timeline label overflows: %s" % beat["label"]


def paint_card(d, card, x, y, scene_h, head_size):
    text_h = 110 if scene_h >= 110 else 92
    y1 = y + scene_h + text_h
    d.rectangle([x, y, x + CARD_W, y1], fill=PAPER, outline=BORDER, width=1)
    SCENES[card["scene"]](d, x + 1, y + 1, x + CARD_W - 1, y + scene_h)
    badge(d, x + 16, y + 16, card["num"])
    tx = x + 9
    inner = CARD_W - 18
    ty = y + scene_h + 6
    draw_text(d, (tx, ty), card["kicker"], font(SANS_B, 11), RED)
    head_fnt = font(SERIF_B, head_size)
    assert d.textlength(card["headline"], font=head_fnt) <= inner, \
        "headline too wide: %s" % card["headline"]
    draw_text(d, (tx, ty + 14), card["headline"], head_fnt, INK)
    deck_fnt = font(SANS, 13)
    lines = wrap_lines(d, card["deck"], deck_fnt, inner)
    assert len(lines) <= 3, "deck wraps to %d lines: %s" % (len(lines), card["deck"])
    for i, line in enumerate(lines):
        draw_text(d, (tx, ty + 38 + i * 16), line, deck_fnt, INK)
    return y1


def paint_mini_band(d):
    y = 538
    draw_text(d, (MARGIN, y + 4), "ALSO PICTURED \u2014 SIX MORE STORIES, DRAWN",
              font(SANS_B, 13), RED)
    note = "STORIES 12 \u00b7 14 \u00b7 17 \u00b7 19 \u00b7 38 \u00b7 42"
    fnt = font(SANS_B, 11)
    w = d.textlength(note, font=fnt)
    draw_text(d, (PAGE_W - MARGIN - w, y + 5), note, fnt, GREY)
    mini_w, gap, x0 = 160, 8, 12
    for i, mini in enumerate(MINI_SCENES):
        mx = x0 + i * (mini_w + gap)
        d.rectangle([mx, 560, mx + mini_w, 628], fill=PAPER, outline=BORDER, width=1)
        SCENES[mini["scene"]](d, mx + 1, 561, mx + mini_w - 1, 627)
        badge(d, mx + 12, 572, mini["num"], r=9, size=10)
        tag = "%d \u00b7 %s" % (mini["num"], mini["tag"])
        draw_text(d, (mx + 2, 630), tag, font(SANS_B, 10), RED)
        draw_text(d, (mx + 2, 642), mini["caption"], font(SANS, 10), INK)
        assert d.textlength(tag, font=font(SANS_B, 10)) <= mini_w, "mini tag overflows"
        assert d.textlength(mini["caption"], font=font(SANS, 10)) <= mini_w, \
            "mini caption overflows: %s" % mini["caption"]


def paint_map(d):
    y = 654
    draw_text(d, (MARGIN, y + 4), "WHERE IT HAPPENED \u2014 PINS ARE STORY NUMBERS",
              font(SANS_B, 13), RED)
    mx0, my0, mx1, my1 = MARGIN, 676, 650, 746
    d.rectangle([mx0, my0, mx1, my1], fill=MAP_SEA, outline=BORDER, width=1)
    mw, mh = mx1 - mx0, my1 - my0

    def pt(fx, fy):
        return (mx0 + fx * mw, my0 + fy * mh)

    continents = [
        [(0.03, 0.16), (0.10, 0.08), (0.20, 0.06), (0.28, 0.12), (0.25, 0.24),
         (0.16, 0.32), (0.08, 0.30)],
        [(0.24, 0.46), (0.30, 0.42), (0.36, 0.48), (0.34, 0.66), (0.29, 0.80),
         (0.24, 0.68)],
        [(0.44, 0.14), (0.50, 0.08), (0.56, 0.12), (0.54, 0.20), (0.48, 0.22)],
        [(0.44, 0.32), (0.52, 0.28), (0.58, 0.34), (0.56, 0.52), (0.51, 0.64),
         (0.46, 0.52)],
        [(0.56, 0.08), (0.72, 0.04), (0.88, 0.08), (0.96, 0.14), (0.91, 0.26),
         (0.79, 0.30), (0.67, 0.28), (0.58, 0.18)],
        [(0.84, 0.58), (0.92, 0.54), (0.97, 0.60), (0.93, 0.70), (0.86, 0.68)],
    ]
    for poly in continents:
        d.polygon([pt(fx, fy) for fx, fy in poly], fill=MAP_LAND, outline=MAP_LINE)
    for pin in MAP_PINS:
        px, py = pt(pin["fx"], pin["fy"])
        r = 8
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        fnt = font(SANS_B, 8)
        s = str(pin["num"])
        w = d.textlength(s, font=fnt)
        draw_text(d, (px - w / 2, py - 5), s, fnt, (255, 255, 255))
    key_x = [660, 778, 896]
    for i, pin in enumerate(MAP_PINS):
        col, row = divmod(i, 5)
        kx, ky = key_x[col], 680 + row * 14
        d.ellipse([kx - 7, ky - 1, kx + 7, ky + 13], fill=RED)
        fnt = font(SANS_B, 8)
        s = str(pin["num"])
        w = d.textlength(s, font=fnt)
        draw_text(d, (kx - w / 2, ky + 2), s, fnt, (255, 255, 255))
        draw_text(d, (kx + 11, ky), pin["name"], font(SANS, 11), INK)


def paint_briefs(d):
    y = 746
    draw_text(d, (MARGIN, y + 4), "ALSO TODAY \u2014 38 MORE STORIES",
              font(SANS_B, 13), RED)
    d.line([MARGIN, 768, PAGE_W - MARGIN, 768], fill=BORDER, width=1)
    col_x = [MARGIN, MARGIN + CARD_W + GUTTER, MARGIN + 2 * (CARD_W + GUTTER)]
    for i, brief in enumerate(BRIEFS):
        col, row = divmod(i, 13)
        x = col_x[col]
        by = 774 + row * 14
        head = "%d. %s  " % (brief["num"], brief["tag"])
        draw_text(d, (x, by), head, font(SANS_B, 12), RED)
        hw = d.textlength(head, font=font(SANS_B, 12))
        draw_text(d, (x + hw, by), brief["text"], font(SANS, 12), INK)
        total = hw + d.textlength(brief["text"], font=font(SANS, 12))
        assert total <= CARD_W, "brief %d overflows: %d > %d" % (brief["num"], total, CARD_W)


def paint_footer(d):
    d.rectangle([0, 958, PAGE_W, PAGE_H], fill=NAVY)
    draw_centred(d, PAGE_W / 2, 964, FOOTER["title"], font(SANS_B, 13), GOLD)
    for i, key in enumerate(("line1", "line2", "line3")):
        size = 12 if i < 2 else 10
        fnt = font(SANS, size)
        assert d.textlength(FOOTER[key], font=fnt) <= PAGE_W - 2 * MARGIN, \
            "footer %s overflows" % key
        fill = (255, 255, 255) if i < 2 else GOLD_DIM
        draw_centred(d, PAGE_W / 2, 980 + i * 14, FOOTER[key], fnt, fill)


def render():
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    d = ImageDraw.Draw(img)
    paint_masthead(d)
    paint_stats(d)
    paint_timeline(d)
    y = 136
    for idx, card in enumerate(CARDS[:3]):
        y = paint_card(d, card, CARD_X[idx], 136, 118, 19)
    assert y == 364, "leads row ends at %d, expected 364" % y
    for j, card in enumerate(CARDS[3:]):
        y = paint_card(d, card, CARD_X[j], 364, 82, 18)
    assert y == 538, "mediums row ends at %d, expected 538" % y
    paint_mini_band(d)
    paint_map(d)
    paint_briefs(d)
    paint_footer(d)
    return img


def main():
    img = render()
    assert img.size == (PAGE_W, PAGE_H)
    img.save(OUT, format="PNG")
    size = os.path.getsize(OUT)
    print("wrote %s %d bytes %dx%d" % (OUT, size, PAGE_W, PAGE_H))
    return 0


if __name__ == "__main__":
    sys.exit(main())
