"""Set Red Banner: a revolver launcher. Six fat grenades in a cylinder, and a short iron barrel that opens like a bowl.

Justin approved the preview on 2026-12-22. Made from scratch together with its effect, not from the older launchers. The four
banners on its poles come from the effect in the game, because they wave behind the block."""

import math
import random
from contextlib import contextmanager

from mathutils import Matrix, Vector

from kit.kit import Part, _curve
from kit.scratch import across, hoop, rim, tube, wander
from kit.shell import KEEL, shell

GRADE = "Warlord"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 10500
# Red lacquer, rope, brass and cast iron.
COLORS = ("#7a1a1c", "#c9b99a", "#b08a45", "#1c1d20", "#2a2422")
GLOW = "#ff3b4e"

TAU = math.tau
Y = Vector((0, 1, 0))


def soot(point, _facing):
    return 0.7 + 0.3 * min(1, max(0, (wander(point, 0.4) - 0.25) / 0.45))


def embers(point, _facing):
    """The bore is dark, and embers creep out of its edge."""
    r = math.hypot(point.x, point.z)
    edge = min(1, max(0, (r - 1.2) / 1.25))
    return 0.03 + 0.85 * edge * min(1, max(0, (wander(point, 1.6) - 0.32) / 0.4))


SHADES = {"Primary": soot, "Glow": embers}


# The keel of a shell with a line cut along its ridge.
ENGRAVED = [(-1, -0.35), (-0.96, 0.0), (-0.19, 0.94), (0.0, 0.6), (0.19, 0.94), (0.96, 0.0), (1, -0.35), (0.7, -0.5), (-0.7, -0.5)]


def skin(points, sizes, out, side):
    """The face of a `shell`: a function that gives the point at a share of the length and a share of the half width, and the way
    out of the face there."""
    path = _curve([Vector(q) for q in points], 6)

    def on(t):
        x = min(max(t, 0), 1) * (len(path) - 1)
        i = min(int(x), len(path) - 2)
        return path[i].lerp(path[i + 1], x - i)

    def face(t, u, lift=0.0):
        x = min(max(t, 0), 1) * (len(sizes) - 1)
        i = min(int(x), len(sizes) - 2)
        f = (x - i) ** 2 * (3 - 2 * (x - i))
        a, b = (lo + (hi - lo) * f for lo, hi in zip(sizes[i], sizes[i + 1]))
        ahead = (on(t + 0.02) - on(t - 0.02)).normalized()
        ridge = ahead.cross(side).normalized()
        ridge = ridge if ridge.dot(out) > 0 else -ridge
        v = 0.98 * min(1, (0.96 - abs(u)) / 0.84)
        normal = (side * (math.copysign(0.98 * b, u)) + ridge * (0.84 * a)).normalized()
        return on(t) + side * (u * a) + ridge * (v * b) + normal * lift, normal

    return face


def pipe(p, channel, points, r, sides=4):
    """A thin rod straight from point to point, much cheaper than `horn`."""
    points = [Vector(q) for q in points]
    rings, last = [], None
    for i, c in enumerate(points):
        ahead = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        u = last or ahead.orthogonal()
        u = (u - ahead * u.dot(ahead)).normalized()
        last = u
        v = ahead.cross(u)
        rings.append([tuple(c + (u * math.cos(TAU * k / sides) + v * math.sin(TAU * k / sides)) * r) for k in range(sides)])
    p.loft(channel, Matrix.Identity(4), rings)


def rivet(p, face, t, u, r=0.2):
    at, out = face(t, u)
    p.turned("Accent", at - out * 0.15, at + out * r, [(0, r), (1, r * 0.4)], 5)


def edged(p, face, start, end, r=0.15, closed=True, parts=5):
    """A thin gold edge all around a piece of a shell."""
    steps = [start + (end - start) * i / parts for i in range(parts + 1)]
    for u in (-0.95, 0.95):
        pipe(p, "Accent", [face(t, u, 0.05)[0] for t in steps], r)
    for t in (start, end) if closed else ():
        pipe(p, "Accent", [face(t, u, 0.05)[0] for u in (-0.95, -0.19, 0.19, 0.95)], r)


