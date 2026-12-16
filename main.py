#!/usr/bin/env python3
"""Deny Everything: a golden retriever, an exploded sofa cushion, zero remorse.

Pure-stdlib editorial cartoon renderer: shapes are rasterised at 2x and
box-downscaled to a 1024x1024 PNG written to /output/entry.png.
No network, no fonts, no third-party packages, fully deterministic.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
px = bytearray(W * H * 3)

INK = (58, 36, 28)
CREAM = (250, 238, 214)
WALL = (246, 226, 190)
TEAL = (23, 112, 116)
TEAL_D = (15, 82, 88)
TEAL_L = (52, 150, 150)
GOLD = (232, 164, 62)
GOLD_L = (248, 199, 105)
GOLD_D = (196, 124, 38)
CREAM_FUR = (253, 231, 184)
FLUFF = (255, 252, 244)
FLUFF_S = (232, 222, 205)
RUG = (196, 74, 62)
RUG_D = (164, 52, 46)
WOOD = (146, 96, 58)
RED = (205, 62, 52)


def _set(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def _row(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0); x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x, y, w, h, c):
    for yy in range(int(y * S), int((y + h) * S)):
        _row(yy, int(x * S), int((x + w) * S) - 1, c)


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    cosr, sinr = math.cos(rot), math.sin(rot)
    ext = math.sqrt((rx * cosr) ** 2 + (ry * sinr) ** 2)
    exty = math.sqrt((rx * sinr) ** 2 + (ry * cosr) ** 2)
    for yy in range(int(cy - exty), int(cy + exty) + 1):
        dy = yy - cy
        # solve ellipse row span via sampling endpoints of quadratic
        # (x cos + y sin)^2/rx^2 + (-x sin + y cos)^2/ry^2 = 1
        a = (cosr / rx) ** 2 + (sinr / ry) ** 2
        b = 2 * dy * (cosr * sinr / rx ** 2 - sinr * cosr / ry ** 2)
        cc = (dy * sinr / rx) ** 2 + (dy * cosr / ry) ** 2 - 1
        disc = b * b - 4 * a * cc
        if disc < 0:
            continue
        sq = math.sqrt(disc)
        _row(yy, int(cx + (-b - sq) / (2 * a)), int(cx + (-b + sq) / (2 * a)), c)


def poly(points, c):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _row(yy, int(xs[i]), int(xs[i + 1]), c)


def disc(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def line(points, width, c):
    r = width / 2
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S / 2))
        for i in range(steps + 1):
            t = i / steps
            disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, c)


def bez(p0, p1, p2, p3, width, c):
    pts = []
    for i in range(41):
        t = i / 40; u = 1 - t
        pts.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    line(pts, width, c)


def arc(cx, cy, rx, ry, a0, a1, width, c):
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / 40),
            cy + ry * math.sin(a0 + (a1 - a0) * i / 40)) for i in range(41)]
    line(pts, width, c)


def rrect(x, y, w, h, r, c):
    rect(x + r, y, w - 2 * r, h, c)
    rect(x, y + r, w, h - 2 * r, c)
    for cx, cy in [(x + r, y + r), (x + w - r, y + r), (x + r, y + h - r), (x + w - r, y + h - r)]:
        disc(cx, cy, r, c)


def outline_poly(points, width, c=INK):
    line(points + [points[0]], width, c)


def fluff(cx, cy, r, seed=0):
    """A cloud of cushion stuffing with a soft shadow edge."""
    bumps = [(0, 0, 1.0), (-0.75, 0.25, 0.68), (0.75, 0.25, 0.7),
             (-0.4, -0.45, 0.62), (0.45, -0.42, 0.66), (0, 0.42, 0.72)]
    for dx, dy, k in bumps:
        disc(cx + dx * r, cy + dy * r + r * 0.14, r * k, FLUFF_S)
    for dx, dy, k in bumps:
        disc(cx + dx * r, cy + dy * r, r * k, FLUFF)
    arc(cx - r * 0.25, cy - r * 0.1, r * 0.42, r * 0.3, math.pi * 0.15, math.pi * 0.85, 3, FLUFF_S)


# --- tiny stroke font (grid 4 wide x 6 tall) for the caption -----------------
GLYPH = {
    'A': [[(0, 6), (2, 0), (4, 6)], [(1, 4), (3, 4)]],
    'B': [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1), (3, 3), (0, 3)], [(3, 3), (4, 4), (3, 6), (0, 6)]],
    'C': [[(4, 1), (2, 0), (0, 2), (0, 4), (2, 6), (4, 5)]],
    'D': [[(0, 0), (0, 6)], [(0, 0), (2, 0), (4, 2), (4, 4), (2, 6), (0, 6)]],
    'E': [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3, 3)]],
    'F': [[(4, 0), (0, 0), (0, 6)], [(0, 3), (3, 3)]],
    'G': [[(4, 1), (2, 0), (0, 2), (0, 4), (2, 6), (4, 6), (4, 3), (2, 3)]],
    'H': [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    'I': [[(2, 0), (2, 6)], [(0, 0), (4, 0)], [(0, 6), (4, 6)]],
    'J': [[(4, 0), (4, 5), (2, 6), (0, 5)]],
    'K': [[(0, 0), (0, 6)], [(4, 0), (0, 3), (4, 6)]],
    'L': [[(0, 0), (0, 6), (4, 6)]],
    'M': [[(0, 6), (0, 0), (2, 3), (4, 0), (4, 6)]],
    'N': [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    'O': [[(2, 0), (4, 1), (4, 5), (2, 6), (0, 5), (0, 1), (2, 0)]],
    'P': [[(0, 6), (0, 0), (3, 0), (4, 1), (3, 3), (0, 3)]],
    'R': [[(0, 6), (0, 0), (3, 0), (4, 1), (3, 3), (0, 3)], [(2, 3), (4, 6)]],
    'S': [[(4, 1), (2, 0), (0, 1), (0, 3), (4, 3), (4, 5), (2, 6), (0, 5)]],
    'T': [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    'U': [[(0, 0), (0, 5), (2, 6), (4, 5), (4, 0)]],
    'V': [[(0, 0), (2, 6), (4, 0)]],
    'X': [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    'W': [[(0, 0), (1, 6), (2, 2), (3, 6), (4, 0)]],
    'Y': [[(0, 0), (2, 3), (4, 0)], [(2, 3), (2, 6)]],
    '.': [[(2, 6), (2, 5.6)]],
    "'": [[(2, 0), (2, 1.2)]],
    '!': [[(2, 0), (2, 4)], [(2, 6), (2, 5.6)]],
    ',': [[(2, 5), (1.6, 6.4)]],
}


def text(s, cx, y, size, c, width=7):
    adv = size * 0.78
    x = cx - adv * len(s) / 2
    for ch in s:
        for stroke in GLYPH.get(ch, []):
            line([(x + gx * size / 6, y + gy * size / 6) for gx, gy in stroke], width, c)
        x += adv


def draw():
    # ---- room ----
    rect(0, 0, 1024, 1024, WALL)
    rect(0, 760, 1024, 264, WOOD)
    for i in range(6):
        line([(0, 792 + i * 42), (1024, 792 + i * 42)], 3, (122, 78, 46))
    ellipse(512, 905, 470, 105, RUG)
    ellipse(512, 905, 400, 82, RUG_D)
    ellipse(512, 905, 330, 60, RUG)
    # crooked picture frame (collateral damage)
    poly([(96, 96), (300, 72), (318, 238), (114, 262)], INK)
    poly([(112, 112), (288, 90), (302, 226), (128, 246)], (188, 216, 222))
    disc(240, 140, 26, (250, 205, 90))
    poly([(128, 246), (190, 168), (244, 224), (272, 188), (302, 226)], TEAL)
    line([(150, 96), (196, 60)], 5, INK)
    # window light, right
    rrect(756, 70, 196, 250, 14, (252, 244, 214))
    rrect(756, 70, 196, 250, 14, (252, 244, 214))
    line([(854, 70), (854, 320)], 10, WOOD)
    line([(756, 195), (952, 195)], 10, WOOD)
    outline_poly([(756, 70), (952, 70), (952, 320), (756, 320)], 8, WOOD)
    fluff(905, 92, 26)  # stuffing reached the window frame

    # ---- sofa ----
    rrect(96, 372, 832, 330, 56, TEAL_D)                    # back shadow mass
    rrect(110, 356, 804, 320, 52, TEAL)                     # back
    rrect(140, 386, 330, 220, 40, TEAL_L)                   # left back cushion
    rrect(554, 386, 330, 220, 40, TEAL_L)                   # right back cushion
    # intact left seat cushion, slightly askew
    poly([(150, 636), (462, 620), (478, 724), (164, 742)], TEAL_L)
    outline_poly([(150, 636), (462, 620), (478, 724), (164, 742)], 6, TEAL_D)
    # THE exploded right/centre cushion: torn shell the dog sits in
    poly([(470, 628), (880, 612), (904, 726), (486, 748)], (240, 226, 196))
    poly([(470, 628), (880, 612), (904, 726), (486, 748)], (240, 226, 196))
    # jagged burst seam
    seam = [(492, 736), (560, 668), (612, 724), (676, 650), (730, 716),
            (796, 648), (848, 714), (896, 700)]
    line(seam, 9, INK)
    line([(520, 640), (600, 700), (690, 632), (780, 694), (862, 626)], 5, (196, 170, 128))
    # armrests
    rrect(78, 520, 118, 240, 44, TEAL)
    rrect(828, 520, 118, 240, 44, TEAL)
    ellipse(137, 540, 58, 34, TEAL_L)
    ellipse(887, 540, 58, 34, TEAL_L)
    rect(120, 752, 34, 52, INK)
    rect(870, 752, 34, 52, INK)
    fluff(150, 520, 30)                                     # on left arm
    fluff(890, 512, 34)                                     # on right arm

    # torn cushion shell cradling the dog, fabric flaps peeled back
    poly([(286, 618), (392, 566), (470, 624), (560, 560), (648, 622), (738, 572),
          (760, 742), (690, 700), (612, 756), (512, 706), (414, 758), (330, 706),
          (268, 744)], (242, 228, 198))
    poly([(286, 618), (392, 566), (430, 660), (330, 706), (268, 744)], TEAL)
    poly([(738, 572), (648, 622), (612, 756), (690, 700), (760, 742)], TEAL)
    line([(300, 730), (380, 676), (452, 730), (540, 668), (624, 728), (706, 674), (752, 724)], 8, INK)
    # ---- stuffing drifts behind / around the dog ----
    for cx, cy, r in [(430, 640, 62), (640, 622, 74), (820, 646, 60),
                      (350, 700, 52), (900, 712, 48), (540, 668, 56)]:
        fluff(cx, cy, r)

    # ---- tail (wagging, unbothered) ----
    bez((700, 720), (820, 700), (872, 596), (838, 500), 46, GOLD_D)
    bez((700, 720), (820, 700), (872, 596), (838, 500), 30, GOLD)
    arc(862, 520, 58, 88, -0.9, 0.9, 7, INK)
    arc(896, 520, 58, 88, -0.9, 0.9, 7, INK)

    # ---- dog body: sitting proudly in the wreckage ----
    ellipse(512, 668, 168, 128, GOLD_D)                     # haunch shadow
    ellipse(512, 656, 160, 124, GOLD)                       # haunches
    ellipse(512, 600, 118, 132, GOLD)                       # chest
    ellipse(512, 626, 84, 104, CREAM_FUR)                   # chest blaze
    # front legs, planted like a statue
    for x in (452, 540):
        rrect(x, 640, 44, 128, 20, GOLD)
        ellipse(x + 22, 772, 34, 18, GOLD_L)                # paw
        line([(x + 3, 652), (x + 3, 756)], 5, GOLD_D)
        line([(x + 41, 652), (x + 41, 756)], 5, GOLD_D)
        line([(x + 10, 766), (x + 10, 780)], 4, GOLD_D)
        line([(x + 24, 768), (x + 24, 782)], 4, GOLD_D)
    # one paw rests proprietorially on a fluff pile
    fluff(596, 778, 40)
    ellipse(578, 762, 36, 18, GOLD_L)

    # ---- head: chin up, eyes sliding sideways, total innocence ----
    ellipse(408, 392, 52, 104, GOLD_D, rot=0.28)            # left ear
    ellipse(616, 392, 52, 104, GOLD_D, rot=-0.28)           # right ear
    ellipse(414, 398, 34, 82, GOLD, rot=0.28)
    ellipse(610, 398, 34, 82, GOLD, rot=-0.28)
    ellipse(512, 368, 128, 116, GOLD)                       # skull
    ellipse(512, 330, 104, 78, GOLD_L)                      # forehead light
    ellipse(512, 440, 78, 58, CREAM_FUR)                    # muzzle
    ellipse(512, 414, 34, 24, INK)                          # nose
    ellipse(500, 406, 11, 7, (120, 96, 88))                 # nose shine
    line([(512, 436), (512, 456)], 6, INK)
    arc(512, 448, 34, 22, 0.25, math.pi - 0.25, 6, INK)    # smug little mouth
    arc(512, 478, 92, 52, 0.15, math.pi - 0.15, 20, RED)   # collar
    disc(512, 532, 17, (250, 205, 90))                       # tag
    disc(512, 532, 17, (250, 205, 90))
    # eyes: half-lidded, glancing hard left (away from the evidence)
    for cx in (458, 566):
        ellipse(cx, 352, 27, 21, (255, 255, 255))
        disc(cx - 11, 354, 11, INK)
        disc(cx - 15, 349, 4, (255, 255, 255))
        arc(cx, 346, 28, 20, math.pi * 1.05, math.pi * 1.95, 9, GOLD_D)  # heavy lid
    # raised innocent brows
    arc(458, 316, 30, 16, math.pi * 1.1, math.pi * 1.9, 8, GOLD_D)
    arc(566, 316, 30, 16, math.pi * 1.1, math.pi * 1.9, 8, GOLD_D)
    # evidence: fluff on head and nose that he has not noticed
    fluff(566, 262, 34)
    fluff(548, 402, 17)
    fluff(430, 300, 20)

    # ---- foreground stuffing explosion ----
    for cx, cy, r in [(180, 812, 54), (330, 852, 66), (700, 848, 62),
                      (862, 806, 52), (512, 876, 46), (96, 724, 40),
                      (936, 690, 42), (250, 742, 38), (770, 756, 40)]:
        fluff(cx, cy, r)
    # airborne tufts
    for cx, cy, r in [(300, 420, 24), (716, 356, 28), (790, 470, 20),
                      (238, 540, 20), (660, 250, 22), (360, 250, 18)]:
        fluff(cx, cy, r)

    # ---- caption banner ----
    rrect(62, 918, 900, 84, 20, INK)
    text("IT EXPLODED. I WAS NOWHERE NEAR IT.", 512, 944, 30, CREAM, width=5)


def write_png(path):
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + 6 * x; i1 = r1 + 6 * x; j = o + 3 * x
            out[j] = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) // 4
            out[j + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) // 4
            out[j + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) // 4
    raw = b''.join(b'\x00' + bytes(out[y * 3072:(y + 1) * 3072]) for y in range(1024))

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


if __name__ == '__main__':
    draw()
    target = os.environ.get('OUTPUT_PATH', '/output/entry.png')
    try:
        n = write_png(target)
    except OSError:
        n = write_png('entry.png')
        target = 'entry.png'
    print(f'wrote {target} ({n} bytes, 1024x1024)')
