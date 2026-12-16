#!/usr/bin/env python3
"""Snowman on his first beach job: a melting ice-cream seller.

Pure-stdlib procedural picture. Writes a 1024x1024 PNG to /output/entry.png
(or ./output/entry.png when /output is not writable, for local checks).
The joke, in one glance: brave grin, drooping carrot, a scoop missing from
his own belly, and a tiny crab customer paying a coin for it.
"""
import math, os, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H and a > 0:
        i = (y * W + x) * 3
        if a >= 1:
            px[i:i + 3] = bytes(c)
        else:
            for k in range(3):
                px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def blend_row(y, c1, c2, t):
    c = bytes(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3))
    px[y * W * 3:(y + 1) * W * 3] = c * W


def ellipse(cx, cy, rx, ry, c, a=1.0):
    x0, x1 = int(cx - rx - 2), int(cx + rx + 3)
    y0, y1 = int(cy - ry - 2), int(cy + ry + 3)
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d < 1.04:
                put(x, y, c, a * min(1.0, max(0.0, (1.02 - d) * 14)))


def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)


def rect(x0, y0, x1, y1, c, a=1.0):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        for x in range(max(0, int(x0)), min(W, int(x1))):
            put(x, y, c, a)


def rrect(x0, y0, x1, y1, r, c, a=1.0):
    rect(x0 + r, y0, x1 - r, y1, c, a)
    rect(x0, y0 + r, x1, y1 - r, c, a)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c, a)


def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(nodes[i], y, nodes[i + 1] + 1, y + 1, c, a)


def line(x1, y1, x2, y2, w, c, a=1.0):
    dx, dy = x2 - x1, y2 - y1
    L = max(1.0, math.hypot(dx, dy))
    steps = int(L * 2) + 1
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + dx * t, y1 + dy * t, w / 2, c, a)


def arc(cx, cy, r, a0, a1, w, c, alpha=1.0):
    steps = max(8, int(abs(a1 - a0) * r / 3))
    prev = None
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(t), cy + r * math.sin(t))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c, alpha)
        prev = p


# palette
INK = (38, 52, 74); WHITE = (255, 255, 255); SNOW = (250, 253, 255)
SHADE = (196, 225, 244); DEEP = (141, 190, 226); RED = (238, 82, 82)
CREAM = (255, 244, 214); SAND = (250, 220, 160); SAND2 = (240, 198, 122)
TEAL = (38, 178, 190); SEA = (64, 190, 205); BROWN = (122, 79, 45)
CARROT = (248, 132, 38); PINK = (255, 158, 176); GOLD = (255, 196, 64)
MINT = (150, 230, 190); CHOCO = (110, 66, 42); SKY1 = (96, 205, 240)
SKY2 = (214, 246, 252)


