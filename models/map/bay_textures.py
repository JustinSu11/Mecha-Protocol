"""Draws the pictures of the big hangar bay (docs/maps/hangar-look.md): python bay_textures.py <out folder>

trim: one sheet for every modeled piece of the bay. It tiles sideways, 128 studs a turn at 16 pixels a stud. Each row in
ROWS is a material of its own (white armor, graphite, orange, vents, cells, grating, beams, pipes, hazard, lamps), and
bay.py lays the faces of its meshes on the rows. So one SurfaceAppearance dresses the whole bay, and no wall shows one
texture. Alpha is a TintMask: only the orange row takes the color of its SurfaceAppearance.
marks: painted signs, numbers, stains and tire tracks, see-through everywhere else. They lie on the floor and the walls.
floor: polished concrete that tiles both ways, 128 studs a turn.
screens: what the big displays show. Everything on it glows.

What failed on Dock 01 is left out on purpose: blotches, chips and dirt in the middle of a plate read as stone. Paint
stays clean there, wear sits only on edges, and small printed marks carry the detail.
"""

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from textures import color, mix, noise, step

N = 2048
PX = 16  # pixels a stud
# Rows of the trim sheet in pixels from the top.
ROWS = {
    "white": (0, 512),
    "graphite": (512, 832),
    "orange": (832, 1024),
    "vent": (1024, 1216),
    "cell": (1216, 1344),
    "plain white": (1344, 1376),
    "plain orange": (1376, 1408),
    "grate": (1408, 1504),
    "edge": (1504, 1536),
    "beam": (1536, 1664),
    "pipes": (1664, 1792),
    "hazard": (1792, 1888),
    "dark": (1888, 1920),
    "plain graphite": (1920, 1952),
    "cool": (1952, 1984),
    "warm": (1984, 2016),
    "steel": (2016, 2048),
}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
WHITE, GRAPHITE, ORANGE, HAZARD, BLACK, STEEL = (color(c) for c in ("bdbab2", "4c5054", "f4efe6", "f0b429", "202326", "a9adb0"))
ORANGE_TINT = color("e8761e")


def font(size, path=FONT):
    return ImageFont.truetype(path, size)


