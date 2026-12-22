"""Set Elephant Guard: a war elephant's leg. Rows of steel tiles, tusks and red cloth, over a shin that is a trunk, with an oil lamp
on each side.

Justin approved the preview on 2026-12-22 ("The 5 legs are good"). Made from scratch together with its effect. The tiles are sewn like
the elephant armor in the Royal Armouries in Leeds."""

import math

import numpy as np
from mathutils import Vector

from kit.fine import blend, dirty, grain, stains
from kit.kit import Part, box, frame
from kit.scratch import lug, share, wander
from kit.shell import KEEL, SQUARE, shell

GRADE = "Warlord"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Thick grey-brown hide, ivory, brass, black steel and red cloth. The steel of the tiles is a darker share of the ivory.
COLORS = ("#5a4e42", "#d9c9a3", "#8f6526", "#17171a", "#5a1519")
# Roblox draws Neon with much more contrast by day, so a warm flame starts out pink.
GLOW = "#ff9272"
# Hide, ivory and cloth don't shine like metal.
MATERIALS = {"Primary": "SmoothPlastic", "Secondary": "SmoothPlastic", "Detail": "Fabric"}

TAU = math.tau
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
# The joints of a leg that bends backward, as in src/shared/LegSkin.luau.
HIP, KNEE, ANKLE = Vector((0, 0, 18.4)), Vector((0, -8, 3)), Vector((0, 4, -17))
STEEL = share("#5d5a52", COLORS[1])
FOLDS = 11


def hide(point, _facing):
    """Old hide, darker in patches."""
    return 0.55 + 0.45 * max(0, min(1, (0.6 * wander(point, 0.4) + 0.4 * wander(point, 1.7) - 0.25) / 0.4))


def bone_and_steel(point, _facing):
    """The tusks are ivory and get browner toward the root. Everything else in this channel is steel."""
    if point.y > 3.7 and 4 < point.z < 10.5:
        old = max(0, min(1, (6.8 - point.y) / 3)) * 0.4 + 0.25 * wander(Vector((point.x * 4, point.z * 0.6, point.y * 0.6)), 1)
        return 1 - 0.35 * old, 1 - 0.55 * old, 1 - 0.8 * old
    worn = 0.7 + 0.5 * wander(point, 0.9)
    return tuple(min(1, c * worn) for c in STEEL)


def brass(point, _facing):
    """A red stone sits in the middle of each joint of the trunk."""
    for joint, out in ((KNEE, 4.55), (ANKLE, 3.55)):
        if abs(point.x) > out and math.hypot(point.y - joint.y, point.z - joint.z) < 0.52:
            return share("#a8202c", COLORS[2])
    return 1.0


SHADES = {"Primary": hide, "Secondary": bone_and_steel, "Accent": brass}


def fine_hide(points, _facing, _base):
    """Dust in the pores of the hide."""
    much = 0.45 * grain(points, 0.4) + 0.3 * grain(points, 1.7) + 0.25 * grain(points, 6)
    return np.repeat((0.42 + 0.58 * np.clip((much - 0.25) / 0.4, 0, 1))[:, None], 3, 1)


def fine_ivory(points, _facing, base):
    """Brown stains on the tusks, and tiles that are worn."""
    tusk = (points[:, 1] > 3.7) & (points[:, 2] > 4) & (points[:, 2] < 10.5)
    old = blend((1, 1, 1), share("#6b4a22", COLORS[1]), stains(points, 0.5) * 0.8)
    return np.where(tusk[:, None], old, base * (0.75 + 0.4 * grain(points, 4))[:, None])


OLD_BRASS = dirty(share("#4c3414", COLORS[2]), 0.7, 0.6)
FINE = {
    "Primary.Thigh": (fine_hide, 8000),
    "Primary.Shin": (fine_hide, 9000),
    "Primary.Foot": (fine_hide, 5000),
    "Secondary.Thigh": (fine_ivory, 11000),
    "Secondary.Shin": (fine_ivory, 5000),
    "Accent.Thigh": (OLD_BRASS, 18000),
    "Accent.Foot": (OLD_BRASS, 6000),
}


def side(at, right, up, out):
    """A frame at a point whose third axis points outward, whichever side of the leg it is on."""
    right, up = Vector(right), Vector(up)
    return frame(at, right if right.cross(up).dot(Vector(out)) > 0 else -right, up)


def ring(wide):
    """A short band around a tusk."""
    return [(0, wide - 0.12), (0.25, wide), (0.75, wide), (1, wide - 0.12)]


