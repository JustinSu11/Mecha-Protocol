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
    "calm": (0, 0),
    "split": (1, 0),
    "cars": (2, 0),
    "sheet": (3, 0),
    "facade": (0, 1),
    "patched": (1, 1),
    "vents": (2, 1),
    "code": (3, 1),
    "corrugated": (0, 2),
    "doors": (1, 2),
    "hazard": (2, 2),
    "rust": (3, 2),
    "steel": (0, 3),
    "machine": (1, 3),
    "concrete": (2, 3),
    "slab": (3, 3),
}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
# Roblox's daylight makes rust look brighter and more orange than it is here.
RUST, DEEP, LIGHT, DIRT, STEEL, DARK = (color(c) for c in ("744531", "482c21", "93644a", "3a2f27", "8d9092", "3a3d42"))
OLD = color("3b2e27")  # rust that turned brown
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
        # How bare the border of the cell is. A plate repeats it on all sides, and bright edges make a wall of plates look tiled.
        self.worn = 0.3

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
        self.mark(np.asarray(picture) / 255.0, tone, own, 0.3)

    def mark(self, where, tone, own=False, wear=0.8):
        """A second coat of paint, which wears off sooner than the first. `own` keeps its tone whatever color the wreck has."""
        where = where * (1 - wear * step(0.56, 0.66, self.mid))
        self.paint = mix(self.paint, np.ones((SIDE, SIDE, 3)) * tone, where)
        if own:
            self.own = np.maximum(self.own, where)

    def finish(self, rust=0.5, old=0.0, seams=False):
        """Rust starts at edges, gaps and in blooms, and runs down from there. `old` turns it brown, because bright rust on
        dark steel looks like a leopard's coat from a few hundred studs away. With `seams` it stays at the edges and under the bolts."""
        border = np.minimum.reduce([x, y, SIDE - 1 - x, SIDE - 1 - y])
        self.lip = np.maximum(self.lip, self.worn * (1 - step(2, 12, border)))
        blooms = self.big * 0.62 + self.mid * 0.42 + 0.07 * (1 - step(0, 90, border)) + 0.1 * self.gap
        bloom = step(0.8 - rust * 0.3, 0.92 - rust * 0.3, blooms)
        wet = np.maximum(self.gap * step(0.5, 0.62, self.mid), bloom * 0.8)
        drip = running(wet, 55) * step(0.42, 0.66, self.streak) * (0.2 + rust * 0.6)
        chips = self.lip * step(0.5, 0.6, self.mid * 0.6 + self.fine * 0.4)
        rusty = mix(np.ones((SIDE, SIDE, 3)) * RUST, np.ones((SIDE, SIDE, 3)) * DEEP, step(0.42, 0.72, self.mid * 0.6 + self.fine * 0.45))
        rusty = mix(rusty, np.ones((SIDE, SIDE, 3)) * LIGHT, step(0.6, 0.85, self.fine * 0.7 + self.big * 0.35) * 0.6)
        rusty = rusty + (OLD - rusty) * old
        off = np.clip(np.maximum(bloom, drip * 0.75), 0, 1)
        if seams:
            near = np.maximum((1 - step(2, 20, border)) * step(0.42, 0.62, self.mid), running(self.gap * step(0.45, 0.6, self.mid), 26))
            off = 0.8 * step(0.6, 0.85, near * 0.62 + self.fine * 0.35 + self.mid * 0.25)
        # Sun and dust fade the paint unevenly. Only a trace of it runs downward, or steel looks like planks of wood.
        faded = 0.07 * step(0.42, 0.62, self.mid * 0.7 + self.big * 0.3)
        tone = 1 - 0.05 * step(0.35, 0.8, self.streak) - faded - 0.12 * (0.5 - self.big) - 0.12 * (self.fine - 0.5)
        # Light and shade of the shapes, for far away and for weak phones, where the bumps don't show.
        shape = self.high - gaussian_filter(self.high, 14)
        tone = tone * (1 + np.clip(shape * 0.035, -0.34, 0.14))
        coat = np.clip(self.paint * tone[..., None], 0, 1)
        # The dust lies evenly, because a wall of plates with more of it at the bottom of each one looks tiled.
        dusty = 0.16 * step(0.4, 0.8, self.big * 0.6 + self.mid * 0.5)
        # What shows the wreck's own paint. The rest keeps its color.
        painted = coat * (1 - self.own)[..., None]
        picture = coat
        for tone, share in (
            (rusty, off),
            (STEEL * 0.62, chips * 0.55 * (1 - off * 0.6)),
            (color("b08a63"), dusty * 0.5 * (1 - off)),
        ):
            picture, painted = mix(picture, np.ones((SIDE, SIDE, 3)) * tone, share), painted * (1 - share)[..., None]
        # The dirt in the gaps takes the paint too, or a pale line runs along each of them from far away.
        dirt = np.ones((SIDE, SIDE, 3)) * DIRT * 0.7
        picture, painted = mix(picture, dirt, self.gap * 0.72), mix(painted, dirt * (1 - self.own)[..., None], self.gap * 0.72)
        self.high -= off * 1.6
        rough = np.clip(self.rough + 0.28 * off - 0.2 * chips + 0.14 * (self.fine - 0.5), 0.2, 1)
        metal = np.clip(self.metal * (1 - off) + 0.55 * chips * (1 - off), 0, 1)
        # A pixel takes as much of the wreck's color as the paint gives of its light, or pale rims show around the rust.
        return picture, np.clip(painted.sum(-1) / np.maximum(picture.sum(-1), 0.01), 0, 1), self.high, rough, metal


