"""One Image: A Friendly Robot Trying to Bake Bread.

Pure-stdlib renderer (no external assets): draws a tiny flour-dusted kitchen
robot proudly holding a hilariously lopsided sourdough loaf, supersampled 2x
for smooth edges, and writes a 1024x1024 PNG to /output/entry.png.
"""

import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def span(y, x0, x1, c):
    y = int(y); x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if 0 <= y < H and x1 >= x0:
        i = (y * W + x0) * 3
        px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x, y, w, h, c):
    for yy in range(int(y * S), int((y + h) * S)):
        span(yy, x * S, (x + w) * S, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = ((yy / S - cy) / ry) ** 2
        if t <= 1:
            dx = rx * math.sqrt(1 - t)
            span(yy, (cx - dx) * S, (cx + dx) * S, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def rrect(x, y, w, h, r, c):
    rect(x + r, y, w - 2 * r, h, c)
    rect(x, y + r, w, h - 2 * r, c)
    for cx, cy in [(x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)]:
        circle(cx, cy, r, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i] * S, xs[i + 1] * S, c)


def rot_ellipse(cx, cy, rx, ry, deg, c, squash=1.0):
    a = math.radians(deg)
    pts = []
    for i in range(72):
        t = 2 * math.pi * i / 72
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        if ey < 0:
            ey *= squash          # flatter top = lopsided loaf
        pts.append((cx + ex * math.cos(a) - ey * math.sin(a),
                    cy + ex * math.sin(a) + ey * math.cos(a)))
    poly(pts, c)
    return pts


def line(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) * S))
    for i in range(n + 1):
        t = i / n
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def arc(cx, cy, r, a0, a1, w, c):
    n = 90
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        circle(cx + r * math.cos(t), cy + r * math.sin(t), w / 2, c)


# palette
CREAM = (253, 243, 222); WALL = (250, 231, 199); HALO = (255, 250, 235)
WOOD = (176, 116, 72); WOOD_D = (146, 90, 52)
TEAL = (64, 170, 168); TEAL_D = (42, 128, 130); FACE = (255, 251, 240)
INK = (43, 45, 66); PINK = (250, 150, 140); WHITE = (255, 255, 255)
CRUST = (214, 144, 66); CRUST_D = (178, 106, 44); CRUMB = (246, 205, 140)
RED = (232, 96, 84); YELLOW = (250, 196, 84)

# --- background: warm wall, halo, bunting, table ---
for yy in range(H):
    t = yy / H
    c = tuple(int(CREAM[i] + (WALL[i] - CREAM[i]) * t) for i in range(3))
    span(yy, 0, W - 1, c)
circle(512, 470, 360, HALO)
circle(512, 470, 360, HALO)
for i, col in enumerate([RED, YELLOW, TEAL, PINK, YELLOW, RED, TEAL]):
    x = 90 + i * 140
    poly([(x, 0), (x + 110, 0), (x + 55, 92)], col)
rect(0, 812, 1024, 212, WOOD)
rect(0, 812, 1024, 16, WOOD_D)
for x in range(60, 1024, 150):
    rect(x, 860, 90, 7, WOOD_D)

# --- the lopsided loaf, held high and tilted ---
rot_ellipse(590, 268, 268, 168, -16, CRUST_D, squash=0.82)
rot_ellipse(590, 256, 258, 158, -16, CRUST, squash=0.82)
rot_ellipse(560, 226, 205, 112, -16, (226, 164, 88), squash=0.8)
for dx, dy, ln in [(-150, -52, 92), (-40, -84, 108), (78, -78, 96), (168, -34, 70)]:
    a = math.radians(-16)
    cx, cy = 590 + dx * math.cos(a) - dy * math.sin(a), 256 + dx * math.sin(a) + dy * math.cos(a)
    line(cx - ln / 2, cy + 16, cx + ln / 2, cy - 16, 17, CRUMB)
    line(cx - ln / 2, cy + 22, cx + ln / 2, cy - 10, 6, CRUST_D)
# one heroic bubble bulging off the side
circle(838, 330, 52, CRUST)
circle(822, 312, 20, (226, 164, 88))

# steam hearts rising off the loaf
for hx, hy, s in [(392, 92, 17), (700, 70, 14), (520, 52, 11)]:
    circle(hx - s * 0.55, hy, s * 0.62, PINK)
    circle(hx + s * 0.55, hy, s * 0.62, PINK)
    poly([(hx - s * 1.05, hy + s * 0.25), (hx + s * 1.05, hy + s * 0.25),
          (hx, hy + s * 1.7)], PINK)

