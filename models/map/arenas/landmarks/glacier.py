"""The Frozen Wave: a wall of blue ice eight mechs high that curls over like a breaking wave, above a research station that a mech
walked through. It follows the waves of blue ice on Antarctica's coast (https://www.snopes.com/fact-check/antarctic-wave/)."""

import math

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from nature import Landmark, Rock, smoothstep
from small import *


# The wave cut across, in the middle: (y, z, how thick). It rises at the back, hangs over its hollow face and comes down again.
CURL = [(176, -70, 80), (132, 30, 60), (98, 110, 45), (62, 180, 34), (12, 242, 26), (-50, 284, 20), (-112, 296, 16), (-162, 280, 12), (-196, 246, 9), (-210, 210, 5)]
FLOOR = [(170, -70, 80), (70, -62, 66), (-30, -66, 56)]


# Snow that the wind left on its back and, as white foam, on the lip that curls over.
# The wave is old, clear ice, deeper than the pale cliffs around it, so it's found from everywhere. Its layers show as paler
# stripes: they run up its back and over the lip, and where it broke off they curl one inside the other. In one dark color it
# looked like a hole in the sky.
KINDS = {
    "snow": dict(code="#f2f8fc", rough=0.8, grain=0.1),
    "rock": dict(code="#3f7fae"),
    "layer": dict(code="#93c8de", rough=0.3, grain=0.1),
    # Light comes through the thin ice of the curl, so deep inside it glows turquoise instead of going black.
    "deep": dict(code="#3fb0c4", rough=0.3, grain=0.1),
}


def faceted(rock, wide, high, seed):
    """Breaks the skin of a field into flat facets with small steps between them, as the cliffs around it have: each piece
    about `wide` studs across stands out or back by up to `high` and leans its own way."""
    near = np.abs(rock.d) < high * 2.5 + 3
    at = np.c_[rock.x[near], rock.y[near], rock.z[near]]
    luck = np.random.default_rng(seed)
    steps = [np.arange(low - wide, up + wide, wide) for low, up in zip(at.min(0), at.max(0))]
    middles = np.stack(np.meshgrid(*steps, indexing="ij"), -1).reshape(-1, 3)
    middles = middles + luck.uniform(-0.45, 0.45, middles.shape) * wide
    which = cKDTree(middles).query(at, workers=-1)[1]
    off = luck.uniform(-1, 1, len(middles))
    lean = luck.normal(0, 1, (len(middles), 3)) * high / wide * 0.8
    rock.d[near] += (off[which] * high + ((at - middles[which]) * lean[which]).sum(1)).astype(np.float32)


