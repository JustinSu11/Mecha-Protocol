"""Draws the picture sheet of the arena's wrecks: python wreck_textures.py <out folder>

One sheet of 4 by 4 cells dresses every wreck, so the whole arena needs one set of pictures. wrecks.py lays each plate of
a wreck on a cell of its own, and long or small faces on a piece of one. CELLS says what is where.

Alpha is a TintMask: where it is 1 there is paint, which takes the color of the SurfaceAppearance. Rust, dirt and bare
steel keep their own color on every wreck.
"""

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
from textures import color, mix, normals, step

SIDE = 512
CELLS = {
    # Painted armor. The first is calm, for small faces and for plates next to a busy one.
    "calm": (0, 0), "split": (1, 0), "hatch": (2, 0), "cross": (3, 0),
    "band": (0, 1), "patched": (1, 1), "vents": (2, 1), "code": (3, 1),
    "corrugated": (0, 2), "doors": (1, 2), "hazard": (2, 2), "rust": (3, 2),
    "steel": (0, 3), "machine": (1, 3), "concrete": (2, 3), "slab": (3, 3),
}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
RUST, DEEP, LIGHT, DIRT, STEEL, DARK = (color(c) for c in ("8b4f33", "4f2f22", "b0754a", "3a2f27", "8d9092", "34373a"))
y, x = np.mgrid[0:SIDE, 0:SIDE].astype(float)


def noise(seed, low, high, stretch=1.0):
    """Clouds with features between `low` and `high` waves in a cell, from 0 to 1. Less than 1 stretches them downward."""
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.standard_normal((SIDE, SIDE)))
    fy, fx = np.meshgrid(np.fft.fftfreq(SIDE) * SIDE, np.fft.fftfreq(SIDE) * SIDE, indexing="ij")
    d = np.hypot(fy / stretch, fx)
    v = np.fft.ifft2(f * np.where((d >= low) & (d <= high), 1 / np.maximum(d, 1) ** 1.1, 0)).real
    return np.clip((v - v.mean()) / v.std() * 0.22 + 0.5, 0, 1)


def running(wet, length):
    """What drips down from every wet place."""
    out = np.zeros_like(wet)
    now = np.zeros(SIDE)
    for row in range(SIDE):
        now = np.maximum(now * (1 - 1 / length), wet[row])
        out[row] = now
    return out