def flank(p, s):
    """One side of the thigh: tiles sewn row over row, a brass boss over the hip and a tusk with two bands."""
    for row in range(6):
        for k in range(4 if row > 4 else 5):
            at = (s * (4.35 + 0.064 * (5 - row)), 2.8 - 1.9 * k - 0.45 * row, 17.4 - 1.95 * row)
            tile = [(-0.86, -1.0), (0.86, -1.0), (0.86, 0.9), (0.6, 1.12), (-0.6, 1.12), (-0.86, 0.9)]
            p.slab("Secondary" if (row + k) % 4 else "Accent", side(at, Y, (s * 0.12, 0, 1), X * s), tile, 0.3, 0.08)
    boss = Vector((s * 4.3, 6.4, 13.2))
    p.turned("Accent", boss - X * s * 0.5, boss + X * s, [(0, 1.9), (0.3, 1.95), (0.45, 1.6), (0.6, 1.65), (0.8, 1.0), (1, 0.3)], 28)
    for i in range(10):
        nail = boss + 1.72 * (Y * math.cos(TAU * i / 10) + Z * math.sin(TAU * i / 10))
        p.turned("Detail", nail, nail + X * s * 0.3, [(0, 0.2), (0.6, 0.17), (1, 0.06)], 8)
    tusk = [Vector(q) for q in ((s * 3.4, 3.8, 9.2), (s * 4.6, 6.6, 6.2), (s * 4.75, 8.6, 5.6), (s * 4.3, 9.7, 7.8))]
    p.horn("Secondary", tusk, [1.05, 0.9, 0.62, 0.06], 14)
    for a, b, t, wide in ((tusk[0], tusk[1], 0.06, 1.22), (tusk[1], tusk[2], 0.08, 1.08)):
        at, way = a.lerp(b, t), (b - a).normalized()
        p.turned("Accent", at - way * 0.35, at + way * 0.35, ring(wide), 18)


def cloth(p, s):
    """Red cloth behind the tiles, in strips with a brass hem and a small bell."""
    for i in range(5):
        at, long = Vector((s * 4.7, 2.4 - 2.05 * i, 7.2 - 0.35 * i)), 5.0 - 0.5 * abs(i - 2)
        strip = [(-0.98, 0), (-0.98, 0.8 - long), (0, -long), (0.98, 0.8 - long), (0.98, 0)]
        hem = [(-0.98, 0.8 - long), (0, -long), (0.98, 0.8 - long), (0.98, 1.3 - long), (0, 0.5 - long), (-0.98, 1.3 - long)]
        p.slab("Detail", side(at, Y, Z, X * s), strip, 0.16, 0.05, both=True)
        p.slab("Accent", side(at + X * s * 0.08, Y, Z, X * s), hem, 0.16, 0.04)
        end = at - Z * (long - 0.1)
        p.turned("Accent", end, end - Z * 1.2, [(0, 0.1), (0.15, 0.24), (0.5, 0.36), (0.85, 0.48), (1, 0.4)], 14)


def lamp(p, s):
    """An oil lamp on a chain. Its brass is a mesh of its own, so that the game can swing it. The flame stays with the leg."""
    top = Vector((s * 5.0, 5.7, 11.4))
    middle = top - Z * 3.9
    with p.turns("LampA" if s > 0 else "LampB", "Accent"):
        for j in range(4):
            wide = (Y if j % 2 else X) * 0.22
            links = [top - Z * (0.35 + 0.62 * j) + wide * math.cos(TAU * m / 10) + Z * 0.42 * math.sin(TAU * m / 10) for m in range(10)]
            p.loop("Accent", links, 0.075, 6)
        bowl = [(0, 0.1), (0.1, 0.42), (0.18, 0.2), (0.35, 0.8), (0.7, 1.0), (0.9, 0.95), (1, 0.8)]
        p.turned("Accent", middle - Z * 1.5, middle - Z * 0.2, bowl, 22)
        p.turned("Accent", middle + Z * 1.25, middle + Z * 2.0, [(0, 0.95), (0.2, 0.8), (0.6, 0.35), (1, 0.12)], 18)
        for m in range(4):
            out = X * math.cos(TAU * m / 4 + 0.4) + Y * math.sin(TAU * m / 4 + 0.4)
            p.horn("Accent", [middle + out * r + Z * z for r, z in ((0.85, -0.3), (0.95, 0.6), (0.85, 1.35))], [0.08, 0.08, 0.08], 6)
    p.turned("Glow", middle - Z * 0.3, middle + Z, [(0, 0.3), (0.2, 0.52), (0.45, 0.42), (0.8, 0.14), (1, 0.01)], 14)