def wave(w):
    r = Rock((-330, -258, -40), (330, 270, 350), 3.0, seed=31)
    along = (r.x + 330) / 660
    # It grows toward one end, where it broke off: there one looks into the hollow under it.
    tall = 0.3 + 0.7 * smoothstep(-0.04, 0.74, along) + 0.03 * np.sin(r.x / 31) + 0.02 * np.sin(r.x / 13 + 2)
    y = (r.y - 40 * np.sin(r.x / 190) - 14 * np.sin(r.x / 74 + 1)) / tall
    z = np.where(r.z > 0, r.z / tall, r.z)
    done = np.zeros(r.d.shape, np.float32)  # how far along the curl the nearest part of it is, 1 at its tip
    for line in (CURL, FLOOR):
        for k, ((y0, z0, r0), (y1, z1, r1)) in enumerate(zip(line, line[1:])):
            t = np.clip(((y - y0) * (y1 - y0) + (z - z0) * (z1 - z0)) / ((y1 - y0) ** 2 + (z1 - z0) ** 2), 0, 1)
            d = (np.hypot(y - y0 - (y1 - y0) * t, z - z0 - (z1 - z0) * t) - r0 - (r1 - r0) * t) * tall
            done = np.where(d < r.d, (k + t) / (len(CURL) - 1) if line is CURL else 0, done)
            r.add(d.astype(np.float32), 14)
    # It froze in sheets, one over the next, each with an edge that runs up its back and over the lip.
    sheet = (r.x + 16 * np.sin(r.z / 95) + 60 * r.noise.rough(r.x / 150, r.y * 0 + 9, r.z / 400, 2)) / 74
    sheet = sheet - np.floor(sheet)
    r.d -= (sheet * 17 * (1 - smoothstep(0.93, 1.0, sheet)) - 6) * smoothstep(0.0, 0.12, done) * smoothstep(90, 150, r.z)
    # Flutes run up the face and over the lip, as the water ran.
    flute = np.abs(r.noise.rough(r.x / 24, r.y * 0 + 3, r.z / 700, 2) - 0.5) * 2
    r.d += (0.36 - flute) * (9 + 9 * done)
    r.warp(130, 9)
    # Icicles hang from its edge, long and short ones in groups.
    x = -296.0
    while x < 286:
        high = 0.3 + 0.7 * float(smoothstep(-0.04, 0.74, (x + 330) / 660))
        back = 40 * math.sin(x / 190) + 14 * math.sin(x / 74 + 1)
        long = high * (26 + 84 * abs(math.sin(x / 41)) ** 3 + r.random.uniform(0, 22))
        long = min(long, 232 * high - 20 - 105)  # a mech walks under them
        wide = 5 + max(long, 0) / 13
        top = -203 * high + back + r.random.uniform(-7, 7), 232 * high
        if long > 8:
            r.limb([(x, *top, wide), (x + 1, top[0] - 1, top[1] - 20 - long * 0.55, wide * 0.55), (x + 2, top[0] - 2, top[1] - 20 - long, 1.2)], 7)
        x += wide * r.random.uniform(1.7, 2.9)
    smooth = r.d.copy()
    # The curling edge is torn: bites are out of it.
    bite = np.clip(r.noise.rough(r.x / 34 + 7, r.y / 34, r.z / 34, 3) - 0.52, 0, 1) * 90
    r.d += bite * smoothstep(0.72, 0.95, done)
    faceted(r, 34, 5.0, 77)
    faceted(r, 15, 1.6, 78)
    r.wear(((60, 3.0), (18, 1.0)))
    broken = r.x - 292 + 0.1 * r.z + (r.noise.rough(r.x * 0, r.y / 62, r.z / 62, 3) - 0.5) * 70
    # Closed also where the field ends.
    ends = np.maximum.reduce([broken, np.abs(r.x) - 324, -252 - r.y, r.y - 264])
    # Snow lies where the ice is flat enough, thick in the middle and thin at its edges. Its lip is white all along, like the foam
    # of a breaking wave, and most of its back stays bare and blue.
    snow = Rock((-330, -258, -40), (330, 270, 350), 3.0, seed=31)
    wide = nd.gaussian_filter(smooth, 4)
    flat = np.gradient(wide, axis=2) / np.maximum(np.sqrt(sum(g**2 for g in np.gradient(wide))), 1e-3)
    foam = smoothstep(0.66, 0.8, done) * smoothstep(120, 200, r.z)
    bare = 0.8 + (r.noise.rough(r.x / 46, r.y / 60, r.z / 60, 3) - 0.5) * 0.5 - flat - foam * 1.1
    # The wind drew the snow into ridges. A smooth white cap had no shade and looked like plastic.
    ridges = np.abs(np.sin((r.y + 0.35 * r.x + 26 * r.noise.rough(r.x / 60, r.y / 60, r.z / 60, 2)) / 9)) * 4.5
    snow.d = np.maximum.reduce([smooth - 9 + ridges + np.clip(bare + 0.25, 0, 1) * 34, ends + 5, 60 - r.z]).astype(np.float32)
    r.d = np.maximum(r.d, ends).astype(np.float32)
    # The layers, a little proud of the ice. On the broken end they lie at three depths under the old skin of the wave, and on
    # the rest they run with the sheets, thick and thin and with gaps.
    curls = np.minimum.reduce([np.abs(smooth + deep) - thick for deep, thick in ((8, 3.5), (25, 5.0), (47, 6.5))])
    wide_ = 3.0 + 9.0 * r.noise.rough(r.x / 90 + 5, r.y / 55, r.z / 55, 2)
    gaps = (0.47 - r.noise.rough(r.x / 70, r.y / 45 + 2, r.z / 45, 3)) * 60
    flows = np.maximum.reduce([np.abs(sheet - 0.55) * 74 - wide_, gaps, 35 - r.z])
    layer = Rock((-330, -258, -40), (330, 270, 350), 3.0, seed=31)
    stripes = np.where(broken > -9, curls, flows)
    layer.d = np.maximum.reduce([r.d - 2.2, -r.d - 5, stripes]).astype(np.float32)
    # Deep inside the hollow the ice has another color, with a ragged border, like old ice.
    hollow = np.hypot(y + 60, z - 95) - 135 + (r.noise.rough(r.x / 40, r.y / 30, r.z / 30, 3) - 0.5) * 90
    deep = Rock((-330, -258, -40), (330, 270, 350), 3.0, seed=31)
    deep.d = np.maximum.reduce([r.d - 1.4, -r.d - 5, hollow, -stripes + 1.0]).astype(np.float32)
    w.stone(r, most=62000)
    w.stone(deep, "deep", 16000, 0)
    w.stone(layer, "layer", 18000, 0)
    w.stone(snow, "snow", 14000, 0)


