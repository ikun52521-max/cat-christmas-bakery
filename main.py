#!/usr/bin/env python3
"""A cat secretly running a Christmas bakery.

Pure-stdlib raster illustration written to /output/entry.png (1024x1024).
The scene: after closing time, an orange tabby in a chef hat and apron
stands on a stool behind the counter of a warm Christmas bakery, tray of
mince pies in one paw, the other paw raised in a guilty "shh" as it is
caught in the act. Ovens glow, gingerbread and cakes crowd the counter,
string lights and a wreath hang overhead, snow falls past the window,
and a CLOSED sign hangs on the door.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(c)


def vgrad(x0, y0, x1, y1, top, bot):
    span = max(1, y1 - y0)
    for y in range(max(0, y0), min(H, y1)):
        t = (y - y0) / span
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        rect(x0, y, x1, y + 1, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                put(x, y, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ring(cx, cy, r, thick, c):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            d = math.hypot(x - cx, y - cy)
            if r - thick <= d <= r:
                put(x, y, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, c)


def line(x0, y0, x1, y1, thick, c):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s / steps
        y = y0 + (y1 - y0) * s / steps
        ellipse(x, y, thick, thick, c)


def glow(cx, cy, r, c, strength=0.35):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            d = math.hypot(x - cx, y - cy) / r
            if d < 1:
                blend(x, y, c, strength * (1 - d) ** 2)


FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    ' ': ["00000"] * 7,
}


def text(x, y, s, scale, c):
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, c)
        x += 6 * scale


# palette
WALL_T, WALL_B = (122, 62, 44), (74, 36, 28)
FLOOR = (92, 54, 34)
WOOD, WOOD_D = (146, 92, 52), (104, 62, 36)
CREAM = (250, 238, 214)
CAT, CAT_D, CAT_L = (238, 150, 62), (196, 108, 38), (252, 214, 160)
RED, GREEN, GREEN_D = (178, 42, 44), (46, 110, 62), (30, 80, 46)
GOLD = (246, 196, 84)

# room
vgrad(0, 0, W, 800, WALL_T, WALL_B)
vgrad(0, 800, W, H, FLOOR, (58, 34, 22))
for i in range(9):  # floor boards
    line(0, 824 + i * 24, W, 824 + i * 24, 2, (70, 42, 26))

# snowy window, left
rect(56, 120, 316, 470, WOOD_D)
vgrad(76, 140, 296, 450, (26, 40, 78), (58, 84, 128))
circle(238, 196, 34, (244, 240, 210))
circle(222, 188, 30, (34, 50, 92))
for i in range(90):  # snow
    x = 84 + (i * 67) % 204
    y = 148 + (i * 113) % 292
    circle(x, y, 3 if i % 3 else 5, (240, 246, 255))
poly([(76, 450), (150, 392), (226, 450)], (226, 236, 248))
poly([(170, 450), (248, 400), (296, 450)], (240, 246, 252))
rect(178, 140, 194, 450, WOOD_D)
rect(76, 286, 296, 302, WOOD_D)
# wreath on window
ring(186, 210, 52, 20, GREEN_D)
ring(186, 210, 52, 12, GREEN)
for a in range(0, 360, 30):
    circle(186 + 46 * math.cos(math.radians(a)),
           210 + 46 * math.sin(math.radians(a)), 7, RED)
poly([(186, 268), (162, 240), (210, 240)], RED)

# shelves of bakes, right
for sy in (170, 300, 430):
    rect(716, sy + 74, 976, sy + 90, WOOD)
    rect(716, sy + 90, 976, sy + 98, WOOD_D)
for i, x in enumerate((748, 828, 908)):  # loaves
    ellipse(x, 226, 38, 24, (206, 142, 74))
    for k in range(3):
        line(x - 18 + k * 18, 212, x - 8 + k * 18, 224, 3, (160, 102, 48))
for i, x in enumerate((752, 836, 920)):  # jars
    rect(x - 26, 316, x + 26, 374, (222, 196, 150))
    rect(x - 26, 316, x + 26, 330, RED if i != 1 else GREEN)
    ellipse(x, 352, 16, 14, (170, 90, 50))
for i, x in enumerate((748, 828, 908)):  # cakes on stands
    line(x, 470, x, 504, 5, (210, 210, 216))
    ellipse(x, 508, 44, 8, (226, 226, 232))
    rect(x - 34, 438, x + 34, 470, CREAM)
    rect(x - 34, 438, x + 34, 450, (240, 150, 170) if i != 1 else (150, 200, 160))
    circle(x, 430, 9, RED)

# oven with fire, centre-right
rect(640, 560, 940, 806, (96, 58, 48))
rect(640, 560, 940, 584, (120, 76, 60))
for yy in range(596, 800, 42):
    line(640, yy, 940, yy, 3, (78, 46, 38))
poly([(700, 786), (700, 660), (790, 606), (880, 660), (880, 786)], (40, 22, 18))
glow(790, 726, 150, (255, 150, 50), 0.5)
for i, (fx, fh, fc) in enumerate(((736, 96, (240, 110, 30)),
                                  (790, 138, (250, 160, 40)),
                                  (844, 96, (240, 110, 30)),
                                  (763, 84, (252, 206, 90)),
                                  (817, 84, (252, 206, 90)))):
    poly([(fx - 30, 786), (fx, 786 - fh), (fx + 30, 786)], fc)
rect(706, 776, 874, 790, (60, 36, 24))
rect(664, 524, 916, 560, WOOD)  # mantel
for i, x in enumerate((700, 790, 880)):  # stockings
    rect(x - 16, 560, x + 16, 612, RED if i != 1 else GREEN)
    ellipse(x + 8, 618, 24, 14, RED if i != 1 else GREEN)
    rect(x - 16, 560, x + 16, 574, CREAM)

# string lights across the top
for swag in range(3):
    x0 = swag * 350 - 20
    for s in range(41):
        t = s / 40
        x = x0 + t * 360
        y = 36 + math.sin(t * math.pi) * 74
        if s:
            line(px0, py0, x, y, 2, (40, 30, 24))
        if s % 4 == 2:
            cols = [(250, 200, 80), (240, 90, 80), (110, 220, 140),
                    (120, 180, 250)]
            glow(x, y + 12, 30, cols[(s // 4 + swag) % 4], 0.45)
            circle(x, y + 12, 8, cols[(s // 4 + swag) % 4])
        px0, py0 = x, y

# (the CLOSED sign hangs on the counter front, drawn after the counter)

# counter
rect(70, 756, 700, 800, WOOD)
rect(70, 756, 700, 772, (176, 118, 70))
rect(96, 800, 674, 980, WOOD_D)
for x in (180, 330, 480):
    rect(x, 824, x + 120, 952, (88, 52, 32))
    rect(x + 10, 834, x + 110, 942, (98, 60, 38))
ellipse(385, 772, 300, 16, (252, 246, 232))  # flour dusting
# CLOSED sign hanging on the counter front: the humans are away
line(140, 800, 156, 836, 3, (50, 36, 26))
line(300, 800, 284, 836, 3, (50, 36, 26))
rect(118, 836, 322, 930, WOOD)
rect(118, 836, 322, 850, WOOD_D)
rect(126, 844, 314, 922, (160, 104, 58))
text(140, 856, "CLOSED", 6, CREAM)
text(186, 902, "SHH!", 2, GOLD)

# gingerbread house on counter, left
rect(128, 672, 252, 756, (150, 92, 48))
poly([(112, 672), (190, 610), (268, 672)], (128, 74, 38))
poly([(112, 672), (190, 610), (268, 672), (252, 672), (190, 626),
      (128, 672)], CREAM)
rect(174, 708, 206, 756, (96, 54, 28))
circle(190, 732, 5, GOLD)
for x, y in ((148, 696), (232, 696), (190, 652)):
    circle(x, y, 10, RED)
    circle(x, y, 5, CREAM)
for x in (136, 164, 216, 244):
    circle(x, 748, 8, (240, 150, 170))

# cake stand + mince pies on counter
line(596, 700, 596, 752, 6, (210, 210, 216))
ellipse(596, 756, 62, 10, (226, 226, 232))
rect(548, 648, 644, 700, CREAM)
rect(548, 648, 644, 664, (240, 150, 170))
for x in (566, 596, 626):
    circle(x, 640, 10, RED)
    line(x, 632, x + 6, 620, 3, GREEN_D)
for i, x in enumerate((300, 356, 412)):  # mince pies
    ellipse(x, 742, 26, 14, (196, 128, 62))
    ellipse(x, 736, 20, 10, (150, 84, 40))
    circle(x, 732, 5, CREAM)

# rolling pin + dough
ellipse(500, 748, 52, 16, (248, 236, 204))
line(452, 730, 548, 730, 13, WOOD)
line(428, 730, 452, 730, 7, WOOD_D)
line(548, 730, 572, 730, 7, WOOD_D)

# stool the cat stands on
rect(392, 880, 560, 906, WOOD)
for x in (410, 516):
    rect(x, 906, x + 22, 992, WOOD_D)

# ---- the cat, caught in charge ----
cx, cy = 476, 470  # head centre
# tail curling round the counter edge
for s in range(41):
    t = s / 40
    x = 596 + math.sin(t * 2.4) * 66
    y = 700 - t * 210
    circle(x, y, 24 - t * 6, CAT)
    if s % 8 == 4:
        circle(x, y, 24 - t * 6, CAT_D)
        circle(x, y, 17 - t * 6, CAT)
# body in apron
ellipse(cx, 700, 128, 168, CAT)
poly([(cx - 92, 612), (cx + 92, 612), (cx + 112, 852), (cx - 112, 852)],
     CREAM)
rect(cx - 92, 612, cx + 92, 640, (240, 228, 200))
rect(cx - 60, 760, cx + 60, 830, (240, 228, 200))  # apron pocket
line(cx - 60, 760, cx + 60, 760, 4, (214, 196, 164))
circle(cx, 700, 11, RED)  # neckerchief knot
poly([(cx - 34, 664), (cx + 34, 664), (cx, 706)], RED)
# legs and feet on stool
ellipse(cx - 62, 878, 44, 22, CAT)
ellipse(cx + 62, 878, 44, 22, CAT)
for fx in (cx - 62, cx + 62):
    for k in (-22, 0, 22):
        line(fx + k, 866, fx + k, 884, 4, CAT_D)
# left arm holding tray of pies out to the side, clear of the face
line(cx - 104, 656, cx - 222, 612, 34, CAT)
ellipse(cx - 232, 606, 30, 24, CAT_L)
ellipse(cx - 232, 586, 98, 16, (210, 210, 218))
ellipse(cx - 232, 580, 98, 14, (232, 232, 240))
for x in (cx - 290, cx - 232, cx - 174):
    ellipse(x, 566, 30, 16, (196, 128, 62))
    ellipse(x, 559, 23, 11, (150, 84, 40))
    circle(x, 554, 6, CREAM)
for s in range(3):  # steam curls
    for k in range(13):
        t = k / 12
        x = cx - 290 + s * 58 + math.sin(t * 5 + s) * 9
        blend(int(x), int(536 - t * 52), (255, 250, 240), 0.5 * (1 - t))
# right arm raised toward the mouth; the paw itself is drawn last,
# over the muzzle, so the shush reads clearly
line(cx + 104, 656, cx + 168, 580, 34, CAT)
line(cx + 168, 580, cx + 92, 556, 30, CAT)
# ears
poly([(cx - 108, cy - 66), (cx - 128, cy - 168), (cx - 30, cy - 108)], CAT)
poly([(cx + 108, cy - 66), (cx + 128, cy - 168), (cx + 30, cy - 108)], CAT)
poly([(cx - 102, cy - 84), (cx - 114, cy - 142), (cx - 52, cy - 102)],
     (246, 170, 160))
poly([(cx + 102, cy - 84), (cx + 114, cy - 142), (cx + 52, cy - 102)],
     (246, 170, 160))
# head
ellipse(cx, cy, 132, 118, CAT)
ellipse(cx, cy + 52, 76, 52, CAT_L)  # muzzle
for k in (-52, 0, 52):  # forehead stripes
    line(cx + k, cy - 112, cx + k, cy - 76, 9, CAT_D)
for side in (-1, 1):  # cheek stripes
    for k in range(3):
        line(cx + side * 126, cy + 6 + k * 26,
             cx + side * 92, cy + 14 + k * 26, 7, CAT_D)
# wide guilty eyes, looking at viewer
for side in (-1, 1):
    ellipse(cx + side * 54, cy - 18, 30, 36, (255, 252, 244))
    circle(cx + side * 54, cy - 12, 17, (52, 120, 66))
    circle(cx + side * 54, cy - 12, 9, (24, 20, 18))
    circle(cx + side * 48, cy - 20, 5, (255, 255, 255))
    line(cx + side * 88, cy - 66, cx + side * 26, cy - 52, 8, CAT_D)
# nose, mouth, whiskers
poly([(cx - 13, cy + 34), (cx + 13, cy + 34), (cx, cy + 50)],
     (226, 110, 120))
line(cx, cy + 50, cx, cy + 60, 4, (150, 84, 52))
line(cx, cy + 60, cx - 20, cy + 72, 4, (150, 84, 52))
line(cx, cy + 60, cx + 20, cy + 72, 4, (150, 84, 52))
for side in (-1, 1):
    for k, dy in enumerate((-6, 10, 26)):
        line(cx + side * 40, cy + 44 + dy // 2,
             cx + side * 158, cy + 30 + dy, 3, (252, 246, 232))
# flour smudge on cheek + chef hat
ellipse(cx - 88, cy + 44, 26, 16, (252, 248, 238))
rect(cx - 96, cy - 168, cx + 96, cy - 118, (252, 250, 246))
rect(cx - 96, cy - 132, cx + 96, cy - 118, (232, 226, 214))
for hx, hr in ((-70, 52), (0, 64), (70, 52)):
    circle(cx + hx, cy - 196, hr, (252, 250, 246))
ellipse(cx, cy - 168, 104, 34, (252, 250, 246))
circle(cx + 44, cy - 238, 13, RED)  # holly on hat
circle(cx + 66, cy - 228, 11, RED)
ellipse(cx + 84, cy - 246, 20, 10, GREEN)
# shushing paw over the muzzle, one toe to the lips
ellipse(cx + 74, cy + 72, 29, 34, CAT_L)
ellipse(cx + 74, cy + 72, 29, 34, CAT_L)
for k in (-16, 0, 16):
    line(cx + 74 + k, cy + 44, cx + 74 + k, cy + 66, 4, CAT_D)
ellipse(cx + 74, cy + 86, 13, 10, (246, 170, 160))  # paw pad

# flour paw prints across the floor
for i, (x, y) in enumerate(((240, 940), (330, 972), (640, 956),
                            (730, 928), (150, 982))):
    ellipse(x, y, 17, 13, (246, 240, 226))
    for k in (-16, -6, 6, 16):
        ellipse(x + k, y - 18, 6, 8, (246, 240, 226))

# warm vignette
for y in range(H):
    for x in range(0, W, 4):
        d = math.hypot(x - 512, y - 470) / 760
        if d > 0.72:
            a = min(0.42, (d - 0.72) * 1.1)
            for xx in range(x, min(W, x + 4)):
                blend(xx, y, (30, 14, 10), a)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


if __name__ == "__main__":
    out = "/output/entry.png"
    if not os.path.isdir("/output"):
        out = "entry.png"
    print("wrote", out, write_png(out), "bytes")
