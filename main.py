#!/usr/bin/env python3
"""Sofa Fluff Denial: a proud golden retriever amid exploded cushion fluff.
Stdlib-only raster cartoon, 1024x1024 PNG written to /output/entry.png
(or ./entry.png when /output is not writable, for local checks)."""
import math
import os
import struct
import zlib

SS = 2                 # supersampling factor for smooth edges
W = H = 1024
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)

# palette
INK = (58, 36, 28)
WALL_T = (94, 164, 168)
WALL_B = (62, 128, 138)
FLOOR = (176, 116, 72)
FLOOR_D = (146, 90, 52)
RUG = (196, 74, 74)
RUG_D = (164, 54, 58)
SOFA = (44, 96, 140)
SOFA_L = (66, 124, 172)
SOFA_D = (30, 68, 104)
CUSH = (84, 150, 196)
FLUFF = (252, 248, 238)
FLUFF_S = (226, 216, 196)
GOLD = (232, 164, 72)
GOLD_L = (246, 196, 110)
GOLD_D = (196, 122, 44)
CREAM = (252, 234, 196)
PINK = (244, 150, 150)
WHITE = (255, 255, 255)
BLACK = (30, 24, 22)


def put(x, y, c):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i:i + 3] = bytes(c)


def span(y, x0, x1, c):
    if y < 0 or y >= SH:
        return
    x0 = max(0, x0); x1 = min(SW - 1, x1)
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x, y, w, h, c):
    for yy in range(int(y * SS), int((y + h) * SS)):
        span(yy, int(x * SS), int((x + w) * SS) - 1, c)


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, int(cx - dx), int(cx + dx), c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ring(cx, cy, rx, ry, thick, c):
    cx, cy, rx, ry, thick = cx * SS, cy * SS, rx * SS, ry * SS, thick * SS
    for yy in range(int(cy - ry - thick), int(cy + ry + thick) + 1):
        t = (yy - cy) / (ry + thick)
        if abs(t) > 1:
            continue
        dxo = (rx + thick) * math.sqrt(1 - t * t)
        ti = (yy - cy) / max(1.0, ry - thick)
        if abs(ti) < 1:
            dxi = max(0.0, (rx - thick)) * math.sqrt(1 - ti * ti)
            span(yy, int(cx - dxo), int(cx - dxi), c)
            span(yy, int(cx + dxi), int(cx + dxo), c)
        else:
            span(yy, int(cx - dxo), int(cx + dxo), c)


def poly(pts, c):
    p = [(x * SS, y * SS) for x, y in pts]
    ys = [q[1] for q in p]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(p)
        for i in range(n):
            x0, y0 = p[i]; x1, y1 = p[(i + 1) % n]
            if (y0 <= yy < y1) or (y1 <= yy < y0):
                xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, int(xs[i]), int(xs[i + 1]), c)


def line(x0, y0, x1, y1, thick, c):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick / 2, c)


def arc(cx, cy, rx, ry, a0, a1, thick, c):
    steps = 90
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pt = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], pt[0], pt[1], thick, c)
        prev = pt


def rrect(x, y, w, h, r, c):
    rect(x + r, y, w - 2 * r, h, c)
    rect(x, y + r, w, h - 2 * r, c)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r), (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, c)


def puff(cx, cy, r):
    """One cloud of cushion fluff with a soft shaded underside."""
    circle(cx, cy + r * 0.18, r, FLUFF_S)
    circle(cx - r * 0.55, cy + r * 0.1, r * 0.62, FLUFF)
    circle(cx + r * 0.55, cy + r * 0.1, r * 0.62, FLUFF)
    circle(cx, cy - r * 0.25, r * 0.78, FLUFF)
    circle(cx - r * 0.2, cy - r * 0.45, r * 0.4, WHITE)


FONT = {
    'I': ["111", "010", "010", "010", "111"],
    'S': ["0111", "1000", "0110", "0001", "1110"],
    'A': ["0110", "1001", "1111", "1001", "1001"],
    'W': ["10001", "10001", "10101", "11011", "10001"],
    'N': ["1001", "1101", "1011", "1001", "1001"],
    'O': ["0110", "1001", "1001", "1001", "0110"],
    'T': ["11111", "00100", "00100", "00100", "00100"],
    'H': ["1001", "1001", "1111", "1001", "1001"],
    'G': ["0111", "1000", "1011", "1001", "0111"],
    '!': ["1", "1", "1", "0", "1"],
    ' ': ["00", "00", "00", "00", "00"],
}


def text(s, cx, cy, scale, c):
    widths = [len(FONT[ch][0]) for ch in s]
    total = (sum(widths) + len(s) - 1) * scale
    x = cx - total / 2
    for ch, wch in zip(s, widths):
        for r, row in enumerate(FONT[ch]):
            for col, bit in enumerate(row):
                if bit == '1':
                    rect(x + col * scale, cy + r * scale, scale * 0.92, scale * 0.92, c)
        x += (wch + 1) * scale