# --- arms reaching up to the loaf (behind body) ---
line(392, 660, 336, 408, 54, TEAL_D)
line(632, 660, 736, 420, 54, TEAL_D)
circle(332, 398, 40, TEAL)      # mitten hands gripping the crust
circle(742, 410, 40, TEAL)
for fx, fy in [(306, 374), (332, 362), (358, 376), (716, 384), (742, 374), (768, 388)]:
    circle(fx, fy, 15, TEAL)

# --- body ---
rrect(368, 612, 288, 228, 66, TEAL_D)
rrect(380, 612, 264, 216, 60, TEAL)
rrect(448, 676, 128, 96, 26, FACE)          # belly panel
circle(512, 712, 17, RED)                   # heart light
circle(506, 706, 6, (255, 190, 180))
for bx, col in [(478, YELLOW), (512, TEAL_D), (546, YELLOW)]:
    circle(bx, 750, 10, col)
rect(420, 828, 64, 26, TEAL_D)              # feet on the table
rect(540, 828, 64, 26, TEAL_D)

# --- head ---
rect(496, 352, 32, 40, TEAL_D)              # neck
circle(352, 512, 34, TEAL_D)                # ear knobs
circle(672, 512, 34, TEAL_D)
circle(352, 512, 16, YELLOW)
circle(672, 512, 16, YELLOW)
rrect(356, 392, 312, 248, 84, TEAL_D)
rrect(368, 392, 288, 236, 78, TEAL)
rrect(396, 424, 232, 172, 64, FACE)         # face screen
# eyes gazing up proudly at the loaf
for ex in (462, 562):
    ellipse(ex, 496, 27, 34, INK)
    circle(ex + 9, 478, 10, WHITE)
    circle(ex - 8, 508, 5, WHITE)
arc(462, 448, 30, 200, 320, 9, INK)         # raised brows
arc(562, 448, 30, 220, 340, 9, INK)
ellipse(424, 548, 26, 15, PINK)             # cheeks
ellipse(600, 548, 26, 15, PINK)
arc(512, 536, 34, 25, 155, 10, INK)         # proud open smile
ellipse(512, 562, 20, 11, (196, 84, 84))

# chef hat, slightly askew, dusted with flour
ellipse(512, 392, 128, 34, (238, 238, 240))
for hx, hy, hr in [(430, 352, 58), (512, 322, 72), (594, 352, 58)]:
    circle(hx, hy, hr, WHITE)
rrect(408, 366, 208, 44, 18, WHITE)
rect(408, 396, 208, 12, (226, 228, 232))

# flour dust everywhere it should not be
for fx, fy, fr in [(452, 330, 20), (566, 300, 15), (620, 392, 13),
                   (402, 470, 14), (640, 560, 17), (430, 640, 22),
                   (596, 700, 16), (512, 452, 9), (330, 420, 12),
                   (748, 442, 11), (470, 800, 18)]:
    circle(fx, fy, fr, WHITE)
    circle(fx + fr, fy + 4, fr * 0.55, WHITE)

# --- table props: bowl, rolling pin, flour piles ---
ellipse(196, 806, 96, 26, TEAL_D)
poly([(104, 800), (288, 800), (252, 862), (140, 862)], TEAL)
ellipse(196, 800, 92, 22, WHITE)            # flour in the bowl
line(760, 858, 936, 822, 34, (226, 184, 130))   # rolling pin
line(738, 864, 766, 856, 18, WOOD_D)
line(930, 824, 962, 816, 18, WOOD_D)
for fx, fy, fr in [(330, 866, 34), (700, 880, 26), (150, 908, 22), (880, 906, 30)]:
    ellipse(fx, fy, fr, fr * 0.36, WHITE)
for fx, fy in [(262, 640), (786, 620), (238, 520), (806, 512), (700, 240), (300, 250)]:
    circle(fx, fy, 7, YELLOW)               # sparkles
    line(fx - 18, fy, fx + 18, fy, 5, YELLOW)
    line(fx, fy - 18, fx, fy + 18, 5, YELLOW)


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * 1024 * 3
        for x in range(1024):
            a = r0 + 6 * x
            b = r1 + 6 * x
            j = o + 3 * x
            out[j] = (px[a] + px[a + 3] + px[b] + px[b + 3]) // 4
            out[j + 1] = (px[a + 1] + px[a + 4] + px[b + 1] + px[b + 4]) // 4
            out[j + 2] = (px[a + 2] + px[a + 5] + px[b + 2] + px[b + 5]) // 4
    return out


def write_png(path, rgb):
    raw = b"".join(b"\x00" + bytes(rgb[y * 3072:(y + 1) * 3072])
                   for y in range(1024))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png", downsample())
    assert size <= 1_048_576, size


if __name__ == "__main__":
    main()
