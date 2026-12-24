"""Set Sunrise: a leg like a flying buttress. A rose window is its knee, and glass burns between its two stone arches.

Justin approved the preview on 2026-12-22 ("The 5 legs are good"). Made from scratch together with its effect."""

import math
import random

from mathutils import Matrix, Vector

from kit.fine import blend, grain, stains
from kit.kit import Part, _curve, frame
from kit.scratch import arc, lug, share, wander

GRADE = "God"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 8800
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


# What the repair added: clean ivory, an arch in three steps that is deep from the side, and a ridge on the foot. The functions above
# stay as they are.

# The points of the floor of every groove, where the stone is a little darker.
GROOVES = set()


def ivory(point, _facing):
    return 0.66 if key(point) in GROOVES else 1.0


def unstained(points, _facing, base):
    """Close up the stone is as clean as far away."""
    return base


def marked(p, names, mark, make):
    """Marks what `make` adds to these meshes, as `keep` or `ornament` for the far model."""
    before = {c: len(p.mesh[c].faces) for c in names}
    make()
    for c in names:
        bm = p.mesh[c]
        layer = bm.faces.layers.int.get(mark) or bm.faces.layers.int.new(mark)
        bm.faces.ensure_lookup_table()
        for face in bm.faces[before[c] :]:
            face[layer] = 1


def along_rib(p, channel, line, inward, sections, groove=()):
    """A closed shape that runs along a rib. `sections` gives for each spot its corners as (toward the glass, y)."""
    rings = []
    for i, (point, way, corners) in enumerate(zip(line, inward, sections)):
        ring = [(point[0] + way[0] * n, y, point[1] + way[1] * n) for n, y in corners]
        rings.append(ring)
        GROOVES.update(key(Vector(ring[k])) for k in groove)
    p.loft(channel, Matrix.Identity(4), rings)


def strip(p, channel, line, inward, depths, n0, n1, y0, y1, both=True):
    """A thin band along a rib, at a distance from its middle that follows its depth."""
    for s in (1, -1) if both else (1,):
        along_rib(p, channel, line, inward, [[(n0, s * (d + y0)), (n1, s * (d + y0)), (n1, s * (d + y1)), (n0, s * (d + y1))] for d in depths])


