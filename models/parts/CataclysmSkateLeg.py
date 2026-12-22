"""Set Faultline: a column of rock layers, cut by a fault. The two halves slide past each other, and it rolls on two millstones.

Justin approved the preview on 2026-12-22 ("The 5 legs are good"). Made from scratch together with its effect. Each half has a paint
channel of its own, Primary behind the fault and Secondary in front of it, so that the game can slide them."""

import math
import random

import numpy as np
from mathutils import Matrix, Vector

from kit.fine import blend, dirty, stains
from kit.kit import Part, box, frame
from kit.scratch import lug, share, wander

GRADE = "Cataclysm"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 12000
SAND = "#b39a78"
STEEL = "#5d6157"
COLORS = (SAND, SAND, STEEL, STEEL, "#8a5a3c")
GLOW = "#dcff8c"
MATERIALS = {"Primary": "Slate", "Secondary": "Slate", "Detail": "Slate"}
# The rock a layer can be made of: rust, sand, rust, dark clay, sand, grey and rust, over and over.
LAYERS = ("#8a5a3c", SAND, "#8a5a3c", "#3c3430", SAND, STEEL, "#8a5a3c")

TAU = math.tau
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
KNEE, ANKLE = Vector((0, 2.4, 1.0)), Vector((0, -1.6, -14.6))
AXLES = (-3.94, 3.94)
# How wide the fault stands open in the middle of its slide, and how far the halves have slid.
GAP, SLID = 0.39, 0.125
# Where each layer ends below, and its color, from the top down. The shades below read it.
seams = []


def rock(point, _facing):
    """The color of the layer that this point belongs to, with stains. The millstones are grey."""
    stain = 0.62 + 0.45 * wander(point, 0.7)
    if point.z < -15.5:
        color = "#6f6a62"
        ground = math.hypot(min(abs(point.y - axle) for axle in AXLES), point.z + 20.9)
        stain *= 1 if ground > 1.5 else 0.6
    else:
        color = next((color for low, color in seams if point.z > low), seams[-1][1])
    return tuple(c * min(1, stain) for c in share(color, SAND))


def black(point, _facing):
    """The hidden steel is black, and the forks of the skate show their grey."""
    fork = 2.45 < abs(point.x) < 3.53 and point.z < -12.7
    return 1.0 if fork else 0.075


SHADES = {"Primary": rock, "Secondary": rock, "Hardware": black}


def fine_rock(points, _facing, _base):
    """The layers close up: soot and rust in ragged stains."""
    lows, shares = np.array([low for low, _ in seams]), np.array([share(color, SAND) for _, color in seams])
    which = np.minimum((points[:, 2, None] <= lows).sum(1), len(lows) - 1)
    stone = points[:, 2] < -15.5
    found = np.where(stone[:, None], share("#6f6a62", SAND), shares[which])
    return blend(found, share("#3b2c22", SAND), stains(points, 0.7) * 0.7)


FINE = {
    "Primary": (fine_rock, 12000),
    "Secondary.Thigh": (fine_rock, 12000),
    "Secondary.Shin": (fine_rock, 12000),
    "Secondary.Wheels1": (fine_rock, 7000),
    "Secondary.Wheels2": (fine_rock, 7000),
    "Detail": (dirty(share("#3b2c22", COLORS[4]), 0.7, 0.6), 3000),
}


def clip(corners, a, b, c):
    """The side of an outline where a * x + b * y + c is above 0."""
    kept = []
    for i, p in enumerate(corners):
        q = corners[(i + 1) % len(corners)]
        u, v = a * p[0] + b * p[1] + c, a * q[0] + b * q[1] + c
        if u > 0:
            kept.append(p)
        if u * v < 0:
            t = u / (u - v)
            kept.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return kept


def layer(p, channel, outline, low, high, move):
    """One flat layer with cut edges."""
    if len(outline) < 3:
        return
    mx, my = (sum(q[i] for q in outline) / len(outline) for i in (0, 1))
    small = [(mx + (x - mx) * 0.955, my + (y - my) * 0.955) for x, y in outline]
    cut = min(0.14, (high - low) * 0.25)
    rings = [[(x, y, z) for x, y in line] for line, z in ((small, low), (outline, low + cut), (outline, high - cut), (small, high))]
    p.loft(channel, Matrix.Translation(move), rings)


def column(p, top, bottom, middle, wide, deep, at, lean, seed, taper):
    """Flat layers of different thickness, each one split by the slanting fault. `at` is where it cuts and `lean` how it slants."""
    dice = random.Random(seed)
    long = math.hypot(1, lean)
    slide = Vector((0, lean * SLID / long * 0.5 + GAP, SLID / long * 0.5 - lean * GAP * 0.3))
    z, k = top, 0
    while z > bottom + 0.4:
        high = min(dice.choice((0.55, 0.8, 1.2, 1.7, 2.3)), z - bottom)
        color = LAYERS[k % 7]
        out = 1.07 if color in (SAND, STEEL) else 0.95
        size, y0 = taper((top - z) / (top - bottom)), middle(z)
        outline = []
        for i in range(14):
            a = TAU * i / 14
            x, y = math.cos(a), math.sin(a)
            r = (abs(x) ** 3 + abs(y) ** 3) ** (-1 / 3) * size * dice.uniform(0.86, 1.08) * out
            outline.append((x * r * wide, y0 + y * r * deep))
        fault = y0 + at + lean * (z - high / 2 - (top + bottom) / 2)
        for channel, s in (("Primary", 1), ("Secondary", -1)):
            layer(p, channel, clip(outline, -s * 0.22, s, -s * fault - 0.32), z - high + 0.05, z - 0.05, slide * s)
        seams.append((z - high, color))
        z, k = z - high, k + 1


