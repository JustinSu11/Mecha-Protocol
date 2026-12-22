"""Set Sunrise: a leg like a flying buttress. A rose window is its knee, and glass burns between its two stone arches.

Justin approved the preview on 2026-12-22 ("The 5 legs are good"). Made from scratch together with its effect."""

import math
import random

from mathutils import Vector

from kit.fine import blend, grain, stains
from kit.kit import Part, frame
from kit.scratch import arc, lug, share, wander

GRADE = "God"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 14000
# Pale stone, weathered stone, gold and black steel.
COLORS = ("#a9a294", "#8d867a", "#b98d3c", "#1b1b20", "#6d675d")
GLOW = "#e6d9c4"
# Metal would make the old marble shine.
MATERIALS = {"Primary": "SmoothPlastic", "Secondary": "SmoothPlastic", "Detail": "SmoothPlastic"}

TAU = math.tau
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
# The joints of an arched spider leg, as in src/shared/LegSkin.luau.
KNEE, ANKLE, TIP = Vector((1.5, 0, 13.6)), Vector((11.2, 0, -6.5)), Vector((14.2, 0, -19.97))
# The glass, as shares of its paint: gold, orange and red. So it stays stained glass in every color.
# The light is nearly white, for the sun in the middle. The glass around it makes it golden.
GOLD = (1, 0.607, 0.137)
GLASS = [(1, 0.62, 0.25), (1, 0.34, 0.3), (0.85, 0.03, 0.9), (1, 0.75, 0.4), (0.7, 0.02, 0.6)]
WINDOW = 1.45
tints = {}


def key(point):
    return tuple(round(c, 2) for c in point)


def stone(point, _facing):
    """Rain and soot on old stone."""
    return 0.5 + 0.5 * max(0, min(1, (wander(point, 0.5) - 0.25) / 0.4))


SHADES = {"Primary": stone, "Secondary": stone, "Glow": lambda point, _facing: tints.get(key(point), 1.0)}


def old_stone(paint):
    return lambda points, _facing, _base: blend((1, 1, 1), share("#4a4238", paint), stains(points, 0.5) * 0.75)


def mottled(points, _facing, base):
    """Hand-made glass is never even."""
    much = 0.6 * grain(points, 1.3) + 0.4 * grain(points, 4)
    return base * (0.6 + 0.85 * much)[:, None]


FINE = {
    "Primary.Thigh": (old_stone(COLORS[0]), 14000),
    "Primary.Shin": (old_stone(COLORS[0]), 19500),
    "Primary.Foot": (old_stone(COLORS[0]), 6000),
    "Secondary": (old_stone(COLORS[1]), 4000),
    "Glow.Thigh": (mottled, 7000),
    "Glow.Shin": (mottled, 14000),
    "Glow.Foot": (mottled, 2000),
}


def flat(point, y=0):
    return Vector((point[0], y, point[1]))


def pane(p, points, dice, tint=None):
    """A piece of glass that shines to both sides, brighter in its middle."""
    if len(points) < 3:
        return
    points = [Vector(q) for q in points]
    middle = sum(points, Vector((0, 0))) / len(points)
    tint, bright = tint or dice.choice(GLASS), dice.uniform(0.42, 0.9)
    rings = []
    for size, y, light in ((0.05, -0.16, 1), (0.6, -0.16, 0.86), (0.985, -0.14, 0.6), (0.985, 0.14, 0.6), (0.6, 0.16, 0.86), (0.05, 0.16, 1)):
        ring = [flat(middle + (q - middle) * size, y) for q in points]
        rings.append(ring)
        for q in ring:
            tints[key(q)] = tuple(c * gold * bright * light for c, gold in zip(tint, GOLD, strict=True))
    p.loft("Glow", frame((0, 0, 0), X, Y), rings)


def curve(ends, t):
    a, b, c = (Vector(q) for q in ends)
    return a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t