def chased(p, face):
    """The work on a long shell: its gold edge, the dark line cut along it, rivets and a raised panel at the front."""
    edged(p, face, 0.025, 0.975)
    pipe(p, "Hardware", [face(0.04 + 0.92 * i / 10, 0.0)[0] - face(0.04 + 0.92 * i / 10, 0.0)[1] * 0.22 for i in range(11)], 0.13)
    for u in (-0.68, 0.68):
        for t in (0.1, 0.38, 0.54, 0.93):
            rivet(p, face, t, u)
    for s in (1, -1):
        # Its sides slope so gently that no soft edge is needed, and nothing is under it.
        bm = p.mesh["Primary"]
        low = [bm.verts.new(face(t, s * u, -0.06)[0]) for t, u in ((0.69, 0.22), (0.69, 0.86), (0.895, 0.86), (0.895, 0.22))]
        top = [bm.verts.new(face(t, s * u, 0.22)[0]) for t, u in ((0.71, 0.29), (0.71, 0.77), (0.875, 0.77), (0.875, 0.29))]
        for i in range(4):
            bm.faces.new((low[i], low[(i + 1) % 4], top[(i + 1) % 4], top[i]))
        bm.faces.new(top)
        for u in (0.29, 0.77):
            pipe(p, "Accent", [face(0.71 + 0.165 * i / 2, s * u, 0.22)[0] for i in range(3)], 0.1)
        for t in (0.745, 0.84):
            at, out = face(t, s * 0.53, 0.24)
            p.turned("Accent", at - out * 0.1, at + out * 0.17, [(0, 0.19), (1, 0.06)], 6)


@contextmanager
def kept(p):
    """What is built inside the `with` block stays exactly as it is on the model that every mech carries: its faces are marked
    `keep`, so that taking triangles away can't dent a ring or drop a bolt."""
    before = {c: len(bm.faces) for c, bm in p.mesh.items()}
    yield
    for c, bm in p.mesh.items():
        mark = bm.faces.layers.int.get("keep")
        bm.faces.ensure_lookup_table()
        for f in bm.faces[before.get(c, 0) :]:
            f[mark] = 1


def mount(p):
    """The flange on the left that the gun hangs from: a stepped rim, flat to the mech, with eight bolts sunk into it."""
    steps = [(0.13, 0.02), (0.13, 1.45), (0.07, 1.5), (0.07, 2.65), (0.0, 2.75), (0.0, 3.4), (0.14, 3.4), (0.2, 2.8), (0.6, 2.4), (1, 2.2)]
    p.turned("Hardware", (-7, -5, 0), (-2, -5, 0), steps, 24)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        at = Vector((-6.65, -5 + math.cos(a) * 2.08, math.sin(a) * 2.08))
        p.turned("Accent", at, at - Vector((0.32, 0, 0)), [(0, 0.46), (0.55, 0.46), (0.6, 0.32), (1, 0.26)], 6)
    p.turned("Accent", (-6.3, -5, 0), (-6.96, -5, 0), [(0, 0.8), (0.5, 0.75), (0.6, 0.5), (1, 0.3)], 8)


def barrel(p):
    """Cast iron, thick at the chamber, with hoops on it, a brass mouth, and red lacquer that leaves the iron open in between."""
    with kept(p):
        mount(p)
    # The big rings have the same sides as each other, so that none of them cuts into the next.
    outside = [(-2.8, 2.0), (-2.8, 4.7), (-2.3, 5.1), (-0.7, 5.1), (-0.3, 4.6), (1.0, 4.2), (6.5, 3.7), (8.0, 3.85), (9.6, 4.7), (11.2, 5.5)]
    with kept(p):
        tube(p, "Hardware", [*outside, (12.4, 5.75), (12.4, 4.6), (10.6, 3.6), (8.8, 2.5), (7.4, 2.05)], 32)
        for y, r in ((0.6, 4.75), (3.2, 4.5), (5.8, 4.3)):
            tube(p, "Hardware", [(y, 3.5), (y, r - 0.2), (y + 0.2, r), (y + 0.8, r), (y + 1.0, r - 0.2), (y + 1.0, 3.5)], 24)
            for i in range(12):
                out, _ = across(TAU * i / 12 + math.pi / 12)
                p.turned("Accent", out * (r - 0.1) + Y * (y + 0.5), out * (r + 0.3) + Y * (y + 0.5), [(0, 0.4), (0.55, 0.34), (1, 0.12)], 6)
        tube(p, "Accent", [(12.0, 4.5), (12.0, 5.75), (12.3, 6.1), (13.3, 6.1), (13.8, 5.75), (13.8, 4.95), (13.2, 4.6), (12.4, 4.45)], 32)
        for y, r in ((9.0, 2.75), (10.7, 3.8)):
            tube(p, "Accent", [(y, r), (y, r - 0.22), (y + 0.3, r - 0.05), (y + 0.3, r + 0.3)], 32)
        bore = [(7.7, 2.3), *((8.15 - 0.1 * (2.3 - r), r) for r in (2.3, 1.8, 1.3, 0.6, 0.02))]
        rings = [[(math.cos(TAU * i / 32) * r, y, math.sin(TAU * i / 32) * r) for i in range(32)] for y, r in bore]
        p.loft("Glow", Matrix.Identity(4), rings)
    hoop(p, "Accent", -0.95, -0.4, 4.3, 5.35, 0.14)
    for i in range(4):
        out, side = across(TAU * i / 4 + math.pi / 4)
        line = [out * r + Y * y for r, y in ((5.1, -1.6), (4.7, 2.5), (4.7, 7.0), (5.7, 11.4))]
        sizes = [(1.7, 0.75), (1.9, 0.8), (1.7, 0.75), (2.0, 0.6)]
        shell(p, "Primary", line, sizes, out, 0, 1, side, ENGRAVED)
        chased(p, skin(line, sizes, out, side))
        for y, r in ((1.7, 4.73), (7.0, 4.63)):
            strap = [out * r + Y * (y + k * 0.25) for k in range(3)]
            shell(p, "Accent", strap, [(1.98, 0.92), (1.98, 0.92)], out, 0, 1, side, KEEL)
    # The rope the crew lifted it with.
    with kept(p):
        for k in range(4):
            y = 4.0 + 0.42 * k
            tube(p, "Secondary", [(y, 4.05), (y + 0.06, 4.45), (y + 0.34, 4.45), (y + 0.4, 4.05)], 24)


