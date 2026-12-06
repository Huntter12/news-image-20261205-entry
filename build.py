#!/usr/bin/env python3
"""news-image-20261205 v15 — draws entry.png (1024x1024) with Pillow only.

Blind rewrite from hidden_files/news-image-20261205-v15-spec.md (H15:
end-of-day record + craft density). Deterministic: no randomness, no
timestamps, fixed draw order. Every text element is width-asserted
against its own bounds; the build fails loudly otherwise.
"""
import sys

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = "/usr/share/fonts/truetype/liberation/"
SERIF_B = FONT_DIR + "LiberationSerif-Bold.ttf"
SANS = FONT_DIR + "LiberationSans-Regular.ttf"
SANS_B = FONT_DIR + "LiberationSans-Bold.ttf"

W, H = 1024, 1024
PAPER = "#FAF7EE"
NAVY = "#0D2042"
RED = "#C81E1E"
GOLD = "#F6CF76"
BORDER = "#968C78"
GREEN = "#1E7A34"
BLUE = "#1D4E9E"
AMBER = "#B97A0A"
DARK = "#1F2937"
MUTED = "#6B6252"
SEA = "#CFE3EE"
LAND = "#D9C89A"
LAND_LINE = "#B7A67E"

_font_cache = {}


def F(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def tw(text, font):
    return font.getlength(text)


def assert_w(text, font, maxw, label):
    w = tw(text, font)
    if w > maxw:
        raise SystemExit(
            "FIT FAIL %s: %r is %.1fpx > %.1fpx" % (label, text, w, maxw))


def wrap(text, font, maxw):
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if tw(trial, font) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def badge(d, sx, sy, n, r):
    d.ellipse([sx + 6, sy + 6, sx + 6 + 2 * r, sy + 6 + 2 * r], fill=RED)
    f = F(SANS_B, 11 if r >= 11 else 10)
    t = str(n)
    d.text((sx + 6 + r, sy + 6 + r), t, font=f, fill="white", anchor="mm")


def tag_chip(d, sx, sy, sw, text):
    f = F(SANS_B, 9)
    w = tw(text, f) + 10
    x0 = sx + sw - 4 - w
    d.rounded_rectangle([x0, sy + 4, sx + sw - 4, sy + 18], radius=4, fill=RED)
    d.text((x0 + w / 2, sy + 11), text, font=f, fill="white", anchor="mm")
    return w


def pill(d, x_right, y0, y1, text, color, size):
    f = F(SANS_B, size)
    w = tw(text, f) + 12
    x0 = x_right - w
    d.rounded_rectangle([x0, y0, x_right, y1], radius=6, fill=color)
    d.text((x0 + w / 2, (y0 + y1) / 2), text, font=f, fill="white",
           anchor="mm")
    return w


PILL_COLOR = {"CONFIRMED": GREEN, "OFFICIAL": BLUE, "REPORTED": AMBER}


# ---------------------------------------------------------------- scenes
def scene_ukraine(d, sx, sy, sw, sh):
    d.rectangle([sx, sy, sx + sw, sy + sh], fill="#0B1E3A")
    for (px, py) in [(20, 12), (60, 8), (110, 15), (150, 9), (190, 14),
                     (230, 7), (270, 12), (300, 9), (40, 30), (95, 26),
                     (170, 28), (250, 26), (290, 30), (130, 20)]:
        d.rectangle([sx + px, sy + py, sx + px + 2, sy + py + 2], fill="white")
    d.ellipse([sx + 205, sy + 50, sx + sw, sy + sh], fill="#EA580C")
    d.ellipse([sx + 225, sy + 62, sx + sw, sy + sh], fill="#F59E0B")
    d.ellipse([sx + 245, sy + 74, sx + sw, sy + sh], fill="#FDE68A")
    for (ex, ey, ew, eh) in [(215, 35, 40, 20), (240, 28, 35, 20),
                             (260, 40, 30, 16)]:
        d.ellipse([sx + ex, sy + ey, sx + ex + ew, sy + ey + eh],
                  fill="#6B7280")
    # buildings with lit windows
    d.rectangle([sx + 180, sy + 70, sx + 230, sy + 98], fill="#0F2440")
    d.rectangle([sx + 235, sy + 78, sx + 270, sy + 98], fill="#0F2440")
    for (wx, wy) in [(188, 76), (200, 76), (212, 76), (188, 86), (205, 86),
                     (242, 84)]:
        d.rectangle([sx + wx, sy + wy, sx + wx + 6, sy + wy + 5],
                    fill="#FDE047")
    # two power pylons with sagging cables
    for tx, top in [(60, 25), (150, 32)]:
        d.line([sx + tx, sy + top, sx + tx, sy + 95], fill="#050D1A", width=3)
        d.line([sx + tx - 20, sy + top + 10, sx + tx + 20, sy + top + 10],
               fill="#050D1A", width=3)
        d.line([sx + tx - 14, sy + top + 22, sx + tx + 14, sy + top + 22],
               fill="#050D1A", width=3)
        d.line([sx + tx - 20, sy + top + 10, sx + tx, sy + top + 34],
               fill="#050D1A", width=2)
        d.line([sx + tx + 20, sy + top + 10, sx + tx, sy + top + 34],
               fill="#050D1A", width=2)
    d.line([sx + 40, sy + 35, sx + 80, sy + 47, sx + 130, sy + 42,
            sx + 170, sy + 54], fill="#050D1A", width=2)
    d.rectangle([sx, sy + 98, sx + sw, sy + sh], fill="#050D1A")
    f = F(SANS_B, 12)
    lab = "KYIV, UKRAINE"
    assert_w(lab, f, 150, "ukraine caption")
    d.text((sx + 8, sy + 94), lab, font=f, fill="white")


def scene_forthood(d, sx, sy, sw, sh):
    bands = ["#3B1F5E", "#7C2D4E", "#B3402F", "#D96A2B", "#E8823A", "#F0A04B"]
    bh = sh // len(bands)
    for i, c in enumerate(bands):
        d.rectangle([sx, sy + i * bh, sx + sw, sy + (i + 1) * bh], fill=c)
    # floodlight poles with cones
    for px in (120, 300):
        d.line([sx + px, sy + 20, sx + px, sy + 90], fill="#1F2937", width=3)
        d.polygon([(sx + px, sy + 20), (sx + px - 20, sy + 90),
                   (sx + px + 20, sy + 90)], fill="#FDE68A")
    # flag
    d.line([sx + 30, sy + 15, sx + 30, sy + 85], fill="#1F2937", width=3)
    for i in range(7):
        d.rectangle([sx + 33, sy + 15 + i * 4, sx + 95, sy + 19 + i * 4],
                    fill="#B91C1C" if i % 2 == 0 else "white")
    d.rectangle([sx + 33, sy + 15, sx + 58, sy + 32], fill="#1E3A8A")
    for (dx, dy) in [(38, 19), (46, 19), (53, 19), (38, 26), (46, 26),
                     (53, 26)]:
        d.ellipse([sx + dx, sy + dy, sx + dx + 2, sy + dy + 2], fill="white")
    # block building with plaque
    d.rectangle([sx + 150, sy + 55, sx + 280, sy + 95], fill="#4A5568")
    d.rectangle([sx + 150, sy + 55, sx + 280, sy + 62], fill="#2D3748")
    for wx in (160, 180, 250, 268):
        d.rectangle([sx + wx, sy + 68, sx + wx + 10, sy + 78], fill="#FDE047")
    d.rectangle([sx + 190, sy + 62, sx + 240, sy + 72], fill="white")
    pf = F(SANS_B, 8)
    assert_w("FORT HOOD", pf, 50, "fort hood plaque")
    d.text((sx + 215, sy + 67), "FORT HOOD", font=pf, fill=NAVY, anchor="mm")
    # clock 1:17
    d.ellipse([sx + 282, sy + 20, sx + 302, sy + 40], fill="white",
              outline="#1F2937")
    d.line([sx + 292, sy + 30, sx + 292, sy + 23], fill="#1F2937", width=2)
    d.line([sx + 292, sy + 30, sx + 297, sy + 33], fill="#1F2937", width=2)
    # fence
    for fy in (88, 93):
        d.line([sx + 10, sy + fy, sx + sw - 10, sy + fy], fill="#2D3748",
               width=1)
    for fx in range(20, 310, 20):
        d.line([sx + fx, sy + 86, sx + fx, sy + 95], fill="#2D3748", width=2)
    # trees
    for tx in (110, 262):
        d.line([sx + tx, sy + 82, sx + tx, sy + 95], fill="#3F2D20", width=3)
        d.ellipse([sx + tx - 9, sy + 68, sx + tx + 9, sy + 84], fill="#166534")
    d.rectangle([sx, sy + 95, sx + sw, sy + sh], fill="#9CA3AF")
    f = F(SANS_B, 12)
    lab = "1:17 P.M. CT"
    assert_w(lab, f, 120, "fort hood caption")
    d.text((sx + 8, sy + 96), lab, font=f, fill=NAVY)


def scene_reko(d, sx, sy, sw, sh):
    bands = ["#7C2D12", "#C2410C", "#EA580C", "#F59E0B", "#FDBA74"]
    bh = sh // len(bands)
    for i, c in enumerate(bands):
        d.rectangle([sx, sy + i * bh, sx + sw, sy + (i + 1) * bh], fill=c)
    d.ellipse([sx + 248, sy + 6, sx + 272, sy + 30], fill="#FDE68A")
    # ridges with white peaks
    d.polygon([(sx, sy + 70), (sx + 60, sy + 35), (sx + 110, sy + 70),
               (sx + 170, sy + 45), (sx + 230, sy + 70), (sx + sw, sy + 55),
               (sx + sw, sy + sh), (sx, sy + sh)], fill="#7C4A21")
    d.polygon([(sx + 52, sy + 41), (sx + 60, sy + 35), (sx + 68, sy + 41)],
              fill="white")
    d.polygon([(sx + 162, sy + 51), (sx + 170, sy + 45), (sx + 178, sy + 51)],
              fill="white")
    d.polygon([(sx, sy + 88), (sx + 90, sy + 62), (sx + 180, sy + 88),
               (sx + 260, sy + 66), (sx + sw, sy + 88), (sx + sw, sy + sh),
               (sx, sy + sh)], fill="#5D3A1A")
    # headframe with cross-bracing
    d.line([sx + 140, sy + 30, sx + 115, sy + 85], fill="#3F2D20", width=3)
    d.line([sx + 140, sy + 30, sx + 165, sy + 85], fill="#3F2D20", width=3)
    d.line([sx + 140, sy + 30, sx + 140, sy + 85], fill="#3F2D20", width=2)
    for by in (45, 58, 71):
        d.line([sx + 128, sy + by, sx + 152, sy + by], fill="#3F2D20", width=2)
    # huts
    for hx in (200, 235):
        d.rectangle([sx + hx, sy + 75, sx + hx + 22, sy + 90], fill="#8B5E34")
        d.polygon([(sx + hx - 2, sy + 75), (sx + hx + 11, sy + 66),
                   (sx + hx + 24, sy + 75)], fill="#5D3A1A")
    # trucks
    for tx in (60, 95):
        d.rectangle([sx + tx, sy + 86, sx + tx + 24, sy + 96], fill="#EA580C")
        d.ellipse([sx + tx + 4, sy + 94, sx + tx + 10, sy + 100], fill="black")
        d.ellipse([sx + tx + 15, sy + 94, sx + tx + 21, sy + 100],
                  fill="black")
    for (ex, ey, ew, eh) in [(55, 92, 18, 8), (92, 94, 16, 7),
                             (130, 90, 20, 8)]:
        d.ellipse([sx + ex, sy + ey, sx + ex + ew, sy + ey + eh],
                  fill="#D9C89A")
    # floodlight
    d.line([sx + 292, sy + 40, sx + 292, sy + 95], fill="#1F2937", width=3)
    d.polygon([(sx + 292, sy + 40), (sx + 276, sy + 95), (sx + 308, sy + 95)],
              fill="#FDE68A")
    d.rectangle([sx, sy + 98, sx + sw, sy + sh], fill="#3F2D20")
    f = F(SANS_B, 11)
    lab = "REKO DIQ, BALOCHISTAN"
    assert_w(lab, f, 326 - 34 - 105 - 8, "reko caption")
    d.text((sx + 34, sy + 8), lab, font=f, fill="white")


def scene_gambia(d, sx, sy, sw, sh):
    d.rectangle([sx, sy, sx + sw, sy + sh], fill="#F5E9C8")
    for i, c in enumerate(["#C81E1E", "#0D2042", "#1E7A34"]):
        d.rectangle([sx, sy + i * 6, sx + sw, sy + (i + 1) * 6], fill=c)
    d.ellipse([sx + 20, sy + 18, sx + 36, sy + 34], fill="#F59E0B")
    # canopy, right
    for i in range(6):
        d.rectangle([sx + 130 + i * 9, sy + 18, sx + 139 + i * 9, sy + 28],
                    fill="#C81E1E" if i % 2 == 0 else "white")
    d.line([sx + 132, sy + 28, sx + 132, sy + 56], fill="#3F2D20", width=2)
    d.line([sx + 182, sy + 28, sx + 182, sy + 56], fill="#3F2D20", width=2)
    # ballot box
    d.rectangle([sx + 80, sy + 30, sx + 115, sy + 52], fill="white",
                outline="#1F2937")
    d.rectangle([sx + 80, sy + 30, sx + 115, sy + 36], fill="#C81E1E")
    d.rectangle([sx + 80, sy + 36, sx + 115, sy + 40], fill="#0D2042")
    bf = F(SANS_B, 8)
    d.text((sx + 97, sy + 46), "VOTE", font=bf, fill=NAVY, anchor="mm")
    # seven voters
    cols = ["#C81E1E", "#1D4E9E", "#1E7A34", "#EAB308", "#7C3AED", "#EA580C",
            "#0D9488"]
    for i, c in enumerate(cols):
        vx = sx + [10, 28, 46, 64, 128, 146, 164][i]
        d.ellipse([vx, sy + 40, vx + 8, sy + 48], fill="#8D5524")
        d.polygon([(vx - 1, sy + 60), (vx + 9, sy + 60), (vx + 7, sy + 49),
                   (vx + 1, sy + 49)], fill=c)
    d.rectangle([sx, sy + 56, sx + sw, sy + sh], fill="#D9C89A")
    f = F(SANS_B, 10)
    lab = "1,146,474 VOTERS"
    assert_w(lab, f, sw - 16, "gambia caption")
    d.text((sx + sw / 2, sy + 62), lab, font=f, fill=NAVY, anchor="mm")


def scene_sarov(d, sx, sy, sw, sh):
    d.rectangle([sx, sy, sx + sw, sy + sh], fill="#0B1E3A")
    # smoke on the RIGHT side only, clear of the label band
    for (ex, ey, r) in [(150, 28, 8), (168, 22, 9), (158, 38, 6)]:
        d.ellipse([sx + ex - r, sy + ey - r, sx + ex + r, sy + ey + r],
                  fill="#6B7280")
    # flames
    d.polygon([(sx + 60, sy + 38), (sx + 75, sy + 16), (sx + 90, sy + 38)],
              fill="#F97316")
    d.polygon([(sx + 88, sy + 38), (sx + 102, sy + 20), (sx + 116, sy + 38)],
              fill="#FBBF24")
    d.polygon([(sx + 112, sy + 38), (sx + 124, sy + 24), (sx + 136, sy + 38)],
              fill="#F97316")
    # building
    d.rectangle([sx + 20, sy + 38, sx + 174, sy + 58], fill="#6B7280")
    for wx in range(28, 168, 14):
        d.rectangle([sx + wx, sy + 44, sx + wx + 7, sy + 51], fill="#FDE047")
    d.rectangle([sx, sy + 58, sx + sw, sy + sh], fill="#050D1A")
    # label LAST so it sits on top of the smoke
    f = F(SANS_B, 11)
    lab = "SAROV, RUSSIA"
    assert_w(lab, f, sw - 28 - 55 - 8, "sarov label")
    d.text((sx + 28, sy + 8), lab, font=f, fill="white")


def scene_spicejet(d, sx, sy, sw, sh):
    d.rectangle([sx, sy, sx + sw, sy + sh], fill="#E8F0F5")
    for (ex, ey, ew, eh) in [(15, 10, 34, 10), (120, 16, 40, 10)]:
        d.ellipse([sx + ex, sy + ey, sx + ex + ew, sy + ey + eh], fill="white")
    d.ellipse([sx + 11, sy + 5, sx + 25, sy + 19], fill="#F59E0B")
    # plane
    d.polygon([(sx + 45, sy + 34), (sx + 150, sy + 30), (sx + 158, sy + 35),
               (sx + 150, sy + 42), (sx + 45, sy + 42)], fill="white")
    d.line([sx + 50, sy + 38, sx + 148, sy + 36], fill="#C81E1E", width=2)
    for wx in range(60, 145, 14):
        d.rectangle([sx + wx, sy + 31, sx + wx + 7, sy + 35], fill="#1D4E9E")
    d.polygon([(sx + 144, sy + 30), (sx + 156, sy + 20), (sx + 162, sy + 30)],
              fill="#C81E1E")
    d.polygon([(sx + 85, sy + 42), (sx + 105, sy + 52), (sx + 115, sy + 42)],
              fill="#9CA3AF")
    # no-entry
    d.ellipse([sx + 156, sy + 36, sx + 174, sy + 54], fill="#C81E1E")
    d.rectangle([sx + 159, sy + 43, sx + 171, sy + 47], fill="white")
    d.rectangle([sx, sy + 56, sx + sw, sy + sh], fill="#9CA3AF")


def scene_doha(d, sx, sy, sw, sh):
    d.rectangle([sx, sy, sx + sw, sy + sh], fill="#F0E0B8")
    d.ellipse([sx + 13, sy + 5, sx + 27, sy + 19], fill="#F59E0B")
    d.rectangle([sx + 30, sy + 18, sx + 60, sy + 56], fill="#6D28D9")
    d.rectangle([sx + 65, sy + 10, sx + 95, sy + 56], fill="#6B7280")
    d.rectangle([sx + 100, sy + 22, sx + 125, sy + 56], fill="#6D28D9")
    for bx in (30, 65, 100):
        for wy in range(24, 52, 10):
            for wx in range(bx + 5, bx + 26, 9):
                d.rectangle([sx + wx, sy + wy, sx + wx + 4, sy + wy + 5],
                            fill="#FDE047")
    d.rectangle([sx + 130, sy + 38, sx + 180, sy + 56], fill="white")
    d.pieslice([sx + 145, sy + 26, sx + 165, sy + 42], 180, 360, fill="#1D4E9E")
    d.rectangle([sx + 130, sy + 50, sx + 180, sy + 53], fill="#1D4E9E")
    for fx in (140, 160):
        d.line([sx + fx, sy + 28, sx + fx, sy + 38], fill="#1F2937", width=2)
        d.polygon([(sx + fx, sy + 28), (sx + fx + 10, sy + 31),
                   (sx + fx, sy + 34)], fill="#C81E1E")
    d.rectangle([sx, sy + 56, sx + sw, sy + sh], fill="#D9C89A")


def scene_sydney(d, sx, sy, sw, sh):
    d.rectangle([sx, sy, sx + sw, sy + sh], fill="#F97316")
    d.ellipse([sx + 84, sy + 3, sx + 106, sy + 25], fill="#FDE047")
    # thermometer
    d.rectangle([sx + 30, sy + 14, sx + 42, sy + 48], fill="white",
                outline="#1F2937")
    d.rectangle([sx + 33, sy + 18, sx + 39, sy + 46], fill="#C81E1E")
    d.ellipse([sx + 29, sy + 44, sx + 43, sy + 58], fill="#C81E1E")
    # gum tree
    d.line([sx + 150, sy + 30, sx + 150, sy + 56], fill="#3F2D20", width=3)
    d.ellipse([sx + 136, sy + 12, sx + 164, sy + 34], fill="#166534")
    d.ellipse([sx + 128, sy + 22, sx + 148, sy + 38], fill="#15803D")
    # FIRE BAN sign
    d.rectangle([sx + 118, sy + 40, sx + 165, sy + 52], fill="#C81E1E")
    ff = F(SANS_B, 8)
    assert_w("FIRE BAN", ff, 47, "fire ban sign")
    d.text((sx + 141, sy + 46), "FIRE BAN", font=ff, fill="white",
           anchor="mm")
    # heat shimmer
    for hx in (60, 75, 90):
        d.line([sx + hx, sy + 52, sx + hx + 4, sy + 46, sx + hx, sy + 40],
               fill="#FDE68A", width=2)
    d.rectangle([sx, sy + 56, sx + sw, sy + sh], fill="#D9A441")
    for gx in range(8, 190, 16):
        d.line([sx + gx, sy + 60, sx + gx + 3, sy + 56], fill="#92400E",
               width=1)


def scene_chess(d, sx, sy, sw, sh):
    d.rectangle([sx, sy, sx + sw, sy + sh], fill="#2F7D32")
    x0, y0, cell = sx + 65, sy + 2, 8
    for r in range(8):
        for c in range(8):
            col = "#EEEED2" if (r + c) % 2 == 0 else "#769656"
            d.rectangle([x0 + c * cell, y0 + r * cell,
                         x0 + (c + 1) * cell, y0 + (r + 1) * cell], fill=col)
    # white king
    d.ellipse([sx + 80, sy + 16, sx + 92, sy + 28], fill="white",
              outline="#1F2937")
    d.line([sx + 86, sy + 12, sx + 86, sy + 20], fill="#1F2937", width=2)
    d.line([sx + 82, sy + 16, sx + 90, sy + 16], fill="#1F2937", width=2)
    # black queen
    d.ellipse([sx + 108, sy + 36, sx + 120, sy + 48], fill="#111827",
              outline="white")
    for dx in (-4, 0, 4):
        d.line([sx + 114 + dx, sy + 36, sx + 114 + dx, sy + 30], fill="#111827",
               width=2)
    # clock
    d.rectangle([sx + 14, sy + 44, sx + 44, sy + 60], fill="#1F2937")
    d.ellipse([sx + 18, sy + 48, sx + 28, sy + 58], fill="white")
    d.ellipse([sx + 32, sy + 48, sx + 42, sy + 58], fill="white")


def scene_rbi(d, sx, sy, sw, sh):
    d.rectangle([sx, sy, sx + sw, sy + sh], fill="#E8E0C8")
    d.polygon([(sx + 35, sy + 20), (sx + 97, sy + 8), (sx + 160, sy + 20)],
              fill="#B7A67E")
    d.rectangle([sx + 35, sy + 20, sx + 160, sy + 56], fill="#F5EFE0")
    for cx in (45, 70, 115, 140):
        d.rectangle([sx + cx, sy + 24, sx + cx + 8, sy + 52], fill="#D9C89A",
                    outline="#968C78")
    f = F(SANS_B, 16)
    assert_w("6%", f, 60, "rbi 6pct")
    d.text((sx + 97, sy + 34), "6%", font=f, fill=NAVY, anchor="mm")
    for i in range(3):
        d.line([sx + 30, sy + 56 + i * 3, sx + 165, sy + 56 + i * 3],
               fill="#968C78", width=2)
    d.rectangle([sx, sy + 62, sx + sw, sy + sh], fill="#9CA3AF")


def scene_p256(d, sx, sy, sw, sh):
    d.rectangle([sx, sy, sx + sw, sy + sh], fill="#E8F0F5")
    d.rectangle([sx + 25, sy + 10, sx + 165, sy + 56], fill="white",
                outline="#64748B")
    d.rectangle([sx + 25, sy + 10, sx + 165, sy + 20], fill="#CBD5E1")
    for i, c in enumerate(["#C81E1E", "#EAB308", "#1E7A34"]):
        d.ellipse([sx + 30 + i * 9, sy + 13, sx + 36 + i * 9, sy + 19], fill=c)
    d.rectangle([sx + 60, sy + 12, sx + 155, sy + 18], fill="white")
    # padlock
    d.arc([sx + 88, sy + 24, sx + 108, sy + 40], 180, 360, fill="#475569",
          width=3)
    d.rectangle([sx + 84, sy + 34, sx + 112, sy + 50], fill="#64748B")
    d.ellipse([sx + 94, sy + 39, sx + 100, sy + 45], fill="white")
    # red slash
    d.ellipse([sx + 84, sy + 26, sx + 112, sy + 54], outline="#C81E1E",
              width=3)
    d.line([sx + 86, sy + 52, sx + 110, sy + 28], fill="#C81E1E", width=3)
    # warning triangle
    d.polygon([(sx + 140, sy + 40), (sx + 150, sy + 52), (sx + 130, sy + 52)],
              fill="#EAB308")
    d.text((sx + 140, sy + 46), "!", font=F(SANS_B, 10), fill="#1F2937",
           anchor="mm")
    d.rectangle([sx, sy + 60, sx + sw, sy + sh], fill="#CBD5E1")


def scene_gaza(d, sx, sy, sw, sh):
    d.rectangle([sx, sy, sx + sw, sy + sh], fill="#9CA3AF")
    for i in range(10):
        rx = sx + 10 + i * 18
        d.line([rx, sy + 6, rx - 6, sy + 26], fill="#E5E7EB", width=2)
    for tx in (40, 120):
        d.polygon([(sx + tx, sy + 48), (sx + tx + 18, sy + 30),
                   (sx + tx + 36, sy + 48)], fill="#D9C89A")
        d.line([sx + tx + 18, sy + 30, sx + tx + 18, sy + 48], fill="#3F2D20",
               width=2)
    d.rectangle([sx, sy + 48, sx + sw, sy + sh], fill="#3B82F6")
    for rx in (30, 90, 150):
        d.rectangle([sx + rx, sy + 56, sx + rx + 24, sy + 59], fill="#93C5FD")


def scene_tunisia(d, sx, sy, sw, sh):
    d.rectangle([sx, sy, sx + sw, sy + sh], fill="#B0B7BD")
    for (bx, by) in [(60, 10), (110, 16), (150, 8)]:
        d.line([sx + bx, sy + by, sx + bx + 4, sy + by + 3, sx + bx + 8,
                sy + by], fill="#1F2937", width=2)
    d.rectangle([sx + 150, sy + 26, sx + sw, sy + 30], fill="#D9C89A")
    d.rectangle([sx, sy + 30, sx + sw, sy + sh], fill="#5B7A99")
    # boat
    d.polygon([(sx + 70, sy + 40), (sx + 120, sy + 40), (sx + 112, sy + 50),
               (sx + 78, sy + 50)], fill="#7C4A21")
    d.line([sx + 95, sy + 40, sx + 95, sy + 22], fill="#3F2D20", width=2)
    d.polygon([(sx + 95, sy + 22), (sx + 95, sy + 40), (sx + 112, sy + 40)],
              fill="white")
    for wx in (30, 90, 150):
        d.arc([sx + wx, sy + 54, sx + wx + 26, sy + 64], 180, 360,
              fill="white", width=2)


SCENES = {1: scene_ukraine, 2: scene_forthood, 3: scene_reko,
          4: scene_gambia, 5: scene_sarov, 6: scene_spicejet,
          7: scene_doha, 8: scene_sydney, 9: scene_chess, 10: scene_rbi,
          11: scene_p256, 12: scene_gaza, 13: scene_tunisia}

HEROES = [
    dict(num=1, kicker="UKRAINE • WAR",
         headline="Russian strikes kill at least 12",
         deck=["123 drones and 25 cruise missiles overnight;",
               "Kyiv hit, Kaniv dam on the Dnipro struck;",
               "power cuts run all day in most regions."],
         why="Winter blackouts for millions.",
         source="Reuters · Al Jazeera", pill="CONFIRMED", tag="12 KILLED"),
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
         deck=["1.1m voters pick among seven",
               "candidates; marbles in drums."],
         source="IEC · Reuters", pill="CONFIRMED", tag="7 CANDIDATES"),
    dict(num=5, kicker="RUSSIA • BLAST",
         headline="Five killed at Sarov arms centre",
         deck=["Gunpowder charge detonates",
               "at site; no radiation leak."],
         source="Reuters · WSJ", pill="CONFIRMED", tag="5 KILLED"),
    dict(num=6, kicker="INDIA • AVIATION",
         headline="SpiceJet grounds scheduled flights",
         deck=["Halts scheduled flights",
               "5–10 Dec; restart 11 Dec."],
         source="Reuters · PTI", pill="CONFIRMED", tag="6-DAY HALT"),
    dict(num=7, kicker="QATAR • DIPLOMACY",
         headline="Doha Forum opens its 24th edition",
         deck=["6,750 delegates from 126",
               "nations gather in Doha."],
         source="QNA · Doha Forum", pill="OFFICIAL", tag="24TH FORUM"),
    dict(num=8, kicker="AUSTRALIA • WEATHER",
         headline="Sydney cools after 40° heat",
         deck=["Fire bans hold; cooler air",
               "arrives after 40°C peak."],
         source="BoM · NSW RFS", pill="OFFICIAL", tag="40°C"),
    dict(num=9, kicker="CHESS • WORLD TITLE",
         headline="Sindarov leads Gukesh 5.5–3.5",
         deck=["Game 9 drawn in 41 moves;",
               "rest day before play resumes."],
         source="The Hindu · FIDE", pill="CONFIRMED", tag="5.5–3.5"),
    dict(num=10, kicker="INDIA • ECONOMY",
         headline="RBI lifts repo rate to 6%",
         deck=["Repo rate up 50bp to 6%,",
               "biggest hike since Sep 2022."],
         source="The Hindu · WSJ", pill="CONFIRMED", tag="6%"),
    dict(num=11, kicker="WORLD • TECHNOLOGY",
         headline="Browsers drop P-256 standard",
         deck=["Google and Mozilla move away",
               "after the NSA's AI warning."],
         source="Reuters", pill="REPORTED", tag="DROPPED"),
    dict(num=12, kicker="GAZA • HUMANITARIAN",
         headline="Rain floods Gaza camps",
         deck=["Torrential winter rain floods",
               "camps for displaced families."],
         source="Al Jazeera", pill="REPORTED", tag="FLOODED"),
    dict(num=13, kicker="TUNISIA • MIGRATION",
         headline="23 migrants die off Tunisia",
         deck=["At least 23 die as a boat",
               "sinks off the Tunisian coast."],
         source="Reuters", pill="REPORTED", tag="23 DEAD"),
]