def scene():
    # ---- room ----
    for yy in range(0, 700):
        t = yy / 700
        c = tuple(int(WALL_T[i] + (WALL_B[i] - WALL_T[i]) * t) for i in range(3))
        rect(0, yy, W, 1, c)
    rect(0, 700, W, H - 700, FLOOR)
    for i, yy in enumerate(range(724, H, 56)):
        rect(0, yy, W, 5, FLOOR_D)
    for xx in range(60, W, 190):
        line(xx, 706, xx - 70, H, 4, FLOOR_D)
    ellipse(512, 905, 470, 105, RUG_D)
    ellipse(512, 898, 445, 96, RUG)
    ellipse(512, 898, 360, 72, (208, 92, 88))

    # crooked picture frame, knocked askew by the blast
    poly([(96, 96), (300, 70), (322, 252), (118, 282)], INK)
    poly([(112, 110), (288, 88), (306, 238), (130, 262)], (250, 240, 210))
    circle(215, 150, 34, (244, 196, 84))
    poly([(128, 252), (196, 176), (248, 232), (276, 196), (300, 240)], (110, 168, 110))
    # wall clock, also crooked (left of the speech bubble)
    circle(452, 128, 54, INK); circle(452, 128, 45, WHITE)
    line(452, 128, 452, 96, 7, INK); line(452, 128, 482, 142, 7, INK)
    circle(452, 128, 7, RUG)

    # ---- sofa: torn apart on both sides of the dog ----
    ellipse(512, 862, 440, 46, (0, 0, 0))          # contact shadow base (overpainted)
    ellipse(512, 858, 440, 44, (120, 70, 44))
    rrect(112, 430, 800, 330, 70, SOFA_D)            # backrest shell
    rrect(132, 448, 760, 300, 60, SOFA)
    rrect(150, 466, 330, 240, 46, SOFA_L)            # left back cushion
    rrect(544, 466, 330, 240, 46, SOFA_L)            # right back cushion
    # ripped seams on back cushions: dark gashes with fluff spilling
    poly([(210, 520), (330, 560), (262, 640), (196, 600)], INK)
    poly([(700, 512), (826, 548), (772, 646), (684, 596)], INK)
    for cx, cy, r in [(262, 578, 44), (316, 612, 34), (214, 618, 30),
                      (752, 578, 46), (700, 616, 34), (806, 610, 30)]:
        puff(cx, cy, r)
    # arms
    rrect(84, 560, 150, 300, 58, SOFA_D)
    rrect(790, 560, 150, 300, 58, SOFA_D)
    rrect(100, 576, 118, 268, 48, SOFA)
    rrect(806, 576, 118, 268, 48, SOFA)
    ellipse(159, 592, 56, 34, SOFA_L)
    ellipse(865, 592, 56, 34, SOFA_L)
    # seat base + two wrecked seat cushions, split either side of the dog
    rrect(150, 742, 724, 118, 36, SOFA_D)
    poly([(176, 742), (408, 724), (430, 792), (196, 812)], CUSH)   # left, deflated tilt
    poly([(616, 724), (848, 742), (828, 812), (594, 792)], CUSH)   # right, deflated tilt
    poly([(250, 756), (372, 742), (386, 786), (268, 798)], INK)    # torn-open mouths
    poly([(652, 742), (776, 756), (758, 798), (640, 786)], INK)
    # exposed springs
    for bx in (286, 330, 676, 720):
        pts = [(bx + (14 if i % 2 else -14), 748 + i * 11) for i in range(5)]
        for a, b in zip(pts, pts[1:]):
            line(a[0], a[1], b[0], b[1], 6, (200, 204, 210))
    # torn fabric flaps hanging off the seat
    poly([(404, 780), (452, 806), (414, 856)], SOFA_L)
    poly([(620, 780), (572, 806), (610, 856)], SOFA_L)
    rect(196, 856, 34, 44, INK); rect(794, 856, 34, 44, INK)        # legs

    # ---- explosion of fluff behind / around the dog ----
    for cx, cy, r in [(352, 470, 62), (672, 462, 66), (300, 580, 52), (724, 584, 54),
                      (398, 392, 48), (628, 386, 50), (512, 356, 44),
                      (238, 452, 40), (792, 446, 42), (330, 700, 46), (694, 700, 46)]:
        puff(cx, cy, r)
    # airborne puffs + motion arcs
    for cx, cy, r in [(150, 330, 30), (250, 240, 24), (782, 252, 26), (886, 356, 30),
                      (120, 470, 22), (910, 500, 24), (420, 210, 20), (620, 196, 22)]:
        puff(cx, cy, r)
    for cx, cy, rx, ry, a0, a1 in [(512, 560, 330, 300, 200, 250), (512, 560, 330, 300, 290, 340),
                                   (512, 560, 392, 356, 205, 238), (512, 560, 392, 356, 302, 335)]:
        arc(cx, cy, rx, ry, a0, a1, 7, (214, 238, 240))

    # ---- the retriever: sitting bolt upright, chin high, utterly innocent ----
    # tail thumping happily on the right, motion lines
    arc(660, 820, 120, 66, -30, 95, 44, GOLD_D)
    arc(660, 820, 120, 66, -30, 95, 30, GOLD)
    for a0, a1 in [(700, 760), (726, 724), (740, 682)]:
        line(a0, a1, a0 + 34, a1 - 12, 7, INK)
    # hind legs splayed, big paws forward
    ellipse(372, 806, 86, 58, GOLD_D)
    ellipse(652, 806, 86, 58, GOLD_D)
    ellipse(348, 848, 74, 36, GOLD)
    ellipse(676, 848, 74, 36, GOLD)
    for px in (318, 348, 378, 646, 676, 706):
        line(px, 832, px, 856, 6, GOLD_D)
    # body, chest puffed out
    ellipse(512, 690, 168, 196, GOLD)
    ellipse(512, 716, 122, 158, CREAM)
    ellipse(512, 640, 96, 104, (253, 240, 210))
    # front legs straight and prim, paws together
    rrect(438, 700, 56, 158, 26, GOLD)
    rrect(530, 700, 56, 158, 26, GOLD)
    ellipse(466, 862, 46, 26, GOLD_L)
    ellipse(558, 862, 46, 26, GOLD_L)
    for px in (450, 466, 482, 542, 558, 574):
        line(px, 848, px, 868, 5, GOLD_D)
    # a scrap of cushion fabric trapped under one prim paw
    poly([(420, 872), (506, 866), (492, 896), (432, 898)], CUSH)
    # ears: long floppy, darker gold
    ellipse(378, 420, 58, 118, GOLD_D)
    ellipse(646, 420, 58, 118, GOLD_D)
    ellipse(384, 436, 36, 88, (176, 104, 36))
    ellipse(640, 436, 36, 88, (176, 104, 36))
    # head held high
    ellipse(512, 408, 158, 142, GOLD)
    ellipse(512, 362, 132, 96, GOLD_L)
    # muzzle
    ellipse(512, 478, 92, 66, CREAM)
    ellipse(512, 448, 54, 36, (253, 240, 210))
    ellipse(512, 436, 40, 28, BLACK)                 # nose
    ellipse(498, 426, 13, 8, WHITE)                  # nose shine
    line(512, 462, 512, 486, 7, INK)
    arc(478, 486, 34, 22, 15, 150, 7, INK)           # smug little smile
    arc(546, 486, 34, 22, 30, 165, 7, INK)
    # a tuft of fluff stuck to the corner of the mouth: Exhibit A
    puff(596, 500, 26)
    puff(620, 522, 18)
    # eyes glancing sideways, brows raised in wounded innocence
    for ex in (448, 576):
        ellipse(ex, 396, 30, 34, WHITE)
        circle(ex - 13, 392, 15, BLACK)              # pupils darted left
        circle(ex - 18, 386, 5, WHITE)
    arc(448, 348, 36, 20, 200, 335, 9, GOLD_D)       # raised brows
    arc(576, 348, 36, 20, 205, 340, 9, GOLD_D)
    circle(408, 462, 26, PINK)                       # blush cheeks
    circle(616, 462, 26, PINK)
    # fluff wig perched on top of the head
    puff(452, 278, 42); puff(520, 258, 48); puff(584, 282, 40); puff(512, 292, 40)
    # collar with a shiny tag, very respectable citizen
    arc(512, 540, 104, 52, 25, 155, 26, RUG_D)
    circle(512, 600, 20, (244, 196, 84))
    circle(512, 600, 20, (244, 196, 84))
    ring(512, 600, 20, 20, 3, (196, 148, 44))
    circle(512, 600, 6, (196, 148, 44))

    # ---- fluff drifts on the floor + paw prints through them ----
    for cx, cy, r in [(170, 920, 52), (300, 952, 44), (730, 950, 46), (862, 916, 52),
                      (512, 962, 40), (96, 838, 34), (928, 842, 34), (238, 868, 32), (792, 868, 32)]:
        puff(cx, cy, r)
    for px, py in [(268, 916), (330, 946), (700, 940), (764, 908)]:
        ellipse(px, py, 15, 11, FLUFF_S)
        for dx in (-16, 0, 16):
            circle(px + dx, py - 16, 6, FLUFF_S)

    # ---- speech bubble: the denial ----
    poly([(648, 196), (612, 268), (700, 216)], WHITE)
    line(648, 196, 612, 268, 6, INK); line(612, 268, 700, 216, 6, INK)
    rrect(584, 62, 408, 140, 44, INK)
    rrect(592, 70, 392, 124, 38, WHITE)
    text("I SAW", 788, 88, 10, INK)
    text("NOTHING!", 788, 142, 10, RUG_D)


def write_png(path):
    # downsample SSxSS -> 1024x1024 (box average)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * SW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]; g += buf[i + 1]; b += buf[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    scene()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        size = write_png(out)
    except OSError:
        out = os.path.join(os.getcwd(), "entry.png")
        size = write_png(out)
    print(out, size)


if __name__ == "__main__":
    main()