def cylinder(p):
    """Six grenades between two iron discs, open to the sides, so that everybody sees what is loaded."""
    for y in (-7.7, -3.5):
        p.turned("Hardware", (0, y, 0), (0, y + 0.6, 0), [(0, 4.9), (0.3, 5.4), (0.7, 5.4), (1, 4.9)], 36)
    p.turned("Hardware", (0, -7.4, 0), (0, -3.0, 0), [(0, 1.9), (1, 1.9)], 24)
    for i in range(6):
        at = across(TAU * i / 6 + math.pi / 6)[0] * 3.75 - Y * 5.4
        p.turned("Accent", at - Y * 1.8, at + Y * 0.3, [(0, 1.6), (0.08, 1.75), (0.9, 1.75), (1, 1.6)], 24)
        p.turned("Primary", at + Y * 0.3, at + Y * 2.2, [(0, 1.6), (0.4, 1.55), (0.8, 1.1), (1, 0.5)], 24)
        p.turned("Secondary", at - Y * 0.7, at - Y * 0.3, rim(1.65, 1.85, 0.4, 0.08), 24)


def door(p):
    """The breech block, which opens: a round door with a ring of twelve bolts, a hinge, a locking lever and a cap."""
    with kept(p):
        p.turned("Hardware", (0, -12.9, 0), (0, -13.4, 0), [(0, 2.45), (0.6, 2.45), (1, 2.25)], 24)
        p.loop("Accent", [(math.cos(TAU * i / 24) * 2.3, -13.38, math.sin(TAU * i / 24) * 2.3) for i in range(24)], 0.16, 4)
        for i in range(12):
            a = TAU * (i + 0.5) / 12
            at = Vector((math.cos(a) * 1.78, -13.3, math.sin(a) * 1.78))
            p.turned("Accent", at, at - Y * 0.38, [(0, 0.3), (0.6, 0.3), (1, 0.16)], 6)
    p.turned("Hardware", (0, -13.3, 0), (0, -13.72, 0), [(0, 1.05), (0.4, 1.0), (0.75, 0.75), (1, 0.3)], 20)
    p.turned("Accent", (0, -13.6, 0), (0, -13.86, 0), [(0, 0.45), (1, 0.3)], 6)
    # The hinge: three knuckles on a pin at one side, with two straps that reach onto the door.
    pin = Vector((2.75, -13.15, 0))
    for z0, z1 in ((-1.25, -0.5), (-0.4, 0.4), (0.5, 1.25)):
        p.turned("Accent", pin + Vector((0, 0, z0)), pin + Vector((0, 0, z1)), [(0, 0.3), (0.12, 0.42), (0.88, 0.42), (1, 0.3)], 6)
    for z in (-0.85, 0.85):
        pipe(p, "Accent", [pin + Vector((0, -0.1, z)), (1.75, -13.55, z * 0.85), (0.95, -13.5, z * 0.7)], 0.2)
    # The locking lever, from the cap across the ring to a knob.
    knob = Vector((-2.85, -13.55, -0.55))
    pipe(p, "Accent", [(-0.2, -13.68, 0), (-1.6, -13.72, -0.3), knob], 0.24, 6)
    p.turned("Secondary", knob + Vector((0.2, 0, 0.04)), knob - Vector((0.75, 0, 0.14)), [(0, 0.22), (0.3, 0.42), (0.75, 0.42), (1, 0.2)], 10)