def seams(c, inset=16):
    c.groove(c.box(inset, inset, SIDE - inset, SIDE - inset, 14), 6)


def calm(seed):
    c = Cell(seed)
    seams(c)
    c.bolts(46, 46, SIDE - 46, SIDE - 46, 4, 4, 4.5)
    return c.finish(0.1)


def split(seed):
    c = Cell(seed)
    seams(c)
    c.groove(x - 300, 7, 10)
    c.groove(np.where(x < 300, y - 330, 99), 5)
    c.raised(c.box(350, 80, 460, 250, 16), 7)
    c.bolts(366, 96, 444, 234, 2, 3, 3)
    c.bolts(44, 44, 270, 300, 4, 4, 3.5)
    c.groove(c.box(350, 300, 460, 440, 10), 5)
    return c.finish(0.3)


def cars(seed):
    """Pressed cars, three side by side in each of six rows. Each fills a place of its own, so wrecks.py can show single ones.
    Two out of three take the paint of the wreck, so stacks of different paint differ."""
    c = Cell(seed, False)
    c.worn = 0.0
    r = np.random.default_rng(seed)
    # What shows around a car are parts of others, deeper in the heap.
    c.paint = (0.33 + 0.4 * (c.mid - 0.5) + 0.2 * (c.fine - 0.5))[..., None] * color("ffe9da")
    c.own[:] = 0.25
    c.high -= 16
    paints = [color(h) for h in ("8e2f22", "a8a297", "3f6285", "a3792a", "7d8287", "2f3947", "4b6d58", "b0ada4")]
    wide, tall = SIDE / 3, SIDE / 6
    for row in range(6):
        for column in range(3):
            here = (x >= column * wide) & (x < (column + 1) * wide) & (y >= row * tall) & (y < (row + 1) * tall)
            u = (x - column * wide - 3) / (wide - 6)
            if r.random() < 0.5:
                u = 1 - u
            # Nothing on it is straight any more: its lines sag and are bent by the weight of the others.
            a, b, bend = r.uniform(-0.09, 0.09), r.uniform(0, 6.3), r.uniform(0.02, 0.06)
            v = 1 - (y - row * tall) / tall + (u - 0.5) * a + bend * np.sin(u * 9 + b) + (c.mid - 0.5) * 0.16  # 0 is the ground, 1 the top
            roof = float(r.uniform(0.86, 1.02))
            belt = float(r.uniform(0.56, 0.68))
            body = (u > 0.005) & (u < 0.995) & (v > 0.03) & (v < belt - 0.09 * step(0.72, 1.0, u) - 0.05 * step(0.82, 1.0, 1 - u))
            t = np.clip((v - belt) / (roof - belt), 0, 1)  # from the belt line to the roof
            cabin = (v >= belt - 0.02) & (v < roof) & (u > 0.14 + 0.1 * t) & (u < 0.76 - 0.13 * t)
            glass = cabin & (t > 0.2) & (t < 0.78) & (u > 0.2 + 0.09 * t) & (u < 0.7 - 0.12 * t) & (np.abs(u - 0.45) > 0.018)
            on = (body | cabin) & here
            shade = (0.92 + 0.3 * (c.fine - 0.5) + 0.28 * (c.mid - 0.5)) * (0.62 + 0.5 * np.clip(v / belt, 0, 1))
            own = r.random() < 0.34
            tone = paints[int(r.integers(len(paints)))] if own else np.ones(3) * 0.86
            c.paint = np.where(on[..., None], tone * shade[..., None], c.paint)
            c.own = np.where(on & (not own), 0, c.own)
            dent = np.hypot((u - r.uniform(0.2, 0.8)) * 2.1, v - r.uniform(0.2, 0.45))
            c.high = np.where(on, 14 - 9 * np.exp(-((dent / 0.14) ** 2)) + c.fine * 2 + (c.mid - 0.5) * 9, c.high)
            hollow = glass & here
            c.paint = np.where(hollow[..., None], color("20272c") * (0.7 + 0.9 * t)[..., None], c.paint)
            c.own, c.high = np.where(hollow, 1, c.own), c.high - 10 * hollow
            for door in (0.29, 0.455, 0.63):  # the gaps of its doors
                c.gap = np.maximum(c.gap, (np.abs(u - door + 0.02 * np.sin(v * 7)) < 0.007) * (body & here) * 0.9)
            c.gap = np.maximum(c.gap, (np.abs(v - 0.2) < 0.018) * (body & here) * 0.6)
            for u0, light in ((0.965, "b9b3a0"), (0.03, "7c2219")):
                lamp = (np.abs(u - u0) < 0.026) & (np.abs(v - 0.4) < 0.055) & here
                c.paint, c.own = np.where(lamp[..., None], color(light), c.paint), np.where(lamp, 1, c.own)
            for hub in (0.2, 0.79):  # empty wheel arches, and now and then a flat tire
                away = np.hypot((u - hub) * wide, (v - 0.14) * tall)
                arch = (away < tall * 0.24) & here
                c.paint = np.where(arch[..., None], DARK * 0.25, c.paint)
                c.own, c.high = np.where(arch, 1, c.own), c.high - 8 * arch
                if r.random() < 0.4:
                    tire = (np.hypot((u - hub) * wide, (v - 0.1) * tall * 1.5) < tall * 0.19) & here
                    c.paint = np.where(tire[..., None], DARK * 0.55, c.paint)
                    c.high = c.high + 9 * tire
    c.rough[:], c.metal[:] = 0.55, 0.25
    return c.finish(0.36, 0.25)