def background():
    for y in range(H):
        if y < 470:
            blend_row(y, SKY1, SKY2, y / 470)
        elif y < 640:
            blend_row(y, SEA, (150, 232, 222), (y - 470) / 170)
        else:
            blend_row(y, SAND, SAND2, (y - 640) / 384)
    # sun, top right, grinning at the new employee
    for i in range(12):
        t = i * math.pi / 6
        line(872 + 92 * math.cos(t), 128 + 92 * math.sin(t),
             872 + 128 * math.cos(t), 128 + 128 * math.sin(t), 13, GOLD, .85)
    circle(872, 128, 84, (255, 214, 84))
    circle(872, 128, 84, GOLD, .25)
    circle(845, 116, 9, INK); circle(899, 116, 9, INK)
    arc(872, 132, 34, .25, math.pi - .25, 8, INK)
    ellipse(820, 142, 16, 10, PINK, .7); ellipse(924, 142, 16, 10, PINK, .7)
    # clouds + gulls
    for cx, cy, s in ((150, 110, 1.0), (610, 74, .7), (330, 180, .55)):
        for dx, dy, r in ((-58, 8, 38), (0, -12, 52), (58, 8, 40), (0, 14, 46)):
            circle(cx + dx * s, cy + dy * s, r * s, WHITE, .92)
    for cx, cy in ((250, 250), (700, 215), (120, 320)):
        arc(cx - 22, cy, 24, math.pi * 1.08, math.pi * 1.72, 6, INK, .65)
        arc(cx + 22, cy, 24, math.pi * 1.28, math.pi * 1.92, 6, INK, .65)
    # sea sparkle + foam edge
    for i in range(46):
        x = (i * 173) % 1000 + 12
        y = 492 + (i * 67) % 132
        line(x, y, x + 34 + (i % 4) * 10, y, 6, WHITE, .55)
    for x in range(0, W, 64):
        ellipse(x + 32, 642 + 8 * math.sin(x / 90), 44, 13, WHITE, .8)
    # sand speckles, shells, starfish
    for i in range(90):
        circle((i * 211) % 1010 + 7, 668 + (i * 97) % 340, 3, SAND2, .8)
    for cx, cy in ((96, 930), (918, 968), (150, 790)):
        for k in range(5):
            t = -math.pi / 2 + k * 2 * math.pi / 5
            line(cx, cy, cx + 30 * math.cos(t), cy + 30 * math.sin(t), 17,
                 (255, 150, 92))
        circle(cx, cy, 11, (255, 176, 110))
    for cx, cy, c in ((880, 860, PINK), (70, 700, (255, 205, 220)),
                      (955, 740, CREAM)):
        ellipse(cx, cy, 26, 18, c)
        for k in (-14, -5, 5, 14):
            line(cx, cy + 14, cx + k, cy - 14, 4, RED, .45)



FONT = {
    'I': ("111", "010", "010", "010", "111"),
    'C': ("011", "100", "100", "100", "011"),
    'E': ("111", "100", "110", "100", "111"),
    'R': ("110", "101", "110", "101", "101"),
    'A': ("010", "101", "111", "101", "101"),
    'M': ("101", "111", "111", "101", "101"),
    'D': ("110", "101", "101", "101", "110"),
    'Y': ("101", "101", "010", "010", "010"),
    '1': ("010", "110", "010", "010", "111"),
    ' ': ("000", "000", "000", "000", "000"),
}


def text(s, cx, cy, scale, c):
    w = len(s) * 4 * scale - scale
    x = cx - w / 2
    for ch in s:
        glyph = FONT[ch]
        for r, row in enumerate(glyph):
            for col, bit in enumerate(row):
                if bit == '1':
                    rect(x + col * scale, cy - 2.5 * scale + r * scale,
                         x + (col + 1) * scale - 1,
                         cy - 2.5 * scale + (r + 1) * scale - 1, c)
        x += 4 * scale


def cart_back():
    # striped awning he proudly stands under (it is not helping)
    for i in range(10):
        x0 = 172 + i * 68
        c = RED if i % 2 == 0 else WHITE
        poly([(x0, 238), (x0 + 68, 238), (x0 + 52, 148), (x0 + 16, 148)], c)
        ellipse(x0 + 34, 240, 34, 22, c)
    rect(196, 140, 828, 152, INK, .18)
    line(205, 238, 205, 760, 14, BROWN)
    line(819, 238, 819, 760, 14, BROWN)
    # (the sun and the drips say "hot" plainly enough)