def thigh(p):
    p.turned("Hardware", (0, 0, 25), (0, 0, 20.6), [(0, 4.6), (0.22, 4.6), (0.3, 3.8), (1, 3.0)], 28)
    p.horn("Hardware", [(0, 0, 21), (0, 1.0, 10), KNEE], [1.5] * 3, 12)
    lug(p, KNEE - X * 4, KNEE + X * 4, 2.6, bolts="Accent")
    column(p, 19.8, 4.2, lambda z: -0.65 + 1.15 * math.sin((20 - z) / 8), 4.6, 6.2, 0.2, 0.42, 4, lambda u: 0.82 + 0.34 * math.sin(u * 2.7) - 0.12 * u)
    p.horn("Glow", [(0, -0.5, 20), (0, 0.7, 12), (0, 0.4, 4)], [1.87, 2.1, 1.7], 14)
    # Chips that broke off hang around the column.
    dice = random.Random(12)
    for i in range(6):
        a, r = i * 2.4, dice.uniform(0.5, 1.2)
        chip = [(math.cos(TAU * m / 6) * r * dice.uniform(0.7, 1.2), math.sin(TAU * m / 6) * r * dice.uniform(0.7, 1.2)) for m in range(6)]
        place = Matrix.Translation((math.cos(a) * 5.1, -math.sin(a) * 6.6, 5 + i * 2.3)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(0.3 * math.cos(i), 4, "X")
        p.slab("Detail", place, chip, dice.uniform(0.3, 0.7), 0.08, both=True)


def shin(p):
    p.horn("Hardware", [KNEE, (0, 0.6, -7), ANKLE], [1.4, 1.3, 1.3], 12)
    lug(p, ANKLE - X * 3.4, ANKLE + X * 3.4, 1.9, "Hardware", "Hardware")
    column(p, -2.0, -13.2, lambda z: 1.4 + 0.16 * (z + 2), 4.0, 5.4, -0.2, -0.46, 9, lambda u: 0.95 + 0.14 * math.sin(u * 3) - 0.22 * u)
    p.horn("Glow", [(0, 1.4, -2), (0, 0.6, -8), (0, -0.4, -13)], [1.6, 1.8, 1.45], 14)


def stone(p, y):
    """A millstone with furrows on both faces. The first piece of every furrow glows."""
    hub = Vector((0, y, -20.9))
    grind = [(0, 1.1), (0, 3.7), (0.08, 3.95), (0.42, 4.05), (0.5, 3.85), (0.58, 4.05), (0.92, 3.95), (1, 3.7), (1, 1.1), (0, 1.1)]
    p.turned("Secondary", hub - X * 2.05, hub + X * 2.05, grind, 40)
    for s in (1, -1):
        for k in range(8):
            a = TAU * k / 8
            out, along = Y * math.cos(a) + Z * math.sin(a), Z * math.cos(a) - Y * math.sin(a)
            for j in range(3):
                at = hub + out * (1.6 + 0.55 * j) + along * (0.35 + 0.5 * j) + X * s * 2.02
                p.horn("Glow" if j == 0 else "Secondary", [at, at + out * (1.75 - 0.5 * j) + along * 0.1], [0.12, 0.16], 5)


def foot(p):
    fork = [(-6.2, -20.2), (-5.4, -21.9), (-3.4, -21.9), (-2.4, -20.2), (2.4, -20.2), (3.4, -21.9), (5.4, -21.9), (6.2, -20.2)]
    fork += [(4.8, -17.2), (1.6, -15.4), (0.6, -12.8), (-3.6, -12.8), (-4.6, -15.6)]
    for s in (1, -1):
        p.slab("Hardware", frame((s * 2.5, 0, 0), Y * s, Z), fork, 1.0, 0.25)
        for y in AXLES:
            p.turned("Hardware", (s * 3.54, y, -20.9), (s * 4.1, y, -20.9), [(0, 1.0), (0.5, 1.0), (0.7, 0.6), (1, 0.5)], 6)
            p.turned("Hardware", (0, y, -20.9), (s * 2.4, y, -20.9), [(0, 1.2), (0.9, 1.2), (1, 0.8)], 20)
        p.slab("Hardware", frame((-2.4, s * 7 - (0.5 if s > 0 else 0), -18.6), X, (0, -0.35 * s, 1)), box(0, 0, 4.8, 2.2, 0.4), 0.7, 0.2)
    for i, y in enumerate(AXLES):
        with p.turns(f"Wheels{i + 1}", "Secondary"), p.turns(f"Wheels{i + 1}", "Glow"):
            stone(p, y)


def build():
    p = Part("CataclysmSkateLeg", (12, 16, 50), seed=12)
    p.bevel = 0.04
    p.raw = ("Primary.Thigh", "Primary.Shin", "Secondary.Thigh", "Secondary.Shin")
    seams.clear()
    for name, make in (("Thigh", thigh), ("Shin", shin), ("Foot", foot)):
        with p.piece(name):
            make(p)
    return p