class Sheet:
    """The layers of one picture. Everything drawn on it wraps around sideways."""

    def __init__(self, width=N, height=N, seed=1):
        self.w, self.h = width, height
        self.y, self.x = np.mgrid[0:height, 0:width].astype(np.float32)
        self.paint = np.zeros((height, width, 3), np.float32)
        self.high = np.zeros((height, width), np.float32)
        self.rough = np.full((height, width), 0.5, np.float32)
        self.metal = np.zeros((height, width), np.float32)
        self.glow = np.zeros((height, width), np.float32)
        self.tint = np.zeros((height, width), np.float32)
        self.wear = noise(seed, 40, 300, (height, width)).astype(np.float32)
        self.fine = noise(seed + 1, 80, 700, (height, width)).astype(np.float32)
        self.wide = noise(seed + 2, 1, 6, (height, width)).astype(np.float32)

    def fill(self, name, paint, rough, metal=0.0):
        a, b = ROWS[name]
        self.paint[a:b], self.rough[a:b], self.metal[a:b] = paint, rough, metal

    def window(self, x0, y0, x1, y1, more):
        """Rows and wrapped columns around a box, with the coordinates of their pixels."""
        ys = np.arange(max(int(y0 - more), 0), min(int(y1 + more) + 1, self.h))
        xs = np.arange(int(x0 - more), int(x1 + more) + 1)
        return np.ix_(ys, xs % self.w), xs[None, :].astype(np.float32), ys[:, None].astype(np.float32)

    def box(self, x0, y0, x1, y1, r=6.0, cut=0.0, more=14):
        """How far each pixel is outside a box with round or cut corners. Negative is inside."""
        at, x, y = self.window(x0, y0, x1, y1, more)
        dx, dy = np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2, np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2
        if cut:
            return at, np.maximum(np.maximum(dx, dy), (dx + dy + cut) * 0.7071)
        return at, np.hypot(np.maximum(dx + r, 0), np.maximum(dy + r, 0)) + np.minimum(np.maximum(dx + r, dy + r), 0) - r

    def groove(self, x0, y0, x1, y1, r=6.0, cut=0.0, width=4.0, deep=9.0, worn=0.35, dark=0.62):
        """A gap around a plate, with bare steel on its lips."""
        at, d = self.box(x0, y0, x1, y1, r, cut, 64)
        inside = 1 - step(width * 0.35, width * 0.5 + 1, np.abs(d))
        self.high[at] = self.high[at] - deep * inside
        lip = step(width * 0.5, width * 0.5 + 1.5, np.abs(d)) * (1 - step(width * 0.5 + 2, width * 0.5 + 8, np.abs(d)))
        chip = lip * step(0.64, 0.72, self.wear[at]) * worn
        self.bare(at, chip)
        # Dust and shadow gather beside the gap.
        near = 1 - step(0, 60, np.abs(d))
        self.paint[at] *= (1 - 0.16 * near)[..., None]
        self.paint[at] = mix(self.paint[at], BLACK, inside * dark)
        self.rough[at] = np.where(inside > 0.5, 0.85, self.rough[at])

    def raised(self, x0, y0, x1, y1, r=5.0, cut=0.0, high=8.0, paint=None, worn=0.4, slope=4.0, rough=None, metal=None):
        """A plate that stands out, or one sunk in when `high` is negative."""
        at, d = self.box(x0, y0, x1, y1, r, cut)
        on = 1 - step(-slope, 0, d)
        self.high[at] = self.high[at] + high * on
        inside = d < 0
        if paint is not None:
            self.paint[at] = np.where(inside[..., None], paint, self.paint[at])
        if rough is not None:
            self.rough[at] = np.where(inside, rough, self.rough[at])
        if metal is not None:
            self.metal[at] = np.where(inside, metal, self.metal[at])
        under = step(0, 1, d) * (1 - step(1, 12, d)) if high > 0 else (d <= 0) * (1 - step(0, 14, -d))
        self.paint[at] *= (1 - 0.34 * under)[..., None]
        edge = (1 - step(1.5, 5, np.abs(d + slope))) * worn * step(0.60, 0.72, self.wear[at])
        self.bare(at, edge)

    def bare(self, at, much):
        self.paint[at] = mix(self.paint[at], STEEL, much)
        self.metal[at] = np.maximum(self.metal[at], much)
        self.rough[at] = self.rough[at] * (1 - much) + 0.38 * much

    def bolt(self, cx, cy, r=5.0, high=6.0):
        at, x, y = self.window(cx, cy, cx, cy, r + 8)
        d = np.hypot(x - cx, y - cy)
        self.high[at] = self.high[at] + high * (1 - step(r - 3, r, d)) - high * 0.4 * (1 - step(r * 0.25, r * 0.45, d))
        self.paint[at] *= (1 - 0.4 * step(r - 1, r, d) * (1 - step(r, r + 6, d)))[..., None]
        self.bare(at, 0.35 * (1 - step(r - 3, r - 1, d)))

    def stripes(self, x0, y0, x1, y1, a, b, every=48, lean=1.0):
        at, x, y = self.window(x0, y0, x1, y1, 0)
        on = ((x + (y - y0) * lean) % every) < every / 2
        self.paint[at] = np.where(on[..., None], a, b)

    def words(self, text, x, y, size, paint, how=0.9, path=FONT, anchor="lt"):
        """Printed letters. They wear off a little, like stencils."""
        picture = Image.new("L", (self.w, self.h))
        ImageDraw.Draw(picture).text((x, y), text, fill=255, font=font(size, path), anchor=anchor)
        box = picture.getbbox()
        if not box:
            return
        at = np.s_[box[1] : box[3], box[0] : box[2]]
        ink = np.asarray(picture, np.float32)[at] / 255 * how * (1 - 0.7 * step(0.66, 0.78, self.wear[at]))
        self.paint[at] = mix(self.paint[at], paint, ink)

    def save(self, folder, name, strength=0.22, ground=True, tint=False):
        shade = 1 + (0.05 * (self.wide - 0.5) + 0.035 * (self.fine - 0.5)) * (self.glow < 0.1)
        picture = np.clip(self.paint * shade[..., None], 0, 1)
        high = self.high + self.fine * 0.5
        dx = (np.roll(high, -1, 1) - np.roll(high, 1, 1)) * strength
        dy = (np.roll(high, -1, 0) - np.roll(high, 1, 0)) * strength
        n = np.dstack([-dx, dy, np.ones_like(high)])
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        rough = np.clip(self.rough + 0.10 * (self.wear - 0.5) + 0.08 * (self.wide - 0.5), 0.05, 1)
        put = lambda key, a: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(folder, f"{name}_{key}.png"))
        put("color", np.dstack([picture, self.tint]) if tint else picture)
        put("normal", n * 0.5 + 0.5)
        put("rough", rough)
        put("metal", self.metal)
        if self.glow.any():
            put("glow", self.glow)