def sheet(seed):
    """Two rows of profiled steel sheets, for the walls and roofs of halls. wrecks.py shows another piece of it each time."""
    c = Cell(seed)
    c.worn = 0.0
    wave = (x % (SIDE / 24)) / (SIDE / 24)
    c.high += 9 * step(0.06, 0.24, wave) * (1 - step(0.58, 0.76, wave))
    c.gap = np.maximum(c.gap, 0.3 * (1 - step(0.0, 0.16, np.abs(wave - 0.9))))
    c.groove(y - 250, 5, 7)  # where the upper sheet lies over the lower one
    c.gap = np.maximum(c.gap, 0.35 * step(250, 252, y) * (1 - step(252, 285, y)))
    for row in (232, 488):
        for at in np.arange(24) * SIDE / 24 + 8.7:
            c.bolt(at, row, 4)
    return c.finish(0.06)


def facade(seed):
    """Three storeys of a house front with three windows each, 3.6 meters a storey. Some windows are broken or boarded up."""
    c = Cell(seed, False)
    r = np.random.default_rng(seed)
    tone = 0.54 + 0.16 * (c.big - 0.5) + 0.14 * (c.mid - 0.5) + 0.14 * (c.fine - 0.5)
    c.paint = tone[..., None] * color("fff1df")
    c.rough[:], c.metal[:] = 0.9, 0.0
    storey = SIDE / 3
    for floor in range(3):
        top = floor * storey
        c.groove(y - top - 4, 4, 5)  # the joint between two slabs
        c.raised(np.abs(y - top - 16) - 6, 6, 3)
        for k in range(3):
            left = k * storey
            x0, x1, y0, y1 = left + 40, left + 132, top + 46, top + 128
            hole = c.box(x0, y0, x1, y1, 2)
            c.raised(hole, -16, 4)
            inside = hole < -2
            pick = r.random()
            if pick < 0.42:  # glass that shows the sky
                sky = (0.34 + 0.3 * (1 - (y - y0) / (y1 - y0)))[..., None] * color("a9c3d2")
                c.paint = np.where(inside[..., None], sky, c.paint)
                c.rough = np.where(inside, 0.25, c.rough)
            elif pick < 0.8:  # empty
                dark = (0.32 + 0.35 * (y - y0) / (y1 - y0))[..., None] * color("4a4038")
                c.paint = np.where(inside[..., None], dark, c.paint)
            else:  # boards
                board = (0.75 + 0.25 * ((y % 21) > 3))[..., None] * color("9a7650")
                c.paint = np.where(inside[..., None], board * (0.8 + 0.4 * c.fine)[..., None], c.paint)
            if pick < 0.6:
                frame = (np.abs(x - (x0 + x1) / 2) < 3) & inside | (np.abs(y - y0 - 24) < 2.5) & inside
                c.paint = np.where(frame[..., None], color("d8d2c4") * 0.85, c.paint)
            c.raised(c.box(x0 - 7, y1 + 1, x1 + 7, y1 + 9, 2), 9, 3)  # the sill
            c.gap = np.maximum(
                c.gap, 0.5 * (np.abs(x - (x0 + x1) / 2) < 44) * (1 - step(0, 26, y - y1 - 9)) * (y > y1 + 9) * step(0.42, 0.62, c.streak)
            )
            if r.random() < 0.25:  # soot over a window that burned
                soot = np.exp(-(((x - (x0 + x1) / 2) / 48) ** 2)) * (y < y0) * np.clip(1 - (y0 - y) / 46, 0, 1)
                c.paint = mix(c.paint, np.ones((SIDE, SIDE, 3)) * 0.12, soot * 0.75)
        for at in (0.5, 1.5, 2.5):
            c.groove(np.where((y > top) & (y < top + storey), x - at * storey - storey / 2 + 1, 99), 3, 3)
    return c.finish(-0.9)