def stepped_bay(p, upper, lower, fields, depths, dice):
    """Two ribs of stone with glass between them, each in three steps down to the glass: a band, a groove with a gold line in it
    and a lower band. A pointed arch of gold stands in each field."""
    high, low = ([curve(ends, i / 24) for i in range(25)] for ends in (upper, lower))
    for line, other, outer in ((high, low, True), (low, high, False)):
        spots, inward = line[::2], []
        for i in range(0, 25, 2):
            way = (line[min(i + 1, 24)] - line[max(i - 1, 0)]).normalized()
            n = Vector((-way.y, way.x))
            inward.append(n if n.dot(other[i] - line[i]) > 0 else -n)
        deep = [depths[0] + (depths[1] - depths[0]) * i / 12 for i in range(13)]
        sections = []
        for d in deep:
            half = [(-0.35, d - 0.14), (-0.21, d), (0.2, d), (0.2, d - 0.85), (0.42, d - 0.85), (0.42, d - 0.45), (0.68, d - 0.45), (0.8, d - 0.6)]
            sections.append(half + [(n, -y) for n, y in reversed(half)])

        def rib():
            along_rib(p, "Primary", spots, inward, sections, groove=(3, 4, 11, 12))

        def lines():
            for s in (1, -1):
                along_rib(p, "Accent", spots, inward, [[(-0.3, s * (d - 0.75)), (-0.3, s * (d - 0.55)), (-0.46, s * (d - 0.55)), (-0.46, s * (d - 0.75))] for d in deep])

        def inlay():
            strip(p, "Accent", spots, inward, deep, 0.25, 0.37, -0.9, -0.67)
            strip(p, "Accent", spots, inward, deep, -0.11, 0.03, -0.05, 0.11)
            # On the back of the arch: a ridge of stone between two lines of gold.
            along_rib(p, "Primary", spots, inward, [[(-0.3, -0.6), (-0.3, 0.6), (-0.58, 0.34), (-0.58, -0.34)] for _ in deep])

        lines()
        marked(p, ("Primary",), "keep", rib)
        marked(p, ("Primary", "Accent"), "keep", inlay)
        # A collar over the back and a gold cap on each side, at every rib.
        for j in range(fields + 1):
            i = min(max(round(24 * j / fields), 1), 23)
            way = (line[i + 1] - line[i - 1]).normalized()
            n = Vector((-way.y, way.x))
            n = n if n.dot(other[i] - line[i]) > 0 else -n
            d = depths[0] + (depths[1] - depths[0]) * i / 24
            a, b = line[i] - way * 0.36, line[i] + way * 0.36

            def collar():
                along_rib(p, "Primary", [a, b], [n, n], [[(-0.3, -d - 0.05), (-0.3, d + 0.05), (-0.64, d - 0.25), (-0.64, -d + 0.25)]] * 2)

            def caps():
                for s in (1, -1):
                    at = flat(line[i] + n * 0.02, s * (d - 0.05))
                    p.turned("Accent", at, at + Y * s * 0.45, [(0, 0.4), (0.45, 0.4), (0.6, 0.28), (1, 0.1)], 8)
                    top = flat(line[i] - n * 0.55)
                    p.turned("Accent", top + Y * s * 1.0, top + Y * s * 1.0 + flat(-n) * 0.32, [(0, 0.26), (0.6, 0.26), (1, 0.12)], 8)

            marked(p, ("Primary",), "keep", collar)
            marked(p, ("Accent",), "ornament", caps)
    for j in range(fields):
        a, b = round(24 * j / fields), round(24 * (j + 1) / fields)
        u, d = high[a : b + 1], low[a : b + 1]
        half = depths[0] - 0.95
        p.bent("Primary", [flat(u[0]), flat(u[0].lerp(d[0], 0.5)), flat(d[0])], [half * 2] * 3, 0.68, Y, 0.18)
        tip = u[len(u) // 2].lerp(d[len(d) // 2], 0.16)
        left, right = (tip.lerp(d[i].lerp(u[i], 0.75), 0.35) for i in (0, -1))
        arch = [d[0].lerp(u[0], 0.55), left, tip, right, d[-1].lerp(u[-1], 0.55)]
        pane(p, [d[0], *arch, d[-1], *reversed(d[1:-1])], dice)
        pane(p, [d[0].lerp(u[0], 0.6), *u[: len(u) // 2 + 1], tip, left], dice)
        pane(p, [tip, *u[len(u) // 2 :], d[-1].lerp(u[-1], 0.6), right], dice)
        p.horn("Accent", [flat(q) for q in arch], [0.2] * 5, 7)
        p.horn("Accent", [flat(tip), flat(d[len(d) // 2])], [0.13, 0.13], 6)


def deep_rose(p, dice):
    """The window: rims in steps, eight petals of glass between deep thin ribs, and the sun in the middle."""
    place = frame(KNEE, X, Z)

    def rims():
        arc(p, "Primary", 5.45, 6.0, 0, TAU, -3.0, 3.0, 0.18, 40, place)
        before = len(p.mesh["Primary"].verts)
        arc(p, "Primary", 5.2, 5.45, 0, TAU, -2.2, 2.2, 0.04, 32, place)
        p.mesh["Primary"].verts.ensure_lookup_table()
        GROOVES.update(key(v.co) for v in p.mesh["Primary"].verts[before:])
        arc(p, "Primary", 4.9, 5.2, 0, TAU, -2.6, 2.6, 0.1, 32, place)
        arc(p, "Accent", 4.65, 4.9, 0, TAU, -1.9, 1.9, 0.08, 32, place)
        arc(p, "Accent", 1.35, 1.8, 0, TAU, -1.8, 1.8, 0.18, 24, place)

    def lines():
        # A gold line in each groove, and two around the outside of the rim.
        for s in (1, -1):
            arc(p, "Accent", 5.27, 5.39, 0, TAU, *sorted((s * 2.15, s * 2.34)), 0.03, 32, place)
            arc(p, "Accent", 5.95, 6.08, 0, TAU, *sorted((s * 1.45, s * 1.68)), 0.03, 32, place)

    marked(p, ("Primary", "Accent"), "keep", rims)
    lines()

    def polar(r, a):
        return KNEE.x + math.cos(a) * r, KNEE.z + math.sin(a) * r

    half = TAU / 16
    for i in range(8):
        a = TAU * i / 8
        p.horn("Primary", [flat(polar(r, a)) for r in (1.7, 3.4, 5.0)], [1.1, 1.2, 1.55], 8, 0.32, Y)
        petal = [(1.85, 0.3), (3.2, half * 0.8), (3.9, half * 0.72), (4.55, half * 0.35)]
        outline = [polar(r, a + half - turn) for r, turn in petal] + [polar(4.7, a + half)]
        pane(p, outline + [polar(r, a + half + turn) for r, turn in reversed(petal)], dice)
        for s in (1, -1):
            at = flat(polar(5.7, a), s * 2.95)
            p.turned("Accent", at, at + Y * s * 0.55, [(0, 0.42), (0.4, 0.44), (0.7, 0.26), (1, 0.06)], 14)
            at = flat(polar(5.72, a + half), s * 2.95)
            p.turned("Accent", at, at + Y * s * 0.25, [(0, 0.2), (0.6, 0.2), (1, 0.1)], 8)
        # A stone tie over the rim.
        at = flat(polar(5.92, a + half))
        p.turned("Primary", at - Y * 2.9, at + Y * 2.9, [(0, 0.22), (0.03, 0.34), (0.97, 0.34), (1, 0.22)], 6)
        for s in (-0.55, 0.55):
            at = flat(polar(5.95, a), s)
            p.turned("Accent", at, flat(polar(6.34, a), s), [(0, 0.24), (0.6, 0.24), (1, 0.1)], 8)
    p.ball("Glow", KNEE, 1.3, 24)


def deep_thigh(p, dice):
    p.turned("Hardware", (-15, 0, 0), (-11.6, 0, 0), [(0, 4.6), (0.25, 4.6), (0.35, 3.7), (1, 3.1)], 28)
    lug(p, (-10.6, -3.6, 0.5), (-10.6, 3.6, 0.5), 2.5)
    upper = ((-11, 2.4), (-6.2, 13.0), (-2.6, 15.4))
    stepped_bay(p, upper, ((-10.4, -2.2), (-5.4, 5.0), (-1.4, 9.8)), 3, (2.4, 2.4), dice)
    pinnacle(p, flat(curve(upper, 0.3)), 3.2, (-0.75, 1))
    pinnacle(p, flat(curve(upper, 0.68)), 3.0, (-0.5, 1))


def deep_shin(p, dice):
    upper = ((5.4, 15.6), (13.4, 11.0), (13.6, -5.4))
    stepped_bay(p, upper, ((3.2, 9.2), (8.4, 5.6), (9.0, -6.6)), 5, (2.4, 2.25), dice)
    deep_rose(p, dice)
    for t, high, way in ((0.22, 3.2, (0.75, 0.9)), (0.42, 2.1, (1, 1.1)), (0.6, 1.4, (0.9, 0.9)), (0.78, 1.25, (1, 0.4))):
        pinnacle(p, flat(curve(upper, t)), high, way)
    for s in (1, -1):
        p.horn("Accent", [(3.0, s * 2.0, 8.4), (8.0, s * 1.95, 4.4), (8.9, s * 1.85, -6.0)], [0.2, 0.24, 0.18], 8)
    lug(p, ANKLE - Y * 2.7, ANKLE + Y * 2.7, 1.5)


def ridged_foot(p, dice):
    """One tall window that runs out into the point, with a ridge down the middle of its stone."""
    for s in (1, -1):
        line = [ANKLE + Vector((s * 1.5, 0, -0.6)), Vector((12.55 + s * 1.36, 0, -11.5)), Vector((13.7 + s * 0.55, 0, -16.8)), TIP]
        path = _curve(line, 5)
        radii = [0.62, 0.58, 0.4, 0.05]

        def blade():
            rings = []
            for i, point in enumerate(path):
                way = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
                side = way.cross(Y).normalized()
                at = i / (len(path) - 1) * 3
                low = min(int(at), 2)
                r = radii[low] + (radii[low + 1] - radii[low]) * (at - low)
                d = r * 1.9
                half = [(-1.7, 0.3), (-1.45, 0.6), (-0.3, 0.72), (0, 1.0), (0.3, 0.72), (1.45, 0.6), (1.7, 0.3)]
                corners = half + [(n, -y) for n, y in reversed(half)]
                rings.append([tuple(point + side * (n * r) + Y * (y * d)) for n, y in corners])
                GROOVES.update(key(Vector(rings[-1][k])) for k in (2, 4, 9, 11))
            p.loft("Primary", Matrix.Identity(4), rings)

        marked(p, ("Primary",), "keep", blade)
    pane(p, [(10.4, -8.4), (12.6, -8.2), (13.4, -11.4), (13.9, -15.2), (13.7, -17.6), (12.6, -14.8), (11.5, -11.4)], dice, GLASS[2])


SHADES = {"Primary": ivory, "Secondary": ivory, "Glow": lambda point, _facing: tints.get(key(point), 1.0)}
FINE = {
    "Primary": (unstained, 19500),
    "Secondary": (unstained, 4000),
    "Glow.Thigh": (mottled, 7000),
    "Glow.Shin": (mottled, 14000),
    "Glow.Foot": (mottled, 2000),
}


def build():
    p = Part("GodArchSpiderLeg", (30, 12, 40), seed=11)
    # A soft edge would move the points of the grooves, and was too narrow to see.
    p.bevel = 0
    GROOVES.clear()
    p.raw = ("Accent.Thigh", "Accent.Shin", "Secondary.Thigh", "Secondary.Shin")
    dice = random.Random(7)
    tints.clear()
    for name, make in (("Thigh", deep_thigh), ("Shin", deep_shin), ("Foot", ridged_foot)):
        with p.piece(name):
            make(p, dice)
    return p