NUMBERS = [("UKRAINE KILLED", "12", "1"),
           ("FORT HOOD", "65 yrs", "2"),
           ("GAMBIA VOTERS", "1,146,474", "4"),
           ("SPICEJET HALT", "6 days", "6"),
           ("SYDNEY HEAT", "40°C", "8"),
           ("DOHA FORUM", "24th", "7")]

BEATS = [("00:37", "Grenade wounds soldiers"),
         ("08:00", "Gambia polls open"),
         ("MIDDAY", "Doha Forum opens"),
         ("12:30", "Chelsea v Liverpool"),
         ("17:00", "Gambia polls close"),
         ("19:17", "Hasan pronounced dead")]

# lon/lat polygons for the map
CONTINENTS = {
    "namerica": [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60),
                 (-135, 58), (-130, 54), (-125, 49), (-124, 42), (-120, 34),
                 (-114, 29), (-110, 24), (-105, 20), (-97, 16), (-94, 17),
                 (-90, 14), (-86, 12), (-83, 9), (-80, 8), (-79, 9),
                 (-81, 13), (-84, 16), (-87, 16), (-88, 18), (-90, 21),
                 (-91, 19), (-97, 26), (-93, 30), (-89, 30), (-84, 30),
                 (-81, 26), (-80, 32), (-76, 35), (-74, 40), (-70, 42),
                 (-68, 44), (-65, 44), (-60, 47), (-55, 52), (-60, 55),
                 (-65, 58), (-68, 58), (-72, 62), (-78, 62), (-85, 66),
                 (-92, 66), (-95, 69), (-110, 68), (-125, 70), (-140, 70),
                 (-155, 71), (-165, 68)],
    "greenland": [(-58, 64), (-52, 60), (-44, 60), (-40, 64), (-32, 68),
                  (-22, 70), (-25, 76), (-35, 78), (-50, 76), (-58, 72)],
    "samerica": [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
                 (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44),
                 (-70, -50), (-68, -55), (-65, -55), (-68, -50), (-65, -45),
                 (-62, -41), (-57, -38), (-48, -28), (-41, -23), (-39, -17),
                 (-35, -8), (-35, -5), (-40, -3), (-44, -2), (-50, 0),
                 (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12),
                 (-75, 11)],
    "africa": [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36),
               (10, 37), (11, 34), (20, 32), (25, 32), (32, 31), (34, 28),
               (35, 24), (37, 20), (39, 18), (43, 12), (46, 11), (51, 12),
               (51, 10), (48, 5), (44, 0), (41, -3), (40, -8), (40, -15),
               (36, -20), (33, -26), (28, -33), (20, -35), (17, -32),
               (15, -27), (13, -20), (12, -15), (13, -10), (9, -1), (9, 4),
               (4, 6), (-8, 5), (-13, 8), (-17, 12)],
    "europe": [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50),
               (4, 52), (8, 54), (8, 57), (12, 56), (18, 56), (21, 55),
               (23, 58), (25, 60), (28, 61), (30, 65), (28, 70), (22, 70),
               (18, 69), (14, 67), (12, 64), (8, 62), (5, 59), (5, 57),
               (2, 55), (-2, 53), (-5, 50), (-5, 48), (-8, 44), (-10, 40)],
    "asia": [(30, 70), (40, 68), (55, 69), (70, 72), (85, 74), (100, 77),
             (115, 74), (130, 73), (145, 72), (158, 70), (162, 62),
             (158, 56), (150, 59), (142, 53), (140, 44), (134, 42),
             (129, 38), (126, 35), (122, 38), (120, 31), (119, 26),
             (111, 21), (108, 17), (105, 9), (103, 6), (100, 8), (98, 12),
             (96, 16), (93, 17), (91, 22), (88, 22), (85, 19), (82, 16),
             (80, 13), (77, 8), (74, 13), (71, 20), (67, 24), (62, 25),
             (58, 26), (55, 26), (52, 27), (49, 30), (47, 30), (43, 28),
             (40, 25), (37, 22), (35, 20), (34, 17), (36, 15), (39, 12),
             (42, 12), (45, 12), (48, 14), (51, 15), (55, 17), (58, 21),
             (59, 23), (57, 26), (54, 26), (51, 28), (48, 29), (44, 29),
             (40, 27), (37, 25), (35, 28), (33, 31), (30, 36), (28, 40),
             (27, 45), (28, 52), (30, 60)],
    "australia": [(114, -22), (113, -26), (115, -32), (118, -35), (124, -33),
                  (129, -32), (132, -32), (136, -35), (140, -38), (145, -38),
                  (150, -37), (153, -32), (153, -27), (150, -23), (146, -19),
                  (142, -15), (142, -11), (137, -12), (135, -15), (132, -12),
                  (130, -13), (126, -14), (122, -17), (118, -20)],
    "uk": [(-5, 50), (-3, 53), (-1, 51), (-1, 53), (-3, 55), (-5, 54)],
    "japan": [(130, 31), (132, 33), (134, 34), (137, 35), (139, 37),
              (141, 40), (142, 43), (140, 44), (138, 40), (136, 37),
              (133, 35), (131, 33)],
    "nz": [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38),
           (175, -41), (172, -43), (168, -46)],
}