def snowman():
    # melting puddle + drip trail first, body on top
    ellipse(512, 884, 300, 52, (170, 224, 248), .9)
    ellipse(512, 876, 238, 38, (205, 240, 255), .95)
    for cx, cy, r in ((300, 902, 34), (724, 906, 42), (640, 856, 22)):
        ellipse(cx, cy, r, r * .32, (190, 232, 252), .9)
    # twig arms: left waving bravely, right serving the customer
    line(356, 610, 272, 492, 17, BROWN)
    line(272, 492, 232, 440, 12, BROWN)
    line(272, 492, 282, 426, 12, BROWN)
    line(272, 492, 324, 452, 12, BROWN)
    line(668, 612, 792, 688, 17, BROWN)
    line(792, 688, 838, 660, 12, BROWN)
    line(792, 688, 846, 700, 12, BROWN)
    # body + head, leaning a little as he softens
    ellipse(512, 668, 218, 226, SNOW)
    ellipse(512, 668, 218, 226, SHADE, .18)
    ellipse(590, 730, 104, 132, SHADE, .28)
    circle(498, 402, 158, SNOW)
    ellipse(586, 462, 62, 82, SHADE, .22)
    # a scoop is missing from his belly: he is the inventory
    circle(424, 652, 56, DEEP)
    circle(424, 646, 48, (214, 240, 252))
    arc(424, 646, 48, math.pi * .85, math.pi * 1.95, 10, DEEP)
    line(452, 692, 452, 738, 12, (190, 232, 252))
    circle(452, 748, 10, (190, 232, 252))
    # coal buttons, bow tie, apron with DAY 1 badge
    circle(528, 592, 13, INK); circle(536, 646, 13, INK)
    poly([(512, 548), (452, 522), (452, 574)], RED)
    poly([(512, 548), (572, 522), (572, 574)], RED)
    circle(512, 548, 16, (198, 44, 64))
    # (the cart counter hides his apron; the badge is pinned on the cart)



def face_and_cap():
    # vendor cap, already sliding as the head softens
    ellipse(486, 272, 132, 58, RED)
    ellipse(486, 252, 96, 44, (248, 104, 104))
    ellipse(548, 290, 84, 20, (198, 44, 64))
    circle(486, 216, 20, WHITE)
    # brave eyebrows, eyes glancing at the crab, one lid drooping
    line(408, 356, 458, 342, 11, INK)
    line(532, 342, 582, 358, 11, INK)
    ellipse(434, 392, 25, 34, WHITE); ellipse(556, 392, 25, 34, WHITE)
    circle(444, 400, 12, INK); circle(566, 400, 12, INK)
    circle(448, 395, 4, WHITE); circle(570, 395, 4, WHITE)
    ellipse(434, 368, 27, 13, SNOW)          # melting eyelid
    line(408, 376, 460, 376, 7, DEEP)
    # drooping carrot nose
    poly([(492, 420), (500, 452), (612, 486)], CARROT)
    line(528, 438, 540, 456, 6, (214, 96, 24))
    line(562, 456, 572, 470, 6, (214, 96, 24))
    # big brave grin with one tooth, cheeks, a drip off the chin
    arc(486, 452, 74, .18, math.pi - .55, 11, INK)
    rrect(458, 498, 484, 524, 5, WHITE)
    ellipse(386, 462, 34, 20, PINK, .75)
    ellipse(606, 462, 30, 18, PINK, .75)
    line(384, 520, 384, 572, 14, (190, 232, 252))
    circle(384, 586, 12, (190, 232, 252))
    line(640, 420, 640, 492, 12, (190, 232, 252), .9)
    circle(640, 506, 10, (190, 232, 252), .9)


def cone(cx, cy, s=1.0):
    # the scoop he just took out of himself, melting fast
    poly([(cx - 42 * s, cy), (cx + 42 * s, cy), (cx, cy + 118 * s)],
         (222, 158, 84))
    for k in (-28, -9, 10, 28):
        line(cx + k * s, cy + 8 * s, cx + k * .35 * s, cy + 92 * s, 5,
             (184, 116, 52), .8)
    circle(cx, cy - 34 * s, 52 * s, SNOW)
    ellipse(cx + 18 * s, cy - 16 * s, 34 * s, 30 * s, SHADE, .45)
    circle(cx - 30 * s, cy - 2 * s, 18 * s, SNOW)
    circle(cx + 34 * s, cy + 2 * s, 15 * s, SNOW)
    line(cx + 40 * s, cy + 8 * s, cx + 40 * s, cy + 52 * s, 10 * s,
         (205, 240, 255))
    circle(cx + 40 * s, cy + 62 * s, 8 * s, (205, 240, 255))
    circle(cx - 12 * s, cy - 78 * s, 13 * s, RED)      # cherry on top
    arc(cx - 2 * s, cy - 96 * s, 16 * s, math.pi * .9, math.pi * 1.7, 5,
        (70, 140, 70))


