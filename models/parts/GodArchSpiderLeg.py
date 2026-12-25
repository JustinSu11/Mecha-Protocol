"""Set Sunrise: a leg like a flying buttress. A rose window is its knee, and glass burns between its two stone arches.

Justin approved the preview on 2026-12-22 ("The 5 legs are good"). Made from scratch together with its effect."""

import math
import random

from mathutils import Matrix, Vector

from kit.fine import blend, grain, stains
from kit.kit import Part, _curve, frame
from kit.scratch import arc, lug, share, wander
from parts.ColossusQuadLeg import CloseUp, instead, low_lug

GRADE = "God"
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


def old_stone(paint):
    return lambda points, _facing, _base: blend((1, 1, 1), share("#4a4238", paint), stains(points, 0.5) * 0.75)


def mottled(points, _facing, base):
    """Hand-made glass is never even."""
    much = 0.6 * grain(points, 1.3) + 0.4 * grain(points, 4)
    return base * (0.6 + 0.85 * much)[:, None]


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
# stay as they are. Each function below draws the whole model, or with `far` the one that every mech carries: the same pieces out of
# few clean shapes, because taking corners out of the whole one tore its gold lines.

# The points of the floor of every groove, where the stone is a little darker.
GROOVES = set()
# How far from the middle of the rose the arch ends, inside its rim, and where the glass of the arch ends.
REACH, PANED = 5.6, 5.2


def ivory(point, _facing):
    return 0.66 if key(point) in GROOVES else 1.0


def glass(point, _facing):
    return tints.get(key(point), 1.0)


PAINTED = {"Primary": ivory, "Secondary": ivory, "Glow": glass}
CLOSE = {"Glow.Thigh": (mottled, 7000), "Glow.Shin": (mottled, 14000), "Glow.Foot": (mottled, 2000)}


def away(point):
    """How far a point of the drawing is from the middle of the rose."""
    return math.hypot(point[0] - KNEE.x, point[1] - KNEE.z)


def outside(points):
    """The part of a piece of glass that is outside of the rose."""
    path = []
    for a, b in zip(points, [*points[1:], points[0]]):
        near = min(away(a.lerp(b, t / 8)) for t in range(9)) < PANED
        path += [a.lerp(b, t / 16) for t in range(16)] if near else [a]
    if all(away(q) >= PANED for q in path):
        return points
    if all(away(q) < PANED for q in path):
        return []
    # It starts where the path has just come out of the rose, and goes back along its rim.
    first = next(i for i in range(len(path)) if away(path[i]) >= PANED > away(path[i - 1]))
    path = path[first:] + path[:first]
    path = path[: next(i for i in range(len(path)) if away(path[i]) < PANED)]
    ends = [math.atan2(q.y - KNEE.z, q.x - KNEE.x) for q in (path[-1], path[0])]
    turn = (ends[1] - ends[0] + math.pi) % TAU - math.pi
    steps = max(int(abs(turn) / 0.16), 1)
    corners = {tuple(q) for q in points}
    kept = [q for i, q in enumerate(path) if i in (0, len(path) - 1) or tuple(q) in corners]
    return kept + [Vector((KNEE.x + math.cos(a) * PANED, KNEE.z + math.sin(a) * PANED)) for a in (ends[0] + turn * i / steps for i in range(steps + 1))]


def glaze(p, points, dice, far, tint=None, cut=True):
    """A piece of glass like `pane`. The ones of the arch are `cut` at the rim of the rose. It rolls the dice also when nothing is
    left of one, so that every other piece keeps its color."""
    points = [Vector(q) for q in points]
    tint, bright = tint or dice.choice(GLASS), dice.uniform(0.42, 0.9)
    left = outside(points) if cut else points
    if len(left) < 3:
        return
    middle = sum(left, Vector((0, 0))) / len(left)
    if left is not points:
        # The many points on the rim must not pull the middle toward them.
        size, middle = 0, Vector((0, 0))
        for a, b in zip(left, [*left[1:], left[0]]):
            size += a.cross(b)
            middle += (a + b) * a.cross(b) / 3
        if abs(size) < 0.3:
            return
        middle /= size
    steps = ((0.4, -0.16, 0.9), (0.985, -0.14, 0.6), (0.985, 0.14, 0.6), (0.4, 0.16, 0.9))
    if not far:
        steps = ((0.05, -0.16, 1), (0.6, -0.16, 0.86), (0.985, -0.14, 0.6), (0.985, 0.14, 0.6), (0.6, 0.16, 0.86), (0.05, 0.16, 1))
    rings = []
    for size, y, light in steps:
        ring = [flat(middle + (q - middle) * size, y) for q in left]
        rings.append(ring)
        for q in ring:
            tints[key(q)] = tuple(c * gold * bright * light for c, gold in zip(tint, GOLD, strict=True))
    p.loft("Glow", frame((0, 0, 0), X, Y), rings)