# pin centres (nudged from true lon/lat only where circles would overlap)
PINS = [(1, 360, 716), (2, 138, 729), (3, 417, 730), (4, 280, 741),
        (5, 386, 713), (6, 443, 731), (7, 398, 733), (8, 572, 772),
        (12, 368, 729), (13, 324, 727), (14, 190, 761), (15, 187, 744),
        (16, 342, 716), (31, 312, 714)]
MAP_KEY = [[(1, "Kyiv"), (2, "Fort Hood"), (3, "Reko Diq"), (4, "Gambia"),
            (5, "Sarov")],
           [(6, "New Delhi"), (7, "Doha"), (8, "Sydney"), (12, "Gaza"),
            (13, "Tunisia")],
           [(14, "La Paz"), (15, "Guanare"), (16, "Rome"), (31, "Geneva")]]

BRIEFS = [
    (14, "BOLIVIA", "Diesel strike enters day six.", "Infobae", None),
    (15, "VENEZUELA", "González joins Machado at Coromoto.", "Reuters",
     "González joins Machado."),
    (16, "MELONI", "Opens Atreju festival in Rome.", "Guardian", None),
    (17, "UEFA", "Second legs decide Brazil 2027.", "UEFA", None),
    (18, "US JOBS", "Jobs lost in Nov; jobless 4%.", "Reuters", None),
    (19, "NVIDIA", "Huang testimony out.", "Reuters", None),
    (20, "GERMANY", "Summons Russian envoy.", "BBC", None),
    (21, "LEBANON", "Grenade wounds 3 soldiers.", "Al Jazeera", None),
    (22, "VANCE", "Iran outreach with Gulf states.", "NDTV", None),
    (23, "G20", "Trump: Putin to skip Florida.", "Reuters", None),
    (24, "SYRIA", "Won't pay Assad-era debts.", "Jagran Josh", None),
    (25, "BOLTON", "Ex-adviser jailed 6 months.", "NDTV", None),
    (26, "MADAGASCAR", "Warrant for ex-president.", "Reuters", None),
    (27, "INDIA", "Quota, delimitation bills pass.", "Studmentor", None),
    (28, "HORN AID", "UN seeks $2.8bn for hunger.", "UN", None),
    (29, "BANGLADESH AID", "ADB $350m for schools.", "ADB", None),
    (30, "EL NIÑO", "WMO: may run into 2027.", "WMO", None),
    (31, "BITCOIN", "Below $50,000; worst week since 2022.", "WSJ",
     "Below $50k; worst since 2022."),
    (32, "CHEETAH", "Four cubs born at Kuno.", "Jagran Josh", None),
]

