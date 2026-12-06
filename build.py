#!/usr/bin/env python3
"""Render the NI05 v14 front page (1024x1024) from the v14 prose spec.

Pillow only. Deterministic: fixed draw order, no randomness, no
timestamps. Fails loudly on any text-overflow assert.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 247, 238)
NAVY = (13, 32, 66)
RED = (200, 30, 30)
GOLD = (246, 207, 118)
BORDER = (150, 140, 120)
INK = (26, 26, 26)
MUTED = (90, 90, 90)
WHITE = (255, 255, 255)
GREEN = (30, 122, 52)
BLUE = (29, 78, 158)
AMBER = (185, 122, 10)
SKY = (198, 224, 240)
TAN = (222, 205, 170)
GROUND = (176, 148, 110)

FDIR = "/usr/share/fonts/truetype/liberation/"


def font(name, size):
    return ImageFont.truetype(FDIR + name, size)


SERIF40 = font("LiberationSerif-Bold.ttf", 40)
SERIF19 = font("LiberationSerif-Bold.ttf", 19)
SERIF18 = font("LiberationSerif-Bold.ttf", 18)
SERIF14 = font("LiberationSerif-Bold.ttf", 14)
SANS15B = font("LiberationSans-Bold.ttf", 15)
SANS14B = font("LiberationSans-Bold.ttf", 14)
SANS13B = font("LiberationSans-Bold.ttf", 13)
SANS13 = font("LiberationSans-Regular.ttf", 13)
SANS12B = font("LiberationSans-Bold.ttf", 12)
SANS12 = font("LiberationSans-Regular.ttf", 12)
SANS11B = font("LiberationSans-Bold.ttf", 11)
SANS11 = font("LiberationSans-Regular.ttf", 11)
SANS10B = font("LiberationSans-Bold.ttf", 10)
SANS10 = font("LiberationSans-Regular.ttf", 10)
SANS9B = font("LiberationSans-Bold.ttf", 9)
SANS9 = font("LiberationSans-Regular.ttf", 9)
SANS85B = font("LiberationSans-Bold.ttf", 9)
SANS8B = font("LiberationSans-Bold.ttf", 8)


def w(f, t):
    return f.getlength(t)


def fit(f, t, maxw, what):
    assert w(f, t) <= maxw, f"{what} too wide: {w(f, t):.1f} > {maxw}: {t!r}"


def wrap(f, t, maxw, maxlines, what):
    words = t.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if w(f, trial) <= maxw:
            cur = trial
        else:
            assert cur, f"{what}: single word too wide: {word!r}"
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    assert len(lines) <= maxlines, (
        f"{what} wraps to {len(lines)} lines > {maxlines}: {lines}")
    for line in lines:
        fit(f, line, maxw, what)
    return lines


def pill(d, x_right, y, text, f, fill, height=14):
    tw = w(f, text)
    x0 = x_right - tw - 12
    d.rounded_rectangle([x0, y, x_right, y + height], radius=height // 2,
                        fill=fill)
    d.text((x0 + 6, y + 2), text, font=f, fill=WHITE)
    return x0


def badge(d, x, y, n, r):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED, outline=WHITE, width=1)
    f = SANS13B if r >= 11 else SANS11B
    t = str(n)
    d.text((x + r - w(f, t) / 2, y + r - 7 if r >= 11 else y + r - 6),
           t, font=f, fill=WHITE)


def tag(d, x_right, y, text):
    f = SANS9B
    tw = w(f, text)
    x0 = x_right - tw - 10
    d.rounded_rectangle([x0, y, x_right, y + 15], radius=3, fill=RED)
    d.text((x0 + 5, y + 3), text, font=f, fill=WHITE)
    return x0


PILL_FILL = {"CONFIRMED": GREEN, "OFFICIAL": BLUE, "REPORTED": AMBER}


def card_frame(d, x, y, cw, ch):
    d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=WHITE,
                outline=BORDER, width=1)


# ---------------------------------------------------------------- scenes
def person(d, x, y, color, s=1.0):
    # simple voter figure: head + body
    d.ellipse([x - 4 * s, y, x + 4 * s, y + 8 * s], fill=(60, 40, 30))
    d.polygon([(x - 6 * s, y + 22 * s), (x + 6 * s, y + 22 * s),
               (x + 4 * s, y + 8 * s), (x - 4 * s, y + 8 * s)], fill=color)


def scene_gambia(d, x, y, cw, ch):
    d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=(235, 240, 245))
    d.rectangle([x, y, x + cw - 1, y + 14], fill=RED)
    d.rectangle([x, y + 14, x + cw - 1, y + 24], fill=NAVY)
    d.rectangle([x, y + 24, x + cw - 1, y + 34], fill=(20, 120, 60))
    d.ellipse([x + cw - 60, y + 12, x + cw - 28, y + 44], fill=(240, 200, 60))
    # ballot box
    bx, by = x + 60, y + 52
    d.rectangle([bx, by, bx + 78, by + 40], fill=WHITE, outline=INK, width=2)
    d.rectangle([bx, by, bx + 78, by + 10], fill=RED)
    d.rectangle([bx, by + 10, bx + 78, by + 20], fill=NAVY)
    d.rectangle([bx, by + 20, bx + 78, by + 30], fill=(20, 120, 60))
    d.rectangle([bx + 28, by - 8, bx + 50, by], fill=(120, 90, 60))
    d.text((bx + 18, by + 30), "VOTE", font=SANS11B, fill=NAVY)
    # polling canopy, right
    cx = x + cw - 105
    d.polygon([(cx, y + 46), (cx + 85, y + 46), (cx + 78, y + 58),
               (cx + 7, y + 58)], fill=(200, 30, 30))
    d.line([cx + 4, y + 58, cx + 4, y + 92], fill=INK, width=2)
    d.line([cx + 81, y + 58, cx + 81, y + 92], fill=INK, width=2)
    # five voters
    for i, c in enumerate([(200, 30, 30), (29, 78, 158), (20, 120, 60),
                           (220, 170, 20), (120, 60, 160)]):
        person(d, x + 150 + i * 22, y + 62, c)
    d.rectangle([x, y + ch - 18, x + cw - 1, y + ch - 1], fill=(210, 190, 150))
    cap = "1,146,474 VOTERS"
    fit(SANS11B, cap, cw - 16, "gambia caption")
    d.text((x + 8, y + ch - 17), cap, font=SANS11B, fill=NAVY)


def scene_reko(d, x, y, cw, ch):
    d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=(232, 214, 178))
    d.ellipse([x + 150, y + 8, x + 182, y + 40], fill=(240, 200, 60))
    lab = "REKO DIQ, BALOCHISTAN"
    fit(SANS13B, lab, cw - 42, "reko label")
    d.text((x + 34, y + 8), lab, font=SANS13B, fill=(110, 70, 30))
    # headframe with cross-bracing
    hx = x + 110
    d.line([hx, y + 30, hx + 22, y + 30], fill=(90, 60, 30), width=3)
    d.line([hx, y + 30, hx - 18, y + 78], fill=(90, 60, 30), width=3)
    d.line([hx + 22, y + 30, hx + 40, y + 78], fill=(90, 60, 30), width=3)
    d.line([hx - 8, y + 54, hx + 30, y + 54], fill=(90, 60, 30), width=2)
    d.line([hx - 13, y + 66, hx + 35, y + 66], fill=(90, 60, 30), width=2)
    # two mountain ridges with white peaks
    d.polygon([(x + 150, y + ch - 22), (x + 230, y + 34), (x + 310, y + ch - 22)],
              fill=(150, 105, 65))
    d.polygon([(x + 218, y + 46), (x + 230, y + 34), (x + 242, y + 46)],
              fill=WHITE)
    d.polygon([(x + 40, y + ch - 22), (x + 90, y + 58), (x + 150, y + ch - 22)],
              fill=(170, 125, 80))
    d.polygon([(x + 82, y + 66), (x + 90, y + 58), (x + 98, y + 66)],
              fill=WHITE)
    # two camp huts
    for hx0 in (x + 250, x + 282):
        d.rectangle([hx0, y + 66, hx0 + 24, y + 84], fill=(200, 180, 140),
                    outline=(90, 60, 30), width=1)
        d.polygon([(hx0 - 2, y + 66), (hx0 + 12, y + 56), (hx0 + 26, y + 66)],
                  fill=(140, 60, 40))
    # two orange trucks
    for tx in (x + 170, x + 215):
        d.rectangle([tx, y + 76, tx + 34, y + 90], fill=(220, 110, 30))
        d.rectangle([tx + 22, y + 68, tx + 34, y + 76], fill=(220, 110, 30))
        d.ellipse([tx + 5, y + 88, tx + 13, y + 96], fill=INK)
        d.ellipse([tx + 22, y + 88, tx + 30, y + 96], fill=INK)
    # dust puffs
    for dx, dy, r in ((x + 150, y + 84, 5), (x + 262, y + 88, 4),
                      (x + 205, y + 92, 4)):
        d.ellipse([dx - r, dy - r, dx + r, dy + r], fill=(210, 190, 160))
    d.rectangle([x, y + ch - 14, x + cw - 1, y + ch - 1], fill=(90, 70, 50))


def scene_forthood(d, x, y, cw, ch):
    d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=(205, 228, 240))
    d.ellipse([x + 30, y + 14, x + 62, y + 30], fill=WHITE)
    d.ellipse([x + 48, y + 8, x + 84, y + 26], fill=WHITE)
    # flag pole + large US flag
    fx = x + 40
    d.line([fx, y + 12, fx, y + 78], fill=INK, width=3)
    d.rectangle([fx + 2, y + 12, fx + 66, y + 40], fill=WHITE, outline=INK,
                width=1)
    for i in range(4):
        d.rectangle([fx + 2, y + 12 + i * 7, fx + 66, y + 15 + i * 7],
                    fill=RED)
    d.rectangle([fx + 2, y + 12, fx + 28, y + 26], fill=NAVY)
    for sx in range(3):
        for sy in range(2):
            d.ellipse([fx + 6 + sx * 7, y + 15 + sy * 5,
                       fx + 9 + sx * 7, y + 18 + sy * 5], fill=WHITE)
    # barracks block behind
    d.rectangle([x + 200, y + 44, x + 300, y + 84], fill=(150, 140, 120))
    d.rectangle([x + 200, y + 44, x + 300, y + 50], fill=(120, 60, 50))
    for wx in range(4):
        d.rectangle([x + 210 + wx * 22, y + 58, x + 222 + wx * 22, y + 72],
                    fill=(240, 220, 140))
    # gatehouse
    gx = x + 150
    d.rectangle([gx, y + 52, gx + 76, y + 92], fill=(200, 190, 175),
                outline=INK, width=1)
    d.polygon([(gx - 6, y + 52), (gx + 38, y + 34), (gx + 82, y + 52)],
              fill=(170, 50, 40))
    d.rectangle([gx + 30, y + 72, gx + 46, y + 92], fill=(90, 60, 40))
    plaque = "FORT HOOD"
    fit(SANS9B, plaque, 70, "fort hood plaque")
    d.text((gx + 38 - w(SANS9B, plaque) / 2, y + 56), plaque, font=SANS9B,
           fill=NAVY)
    # fence line + trees
    d.line([x + 8, y + 78, x + 130, y + 78], fill=INK, width=2)
    for px in range(6):
        d.line([x + 14 + px * 20, y + 70, x + 14 + px * 20, y + 86],
               fill=INK, width=2)
    for tx in (x + 128, x + 245):
        d.ellipse([tx, y + 58, tx + 22, y + 80], fill=(40, 110, 50))
        d.rectangle([tx + 9, y + 78, tx + 13, y + 90], fill=(90, 60, 30))
    cap = "1 P.M. CT"
    fit(SANS11B, cap, 90, "fort hood caption")
    d.rectangle([x, y + ch - 14, x + cw - 1, y + ch - 1], fill=(190, 190, 190))
    d.text((x + 8, y + ch - 13), cap, font=SANS11B, fill=NAVY)


def scene_sarov(d, x, y, cw, ch):
    d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=(16, 28, 58))
    lab = "SAROV, RUSSIA"
    fit(SANS10B, lab, cw - 34, "sarov label")
    d.text((x + 28, y + 6), lab, font=SANS10B, fill=WHITE)
    # smoke circles, lowered clear of the label
    for sx, sy, r in ((x + 40, y + 40, 9), (x + 70, y + 34, 11),
                      (x + 105, y + 42, 8), (x + 150, y + 36, 10)):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(140, 140, 150))
    # flames
    d.polygon([(x + 55, y + ch - 8), (x + 70, y + 38), (x + 85, y + ch - 8)],
              fill=(230, 120, 20))
    d.polygon([(x + 70, y + ch - 8), (x + 80, y + 48), (x + 92, y + ch - 8)],
              fill=(250, 210, 60))
    # building + windows
    d.rectangle([x + 8, y + 52, x + cw - 8, y + ch - 8], fill=(110, 110, 120))
    for wx in range(7):
        d.rectangle([x + 16 + wx * 24, y + 56, x + 30 + wx * 24, y + 64],
                    fill=(240, 210, 80))


def scene_spicejet(d, x, y, cw, ch):
    d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=(215, 232, 240))
    d.ellipse([x + 10, y + 6, x + 34, y + 30], fill=(240, 200, 60))
    # plane: fuselage + wing + tail
    d.polygon([(x + 20, y + 30), (x + 150, y + 30), (x + 168, y + 38),
               (x + 150, y + 44), (x + 20, y + 44)], fill=WHITE)
    d.rectangle([x + 20, y + 37, x + 150, y + 41], fill=RED)
    for wx in range(6):
        d.rectangle([x + 40 + wx * 14, y + 32, x + 48 + wx * 14, y + 36],
                    fill=NAVY)
    d.polygon([(x + 150, y + 30), (x + 162, y + 14), (x + 170, y + 14),
               (x + 162, y + 32)], fill=RED)
    d.polygon([(x + 80, y + 44), (x + 100, y + 58), (x + 110, y + 44)],
              fill=(200, 200, 210))
    # no-entry circle
    nx, ny = x + cw - 26, y + ch - 22
    d.ellipse([nx - 11, ny - 11, nx + 11, ny + 11], fill=WHITE, outline=RED,
              width=3)
    d.line([nx - 8, ny + 8, nx + 8, ny - 8], fill=RED, width=3)
    d.rectangle([x, y + ch - 10, x + cw - 1, y + ch - 1], fill=(160, 160, 160))


def scene_doha(d, x, y, cw, ch):
    d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=(232, 214, 178))
    d.ellipse([x + 8, y + 6, x + 32, y + 30], fill=(240, 200, 60))
    # towers
    for tx, th, c in ((x + 16, 34, (120, 80, 140)),
                      (x + 52, 48, (100, 100, 110)),
                      (x + 92, 28, (140, 110, 160))):
        d.rectangle([tx, y + ch - 14 - th, tx + 28, y + ch - 14], fill=c)
        for wy in range(3):
            d.rectangle([tx + 5, y + ch - 12 - th + wy * 12,
                         tx + 11, y + ch - 6 - th + wy * 12],
                        fill=(240, 210, 80))
    # white building + blue dome
    bx = x + 130
    d.rectangle([bx, y + 44, bx + 56, y + ch - 14], fill=WHITE, outline=INK,
                width=1)
    d.pieslice([bx + 14, y + 28, bx + 42, y + 48], 180, 360, fill=(60, 110, 200))
    d.rectangle([bx, y + 56, bx + 56, y + 60], fill=(60, 110, 200))


def scene_sydney(d, x, y, cw, ch):
    d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=(245, 200, 130))
    d.ellipse([x + 14, y + 6, x + 50, y + 42], fill=(240, 120, 40))
    # thermometer
    tx = x + 90
    d.rounded_rectangle([tx, y + 10, tx + 12, y + 52], radius=6,
                        fill=WHITE, outline=INK, width=1)
    d.ellipse([tx - 3, y + 48, tx + 15, y + 64], fill=RED)
    d.rectangle([tx + 4, y + 16, tx + 8, y + 50], fill=RED)
    # gum tree silhouette
    d.rectangle([x + 68, y + 34, x + 74, y + 62], fill=(90, 60, 30))
    d.ellipse([x + 58, y + 14, x + 88, y + 38], fill=(60, 100, 50))
    # FIRE BAN sign
    sx = x + cw - 62
    d.rectangle([sx, y + 30, sx + 54, y + 52], fill=WHITE, outline=RED,
                width=2)
    fb = "FIRE BAN"
    fit(SANS9B, fb, 50, "fire ban sign")
    d.text((sx + 27 - w(SANS9B, fb) / 2, y + 37), fb, font=SANS9B, fill=RED)
    d.rectangle([x, y + ch - 8, x + cw - 1, y + ch - 1], fill=(190, 160, 90))


def scene_chess(d, x, y, cw, ch):
    d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=(30, 110, 60))
    bx, by = x + 60, y + 2
    cell = 8
    for r in range(8):
        for c in range(8):
            col = (240, 230, 210) if (r + c) % 2 == 0 else (60, 50, 40)
            d.rectangle([bx + c * cell, by + r * cell,
                         bx + (c + 1) * cell, by + (r + 1) * cell], fill=col)
    # white king + black queen
    d.ellipse([bx + 16, by + 16, bx + 30, by + 30], fill=WHITE, outline=INK,
              width=1)
    d.text((bx + 19, by + 17), "+", font=SANS11B, fill=INK)
    d.ellipse([bx + 36, by + 36, bx + 50, by + 50], fill=INK, outline=WHITE,
              width=1)
    d.text((bx + 40, by + 37), "Q", font=SANS9B, fill=WHITE)


def scene_rbi(d, x, y, cw, ch):
    d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=(225, 215, 190))
    bx = x + 52
    d.polygon([(bx, y + 20), (bx + 45, y + 6), (bx + 90, y + 20)],
              fill=(150, 130, 100))
    for cx in range(4):
        d.rectangle([bx + 8 + cx * 22, y + 22, bx + 16 + cx * 22, y + 48],
                    fill=(200, 185, 150), outline=(120, 100, 70), width=1)
    d.rectangle([bx - 4, y + 48, bx + 94, y + 56], fill=(150, 130, 100))
    pct = "6%"
    fit(SANS13B, pct, 60, "rbi 6pct")
    d.text((bx + 45 - w(SANS13B, pct) / 2, y + 26), pct, font=SANS13B,
           fill=NAVY)


def scene_p256(d, x, y, cw, ch):
    d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=(220, 228, 240))
    d.rectangle([x + 24, y + 10, x + 120, y + 58], fill=WHITE, outline=INK,
                width=1)
    d.rectangle([x + 24, y + 10, x + 120, y + 22], fill=(60, 110, 200))
    for cx in range(3):
        d.ellipse([x + 30 + cx * 10, y + 14, x + 35 + cx * 10, y + 19],
                  fill=WHITE)
    # padlock with red slash
    px, py = x + 72, y + 42
    d.rectangle([px - 14, py - 2, px + 14, py + 14], fill=(60, 60, 70))
    d.arc([px - 9, py - 14, px + 9, py + 2], 180, 360, fill=(60, 60, 70),
          width=3)
    d.ellipse([px - 20, py - 16, px + 20, py + 20], outline=RED, width=4)
    d.line([px - 14, py + 14, px + 14, py - 14], fill=RED, width=4)


def scene_gaza(d, x, y, cw, ch):
    d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=(170, 175, 185))
    for rx in range(8):
        d.line([x + 12 + rx * 22, y + 4, x + 4 + rx * 22, y + 26],
               fill=(120, 130, 145), width=2)
    # two tents in flood water
    for tx in (x + 30, x + 105):
        d.polygon([(tx, y + 52), (tx + 28, y + 28), (tx + 56, y + 52)],
                  fill=(210, 200, 170), outline=(90, 80, 60), width=1)
        d.rectangle([tx + 22, y + 44, tx + 34, y + 52], fill=(90, 80, 60))
    d.rectangle([x, y + 52, x + cw - 1, y + ch - 1], fill=(70, 120, 180))
    d.arc([x + 20, y + 54, x + 60, y + 64], 0, 180, fill=WHITE, width=2)
    d.arc([x + 110, y + 56, x + 150, y + 66], 0, 180, fill=WHITE, width=2)


def scene_cheetah(d, x, y, cw, ch):
    d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=(240, 215, 150))
    d.ellipse([x + 10, y + 6, x + 34, y + 30], fill=(240, 200, 60))
    # cheetah body + head + tail arc
    d.ellipse([x + 55, y + 34, x + 120, y + 54], fill=(220, 170, 90))
    d.ellipse([x + 112, y + 24, x + 136, y + 44], fill=(220, 170, 90))
    d.polygon([(x + 128, y + 26), (x + 134, y + 18), (x + 138, y + 28)],
              fill=(220, 170, 90))
    d.arc([x + 40, y + 22, x + 70, y + 48], 90, 270, fill=(220, 170, 90),
          width=5)
    for sx, sy in ((x + 70, y + 40), (x + 85, y + 46), (x + 100, y + 38),
                   (x + 118, y + 32), (x + 90, y + 52)):
        d.ellipse([sx, sy, sx + 4, sy + 4], fill=INK)
    for lx in (x + 62, x + 105):
        d.rectangle([lx, y + 50, lx + 5, y + 62], fill=(220, 170, 90))
    # three small cubs
    for cx in (x + 140, x + 158, x + 174):
        d.ellipse([cx, y + 46, cx + 14, y + 56], fill=(220, 170, 90))
        d.ellipse([cx + 10, y + 40, cx + 20, y + 48], fill=(220, 170, 90))
    d.rectangle([x, y + ch - 6, x + cw - 1, y + ch - 1], fill=(190, 160, 90))


def scene_tunisia(d, x, y, cw, ch):
    d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=(150, 160, 175))
    # small boat
    bx, by = x + 70, y + 30
    d.polygon([(bx, by), (bx + 54, by), (bx + 44, by + 14), (bx + 10, by + 14)],
              fill=(120, 80, 50))
    d.line([bx + 27, by, bx + 27, by - 18], fill=(90, 60, 40), width=2)
    d.polygon([(bx + 28, by - 18), (bx + 44, by - 2), (bx + 28, by - 2)],
              fill=(220, 210, 190))
    d.rectangle([x, y + 46, x + cw - 1, y + ch - 1], fill=(70, 110, 150))
    for wx in range(4):
        d.arc([x + 8 + wx * 48, y + 50, x + 44 + wx * 48, y + 62], 0, 180,
              fill=WHITE, width=2)
        d.arc([x + 20 + wx * 48, y + 58, x + 56 + wx * 48, y + 68], 0, 180,
              fill=WHITE, width=2)


SCENES = {1: scene_gambia, 2: scene_reko, 3: scene_forthood,
          4: scene_sarov, 5: scene_spicejet, 6: scene_doha,
          7: scene_sydney, 8: scene_chess, 9: scene_rbi,
          10: scene_p256, 11: scene_gaza, 12: scene_cheetah,
          13: scene_tunisia}

HERO_TAGS = {2: "HOSTAGES", 3: "1ST IN 65 YRS"}
MID_TAGS = {4: "5 KILLED", 5: "6-DAY HALT", 6: "24TH FORUM", 7: "40°C",
            8: "5.5–3.5", 9: "6%", 10: "DROPPED", 11: "FLOODED",
            12: "4 CUBS", 13: "23 DEAD"}

HEROES = [
    dict(n=1, kicker="THE GAMBIA • ELECTION",
         headline="Gambia votes on a third term",
         deck="Over 1.1m voters pick among seven candidates; polls run "
              "08:00–17:00, marbles in drums.",
         why="A third-term test for the region.",
         source="IEC · Reuters", pill="CONFIRMED"),
    dict(n=2, kicker="PAKISTAN • SECURITY",
         headline="Hostages seized at Reko Diq mine",
         deck="Militants storm Barrick's copper-gold camp in "
              "Balochistan; foreigners among the hostages. Rescue "
              "operation under way.",
         why="A giant untapped copper-gold deposit.",
         source="Reuters · CNN", pill="CONFIRMED"),
    dict(n=3, kicker="UNITED STATES • JUSTICE",
         headline="Firing squad execution set for today",
         deck="Supreme Court clears the way for Nidal Hasan's "
              "execution at Fort Hood — the military's first in "
              "65 years.",
         why="First military execution in 65 years.",
         source="Reuters · CNN", pill="CONFIRMED"),
]

MIDS = [
    dict(n=4, kicker="RUSSIA • BLAST",
         headline="Five killed at Sarov arms centre",
         deck="Gunpowder charge detonates at the secretive research "
              "city.",
         source="Reuters · WSJ", pill="CONFIRMED"),
    dict(n=5, kicker="INDIA • AVIATION",
         headline="SpiceJet grounds scheduled flights",
         deck="Halts scheduled flights 5–10 Dec; restart due 11 Dec.",
         source="Reuters · PTI", pill="CONFIRMED"),
    dict(n=6, kicker="QATAR • DIPLOMACY",
         headline="Doha Forum opens its 24th edition",
         deck="6,750 delegates from 126 nations gather in Doha.",
         source="QNA · Doha Forum", pill="OFFICIAL"),
    dict(n=7, kicker="AUSTRALIA • WEATHER",
         headline="Sydney cools after 40° heat",
         deck="Fire bans hold; cooler air arrives after the 40°C peak.",
         source="BoM · NSW RFS", pill="OFFICIAL"),
    dict(n=8, kicker="CHESS • WORLD TITLE",
         headline="Sindarov leads Gukesh 5.5–3.5",
         deck="Game 9 drawn in 41 moves; rest day before play resumes.",
         source="The Hindu · FIDE", pill="CONFIRMED"),
    dict(n=9, kicker="INDIA • ECONOMY",
         headline="RBI lifts repo rate to 6%",
         deck="Repo rate up 50bp to 6%, the biggest hike since Sep 2022.",
         source="The Hindu · WSJ", pill="CONFIRMED"),
    dict(n=10, kicker="WORLD • TECHNOLOGY",
         headline="Browsers drop P-256 standard",
         deck="Google and Mozilla move away after the NSA's AI warning.",
         source="Reuters", pill="REPORTED"),
    dict(n=11, kicker="GAZA • HUMANITARIAN",
         headline="Rain floods Gaza camps",
         deck="Torrential winter rain floods camps for displaced "
              "families.",
         source="Al Jazeera", pill="REPORTED"),
    dict(n=12, kicker="INDIA • WILDLIFE",
         headline="Four cubs born at Kuno",
         deck="A Botswana-born cheetah gives birth to four cubs at "
              "Kuno.",
         source="Jagran Josh", pill="REPORTED"),
    dict(n=13, kicker="TUNISIA • MIGRATION",
         headline="23 migrants die off Tunisia",
         deck="At least 23 die as a boat sinks off the Tunisian coast.",
         source="Reuters", pill="REPORTED"),
]

BRIEFS = [
    (14, "BOLIVIA", "Diesel strike enters day six."),
    (15, "VENEZUELA", "González joins Machado at Coromoto."),
    (16, "MELONI", "Opens Atreju festival in Rome."),
    (17, "UEFA", "Eight second legs decide Brazil 2027."),
    (18, "UKRAINE POWER", "All-day cuts in most regions."),
    (19, "US JOBS", "Jobs lost in Nov; jobless 4%."),
    (20, "NVIDIA", "Huang testimony out; hearing 10 Dec."),
    (21, "GERMANY", "Summons envoy over embassy hit."),
    (22, "LEBANON", "Grenade wounds 3 soldiers."),
    (23, "VANCE", "Iran outreach with Gulf states."),
    (24, "G20", "Trump: Putin to skip Florida."),
    (25, "SYRIA", "Won't pay Assad-era debts."),
    (26, "BOLTON", "Ex-adviser jailed 6 months."),
    (27, "MADAGASCAR", "Warrant for ex-president."),
    (28, "INDIA POLITICS", "Quota, delimitation bills pass."),
    (29, "HORN AID", "UN seeks $2.8bn for hunger."),
    (30, "BANGLADESH AID", "ADB gives $350m for schools."),
    (31, "EL NIÑO", "WMO: may run into 2027."),
    (32, "BITCOIN", "Below $50,000; worst week since 2022."),
]

STATS = [("GAMBIA VOTERS", "1,146,474", "1"),
         ("SPICEJET HALT", "6 days", "5"),
         ("SYDNEY HEAT", "40°C", "7"),
         ("ZNPP BLACKOUT", "28th", "18"),
         ("FORT HOOD", "65 yrs", "3"),
         ("DOHA FORUM", "24th", "6")]

BEATS = [("00:37", "Grenade wounds soldiers"),
         ("08:00", "Gambia polls open"),
         ("MIDDAY", "Doha Forum opens"),
         ("17:00", "Gambia polls close"),
         ("17:30", "England v Ukraine"),
         ("19:00", "Fort Hood execution due")]

PINS = [(1, "Gambia", 338, 744), (2, "Reko Diq", 448, 722),
        (3, "Fort Hood", 110, 716), (4, "Sarov", 470, 708),
        (5, "New Delhi", 478, 736), (6, "Doha", 436, 740),
        (7, "Sydney", 585, 768), (11, "Gaza", 406, 722),
        (13, "Tunisia", 368, 728), (14, "La Paz", 185, 752),
        (15, "Guanare", 175, 736), (16, "Rome", 382, 716),
        (17, "Wembley", 340, 708), (31, "Geneva", 362, 714)]


def render():
    # no-duplication assert: pictured 1-13, briefs 14-32, disjoint
    pictured = {c["n"] for c in HEROES + MIDS}
    briefed = {n for n, _, _ in BRIEFS}
    assert pictured == set(range(1, 14)), f"pictured != 1..13: {pictured}"
    assert briefed == set(range(14, 33)), f"briefs != 14..32: {briefed}"
    assert not (pictured & briefed), "duplication: pictured ∩ briefs"

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead 0-76
    d.rectangle([0, 0, W - 1, 75], fill=NAVY)
    d.text((10, 9), "THE WORLD TODAY", font=SANS15B, fill=GOLD)
    right = "32 STORIES • 9 REGIONS"
    fit(SANS14B, right, 400, "masthead right")
    d.text((W - 10 - w(SANS14B, right), 9), right, font=SANS14B, fill=WHITE)
    title = "SATURDAY 5 DECEMBER 2026"
    fit(SERIF40, title, 1004, "masthead title")
    d.text(((W - w(SERIF40, title)) / 2, 20), title, font=SERIF40,
           fill=WHITE)
    sub = ("Gambians vote for president • Ukraine cuts power all day • "
           "Fort Hood execution due • SpiceJet grounds its fleet")
    fit(SANS13, sub, 1004, "masthead subline")
    d.text(((W - w(SANS13, sub)) / 2, 63), sub, font=SANS13, fill=GOLD)
    d.rectangle([0, 76, W - 1, 78], fill=GOLD)

    # ---- numbers strip 79-112 (OWN row)
    for i, (label, value, ref) in enumerate(STATS):
        cx = 2 + i * 170
        fit(SANS11B, label, 162, f"stat label {label}")
        d.text((cx + 8, 81), label, font=SANS11B, fill=RED)
        fit(SERIF18, value, 150, f"stat value {value}")
        d.text((cx + 8, 94), value, font=SERIF18, fill=INK)
        rx = cx + 8 + w(SERIF18, value) + 3
        d.text((rx, 92), ref, font=SANS8B, fill=RED)
        assert rx + w(SANS8B, ref) <= cx + 168, f"stat {label} overflows cell"
        if i:
            d.line([cx, 82, cx, 110], fill=BORDER, width=1)

    # ---- timeline 112-136 navy (OWN row, separate from numbers strip)
    d.rectangle([0, 112, W - 1, 135], fill=NAVY)
    d.text((10, 113), "THE DAY IN UTC", font=SANS12B, fill=GOLD)
    slot = (1014 - 130) // 6
    for i, (t, label) in enumerate(BEATS):
        bx = 130 + i * slot
        fit(SANS12B, t, slot - 6, f"beat time {t}")
        d.text((bx, 113), t, font=SANS12B, fill=GOLD)
        fit(SANS10, label, slot - 6, f"beat label {label}")
        d.text((bx, 123), label, font=SANS10, fill=WHITE)

    # ---- heroes 136-366
    for i, c in enumerate(HEROES):
        x = 10 + i * 338
        card_frame(d, x, 136, 326, 230)
        SCENES[c["n"]](d, x + 1, 137, 324, 110)
        badge(d, x + 6, 141, c["n"], 11)
        if c["n"] in HERO_TAGS:
            tag(d, x + 320, 141, HERO_TAGS[c["n"]])
        d.text((x + 10, 252), c["kicker"], font=SANS11B, fill=RED)
        fit(SERIF19, c["headline"], 306, f"hero {c['n']} headline")
        d.text((x + 10, 267), c["headline"], font=SERIF19, fill=INK)
        lines = wrap(SANS13, c["deck"], 306, 3, f"hero {c['n']} deck")
        for j, line in enumerate(lines):
            d.text((x + 10, 291 + j * 14), line, font=SANS13, fill=INK)
        why_full = "WHY IT MATTERS: " + c["why"]
        lw = w(SANS11B, "WHY IT MATTERS: ") + w(SANS11, c["why"])
        assert lw <= 306, f"hero {c['n']} why too wide: {lw:.1f}"
        d.text((x + 10, 335), "WHY IT MATTERS: ", font=SANS11B, fill=RED)
        d.text((x + 10 + w(SANS11B, "WHY IT MATTERS: "), 335), c["why"],
               font=SANS11, fill=INK)
        fit(SANS9, c["source"], 200, f"hero {c['n']} source")
        d.text((x + 10, 351), c["source"], font=SANS9, fill=MUTED)
        pill(d, x + 316, 349, c["pill"], SANS9B, PILL_FILL[c["pill"]])

    # ---- mids, two rows of five
    for row, cards in enumerate((MIDS[:5], MIDS[5:])):
        top = 372 + row * 152
        for j, c in enumerate(cards):
            x = 12 + j * 202
            card_frame(d, x, top, 194, 146)
            SCENES[c["n"]](d, x + 1, top + 1, 192, 68)
            badge(d, x + 5, top + 5, c["n"], 10)
            tag(d, x + 189, top + 5, MID_TAGS[c["n"]])
            ty = top + 69
            d.text((x + 8, ty + 2), c["kicker"], font=SANS10B, fill=RED)
            hlines = wrap(SERIF14, c["headline"], 178, 2,
                          f"mid {c['n']} headline")
            for k, line in enumerate(hlines):
                d.text((x + 8, ty + 12 + k * 14), line, font=SERIF14,
                       fill=INK)
            dlines = wrap(SANS11, c["deck"], 178, 2, f"mid {c['n']} deck")
            for k, line in enumerate(dlines):
                d.text((x + 8, ty + 41 + k * 11), line, font=SANS11,
                       fill=INK)
            fit(SANS9, c["source"], 105, f"mid {c['n']} source")
            d.text((x + 8, ty + 65), c["source"], font=SANS9, fill=MUTED)
            pill(d, x + 186, ty + 59, c["pill"], SANS85B,
                 PILL_FILL[c["pill"]], height=13)

    # ---- map 676-788
    d.text((10, 680), "WHERE IT HAPPENED — PINS ARE STORY NUMBERS",
           font=SANS13B, fill=RED)
    mx0, my0, mx1, my1 = 12, 698, 640, 788
    d.rectangle([mx0, my0, mx1, my1], fill=(205, 225, 240),
                outline=BORDER, width=1)
    # schematic continents (tan polygons)
    d.polygon([(28, 708), (150, 702), (178, 716), (160, 748), (90, 760),
               (40, 746), (22, 724)], fill=TAN)  # N America
    d.polygon([(158, 730), (225, 728), (228, 766), (200, 784), (168, 772),
               (152, 746)], fill=TAN)  # S America
    d.polygon([(332, 704), (396, 700), (402, 716), (370, 724), (336, 716)],
              fill=TAN)  # Europe
    d.polygon([(336, 724), (420, 720), (428, 746), (400, 780), (352, 778),
               (332, 748)], fill=TAN)  # Africa
    d.polygon([(420, 702), (620, 700), (628, 720), (600, 758), (520, 764),
               (450, 750), (424, 720)], fill=TAN)  # Asia
    d.polygon([(545, 758), (606, 754), (612, 774), (580, 782), (548, 774)],
              fill=TAN)  # Australia
    for n, name, px, py in PINS:
        assert mx0 + 10 <= px <= mx1 - 10 and my0 + 10 <= py <= my1 - 10, \
            f"pin {n} outside map"
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=WHITE, width=1)
        t = str(n)
        d.text((px - w(SANS9B, t) / 2, py - 6), t, font=SANS9B, fill=WHITE)
    key_cols = [[(1, "Gambia"), (2, "Reko Diq"), (3, "Fort Hood"),
                 (4, "Sarov"), (5, "New Delhi")],
                [(6, "Doha"), (7, "Sydney"), (11, "Gaza"), (13, "Tunisia"),
                 (14, "La Paz")],
                [(15, "Guanare"), (16, "Rome"), (17, "Wembley"),
                 (31, "Geneva")]]
    for ci, col in enumerate(key_cols):
        kx = 652 + ci * 120
        for ri, (n, name) in enumerate(col):
            ky = 704 + ri * 16
            d.text((kx, ky), str(n), font=SANS10B, fill=RED)
            fit(SANS10, name, 100, f"map key {name}")
            d.text((kx + 20, ky), name, font=SANS10, fill=INK)

    # ---- briefs 794-956
    d.text((10, 798), "ALSO TODAY — 19 MORE STORIES", font=SANS13B,
           fill=RED)
    d.line([10, 814, 1014, 814], fill=BORDER, width=1)
    cols = [BRIEFS[0:7], BRIEFS[7:13], BRIEFS[13:19]]
    for ci, col in enumerate(cols):
        bx = 10 + ci * 338
        for ri, (n, tag_, text) in enumerate(col):
            by = 822 + ri * 19
            head = f"{n}. {tag_} "
            fit(SANS13B, head, 326, f"brief {n} head")
            assert w(SANS13B, head) + w(SANS13, text) <= 326, \
                f"brief {n} too wide"
            d.text((bx, by), head, font=SANS13B, fill=RED)
            d.text((bx + w(SANS13B, head), by), text, font=SANS13,
                   fill=INK)

    # ---- footer 956-1024 navy
    d.rectangle([0, 956, W - 1, H - 1], fill=NAVY)
    ft = "DATE CHECK — WHAT WAS LEFT OUT, AND WHY"
    fit(SANS13B, ft, 1004, "footer title")
    d.text(((W - w(SANS13B, ft)) / 2, 962), ft, font=SANS13B, fill=GOLD)
    l1 = ("Seized-oil-tanker ruling: left out — could not verify in "
          "time. Kyiv embassy strike (2 Dec) counts only via its 4 Dec "
          "follow-up. Sydney's 40°C peak was 4 Dec; relief arrives 5 Dec.")
    fit(SANS12, l1, 1004, "footer L1")
    d.text(((W - w(SANS12, l1)) / 2, 977), l1, font=SANS12, fill=WHITE)
    l2 = ("Fort Hood execution is SCHEDULED for 1 p.m. CT — not yet "
          "carried out.")
    fit(SANS12, l2, 1004, "footer L2")
    d.text(((W - w(SANS12, l2)) / 2, 990), l2, font=SANS12, fill=WHITE)
    l3 = ("Scenes are drawn illustrations, not photos. CONFIRMED 2+ "
          "outlets · OFFICIAL govt/agency · REPORTED single source.")
    fit(SANS11, l3, 1004, "footer L3")
    d.text(((W - w(SANS11, l3)) / 2, 1003), l3, font=SANS11,
           fill=(170, 175, 190))

    return img


def main():
    img = render()
    assert img.size == (W, H)
    img.save("entry.png", format="PNG")
    print("wrote entry.png")


if __name__ == "__main__":
    main()
