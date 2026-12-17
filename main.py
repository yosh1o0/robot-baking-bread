"""Draw a tiny flour-dusted robot proudly holding a lopsided loaf.

Pure standard library: a small deterministic raster canvas plus a
minimal PNG encoder, so the picture is identical on every run.
"""

import math
import os
import struct
import zlib
from pathlib import Path

W = H = 1024


class Canvas:
    def __init__(self, bg):
        self.px = bytearray(bytes(bg) * W * H)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(H, y1)):
            base = y * W * 3
            for x in range(max(0, x0), min(W, x1)):
                i = base + x * 3
                self.px[i:i + 3] = bytes(color)

    def ellipse(self, cx, cy, rx, ry, color, tilt=0.0):
        ct, st = math.cos(tilt), math.sin(tilt)
        r = int(max(rx, ry)) + 2
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                dx, dy = x - cx, y - cy
                u = dx * ct + dy * st
                v = -dx * st + dy * ct
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                    self.set(x, y, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def ring(self, cx, cy, r, width, color):
        for y in range(cy - r - width, cy + r + width + 1):
            for x in range(cx - r - width, cx + r + width + 1):
                d = math.hypot(x - cx, y - cy)
                if r - width <= d <= r:
                    self.set(x, y, color)

    def line(self, x0, y0, x1, y1, width, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = round(x0 + (x1 - x0) * s / steps)
            y = round(y0 + (y1 - y0) * s / steps)
            self.circle(x, y, width, color)

    def poly(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, color)

    def rrect(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)

    def save(self, path):
        raw = b"".join(b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3])
                       for y in range(H))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9))
               + chunk(b"IEND", b""))
        path.write_bytes(png)


CREAM = (252, 238, 214)
WALL = (250, 222, 178)
COUNTER = (196, 132, 84)
COUNTER_D = (164, 104, 62)
STEEL = (176, 196, 210)
STEEL_D = (120, 144, 164)
STEEL_L = (216, 232, 242)
DARK = (43, 48, 64)
ORANGE = (245, 140, 60)
RED = (226, 84, 72)
CRUST = (214, 138, 62)
CRUST_D = (172, 100, 42)
CRUMB = (250, 222, 170)
WHITE = (255, 255, 255)
FLOUR = (255, 250, 238)
PINK = (250, 178, 168)
TEAL = (84, 176, 172)