class Cell:
    """The layers of one cell. `paint` is grey, because the wreck gives the color."""

    def __init__(self, seed, painted=True, base=0.9):
        self.big, self.mid, self.fine = noise(seed, 1, 5), noise(seed + 1, 5, 40), noise(seed + 2, 40, 250)
        self.streak = noise(seed + 3, 4, 90, 0.06)
        self.high = self.mid * 0.6 + self.fine * 0.3
        self.paint = np.ones((SIDE, SIDE, 3)) * base
        self.own = np.zeros((SIDE, SIDE)) if painted else np.ones((SIDE, SIDE))  # 1 where there is no paint
        self.lip, self.gap = np.zeros((SIDE, SIDE)), np.zeros((SIDE, SIDE))  # edges that wear, and gaps that hold dirt
        self.rough, self.metal = np.full((SIDE, SIDE), 0.62), np.full((SIDE, SIDE), 0.1)

    def box(self, x0, y0, x1, y1, r=8.0):
        """How far each pixel is outside a rounded box. Negative is inside."""
        dx, dy = np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + r, np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
        return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r

    def groove(self, d, width=5.0, deep=8.0):
        d = np.abs(d)
        inside = 1 - step(width * 0.4, width * 0.7, d)
        self.high -= deep * inside
        self.gap = np.maximum(self.gap, inside)
        self.lip = np.maximum(self.lip, step(width * 0.6, width, d) * (1 - step(width, width + 9, d)))

    def raised(self, d, high=7.0, slope=5.0):
        self.high += high * (1 - step(-slope, 0, d))
        edge = np.abs(d + slope * 0.5)
        self.lip = np.maximum(self.lip, (1 - step(2, 9, edge)) * np.sign(high).clip(0, 1))
        beside = step(0, 1, d) * (1 - step(1, 12, d)) if high > 0 else (d < 0) * (1 - step(0, 12, -d))
        self.gap = np.maximum(self.gap, 0.45 * beside)

    def bolt(self, cx, cy, r=9.0):
        d = np.hypot(x - cx, y - cy)
        self.high += 7 * (1 - step(r - 5, r, d))
        self.lip = np.maximum(self.lip, 0.8 * (1 - step(r - 3, r, d)))
        self.gap = np.maximum(self.gap, 0.7 * step(r - 1, r + 1, d) * (1 - step(r + 1, r + 7, d)))

    def bolts(self, x0, y0, x1, y1, across, down, r=9.0):
        """Bolts along the border of a box."""
        for cx in np.linspace(x0, x1, across):
            self.bolt(cx, y0, r)
            self.bolt(cx, y1, r)
        for cy in np.linspace(y0, y1, down)[1:-1]:
            self.bolt(x0, cy, r)
            self.bolt(x1, cy, r)

    def words(self, text, cx, cy, size, tone, own=False):
        picture = Image.new("L", (SIDE, SIDE))
        ImageDraw.Draw(picture).text((cx, cy), text, fill=255, font=ImageFont.truetype(FONT, size), anchor="mm")
        self.mark(np.asarray(picture) / 255.0, tone, own)

    def mark(self, where, tone, own=False):
        """A second coat of paint, which wears off sooner than the first. `own` keeps its tone whatever color the wreck has."""
        where = where * (1 - 0.8 * step(0.56, 0.66, self.mid))
        self.paint = mix(self.paint, np.ones((SIDE, SIDE, 3)) * tone, where)
        if own:
            self.own = np.maximum(self.own, where)

    def finish(self, rust=0.5):
        """Rust starts at edges, gaps and in blooms, and runs down from there."""
        border = np.minimum.reduce([x, y, SIDE - 1 - x, SIDE - 1 - y])
        self.lip = np.maximum(self.lip, 1 - step(2, 12, border))
        blooms = self.big * 0.62 + self.mid * 0.42 + 0.16 * (1 - step(0, 90, border)) + 0.1 * self.gap
        bloom = step(0.8 - rust * 0.3, 0.92 - rust * 0.3, blooms)
        wet = np.maximum(self.gap * step(0.5, 0.62, self.mid), bloom * 0.8)
        drip = running(wet, 90) * step(0.42, 0.66, self.streak) * (0.35 + rust * 0.7)
        chips = self.lip * step(0.5, 0.6, self.mid * 0.6 + self.fine * 0.4)
        rusty = mix(np.ones((SIDE, SIDE, 3)) * RUST, np.ones((SIDE, SIDE, 3)) * DEEP, step(0.42, 0.72, self.mid * 0.6 + self.fine * 0.45))
        rusty = mix(rusty, np.ones((SIDE, SIDE, 3)) * LIGHT, step(0.6, 0.85, self.fine * 0.7 + self.big * 0.35) * 0.6)
        off = np.clip(np.maximum(bloom, drip * 0.75), 0, 1)
        # Sun and dust fade the paint unevenly.
        tone = 1 - 0.16 * step(0.35, 0.8, self.streak) - 0.12 * (0.5 - self.big) - 0.1 * (self.fine - 0.5)
        # Light and shade of the shapes, for far away and for weak phones, where the bumps don't show.
        shape = self.high - gaussian_filter(self.high, 14)
        tone = tone * (1 + np.clip(shape * 0.035, -0.34, 0.14))
        coat = np.clip(self.paint * tone[..., None], 0, 1)
        dusty = 0.28 * step(0.5, 1.0, y / SIDE * 0.7 + self.mid * 0.5)
        picture = mix(coat, rusty, off)
        picture = mix(picture, np.ones((SIDE, SIDE, 3)) * STEEL * 0.8, chips * 0.75 * (1 - off * 0.6))
        picture = mix(picture, np.ones((SIDE, SIDE, 3)) * color("b08a63"), dusty * 0.5 * (1 - off))
        picture = mix(picture, np.ones((SIDE, SIDE, 3)) * DIRT * 0.7, self.gap * 0.72)
        self.high -= off * 1.6
        bare = np.maximum.reduce([off, chips * 0.75, self.gap * 0.72, dusty * 0.5, self.own])
        rough = np.clip(self.rough + 0.28 * off - 0.2 * chips + 0.14 * (self.fine - 0.5), 0.2, 1)
        metal = np.clip(self.metal * (1 - off) + 0.55 * chips * (1 - off), 0, 1)
        return picture, 1 - np.clip(bare, 0, 1), self.high, rough, metal


