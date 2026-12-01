"""Cutest Dog Picture Showdown — golden retriever puppy portrait.

Draws a 1024x1024 PNG of a golden retriever puppy (huge glossy eyes,
tongue peeking out, red bandana, warm cream background) with a small
stdlib-only software rasterizer. No network, no file reads, deterministic.

Run:  python3 main.py
Out:  $MAKEFUN_OUTPUT_DIR/entry.png  (fallback: /output/entry.png)
"""
import math
import os
import random
import struct
import zlib

W = H = 1024

GOLD = (226, 168, 88)
GOLD_D = (198, 138, 62)
GOLD_L = (244, 205, 138)
CREAM = (250, 232, 196)


def clamp(v, a=0, b=255):
    return a if v < a else (b if v > b else v)


class Canvas:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, c, alpha=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if alpha >= 1.0:
                self.px[i], self.px[i + 1], self.px[i + 2] = c
            elif alpha > 0:
                self.px[i] = clamp(int(self.px[i] + (c[0] - self.px[i]) * alpha))
                self.px[i + 1] = clamp(int(self.px[i + 1] + (c[1] - self.px[i + 1]) * alpha))
                self.px[i + 2] = clamp(int(self.px[i + 2] + (c[2] - self.px[i + 2]) * alpha))

    def radial_bg(self, cx, cy, inner, outer):
        w, h = self.w, self.h
        maxd = math.hypot(max(cx, w - cx), max(cy, h - cy))
        for y in range(h):
            dy = y - cy
            base = y * w * 3
            for x in range(w):
                dx = x - cx
                t = math.hypot(dx, dy) / maxd
                t = t * t * 0.9
                if t > 1:
                    t = 1
                i = base + x * 3
                self.px[i] = int(inner[0] + (outer[0] - inner[0]) * t)
                self.px[i + 1] = int(inner[1] + (outer[1] - inner[1]) * t)
                self.px[i + 2] = int(inner[2] + (outer[2] - inner[2]) * t)
        for y in range(h):
            dy = (y - cy) / (h * 0.62)
            base = y * w * 3
            for x in range(w):
                dx = (x - cx) / (w * 0.62)
                d = dx * dx + dy * dy
                if d > 0.72:
                    a = min(0.28, (d - 0.72) * 0.55)
                    i = base + x * 3
                    self.px[i] = int(self.px[i] * (1 - a))
                    self.px[i + 1] = int(self.px[i + 1] * (1 - a))
                    self.px[i + 2] = int(self.px[i + 2] * (1 - a))

    def ellipse(self, cx, cy, rx, ry, c, alpha=1.0, rot=0.0):
        cosr, sinr = math.cos(rot), math.sin(rot)
        x0, x1 = int(cx - rx - 2), int(cx + rx + 2)
        y0, y1 = int(cy - ry - 2), int(cy + ry + 2)
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                dx, dy = x - cx, y - cy
                ex = dx * cosr + dy * sinr
                ey = -dx * sinr + dy * cosr
                v = (ex * ex) / (rx * rx) + (ey * ey) / (ry * ry)
                if v <= 1.0:
                    a = alpha if v <= 0.985 else alpha * max(0.0, (1.0 - v) / 0.015)
                    self.set(x, y, c, a)

    def circle(self, cx, cy, r, c, alpha=1.0):
        self.ellipse(cx, cy, r, r, c, alpha)

    def poly(self, pts, c, alpha=1.0):
        ys = [p[1] for p in pts]
        y0, y1 = int(min(ys)), int(max(ys))
        n = len(pts)
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            xs = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if (y1p <= y < y2p) or (y2p <= y < y1p):
                    t = (y - y1p) / (y2p - y1p)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(max(0, int(xs[k])), min(self.w, int(xs[k + 1]) + 1)):
                    self.set(x, y, c, alpha)

    def arc_line(self, cx, cy, r, a0, a1, c, thick=6, alpha=1.0):
        steps = int(abs(a1 - a0) * r) + 4
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            x = cx + r * math.cos(a)
            y = cy + r * math.sin(a)
            self.circle(int(x), int(y), thick // 2, c, alpha)

    def soft_shadow(self, cx, cy, rx, ry, alpha=0.16, layers=6):
        for i in range(layers, 0, -1):
            f = 1.0 + (layers - i) * 0.10
            self.ellipse(cx, cy + 6, rx * f, ry * f, (60, 40, 30), alpha / layers)

    def dots(self, cx, cy, rx, ry, n, color, seed, rmin=1, rmax=3, alpha=0.5):
        rnd = random.Random(seed)
        for _ in range(n):
            a = rnd.uniform(0, 2 * math.pi)
            rr = math.sqrt(rnd.uniform(0, 1))
            x = cx + rr * rx * math.cos(a)
            y = cy + rr * ry * math.sin(a)
            self.circle(int(x), int(y), rnd.randint(rmin, rmax), color, alpha)

    def save(self, path):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(typ, data):
            c = struct.pack(">I", len(data)) + typ + data
            return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", comp)
        png += chunk(b"IEND", b"")
        with open(path, "wb") as f:
            f.write(png)
        return len(png)


def eye(cv, cx, cy, r, dark=(38, 24, 18)):
    cv.circle(cx, cy, r, dark)
    # warm amber iris ring so the eye reads as a real puppy eye, not a bead
    cv.circle(cx, cy, int(r * 0.82), (120, 78, 40), 0.55)
    cv.circle(cx, cy, int(r * 0.62), dark)
    # big glossy highlight (upper-left) + small pinpoint sparkle (lower-right)
    cv.circle(cx - int(r * 0.32), cy - int(r * 0.36), int(r * 0.42), (255, 255, 255))
    cv.circle(cx + int(r * 0.30), cy + int(r * 0.34), int(r * 0.16), (255, 255, 255), 0.9)
    cv.circle(cx - int(r * 0.10), cy - int(r * 0.52), int(r * 0.12), (255, 255, 255), 0.75)
    # soft upper-lid shadow: a dark crescent hugging the top of the eye
    cv.arc_line(cx, cy, int(r * 0.92), math.pi * 1.08, math.pi * 1.92, (20, 12, 8), thick=10, alpha=0.35)
    cv.circle(cx, cy, int(r * 0.55), (90, 60, 40), 0.25)


def blush(cv, cx, cy, rx=42, ry=26, alpha=0.45):
    cv.ellipse(cx, cy, rx, ry, (255, 130, 140), alpha)


def fur_edge(cv, cx, cy, rx, ry, color, seed, n=26, tuft=16):
    """Scalloped fur tufts around the lower outline of an ellipse."""
    rnd = random.Random(seed)
    for i in range(n):
        a = math.pi * (0.08 + 0.84 * i / max(1, n - 1))
        x = cx + rx * math.cos(a)
        y = cy + ry * math.sin(a)
        length = tuft * rnd.uniform(0.7, 1.3)
        ang = a + math.pi / 2
        cv.poly([(x - 9, y), (x + 9, y),
                 (x + length * 0.55 * math.cos(ang) + 4, y + length * 0.55 * math.sin(ang)),
                 (x + length * math.cos(ang), y + length * math.sin(ang)),
                 (x + length * 0.55 * math.cos(ang) - 4, y + length * 0.55 * math.sin(ang))],
                color, 0.95)


def main():
    cv = Canvas()
    cv.radial_bg(512, 470, (255, 244, 214), (244, 205, 150))
    # soft warm halo behind the head so the puppy pops off the background
    cv.circle(512, 520, 330, (255, 250, 228), 0.45)
    cv.circle(512, 520, 300, (255, 246, 220), 0.35)

    # ground shadow
    cv.soft_shadow(512, 905, 300, 42)

    # body / chest
    cv.ellipse(512, 900, 300, 210, GOLD)
    cv.ellipse(512, 880, 215, 150, CREAM)
    cv.dots(512, 900, 280, 190, 500, GOLD_D, 11, alpha=0.22)

    # red bandana (triangle + knot) around the neck
    cv.poly([(330, 800), (694, 800), (512, 940)], (214, 48, 48))
    cv.poly([(330, 800), (694, 800), (512, 868)], (190, 38, 38))
    # fabric fold: a soft shadow crease down the left half and a bright
    # highlight ridge down the right half, so the cloth reads as folded
    cv.poly([(380, 806), (500, 806), (512, 928), (470, 928)], (168, 30, 30), 0.55)
    cv.poly([(524, 806), (640, 806), (560, 928), (528, 928)], (238, 92, 92), 0.45)
    cv.circle(512, 806, 26, (178, 32, 32))
    cv.ellipse(512, 800, 18, 10, (238, 80, 80), 0.8)
    cv.poly([(486, 786), (538, 786), (512, 838)], (238, 80, 80))
    cv.circle(462, 852, 9, (255, 255, 255), 0.85)
    cv.circle(566, 852, 9, (255, 255, 255), 0.85)
    cv.circle(512, 900, 9, (255, 255, 255), 0.85)

    # floppy ears (behind the head)
    cv.ellipse(268, 520, 92, 190, GOLD_D, rot=0.38)
    cv.ellipse(756, 520, 92, 190, GOLD_D, rot=-0.38)
    cv.ellipse(292, 540, 58, 150, (178, 120, 52), rot=0.38)
    cv.ellipse(732, 540, 58, 150, (178, 120, 52), rot=-0.38)
    # fur tufts at the ear tips so the ears look fluffy, not cut-out
    fur_edge(cv, 268, 520, 92, 190, GOLD_D, 31, n=10, tuft=18)
    fur_edge(cv, 756, 520, 92, 190, GOLD_D, 33, n=10, tuft=18)

    # head
    cv.ellipse(512, 520, 268, 250, GOLD)
    cv.ellipse(512, 500, 240, 220, GOLD_L, 0.5)
    fur_edge(cv, 512, 520, 268, 250, GOLD, 21)
    cv.dots(512, 520, 250, 230, 420, GOLD_D, 7, alpha=0.22)

    # muzzle
    cv.ellipse(512, 640, 150, 108, CREAM)
    cv.ellipse(512, 660, 118, 82, (253, 240, 210))

    # nose
    cv.poly([(462, 596), (562, 596), (540, 640), (512, 652), (484, 640)], (40, 24, 18))
    cv.ellipse(512, 612, 46, 20, (40, 24, 18))
    cv.ellipse(492, 604, 16, 9, (255, 255, 255), 0.9)

    # mouth line + tongue peeking out
    cv.arc_line(512, 648, 34, 0.15 * math.pi, 0.85 * math.pi, (90, 55, 35), thick=7)
    cv.ellipse(512, 726, 52, 66, (244, 110, 130))
    cv.ellipse(512, 700, 52, 40, (244, 110, 130))
    cv.ellipse(512, 742, 30, 34, (232, 88, 112))
    cv.ellipse(512, 716, 4, 26, (210, 70, 95), 0.7)

    # huge glossy eyes + happy brow arcs
    eye(cv, 392, 470, 58)
    eye(cv, 632, 470, 58)
    cv.arc_line(392, 452, 74, math.pi * 1.15, math.pi * 1.85, GOLD_D, thick=8)
    cv.arc_line(632, 452, 74, math.pi * 1.15, math.pi * 1.85, GOLD_D, thick=8)

    # blush cheeks
    blush(cv, 330, 600)
    blush(cv, 694, 600)

    # forehead cowlick: two soft overlapping tufts
    cv.ellipse(498, 292, 26, 16, GOLD_L, rot=0.5)
    cv.ellipse(522, 290, 22, 14, GOLD, rot=-0.4)

    # tiny paws at the bottom edge
    cv.ellipse(512, 1010, 120, 42, GOLD)
    cv.ellipse(470, 1000, 22, 16, CREAM)
    cv.ellipse(512, 998, 22, 16, CREAM)
    cv.ellipse(554, 1000, 22, 16, CREAM)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = cv.save(path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