def snow_cabin(w, long=11.0):
    """A station module on stilts, with a band of windows, a hatch and its ladder."""
    for x in (-long * 0.32, long * 0.32):
        for y in (-1.3, 1.3):
            w.bar("slate", "steel", (x, y * 1.4, -0.6), (x, y, 3), 0.34)
    body = move(0, 0, 4.3)
    w.box("any", "calm", (long, 4.2, 1.9), body @ move(0, 0, 0.95), (0.95, 0.72), bare="b", cut=0.1)
    w.box("any", "calm", (long, 4.2, 1.5), body @ move(0, 0, -0.75) @ turn(180, "X"), (0.95, 0.72), bare="b", cut=0.1)
    w.box("bone", "steel", (long * 1.004, 4.26, 0.24), body)
    for side in (-1, 1):
        for i in range(int(long / 2.2)):
            w.box("slate", "machine", (1.3, 0.12, 0.8), body @ move((i + 0.5) * 2.2 - long / 2 + 0.4, side * 1.98, 0.75) @ turn(side * 17, "X"))
    door(w, body @ move(long / 2 - 0.1, 0, -1.2), "slate", 1.1, 2.1)
    stair(w, "ochre", (long / 2 + 3.6, 0, 0), (long / 2 + 0.6, 0, 3.1), Matrix(), 1.2)
    w.box("bone", "vents", (1.8, 1.6, 0.8), body @ move(-long * 0.26, 0, 2.2), bare="b")
    w.rod("slate", body @ Vector((long * 0.3, 0.6, 1.8)), body @ Vector((long * 0.3, 0.6, 5.4)), 0.14)


def snow_cat(w):
    """A tracked snow truck of 6 m."""
    for y in (-1.25, 1.25):
        w.box("slate", "machine", (5.4, 0.8, 1.1), move(0, y, 0.6), (0.82, 1), cut=0.12)
    w.box("any", "calm", (3.2, 2.2, 1.0), move(-0.9, 0, 1.6), bare="b")
    w.box("any", "calm", (1.9, 2.2, 1.9), move(1.5, 0, 2.0), (0.8, 0.9), bare="b", cut=0.08)
    w.box("slate", "machine", (1.95, 2.24, 0.7), move(1.5, 0, 2.3), (0.9, 0.95), bare="tb")
    w.box("ochre", "hazard", (0.3, 3.4, 1.0), move(3.4, 0, 0.7) @ turn(-12, "Y"))