def seams(c, inset=16):
    c.groove(c.box(inset, inset, SIDE - inset, SIDE - inset, 14), 6)


def calm(seed):
    c = Cell(seed)
    seams(c)
    c.bolts(46, 46, SIDE - 46, SIDE - 46, 4, 4)
    return c.finish(0.45)


def split(seed):
    c = Cell(seed)
    seams(c)
    c.groove(x - 300, 7, 10)
    c.groove(np.where(x < 300, y - 330, 99), 5)
    c.raised(c.box(350, 80, 460, 250, 16), 7)
    c.bolts(366, 96, 444, 234, 2, 3, 6)
    c.bolts(44, 44, 270, 300, 4, 4, 7)
    c.groove(c.box(350, 300, 460, 440, 10), 5)
    return c.finish(0.5)


def hatch(seed):
    c = Cell(seed)
    seams(c)
    c.raised(c.box(120, 100, 392, 410, 40), 8)
    c.groove(c.box(120, 100, 392, 410, 40), 6)
    c.bolts(148, 128, 364, 382, 4, 5, 8)
    c.raised(c.box(200, 240, 312, 270, 12), 9)
    c.words("07", 256, 330, 72, 0.32)
    for side in (62, 450):
        c.bolts(side, 60, side, 452, 1, 6, 7)
    return c.finish(0.42)


def cross(seed):
    """A pressed panel with an X, as on the doors of military vehicles."""
    c = Cell(seed)
    seams(c)
    for d in (np.abs((x - 256) - (y - 256)) / 1.414, np.abs((x - 256) + (y - 256)) / 1.414):
        inside = c.box(50, 50, SIDE - 50, SIDE - 50, 10) < 0
        c.raised(np.where(inside, d - 22, 9), 8, 9)
    c.raised(np.hypot(x - 256, y - 256) - 62, 8)
    c.bolt(256, 256, 20)
    c.bolts(40, 40, SIDE - 40, SIDE - 40, 3, 3, 8)
    return c.finish(0.5)


def band(seed):
    """A light band with a chevron, half worn off."""
    c = Cell(seed)
    seams(c)
    c.mark(((y > 150) & (y < 262)).astype(float), 0.8, True)
    c.mark(((y > 162) & (y < 250) & ((x + np.abs(y - 206) * 0.9) % 128 < 58)).astype(float), 0.24)
    c.groove(np.where(np.abs(y - 330) < 40, y - 330, 99), 5)
    c.groove(np.where(y > 330, x - 200, 99), 5)
    c.bolts(44, 362, 468, 468, 6, 2, 7)
    return c.finish(0.48)