def patched(seed):
    """Repaired often: sheets of other steel, riveted on."""
    c = Cell(seed, base=0.84)
    seams(c)
    r = np.random.default_rng(seed)
    for x0, y0, wide, tall, tone in (
        (60, 70, 210, 150, 0.98),
        (230, 180, 220, 170, 0.62),
        (90, 320, 180, 130, 0.75),
        (330, 60, 120, 90, 0.5),
    ):
        d = c.box(x0, y0, x0 + wide, y0 + tall, 5)
        c.paint = np.where(d[..., None] < 0, tone, c.paint)
        c.raised(d, 6, 4)
        c.bolts(x0 + 13, y0 + 13, x0 + wide - 13, y0 + tall - 13, int(wide // 34), int(tall // 34), 2.5)
    for _ in range(5):  # scratches
        a, b, t = r.uniform(60, 450), r.uniform(60, 450), r.uniform(-0.5, 0.5)
        along, off = (x - a) * np.cos(t) + (y - b) * np.sin(t), (y - b) * np.cos(t) - (x - a) * np.sin(t)
        c.lip = np.maximum(c.lip, (np.abs(along) < 70) * (1 - step(1, 3, np.abs(off))))
    return c.finish(0.42)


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
    c.bolts(50, 400, 462, 462, 7, 2, 3.5)
    return c.finish(0.25)


def code(seed):
    c = Cell(seed)
    seams(c)
    c.words("K-32", 200, 210, 132, 0.26)
    c.words("YARD 09", 160, 300, 44, 0.3)
    c.groove(x - 402, 6)
    c.groove(np.where(x > 402, y - 256, 99), 5)
    c.bolts(436, 52, 474, 460, 2, 7, 6)
    c.mark(((y > 400) & (y < 424) & (x < 396)).astype(float), 0.3)
    return c.finish(0.3)


def corrugated(seed):
    """The long sides of four containers on top of each other. The upper two have letters, and the lower two are blank."""
    c = Cell(seed)
    c.worn = 0.0
    wave = (x % (SIDE / 26)) / (SIDE / 26)
    c.high += 11 * step(0.06, 0.24, wave) * (1 - step(0.58, 0.76, wave))
    c.gap = np.maximum(c.gap, 0.35 * (1 - step(0.0, 0.14, np.abs(wave - 0.9))))
    tall = SIDE / 4
    for row, text in enumerate(("MARLOW", "MECHYARD", "", "")):
        if text:
            c.words(text, 256, (row + 0.52) * tall, 74, 0.88, True)
        for edge in (y - row * tall, (row + 1) * tall - y):  # its rails
            c.raised(np.where(edge >= 0, edge - 9, 9), 9, 4)
    for edge in (x, SIDE - 1 - x):  # and its corner posts
        c.raised(edge - 9, 9, 4)
    c.lip *= 0.4
    return c.finish(0.02)


def doors(seed):
    """The back of a container: two doors with their locking bars. A stack shows it a hundred times, so nothing in it stands out."""
    c = Cell(seed)
    c.worn = 0.0
    c.big = c.big * 0.15 + 0.42
    c.high = c.high * 0.35
    for edge in (x, SIDE - 1 - x, y, SIDE - 1 - y):  # the frame
        c.raised(edge - 16, 9)
    c.groove(x - 256, 9, 14)
    for at in (150, 256, 362):  # the ribs of the doors
        c.high += 4 * (1 - step(20, 30, np.abs(y - at)))
    for bar in (90, 190, 322, 422):
        c.raised(np.abs(x - bar) - 7, 12, 5)
        for at in (52, 460):
            c.raised(c.box(bar - 20, at - 12, bar + 20, at + 12, 6), 8)
    c.words("22G1", 374, 104, 56, 0.88, True)
    c.lip *= 0.3
    return c.finish(-0.1)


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
    c.paint = np.ones((SIDE, SIDE, 3)) * OLD * 1.2
    seams(c)
    c.groove(y - 256, 6)
    return c.finish(1.9)


def steel(seed):
    """Dark structural steel, for girders, frames and what shows between the plates."""
    c = Cell(seed, False)
    c.paint = np.ones((SIDE, SIDE, 3)) * DARK * 1.08
    c.rough[:], c.metal[:] = 0.55, 0.55
    c.groove(y - 256, 6)
    c.bolts(30, 226, SIDE - 30, 286, 9, 2, 7)
    c.worn = 0.1
    return c.finish(0.0, 0.3, seams=True)


def machine(seed):
    """Ribs, housings and cables, for the insides of a wreck."""
    c = Cell(seed, False)
    c.paint = np.ones((SIDE, SIDE, 3)) * DARK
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
    c.worn = 0.1
    return c.finish(0.0, 0.3, seams=True)


def concrete(seed, slab=False):
    """Plaster or concrete. It is pale and takes the paint, so a street has walls of several colors and dark paving."""
    c = Cell(seed)
    patches = c.big
    c.big = c.big * 0.15 + 0.42  # a tower shows this cell a hundred times, so no place in it may be darker
    tone = 0.77 + 0.2 * (c.big - 0.5) + 0.16 * (c.mid - 0.5) + 0.2 * (c.fine - 0.5)
    c.paint = tone[..., None] * np.ones(3)
    c.rough[:], c.metal[:] = 0.92, 0.0
    c.high *= 1.6
    for at in (170, 341):
        c.groove(y - at, 3, 3)
    c.groove(x - 256, 3, 3)
    for cx in (64, 192, 320, 448):
        for cy in (85, 256, 427):
            c.gap = np.maximum(c.gap, 0.9 * (1 - step(4, 6, np.hypot(x - cx, y - cy))))
    crack = np.abs(noise(seed + 9, 2, 60) - 0.5)
    near = step(0.5, 0.6, patches)
    c.gap = np.maximum(c.gap, 0.8 * near * (1 - step(0.002, 0.008, crack)))
    if slab:  # the plaster fell off and shows the steel in it
        gone = step(0.56, 0.6, patches * 0.75 + c.mid * 0.3)
        c.paint = mix(c.paint, c.paint * 0.55, gone)
        c.high -= gone * 9
        net = np.minimum(np.abs((x % 42) - 21), np.abs((y % 42) - 21))
        c.paint = mix(c.paint, np.ones((SIDE, SIDE, 3)) * RUST * 0.7, gone * (1 - step(3, 5, net)))
        c.own = gone * (1 - step(3, 5, net))
        c.high += gone * 6 * (1 - step(2, 5, net))
    stain = running(0.7 * step(0.6, 0.7, c.mid) * (y < 60), 260) * step(0.4, 0.7, c.streak)
    c.paint = mix(c.paint, np.ones((SIDE, SIDE, 3)) * color("4d453d"), stain * 0.12)
    # A wall repeats this cell, and a rust stain on it would show up as a grid.
    return c.finish(-0.25 if slab else -0.9)


DRAW = {
    "calm": calm,
    "split": split,
    "cars": cars,
    "sheet": sheet,
    "facade": facade,
    "patched": patched,
    "vents": vents,
    "code": code,
    "corrugated": corrugated,
    "doors": doors,
    "hazard": hazard,
    "rust": rust,
    "steel": steel,
    "machine": machine,
    "concrete": concrete,
    "slab": lambda seed: concrete(seed, True),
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