def back(p):
    """The breech with four lacquered plates and the four poles of the banners."""
    p.turned("Hardware", (0, -13.0, 0), (0, -7.6, 0), [(0, 2.2), (0.08, 2.8), (0.45, 3.0), (0.5, 3.9), (0.92, 4.4), (1, 3.8)], 32)
    door(p)
    hoop(p, "Accent", -10.4, -9.8, 2.7, 3.4, 0.15)
    for i in range(4):
        out, side = across(TAU * i / 4 + math.pi / 4)
        line = [out * 2.6 - Y * 13.6, out * 4.2 - Y * 10.6, out * 5.5 - Y * 7.4]
        for start, end in ((0, 0.52), (0.55, 1)):
            sizes = [(1.1, 0.6), (2.1, 1.1), (2.3, 1.1), (1.7, 0.8)]
            shell(p, "Primary", line, sizes, out, start, end, side, KEEL)
            face = skin(line, sizes, out, side)
            edged(p, face, start + 0.04, end - 0.04, 0.13, closed=False, parts=3)
            for u in (-0.6, 0.6):
                for t in ((start + end) / 2,):
                    rivet(p, face, t, u, 0.22)
        tip = out * 6.2 - Y * 13.2
        p.horn("Hardware", [out * 4.6 - Y * 9.6, tip], [0.34, 0.28], 6)
        p.turned("Accent", tip - side * 1.7, tip + side * 1.7, [(0, 0.1), (0.06, 0.36), (0.12, 0.2), (0.88, 0.2), (0.94, 0.36), (1, 0.1)], 6)


def banner():
    """One torn banner that hangs from a pole along x and streams back. Its waves are in its shape, and the game sways it. The
    black mark is a wheel over a line of kills."""
    p = Part("WarBanner", (4, 14, 4), seed=3)
    dice = random.Random(8)
    columns = 25
    ends = [dice.uniform(11.4, 13.4) - (1.3 if i % 2 else 0) for i in range(columns)]

    def at(v, y, lift=0.0):
        """A point of the cloth: `v` across it from -1 to 1, and `y` studs down."""
        u = y / 12
        wide = 1.6 * (1 - 0.08 * u)
        return Vector((v * wide, -y, 0.9 * u**1.4 + math.sin(u * 7) * 0.55 * u**0.8 + 0.16 * math.sin(v * 3 + u * 5) * u + lift))

    rings = []
    for k in range(31):
        u = k / 30
        row = [(2 * i / (columns - 1) - 1, 11 * u + (ends[i] - 11) * u**8) for i in range(columns)]
        rings.append([at(v, y, 0.05) for v, y in row] + [at(v, y, -0.05) for v, y in reversed(row)])
    p.loft("Primary", Matrix.Identity(4), rings)
    p.loop("Hardware", [at(0.6 * math.cos(a), 2.5 + 0.95 * math.sin(a)) for a in (TAU * i / 28 for i in range(28))], 0.19, 6)
    for a in (0.5, 0.5 + TAU / 3, 0.5 + 2 * TAU / 3):
        p.horn("Hardware", [at(0, 2.5), at(0.3 * math.cos(a), 2.5 + 0.48 * math.sin(a)), at(0.58 * math.cos(a), 2.5 + 0.92 * math.sin(a))], [0.16, 0.18, 0.16], 6)
    p.horn("Hardware", [at(0, 4.0 + i * 0.75) for i in range(6)], [0.13] * 6, 6)
    for i in range(4):
        wide = 0.34 - 0.04 * i
        p.horn("Hardware", [at(-wide, 4.6 + 0.9 * i), at(0, 4.7 + 0.9 * i), at(wide, 4.6 + 0.9 * i)], [0.1, 0.15, 0.1], 6)
    p.bevel = 0
    return p.finish()[0]


# What the game hangs on the poles.
EFFECTS = {"WarBanner": banner}


def build():
    p = Part("WarlordLauncher", (14, 28, 14), seed=6)
    p.bevel = 0.06
    p.raw = ("Accent", "Secondary")
    for bm in p.mesh.values():
        bm.faces.layers.int.new("keep")
    barrel(p)
    cylinder(p)
    back(p)
    return p