def cart_front():
    # counter with tubs of (also melting) scoops
    rrect(196, 742, 828, 786, 16, BROWN)
    for cx, c in ((292, PINK), (386, MINT)):
        rrect(cx - 44, 706, cx + 44, 752, 10, (210, 220, 228))
        circle(cx - 20, 706, 24, c); circle(cx + 16, 700, 27, c)
        line(cx + 38, 716, cx + 38, 748, 9, c)
    # striped cart body + sign
    for i in range(9):
        x0 = 222 + i * 65
        rect(x0, 786, x0 + 65, 950, RED if i % 2 == 0 else CREAM)
    rrect(222, 786, 807, 950, 18, INK, .0)
    rrect(330, 820, 694, 916, 22, WHITE)
    rrect(330, 820, 694, 916, 22, TEAL, .18)
    text("ICE CREAM", 512, 868, 11, (198, 44, 64))
    circle(292, 966, 34, INK); circle(292, 966, 15, (210, 220, 228))
    circle(732, 966, 34, INK); circle(732, 966, 15, (210, 220, 228))


def crab_customer():
    # tiny first customer, coin ready, not mentioning the puddle
    cx, cy = 884, 902
    ellipse(cx, cy + 44, 86, 16, SAND2, .8)
    for dx, dy in ((-62, 26), (-70, 6), (62, 26), (70, 6)):
        line(cx + dx * .6, cy + 18, cx + dx, cy + dy + 22, 11, (232, 92, 66))
    ellipse(cx, cy, 66, 46, (248, 112, 78))
    ellipse(cx, cy - 12, 48, 30, (255, 140, 100))
    line(cx - 24, cy - 38, cx - 30, cy - 70, 9, (232, 92, 66))
    line(cx + 24, cy - 38, cx + 30, cy - 70, 9, (232, 92, 66))
    circle(cx - 32, cy - 78, 17, WHITE); circle(cx + 32, cy - 78, 17, WHITE)
    circle(cx - 38, cy - 82, 8, INK); circle(cx + 26, cy - 82, 8, INK)
    arc(cx, cy - 6, 24, .3, math.pi - .3, 7, INK)
    ellipse(cx - 42, cy + 8, 14, 9, PINK, .8)
    ellipse(cx + 42, cy + 8, 14, 9, PINK, .8)
    # raised claw holding the coin up to the counter
    line(cx - 58, cy - 16, cx - 104, cy - 74, 14, (232, 92, 66))
    circle(cx - 112, cy - 86, 27, (248, 112, 78))
    poly([(cx - 112, cy - 86), (cx - 142, cy - 122), (cx - 96, cy - 116)],
         (248, 112, 78))
    circle(cx - 126, cy - 132, 24, GOLD)
    circle(cx - 126, cy - 132, 24, (214, 156, 32), .35)
    text("1", cx - 126, cy - 132, 7, (150, 102, 16))
    circle(cx + 84, cy - 40, 24, (248, 112, 78))
    line(cx + 56, cy - 10, cx + 78, cy - 32, 13, (232, 92, 66))



def save_png(path):
    raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack('>I', len(data)) + body +
                struct.pack('>I', zlib.crc32(body) & 0xffffffff))

    png = (b'\x89PNG\r\n\x1a\n' +
           chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) +
           chunk(b'IDAT', zlib.compress(raw, 9)) +
           chunk(b'IEND', b''))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


def main():
    background()
    cart_back()
    snowman()
    face_and_cap()
    cone(812, 636, 0.92)      # served toward the crab, cherry and all
    cart_front()
    crab_customer()
    # meltwater escaping under the cart, and his DAY 1 badge on the counter
    ellipse(512, 982, 270, 30, (170, 224, 248), .85)
    ellipse(430, 976, 150, 20, (205, 240, 255), .9)
    line(368, 786, 368, 842, 11, (190, 232, 252), .9)
    circle(368, 854, 9, (190, 232, 252), .9)
    rrect(232, 790, 340, 838, 12, GOLD)
    text("DAY 1", 286, 815, 5, INK)
    out = '/output/entry.png'
    try:
        size = save_png(out)
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           'output', 'entry.png')
        size = save_png(out)
    print(out, size)


if __name__ == '__main__':
    main()