def thigh(p):
    p.turned("Hardware", (0, 0, 25), (0, 0, 20.4), [(0, 4.6), (0.22, 4.6), (0.3, 3.8), (1, 3.2)])
    lug(p, HIP - X * 4.6, HIP + X * 4.6, 2.9)
    p.horn("Hardware", [HIP, (0, -2.4, 11), KNEE], [2.5, 2.4, 1.9], 12)
    brow = [(0, 3.6, 21.2), (0, 6.2, 13.5), (0, 1.2, 5.0)]
    for start, end in ((0, 0.62), (0.65, 1)):
        shell(p, "Primary", brow, [(3.6, 1.6), (5.4, 2.6), (4.9, 2.4), (2.6, 1.3)], (0, 1, 0.15), start, end, X, SQUARE)
    shell(p, "Primary", [(0, -3.6, 19.5), (0, -6.4, 13), (0, -7.8, 6.5)], [(3.0, 1.2), (4.2, 1.8), (3.0, 1.2)], (0, -1, 0.1), 0, 1, X, SQUARE)
    for z, y, wide in ((19.0, 5.9, 2.7), (11.6, 7.4, 3.6)):
        p.slab("Accent", frame((wide, y, z), -X, (0, -0.12, 1)), box(0, 0, 2 * wide, 1.0, 0.25), 0.55, 0.12)
    for i in range(5):
        at = Vector((0, 6.9 + 0.6 * math.sin(i * 0.7), 18 - 1.55 * i))
        p.turned("Accent", at, at + Y, [(0, 0.62), (0.4, 0.66), (0.7, 0.4), (1, 0.08)], 14)
    for s in (1, -1):
        flank(p, s)
        cloth(p, s)
        lamp(p, s)


def shin(p):
    """A trunk: thick folds that overlap, with a plate on the front."""
    lug(p, KNEE - X * 4.4, KNEE + X * 4.4, 1.95, bolts="Accent")

    def at(t):
        return KNEE.lerp(ANKLE, t) - Y * 1.75 * math.sin(t * math.pi)

    for i in range(FOLDS):
        t, u = i / FOLDS, min(1, (i + 1.28) / FOLDS)
        r, q = 3.9 - 1.35 * t, 3.9 - 1.35 * u
        if i == 0:
            r = q = 3.2
        fold = [(0, r * 0.72), (0.1, r * 0.97), (0.55, r), (0.85, q * 0.98), (1, q * 0.75)]
        fold = [(t, min(size, 1.95 + 9 * (i + t) / FOLDS)) for t, size in fold]
        p.turned("Secondary" if i % 2 else "Primary", at(t), at(u), fold, 22)
    for start, end in ((0, 0.47), (0.5, 1)):
        shell(p, "Primary", [(0, -4.8, 4.8), (0, -2.8, -5), (0, 4.5, -14)], [(2.8, 1.2), (4.3, 2.1), (3.7, 1.9), (2.6, 1.2)], (0, 1, 0.35), start, end, X, KEEL)


def foot(p):
    """Round and heavy, with brass nails."""
    lug(p, ANKLE - X * 3.4, ANKLE + X * 3.4, 1.9, bolts="Accent")

    def oval(r, z):
        return [(math.cos(TAU * i / 28) * r, 0.8 + math.sin(TAU * i / 28) * r * 1.22, z) for i in range(28)]

    here = frame((0, 0, 0), X, Y)
    p.loft("Primary", here, [oval(r, z) for z, r in ((-24.6, 5.0), (-23.2, 5.5), (-21.4, 5.3), (-19.6, 4.1), (-18.0, 3.1), (-16.8, 2.4))])
    p.loft("Hardware", here, [oval(r, z) for z, r in ((-25, 4.7), (-24.4, 5.2))])
    for i in range(7):
        a = math.pi / 2 + (i - 3) * 0.42
        at = Vector((math.cos(a) * 5.2, 0.8 + math.sin(a) * 6.5, -23.6))
        out = Vector((math.cos(a), math.sin(a) * 1.1, 0)).normalized()
        p.horn("Accent", [at + Z * 2.6 - out * 0.9, at + Z * 0.8 + out * 0.1, at - Z * 0.95 + out * 0.3], [0.7, 0.85, 0.6], 10)
    band = [(0, 4.4), (0.2, 4.85), (0.8, 4.75), (1, 4.2)]
    with p.placed(frame((0, 0.8, -20.4), X, Y)):
        p.loft("Accent", frame((0, 0, 0), X, Y), [[(math.cos(TAU * i / 40) * r, math.sin(TAU * i / 40) * r * 1.2, z * 0.8) for i in range(40)] for z, r in band])


def build():
    p = Part("WarlordReverseLeg2", (12, 20, 50), seed=7)
    p.bevel = 0.05
    p.raw = ("Accent.Thigh", "Accent.LampA", "Accent.LampB")
    for name, make in (("Thigh", thigh), ("Shin", shin), ("Foot", foot)):
        with p.piece(name):
            make(p)
    return p