def patched(seed):
    """Repaired often: sheets of other steel, riveted on."""
    c = Cell(seed, base=0.84)
    seams(c)
    r = np.random.default_rng(seed)
    for x0, y0, wide, tall, tone in ((60, 70, 210, 150, 0.98), (230, 180, 220, 170, 0.62), (90, 320, 180, 130, 0.75), (330, 60, 120, 90, 0.5)):
        d = c.box(x0, y0, x0 + wide, y0 + tall, 5)
        c.paint = np.where(d[..., None] < 0, tone, c.paint)
        c.raised(d, 6, 4)
        c.bolts(x0 + 13, y0 + 13, x0 + wide - 13, y0 + tall - 13, int(wide // 34), int(tall // 34), 5)
    for _ in range(5):  # scratches
        a, b, t = r.uniform(60, 450), r.uniform(60, 450), r.uniform(-0.5, 0.5)
        along, off = (x - a) * np.cos(t) + (y - b) * np.sin(t), (y - b) * np.cos(t) - (x - a) * np.sin(t)
        c.lip = np.maximum(c.lip, (np.abs(along) < 70) * (1 - step(1, 3, np.abs(off))))
    return c.finish(0.62)


def vents(seed):
    c = Cell(seed)
    seams(c)
    for x0 in (70, 280):
        c.raised(c.box(x0, 80, x0 + 164, 330, 14), 5)
        for row in range(7):
            d = c.box(x0 + 18, 98 + row * 32, x0 + 146, 116 + row * 32, 8)
            c.raised(d, -12, 4)
            c.gap = np.maximum(c.gap, (d < 0) * 0.95)
    c.groove(np.where(x > 0, y - 370, 99), 5)
    c.bolts(50, 400, 462, 462, 7, 2, 7)
    return c.finish(0.4)


def code(seed):
    c = Cell(seed)
    seams(c)
    c.words("K-32", 200, 210, 132, 0.26)
    c.words("YARD 09", 160, 300, 44, 0.3)
    c.groove(x - 402, 6)
    c.groove(np.where(x > 402, y - 256, 99), 5)
    c.bolts(436, 52, 474, 460, 2, 7, 6)
    c.mark(((y > 400) & (y < 424) & (x < 396)).astype(float), 0.3)
    return c.finish(0.45)


def corrugated(seed, doors=False):
    c = Cell(seed)
    wave = (x % 46.55) / 46.55
    c.high += 13 * step(0.08, 0.26, wave) * (1 - step(0.58, 0.76, wave))
    c.gap = np.maximum(c.gap, 0.35 * (1 - step(0.0, 0.1, np.abs(wave - 0.92))))
    c.lip = np.maximum(c.lip, 0.7 * (1 - step(0.0, 0.05, np.abs(wave - 0.26))))
    if doors:
        c.high = c.high * 0.35
        c.groove(x - 256, 9, 14)
        for bar in (90, 190, 322, 422):
            c.raised(np.abs(x - bar) - 9, 12, 5)
            for at in (70, 256, 440):
                c.raised(c.box(bar - 24, at - 16, bar + 24, at + 16, 6), 8)
        c.words("22G1", 390, 130, 40, 0.88, True)
    else:
        c.words("MARLOW", 256, 128, 92, 0.86, True)  # only in the upper half, so half of the containers are blank
    for edge in (y - 14, SIDE - 14 - y):
        c.raised(edge - 14, 9)
    return c.finish(0.5)


def hazard(seed):
    """Always yellow and black, whatever color the wreck has."""
    c = Cell(seed)
    on = ((x + y) % 170) < 85
    c.paint = np.where(on[..., None], color("d9a12a"), color("2b2a29"))
    c.own[:] = 1
    seams(c)
    return c.finish(0.5)


def rust(seed):
    c = Cell(seed, False)
    c.paint = np.ones((SIDE, SIDE, 3)) * DARK * 1.3
    seams(c)
    c.groove(y - 256, 6)
    return c.finish(1.9)


def steel(seed):
    """Dark structural steel, for girders, frames and what shows between the plates."""
    c = Cell(seed, False)
    c.paint = mix(np.ones((SIDE, SIDE, 3)) * DARK * 1.25, np.ones((SIDE, SIDE, 3)) * DARK * 0.8, step(0.35, 0.7, c.mid))
    c.rough[:], c.metal[:] = 0.55, 0.55
    c.groove(y - 256, 6)
    c.bolts(30, 226, SIDE - 30, 286, 9, 2, 7)
    return c.finish(0.4)


def machine(seed):
    """Ribs, housings and cables, for the insides of a wreck."""
    c = Cell(seed, False)
    c.paint = mix(np.ones((SIDE, SIDE, 3)) * DARK * 1.1, np.ones((SIDE, SIDE, 3)) * DARK * 0.7, step(0.35, 0.7, c.mid))
    c.rough[:], c.metal[:] = 0.5, 0.6
    for row in range(5):
        c.raised(np.abs(y - 40 - row * 34) - 11, 11, 6)
    for x0, x1 in ((24, 170), (190, 330), (350, 488)):
        c.raised(c.box(x0, 220, x1, 360, 14), 12)
        c.raised(c.box(x0 + 26, 246, x1 - 26, 334, 10), -9)
        c.bolts(x0 + 13, 233, x1 - 13, 347, 3, 3, 6)
    for row, tone in enumerate((0.5, 0.42, 0.36)):
        d = np.abs(y - 400 - row * 34 - 8 * np.sin(x / SIDE * 2 * np.pi)) - 13
        c.high += 14 * np.sqrt(np.clip(1 - (d + 13) ** 2 / 169, 0, 1))
        c.gap = np.maximum(c.gap, 0.8 * step(-2, 1, d) * (1 - step(1, 8, d)))
    return c.finish(0.45)


def concrete(seed, slab=False):
    c = Cell(seed, False)
    tone = 0.62 + 0.16 * (c.big - 0.5) + 0.12 * (c.mid - 0.5) + 0.16 * (c.fine - 0.5)
    c.paint = tone[..., None] * color("fff1df")
    c.rough[:], c.metal[:] = 0.92, 0.0
    c.high *= 1.6
    for at in (170, 341):
        c.groove(y - at, 3, 3)
    c.groove(x - 256, 3, 3)
    for cx in (64, 192, 320, 448):
        for cy in (85, 256, 427):
            c.gap = np.maximum(c.gap, 0.9 * (1 - step(4, 6, np.hypot(x - cx, y - cy))))
    crack = np.abs(noise(seed + 9, 2, 60) - 0.5)
    near = step(0.5, 0.6, c.big)
    c.gap = np.maximum(c.gap, 0.8 * near * (1 - step(0.002, 0.008, crack)))
    if slab:  # the plaster fell off and shows the steel in it
        gone = step(0.56, 0.6, c.big * 0.75 + c.mid * 0.3)
        c.paint = mix(c.paint, c.paint * 0.55, gone)
        c.high -= gone * 9
        net = np.minimum(np.abs((x % 42) - 21), np.abs((y % 42) - 21))
        c.paint = mix(c.paint, np.ones((SIDE, SIDE, 3)) * RUST * 0.7, gone * (1 - step(3, 5, net)))
        c.high += gone * 6 * (1 - step(2, 5, net))
    stain = running(0.7 * step(0.6, 0.7, c.mid) * (y < 60), 260) * step(0.4, 0.7, c.streak)
    c.paint = mix(c.paint, np.ones((SIDE, SIDE, 3)) * color("4d453d"), stain * 0.6)
    # A wall repeats this cell, and a rust stain on it would show up as a grid.
    return c.finish(-0.25 if slab else -0.9)


DRAW = {
    "calm": calm, "split": split, "hatch": hatch, "cross": cross, "band": band, "patched": patched, "vents": vents, "code": code,
    "corrugated": corrugated, "doors": lambda seed: corrugated(seed, True), "hazard": hazard, "rust": rust,
    "steel": steel, "machine": machine, "concrete": concrete, "slab": lambda seed: concrete(seed, True),
}


def main(folder):
    os.makedirs(folder, exist_ok=True)
    whole = 4 * SIDE
    colors, bumps = np.zeros((whole, whole, 4)), np.zeros((whole, whole, 3))
    rough, metal = np.zeros((whole, whole)), np.zeros((whole, whole))
    for index, (name, (column, row)) in enumerate(CELLS.items()):
        picture, tint, high, r, m = DRAW[name](100 + index * 20)
        at = np.s_[row * SIDE : (row + 1) * SIDE, column * SIDE : (column + 1) * SIDE]
        colors[at], bumps[at] = np.dstack([picture, tint]), normals(high, 0.16)
        rough[at], metal[at] = r, m
    for name, picture in (("color", colors), ("normal", bumps), ("rough", rough), ("metal", metal)):
        Image.fromarray((np.clip(picture, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(folder, f"wreck_{name}.png"))


if __name__ == "__main__":
    main(sys.argv[1])
