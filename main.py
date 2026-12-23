#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity.

Stdlib-only picture: a cheerful corgi in a tiny spacesuit floats beside a
round station window over Earth, slurping ramen whose noodles escape in
zero gravity. Rendered at 2x and box-downscaled for smooth edges.
Writes a 1024x1024 PNG to /output/entry.png (mode 0644).
"""
import math
import os
import random
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
buf = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        row = y * W * 3
        for x in range(max(0, int(x0)), min(W, int(x1))):
            i = row + x * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def ellipse(cx, cy, rx, ry, c, ang=0.0, alpha=1.0):
    ca, sa = math.cos(ang), math.sin(ang)
    r = max(rx, ry)
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            if u * u + v * v <= 1.0:
                if alpha >= 1.0:
                    put(x, y, c)
                else:
                    blend(x, y, c, alpha)


def circle(cx, cy, r, c, alpha=1.0):
    ellipse(cx, cy, r, r, c, 0.0, alpha)


def ring(cx, cy, r, wdt, c, alpha=1.0):
    for y in range(int(cy - r - wdt), int(cy + r + wdt) + 1):
        for x in range(int(cx - r - wdt), int(cx + r + wdt) + 1):
            d = math.hypot(x - cx, y - cy)
            if abs(d - r) <= wdt / 2:
                if alpha >= 1.0:
                    put(x, y, c)
                else:
                    blend(x, y, c, alpha)


def poly(pts, c, alpha=1.0):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    n = len(pts)
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            inside = False
            j = n - 1
            for i in range(n):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                if alpha >= 1.0:
                    put(x, y, c)
                else:
                    blend(x, y, c, alpha)


def line(x0, y0, x1, y1, wdt, c, alpha=1.0):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for t in range(steps + 1):
        f = t / steps
        circle(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, wdt / 2, c, alpha)


def curve(pts, wdt, c, alpha=1.0):
    """Catmull-Rom through pts."""
    p = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(p) - 2):
        for t in range(41):
            f = t / 40
            x = y = 0.0
            for k, w in enumerate(((-f + 2 * f * f - f ** 3) / 2,
                                   (2 - 5 * f * f + 3 * f ** 3) / 2,
                                   (f + 4 * f * f - 3 * f ** 3) / 2,
                                   (-f * f + f ** 3) / 2)):
                x += w * p[i - 1 + k][0]; y += w * p[i - 1 + k][1]
            circle(x, y, wdt / 2, c, alpha)


def P(x, y):
    return (x * S, y * S)


# palette
NAVY = (16, 22, 54); NAVY2 = (34, 42, 92); WALL = (58, 66, 110)
WALL_D = (42, 48, 84); STEEL = (150, 164, 196); STEEL_D = (96, 110, 148)
EARTH = (52, 128, 220); EARTH_D = (30, 86, 178); LAND = (74, 190, 120)
CLOUD = (245, 250, 255); ORANGE = (232, 138, 52); ORANGE_D = (196, 102, 34)
CREAM = (255, 244, 224); WHITE = (250, 251, 253); SUIT_SH = (206, 216, 232)
TEAL = (32, 178, 178); CORAL = (244, 96, 84); INK = (38, 30, 44)
PINK = (248, 150, 160); NOODLE = (250, 208, 110); NOODLE_D = (232, 172, 66)
BROTH = (196, 96, 44); GOLD = (250, 196, 64)

rng = random.Random(436)

# ---- background: station wall over deep space gradient ----
for y in range(H):
    f = y / H
    c = tuple(int(NAVY[i] + (NAVY2[i] - NAVY[i]) * f) for i in range(3))
    rect(0, y, W, y + 1, c)
# wall panels (left/bottom) with rivets
rect(0, 0, 150 * S, H, WALL)
rect(0, 880 * S, W, H, WALL)
rect(150 * S, 0, 162 * S, 880 * S, WALL_D)
rect(0, 868 * S, W, 880 * S, WALL_D)
for x in (40, 110):
    for y in range(60, 860, 130):
        circle(x * S, y * S, 7 * S, STEEL_D); circle(x * S - 2 * S, y * S - 2 * S, 3 * S, STEEL)
for x in range(220, 1000, 150):
    circle(x * S, 940 * S, 7 * S, STEEL_D); circle(x * S - 2 * S, 938 * S, 3 * S, STEEL)
# little wall details: vent, sticker heart, gauge
for i in range(5):
    rect(34 * S, (700 + i * 22) * S, 116 * S, (712 + i * 22) * S, WALL_D)
circle(75 * S, 210 * S, 34 * S, STEEL); circle(75 * S, 210 * S, 27 * S, CREAM)
line(75 * S, 210 * S, 92 * S, 192 * S, 6 * S, CORAL); circle(75 * S, 210 * S, 6 * S, INK)
poly([P(75, 470), P(48, 438), P(52, 408), P(75, 424), P(98, 408), P(102, 438)], CORAL)

# stars in the open space area
for _ in range(340):
    x, y = rng.uniform(170, 1010), rng.uniform(10, 860)
    r = rng.choice((1.2, 1.6, 2.2, 3.0))
    circle(x * S, y * S, r * S, (255, 255, 240), rng.uniform(0.35, 0.95))
for _ in range(14):  # sparkle crosses
    x, y = rng.uniform(200, 990), rng.uniform(30, 830)
    line((x - 9) * S, y * S, (x + 9) * S, y * S, 2.4 * S, CLOUD, 0.8)
    line(x * S, (y - 9) * S, x * S, (y + 9) * S, 2.4 * S, CLOUD, 0.8)

# ---- big round window with Earth (upper right) ----
WX, WY, WR = 720, 330, 272
circle(WX * S, WY * S, (WR + 34) * S, STEEL_D)
circle(WX * S, WY * S, (WR + 22) * S, STEEL)
circle(WX * S, WY * S, WR * S, (8, 14, 40))
for _ in range(90):
    a, d = rng.uniform(0, 6.283), WR * math.sqrt(rng.random()) * 0.96
    circle((WX + d * math.cos(a)) * S, (WY + d * math.sin(a)) * S,
           rng.choice((1.2, 1.8, 2.4)) * S, CLOUD, rng.uniform(0.4, 0.95))
# Earth limb filling lower window
EX, EY, ER = 720, 640, 330
for y in range(int((WY - WR) * S), int((WY + WR) * S)):
    for x in range(int((WX - WR) * S), int((WX + WR) * S)):
        if math.hypot(x / S - WX, y / S - WY) <= WR and math.hypot(x / S - EX, y / S - EY) <= ER:
            f = max(0.0, min(1.0, (math.hypot(x / S - EX, y / S - EY) / ER - 0.72) / 0.28))
            put(x, y, tuple(int(EARTH[i] + (EARTH_D[i] - EARTH[i]) * f) for i in range(3)))
# continents + clouds clipped roughly to window disc by overpaint check
def in_window(x, y):
    return math.hypot(x - WX, y - WY) <= WR - 4 and math.hypot(x - EX, y - EY) <= ER - 4

for cx, cy, rx, ry, ang in [(600, 470, 95, 52, -0.4), (700, 540, 120, 60, 0.25),
                             (845, 455, 80, 46, 0.5), (790, 575, 90, 44, -0.2),
                             (545, 560, 60, 36, 0.3)]:
    for yy in range(int(cy - ry - 30), int(cy + ry + 30)):
        for xx in range(int(cx - rx - 30), int(cx + rx + 30)):
            if in_window(xx, yy):
                u = ((xx - cx) * math.cos(ang) + (yy - cy) * math.sin(ang)) / rx
                v = (-(xx - cx) * math.sin(ang) + (yy - cy) * math.cos(ang)) / ry
                if u * u + v * v <= 1:
                    # blocky 2x paint
                    rect(xx * S, yy * S, xx * S + S, yy * S + S, LAND)
for cx, cy, sc in [(640, 432, 1.0), (805, 508, 1.15), (705, 598, 1.25),
                   (878, 422, 0.75), (562, 522, 0.85), (745, 462, 0.7)]:
    # puffy cloud = cluster of overlapping round lobes, clipped to Earth
    for dx, dy, r in [(-46, 6, 24), (-18, -8, 32), (16, -10, 34), (46, 4, 25), (0, 10, 30)]:
        ccx, ccy, rr = cx + dx * sc, cy + dy * sc, r * sc
        for yy in range(int(ccy - rr), int(ccy + rr)):
            for xx in range(int(ccx - rr), int(ccx + rr)):
                if in_window(xx, yy) and (xx - ccx) ** 2 + (yy - ccy) ** 2 <= rr * rr:
                    rect(xx * S, yy * S, xx * S + S, yy * S + S, CLOUD)
# atmosphere glow + window bolts + glass shine
ring(WX * S, WY * S, (WR - 3) * S, 7 * S, (140, 210, 255), 0.55)
for k in range(12):
    a = k * math.pi / 6
    bx, by = WX + (WR + 28) * math.cos(a), WY + (WR + 28) * math.sin(a)
    circle(bx * S, by * S, 8 * S, STEEL_D); circle((bx - 2) * S, (by - 2) * S, 3 * S, CLOUD)
ellipse(610 * S, 180 * S, 150 * S, 42 * S, CLOUD, -0.6, 0.10)
ellipse(560 * S, 250 * S, 90 * S, 26 * S, CLOUD, -0.6, 0.08)

# ---- floating extras: escaped egg, narutomaki, droplets, hearts ----
def heart(cx, cy, s, c, alpha=0.95):
    poly([P(cx, cy + s), P(cx - s, cy - s * 0.2), P(cx - s * 0.85, cy - s),
          P(cx, cy - s * 0.45), P(cx + s * 0.85, cy - s), P(cx + s, cy - s * 0.2)], c, alpha)

heart(250, 150, 20, PINK); heart(930, 700, 16, PINK, 0.85); heart(210, 760, 14, PINK, 0.8)
# halved egg drifting top-left of corgi
ellipse(300 * S, 300 * S, 42 * S, 34 * S, CREAM, 0.5)
ellipse(300 * S, 300 * S, 20 * S, 17 * S, GOLD, 0.5)
ellipse(292 * S, 292 * S, 7 * S, 5 * S, (255, 230, 150), 0.5)
# narutomaki slice drifting clear of the cup
circle(252 * S, 428 * S, 34 * S, CREAM)
for t in range(90):
    a = t / 90 * 4.6 * math.pi; r = 3 + t / 90 * 22
    circle((252 + r * math.cos(a)) * S, (428 + r * math.sin(a)) * S, 4.5 * S, PINK)
for x, y, r in [(240, 520, 9), (905, 150, 8), (350, 820, 10), (960, 560, 7), (270, 640, 6)]:
    circle(x * S, y * S, r * S, BROTH, 0.9)
    circle((x - r * 0.35) * S, (y - r * 0.35) * S, r * 0.35 * S, CLOUD, 0.8)

# ---- corgi astronaut (center, tilted, floating) ----
# backpack + hose behind body
ellipse(368 * S, 560 * S, 78 * S, 128 * S, TEAL, 0.28)
ellipse(368 * S, 560 * S, 60 * S, 108 * S, (24, 150, 152), 0.28)
circle(352 * S, 480 * S, 15 * S, GOLD); circle(352 * S, 480 * S, 8 * S, CORAL)
curve([P(400, 470), P(330, 400), P(345, 320), P(420, 285)], 17 * S, SUIT_SH)
curve([P(400, 470), P(330, 400), P(345, 320), P(420, 285)], 7 * S, STEEL)
# legs kicking (zero-g paddling) with booties
ellipse(470 * S, 790 * S, 44 * S, 78 * S, WHITE, 0.55)
ellipse(612 * S, 800 * S, 44 * S, 80 * S, WHITE, -0.45)
ellipse(428 * S, 852 * S, 52 * S, 34 * S, CORAL, 0.55)
ellipse(656 * S, 858 * S, 52 * S, 34 * S, CORAL, -0.45)
ellipse(428 * S, 838 * S, 46 * S, 16 * S, CREAM, 0.55)
ellipse(656 * S, 844 * S, 46 * S, 16 * S, CREAM, -0.45)
# stubby tail poking out
circle(408 * S, 730 * S, 34 * S, ORANGE); circle(398 * S, 718 * S, 18 * S, CREAM)
# body suit: chubby barrel
ellipse(545 * S, 640 * S, 168 * S, 172 * S, WHITE, 0.06)
ellipse(545 * S, 660 * S, 168 * S, 152 * S, SUIT_SH, 0.06, 0.35)
ellipse(545 * S, 615 * S, 150 * S, 150 * S, WHITE, 0.06)
# belly panel, chest controls, patch, belt
ellipse(545 * S, 675 * S, 104 * S, 108 * S, (236, 242, 250), 0.05)
rect(492 * S, 545 * S, 598 * S, 612 * S, TEAL)
rect(502 * S, 555 * S, 588 * S, 602 * S, (18, 110, 128))
for i, c in enumerate((CORAL, GOLD, (120, 230, 160))):
    circle((522 + i * 24) * S, 578 * S, 8 * S, c)
rect(508 * S, 592 * S, 582 * S, 600 * S, CLOUD)
circle(650 * S, 560 * S, 30 * S, GOLD); circle(650 * S, 560 * S, 23 * S, NAVY2)
poly([P(650, 542), P(656, 556), P(670, 556), P(659, 565), P(663, 578),
      P(650, 570), P(637, 578), P(641, 565), P(630, 556), P(644, 556)], GOLD)
curve([P(405, 725), P(545, 765), P(688, 718)], 26 * S, CORAL)
rect(522 * S, 732 * S, 568 * S, 764 * S, GOLD); rect(533 * S, 741 * S, 557 * S, 755 * S, CORAL)
# left arm reaching to ramen cup (lower right of body)
curve([P(665, 640), P(745, 680), P(775, 720)], 62 * S, WHITE)
curve([P(665, 640), P(745, 680), P(775, 720)], 62 * S, SUIT_SH, 0.18)
# right arm up holding chopsticks toward mouth
curve([P(430, 600), P(360, 540), P(372, 452)], 60 * S, WHITE)
ellipse(372 * S, 448 * S, 34 * S, 30 * S, ORANGE, -0.3)   # paw
for dx, dy in [(-16, -8), (0, -16), (16, -8)]:
    ellipse((372 + dx) * S, (448 + dy) * S, 11 * S, 13 * S, ORANGE_D, 0)
    ellipse((372 + dx) * S, (444 + dy) * S, 6 * S, 7 * S, PINK, 0)

# ---- ramen cup in left paw, noodles escaping upward ----
CX, CY = 800, 745
poly([P(CX - 108, CY - 58), P(CX + 108, CY - 58), P(CX + 78, CY + 92), P(CX - 78, CY + 92)], CORAL)
poly([P(CX - 108, CY - 58), P(CX - 30, CY - 58), P(CX - 42, CY + 92), P(CX - 78, CY + 92)], (255, 130, 110))
rect((CX - 92) * S, (CY + 18) * S, (CX + 92) * S, (CY + 44) * S, CREAM)
heart(CX, CY + 66, 20, CREAM)
for dx in (-52, 0, 52):
    circle((CX + dx) * S, (CY + 31) * S, 9 * S, TEAL)
ellipse(CX * S, (CY - 58) * S, 112 * S, 34 * S, CREAM)
ellipse(CX * S, (CY - 58) * S, 98 * S, 27 * S, BROTH)
# noodle mound in cup
for cx, cy, rx, ry in [(760, 678, 52, 20), (822, 672, 58, 22), (792, 662, 62, 24)]:
    ellipse(cx * S, cy * S, rx * S, ry * S, NOODLE)
for i in range(7):
    x0 = 725 + i * 22
    curve([P(x0, 682), P(x0 + 14, 660), P(x0 + 30, 680)], 7 * S, NOODLE_D)
# green onions + chili in cup
for x, y in [(748, 666), (800, 652), (848, 668), (778, 678), (826, 682)]:
    ring(x * S, y * S, 8 * S, 5 * S, (70, 200, 110))
circle(862 * S, 650 * S, 11 * S, CORAL)
# paw gripping cup rim
ellipse(712 * S, 722 * S, 36 * S, 30 * S, ORANGE, 0.4)
for dx, dy in [(-14, -14), (4, -20), (20, -12)]:
    ellipse((712 + dx) * S, (722 + dy) * S, 11 * S, 13 * S, ORANGE_D, 0.3)
    ellipse((712 + dx) * S, (718 + dy) * S, 6 * S, 7 * S, PINK, 0.3)

# ---- head: big corgi ears, cream muzzle, happy slurp face ----
HX, HY = 545, 385
# ears (behind helmet ring, tall triangles with pink inners)
poly([P(428, 330), P(398, 168), P(512, 258)], ORANGE)
poly([P(662, 330), P(692, 168), P(578, 258)], ORANGE)
poly([P(436, 302), P(422, 205), P(488, 262)], PINK)
poly([P(654, 302), P(668, 205), P(602, 262)], PINK)
poly([P(428, 330), P(398, 168), P(440, 240)], ORANGE_D)
poly([P(662, 330), P(692, 168), P(650, 240)], ORANGE_D)
# face
ellipse(HX * S, HY * S, 148 * S, 132 * S, ORANGE)
ellipse(HX * S, (HY - 58) * S, 96 * S, 66 * S, (244, 162, 78))       # forehead light
ellipse(HX * S, (HY + 62) * S, 104 * S, 76 * S, CREAM)               # muzzle blaze
ellipse((HX - 88) * S, (HY + 52) * S, 52 * S, 58 * S, CREAM, 0.3)    # cheeks
ellipse((HX + 88) * S, (HY + 52) * S, 52 * S, 58 * S, CREAM, -0.3)
ellipse(HX * S, (HY - 6) * S, 40 * S, 92 * S, CREAM)                 # center stripe
# blush
ellipse((HX - 104) * S, (HY + 38) * S, 30 * S, 17 * S, PINK, 0.2, 0.75)
ellipse((HX + 104) * S, (HY + 38) * S, 30 * S, 17 * S, PINK, -0.2, 0.75)
# eyes: big sparkly, looking up at noodles
for ex in (HX - 62, HX + 62):
    ellipse(ex * S, (HY - 18) * S, 25 * S, 31 * S, INK)
    circle((ex - 8) * S, (HY - 32) * S, 9 * S, CLOUD)
    circle((ex + 9) * S, (HY - 6) * S, 5 * S, CLOUD)
    curve([P(ex - 28, HY - 44), P(ex, HY - 58), P(ex + 28, HY - 44)], 8 * S, INK)
# brows raised in delight
curve([P(HX - 92, HY - 82), P(HX - 62, HY - 96), P(HX - 34, HY - 84)], 9 * S, ORANGE_D)
curve([P(HX + 34, HY - 84), P(HX + 62, HY - 96), P(HX + 92, HY - 82)], 9 * S, ORANGE_D)
# nose + open slurping mouth with tongue
ellipse(HX * S, (HY + 34) * S, 27 * S, 19 * S, INK)
ellipse((HX - 9) * S, (HY + 27) * S, 9 * S, 6 * S, (120, 110, 140))
ellipse(HX * S, (HY + 86) * S, 44 * S, 36 * S, (120, 44, 52))        # mouth
ellipse(HX * S, (HY + 102) * S, 30 * S, 20 * S, PINK)                # tongue
curve([P(HX - 44, HY + 70), P(HX, HY + 58), P(HX + 44, HY + 70)], 7 * S, INK)
# helmet bubble ring + collar (drawn over ears base, glass tint arcs)
ring(HX * S, (HY - 28) * S, 196 * S, 15 * S, STEEL)
ring(HX * S, (HY - 28) * S, 196 * S, 6 * S, CLOUD, 0.85)
ellipse(420 * S, 225 * S, 92 * S, 30 * S, CLOUD, -0.65, 0.16)
ellipse(672 * S, 470 * S, 60 * S, 20 * S, CLOUD, -0.65, 0.10)
ellipse(HX * S, (HY + 156) * S, 102 * S, 26 * S, TEAL)
ellipse(HX * S, (HY + 149) * S, 102 * S, 22 * S, (44, 196, 196))
for dx in (-66, -33, 0, 33, 66):
    circle((HX + dx) * S, (HY + 150) * S, 8 * S, GOLD)

# ---- chopsticks + the great escaping noodle bundle to the mouth ----
# noodles from cup, looping in zero-g, into mouth (drawn over helmet edge)
for off, wdt, c in [(-16, 11, NOODLE_D), (0, 12, NOODLE), (16, 11, NOODLE_D), (7, 8, (255, 226, 150))]:
    curve([P(800 + off, 665), P(880 + off, 560), P(845 + off, 430),
           P(700 + off, 380), P(600 + off, 430), P(552 + off // 2, 468)], wdt * S, c)
# loose strands breaking away + droplets along the arc
curve([P(858, 470), P(920, 420), P(905, 350)], 9 * S, NOODLE)
curve([P(690, 372), P(640, 300), P(665, 240)], 8 * S, NOODLE)
curve([P(430, 330), P(375, 300), P(380, 240)], 8 * S, NOODLE_D)
for x, y, r in [(880, 505, 8), (760, 395, 7), (655, 415, 6), (915, 385, 6), (620, 285, 6)]:
    circle(x * S, y * S, r * S, BROTH, 0.92)
    circle((x - 2) * S, (y - 2) * S, r * 0.35 * S, CLOUD, 0.85)
# chopsticks from raised paw pinching a noodle clump
line(372 * S, 448 * S, 492 * S, 398 * S, 13 * S, (150, 92, 48))
line(386 * S, 468 * S, 498 * S, 434 * S, 13 * S, (176, 112, 58))
line(372 * S, 448 * S, 405 * S, 435 * S, 15 * S, CORAL)
line(386 * S, 468 * S, 416 * S, 456 * S, 15 * S, CORAL)
for off in (-10, 0, 10):  # pinched clump dangling clear of the nose, into mouth
    curve([P(495 + off, 416), P(512 + off, 448), P(538 + off // 2, 468)], 9 * S, NOODLE if off == 0 else NOODLE_D)
ellipse(495 * S, 414 * S, 25 * S, 16 * S, NOODLE, 0.3)
# short soft steam wisps just above the cup rim
for x0 in (752, 802, 850):
    curve([P(x0, 632), P(x0 - 12, 606), P(x0 + 10, 582)], 7 * S, CLOUD, 0.45)
heart(802, 560, 12, PINK, 0.9)

# soft vignette
for y in range(0, H, 4):
    for x in range(0, W, 4):
        d = math.hypot(x - W / 2, y - H / 2) / (W * 0.72)
        if d > 0.72:
            a = min(0.34, (d - 0.72) * 0.9)
            for dy in range(4):
                for dx in range(4):
                    blend(x + dx, y + dy, (6, 8, 26), a)


def downscale():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            r = g = b = 0
            for dy in range(S):
                base = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    r += buf[i]; g += buf[i + 1]; b += buf[i + 2]
            o = (y * 1024 + x) * 3
            n = S * S
            out[o], out[o + 1], out[o + 2] = r // n, g // n, b // n
    return bytes(out)


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * 3072:(y + 1) * 3072] for y in range(1024))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    os.chmod(path, 0o644)


def main():
    rgb = downscale()
    try:
        os.makedirs("/output", exist_ok=True)
        write_png("/output/entry.png", rgb)
    except OSError:
        here = os.path.dirname(os.path.abspath(__file__))
        outdir = os.path.join(here, "output")
        os.makedirs(outdir, exist_ok=True)
        write_png(os.path.join(outdir, "entry.png"), rgb)


if __name__ == "__main__":
    main()
