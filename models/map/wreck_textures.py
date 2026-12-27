"""Draws the picture sheet of the arena's wrecks: python wreck_textures.py <out folder>

One sheet of 4 by 4 cells dresses every wreck, so the whole arena needs one set of pictures. wrecks.py lays each plate of
a wreck on a cell of its own, and long or small faces on a piece of one. CELLS says what is where.

The crushed cars have a second, smaller sheet (cars_color.png and cars_normal.png) with real views of six cars: a car is known by
its windows, wheels, doors and lamps, and as shapes these took too many triangles. VIEWS says what is where on it.

Alpha is a TintMask: where it is 1 there is paint, which takes the color of the SurfaceAppearance. Rust, dirt and bare
steel keep their own color on every wreck.
"""

import itertools
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
from textures import color, mix, normals, step
from textures import noise as tiling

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


# --- the cars -----------------------------------------------------------------------------------------------------------

# Six cars that the crusher let go, in meters: front and rear end; the cabin from the foot of its rear window over the two ends of its
# roof to the foot of its windshield; how high it is at the nose, the tail, the doors and the roof; half its width. A roof
# was 1.45 meters high once. What lies behind the cabin of a pickup is its bed. wrecks.py bends its bodies after the same numbers,
# so a window in the picture sits where the cabin is.
CARS = (
    ("sedan", 2.28, -2.22, (-1.36, -0.82, 0.52, 1.04), (0.52, 0.64, 0.69, 1.07), 0.9),
    ("hatch", 1.98, -1.86, (-1.8, -1.42, 0.44, 0.94), (0.54, 0.67, 0.71, 1.12), 0.88),
    ("wagon", 2.24, -2.32, (-2.24, -1.98, 0.56, 1.06), (0.54, 0.68, 0.7, 1.1), 0.92),
    ("coupe", 2.3, -2.2, (-1.62, -0.6, 0.18, 0.86), (0.49, 0.63, 0.66, 0.99), 0.94),
    ("van", 2.2, -2.36, (-2.32, -2.24, 1.2, 1.72), (0.66, 0.78, 0.8, 1.36), 0.96),
    ("pickup", 2.42, -2.52, (-0.74, -0.56, 0.5, 0.98), (0.62, 0.68, 0.74, 1.14), 0.96),
)
SILL, ARCH = 0.2, 0.42  # how high a car's body starts, and how wide half of a wheel arch is
# The sheet of the cars has 1,024 pixels along each side. Where each picture lies on it, as left, top, width and height without the
# BLEED around it, and what it shows in meters: from where to where across, and from where to where upward.
CAR_SHEET, BLEED = 1024, 6
# The darkest color of what isn't painted on a car, and from which brightness on it is dulled, from 0 to 1.
DUST, DULL = (0.16, 0.135, 0.112), 0.4
# How much darker than white the painted places are. From afar Roblox mixes them with the glass, the tires and the rust, and in such a
# mix a part of the picture stays without the tint. In white that part made the cars glitter.
PALE = 0.26
# The dust that cakes on glass, tires and sills, and how much of them it covers.
MUD, CAKED = (0.43, 0.385, 0.33), 0.5