def bay(p, upper, lower, fields, widths, dice):
    """Two ribs of stone with glass between them. A pointed arch of gold stands in each field."""
    high, low = ([curve(ends, i / 24) for i in range(25)] for ends in (upper, lower))
    for line in (high, low):
        p.bent("Primary", [flat(q) for q in line[::2]], widths, 0.7, Y)
    for j in range(fields):
        a, b = round(24 * j / fields), round(24 * (j + 1) / fields)
        u, d = high[a : b + 1], low[a : b + 1]
        p.horn("Primary", [flat(u[0]), flat(d[0])], [0.34, 0.34], 8)
        tip = u[len(u) // 2].lerp(d[len(d) // 2], 0.16)
        left, right = (tip.lerp(d[i].lerp(u[i], 0.75), 0.35) for i in (0, -1))
        arch = [d[0].lerp(u[0], 0.55), left, tip, right, d[-1].lerp(u[-1], 0.55)]
        pane(p, [d[0], *arch, d[-1], *reversed(d[1:-1])], dice)
        pane(p, [d[0].lerp(u[0], 0.6), *u[: len(u) // 2 + 1], tip, left], dice)
        pane(p, [tip, *u[len(u) // 2 :], d[-1].lerp(u[-1], 0.6), right], dice)
        p.horn("Accent", [flat(q) for q in arch], [0.2] * 5, 7)
        p.horn("Accent", [flat(tip), flat(d[len(d) // 2])], [0.13, 0.13], 6)


def rose(p, dice):
    """The window: two rims, eight petals of glass, and the sun in the middle."""
    place = frame(KNEE, X, Z)
    for channel, inner, outer, half in (("Primary", 5.05, 6.0, WINDOW), ("Accent", 4.7, 5.05, WINDOW * 0.8), ("Accent", 1.35, 1.8, WINDOW * 0.95)):
        arc(p, channel, inner, outer, 0, TAU, -half, half, 0.18, 56, place)

    def polar(r, a):
        return KNEE.x + math.cos(a) * r, KNEE.z + math.sin(a) * r

    half = TAU / 16
    for i in range(8):
        a = TAU * i / 8
        p.horn("Primary", [flat(polar(r, a)) for r in (1.7, 3.4, 4.9)], [0.3, 0.36, 0.5], 8)
        petal = [(1.85, 0.3), (3.2, half * 0.8), (3.9, half * 0.72), (4.55, half * 0.35)]
        outline = [polar(r, a + half - turn) for r, turn in petal] + [polar(4.7, a + half)]
        pane(p, outline + [polar(r, a + half + turn) for r, turn in reversed(petal)], dice)
        for s in (1, -1):
            at = flat(polar(5.5, a), s * WINDOW)
            p.turned("Accent", at, at + Y * s * 0.5, [(0, 0.5), (0.4, 0.52), (0.7, 0.3), (1, 0.06)], 14)
    p.ball("Glow", KNEE, 1.3, 24)


def pinnacle(p, at, high, way):
    """A small spire with leaves and a gold bud."""
    way = flat(way).normalized()
    p.turned("Primary", at, at + way * high, [(0, 0.95), (0.16, 0.95), (0.2, 1.15), (0.28, 1.15), (0.32, 0.72), (0.9, 0.14), (1, 0.1)], 8)
    p.turned("Accent", at + way * (high - 0.15), at + way * (high + 0.65), [(0, 0.1), (0.3, 0.3), (0.6, 0.24), (1, 0.02)], 10)
    for out in (Y, -Y, way.cross(Y), Y.cross(way)):
        for t in (0.42, 0.62):
            thin = 0.6 * (t - 0.32)
            leaf = [at + way * high * (t + up) + out * (far - thin) for up, far in ((0, 0.62), (0.08, 0.95), (0.15, 0.8))]
            p.horn("Secondary", leaf, [0.14, 0.15, 0.03], 5)


def thigh(p, dice):
    p.turned("Hardware", (-15, 0, 0), (-11.6, 0, 0), [(0, 4.6), (0.25, 4.6), (0.35, 3.7), (1, 3.1)], 28)
    lug(p, (-10.6, -3.6, 0.5), (-10.6, 3.6, 0.5), 2.5)
    upper = ((-11, 2.4), (-6.2, 13.0), (-2.6, 15.4))
    widths = [2.4, 2.4, 2.4, 2.4, 2.5, 2.6, 2.6, 2.6, 2.6, 2.6, 2.5, 2.4, 2.2]
    bay(p, upper, ((-10.4, -2.2), (-5.4, 5.0), (-1.4, 9.8)), 3, widths, dice)
    pinnacle(p, flat(curve(upper, 0.3)), 3.2, (-0.75, 1))
    pinnacle(p, flat(curve(upper, 0.68)), 3.0, (-0.5, 1))


def shin(p, dice):
    upper = ((5.4, 15.6), (13.4, 11.0), (13.6, -5.4))
    widths = [2.6, 2.6, 2.6, 2.6, 2.6, 2.5, 2.4, 2.4, 2.3, 2.2, 2.1, 2.0, 1.9]
    bay(p, upper, ((3.2, 9.2), (8.4, 5.6), (9.0, -6.6)), 5, widths, dice)
    rose(p, dice)
    for t, high, way in ((0.22, 3.2, (0.75, 0.9)), (0.42, 2.1, (1, 1.1)), (0.6, 1.4, (0.9, 0.9)), (0.78, 1.25, (1, 0.4))):
        pinnacle(p, flat(curve(upper, t)), high, way)
    for s in (1, -1):
        p.horn("Accent", [(3.0, s * 1.7, 8.4), (8.0, s * 1.55, 4.4), (8.9, s * 1.3, -6.0)], [0.22, 0.26, 0.2], 8)
    lug(p, ANKLE - Y * 2.2, ANKLE + Y * 2.2, 1.5)


def foot(p, dice):
    """One tall window that runs out into the point."""
    for s in (1, -1):
        line = [ANKLE + Vector((s * 1.5, 0, -0.6)), (12.55 + s * 1.36, 0, -11.5), (13.7 + s * 0.55, 0, -16.8), TIP]
        p.horn("Primary", line, [0.62, 0.58, 0.4, 0.05], 8, 1.7, Y)
    pane(p, [(10.4, -8.4), (12.6, -8.2), (13.4, -11.4), (13.9, -15.2), (13.7, -17.6), (12.6, -14.8), (11.5, -11.4)], dice, GLASS[2])


def build():
    p = Part("GodArchSpiderLeg", (30, 12, 40), seed=11)
    p.bevel = 0.05
    p.raw = ("Accent.Thigh", "Accent.Shin", "Secondary.Thigh", "Secondary.Shin")
    dice = random.Random(7)
    tints.clear()
    for name, make in (("Thigh", thigh), ("Shin", shin), ("Foot", foot)):
        with p.piece(name):
            make(p, dice)
    return p