def trim(folder):
    s = Sheet(seed=101)
    pick = np.random.default_rng(7)

    # White armor: plates of different lengths, so a wall that takes its pieces from here and there never repeats.
    s.fill("white", WHITE, 0.46)
    a, b = ROWS["white"]
    x, wide = 0, [408, 296, 520, 328, 496]
    for i, w in enumerate(wide):
        x1 = x + w
        # Each plate has its own age.
        s.paint[a:b, x:x1] *= 1 + pick.uniform(-0.045, 0.02)
        split = [None, 200, 330, 140, None][i]
        cut = 26 if i % 2 else 0
        parts = [(a + 5, b - 5)] if split is None else [(a + 5, a + split), (a + split, b - 5)]
        for y0, y1 in parts:
            s.groove(x + 3, y0, x1 - 3, y1, 7, cut)
            for cx in (x + 24, x1 - 24):
                for cy in (y0 + 22, y1 - 22):
                    if not cut:
                        s.bolt(cx, cy, 5.5)
        x = x1
    # What makes each plate its own: a hatch, a latch row, a slot, a stencil.
    s.groove(70, 90, 330, 300, 10, 30, 4, 7)
    s.raised(96, 118, 176, 146, 5, high=-7, paint=BLACK)
    s.raised(104, 124, 168, 140, 4, high=6, paint=STEEL, metal=0.9, rough=0.4)
    s.words("B-04", 200, 112, 34, GRAPHITE)
    s.words("LIFT POINT", 74, 330, 18, GRAPHITE)
    for k in range(5):
        s.raised(440 + k * 48, 70, 470 + k * 48, 140, 4, high=-6, paint=GRAPHITE * 0.8)
    s.raised(432, 300, 676, 420, 6, 18, 6)
    s.words("CAUTION", 554, 344, 30, ORANGE_TINT * 0.9, anchor="mm")
    s.words("HIGH VOLTAGE", 554, 380, 18, GRAPHITE, anchor="mm")
    s.stripes(438, 404, 670, 414, HAZARD, BLACK, 24)
    s.groove(760, 60, 1170, 250, 8, 0, 4, 6)
    for k in range(6):
        s.bolt(780 + k * 74, 78, 4.5)
        s.bolt(780 + k * 74, 232, 4.5)
    s.raised(790, 380, 1160, 460, 6, 0, -8, paint=GRAPHITE * 0.7)
    for k in range(9):
        s.raised(800 + k * 40, 388, 826 + k * 40, 452, 3, high=7, paint=GRAPHITE)
    s.words("ACCESS 12", 790, 346, 20, GRAPHITE)
    s.words("NO STEP", 1270, 60, 20, GRAPHITE)
    s.raised(1300, 200, 1480, 380, 90, 0, 5)
    s.raised(1336, 236, 1444, 344, 54, 0, -6)
    s.raised(1366, 266, 1414, 314, 24, 0, 8, paint=STEEL, metal=0.9)
    s.stripes(1600, 444, 1800, 458, HAZARD, BLACK, 28)
    s.groove(1596, 40, 1800, 400, 8, 24, 4, 7)
    s.groove(1816, 40, 2010, 400, 8, 24, 4, 7)
    s.words("DECK 3", 1698, 356, 22, GRAPHITE, 0.85, anchor="mm")
    for k in range(4):
        s.raised(1850, 90 + k * 60, 1976, 126 + k * 60, 5, high=-6, paint=GRAPHITE * 0.8)

    # Graphite armor.
    s.fill("graphite", GRAPHITE, 0.5, 0.15)
    a, b = ROWS["graphite"]
    x = 0
    for i, w in enumerate([352, 480, 256, 544, 416]):
        s.paint[a:b, x : x + w] *= 1 + pick.uniform(-0.08, 0.06)
        s.groove(x + 3, a + 5, x + w - 3, b - 5, 7, 22 if i in (1, 3) else 0, dark=0.75)
        for cx in (x + 22, x + w - 22):
            for cy in (a + 40, (a + b) // 2, b - 40):
                s.bolt(cx, cy, 5)
        x += w
    s.groove(390, a + 60, 790, b - 60, 8, 30, 4, 7)
    s.raised(430, a + 100, 560, a + 150, 5, high=-6, paint=BLACK)
    s.words("COOLANT  A2", 590, a + 104, 26, WHITE * 0.95)
    s.stripes(590, a + 150, 760, a + 160, HAZARD, BLACK, 24)
    s.raised(900, a + 60, 1040, b - 60, 60, 0, 6)
    s.raised(1140, a + 50, 1580, a + 130, 6, 0, -7, paint=BLACK)
    for k in range(10):
        s.raised(1150 + k * 43, a + 58, 1180 + k * 43, a + 122, 3, high=6, paint=GRAPHITE * 0.9)
    s.words("SERVICE", 1150, a + 160, 40, WHITE * 0.95)
    s.groove(1690, a + 60, 2000, b - 60, 8, 0, 4, 7)
    s.raised(1720, a + 90, 1790, b - 90, 5, high=5, paint=GRAPHITE * 1.2)
    s.stripes(1810, b - 84, 1980, b - 74, HAZARD, BLACK, 24)

    # Orange, printed white here and tinted in the game, so a part of the ring can get a color of its own.
    s.fill("orange", ORANGE, 0.42)
    a, b = ROWS["orange"]
    s.tint[a:b] = 1
    x = 0
    for i, w in enumerate([512, 384, 640, 512]):
        s.paint[a:b, x : x + w] *= 1 + pick.uniform(-0.05, 0.02)
        s.groove(x + 3, a + 5, x + w - 3, b - 5, 6, 20 if i % 2 else 0)
        for cx in (x + 22, x + w - 22):
            for cy in (a + 24, b - 24):
                s.bolt(cx, cy, 5)
        x += w
    s.words("MAX LOAD 900 T", 80, a + 70, 44, BLACK, 0.9)
    s.groove(560, a + 40, 850, b - 40, 8, 0, 4, 6)
    s.words("CRANE 02", 1000, a + 74, 40, BLACK, 0.9)
    for k in range(5):
        s.raised(1600 + k * 80, a + 60, 1650 + k * 80, b - 60, 5, high=-7, paint=BLACK)

    # Louvers in a frame.
    s.fill("vent", GRAPHITE * 0.62, 0.55, 0.3)
    a, b = ROWS["vent"]
    for x0 in range(0, N, 256):
        s.raised(x0 + 6, a + 8, x0 + 250, b - 8, 6, 14, 5, paint=GRAPHITE * 0.95)
        s.raised(x0 + 24, a + 26, x0 + 232, b - 26, 4, 0, -12, paint=BLACK * 0.8)
        for k in range(7):
            s.raised(x0 + 26, a + 30 + k * 20, x0 + 230, a + 42 + k * 20, 2, 0, 10, paint=GRAPHITE * 0.85, slope=8)
        for cx in (x0 + 15, x0 + 241):
            for cy in (a + 17, b - 17):
                s.bolt(cx, cy, 4)

    # Rows of cushioned cells, like the walls of the MechLab in MechWarrior 5: Clans.
    s.fill("cell", GRAPHITE * 0.55, 0.6, 0.2)
    a, b = ROWS["cell"]
    for x0 in range(0, N, 64):
        for k in range(2):
            s.raised(x0 + 5, a + 5 + k * 63, x0 + 59, a + 58 + k * 63, 12, 0, 9, paint=GRAPHITE * (0.95 if (x0 // 64 + k) % 7 else 0.75), slope=12, worn=0)
    # The same paints without any detail, for small pieces.
    s.fill("plain white", WHITE, 0.46)
    s.fill("plain orange", ORANGE, 0.42)
    s.fill("plain graphite", GRAPHITE, 0.5, 0.15)
    # The chamfers of everything dark. Bright steel there drew a white line around each plate, like a cartoon.
    s.fill("edge", GRAPHITE * 1.35, 0.42, 0.3)
    s.tint[slice(*ROWS["plain orange"])] = 1

    # Bar grating over a dark pit.
    s.fill("grate", BLACK * 0.5, 0.8)
    a, b = ROWS["grate"]
    on = np.maximum((s.x[a:b] % 16) < 5, (s.y[a:b] % 32) < 5)
    s.paint[a:b] = np.where(on[..., None], STEEL * 0.62, s.paint[a:b])
    s.high[a:b] = np.where(on, 6, -6)
    s.metal[a:b] = on * 0.8
    s.rough[a:b] = np.where(on, 0.45, 0.9)

    # The face of a rolled beam: flanges, stiffeners and bolts.
    s.fill("beam", GRAPHITE * 0.78, 0.5, 0.35)
    a, b = ROWS["beam"]
    s.raised(0, a + 2, N, a + 24, 0, 0, 9, slope=5)
    s.raised(0, b - 24, N, b - 2, 0, 0, 9, slope=5)
    for x0 in range(0, N, 256):
        s.raised(x0 + 8, a + 28, x0 + 26, b - 28, 3, 0, 6)
        s.raised(x0 + 100, a + 30, x0 + 172, b - 30, 5, 0, 5)
        for cx in (x0 + 114, x0 + 136, x0 + 158):
            for cy in (a + 44, b - 44):
                s.bolt(cx, cy, 5)

    # A tray of pipes and cables.
    s.fill("pipes", BLACK, 0.7)
    a, b = ROWS["pipes"]
    low = a
    for size, paint, metal in ((26, STEEL * 0.8, 0.8), (18, ORANGE_TINT * 0.9, 0), (14, BLACK * 1.6, 0), (14, BLACK * 1.6, 0), (30, WHITE * 0.85, 0), (12, HAZARD * 0.9, 0), (14, BLACK * 1.6, 0)):
        at = np.s_[low : low + size]
        t = (s.y[at] - low + 0.5) / size * 2 - 1
        s.high[at] = np.sqrt(np.clip(1 - t * t, 0, 1)) * size * 0.45
        s.paint[at], s.metal[at], s.rough[at] = paint, metal, 0.42
        s.paint[at] *= (1 - 0.5 * np.abs(t) ** 5)[..., None]
        low += size
    for x0 in range(40, N, 256):
        s.raised(x0, a, x0 + 22, b, 2, 0, 16, paint=GRAPHITE, metal=0.5)
        s.bolt(x0 + 11, a + 12, 4)
        s.bolt(x0 + 11, b - 12, 4)

    # Hazard stripes with worn paint.
    a, b = ROWS["hazard"]
    s.stripes(0, a, N, b - 1, HAZARD, BLACK, 128, 1)
    s.paint[b - 1 : b] = BLACK
    s.rough[a:b] = 0.5
    rub = step(0.74, 0.84, s.wear[a:b]) * 0.4
    s.paint[a:b] = mix(s.paint[a:b], GRAPHITE, rub)

    s.fill("dark", BLACK, 0.7)
    for name, light in (("cool", color("eef6ff")), ("warm", color("ffe9c8"))):
        a, b = ROWS[name]
        s.paint[a:b], s.rough[a:b], s.glow[a:b] = light, 0.3, 1
        seams = (s.x[a:b] % 256) < 5
        s.paint[a:b][seams], s.glow[a:b][seams] = BLACK, 0
    s.fill("steel", STEEL * 0.92, 0.4, 0.75)
    s.save(folder, "trim", tint=True)


def floor(folder):
    """Polished concrete in cast fields, with cut joints. Each field has its own age, is darker toward its joints and rubbed
    bright where feet and tracks go. No hard blotches: those read as stone on Dock 01."""
    s = Sheet(seed=211)
    s.paint[:] = color("9a9b99")
    s.rough[:] = 0.34
    pick = np.random.default_rng(5)
    grain = noise(215, 300, 1000, (N, N))
    cloud, broad = noise(216, 3, 60, (N, N)), noise(217, 1, 5, (N, N))
    s.paint *= (1 + 0.10 * (grain - 0.5) + 0.20 * (cloud - 0.5) + 0.18 * (broad - 0.5))[..., None]
    s.rough += 0.26 * (cloud - 0.5)
    for i in range(4):
        for j in range(4):
            at = np.s_[i * 512 : i * 512 + 512, j * 512 : j * 512 + 512]
            s.paint[at] *= 1 + pick.uniform(-0.09, 0.07)
            s.rough[at] += pick.uniform(-0.07, 0.07)
    for axis in (s.x, s.y):
        d = np.abs((axis + 256) % 512 - 256)
        gap = 1 - step(1.5, 3.5, d)
        s.high -= 6 * gap
        # Dirt gathers along the joint, wider in some places than in others.
        s.paint *= (1 - 0.55 * gap - 0.20 * (1 - step(4, 30 + 90 * cloud, d)))[..., None]
        s.rough += 0.3 * gap + 0.12 * (1 - step(4, 60, d))
    # Four bolts where the fields meet, for the plates below.
    for i in range(4):
        for j in range(4):
            for u in (-1, 1):
                for v in (-1, 1):
                    s.bolt((j * 512 + u * 34) % N, min(max(i * 512 + v * 34, 34), N - 34), 6, 3)
    # Hairline turns of a polishing machine show in the shine only.
    for _ in range(26):
        cx, cy, r = pick.uniform(0, N), pick.uniform(0, N), pick.uniform(90, 260)
        dx, dy = np.abs((s.x - cx + N / 2) % N - N / 2), np.abs((s.y - cy + N / 2) % N - N / 2)
        s.rough += 0.06 * (1 - step(0, 18, np.abs(np.hypot(dx, dy) - r)))
    s.save(folder, "floor", 0.12)


def yard(folder):
    """The ground outside, 512 studs a turn: poured slabs of 128 studs with tar in their joints, rain stains, hairline cracks and the
    marks of heavy feet. It is lighter and rougher than the floor inside, and one tint each makes ground, road and plaza of it."""
    s = Sheet(seed=431)
    s.paint[:] = color("d6d2c8")
    s.rough[:] = 0.72
    pick = np.random.default_rng(12)
    grain, cloud, broad = noise(435, 260, 1000, (N, N)), noise(436, 4, 90, (N, N)), noise(437, 1, 6, (N, N))
    s.paint *= (1 + 0.16 * (grain - 0.5) + 0.12 * (cloud - 0.5) + 0.08 * (broad - 0.5))[..., None]
    for i in range(4):
        for j in range(4):
            at = np.s_[i * 512 : i * 512 + 512, j * 512 : j * 512 + 512]
            s.paint[at] *= 1 + pick.uniform(-0.06, 0.05)
            s.high[at] += pick.uniform(-2, 2)
    for axis in (s.x, s.y):
        d = np.abs((axis + 256) % 512 - 256)
        gap = 1 - step(2.5, 5, d)
        s.high -= 9 * gap
        s.paint *= (1 - 0.40 * gap - 0.10 * (1 - step(5, 26 + 120 * cloud, d)))[..., None]
        # Saw cuts halve each slab.
        half = 1 - step(0.8, 2.2, np.abs(axis % 512 - 256))
        s.high -= 3 * half
        s.paint *= (1 - 0.20 * half)[..., None]
    # Cracks start at a joint and run in short straight pieces. One square was cut out and poured again.
    lines = Image.new("L", (N, N))
    draw = ImageDraw.Draw(lines)
    for _ in range(9):
        x, y, way = pick.uniform(0, N), 512.0 * pick.integers(0, 4), pick.choice((-1, 1)) * np.pi / 2 + pick.uniform(-0.6, 0.6)
        for _ in range(pick.integers(7, 15)):
            way += pick.uniform(-0.45, 0.45)
            to = x + 26 * np.cos(way), y + 26 * np.sin(way)
            for ox in (-N, 0, N):
                for oy in (-N, 0, N):
                    draw.line((x + ox, y + oy, to[0] + ox, to[1] + oy), fill=255, width=2)
            x, y = to
    crack = np.asarray(lines, np.float32) / 255
    s.high -= 5 * crack
    s.paint *= (1 - 0.42 * crack)[..., None]
    for i, j, x, y, w, h in ((0, 2, 60, 280, 170, 190),):
        x, y = x + j * 512, y + i * 512
        s.paint[y : y + h, x : x + w] *= 0.93
        s.groove(x, y, x + w, y + h, 3, 0, 4, 6, 0, 0.6)
    # Rubber and oil, soft and wide.
    s.paint *= (1 - 0.08 * step(0.62, 0.8, noise(443, 2, 14, (N, N))))[..., None]
    s.save(folder, "yard", 0.14)


# Where each mark sits on its sheet, in pixels: x, y, width, height. bay.py reads it too.
MARKS = {str(i): ((i % 5) * 256, (i // 5) * 384, 256, 384) for i in range(10)}
MARKS |= {
    "arrow": (1280, 0, 384, 384),
    "tracks": (1664, 0, 384, 768),
    "chevrons": (1280, 384, 384, 384),
    "oil": (0, 768, 512, 512),
    "leak": (512, 768, 256, 512),
    "scuff": (768, 768, 512, 512),
    "keep": (1280, 768, 768, 256),
    "bay": (1280, 1024, 768, 256),
    "practice": (0, 1280, 512, 128),
    "crest": (512, 1280, 512, 512),
    "strip": (1024, 1280, 1024, 128),
    "shade": (1024, 1408, 768, 192),
    "blob": (1792, 1408, 256, 192),
    "lift": (1024, 1600, 1024, 192),
    "danger": (0, 1792, 1024, 256),
    "lane": (1024, 1792, 1024, 256),
}
HEAVY = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"


def marks(folder):
    white, orange, black, yellow = color("f1eee6"), ORANGE_TINT, color("17191b"), HAZARD
    paint, alpha = np.zeros((N, N, 3), np.float32), np.zeros((N, N), np.float32)
    paint[:] = white
    worn, big, fine = noise(301, 60, 420, (N, N)), noise(302, 2, 14, (N, N)), noise(303, 60, 500, (N, N))
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)

    def draw(name, make, c, how=1.0):
        x0, y0, w, h = MARKS[name]
        picture = Image.new("L", (w, h))
        make(ImageDraw.Draw(picture), w, h)
        at = np.s_[y0 : y0 + h, x0 : x0 + w]
        on = np.asarray(picture, np.float32) / 255 * how
        paint[at] = mix(paint[at], c, on)
        alpha[at] = np.maximum(alpha[at], on)

    for i in range(10):
        draw(str(i), lambda d, w, h, i=i: d.text((w / 2, h / 2), str(i), 255, font(430, HEAVY), "mm"), white)
    draw("arrow", lambda d, w, h: d.polygon([(w / 2, 20), (w - 24, 210), (w - 120, 210), (w - 120, h - 20), (120, h - 20), (120, 210), (24, 210)], 255), white)
    for k in range(3):
        draw("chevrons", lambda d, w, h, k=k: d.polygon([(20, 130 + k * 120), (w / 2, 20 + k * 120), (w - 20, 130 + k * 120), (w - 20, 190 + k * 120 - 10), (w / 2, 80 + k * 120 - 10), (20, 190 + k * 120 - 10)], 255), orange)

    def keep(d, w, h):
        d.rectangle([10, 10, w - 10, h - 10], outline=255, width=14)
        d.text((w / 2, h / 2), "KEEP CLEAR", 255, font(98, HEAVY), "mm")

    draw("keep", keep, yellow)
    draw("bay", lambda d, w, h: d.text((w / 2, h / 2), "BAY", 255, font(280, HEAVY), "mm"), white)
    draw("strip", lambda d, w, h: [d.polygon([(k * 128 - 64, h), (k * 128, h), (k * 128 + 128, 0), (k * 128 + 64, 0)], 255) for k in range(-1, 9)], yellow)
    draw("lift", lambda d, w, h: d.text((w / 2, h / 2), "ARENA LIFT", 255, font(150, HEAVY), "mm"), white)
    draw("practice", lambda d, w, h: d.text((w / 2, h / 2), "PRACTICE", 255, font(96, HEAVY), "mm"), white)
    draw("danger", lambda d, w, h: (d.polygon([(24, h - 24), (134, 30), (244, h - 24)], 255), d.polygon([(134, 80), (120, 170), (148, 170)], 0), d.ellipse([122, 184, 146, 208], 0), d.text((280, h / 2), "MOVING MECHS", 255, font(92, HEAVY), "lm")), yellow)
    draw("lane", lambda d, w, h: d.text((w / 2, h / 2), "MECH LANE", 255, font(150, HEAVY), "mm"), white)

    def crest(d, w, h):
        """Our own yard mark: a gear with a claw hook in it."""
        c = w / 2
        for k in range(12):
            q = k * np.pi / 6
            p = [(c + r * np.cos(q + o), c + r * np.sin(q + o)) for r, o in ((196, -0.13), (244, -0.09), (244, 0.09), (196, 0.13))]
            d.polygon(p, 255)
        d.ellipse([c - 204, c - 204, c + 204, c + 204], 255)
        d.ellipse([c - 160, c - 160, c + 160, c + 160], 0)
        d.rectangle([c - 24, c - 130, c + 24, c - 10], 255)
        d.arc([c - 92, c - 60, c + 92, c + 124], -10, 200, 255, 46)
        d.polygon([(c + 60, c + 30), (c + 118, c + 30), (c + 88, c - 40)], 255)

    draw("crest", crest, white)
    # Paint on a floor gets driven over.
    alpha *= 1 - 0.7 * step(0.66, 0.76, worn) * step(0.45, 0.7, big)
    alpha *= 0.94

    def stain(name, much, c):
        x0, y0, w, h = MARKS[name]
        at = np.s_[y0 : y0 + h, x0 : x0 + w]
        paint[at], alpha[at] = c, much(x[at] - x0, y[at] - y0, w, h, at)

    def oil(u, v, w, h, at):
        d = np.hypot(u - w / 2, v - h / 2) / (w / 2) + (big[at] - 0.5) * 0.9
        drops = step(0.70, 0.76, noise(310, 6, 30, (h, w))) * (1 - step(0.55, 0.95, np.hypot(u - w / 2, v - h / 2) / (w / 2)))
        return np.clip(0.72 * (1 - step(0.42, 0.56, d)) + 0.55 * drops, 0, 0.75)

    stain("oil", oil, color("121110"))
    stain("leak", lambda u, v, w, h, at: 0.62 * step(0.5, 0.72, noise(311, 3, 40, (h, w), stretch=0.12)) * (1 - step(0.15, 0.95, v / h)) * (1 - step(0.55, 0.98, np.abs(u - w / 2) / (w / 2))), color("2c1c10"))
    stain("scuff", lambda u, v, w, h, at: 0.42 * step(0.60, 0.72, noise(312, 3, 90, (h, w), stretch=0.06)) * (1 - step(0.5, 0.98, np.hypot(u - w / 2, v - h / 2) / (w / 2))), color("26262a"))

    def tracks(u, v, w, h, at):
        band = lambda c: 1 - step(44, 52, np.abs(u - c))
        tread = ((v + np.abs(u % 104 - 52) * 0.7) % 36) < 22
        return 0.5 * np.maximum(band(90), band(w - 90)) * tread * step(0.3, 0.6, fine[at] * 0.4 + big[at] * 0.6) * step(0, 0.12, v / h) * (1 - step(0.86, 1, v / h))

    stain("tracks", tracks, color("1b1b1d"))
    # Soft shadows, because the ambient light in Roblox throws none: one that fades upwards, and one under things that stand.
    soft = color("14161a")
    stain("shade", lambda u, v, w, h, at: 0.78 * np.clip((v - 4) / (h - 8), 0, 1) ** 1.7, soft)
    stain("blob", lambda u, v, w, h, at: 0.72 * (1 - step(0.45, 0.98, np.hypot(u / w - 0.5, v / h - 0.5) * 2)), soft)
    Image.fromarray((np.clip(np.dstack([paint, alpha]), 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(folder, "marks_color.png"))


def screens(folder):
    """What glows with a picture: four displays, the control rooms behind their windows, and two billboards."""
    w, h = 1024, 512
    picture = Image.new("RGB", (w * 2, h * 4), "#071016")
    d = ImageDraw.Draw(picture)
    cyan, dim, orange, white, green = "#59d6ef", "#1c4e5f", "#ff8a2a", "#eaf6f8", "#7ee08a"
    for i in range(2):
        for j in range(2):
            ox, oy = i * w, j * h
            for k in range(0, w, 64):
                d.line([ox + k, oy, ox + k, oy + h], fill="#0b1b23", width=2)
            for k in range(0, h, 64):
                d.line([ox, oy + k, ox + w, oy + k], fill="#0b1b23", width=2)
            d.rectangle([ox + 10, oy + 10, ox + w - 10, oy + h - 10], outline=dim, width=5)
            d.rectangle([ox + 10, oy + 10, ox + w - 10, oy + 66], fill="#0f2c38")
    t = lambda x, y, s, size, c, a="lm": d.text((x, y), s, c, font(size, HEAVY), a)
    t(34, 38, "FRAME SCAN", 34, white)
    t(990, 38, "READY", 34, green, "rm")
    for x0, y0, x1, y1 in ((430, 110, 594, 190), (380, 200, 644, 320), (290, 200, 366, 300), (658, 200, 734, 300), (270, 310, 340, 400), (684, 310, 754, 400), (400, 330, 490, 400), (534, 330, 624, 400), (384, 410, 474, 480), (550, 410, 640, 480)):
        d.rectangle([x0, y0, x1, y1], outline=cyan, width=6)
        d.line([x0, y1, x1, y0], fill=dim, width=3)
    for k in range(6):
        d.rectangle([40, 120 + k * 58, 210, 140 + k * 58], fill=dim)
        d.rectangle([40, 120 + k * 58, 40 + [150, 110, 164, 90, 130, 70][k], 140 + k * 58], fill=orange if k == 3 else cyan)
        d.rectangle([820, 120 + k * 58, 984, 140 + k * 58], fill=dim)
        d.rectangle([820, 120 + k * 58, 820 + [90, 140, 120, 160, 60, 150][k], 140 + k * 58], fill=cyan)
    t(w + 34, 38, "POWER", 34, white)
    last = None
    for k in range(48):
        px, py = w + 40 + k * 20, 330 - 90 * np.sin(k * 0.32) - 50 * np.sin(k * 0.9 + 1)
        if last:
            d.line([*last, px, py], fill=cyan, width=8)
        last = (px, py)
        d.rectangle([px, 470 - (k * 37 % 60), px + 12, 480], fill=dim)
    t(34, h + 38, "YARD LIST", 34, white)
    for k in range(6):
        y = h + 108 + k * 64
        d.rectangle([30, y - 24, w - 30, y + 24], fill="#0f2c38" if k % 2 else "#0a1d26")
        t(50, y, f"{k + 1:02}", 36, orange)
        d.rectangle([130, y - 10, 130 + [360, 300, 420, 260, 340, 280][k], y + 10], fill=cyan if k == 1 else dim)
        d.rectangle([w - 220, y - 10, w - 60, y + 10], fill=green if k % 3 else orange)
    t(w + 34, h + 38, "YARD RING", 34, white)
    cx, cy = w + w // 2, h + 288
    for r, c in ((200, dim), (150, cyan), (60, dim)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=6)
    for k in range(32):
        q = k * np.pi / 16
        p = [(cx + r * np.cos(q + o), cy + r * np.sin(q + o)) for r, o in ((160, -0.07), (192, -0.07), (192, 0.07), (160, 0.07))]
        d.polygon(p, fill=orange if k in (3, 9, 10, 17, 24, 30) else dim)
    for k in range(7):
        d.rectangle([w + 50, h + 120 + k * 50, w + 50 + [190, 120, 160, 90, 210, 140, 170][k], h + 140 + k * 50], fill=cyan if k % 3 else orange)
        d.rectangle([w * 2 - 240, h + 120 + k * 50, w * 2 - 240 + [150, 190, 90, 130, 170, 110, 60][k], h + 140 + k * 50], fill=dim)
    # Behind the windows of the control rooms: lamps, desks with displays, and people at work.
    top = h * 2
    d.rectangle([0, top, w * 2, top + h], fill="#e9d3a8")
    pick = np.random.default_rng(12)
    for k in range(0, h // 2, 8):
        q = k / (h / 2)
        d.rectangle([0, top + k, w * 2, top + k + 8], fill=tuple(int(a + (b - a) * q) for a, b in zip((255, 243, 214), (226, 190, 138))))
    for x in range(0, w * 2, 256):
        d.rectangle([x + 30, top + 26, x + 226, top + 48], fill="#fffbee")
        d.rectangle([x + 246, top, x + 256, top + h], fill="#6b5c45")
        d.rectangle([x + 20, top + 120, x + 230, top + 250], fill="#8b7857" if x // 256 % 3 else "#54727a")
        for k in range(4):
            d.rectangle([x + 34 + k * 48, top + 140, x + 70 + k * 48, top + 230], fill="#cdb488" if x // 256 % 3 else "#8fdcea")
    d.rectangle([0, top + 380, w * 2, top + h], fill="#3c3830")
    for x in range(40, w * 2, 210):
        d.polygon([(x, top + 380), (x + 14, top + 306), (x + 104, top + 306), (x + 118, top + 380)], fill="#23282b")
        d.rectangle([x + 22, top + 316, x + 96, top + 368], fill="#7be0f2")
    for x in (180, 300, 760, 1010, 1330, 1770, 1900):
        lean = int(pick.integers(-10, 10))
        d.ellipse([x - 26 + lean, top + 190, x + 26 + lean, top + 246], fill="#1d1b19")
        d.polygon([(x - 48, top + 400), (x - 44, top + 268), (x - 20 + lean, top + 246), (x + 20 + lean, top + 246), (x + 44, top + 268), (x + 48, top + 400)], fill="#1d1b19")
    # Two billboards.
    top = h * 3
    d.rectangle([0, top, w, top + h], fill="#e8761e")
    d.rectangle([24, top + 24, w - 24, top + h - 24], outline="#17191b", width=12)
    t(w // 2, top + 170, "DAYS WITHOUT", 104, "#17191b", "mm")
    t(w // 2 - 150, top + 340, "A DEATH", 104, "#17191b", "mm")
    d.rectangle([w - 330, top + 250, w - 90, top + 440], fill="#17191b")
    t(w - 210, top + 345, "0", 190, "#ffd9a8", "mm")
    d.rectangle([w, top, w * 2, top + h], fill="#efe9da")
    d.rectangle([w + 24, top + 24, w * 2 - 24, top + h - 24], outline="#2a4a57", width=12)
    t(w + w // 2, top + 160, "BUILD IT.", 130, "#2a4a57", "mm")
    t(w + w // 2, top + 330, "BREAK IT. REPEAT.", 92, "#d4601a", "mm")
    picture.save(os.path.join(folder, "screens_color.png"))


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for make in [globals()[n] for n in (sys.argv[2:] or ("trim", "floor", "yard", "marks", "screens"))]:
        make(out)