def _views():
    views = {}
    spot = lambda column, row, wide, high, top: (
        column * wide + BLEED,
        top + row * high + BLEED,
        wide - 2 * BLEED,
        high - 2 * BLEED,
    )
    for k, (name, front, rear, _, (nose, tail, _, crown), wide) in enumerate(CARS):
        long_ = (rear - 0.02, front + 0.02)
        views[name, "side"] = (spot(k % 2, k // 2, 512, 148, 0), long_, (0.0, crown + 0.02))
        views[name, "top"] = (spot(k % 3, k // 3, 341, 134, 592), long_, (-wide, wide))
        views[name, "front"] = (spot(k, 0, 170, 82, 860), (-wide, wide), (0.0, nose + 0.05))
        if k < 4:
            views[name, "rear"] = (spot(k, 1, 170, 82, 860), (-wide, wide), (0.0, tail + 0.05))
    # A second picture for the two most common ones: burned out, with a door and its wheels gone.
    for k, name in enumerate(("sedan", "hatch")):
        spec = CARS[k]
        views[name, "gone"] = (spot(k, 3, 512, 148, 0), (spec[2] - 0.02, spec[1] + 0.02), (0.0, spec[4][3] + 0.02))
    views["van", "rear"], views["pickup", "rear"] = views["hatch", "rear"], views["wagon", "rear"]
    views["steel", "wheel"] = ((686, 948, 70, 70), (-0.32, 0.32), (-0.32, 0.32))
    views["alloy", "wheel"] = ((768, 948, 70, 70), (-0.32, 0.32), (-0.32, 0.32))
    views["any", "floor"] = (spot(5, 1, 170, 82, 860), (-2.4, 2.4), (-0.95, 0.95))
    return views


VIEWS = _views()


def car_line(spec, x):
    """How high a crushed car is at one place along it: its sill, its belt line, the edge of its roof and its crown, and how much
    of the cabin is there, from 0 to 1."""
    _, front, rear, (c0, r0, r1, c1), (nose, tail, belt, crown), _ = spec
    mix_ = lambda a, b, t: a + (b - a) * min(max(t, 0), 1)
    side = mix_(tail, belt, (x - rear) / 0.9) if x < 0 else mix_(nose, belt, (front - x) / (front - c1))
    cabin = min(max((x - c0) / (r0 - c0), 0), max((c1 - x) / (c1 - r1), 0), 1)
    lid = side + (0.06 if x > 0 or spec[0] != "pickup" else -0.3)
    top = mix_(lid, crown, cabin)
    sill = SILL + 0.05 * (max(abs(x - (front + rear) / 2) - (front - rear) / 2 + 0.3, 0) / 0.3)
    return sill, side, mix_(side + 0.025, crown - 0.13, cabin), top, cabin


GLASS, UNDER, CHROME, RUBBER = (color(c) for c in ("171c20", "15120f", "a9abab", "24241f"))
USUAL = np.array((0.2, 0.17, 0.14))  # the light that a usual paint of a car gives back
FINE = 3  # how many times as large the cars are drawn, for smooth lines


class Panel:
    """One view of a car. `tone` is the brightness of its paint, `own` says how much of a place has the color in `rgb` instead, and
    `edge` is where rust starts. Places are in meters."""

    clouds = None

    def __init__(self, view, seed):
        (_, _, wide, high), self.across, self.up = VIEWS[view]
        self.size = ((wide + 2 * BLEED) * FINE, (high + 2 * BLEED) * FINE)
        self.sx, self.sy = wide / (self.across[1] - self.across[0]) * FINE, high / (self.up[1] - self.up[0]) * FINE
        shape = self.size[::-1]
        if Panel.clouds is None:
            Panel.clouds = [tiling(seed_, low, high_, (2048, 2048)) for seed_, low, high_ in ((71, 4, 18), (72, 18, 90), (73, 90, 700))]
        r = self.random = np.random.default_rng(seed)
        self.big, self.mid, self.small = (np.roll(c, tuple(r.integers(0, 2048, 2)), (0, 1))[: shape[0], : shape[1]] for c in Panel.clouds)
        rows, columns = np.mgrid[0 : shape[0], 0 : shape[1]].astype(float)
        self.x = self.across[0] + (columns - BLEED * FINE) / self.sx
        self.z = self.up[1] - (rows - BLEED * FINE) / self.sy
        self.tone, self.own, self.rgb = np.full(shape, 0.86), np.zeros(shape), np.zeros((*shape, 3))
        self.high, self.edge = np.zeros(shape), np.zeros(shape)

    def at(self, x, z):
        return (x - self.across[0]) * self.sx + BLEED * FINE, (self.up[1] - z) * self.sy + BLEED * FINE

    def area(self, points):
        picture = Image.new("L", self.size)
        ImageDraw.Draw(picture).polygon([self.at(*p) for p in points], fill=255)
        return np.asarray(picture) / 255.0

    def line(self, points, thick):
        picture = Image.new("L", self.size)
        ImageDraw.Draw(picture).line([self.at(*p) for p in points], fill=255, width=max(1, round(thick * FINE)), joint="curve")
        return np.asarray(picture) / 255.0

    def round(self, x, z, radius):
        return (np.hypot(self.x - x, self.z - z) < radius).astype(float)

    def put(self, where, tint, much=1.0):
        """What keeps its own color on every car."""
        where = where * much
        self.rgb = mix(self.rgb, np.ones(3) * tint, where / np.maximum(1 - (1 - self.own) * (1 - where), 1e-6))
        self.own = 1 - (1 - self.own) * (1 - where)

    def shade(self, where, by):
        self.tone = self.tone * (1 + (by - 1) * where)
        self.rgb = self.rgb * (1 + (by - 1) * where)[..., None]

    def gap(self, points, thick=1.5, rust=1.0):
        """The gap around a door: dark, with an edge beside it that catches the light."""
        dark = self.line(points, thick)
        light = np.maximum(np.roll(dark, (round(thick * FINE), round(thick * FINE)), (0, 1)) - dark, 0)
        self.shade(light, 1.32)
        self.put(dark, UNDER, 0.92)
        self.high -= 5 * dark
        self.edge = np.maximum(self.edge, dark * rust)

    def crease(self, points, thick=2.0, much=1.0):
        """A fold in the sheet metal: a light line over a dark one."""
        soft = gaussian_filter(self.line(points, thick), FINE * 0.6)
        self.shade(soft, 1 + 0.3 * much)
        self.shade(np.roll(soft, round(thick * FINE * 1.1), 0), 1 - 0.34 * much)
        self.high += 3 * much * soft

    def pane(self, points, broken=0.0, seats=()):
        """A window: a dark cabin behind it, a rubber frame, the sky on the glass, and what is left of the pane."""
        inside = self.area(points)
        frame = np.clip(gaussian_filter(inside, FINE * 1.3) * 3, 0, 1) * (1 - inside)
        self.put(frame, RUBBER, 0.95)
        xs, zs = [p[0] for p in points], [p[1] for p in points]
        low, tall = min(zs), max(zs) - min(zs)
        depth = np.clip((self.z - low) / tall, 0, 1)
        self.put(inside, GLASS)
        self.rgb = self.rgb * (1 + (0.9 * (1 - depth) - 0.25) * inside)[..., None]
        for x in seats:  # the seats, as shapes in the dark
            seat = np.maximum(
                self.round(x, low + tall * 0.62, tall * 0.2), (np.abs(self.x - x) < tall * 0.34) * (self.z < low + tall * 0.42)
            )
            self.put(gaussian_filter(seat, FINE * 0.8) * inside, color("3c3a36"), 0.75)
        where = self.x - (self.z - low) * 0.8
        start, wide = min(xs), max(xs) - min(xs)
        shine = np.zeros_like(inside)
        for a, b in ((0.18, 0.4), (0.47, 0.53)):
            shine = np.maximum(shine, step(a, a + 0.03, (where - start) / wide) * (1 - step(b, b + 0.03, (where - start) / wide)))
        glass = inside.copy()
        if broken:  # a hole with teeth, and a bright edge along what is left
            r, middle = self.random, (start + wide * self.random.uniform(0.3, 0.7), low + tall * 0.55)
            teeth = []
            for k in range(22):
                a, out = 2 * math.pi * k / 22, (0.5 if k % 2 else 0.29) * r.uniform(0.75, 1.15) * broken
                teeth.append((middle[0] + math.cos(a) * out * wide, middle[1] + math.sin(a) * out * tall * 1.35))
            hole = self.area(teeth) * inside
            rim = np.clip(gaussian_filter(hole, FINE * 0.5) * 2.4, 0, 1) * (1 - hole) * inside
            for k in range(0, 22, 2):
                rim = np.maximum(
                    rim, self.line([teeth[k], (2 * teeth[k][0] - middle[0], 2 * teeth[k][1] - middle[1])], 0.45) * inside * 0.7
                )
            glass = inside * (1 - hole)
            self.put(glass, color("4a5a60"), 0.5)
            self.put(rim, color("c3d4d3"), 0.95)
        self.put(shine * glass, color("86979d"), 0.36)
        self.put(self.sill_light(inside), CHROME, 0.8)
        self.high -= 5 * inside
        self.edge = np.maximum(self.edge, frame * 0.7)

    def sill_light(self, inside):
        """The strip of light along the lower edge of a window."""
        down = np.roll(inside, round(FINE * 2.4), 0)
        return np.clip(down - np.roll(inside, round(FINE * 1.2), 0), 0, 1)

    def wheel(self, x, z, radius, alloy=False, gone=False, arch=0.0):
        if arch:
            out = self.round(x, z + 0.02, arch)
            lip = self.round(x, z + 0.02, arch + 0.03) - out
            self.shade(lip * (self.z > SILL), 1.3)
            self.put(out, UNDER)
            self.edge = np.maximum(self.edge, lip)
        d, a = np.hypot(self.x - x, self.z - z) / radius, np.arctan2(self.z - z, self.x - x)
        soft = 0.03
        disc_ = lambda r: 1 - step(r - soft, r + soft, d)
        if gone:  # only the drum of its brake
            self.put(disc_(0.45), color("5b3a28"))
            self.put(disc_(0.2), color("8b7f70"))
            return
        self.put(disc_(1.0), color("26241f"))
        tread = step(0.86, 0.9, d) * disc_(1.0)
        self.put(tread * (np.sin(a * 46) > 0), color("3b382f"), 0.8)
        self.put(step(0.7, 0.74, d) * (1 - step(0.76, 0.8, d)), color("4c4840"), 0.8)
        self.put(disc_(0.64), color("7d7970"))
        self.put(disc_(0.55), color("5f5b53"))
        if alloy:
            spokes = (np.abs(((a / (2 * math.pi) * 5 + 0.25) % 1) - 0.5) * d < 0.095) & (d < 0.58)
            self.put(disc_(0.53), color("1f1c19"))
            self.put(spokes.astype(float), color("8f8b80"))
        else:
            holes = np.hypot(((a / (2 * math.pi) * 8) % 1 - 0.5) * 2 * math.pi / 8 * 0.42, d - 0.42) < 0.075
            self.put(holes.astype(float), color("191613"))
        self.put(disc_(0.19), color("918c80"))
        self.put(disc_(0.1), color("4a4238"))
        light = np.clip(math.cos(2.2) * np.cos(a) + math.sin(2.2) * np.sin(a), -1, 1)
        self.shade(step(0.54, 0.58, d) * (1 - step(0.62, 0.66, d)), 1 + 0.35 * light)
        self.high += 6 * disc_(1.0) - 5 * disc_(0.55)

    def lamp(self, points, tint, broken=False):
        inside = self.area(points)
        self.put(np.clip(gaussian_filter(inside, FINE) * 3, 0, 1), RUBBER)
        if broken:
            self.put(inside, color("2c2622"))
            return
        self.put(inside, tint)
        mid = sum(p[1] for p in points) / len(points)
        self.shade(inside * step(-0.03, 0.03, self.z - mid), 1.3)
        self.shade(inside * (np.sin(self.x * 150) > 0.55), 0.78)

    def finish(self, rust, dirt=0.5, low=0.0, dents=1.0):
        """Light and shade of the dents, dirt from the sill up, and rust that starts at gaps and edges and runs down."""
        push = gaussian_filter(self.big, FINE * 7) * 30 + gaussian_filter(self.mid, FINE * 3) * 3
        # Sheet metal folds: the field gets ridges where it would be round.
        push = push + 60 * np.abs(gaussian_filter(self.big[::-1, ::-1], FINE * 6) - 0.5)
        down, right = np.gradient(gaussian_filter(push, FINE))
        lit = 1 + 0.19 * np.tanh(dents * 4 * (down * 0.9 - right * 0.55))
        paint = 1 - self.own
        self.tone = self.tone * (1 + (lit - 1) * paint) * (0.94 + 0.12 * self.small)
        self.high += push * 0.4 * dents * paint
        near = np.clip(gaussian_filter(self.edge, FINE * 5) * 2.2 + gaussian_filter(self.edge, FINE * 1.6) * 0.5, 0, 1)
        far = 0 if low is None else np.clip((low + 0.4 - self.z) / 0.4, 0, 1)
        field = self.big * 0.3 + self.mid * 0.3 + self.small * 0.16 + near * 0.3 + 0.12 * far
        # `rust` is the share of the paint that is gone.
        limit, half = np.quantile(field if self.own.min() > 0.1 else field[self.own < 0.1], (1 - rust, 1 - min(rust * 1.7, 0.9)))
        rusty = step(limit - 0.008, limit + 0.012, field)
        thin = step(half, limit, field) * (1 - rusty)
        run = rusty.copy()  # what runs down from it
        fade = 1 - 1 / (FINE * 16)
        for row in range(1, len(run)):
            run[row] = np.maximum(run[row], run[row - 1] * fade)
        run = np.clip(run - rusty, 0, 1) * step(0.5, 0.66, gaussian_filter(self.small, (FINE * 9, FINE * 0.6)) * 3 - 1)
        brown = mix(np.ones((*rusty.shape, 3)) * RUST, np.ones(3) * DEEP, step(0.4, 0.68, self.mid * 0.6 + self.small * 0.42))
        brown = mix(brown, np.ones(3) * LIGHT, step(0.58, 0.8, self.small * 0.6 + self.big * 0.42) * 0.7)
        # Where the paint comes off it curls: a light edge around the rust.
        curl = np.clip(gaussian_filter(rusty, FINE * 0.7) * 2, 0, 1) * (1 - rusty) * paint
        self.tone = self.tone * (1 + 0.04 * curl)
        keep = paint + self.own * 0.22  # glass and tires hardly rust
        self.rgb = mix(self.rgb, brown, np.clip(rusty * keep / np.maximum(self.own + rusty * keep, 1e-6), 0, 1))
        self.own = np.maximum(self.own, rusty * keep)
        # Mostly a shade of the paint: with a color of its own it would shine on the dark cars deep in a heap.
        self.tone = self.tone * (1 - 0.2 * thin * paint) * (1 - 0.34 * run * paint)
        self.put(thin * paint, RUST, 0.1)
        self.put(run * paint, RUST, 0.2)
        if low is not None:
            cake = (
                dirt * np.clip((low + 0.34 - self.z) / 0.34, 0, 1) ** 1.3 * step(low - 0.04, low + 0.02, self.z) * (0.55 + 0.9 * self.mid)
            )
            self.put(np.clip(cake, 0, 0.85), color("5a4632"))
        scratches = Image.new("L", self.size)
        pen, r = ImageDraw.Draw(scratches), self.random
        for _ in range(26):
            a, b, turned, long_ = r.uniform(0, self.size[0]), r.uniform(0, self.size[1]), r.normal(0, 0.22), r.uniform(10, 90) * FINE / 2
            pen.line([(a, b), (a + math.cos(turned) * long_, b + math.sin(turned) * long_)], fill=int(r.uniform(90, 220)), width=FINE // 2)
        self.tone = self.tone * (1 + 0.2 * np.asarray(scratches) / 255 * paint)
        self.high += self.small * 1.2 + rusty * self.small * 2
        # Roblox tints a place by its alpha, also where paint and rust are mixed. There a plain mix comes out nearly white, so it's
        # worked out backward from a usual paint.
        light = lambda c: np.clip(c, 0, 1) ** 2.2
        own = self.own[..., None]
        whole = light(self.tone)[..., None] * (1 - own) * USUAL + light(self.rgb) * own
        picture = np.clip(whole / (own + (1 - own) * USUAL), 0, 1) ** (1 / 2.2)
        whole = np.dstack([picture, 1 - self.own])
        half = tuple(v // FINE for v in self.size)
        shrunk = [np.asarray(Image.fromarray(whole[..., k].astype(np.float32)).resize(half, Image.BOX)) for k in range(4)]
        bump = np.asarray(Image.fromarray(self.high.astype(np.float32)).resize(half, Image.BOX))
        return np.dstack(shrunk), normals(bump, 0.2)


def car_side(kind, seed, gone=False):
    """A car from its right side: its nose points to the right."""
    spec = CARS[kind]
    name, front, rear, (c0, r0, r1, c1), (nose, tail, belt, crown), _ = spec
    p = Panel((name, "gone" if gone else "side"), seed)
    line_ = lambda x: car_line(spec, x)
    xs = np.linspace(rear - 0.05, front + 0.05, 60)
    belts = np.interp(p.x, xs, [line_(x)[1] for x in xs])
    sills = np.interp(p.x, xs, [line_(x)[0] for x in xs])
    # Round shoulders: the light falls from above, and Roblox lights a flat side evenly.
    share = np.clip((p.z - sills) / (belts - sills), 0, 1.4)
    p.tone = np.interp(share, (0, 0.12, 0.45, 0.62, 0.66, 0.9, 1.0, 1.1), (0.7, 0.78, 0.86, 0.9, 1.0, 0.96, 1.08, 1.0))
    # The sill, and what is under a car between its wheels.
    p.put((p.z < sills).astype(float), UNDER)
    p.put(gaussian_filter((p.z < sills - 0.07).astype(float) * (np.abs(p.z - 0.09) < 0.025), FINE * 0.7), color("40372d"), 0.6)
    p.edge = np.maximum(p.edge, (np.abs(p.z - sills - 0.02) < 0.03).astype(float))
    axles, door = (rear + 0.8, front - 0.84), (r0 + r1) / 2 - 0.05
    up = lambda x, by=0.0: line_(x)[1] + by
    roof = crown - 0.065
    foot = belt + 0.035
    # The windows, from the pillar behind the windshield back to the rear one.
    first, last = c1 - 0.2, c0 + (0.2 if name != "wagon" else 0.12)
    top1, top0 = r1 - 0.02, r0 + 0.04
    lean = lambda x: top0 + (x - last) / (first - last) * (top1 - top0)  # a pillar leans more the closer it is to an end
    if name == "van":
        p.pane([(0.62, foot), (first, foot), (top1, roof), (0.62, roof)], 0.9 if gone else 0, (0.8,))
        for a, b in ((-2.05, -1.0), (-0.9, 0.34)):  # its sides are pressed panels
            for z in (0.98, 1.2):
                p.crease([(a, z), (b, z)], 2.2, 0.7)
        p.gap([(0.42, 0.24), (0.42, crown - 0.08)])
        p.gap([(-0.95, 0.24), (-0.95, crown - 0.08), (0.42, crown - 0.08)])
        p.gap([(-0.95, belt + 0.02), (-2.2, belt + 0.02)], 1.2)
        p.shade((np.abs(p.z - belt - 0.05) < 0.03) * (p.x < 0.42), 1.12)
    else:
        cuts = {"coupe": [-0.72], "pickup": []}.get(name, [door]) + ([-1.42] if name == "wagon" else [])
        ends = [first, *cuts, last]
        for k, (b, a) in enumerate(itertools.pairwise(ends)):
            a_, b_ = a + 0.045 * (a != last), b - 0.045 * (b != first)
            seats = {0: (a_ + 0.32,), 1: (a_ + 0.3,)}.get(k, ())
            broken = (0.95 if k == 0 else 0.7) if gone else (0.8 if (k + kind) % 2 == 0 and name != "wagon" else 0)
            corners = [(a_, foot), (b_, foot), (lean(b_), roof), (lean(a_), roof)]
            p.pane(corners, broken, seats)
        p.gap([(lean(last) - 0.05, crown - 0.03), (r1, crown - 0.03), (c1 - 0.08, foot)], 1.2, 0.6)  # the gutter of the roof
    # The doors.
    hinge = c1 - 0.2
    sill = 0.25
    doors = [(door, hinge)] if name != "coupe" else [(-0.72, hinge)]
    if name in ("sedan", "wagon", "hatch"):
        doors.append((max(c0 + 0.22, rear + 0.8 + ARCH - 0.12), door))
    if name == "van":
        doors = [(0.42, hinge + 0.0)]
    for n, (a, b) in enumerate(doors):
        rear_cut = [(a, belt + 0.01), (a, sill + 0.2 * (n == 1)), (a + 0.2 * (n == 1), sill)]
        if gone and n == 0:  # this one is gone: one looks into the cabin
            hole = p.area([(a, belt), (a, sill), (b - 0.03, sill), (b, belt)])
            p.put(hole, color("1c1814"))
            for x, z, tint in ((a + 0.35, 0.42, "4a4037"), (a + 0.42, 0.56, "55493d"), (b - 0.2, 0.55, "37322c")):
                p.put(
                    gaussian_filter(p.area([(x - 0.2, z - 0.12), (x + 0.2, z - 0.14), (x + 0.16, z + 0.05), (x - 0.18, z + 0.1)]), FINE),
                    color(tint),
                    0.9,
                )
            p.edge = np.maximum(p.edge, np.clip(gaussian_filter(hole, FINE * 2) * 2, 0, 1) - hole)
            continue
        p.gap([*rear_cut, (b - 0.05, sill), (b, sill + 0.12), (b, belt + 0.01)], 1.6)
        # Its handle, in a hollow.
        x = a + 0.13
        p.put(p.area([(x - 0.02, belt - 0.13), (x + 0.17, belt - 0.13), (x + 0.17, belt - 0.07), (x - 0.02, belt - 0.07)]), UNDER, 0.75)
        p.put(p.area([(x, belt - 0.105), (x + 0.15, belt - 0.105), (x + 0.15, belt - 0.075), (x, belt - 0.075)]), CHROME)
    # A fold along the whole car, a strip of rubber on it, and a second fold above the sill.
    where = np.linspace(rear + 0.12, front - 0.12, 24)
    p.crease([(x, up(x, -0.17)) for x in where], 2.0, 1.0)
    p.crease([(x, 0.33) for x in np.linspace(axles[0] + ARCH, axles[1] - ARCH, 4)], 1.8, 0.8)
    if name in ("wagon", "van", "pickup"):
        p.put(p.line([(x, 0.44) for x in (rear + 0.4, front - 0.4)], 5), RUBBER, 0.9)
        p.put(p.line([(x, 0.465) for x in (rear + 0.4, front - 0.4)], 1), CHROME, 0.6)
    # The mirror's stub, the fuel flap, and a dent with a sharp fold in a fender.
    p.put(p.area([(c1 - 0.24, belt + 0.02), (c1 - 0.06, belt + 0.02), (c1 - 0.1, belt + 0.12), (c1 - 0.24, belt + 0.12)]), color("2b2926"))
    flap = (rear + 0.42, tail - 0.14)
    p.gap([(flap[0] + 0.08 * math.cos(a), flap[1] + 0.07 * math.sin(a)) for a in np.linspace(0, 6.4, 16)], 1.0)
    p.crease([(front - 1.25, nose - 0.02), (front - 0.98, nose - 0.2)], 2.4, 1.0)
    p.crease([(rear + 1.0, tail - 0.03), (rear + 1.25, tail - 0.26), (rear + 1.6, tail - 0.3)], 2.4, 1.0)
    # Lamps around the corners, and the bumpers.
    p.lamp(
        [(front - 0.24, nose - 0.17), (front + 0.05, nose - 0.17), (front + 0.05, nose - 0.02), (front - 0.17, nose - 0.02)],
        color("8b887b"),
        gone,
    )
    p.lamp(
        [(front - 0.36, nose - 0.15), (front - 0.26, nose - 0.15), (front - 0.2, nose - 0.03), (front - 0.3, nose - 0.03)], color("a8612a")
    )
    p.lamp([(rear - 0.05, tail - 0.19), (rear + 0.2, tail - 0.19), (rear + 0.15, tail - 0.02), (rear - 0.05, tail - 0.02)], color("7a2219"))
    for a, b in ((rear - 0.05, axles[0] - ARCH + 0.04), (axles[1] + ARCH - 0.04, front + 0.05)):
        bar = p.area([(a, SILL - 0.03), (b, SILL - 0.03), (b, SILL + 0.13), (a, SILL + 0.13)])
        p.put(bar, color("4b4842"))
        p.shade(bar * (p.z > SILL + 0.075), 1.35)
        p.high += 5 * bar
    for n, x in enumerate(axles):
        p.wheel(x, 0.31, 0.31, name in ("coupe", "hatch") or (name == "sedan" and n == 0), gone and n == 1, ARCH - 0.01)
    if name == "pickup":  # the edge of its bed
        p.gap([(c0 - 0.02, 0.24), (c0 - 0.02, belt + 0.04)], 2.0)
        p.shade((p.x < c0) * (np.abs(p.z - belts + 0.02) < 0.03), 1.2)
    return p.finish(0.34 if gone else (0.08, 0.15, 0.1, 0.12, 0.13, 0.17)[kind], low=SILL)


def car_top(kind, seed):
    """A car from above: hood, windshield, roof, rear window and trunk. Its nose points to the right."""
    spec = CARS[kind]
    name, front, rear, (c0, r0, r1, c1), _, wide = spec
    p = Panel((name, "top"), seed)
    y = np.abs(p.z) / wide
    p.tone = np.interp(y, (0, 0.55, 0.8, 1.0), (1.0, 0.95, 1.03, 0.9))
    # The hood, with two folds that run to the nose.
    p.gap(
        [(c1 + 0.04, -wide * 0.8), (front - 0.16, -wide * 0.72), (front - 0.1, 0), (front - 0.16, wide * 0.72), (c1 + 0.04, wide * 0.8)],
        1.6,
    )
    for side in (-1, 1):
        p.crease([(c1 + 0.1, side * wide * 0.42), (front - 0.2, side * wide * 0.3)], 2.4, 1.0)
    p.put(p.area([(c1 - 0.02, -wide * 0.8), (c1 + 0.09, -wide * 0.76), (c1 + 0.09, wide * 0.76), (c1 - 0.02, wide * 0.8)]), RUBBER)
    bent = c1 + (front - c1) * 0.5
    p.crease([(bent - 0.1, -wide * 0.75), (bent + 0.12, -wide * 0.2), (bent - 0.05, wide * 0.7)], 3.0, 1.3)
    p.pane(
        [(c1 - 0.01, -wide * 0.83), (r1 + 0.03, -wide * 0.7), (r1 + 0.03, wide * 0.7), (c1 - 0.01, wide * 0.83)], 0.75 if kind % 2 else 0.5
    )
    p.gap([(r1, -wide * 0.72), (r0, -wide * 0.72)], 1.4, 0.8)
    p.gap([(r1, wide * 0.72), (r0, wide * 0.72)], 1.4, 0.8)
    p.shade((np.abs(p.x - (r0 + r1) / 2) < (r1 - r0) / 2) * (y < 0.7), 1.06)
    if name in ("van", "wagon"):
        for k in range(-2, 3):
            p.crease([(r1 - 0.12, k * wide * 0.24), (r0 + 0.12, k * wide * 0.24)], 2.2, 0.8)
    else:
        p.crease([(r1 - 0.1, -wide * 0.4), ((r0 + r1) / 2, wide * 0.1), (r0 + 0.1, wide * 0.5)], 3.0, 1.3)
    if name != "van":
        p.pane(
            [(c0 + 0.02, -wide * 0.8), (r0 - 0.03, -wide * 0.68), (r0 - 0.03, wide * 0.68), (c0 + 0.02, wide * 0.8)],
            0.0 if kind % 2 else 0.8,
        )
    if name == "pickup":  # its bed, with ribs
        bed = p.area([(rear + 0.1, -wide * 0.82), (c0 - 0.06, -wide * 0.82), (c0 - 0.06, wide * 0.82), (rear + 0.1, wide * 0.82)])
        p.put(bed, color("3a342d"))
        p.shade(bed * (np.sin(p.z * 34) > 0.2), 1.5)
        p.edge = np.maximum(p.edge, np.clip(gaussian_filter(bed, FINE * 2) * 2, 0, 1) - bed)
    elif c0 - rear > 0.3:
        p.gap([(c0 - 0.04, -wide * 0.78), (rear + 0.12, -wide * 0.72), (rear + 0.12, wide * 0.72), (c0 - 0.04, wide * 0.78)], 1.6)
        p.crease([(c0 - 0.1, -wide * 0.5), (rear + 0.2, wide * 0.4)], 3.0, 1.2)
    for side in (-1, 1):  # the lamps, where they reach around onto the fender
        p.lamp(
            [
                (front - 0.1, side * wide * 0.62),
                (front + 0.05, side * wide * 0.62),
                (front + 0.05, side * wide),
                (front - 0.16, side * wide),
            ],
            color("8b887b"),
        )
    return p.finish((0.16, 0.1, 0.13, 0.2, 0.12, 0.17)[kind], low=None, dents=1.2)


def car_end(kind, seed, behind=False):
    """A car's face or its tail, up to the edge of its hood."""
    spec = CARS[kind]
    name, _, _, _, (nose, tail, _, _), wide = spec
    high = tail if behind else nose
    p = Panel((name, "rear" if behind else "front"), seed)
    y = np.abs(p.x) / wide
    p.tone = np.interp(p.z, (0.2, 0.35, high - 0.06, high), (0.76, 0.88, 0.97, 1.08)) * np.interp(y, (0, 0.86, 1), (1, 1, 0.8))
    p.put((p.z < 0.15).astype(float), UNDER)
    for side in (-1, 1):  # the tires under it
        p.put(
            p.area([(side * wide * 0.72, 0), (side * wide * 0.95, 0), (side * wide * 0.95, 0.17), (side * wide * 0.72, 0.17)]),
            color("2f2c26"),
        )
    z0, z1 = SILL + 0.17, high - 0.03
    if behind:
        p.gap([(-wide * 0.6, z0 - 0.02), (-wide * 0.6, high + 0.03)], 1.4)
        p.gap([(wide * 0.6, z0 - 0.02), (wide * 0.6, high + 0.03)], 1.4)
        plate = p.area([(-0.26, z0 + 0.03), (0.26, z0 + 0.03), (0.26, z0 + 0.15), (-0.26, z0 + 0.15)])
        p.put(np.clip(gaussian_filter(plate, FINE * 1.2) * 3, 0, 1), RUBBER)
        p.put(plate, color("8d8979"))
        at = -0.21
        while at < 0.17:  # its letters are worn off to marks
            broad = p.random.uniform(0.02, 0.05)
            p.put(p.area([(at, z0 + 0.06), (at + broad, z0 + 0.06), (at + broad, z0 + 0.12), (at, z0 + 0.12)]), color("4a473f"), 0.7)
            at += broad + p.random.uniform(0.012, 0.05)
        p.crease([(-wide * 0.55, z1 - 0.06), (0.1, z1 - 0.09), (wide * 0.55, z1 - 0.05)], 2.0, 1.0)
        for side in (-1, 1):
            inner = 0.64 if name != "coupe" else 0.4
            p.lamp(
                [(side * wide * a, z) for a, z in ((inner, z0 + 0.02), (0.96, z0 + 0.02), (0.96, z1), (inner, z1))],
                color("6d2018"),
                kind == 1 and side < 0,
            )
            p.lamp(
                [
                    (side * wide * a, z)
                    for a, z in ((inner + 0.03, z0 + 0.04), (inner + 0.12, z0 + 0.04), (inner + 0.12, z1 - 0.02), (inner + 0.03, z1 - 0.02))
                ],
                color("7c776a"),
            )
    else:
        grille = p.area([(-wide * 0.58, z0 - 0.01), (wide * 0.58, z0 - 0.01), (wide * 0.6, z1 - 0.01), (-wide * 0.6, z1 - 0.01)])
        p.put(np.clip(gaussian_filter(grille, FINE * 1.2) * 3, 0, 1), CHROME, 0.8)
        p.put(grille, color("14110e"))
        bars = np.sin(p.z * 210) > 0.35 if kind % 2 == 0 else np.sin(p.x * 95) > 0.45
        p.put(grille * bars, color("6d6a62"), 0.9)
        hole = p.area(
            [
                (wide * (0.1 + 0.12 * math.cos(a) * (1 + 0.4 * (k % 2))), z0 + 0.1 + 0.09 * math.sin(a))
                for k, a in enumerate(np.linspace(0, 6.28, 13))
            ]
        )
        p.put(hole, UNDER)
        for side in (-1, 1):
            x, gone = side * wide * 0.79, (kind + (side > 0)) % 3 == 0
            if kind in (1, 3, 5):
                ring = p.round(x, (z0 + z1) / 2, 0.135)
                p.put(ring, CHROME)
                p.put(p.round(x, (z0 + z1) / 2, 0.115), color("1a1715") if gone else color("918f83"))
                p.put(p.round(x - 0.03, (z0 + z1) / 2 + 0.03, 0.045), color("5a5046") if gone else color("a9a89d"), 0.8)
            else:
                p.lamp([(x - 0.15, z0), (x + 0.15, z0), (x + 0.15, z1 - 0.02), (x - 0.15, z1 - 0.02)], color("8b887b"), gone)
                p.lamp(
                    [
                        (side * wide * 0.96 - 0.03, z0),
                        (side * wide * 0.96 + 0.05, z0),
                        (side * wide * 0.96 + 0.05, z1 - 0.02),
                        (side * wide * 0.96 - 0.03, z1 - 0.02),
                    ],
                    color("a8612a"),
                )
    # The bumper: a bar that shines at its upper edge, bent in one place.
    bar = p.area(
        [
            (-wide - 0.05, SILL - 0.03),
            (wide * 0.2, SILL - 0.05),
            (wide + 0.05, SILL - 0.02),
            (wide + 0.05, SILL + 0.13),
            (wide * 0.2, SILL + 0.1),
            (-wide - 0.05, SILL + 0.13),
        ]
    )
    p.put(np.clip(np.roll(bar, FINE * 3, 0) - bar, 0, 1), UNDER, 0.8)
    p.put(bar, color("56544e" if kind % 2 else "403d38"))
    p.shade(bar * (p.z > SILL + 0.07), 1.3)
    p.high += 6 * bar
    p.edge = np.maximum(p.edge, (np.abs(p.z - high) < 0.02).astype(float))
    return p.finish(0.1, low=0.14, dirt=0.5)


def car_wheel(name, seed):
    p = Panel((name, "wheel"), seed)
    p.put(np.ones_like(p.x), color("1d1b17"))
    p.wheel(0, 0, 0.315, name == "alloy")
    return p.finish(0.1, low=None)


def car_floor(seed):
    """What is under a car: its frame, its tank, a shaft and a rusty pipe."""
    p = Panel(("any", "floor"), seed)
    p.put(np.ones_like(p.x), color("2e2721"))
    for z in (-0.5, 0.5):
        p.put(p.area([(-2.4, z - 0.07), (2.4, z - 0.07), (2.4, z + 0.07), (-2.4, z + 0.07)]), color("4c4137"))
    for x in (-1.45, 1.4):
        p.put(p.area([(x - 0.08, -0.95), (x + 0.08, -0.95), (x + 0.08, 0.95), (x - 0.08, 0.95)]), color("5a4c40"))
    p.put(p.area([(-1.2, -0.42), (-0.4, -0.42), (-0.4, 0.42), (-1.2, 0.42)]), color("51402f"))
    p.put(p.line([(-2.4, 0.25), (-0.3, 0.2), (0.3, 0.02), (1.8, 0.0)], 5), color("5d4231"))
    return p.finish(0.3, low=None)


def cars_sheet():
    """The sheet of the cars: their colors with the TintMask, and their normals."""
    colors, bumps = np.zeros((CAR_SHEET, CAR_SHEET, 4)), np.full((CAR_SHEET, CAR_SHEET, 3), (0.5, 0.5, 1.0))
    colors[..., :3], colors[..., 3] = 0.2, 0
    names = [spec[0] for spec in CARS]
    for index, (view, ((left, top, wide, high), _, _)) in enumerate(VIEWS.items()):
        name, look = view
        if view != next(key for key, value in VIEWS.items() if value == VIEWS[view]):  # shown under the name of another car
            continue
        seed = 300 + index * 7
        if look in ("side", "gone"):
            picture, bump = car_side(names.index(name), seed, look == "gone")
        elif look == "top":
            picture, bump = car_top(names.index(name), seed)
        elif look in ("front", "rear"):
            picture, bump = car_end(names.index(name), seed, look == "rear")
        else:
            picture, bump = car_wheel(name, seed) if look == "wheel" else car_floor(seed)
        at = np.s_[max(top - BLEED, 0) : top + high + BLEED, max(left - BLEED, 0) : left + wide + BLEED]
        colors[at], bumps[at] = picture, bump
    # Black tires and glass right beside bright lamps and bumpers flicker from afar, so dust lies on the one and dulls the other.
    bare = 1 - colors[..., 3:]
    dusty = np.sqrt(colors[..., :3] ** 2 + np.array(DUST) ** 2)
    colors[..., :3] += bare * (np.where(dusty > DULL, DULL + 0.55 * (dusty - DULL), dusty) - colors[..., :3])
    colors[..., :3] *= 1 - PALE * colors[..., 3:]
    # From 1,000 studs away one car is three pixels high. With nearly black sills under pale doors a stack was striped noise, for the
    # critics of six maps out of seven (2026-12-26). So what isn't painted is half as far from the paint.
    colors[..., :3] += bare * CAKED * (np.array(MUD) - colors[..., :3])
    return colors, bumps


def save_cars(folder):
    for name, picture in zip(("color", "normal"), cars_sheet()):
        Image.fromarray((np.clip(picture, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(folder, f"cars_{name}.png"))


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
    save_cars(folder)


if __name__ == "__main__":
    main(sys.argv[1])