def rod(p, channel, path, r, sides):
    """A bar through these points, with a corner toward each side of the leg."""
    path, rings = [Vector(q) for q in path], []
    for i, at in enumerate(path):
        side = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).cross(Y).normalized()
        rings.append([at + (Y * math.cos(TAU * k / sides) + side * math.sin(TAU * k / sides)) * r for k in range(sides)])
    p.loft(channel, Matrix.Identity(4), rings)


def inward(ends, other, t):
    """The way along a rib at this spot, and the way from it to the glass."""
    way = (curve(ends, t + 0.01) - curve(ends, t - 0.01)).normalized()
    n = Vector((-way.y, way.x))
    return way, n if n.dot(curve(other, t) - curve(ends, t)) > 0 else -n


def spots(ends, other, count, start=0):
    """Spots along a rib, as the point, the way along it and the way to the glass. It leaves out what is inside the rose."""
    free = [i / 400 for i in range(start, 401) if away(curve(ends, i / 400)) >= REACH]
    return [(curve(ends, t), *inward(ends, other, t)) for t in (free[0] + (free[-1] - free[0]) * i / count for i in range(count + 1))]


def run(p, channel, line, sections, groove=()):
    """A closed shape along a rib. `sections` has for each spot its corners as (toward the glass, y). At the rose the end follows
    the round rim, so that no corner of it stands in the opening."""
    rings = []
    for i, ((point, way, n), corners) in enumerate(zip(line, sections, strict=True)):
        ring = []
        for deep, y in corners:
            q = point + n * deep
            if i in (0, len(line) - 1) and away(point) < REACH + 0.1:
                from_middle = q - Vector((KNEE.x, KNEE.z))
                b = from_middle.dot(way)
                root = math.sqrt(max(b * b - from_middle.length_squared + REACH**2, 0))
                q = q + way * min(-b + root, -b - root, key=abs)
            ring.append(flat(q, y))
        rings.append(ring)
        GROOVES.update(key(ring[k]) for k in groove)
    p.loft(channel, Matrix.Identity(4), rings)


def pair(p, line, depths, n0, n1, y0, y1):
    """A line of gold on each side of a rib, at a distance from its middle that follows its depth."""
    for s in (1, -1):
        run(p, "Accent", line, [[(n0, s * (d + y0)), (n1, s * (d + y0)), (n1, s * (d + y1)), (n0, s * (d + y1))] for d in depths])


def stud(p, at, out, r, high, far, sides=8):
    """A cap of gold."""
    profile = [(0, r), (1, r * 0.45)] if far else [(0, r), (0.5, r), (0.65, r * 0.7), (1, r * 0.25)]
    p.turned("Accent", at, at + out * high, profile, 6 if far else sides)