def draw():
    c = Canvas(CREAM)
    # kitchen wall tiles + window glow
    c.rect(0, 0, W, 760, WALL)
    for x in range(0, W, 128):
        c.rect(x, 0, x + 4, 760, (242, 206, 156))
    for y in range(0, 760, 128):
        c.rect(0, y, W, y + 4, (242, 206, 156))
    c.rrect(64, 70, 330, 330, 24, (255, 246, 214))
    c.rrect(64, 70, 330, 330, 24, (255, 246, 214))
    c.rect(190, 70, 204, 330, COUNTER)
    c.rect(64, 192, 330, 206, COUNTER)
    c.circle(258, 140, 34, (255, 205, 92))
    # hanging utensils right
    c.line(820, 60, 820, 190, 7, STEEL_D)
    c.ellipse(820, 238, 34, 52, STEEL)
    c.line(920, 60, 920, 170, 7, STEEL_D)
    c.rrect(888, 170, 952, 300, 16, TEAL)
    # counter
    c.rect(0, 760, W, H, COUNTER)
    c.rect(0, 760, W, 792, COUNTER_D)
    for x in range(40, W, 170):
        c.rect(x, 830, x + 90, 838, COUNTER_D)
    # flour sack left, bowl right
    c.poly([(96, 760), (120, 620), (250, 620), (276, 760)], (238, 226, 196))
    c.rect(118, 600, 252, 632, (214, 196, 158))
    c.ellipse(185, 606, 62, 20, FLOUR)
    c.ellipse(185, 700, 44, 34, ORANGE)
    c.ellipse(852, 738, 108, 34, TEAL)
    c.poly([(748, 738), (956, 738), (910, 800), (794, 800)], (66, 150, 148))
    c.ellipse(852, 730, 92, 26, FLOUR)
    # robot legs / feet behind counter line
    c.rrect(438, 700, 492, 790, 18, STEEL_D)
    c.rrect(536, 700, 590, 790, 18, STEEL_D)
    c.ellipse(458, 796, 52, 20, DARK)
    c.ellipse(572, 796, 52, 20, DARK)
    # body
    c.rrect(392, 470, 636, 730, 64, STEEL)
    c.rrect(392, 470, 636, 730, 64, STEEL)
    c.rrect(430, 520, 598, 660, 36, STEEL_L)
    c.circle(514, 572, 30, RED)
    c.circle(514, 572, 17, (255, 150, 128))
    c.rrect(462, 622, 566, 644, 10, STEEL_D)
    for i, col in enumerate((TEAL, ORANGE, RED)):
        c.circle(486 + i * 28, 633, 7, col)
    # neck + head
    c.rect(486, 440, 542, 486, STEEL_D)
    c.rrect(356, 210, 672, 452, 84, STEEL)
    c.rrect(388, 244, 640, 420, 64, DARK)
    # ears / antenna
    c.rrect(322, 300, 362, 380, 16, ORANGE)
    c.rrect(666, 300, 706, 380, 16, ORANGE)
    c.line(514, 210, 514, 128, 9, STEEL_D)
    c.circle(514, 112, 26, RED)
    c.circle(506, 104, 9, (255, 170, 150))
    # chef hat tilted on head
    c.ellipse(430, 196, 86, 52, WHITE, tilt=-0.25)
    c.ellipse(512, 168, 92, 58, WHITE, tilt=-0.1)
    c.ellipse(592, 198, 78, 48, WHITE, tilt=0.2)
    c.poly([(392, 252), (640, 222), (646, 268), (398, 298)], FLOUR)
    # face: big proud eyes looking up at loaf, open smile
    c.circle(452, 326, 34, WHITE)
    c.circle(576, 326, 34, WHITE)
    c.circle(458, 314, 17, DARK)
    c.circle(582, 314, 17, DARK)
    c.circle(464, 308, 6, WHITE)
    c.circle(588, 308, 6, WHITE)
    c.ellipse(514, 388, 34, 22, WHITE)
    c.ellipse(514, 380, 34, 16, DARK)
    c.ellipse(514, 392, 20, 10, RED)
    c.ellipse(408, 376, 26, 15, PINK)
    c.ellipse(620, 376, 26, 15, PINK)
    # arms reaching forward, presenting the loaf at chest height
    c.line(404, 560, 282, 620, 30, STEEL_D)
    c.line(624, 560, 752, 580, 30, STEEL_D)
    # hilariously lopsided loaf: one huge end, one droopy small end
    c.ellipse(514, 612, 252, 98, CRUST_D, tilt=-0.14)
    c.ellipse(514, 600, 252, 98, CRUST, tilt=-0.14)
    c.ellipse(348, 646, 88, 60, CRUST, tilt=0.5)      # droopy small end
    c.ellipse(688, 528, 118, 88, CRUST, tilt=-0.3)    # big proud end
    c.ellipse(514, 584, 196, 60, (228, 160, 84), tilt=-0.14)
    # hands gripping the loaf ends
    c.circle(282, 624, 32, STEEL)
    c.circle(756, 584, 32, STEEL)
    for dx in (-20, 0, 20):
        c.line(282 + dx, 602, 282 + dx, 570, 9, STEEL_D)
        c.line(756 + dx, 562, 756 + dx, 530, 9, STEEL_D)
    # scoring slashes
    for cx, cy in ((428, 596), (526, 570), (624, 544)):
        c.line(cx - 44, cy + 20, cx + 44, cy - 20, 11, CRUMB)
        c.line(cx - 44, cy + 20, cx + 44, cy - 20, 5, (238, 198, 132))
    # flour dusting on robot + loaf + counter
    spots = [(420, 500, 16), (600, 640, 20), (470, 680, 13), (560, 520, 11),
             (380, 300, 12), (640, 640, 14), (470, 640, 18), (700, 600, 12),
             (300, 790, 26), (700, 810, 30), (514, 830, 22), (180, 800, 18),
             (440, 430, 10), (590, 440, 12), (360, 560, 12), (660, 580, 15)]
    for x, y, r in spots:
        c.ellipse(x, y, r, max(5, r * 2 // 3), FLOUR)
    # warm steam curls rising off the fresh loaf
    for cx, cy in ((400, 540), (700, 500)):
        for s in range(26):
            t = s / 26.0
            c.circle(round(cx + 12 * math.sin(t * 6.0)),
                     round(cy - t * 44), 5, (255, 252, 244))
    # sparkle stars of pride
    for cx, cy, r in ((210, 430, 26), (828, 470, 30), (880, 350, 20),
                      (150, 540, 18)):
        c.poly([(cx, cy - r), (cx + r // 4, cy - r // 4), (cx + r, cy),
                (cx + r // 4, cy + r // 4), (cx, cy + r),
                (cx - r // 4, cy + r // 4), (cx - r, cy),
                (cx - r // 4, cy - r // 4)], (255, 196, 64))
    return c


def main() -> None:
    output_dir = Path(os.environ.get("ENTRY_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    draw().save(output_dir / "entry.png")


if __name__ == "__main__":
    main()