def snow_dish(w, wide=7.0):
    """An antenna dish on a round base, 8 m high."""
    w.tube("bone", "calm", [(1.5, -0.6), (1.2, 3.4)], Matrix(), 3, 5, caps="steel")
    w.box("slate", "machine", (1.6, 1.6, 1.4), move(0, 0, 3.8), cut=0.1)
    bowl = move(0, 0, 5) @ turn(38, "Y")
    rings = [(0.3, 0.0), (wide * 0.28, 0.35), (wide * 0.42, 0.95), (wide * 0.5, 1.6)]
    w.tube("bone", "calm", rings[::-1], bowl, 6, 4, inside=True)
    w.tube("bone", "steel", rings, bowl, 6, 4, inside=True)
    for k in range(3):
        a = k * 2.094
        w.rod("slate", bowl @ Vector((math.cos(a) * wide * 0.45, math.sin(a) * wide * 0.45, 1.4)), bowl @ Vector((0, 0, 3.4)), 0.12)
    w.box("ochre", "calm", (0.6, 0.6, 0.7), bowl @ move(0, 0, 3.5))


own(snow_cabin, snow_cat, falls=(snow_dish,))


def station(w):
    pick = w.random
    # Two rows of cabins in the bay under the lip, a yard for the snow trucks and a field of antennas.
    for k, (x, y, t) in enumerate(((-150, -96, 8), (-128, -112, 84), (-108, -92, 4), (-84, -104, 12), (-60, -90, -6), (-34, -104, 88), (-12, -92, 3), (14, -106, -10), (40, -96, 6))):
        f = w.at(x, y, t, 11)
        w.put("snow_cabin", f @ turn(7, "X") @ FLAT if k in (2, 3, 6) else f, ("red", "orange", "red", "teal")[k % 4])
    for k in range(9):
        x, y = -150 + k * 22 + pick.uniform(-5, 5), -134 - (k % 3) * 9
        f = w.at(x, y, pick.uniform(0, 360), 6, True)
        w.put("snow_cat", f @ FLAT if k in (3, 4, 7) else f, ("orange", "red", "ochre")[k % 3])
    for k in range(6):
        f = w.at(72 + k * 17, -120 - (k % 2) * 22, pick.uniform(150, 260), 6)
        w.put("snow_dish", f @ move(0, 0, 1) @ turn(80, "Y") if k in (1, 4) else f, "bone")
    for k, (x, y) in enumerate(((66, -84), (76, -80), (86, -86), (-168, -120), (-176, -112))):
        w.put("tall_tank", w.at(x, y, k * 50, 7) @ (FLAT if k in (1, 3) else Matrix()), ("bone", "ochre", "teal")[k % 3])
    for k in range(12):
        x, y = -170 + k * 9, -160 + (k % 2) * 4
        w.put("box", w.at(x, y, pick.uniform(-12, 12) + (90 if k % 5 == 2 else 0), 8, True), ("teal", "red", "ochre", "bone")[k % 4])
    w.put("mast", w.at(-100, -148, 30, 2), "red")
    w.put("bent_mast", w.at(56, -140, 200, 2), "red")
    for x, y in ((-90, -124), (0, -124), (60, -100), (-140, -146)):
        crates(w, w.at(x, y, 0, 3), 9, 8)
    w.tracks([(-230, -210, 0), (-110, -112, 0), (-40, -128, 0), (22, -100, 0), (100, -132, 0), (230, -170, 0)], 20, 11)
    w.tracks([(-60, -300, 0), (-46, -170, 0), (-96, -98, 0), (-110, -20, 0)], 20, 11)


def landmark():
    w = Landmark("FrozenWave", "glacier", 31)
    wave(w)
    station(w)
    return w
