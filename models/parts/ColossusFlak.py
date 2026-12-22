"""Cloudbreaker, set Thunderhead: a twin flak gun that runs on a storm in a glass ball. A small spark climbs between the barrels.

Justin approved the preview on 2026-12-22 and called it "a perfect representation of the quality" for Colossus. Made from scratch
together with its effect, not from the older flak guns."""

import math

import bmesh
from mathutils import Matrix, Vector

from kit.kit import Part, box, frame
from kit.scratch import rim, wander
from kit.shell import KEEL, SQUARE, shell

GRADE = "Colossus"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 13000
# Storm grey steel, pale steel, copper, black steel and old copper.
COLORS = ("#3a4048", "#7f868d", "#b06a3a", "#15171b", "#7d5a40")
# The brightest lightning. The clouds are darker and bluer.
GLOW = "#a8c8ff"

TAU = math.tau
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
JAR = Vector((0, -8.4, 0))
STORM = 3.75
BARREL = 2.35
SHOT = [(0, 0.56), (0.6, 0.56), (0.62, 0.48), (0.9, 0.3), (1, 0.1)]
# Where lightning sits behind the clouds, on both sides, above and below, so that the ball is alive from everywhere.
FLASHES = [Vector(q).normalized() for q in ((0.8, 0.5, 0.45), (-0.8, 0.35, -0.5), (0.7, -0.55, -0.5), (-0.75, -0.45, 0.55), (0.1, 0.2, -1), (-0.1, 0.1, 1))]


def storm(point, _facing):
    way = (point - JAR).normalized()
    cloud = max(0, min(1, (wander(way * STORM + Vector((3, 1, 7)), 0.42) - 0.25) / 0.6))
    hot = sum(math.exp(-((way - spot).length / 0.36) ** 2) for spot in FLASHES)
    much = min(1, 0.07 + 0.36 * cloud**1.4 + hot * (0.16 + 0.6 * cloud))
    return much**1.15, much**1.06, much**0.98


SHADES = {"Glow": storm}


def jar(p):
    """The storm and the cage around it. The glass itself comes from the effect in the game."""
    p.ball("Glow", JAR, STORM, 72)
    bmesh.ops.subdivide_edges(p.mesh["Glow"], edges=p.mesh["Glow"].edges[:], cuts=1, use_grid_fill=True)
    for v in p.mesh["Glow"].verts:
        v.co = JAR + (v.co - JAR).normalized() * STORM
    for s in (1, -1):
        p.turned("Hardware", JAR + Y * s * 3.4, JAR + Y * s * 5.5, [(0, 2.0), (0.35, 3.3), (0.72, 3.3), (1, 2.6)], 32)
        p.turned("Accent", JAR + Y * s * 4.1, JAR + Y * s * 4.6, rim(3.1, 3.55, 0.5, 0.1), 32)
        line = [JAR + Y * -5.0 + Z * s * 3.4, JAR + Z * s * 5.4, JAR + Y * 5.4 + Z * s * 4.2]
        shell(p, "Primary", line, [(1.3, 0.7), (2.0, 1.1), (1.9, 1.1), (1.5, 0.8)], Z * s, 0, 1, X, KEEL)
    for i in range(6):
        a = TAU * i / 6 + TAU / 12
        out, side = X * math.cos(a) + Z * math.sin(a), Z * math.cos(a) - X * math.sin(a)
        rib = [JAR + out * r + Y * y for r, y in ((2.9, -4.4), (4.5, -2.4), (4.95, 0), (4.5, 2.4), (2.9, 4.4))]
        p.horn("Hardware", rib, [0.45, 0.36, 0.32, 0.36, 0.45], 8, 0.8, side)


def receiver(p):
    """The housing between the storm and the barrels, with a row of shells above and below it."""
    p.turned("Hardware", (-6, -2, 0), (-1.5, -2, 0), [(0, 3.1), (0.14, 3.1), (0.2, 2.6), (0.5, 2.3), (1, 2.0)], 28)
    p.slab("Hardware", frame((-3.4, -3.4, -2.0), X, Z) @ Matrix.Rotation(math.pi, 4, "Y") @ Matrix.Translation((-6.8, 0, 0)), box(0, 0, 6.8, 4.0, 0.6), 9.2, 0.3)
    shell(p, "Secondary", [(4.0, -2.4, 0), (4.9, 1, 0), (4.1, 4.6, 0)], [(1.2, 0.7), (1.7, 1.0), (1.2, 0.7)], X, 0, 1, Z)
    for s in (1, -1):
        for start, end in ((0, 0.47), (0.5, 1)):
            shell(p, "Primary", [(0, -3.2, s * 2.0), (0, 1.0, s * 2.7), (0, 5.4, s * 1.9)], [(3.6, 1.7), (4.6, 2.5), (4.2, 2.1), (3.6, 1.4)], Z * s, start, end, X, SQUARE)
        for i in range(4):
            for x in (-1.0, 1.0):
                y = -1.4 + i * 1.55
                p.turned("Accent", (x, y, s * 4.7), (x, y, s * 6.3), SHOT, 14)
        p.slab("Hardware", frame((-1.9, -2.3, s * 4.9 - 0.25), X, Y), box(0, 0, 3.8, 6.4, 0.3), 0.5, 0.1)


def spring(p, x, wide=1.08, thick=0.17):
    """Nine turns of copper wire."""
    rings = []
    for k in range(9 * 14 + 1):
        a = TAU * k / 14
        out = X * math.cos(a) + Z * math.sin(a)
        at = Vector((x, 5.4 + 4.6 * k / 126, 0)) + out * wide
        rings.append([at + (out * math.cos(TAU * q / 6) + Y * math.sin(TAU * q / 6)) * thick for q in range(6)])
    p.loft("Accent", Matrix.Identity(4), rings)


def barrel(p, x):
    """A black tube with a copper spring around it and a wide flash cone."""
    p.turned("Hardware", (x, 4, 0), (x, 13.4, 0), [(0, 1.5), (0.12, 1.5), (0.14, 0.74), (0.9, 0.62), (1, 0.62)], 20)
    p.turned("Hardware", (x, 12.4, 0), (x, 15, 0), [(0, 0.5), (0, 0.8), (0.25, 0.95), (0.9, 1.75), (1, 1.75), (1, 1.5), (0.35, 0.5), (0, 0.5)], 24)
    p.turned("Accent", (x, 14.2, 0), (x, 14.75, 0), rim(1.45, 1.9, 0.55, 0.12), 24)
    spring(p, x)
    for y in (5.2, 10.2):
        p.turned("Secondary", (x, y, 0), (x, y + 0.5, 0), [(0, 1.2), (0.2, 1.42), (0.8, 1.42), (1, 1.2)], 20)
    grooves = [(0, 0.8), (0.1, 1.1), (0.2, 0.8), (0.35, 1.1), (0.45, 0.8), (0.6, 1.1), (0.7, 0.8), (0.85, 1.1), (1, 0.8)]
    p.turned("Detail", (x, 11.0, 0), (x, 12.2, 0), grooves, 20)


def build():
    p = Part("ColossusFlak", (12, 30, 14), seed=8)
    p.bevel = 0.07
    jar(p)
    receiver(p)
    barrel(p, BARREL)
    barrel(p, -BARREL)
    p.slab("Hardware", frame((-2.4, 10.1, -0.35), X, Z) @ Matrix.Rotation(math.pi, 4, "Y") @ Matrix.Translation((-4.8, 0, 0)), box(0, 0, 4.8, 0.7, 0.15), 0.7, 0.1)
    return p