def stepped_bay(p, upper, lower, fields, depths, dice, far, hip=False):
    """Two ribs of stone with glass between them, each in three steps down to the glass: a band, a groove with a gold line in it
    and a lower band. A pointed arch of gold stands in each field. At the `hip` the lower rib goes around the drum."""
    count = 8 if far else 12
    for ends, other in ((upper, lower), (lower, upper)):
        # The one that goes around the drum starts inside its shell.
        line = spots(ends, other, count, 22 if hip and ends is lower else 0)
        deep = [depths[0] + (depths[1] - depths[0]) * i / count for i in range(count + 1)]
        sections = []
        for d in deep:
            half = [(-0.35, d - 0.14), (-0.21, d), (0.2, d), (0.2, d - 0.85), (0.42, d - 0.85), (0.42, d - 0.45), (0.68, d - 0.45), (0.8, d - 0.6)]
            if far:
                half = [(-0.35, d), (0.2, d), (0.2, d - 0.85), (0.42, d - 0.85), (0.42, d - 0.45), (0.8, d - 0.45)]
            sections.append(half + [(n, -y) for n, y in reversed(half)])
        run(p, "Primary", line, sections, groove=(2, 3, 8, 9) if far else (3, 4, 11, 12))
        pair(p, line, deep, -0.3, -0.46, -0.77, -0.55)
        pair(p, line, deep, 0.25, 0.37, -0.9, -0.67)
        pair(p, line, deep, -0.11, 0.03, -0.05, 0.11)
        # On the back of the arch: a ridge of stone between two lines of gold.
        run(p, "Primary", line, [[(-0.3, -0.6), (-0.3, 0.6), (-0.58, 0.34), (-0.58, -0.34)] for _ in deep])
        # A collar over the back and a gold cap on each side, at every rib.
        for j in range(fields + 1):
            t = min(max(j / fields, 1 / 24), 23 / 24)
            at, (way, n) = curve(ends, t), inward(ends, other, t)
            if away(at) < 6.5 or (hip and ends is lower and j == 0):
                continue
            d = depths[0] + (depths[1] - depths[0]) * t
            run(p, "Primary", [(at - way * 0.36, way, n), (at + way * 0.36, way, n)], [[(-0.3, -d - 0.05), (-0.3, d + 0.05), (-0.64, d - 0.25), (-0.64, -d + 0.25)]] * 2)
            for s in (1, -1):
                stud(p, flat(at + n * 0.02, s * (d - 0.05)), Y * s, 0.4, 0.45, far)
                stud(p, flat(at - n * 0.55, s), flat(-n), 0.26, 0.32, far)
    high, low = ([curve(ends, i / 24) for i in range(25)] for ends in (upper, lower))
    for j in range(fields):
        a, b = round(24 * j / fields), round(24 * (j + 1) / fields)
        u, d = high[a : b + 1], low[a : b + 1]
        if far:
            u, d = ([side[0], side[len(side) // 2], side[-1]] for side in (u, d))
        half = depths[0] - 0.95
        if min(away(u[0]), away(d[0])) > REACH:
            p.bent("Primary", [flat(u[0]), flat(d[0])], [half * 2] * 2, 0.68, Y, 0 if far else 0.18)
        tip = u[len(u) // 2].lerp(d[len(d) // 2], 0.16)
        left, right = (tip.lerp(d[i].lerp(u[i], 0.75), 0.35) for i in (0, -1))
        arch = [d[0].lerp(u[0], 0.55), left, tip, right, d[-1].lerp(u[-1], 0.55)]
        glaze(p, [d[0], *arch, d[-1], *reversed(d[1:-1])], dice, far)
        glaze(p, [d[0].lerp(u[0], 0.6), *u[: len(u) // 2 + 1], tip, left], dice, far)
        glaze(p, [tip, *u[len(u) // 2 :], d[-1].lerp(u[-1], 0.6), right], dice, far)
        path = [q for q in _curve([flat(q) for q in arch], 2 if far else 6) if math.hypot(q.x - KNEE.x, q.z - KNEE.z) > PANED]
        if len(path) > 1:
            rod(p, "Accent", path, 0.2, 4 if far else 7)
        if away(tip) > 6:
            rod(p, "Accent", [flat(tip), flat(d[len(d) // 2])], 0.13, 4 if far else 6)


def hoop(p, channel, corners, sides, groove=()):
    """A whole ring around the middle of the rose. `corners` has its cut as (from the middle, y)."""
    rings = []
    for i in range(sides):
        a = TAU * i / sides
        rings.append([(KNEE.x + math.cos(a) * r, y, KNEE.z + math.sin(a) * r) for r, y in corners])
        GROOVES.update(key(Vector(rings[-1][k])) for k in groove)
    p.loft(channel, Matrix.Identity(4), rings, caps=False)


def deep_rose(p, dice, far):
    """The window: a deep rim that goes down to the glass in steps, eight petals of glass between ribs that are thin and flat so that
    they hide none of it from the side, and the sun in the middle."""
    sides = 24 if far else 48
    half = [(6.0, 2.82), (5.82, 3.0), (5.6, 3.0), (5.45, 2.8), (5.45, 2.2), (5.2, 2.2), (5.2, 1.7), (4.9, 1.7)]
    if far:
        half = [(6.0, 2.95), (5.45, 2.95), (5.45, 2.2), (5.2, 2.2), (5.2, 1.7), (4.9, 1.7)]
    last = 2 * len(half) - 1
    low = (2, 3) if far else (4, 5)
    hoop(p, "Primary", half + [(r, -y) for r, y in reversed(half)], sides, groove=(*low, *(last - k for k in low)))
    hoop(p, "Accent", [(4.95, 1.2), (4.72, 1.2), (4.65, 1.13), (4.65, -1.13), (4.72, -1.2), (4.95, -1.2)] if not far else [(4.95, 1.2), (4.65, 1.2), (4.65, -1.2), (4.95, -1.2)], sides)
    hub = [(1.35, 1.2), (1.35, -1.2), (1.5, -1.38), (1.66, -1.38), (1.8, -1.2), (1.8, 1.2), (1.66, 1.38), (1.5, 1.38)]
    hoop(p, "Accent", [(1.35, 1.38), (1.35, -1.38), (1.8, -1.3), (1.8, 1.3)] if far else hub, 16 if far else 32)
    for s in (1, -1):
        # A gold line on the step, and two around the outside of the rim.
        hoop(p, "Accent", [(5.27, s * 2.1), (5.4, s * 2.1), (5.4, s * 2.36), (5.27, s * 2.36)], sides)
        hoop(p, "Accent", [(5.9, s * 1.45), (6.09, s * 1.45), (6.09, s * 1.68), (5.9, s * 1.68)], sides)

    def polar(r, a):
        return KNEE.x + math.cos(a) * r, KNEE.z + math.sin(a) * r

    half = TAU / 16
    for i in range(8):
        a = TAU * i / 8
        side = flat((-math.sin(a), math.cos(a)))
        rings = []
        for r, wide, deep in ((1.7, 0.28, 0.6), (5.0, 0.46, 1.05)) if far else ((1.7, 0.28, 0.6), (3.4, 0.35, 0.72), (5.0, 0.46, 1.05)):
            cut = [(-1, -0.4), (-0.4, -1), (0.4, -1), (1, -0.4), (1, 0.4), (0.4, 1), (-0.4, 1), (-1, 0.4)]
            rings.append([flat(polar(r, a)) + side * (x * wide) + Y * (y * deep) for x, y in ([(-1, -0.5), (0, -1), (1, -0.5), (1, 0.5), (0, 1), (-1, 0.5)] if far else cut)])
        p.loft("Primary", Matrix.Identity(4), rings)
        petal = [(1.85, 0.3), (3.2, half * 0.8), (3.9, half * 0.72), (4.55, half * 0.35)]
        outline = [polar(r, a + half - turn) for r, turn in petal] + [polar(4.7, a + half)]
        glaze(p, outline + [polar(r, a + half + turn) for r, turn in reversed(petal)], dice, far, cut=False)
        for s in (1, -1):
            at = flat(polar(5.72, a), s * 2.9)
            profile = [(0, 0.42), (0.5, 0.42), (1, 0.12)] if far else [(0, 0.42), (0.4, 0.44), (0.7, 0.26), (1, 0.06)]
            p.turned("Accent", at, at + Y * s * 0.55, profile, 6 if far else 14)
            stud(p, flat(polar(5.72, a + half), s * 2.9), Y * s, 0.2, 0.3, far)
            stud(p, flat(polar(5.95, a), s * 0.55), flat((math.cos(a), math.sin(a))), 0.24, 0.39, far)
        # A stone tie over the rim.
        at = flat(polar(5.92, a + half))
        p.turned("Primary", at - Y * 2.88, at + Y * 2.88, [(0, 0.3), (1, 0.3)] if far else [(0, 0.22), (0.03, 0.34), (0.97, 0.34), (1, 0.22)], 6)
    if far:
        p.turned("Glow", KNEE - Y * 1.2, KNEE + Y * 1.2, [(0, 0.5), (0.2, 1.05), (0.5, 1.32), (0.8, 1.05), (1, 0.5)], 14)
    else:
        p.ball("Glow", KNEE, 1.39, 24)


def spire(p, at, high, way, far):
    """The same as `pinnacle`, or that one with thin leaves for the far model."""
    if not far:
        pinnacle(p, at, high, way)
        return
    way = flat(way).normalized()
    p.turned("Primary", at, at + way * high, [(0, 0.95), (0.16, 0.95), (0.2, 1.15), (0.28, 1.15), (0.32, 0.72), (1, 0.1)], 8)
    p.turned("Accent", at + way * (high - 0.15), at + way * (high + 0.65), [(0, 0.1), (0.35, 0.3), (1, 0.02)], 6)
    for out in (Y, -Y, way.cross(Y), Y.cross(way)):
        for t in (0.42, 0.62):
            thin = 0.6 * (t - 0.32)
            low, tip = at + way * high * t + out * (0.5 - thin), at + way * high * (t + 0.13) + out * (0.92 - thin)
            side = way.cross(out) * 0.17
            p.loft("Secondary", Matrix.Identity(4), [[low - side, low + side, low + way * 0.3], [tip - side * 0.2, tip + side * 0.2, tip + way * 0.05]])


def joint(p, a, b, r, far):
    (low_lug if far else lug)(p, a, b, r)


def deep_thigh(p, dice, far):
    p.turned("Hardware", (-15, 0, 0), (-11.6, 0, 0), [(0, 4.6), (0.25, 4.6), (0.35, 3.7), (1, 3.1)], 22 if far else 28)
    joint(p, (-10.6, -3.6, 0.5), (-10.6, 3.6, 0.5), 2.5, far)
    upper = ((-11, 2.4), (-6.2, 13.0), (-2.6, 15.4))
    stepped_bay(p, upper, ((-10.4, -2.2), (-5.4, 5.0), (-1.4, 9.8)), 3, (2.4, 2.4), dice, far, hip=True)
    # The drum of the hip is thicker than the rib. A shell of stone with two lines of gold goes around it.
    hip = frame((-10.6, 0, 0.5), X, Z)
    start, end, steps = -1.72, 0.36, 7 if far else 14
    arc(p, "Primary", 2.1, 2.84, start, end, -2.46, 2.46, 0.02 if far else 0.12, steps, hip)
    for s in (1, -1):
        arc(p, "Accent", 2.74, 2.96, start + 0.03, end - 0.03, s * 1.76 - 0.12, s * 1.76 + 0.12, 0.01 if far else 0.05, steps, hip)
        for a in (-1.5, -0.68, 0.14):
            out = Vector((math.cos(a), 0, math.sin(a)))
            stud(p, hip.translation + out * 2.78 + Y * s * 0.85, out, 0.26, 0.34, far)
    spire(p, flat(curve(upper, 0.3)), 3.2, (-0.75, 1), far)
    spire(p, flat(curve(upper, 0.68)), 3.0, (-0.5, 1), far)


def deep_shin(p, dice, far):
    upper = ((5.4, 15.6), (13.4, 11.0), (13.6, -5.4))
    stepped_bay(p, upper, ((3.2, 9.2), (8.4, 5.6), (9.0, -6.6)), 5, (2.4, 2.25), dice, far)
    deep_rose(p, dice, far)
    for t, high, way in ((0.22, 3.2, (0.75, 0.9)), (0.42, 2.1, (1, 1.1)), (0.6, 1.4, (0.9, 0.9)), (0.78, 1.25, (1, 0.4))):
        spire(p, flat(curve(upper, t)), high, way, far)
    for s in (1, -1):
        rail = [(3.0, s * 2.0, 8.4), (8.0, s * 1.95, 4.4), (8.9, s * 1.85, -6.0)]
        if far:
            rod(p, "Accent", _curve([Vector(q) for q in rail], 4), 0.22, 6)
        else:
            p.horn("Accent", rail, [0.2, 0.24, 0.18], 8)
    joint(p, ANKLE - Y * 2.7, ANKLE + Y * 2.7, 1.5, far)


def ridged_foot(p, dice, far):
    """One tall window that runs out into the point, with a ridge down the middle of its stone."""
    for s in (1, -1):
        line = [ANKLE + Vector((s * 1.5, 0, -0.6)), Vector((12.55 + s * 1.36, 0, -11.5)), Vector((13.7 + s * 0.55, 0, -16.8)), TIP]
        path = _curve(line, 2 if far else 5)
        radii = [0.62, 0.58, 0.4, 0.05]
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
            rings.append([point + side * (n * r) + Y * (y * d) for n, y in corners])
            GROOVES.update(key(rings[-1][k]) for k in (2, 4, 9, 11))
        p.loft("Primary", Matrix.Identity(4), rings)
    glaze(p, [(10.4, -8.4), (12.6, -8.2), (13.4, -11.4), (13.9, -15.2), (13.7, -17.6), (12.6, -14.8), (11.5, -11.4)], dice, far, GLASS[2])


def drawn(p, far):
    GROOVES.clear()
    tints.clear()
    dice = random.Random(7)
    for name, make in (("Thigh", deep_thigh), ("Shin", deep_shin), ("Foot", ridged_foot)):
        with p.piece(name):
            make(p, dice, far)
    return p


def build():
    p = CloseUp("GodArchSpiderLeg", (30, 12, 40), seed=11)
    p.painted, p.close = PAINTED, CLOSE
    # A soft edge would move the points of the grooves, and was too narrow to see.
    p.bevel = 0
    return drawn(p, False)


def light(objects):
    """What every mech carries."""
    p = Part("GodArchSpiderLeg", (30, 12, 40), seed=11)
    # The faces are big, so also the big ones that nobody sees have to go, and it has to look harder for them.
    p.rays, p.keeps = 3000, 4.0
    return instead(objects, drawn(p, True), PAINTED)