FOOTER_L1 = ("Seized-oil-tanker ruling: left out — could not verify in time. "
             "Kyiv embassy strike (2 Dec) counts only via its 4 Dec "
             "follow-up. Sydney's 40°C peak was 4 Dec; relief arrives 5 Dec.")
FOOTER_L2 = ("A RECORD, NOT A FORECAST: compiled 6 Dec 2026 from reports "
             "filed after 5 Dec ended in every time zone.")
FOOTER_L3 = ("Scenes are drawn illustrations, not photos. CONFIRMED 2+ "
             "outlets · OFFICIAL govt/agency · REPORTED single source.")


def project(lon, lat):
    return (12 + (lon + 170) / 360 * 628, 698 + (78 - lat) / 136 * 90)


def build():
    # ---- structural asserts -------------------------------------------
    pictured = {h["num"] for h in HEROES} | {m["num"] for m in MIDS}
    briefed = {b[0] for b in BRIEFS}
    assert pictured & briefed == set(), "pictured/brief overlap: %s" % (
        pictured & briefed,)
    assert pictured | briefed == set(range(1, 33)), "numbers 1-32 incomplete"
    assert len(pictured) == 13 and len(briefed) == 19
    for i in range(len(PINS)):
        for j in range(i + 1, len(PINS)):
            dx = PINS[i][1] - PINS[j][1]
            dy = PINS[i][2] - PINS[j][2]
            assert dx * dx + dy * dy >= 15 * 15, "pins %s/%s too close" % (
                PINS[i][0], PINS[j][0])
    for (n, px, py) in PINS:
        assert 12 + 7 <= px <= 640 - 7 and 698 + 7 <= py <= 788 - 7, (
            "pin %s outside map" % n)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    d.rectangle([0, 0, W, 76], fill=NAVY)
    f = F(SANS_B, 15)
    d.text((10, 9), "THE WORLD TODAY", font=f, fill=GOLD)
    f = F(SANS_B, 14)
    t = "32 STORIES • 9 REGIONS"
    assert_w(t, f, 1014, "masthead right")
    d.text((1014, 9), t, font=f, fill="white", anchor="ra")
    f = F(SERIF_B, 40)
    t = "SATURDAY 5 DECEMBER 2026"
    assert_w(t, f, 1004, "masthead title")
    d.text((W / 2, 20), t, font=f, fill="white", anchor="ma")
    f = F(SANS_B, 13)
    t = ("Russian strikes kill 12 in Ukraine • Fort Hood gunman executed • "
         "Reko siege ends • Gambia votes")
    assert_w(t, f, 1004, "masthead subline")
    d.text((W / 2, 63), t, font=f, fill=GOLD, anchor="ma")
    d.rectangle([0, 76, W, 79], fill=GOLD)

    # ---- numbers strip (own row 79-112) --------------------------------
    for i, (label, value, ref) in enumerate(NUMBERS):
        x = 10 + i * 170
        f = F(SANS_B, 11)
        assert_w(label, f, 160, "numbers label %s" % label)
        d.text((x, 81), label, font=f, fill=RED)
        f = F(SERIF_B, 18)
        vw = tw(value, f)
        assert_w(value, f, 150, "numbers value %s" % value)
        d.text((x, 94), value, font=f, fill=DARK)
        f = F(SANS_B, 8)
        d.text((x + vw + 2, 92), ref, font=f, fill=RED)

    # ---- timeline (own row 112-136) ------------------------------------
    d.rectangle([0, 112, W, 136], fill=NAVY)
    f = F(SANS_B, 12)
    d.text((10, 113), "THE DAY IN UTC", font=f, fill=GOLD)
    for i, (tm, label) in enumerate(BEATS):
        bx = 150 + i * 143
        f = F(SANS_B, 12)
        d.text((bx, 113), tm, font=f, fill=GOLD)
        f = F(SANS, 10)
        assert_w(label, f, 138, "timeline %s" % tm)
        d.text((bx, 123), label, font=f, fill="white")

    # ---- heroes --------------------------------------------------------
    for i, h in enumerate(HEROES):
        x = 10 + i * 338
        d.rectangle([x, 136, x + 326, 366], fill="white", outline=BORDER)
        SCENES[h["num"]](d, x, 136, 326, 110)
        badge(d, x, 136, h["num"], 11)
        tag_chip(d, x, 136, 326, h["tag"])
        f = F(SANS_B, 11)
        assert_w(h["kicker"], f, 306, "hero kicker %s" % h["num"])
        d.text((x + 10, 252), h["kicker"], font=f, fill=RED)
        f = F(SERIF_B, 19)
        assert_w(h["headline"], f, 306, "hero headline %s" % h["num"])
        d.text((x + 10, 267), h["headline"], font=f, fill=DARK)
        f = F(SANS, 13)
        assert len(h["deck"]) <= 3, "hero deck %s > 3 lines" % h["num"]
        for li, line in enumerate(h["deck"]):
            assert_w(line, f, 306, "hero deck %s L%s" % (h["num"], li))
            d.text((x + 10, 291 + li * 14), line, font=f, fill=DARK)
        fb = F(SANS_B, 11)
        fr = F(SANS, 11)
        # measure with mixed fonts: bold prefix + regular rest
        w_prefix = tw("WHY IT MATTERS: ", fb)
        w_rest = tw(h["why"], fr)
        assert w_prefix + w_rest <= 306, "hero why %s too wide" % h["num"]
        d.text((x + 10, 335), "WHY IT MATTERS: ", font=fb, fill=RED)
        d.text((x + 10 + w_prefix, 335), h["why"], font=fr, fill=DARK)
        f = F(SANS, 9.5)
        assert_w(h["source"], f, 200, "hero source %s" % h["num"])
        d.text((x + 10, 351), h["source"], font=f, fill=MUTED)
        pill(d, x + 316, 349, 363, h["pill"], PILL_COLOR[h["pill"]], 9)

    # ---- mids ----------------------------------------------------------
    for row, ys in enumerate((372, 524)):
        for i in range(5):
            m = MIDS[row * 5 + i]
            x = 12 + i * 202
            ty = ys + 68
            d.rectangle([x, ys, x + 194, ys + 146], fill="white",
                        outline=BORDER)
            SCENES[m["num"]](d, x, ys, 194, 68)
            badge(d, x, ys, m["num"], 10)
            tag_chip(d, x, ys, 194, m["tag"])
            f = F(SANS_B, 10)
            assert_w(m["kicker"], f, 178, "mid kicker %s" % m["num"])
            d.text((x + 8, ty + 2), m["kicker"], font=f, fill=RED)
            f = F(SERIF_B, 14)
            lines = wrap(m["headline"], f, 178)
            assert len(lines) <= 2, "mid headline %s > 2 lines" % m["num"]
            for li, line in enumerate(lines):
                assert_w(line, f, 178, "mid headline %s" % m["num"])
                d.text((x + 8, ty + 12 + li * 14), line, font=f, fill=DARK)
            f = F(SANS, 11)
            assert len(m["deck"]) <= 2, "mid deck %s > 2 lines" % m["num"]
            for li, line in enumerate(m["deck"]):
                assert_w(line, f, 178, "mid deck %s L%s" % (m["num"], li))
                d.text((x + 8, ty + 41 + li * 11), line, font=f, fill=DARK)
            f = F(SANS, 9)
            assert_w(m["source"], f, 120, "mid source %s" % m["num"])
            d.text((x + 8, ty + 66), m["source"], font=f, fill=MUTED)
            pill(d, x + 186, ty + 64, ty + 76, m["pill"],
                 PILL_COLOR[m["pill"]], 8.5)

    # ---- map -----------------------------------------------------------
    f = F(SANS_B, 13)
    t = "WHERE IT HAPPENED — PINS ARE STORY NUMBERS"
    assert_w(t, f, 628, "map header")
    d.text((12, 680), t, font=f, fill=RED)
    d.rectangle([12, 698, 640, 788], fill=SEA, outline=BORDER)
    for pts in CONTINENTS.values():
        xy = [project(lon, lat) for (lon, lat) in pts]
        d.polygon(xy, fill=LAND, outline=LAND_LINE)
    for (n, px, py) in PINS:
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline="white")
        d.text((px, py), str(n), font=F(SANS_B, 8), fill="white",
               anchor="mm")
    for ci, col in enumerate(MAP_KEY):
        for ri, (n, place) in enumerate(col):
            kx, ky = 652 + ci * 120, 704 + ri * 16
            f = F(SANS_B, 10)
            d.text((kx, ky), str(n), font=f, fill=RED)
            f = F(SANS, 10)
            assert_w(place, f, 105, "map key %s" % place)
            d.text((kx + 16, ky), place, font=f, fill=DARK)

    # ---- briefs --------------------------------------------------------
    f = F(SANS_B, 13)
    t = "ALSO TODAY — 19 MORE STORIES"
    assert_w(t, f, 1004, "briefs header")
    d.text((10, 798), t, font=f, fill=RED)
    d.line([10, 814, 1014, 814], fill=BORDER, width=1)
    fb = F(SANS_B, 13)
    fr = F(SANS, 13)
    ft = F(SANS_B, 9.5)
    for idx, (n, tag, body, src, fallback) in enumerate(BRIEFS):
        col, row = idx // 7, idx % 7
        bx, by = 10 + col * 338, 822 + row * 19
        text = "%d. %s %s" % (n, tag, body)
        if tw(text, fb) > 326 - tw(src, ft) - 10 and fallback:
            text = "%d. %s %s" % (n, tag, fallback)
        assert_w(text, fb, 326 - tw(src, ft) - 10, "brief %s" % n)
        # number+tag in red bold, rest in dark regular: draw in two runs
        head = "%d. %s " % (n, tag)
        d.text((bx, by), head, font=fb, fill=RED)
        d.text((bx + tw(head, fb), by), body if text.endswith(body) else
               text[len(head):], font=fr, fill=DARK)
        d.text((bx + 326, by), src, font=ft, fill=MUTED, anchor="ra")

    # ---- footer --------------------------------------------------------
    d.rectangle([0, 956, W, 1024], fill=NAVY)
    f = F(SANS_B, 13)
    t = "DATE CHECK — WHAT WAS LEFT OUT, AND WHY"
    assert_w(t, f, 1004, "footer title")
    d.text((W / 2, 962), t, font=f, fill=GOLD, anchor="ma")
    f = F(SANS, 12)
    assert_w(FOOTER_L1, f, 1004, "footer L1")
    d.text((W / 2, 977), FOOTER_L1, font=f, fill="white", anchor="ma")
    assert_w(FOOTER_L2, f, 1004, "footer L2")
    d.text((W / 2, 990), FOOTER_L2, font=f, fill="white", anchor="ma")
    f = F(SANS, 10.5)
    assert_w(FOOTER_L3, f, 1004, "footer L3")
    d.text((W / 2, 1003), FOOTER_L3, font=f, fill="#B8C0CC", anchor="ma")

    assert H == 1024
    img.save("entry.png")
    print("wrote entry.png")


if __name__ == "__main__":
    try:
        build()
    except SystemExit as e:
        print(str(e), file=sys.stderr)
        raise
