"""Render the 5 December 2026 front page, v3 (Pillow, deterministic).

v3 H3: lead-hierarchy rebuild on v2's numbered date-first system.
Same 34 verified stories, same giant-date masthead, same numbered
story system — but re-cut the way both pages above the bar do it:
3 BIG leads (1-3) + 10 smaller pictured mid-cards (4-13) in 2 rows
of 5, each with its own drawn scene, a one-line WHY IT MATTERS and a
status badge; WHY IT MATTERS + badge on ALL 13 cards; numbers strip
led by a human number; a dedicated timeline band; briefs re-cut to
21 stories (14-34); map re-pinned to story numbers 1-13. Drawn from
the verified stories in stories.md; no new facts. Words are ours —
no headline, deck, or brief line copied from the #1 / #50 pages.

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

GREEN = (34, 139, 60)      # CONFIRMED
BLUE = (30, 90, 170)       # OFFICIAL
AMBER = (176, 120, 16)     # REPORTED
PURPLE = (110, 60, 150)    # TODAY
BADGE_FILL = {"CONFIRMED": GREEN, "OFFICIAL": BLUE,
              "REPORTED": AMBER, "TODAY": PURPLE}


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


def wrap_wim(draw, text, f, first_w, rest_w):
    """Wrap WHY IT MATTERS text: first line shares width with the
    bold 'WHY IT MATTERS — ' prefix, later lines take full width."""
    prefix = "WHY IT MATTERS — "
    pf = font(SANS_B, 10)
    pw = draw.textlength(prefix, font=pf)
    words = text.split()
    lines, cur, avail = [], "", first_w - pw
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=f) <= avail:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
            avail = rest_w
    if cur:
        lines.append(cur)
    return prefix, lines


def draw_wim(draw, x, y, text, f, max_w):
    """Draw WHY IT MATTERS block; returns lines used. First line
    carries the bold red prefix, following lines are plain ink."""
    prefix, lines = wrap_wim(draw, text, f, max_w, max_w)
    pf = font(SANS_B, 10)
    pw = draw.textlength(prefix, font=pf)
    for i, line in enumerate(lines):
        if i == 0:
            draw.text((x, y), prefix, font=pf, fill=RED)
            draw.text((x + pw, y), line, font=f, fill=INK)
        else:
            draw.text((x, y + i * 12), line, font=f, fill=INK)
    return len(lines)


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


def status_pill(d, x_right, y, label, size=9):
    """Small status pill, right-aligned at x_right (kicker row)."""
    f = font(SANS_B, size)
    tw = d.textlength(label, font=f)
    w = tw + 12
    d.rounded_rectangle([x_right - w, y, x_right, y + 15], 7,
                        fill=BADGE_FILL[label])
    d.text((x_right - w + 6, y + 2), label, font=f, fill=(255, 255, 255))
    return w


# ---------------------------------------------------------------- scenes
# Lead scenes (v2, unchanged). Mid scenes are compact variants drawn
# for ~192x50 boxes; labels start at x+34, clear of the number badge.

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
    d.rectangle([x + 150, y + 68, x + w - 16, y + h - 6], fill=(190, 180, 160))
    d.rectangle([x + 162, y + 80, x + w - 28, y + h - 6], fill=(120, 110, 95))
    d.text((x + 168, y + 82), "FORT HOOD", font=font(SANS_B, 14), fill=(240, 235, 220))
    d.text((x + 168, y + 98), "TEXAS", font=font(SANS_B, 11), fill=(220, 215, 200))
    # clock badge
    cx, cy, r = x + w - 52, y + 40, 26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
              outline=(30, 30, 30), width=2)
    d.line([cx, cy, cx, cy - 16], fill=(30, 30, 30), width=2)
    d.line([cx, cy, cx + 11, cy + 6], fill=(30, 30, 30), width=2)
    f = font(SANS_B, 13)
    d.text((x + 8, y + h - 24), "1 P.M. CT", font=f, fill=(20, 30, 55))


# ---- compact mid-card scenes (192x48) ----

def scene_sarov_s(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 58, 74))
    d.rectangle([x + 30, y + 30, x + w - 30, y + h - 4], fill=(120, 124, 132))
    d.rectangle([x + 30, y + 30, x + w - 30, y + 36], fill=(90, 94, 104))
    for wx in range(x + 40, x + w - 40, 22):
        d.rectangle([wx, y + 38, wx + 11, y + 44], fill=(250, 220, 90))
    cx, cy = x + w // 2, y + 26
    d.polygon([(cx - 26, cy + 8), (cx - 16, cy - 8), (cx - 7, cy + 4),
               (cx, cy - 14), (cx + 7, cy + 4), (cx + 16, cy - 8),
               (cx + 26, cy + 8)], fill=(240, 120, 30))
    d.polygon([(cx - 13, cy + 8), (cx - 6, cy - 2), (cx, cy + 6),
               (cx + 6, cy - 2), (cx + 13, cy + 8)], fill=(250, 200, 60))
    d.ellipse([cx - 34, cy - 18, cx - 12, cy - 4], fill=(200, 200, 200))
    d.ellipse([cx + 8, cy - 22, cx + 34, cy - 6], fill=(180, 180, 180))


def scene_rbi_s(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 228, 200))
    d.polygon([(x + 24, y + 22), (x + w // 2, y + 12), (x + w - 24, y + 22)],
              fill=(150, 40, 40))
    d.rectangle([x + 28, y + 22, x + w - 28, y + 34], fill=(210, 190, 150))
    for i in range(5):
        cx = x + 44 + i * ((w - 88) // 4)
        d.rectangle([cx - 5, y + 25, cx + 5, y + 33], fill=(245, 240, 225))
    d.rectangle([x + 24, y + 33, x + w - 24, y + 37], fill=(150, 40, 40))
    f = font(SERIF_B, 13)
    s = "6%"
    tw = d.textlength(s, font=f)
    d.text((x + (w - tw) / 2, y + 34), s, font=f, fill=(150, 40, 40))


def scene_crypto_s(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 36, 52))
    d.rectangle([x + 12, y + 6, x + w - 12, y + h - 6], fill=(240, 242, 245),
                outline=(120, 130, 140), width=2)
    d.rectangle([x + 12, y + 6, x + w - 12, y + 20], fill=(200, 208, 216))
    for i, c in enumerate([(205, 60, 50), (230, 180, 60), (70, 170, 90)]):
        d.ellipse([x + 44 + i * 14, y + 10, x + 54 + i * 14, y + 18], fill=c)
    lx, ly = x + w // 2 - 12, y + 18
    d.arc([lx, ly, lx + 24, ly + 18], 180, 360, fill=(40, 60, 90), width=3)
    d.line([lx + 19, ly + 4, lx + 24, ly + 10], fill=(205, 60, 50), width=2)
    d.rounded_rectangle([lx - 3, ly + 14, lx + 27, ly + 28], 4, fill=(40, 60, 90))
    d.ellipse([lx + 8, ly + 19, lx + 16, ly + 27], fill=(250, 210, 90))


def scene_jobs_s(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(150, 170, 195))
    # office block, centre-left
    d.rectangle([x + 34, y + 10, x + 108, y + h - 4], fill=(90, 105, 130))
    for wy in range(y + 16, y + h - 8, 10):
        for wx in (x + 42, x + 60, x + 78, x + 92):
            d.rectangle([wx, wy, wx + 9, wy + 5], fill=(250, 220, 90))
    # signboard, right: small down arrow + the 4% jobless rate
    d.rectangle([x + 118, y + 8, x + 182, y + h - 6], fill=(245, 242, 235),
                outline=(120, 110, 95), width=2)
    ax, ay = x + 126, y + 12
    d.polygon([(ax, ay), (ax + 16, ay), (ax + 16, ay + 10), (ax + 23, ay + 10),
               (ax + 8, ay + 24), (ax - 7, ay + 10), (ax, ay + 10)],
              fill=(205, 60, 50))
    f = font(SANS_B, 14)
    d.text((x + 152, y + 16), "4%", font=f, fill=(150, 30, 30))


def scene_nvidia_s(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 60, 34))
    # circuit traces
    for ty in (y + 10, y + h - 12):
        d.line([x + 8, ty, x + w - 8, ty], fill=(60, 140, 80), width=2)
    for tx in (x + 16, x + w - 16):
        d.line([tx, y + 8, tx, y + h - 8], fill=(60, 140, 80), width=2)
    # AI chip, centre
    cx0, cy0 = x + w // 2 - 26, y + 8
    d.rectangle([cx0 - 8, cy0, cx0 + 60, cy0 + 34], fill=(30, 90, 50))
    d.rectangle([cx0, cy0 + 4, cx0 + 52, cy0 + 30], fill=(120, 200, 90))
    for px in range(cx0, cx0 + 53, 9):
        d.line([px, cy0, px, cy0 - 6], fill=(220, 190, 80), width=2)
        d.line([px, cy0 + 34, px, cy0 + 40], fill=(220, 190, 80), width=2)
    f = font(SANS_B, 13)
    centre(d, cx0, cx0 + 52, cy0 + 10, "AI", f, (20, 50, 25))


def scene_kyiv_s(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 80, 110))
    d.ellipse([x + w - 40, y + 6, x + w - 12, y + 30], fill=(245, 220, 140))
    # embassy block
    d.rectangle([x + 34, y + 18, x + 130, y + h - 4], fill=(200, 195, 180))
    d.rectangle([x + 34, y + 18, x + 130, y + 24], fill=(150, 40, 40))
    for wx in range(x + 42, x + 126, 18):
        d.rectangle([wx, y + 28, wx + 10, y + 40], fill=(60, 70, 95))
    # German flag on a pole
    d.line([x + 140, y + 8, x + 140, y + h - 4], fill=(50, 50, 50), width=2)
    d.rectangle([x + 140, y + 10, x + 172, y + 16], fill=(20, 20, 20))
    d.rectangle([x + 140, y + 16, x + 172, y + 22], fill=(200, 40, 40))
    d.rectangle([x + 140, y + 22, x + 172, y + 28], fill=(230, 190, 60))
    # small drone silhouette, upper right
    dx, dy = x + w - 62, y + 8
    d.ellipse([dx - 8, dy, dx + 8, dy + 6], fill=(25, 25, 30))
    d.line([dx - 14, dy + 2, dx + 14, dy + 2], fill=(25, 25, 30), width=2)
    d.ellipse([dx - 16, dy - 2, dx - 10, dy + 2], fill=(25, 25, 30))
    d.ellipse([dx + 10, dy - 2, dx + 16, dy + 2], fill=(25, 25, 30))


def scene_gaza_s(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(140, 150, 165))
    # rain streaks
    for rx in range(x + 8, x + w - 8, 14):
        d.line([rx, y + 4, rx - 4, y + 18], fill=(210, 220, 235), width=2)
    # tents
    for tx, tw in [(44, 44), (100, 52), (156, 40)]:
        d.polygon([(x + tx, y + h - 8), (x + tx + tw // 2, y + 20),
                   (x + tx + tw, y + h - 8)], fill=(190, 175, 140))
        d.line([x + tx + tw // 2, y + 20, x + tx + tw // 2, y + h - 8],
               fill=(120, 100, 70), width=2)
    # flood puddle
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(90, 120, 150))


def scene_lebanon_s(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 180, 150))
    # street facades
    d.rectangle([x + 34, y + 14, x + 92, y + h - 4], fill=(150, 130, 110))
    d.rectangle([x + 100, y + 20, x + 158, y + h - 4], fill=(170, 150, 125))
    for wx in range(x + 42, x + 90, 16):
        d.rectangle([wx, y + 20, wx + 9, y + 30], fill=(60, 55, 50))
    for wx in range(x + 108, x + 152, 16):
        d.rectangle([wx, y + 26, wx + 9, y + 36], fill=(60, 55, 50))
    # flash burst, right
    cx, cy = x + w - 28, y + 22
    d.polygon([(cx - 16, cy), (cx - 5, cy - 5), (cx, cy - 16), (cx + 5, cy - 5),
               (cx + 16, cy), (cx + 5, cy + 5), (cx, cy + 16), (cx - 5, cy + 5)],
              fill=(250, 200, 60))
    d.polygon([(cx - 8, cy), (cx, cy - 8), (cx + 8, cy), (cx, cy + 8)],
              fill=(240, 120, 30))


def scene_vance_s(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(170, 195, 220))
    # Gulf skyline silhouette
    for bx, bh in [(36, 18), (58, 26), (84, 16), (106, 22)]:
        d.rectangle([x + bx, y + h - 6 - bh, x + bx + 16, y + h - 6],
                    fill=(110, 130, 155))
    # two flags on poles: US left, Qatar right
    for fx, stripes in [(126, True), (160, False)]:
        d.line([x + fx, y + 6, x + fx, y + h - 6], fill=(60, 60, 60), width=2)
        if stripes:
            d.rectangle([x + fx, y + 8, x + fx + 28, y + 26], fill=(178, 34, 52))
            for sy in range(y + 12, y + 26, 6):
                d.rectangle([x + fx, y + 8 + (sy - y - 8), x + fx + 28,
                             y + 8 + (sy - y - 8) + 2], fill=(255, 255, 255))
            d.rectangle([x + fx, y + 8, x + fx + 12, y + 18], fill=(30, 50, 110))
        else:
            d.rectangle([x + fx, y + 8, x + fx + 26, y + 26], fill=(140, 30, 55))
            d.rectangle([x + fx, y + 8, x + fx + 8, y + 26], fill=(255, 255, 255))
    # table with papers, foreground
    d.rectangle([x + 120, y + h - 14, x + w - 8, y + h - 4], fill=(120, 90, 60))
    d.rectangle([x + 128, y + h - 20, x + 150, y + h - 14], fill=(255, 255, 255))
    d.rectangle([x + 154, y + h - 20, x + 176, y + h - 14], fill=(255, 255, 255))


def scene_g20_s(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(135, 190, 220))
    d.ellipse([x + w - 44, y + 4, x + w - 12, y + 32], fill=(250, 220, 100))
    # sand
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(235, 215, 170))
    # palm, left
    d.line([x + 44, y + h - 12, x + 48, y + 12], fill=(110, 80, 50), width=4)
    for dx, dy in [(-16, -6), (-12, 2), (14, -6), (12, 2)]:
        d.line([x + 48, y + 12, x + 48 + dx, y + 12 + dy], fill=(40, 120, 60),
               width=3)
    # G20 banner
    d.rectangle([x + 70, y + 12, x + w - 12, y + 32], fill=(255, 255, 255),
                outline=(30, 60, 110), width=2)
    f = font(SANS_B, 12)
    centre(d, x + 70, x + w - 12, y + 15, "G20  •  FLORIDA", f, (30, 60, 110))
    # small flags row under the banner
    for i, c in enumerate([(178, 34, 52), (30, 50, 110), (220, 180, 60),
                           (40, 120, 60)]):
        d.rectangle([x + 96 + i * 22, y + 38, x + 112 + i * 22, y + 46],
                    fill=c)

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
# numbers for the 13 pictured cards that have a place; 1 Bitcoin and
# 8 P-256 have none and are unpinned. dx/dy fan the crowded badges
# apart; a dot marks the true spot and a leader line joins the badge.
PINS = [
    (2, "Reko Diq", 62, 29, 16, -12),
    (3, "Fort Hood", -97, 31, 0, 14),
    (4, "Sarov", 43, 54, 0, -16),
    (5, "New Delhi", 77, 28, 12, 12),
    (6, "Washington", -77, 39, -4, -16),
    (7, "Santa Clara", -122, 37, 0, 0),
    (9, "Kyiv", 31, 50, -18, -12),
    (10, "Gaza", 34, 31, -14, 16),
    (11, "Lebanon", 36, 34, 4, 18),
    (12, "Doha", 51, 25, 14, 10),
    (13, "Florida", -81, 28, 10, 14),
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

def draw_lead(d, x, y, w, h, num, scene, kick, headline, deck, wim,
              badge, source):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=RULE, width=1)
    scene(d, x + 1, y + 1, w - 2, 116)
    num_badge(d, x + 16, y + 16, num)
    # kicker row: kicker left, status pill right
    kf = font(SANS_B, 11)
    d.text((x + 10, y + 123), kick.upper(), font=kf, fill=RED)
    pw = status_pill(d, x + w - 10, y + 121, badge)
    assert d.textlength(kick.upper(), font=kf) + pw <= w - 28, \
        "lead %d kicker+ pill overflows" % num
    hf = fit(d, headline, SERIF_B, 19, w - 20, 13)
    d.text((x + 10, y + 137), headline, font=hf, fill=INK)
    bf = font(SANS, 12)
    dlines = wrap(d, deck, bf, w - 20)
    assert len(dlines) <= 2, "lead %d deck wraps to %d lines" % (num, len(dlines))
    yy = y + 160
    for line in dlines:
        d.text((x + 10, yy), line, font=bf, fill=(50, 48, 44))
        yy += 15
    wf = font(SANS, 10)
    n_wim = draw_wim(d, x + 10, y + 192, wim, wf, w - 20)
    assert n_wim <= 2, "lead %d WIM wraps to %d lines" % (num, n_wim)
    sf = font(SANS, 9)
    d.text((x + 10, y + 218), source, font=sf, fill=GREY)
    assert y + 218 + 11 <= y + h, "lead %d source overflows card" % num


def draw_mid(d, x, y, w, h, num, scene, kick, headline, wim, badge, source):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=RULE, width=1)
    scene(d, x + 1, y + 1, w - 2, 48)
    num_badge(d, x + 16, y + 16, num)
    # kicker row: kicker left, status pill right
    kf = font(SANS_B, 10)
    d.text((x + 10, y + 54), kick.upper(), font=kf, fill=RED)
    pw = status_pill(d, x + w - 10, y + 52, badge, 8)
    assert d.textlength(kick.upper(), font=kf) + pw <= w - 28, \
        "mid %d kicker+ pill overflows" % num
    hf = font(SERIF_B, 14)
    hlines = wrap(d, headline, hf, w - 20)
    assert len(hlines) <= 2, "mid %d headline wraps to %d lines" % (num, len(hlines))
    yy = y + 68
    for line in hlines:
        d.text((x + 10, yy), line, font=hf, fill=INK)
        yy += 16
    wf = font(SANS, 10)
    n_wim = draw_wim(d, x + 10, y + 100, wim, wf, w - 20)
    assert n_wim <= 3, "mid %d WIM wraps to %d lines" % (num, n_wim)
    sf = font(SANS, 9)
    d.text((x + 10, y + 135), source, font=sf, fill=GREY)
    assert y + 135 + 11 <= y + h, "mid %d source overflows card" % num


# ---------------------------------------------------------------- build

LEADS = [
    (1, scene_bitcoin, "MARKETS  •  CRYPTO",
     "Bitcoin sinks below $50,000",
     "Worst week since 2022 as an NSA warning on AI shakes crypto. "
     "Fear index at a record low of 4.",
     "Crypto's worst week since 2022 — fear at a record low.",
     "CONFIRMED", "WSJ  •  REUTERS"),
    (2, scene_reko, "PAKISTAN  •  SECURITY",
     "Hostages seized at Reko Diq mine",
     "Militants storm Barrick's copper-gold camp; foreigners among "
     "hostages. Rescue under way.",
     "Barrick's flagship mine hit; foreigners among the hostages.",
     "CONFIRMED", "REUTERS  •  CNN"),
    (3, scene_forthood, "UNITED STATES  •  JUSTICE",
     "Firing squad execution set for today",
     "Supreme Court clears the way for Nidal Hasan's execution at "
     "Fort Hood, the first in 65 years.",
     "The military's first execution in 65 years.",
     "TODAY", "REUTERS  •  USA TODAY"),
]

# (number, scene, kicker, headline, WHY IT MATTERS, badge, source)
MIDS = [
    (4, scene_sarov_s, "RUSSIA  •  BLAST",
     "Five killed at Sarov arms centre",
     "Blast at the secret nuclear city; no radiation risk.",
     "CONFIRMED", "REUTERS  •  WSJ"),
    (5, scene_rbi_s, "INDIA  •  ECONOMY",
     "RBI lifts rates to 6% in jumbo hike",
     "Biggest hike since 2022 — loans set to get dearer.",
     "OFFICIAL", "THE HINDU  •  WSJ"),
    (6, scene_crypto_s, "TECH  •  P-256",
     "Browsers ditch P-256 encryption",
     "AI may break today's encryption; browsers move first.",
     "CONFIRMED", "REUTERS"),
    (7, scene_jobs_s, "US  •  JOBS",
     "US sheds jobs; rate falls to 4%",
     "Job losses cloud the Fed's rate decision due 9 Dec.",
     "CONFIRMED", "REUTERS"),
    (8, scene_nvidia_s, "AI  •  CHIPS",
     "Nvidia chief faces Congress",
     "Diverted AI chips put Nvidia's chief before Congress.",
     "REPORTED", "REUTERS"),
    (9, scene_kyiv_s, "GERMANY",
     "Germany summons Russia's envoy",
     "Embassy hit turns a strike into a diplomatic row.",
     "CONFIRMED", "BBC  •  GUARDIAN  •  DW"),
    (10, scene_gaza_s, "GAZA  •  AID",
     "Winter rain floods Gaza camps",
     "Flooded camps deepen Gaza's humanitarian strain.",
     "REPORTED", "AL JAZEERA"),
    (11, scene_lebanon_s, "LEBANON",
     "Grenade wounds soldiers in Lebanon",
     "Attack amid Hezbollah protests raises tensions.",
     "CONFIRMED", "AL JAZEERA"),
    (12, scene_vance_s, "US  •  DIPLOMACY",
     "Vance lines up Gulf allies on Iran",
     "US lines up Gulf allies over Iran outreach.",
     "REPORTED", "NDTV"),
    (13, scene_g20_s, "US  •  G20",
     "Trump: Putin will skip Florida G20",
     "Putin stays home; Lavrov leads Russia at the G20.",
     "REPORTED", "REUTERS"),
]

# (number, label, one-line story) — pool stories 14-34 in pool order.
BRIEFS = [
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
    ("AFTERNOON", "Execution cleared"),
    ("EVENING", "Hostages at Reko Diq"),
    ("NIGHT", "Bitcoin below $50,000"),
]

# Numbers strip, led by a human number (Sarov 5 killed).
STATS = [
    ("SAROV BLAST", "5 killed"),
    ("TUNISIA BOAT", "23 dead"),
    ("BITCOIN", "below $50,000"),
    ("RBI RATE", "6.00%  (+50bp)"),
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

    # ---- masthead: the DATE is the headline (80)
    d.rectangle([0, 0, W, 76], fill=NAVY)
    d.rectangle([0, 76, W, 80], fill=GOLD)
    f3 = font(SANS_B, 11)
    d.text((14, 6), "THE WORLD TODAY", font=f3, fill=(255, 214, 120))
    tag = "34 STORIES  •  5 CONTINENTS"
    d.text((W - 14 - d.textlength(tag, font=f3), 6), tag, font=f3,
           fill=(190, 205, 230))
    f = fit(d, "SATURDAY 5 DECEMBER 2026", SERIF_B, 42, W - 28, 30)
    centre(d, 0, W, 20, "SATURDAY 5 DECEMBER 2026", f, (255, 255, 255))
    f2 = font(SANS, 12)
    centre(d, 0, W, 58,
           "Bitcoin below $50,000  •  Hostages seized at Reko Diq  •  "
           "Fort Hood execution set for today",
           f2, (255, 214, 120))
    y = 80

    # ---- stats strip, led by a human number (30)
    d.rectangle([0, y, W, y + 30], fill=PAPER2)
    d.line([0, y + 30, W, y + 30], fill=RULE, width=1)
    seg = W / len(STATS)
    for i, (k, v) in enumerate(STATS):
        x = i * seg
        fk = font(SANS_B, 10)
        fv = font(SERIF_B, 14)
        d.text((x + 12, y + 2), k, font=fk, fill=RED)
        d.text((x + 12, y + 15), v, font=fv, fill=INK)
        if i:
            d.line([x, y + 4, x, y + 26], fill=RULE, width=1)
    y += 30

    # ---- dedicated timeline band (28)
    d.rectangle([0, y, W, y + 28], fill=NAVY2)
    d.line([0, y, W, y], fill=GOLD, width=2)
    d.line([0, y + 28, W, y + 28], fill=GOLD, width=2)
    lab_w = 128
    fl = font(SANS_B, 10)
    d.text((12, y + 8), "THE DAY IN UTC", font=fl, fill=(255, 214, 120))
    seg = (W - lab_w) / len(TIMELINE)
    ft = font(SANS_B, 10)
    fv = font(SANS, 10)
    for i, (t, s) in enumerate(TIMELINE):
        x = lab_w + i * seg
        if i:
            d.text((x - 8, y + 8), "◆", font=ft, fill=(255, 214, 120))
        d.text((x + 8, y + 2), t, font=ft, fill=(255, 214, 120))
        d.text((x + 8, y + 14), s, font=fv, fill=(255, 255, 255))
    y += 28

    # ---- leads: 3 big (232)
    gap = 12
    cw = (W - 24 - 2 * gap) // 3
    for i, (num, scene, kick, head, deck, wim, badge, source) in enumerate(LEADS):
        draw_lead(d, 12 + i * (cw + gap), y, cw, 232, num, scene, kick,
                  head, deck, wim, badge, source)
    y += 232 + 6

    # ---- mid-cards: 10 in 2 rows of 5 (148 each)
    mgap = 10
    mcw = (W - 24 - 4 * mgap) // 5
    for row in range(2):
        for col in range(5):
            num, scene, kick, head, wim, badge, source = MIDS[row * 5 + col]
            draw_mid(d, 12 + col * (mcw + mgap), y, mcw, 148, num, scene,
                     kick, head, wim, badge, source)
        y += 148 + 6

    # ---- map + pin key (100)
    d.rectangle([0, y, W, y + 100], fill=(255, 255, 255))
    d.line([0, y, W, y], fill=RULE, width=1)
    d.line([0, y + 100, W, y + 100], fill=RULE, width=1)
    f = font(SANS_B, 12)
    d.text((12, y + 3), "WHERE IT HAPPENED  —  PINS ARE STORY NUMBERS",
           font=f, fill=RED)
    draw_map(d, 12, y + 20, 620, 76)
    # pin key, two columns (11 pinned stories; 1 and 8 have no place)
    fk = font(SANS, 10)
    for i, (num, label, _lo, _la, _dx, _dy) in enumerate(PINS):
        col = i // 6
        row = i % 6
        kx = 650 + col * 180
        ky = y + 20 + row * 13
        d.ellipse([kx, ky + 1, kx + 12, ky + 12], fill=RED)
        fnum = font(SANS_B, 9)
        s = str(num)
        tw = d.textlength(s, font=fnum)
        d.text((kx + (12 - tw) / 2, ky + 2), s, font=fnum,
               fill=(255, 255, 255))
        d.text((kx + 17, ky + 1), label, font=fk, fill=INK)
    y += 100 + 6

    # ---- brief list, numbered 14-34 (166)
    f = font(SANS_B, 12)
    d.text((12, y + 2), "ALSO TODAY  —  21 MORE STORIES", font=f, fill=RED)
    d.line([12, y + 19, W - 12, y + 19], fill=RULE, width=1)
    bw = (W - 24 - 16) // 2
    bf = font(SANS, 10)
    bfb = font(SANS_B, 10)
    for i, (num, k, s) in enumerate(BRIEFS):
        col = i % 2
        row = i // 2
        bx = 12 + col * (bw + 16)
        by = y + 23 + row * 13
        head = "%d. %s  " % (num, k)
        d.text((bx, by), head, font=bfb, fill=RED)
        kw = d.textlength(head, font=bfb)
        assert d.textlength(s, font=bf) <= bw - kw, \
            "brief %d overflows: %r" % (num, s)
        d.text((bx + kw, by), s, font=bf, fill=INK)
    y += 166 + 4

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

    # ---- footer (24): badge legend + sources
    d.rectangle([0, y, W, H], fill=NAVY)
    assert y + 24 == H, "layout ends at %d, not %d" % (y + 24, H)
    ff3 = font(SANS, 9)
    centre(d, 0, W, y + 2,
           "CONFIRMED 2+ outlets  •  OFFICIAL government / court  •  "
           "REPORTED single source  •  TODAY set for 5 Dec",
           ff3, (255, 214, 120))
    centre(d, 0, W, y + 12,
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
