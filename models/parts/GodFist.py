"""GodFist

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "God"
PAINTS = {
    "Primary": "#d5cfc0",
    "Secondary": "#c9b994",
    "Accent": "#e3a51f",
    "Hardware": "#15141b",
    "Detail": "#a9b0bd",
    "Copper": "#cf7f35",
    "Gold": "#f7c64a",
    "Ivory": "#e2dac4",
    "Red": "#b9341c",
    "Foam": "#f29a00",
}
MESHES = {
    "Accent.HaloA": [("ring0", ("Accent", "Foam", "Gold", "Hardware", "Primary")), ("ring0g", ("Accent", "Foam", "Gold", "Hardware", "Primary"))],
    "Accent.LawA": [("ring1", ("Accent", "Foam", "Gold", "Hardware", "Primary")), ("ring1g", ("Accent", "Foam", "Gold", "Hardware", "Primary"))],
    "Primary.Upper": [
        ("eye", ("Accent", "Hardware", "Primary")),
        ("ring2", ("Accent", "Hardware", "Primary")),
        ("ring2g", ("Accent", "Hardware", "Primary")),
        ("upper", ("Accent", "Hardware", "Primary")),
        ("wing0", ("Accent", "Hardware", "Primary")),
        ("wing0g", ("Accent", "Hardware", "Primary")),
        ("wing1", ("Accent", "Hardware", "Primary")),
        ("wing1g", ("Accent", "Hardware", "Primary")),
        ("wing2", ("Accent", "Hardware", "Primary")),
        ("wing2g", ("Accent", "Hardware", "Primary")),
    ],
    "Hardware.Upper": [
        ("eye", ("Gold", "Ivory", "Foam")),
        ("ring2", ("Gold", "Ivory", "Foam")),
        ("ring2g", ("Gold", "Ivory", "Foam")),
        ("upper", ("Gold", "Ivory", "Foam")),
        ("wing0", ("Gold", "Ivory", "Foam")),
        ("wing0g", ("Gold", "Ivory", "Foam")),
        ("wing1", ("Gold", "Ivory", "Foam")),
        ("wing1g", ("Gold", "Ivory", "Foam")),
        ("wing2", ("Gold", "Ivory", "Foam")),
        ("wing2g", ("Gold", "Ivory", "Foam")),
    ],
    "Glow.Fore": [("core", ("Glow",))],
    "Primary.Fore": [
        ("core", ("Accent", "Primary", "Copper")),
        ("float0", ("Accent", "Primary", "Copper")),
        ("float1", ("Accent", "Primary", "Copper")),
        ("fore", ("Accent", "Primary", "Copper")),
        ("ring0", ("Accent", "Primary", "Copper")),
        ("ring0g", ("Accent", "Primary", "Copper")),
        ("ring1", ("Accent", "Primary", "Copper")),
        ("ring1g", ("Accent", "Primary", "Copper")),
    ],
    "Accent.Fore": [
        ("core", ("Hardware", "Detail", "Ivory")),
        ("float0", ("Hardware", "Detail", "Ivory")),
        ("float1", ("Hardware", "Detail", "Ivory")),
        ("fore", ("Hardware", "Detail", "Ivory")),
        ("ring0", ("Hardware", "Detail", "Ivory")),
        ("ring0g", ("Hardware", "Detail", "Ivory")),
        ("ring1", ("Hardware", "Detail", "Ivory")),
        ("ring1g", ("Hardware", "Detail", "Ivory")),
    ],
    "Hardware.Fore": [
        ("core", ("Gold",)),
        ("float0", ("Gold",)),
        ("float1", ("Gold",)),
        ("fore", ("Gold",)),
        ("ring0", ("Gold",)),
        ("ring0g", ("Gold",)),
        ("ring1", ("Gold",)),
        ("ring1g", ("Gold",)),
    ],
    "Glow.Hand": [("bolt", ("Glow",)), ("edge", ("Glow",))],
    "Primary.Hand": [
        ("bolt", ("Hardware", "Primary", "Accent", "Copper", "Ivory", "Foam")),
        ("edge", ("Hardware", "Primary", "Accent", "Copper", "Ivory", "Foam")),
        ("hand", ("Hardware", "Primary", "Accent", "Copper", "Ivory", "Foam")),
    ],
    "Hardware.Hand": [("bolt", ("Gold",)), ("edge", ("Gold",)), ("hand", ("Gold",))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "wing1": ((7.6, -10.2, 30.15), (0.0337, -0.0363, -0.0012)),
    "wing1g": ((6.812, -9.197, 29.361), (0.0, -0.0, 0.0)),
    "wing2": ((6.8, -9.8, 24.768), (0.0364, 0.0302, 0.0011)),
    "wing2g": ((5.995, -8.995, 25.745), (0.0, -0.0, 0.0)),
    "float1": ((-11.0, 4.0, -0.901), (0.0, -0.0, 0.0)),
    "ring1": ((0.0, -1.78, -8.981), (-0.1047, 0.2094, 0.0)),
    "ring1g": ((0.0, -1.78, -8.981), (-0.1047, 0.2094, 0.0)),
    "ring2": ((0.0, -5.073, 15.161), (0.2793, 0.2792, 0.0)),
    "ring2g": ((0.0, -5.073, 15.161), (0.2793, 0.2792, 0.0)),
}
# How far the farthest point is from the middle, along each axis.
OVER = (12.687, 15.403, 38.748)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))

    # The bolt: a deep amber edge round a white-hot middle, with dark seams. The heart of the coil is orange with yellow veins.
    def shown(*c):
        s = np.array(c) / 255 / 2.6 + 55 / 255
        return ((s + 0.055) / 1.055) ** 2.4 / 0.4165

    axis = np.array((-0.53, 0.70, -0.48)) / np.linalg.norm((-0.53, 0.70, -0.48))
    up_ = np.array((0, 0, 1)) - axis * axis[2]
    across_ = np.cross(axis, up_ / np.linalg.norm(up_))
    out = points - (0, 0.2, -27.0)
    bolt = points[:, 2] < -16
    middle = np.abs(out @ across_) > 1.2
    hot = between(0.3, 0.52, grain(points, 0.55))[:, None]
    seam = (1 - between(0.015, 0.06, np.abs(grain(points, 0.7) * 0.65 + grain(points, 1.8) * 0.35 - 0.5)))[:, None]
    core = shown(255, 236, 140) * (1 - hot) + shown(255, 255, 250) * hot
    core = core * (1 - seam) + shown(232, 128, 8) * seam
    edge = shown(238, 130, 4) * (1 - hot) + shown(255, 164, 10) * hot
    heart = shown(214, 96, 6) * (1 - hot) + shown(255, 176, 34) * hot
    heart = heart * (1 - seam) + shown(255, 244, 190) * seam
    return np.where(bolt[:, None], np.where(middle[:, None], core, edge), heart)
    much = grain(points, 0.9) * 0.6 + grain(points, 2.3) * 0.4
    return base * (0.42 + 0.58 * between(0.3, 0.62, much))[:, None]


def glimmer(point, facing):
    """The same at one point, for the plain model. It has too few points for all of it."""
    return tuple(embers(np.array([point]), facing, None)[0])


SHADES = {"Glow": glimmer}
FINE = {"Glow": (embers, 9000)}


def tuck(b, over):
    """Presses what stands past the block into its outer part. What hides in the mech behind the mount is cut flat."""
    for _name, part, at, turn in b.nodes:
        place = Matrix.Translation(at)
        if turn:
            place = place @ Euler(turn).to_matrix().to_4x4()
        back = place.inverted()
        for made in part.mesh.values():
            for v in made.verts:
                p = place @ v.co
                for i in range(3):
                    half = b.size[i] / 2
                    start = half * 0.62
                    if i == 0 and p.x < 0:
                        p.x = max(p.x, -half)
                    elif over[i] > half and abs(p[i]) > start:
                        p[i] = math.copysign(start + (abs(p[i]) - start) * (half - start) / (over[i] - start), p[i])
                v.co = back @ p


def build():
    F = FLAT
    X_ = lambda v: Vector((v, 0, 0))
    import mathutils.geometry

    # Smite: a white and gold arm that holds a bolt of lightning. The forearm is a great coil (a Tesla transformer), the wrist its toroid, and rings of law turn around it.
    b = Remake("GodFist", (24, 30, 76), PAINTS, MESHES)
    S, E, T = Vector((0, -3, 28)), Vector((0, -8.44, 7.72)), Vector((0, 0.35, -17.81))
    up, fo, ha = b.node("upper"), b.node("fore"), b.node("hand")

    def torus(q, ch, c, n, R, r, sides=56, tube_=14, squash=1.0):
        sides, tube_ = int(sides * 0.7), max(6, int(tube_ * 0.6))
        c, n = Vector(c), Vector(n).normalized()
        u = n.orthogonal().normalized()
        v = n.cross(u)
        rings = []
        for i in range(tube_ + 1):
            a = TAU * (i % tube_) / tube_
            rings.append(
                [
                    tuple(c + (u * math.cos(t) + v * math.sin(t)) * (R + r * math.cos(a)) + n * r * squash * math.sin(a))
                    for t in (TAU * k / sides for k in range(sides))
                ]
            )
        q.loft(ch, F, rings, False)

    def trimmed(q, f, outline, depth, ch="Primary", inner=True, bolts=()):
        q.slab(ch, f, outline, depth, min(0.3, depth * 0.3))
        q.band("Accent", f, outline, 0.1, 0.42, depth, 0.16)
        if inner:
            q.band("Gold", f, outline, 0.85, 1.02, depth, 0.09)
        for x, y in bolts:
            q.bolt(f, x, y, depth, 0.24, "Gold")

    def prism(q, ch, pts, widths, sides=4, flat=1.0, wide=(1, 0, 0)):
        """A faceted chain: sharp corners, unlike a horn."""
        P = [Vector(p) for p in pts]
        rings = []
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            u = Vector(wide)
            u = (u - t * u.dot(t)).normalized()
            v = t.cross(u)
            rings.append([tuple(p + u * math.cos(TAU * k / sides) * widths[i] * flat + v * math.sin(TAU * k / sides) * widths[i]) for k in range(sides)])
        q.loft(ch, F, rings)

    # ================= forearm: a glowing heart wound with a gold coil, between four white shells
    d = (T - E).normalized()
    fw = Vector((0, -d.z, d.y))
    L = (T - E).length
    at = lambda t, x=0, y=0: E + d * t + Vector((x, 0, 0)) + fw * y
    core = b.node("core", (0, 0, 0), None, 0)
    spun(core, "Glow", at(4.2), at(23.0), [(0, 1.6), (0.06, 2.9), (0.3, 3.3), (0.7, 4.4), (0.94, 4.6), (1, 2.4)], 36)
    # the coil around it: the light shows between the turns
    coil(fo, "Copper", at(5.2), at(22.0), 4.9, 12, 0.32, 4, 16)
    for a in range(4):
        a = TAU * a / 4 + math.pi / 4
        o = Vector((math.cos(a), 0, 0)) + fw * math.sin(a)
        pipe(fo, "Ivory", [at(4.6) + o * 5.25, at(22.6) + o * 5.25], 0.42, 10, 1)
        for t_ in (6.5, 9.5, 12.5, 15.5, 18.5, 21.0):
            c = at(t_) + o * 5.25
            spun(fo, "Hardware", c - d * 0.28, c + d * 0.28, [(0, 0.58), (0.3, 0.68), (0.7, 0.68), (1, 0.58)], 10)
    for t_, r_ in ((3.6, 5.0), (23.0, 6.2)):
        spun(fo, "Hardware", at(t_ - 0.7), at(t_ + 0.7), [(0, r_ - 1), (0.2, r_), (0.8, r_), (1, r_ - 1)], 36)
        torus(fo, "Gold", at(t_), d, r_, 0.42, 40, 10)
    # four white armor shells, wider toward the wrist, with a gold keel and edges
    for out, side, x, y, w_ in (
        (Vector((1, 0, 0)), fw, 1, 0, 1.0),
        (Vector((-1, 0, 0)), fw, -1, 0, 0.9),
        (fw, Vector((1, 0, 0)), 0, 1, 0.95),
        (-fw, Vector((1, 0, 0)), 0, -1, 0.95),
    ):
        P = [at(2.6, x * 4.4, y * 4.4), at(10, x * 6.5, y * 6.4), at(17, x * 8.6, y * 8.2), at(22.4, x * 8.4, y * 8.0)]
        sizes = [(1.6 * w_, 0.8), (2.8 * w_, 1.4), (4.1 * w_, 1.7), (3.4 * w_, 1.2)]
        for a_, c_ in ((0, 0.46), (0.50, 1.0)):
            shell(fo, "Primary", P, sizes, out, a_, c_, side, SQUARE)
        # the gold spine of each shell, with studs
        spine = [at(2.9, x * 5.3, y * 5.3), at(10, x * 8.0, y * 7.9), at(17, x * 10.4, y * 10.0), at(22.0, x * 9.7, y * 9.3)]
        pipe(fo, "Accent", spine, 0.34, 8, 6)
        for t_, rr_ in ((7.0, 7.0), (14.0, 9.45), (20.0, 10.2)):
            c = at(t_, x * rr_ * (1 if x else 0), y * (rr_ - 0.3))
            spun(fo, "Gold", c - out * 0.2, c + out * 0.65, [(0, 0.9), (0.45, 0.95), (0.75, 0.6), (1, 0.25)], 8)
        for k in (-1, 1):
            s_ = Vector(side) * k
            pipe(
                fo,
                "Gold",
                [
                    at(3.0, x * 4.6, y * 4.6) + s_ * 1.6 * w_,
                    at(10, x * 6.6, y * 6.5) + s_ * 2.85 * w_,
                    at(17, x * 8.7, y * 8.3) + s_ * 4.1 * w_,
                    at(22.2, x * 8.5, y * 8.1) + s_ * 3.4 * w_,
                ],
                0.2,
                6,
                6,
            )
            for t_, hw, rr_ in ((8.0, 2.4, 6.0), (13.0, 3.3, 7.4), (18.0, 4.0, 8.8)):
                c = at(t_, x * rr_, y * rr_) + s_ * hw * w_
                for z_ in (0,):
                    spun(fo, "Detail", c, c + out * 1.55, [(0, 0.34), (0.7, 0.34), (1, 0.2)], 6)
    # the wrist toroid, the top load of the coil
    torus(fo, "Gold", at(24.6), d, 6.6, 1.9, 64, 18, 0.85)
    torus(fo, "Hardware", at(24.6), d, 8.5, 0.28, 64, 8)
    torus(fo, "Accent", at(22.9), d, 7.6, 0.4, 56, 8)
    for i in range(18):
        a = TAU * i / 18
        o = Vector((math.cos(a), 0, 0)) + fw * math.sin(a)
        c = at(24.6) + o * 8.45
        spun(fo, "Ivory", c - o * 0.1, c + o * 0.62, [(0, 0.45), (0.6, 0.45), (1, 0.15)], 8)
    spun(fo, "Hardware", at(22.5), at(27.4), [(0, 4.4), (0.2, 5.4), (0.9, 5.0), (1, 3.8)], 36)

    # ================= elbow and upper arm: porcelain insulators on a black bone
    spun(
        fo,
        "Hardware",
        E + Vector((-5.4, 0, 0)),
        E + Vector((5.4, 0, 0)),
        [(0, 3.0), (0.06, 3.7), (0.2, 3.7), (0.24, 3.0), (0.76, 3.0), (0.8, 3.7), (0.94, 3.7), (1, 3.0)],
        40,
    )
    for s in (1, -1):
        torus(fo, "Gold", E + X_(s * 5.5), X, 2.7, 0.55, 40, 10)
        spun(fo, "Accent", E + X_(s * 5.3), E + X_(s * 6.2), [(0, 2.2), (0.6, 2.2), (1, 1.6)], 32)
        spun(fo, "Ivory", E + X_(s * 6.1), E + X_(s * 6.8), [(0, 1.0), (0.7, 1.0), (1, 0.6)], 8)
        boltring(fo, E + X_(s * 6.22), Y if s > 0 else (0, -1, 0), Z, 1.65, 8, 0.2, ch="Gold")
        fo.piston(E + Vector((s * 4.2, -2.6, -2.2)), Vector((s * 6.0, -6.8, -10.5)), 0.8, 0.42)
    a_, b_ = S.lerp(E, 0.08), S.lerp(E, 0.9)
    u = (b_ - a_).normalized()
    up.horn("Hardware", [S, S.lerp(E, 0.5) + Vector((0, -0.6, 0)), E], [3.2, 2.6, 2.9], 24)
    for i in range(7):
        c = a_.lerp(b_, 0.16 + i * 0.112)
        r_ = 4.5 if i % 2 == 0 else 3.8
        spun(up, "Ivory", c - u * 0.7, c + u * 0.95, [(0, 2.6), (0.35, r_ * 0.93), (0.55, r_), (0.72, r_ * 0.93), (1, 2.5)], 36)
        torus(up, "Accent", c - u * 0.72, u, 2.8, 0.28, 32, 8)
    # three gold tie bars and two white plates around the insulators
    for ang in (0.5, 2.65, 4.2, 5.55):
        o = Vector((math.cos(ang), math.sin(ang), 0))
        pipe(up, "Gold", [a_.lerp(b_, 0.06) + o * 4.4, a_.lerp(b_, 0.5) + o * 5.1, a_.lerp(b_, 0.96) + o * 4.2], 0.3, 8, 5)
        for t_ in (0.06, 0.96):
            spun(up, "Hardware", a_.lerp(b_, t_) + o * 4.2 - u * 0.5, a_.lerp(b_, t_) + o * 4.2 + u * 0.5, [(0, 0.5), (0.2, 0.66), (0.8, 0.66), (1, 0.5)], 12)
    for y_, side_ in ((1, Vector((1, 0, 0))), (1.0, None)):
        pass
    for ang, t0, t1 in ((0.0, 0.08, 0.78), (-math.pi / 2, 0.0, 0.68), (math.pi / 2, 0.22, 0.72)):
        o = Vector((math.cos(ang), math.sin(ang), 0))
        tg = Vector((-math.sin(ang), math.cos(ang), 0))
        shell(
            up,
            "Primary",
            [a_.lerp(b_, t0) + o * 4.6, a_.lerp(b_, (t0 + t1) / 2) + o * 5.3, a_.lerp(b_, t1) + o * 4.5],
            [(1.7, 0.8), (2.7, 1.2), (1.3, 0.7)],
            o,
            0,
            1,
            tg,
            SQUARE,
        )
        pipe(up, "Accent", [a_.lerp(b_, t0) + o * 5.5, a_.lerp(b_, (t0 + t1) / 2) + o * 6.55, a_.lerp(b_, t1) + o * 5.3], 0.25, 8, 6)
        for t_ in (t0 + 0.1, (t0 + t1) / 2, t1 - 0.1):
            c = a_.lerp(b_, t_) + o * (5.85 + (0.45 if abs(t_ - (t0 + t1) / 2) < 0.01 else 0))
            spun(up, "Gold", c, c + o * 0.8, [(0, 0.55), (0.6, 0.55), (1, 0.2)], 8)
    for s in (1, -1):
        braid(
            up,
            [S + Vector((s * 3.0, 3.0, -2.0)), Vector((s * 5.6, -1.6, 19.0)), Vector((s * 5.2, -5.0, 13.0)), E + Vector((s * 4.0, 1.4, 2.6))],
            0.42,
            "Gold",
            "Hardware",
        )

    # ================= shoulder: black bearing, gold sun gear, three tiers of white plate
    spun(
        up,
        "Hardware",
        (-10.8, S.y, S.z),
        (4.6, S.y, S.z),
        [(0, 4.2), (0.07, 4.7), (0.2, 4.7), (0.24, 3.8), (0.74, 4.2), (0.78, 5.2), (0.96, 5.2), (1, 4.4)],
        40,
    )
    torus(up, "Gold", (-8.6, S.y, S.z), X, 4.7, 0.5, 48, 10)
    for i in range(12):
        a = TAU * i / 12
        c = Vector((-7.2, S.y + math.cos(a) * 4.5, S.z + math.sin(a) * 4.5))
        spun(up, "Gold", c, c - Vector((0.7, 0, 0)), [(0, 0.42), (0.7, 0.42), (1, 0.28)], 6)
    for z0, x_, ww, lift in ((34.0, 2.4, 7.4, 1.0), (30.6, 5.0, 8.0, 0.0), (26.6, 6.6, 6.6, -0.6)):
        P = [(x_ - 4.2, S.y, z0 + 3.0), (x_ + 1.6, S.y, z0 + 2.0 + lift * 0.3), (x_ + 4.0, S.y, z0 - 2.4)]
        shell(up, "Primary", P, [(ww * 0.78, 0.9), (ww, 1.6), (ww * 0.66, 1.0)], (0.6, 0, 1), 0, 1, (0, 1, 0), SQUARE)
        for k in (-1, 1):
            pipe(
                up,
                "Accent",
                [Vector(P[0]) + Vector((0, k * ww * 0.78, 0)), Vector(P[1]) + Vector((0, k * ww, 0)), Vector(P[2]) + Vector((0, k * ww * 0.66, 0))],
                0.36,
                8,
                6,
            )
        pipe(
            up,
            "Gold",
            [Vector(P[2]) + Vector((0.5, -ww * 0.66, -0.1)), Vector(P[2]) + Vector((0.8, 0, -0.1)), Vector(P[2]) + Vector((0.5, ww * 0.66, -0.1))],
            0.4,
            8,
            6,
        )
        for k in (-1.0, -0.34, 0.34, 1.0):
            c = Vector((x_ + 4.4, S.y + k * ww * 0.5, z0 - 2.2))
            spun(up, "Gold", c, c + Vector((0.9, 0, 0.1)), [(0, 0.5), (0.6, 0.5), (1, 0.22)], 8)
    # a disc of gold rays on the outer face of the shoulder
    c = Vector((9.6, S.y, 32.2))
    nn = Vector((0.86, 0, 0.5)).normalized()
    spun(up, "Hardware", c - nn * 1.6, c + nn * 0.7, [(0, 3.6), (0.8, 3.6), (1, 3.1)], 40)
    torus(up, "Gold", c + nn * 0.7, nn, 3.2, 0.42, 40, 10)
    b.node("eye", c + nn * 0.8, None, 0).turned("Foam", Vector((0, 0, 0)), nn * 0.5, [(0, 1.45), (0.6, 1.2), (1, 0.4)], 24)
    torus(up, "Accent", c + nn * 1.0, nn, 1.9, 0.28, 32, 8)
    uu = nn.orthogonal().normalized()
    vv = nn.cross(uu)
    for i in range(12):
        e = uu * math.cos(TAU * i / 12) + vv * math.sin(TAU * i / 12)
        prism(
            up,
            "Gold",
            [c + e * 2.2 + nn * 0.75, c + e * 3.9 + nn * 0.9, c + e * (6.1 if i % 3 == 0 else 5.0) + nn * 0.5],
            [0.38, 0.42, 0.02],
            4,
            0.5,
            tuple(nn.cross(e)),
        )
    # insulator posts with little gold balls stand on the shoulder
    for x_, y_, h in ((-2.0, -7.6, 3.4), (-2.0, 1.6, 3.4)):
        base = Vector((x_, y_, 34.6))
        for k in range(3):
            spun(up, "Ivory", base + Vector((0, 0, k * 0.8)), base + Vector((0, 0, k * 0.8 + 0.65)), [(0, 0.5), (0.45, 1.1), (1, 0.45)], 20)
        spun(up, "Hardware", base, base + Vector((0, 0, h - 0.6)), [(0, 0.35), (1, 0.3)], 10)
        up.ball("Gold", base + Vector((0, 0, h - 0.1)), 0.85, 20)

    # ================= floating: three long white blades behind the shoulder, and two plates off the forearm
    def blade(name, base, tip, mid, w, thick_n):
        base, tip, mid = Vector(base), Vector(tip), Vector(mid)
        q = b.node(name, base)
        P = [Vector(), mid - base, tip - base]
        n = Vector(thick_n).normalized()
        side = (tip - base).cross(n).normalized()
        pts = [P[0], P[0].lerp(P[1], 0.55), P[1], P[1].lerp(P[2], 0.5), P[2]]
        wd = [w * 0.5, w, w * 0.92, w * 0.6, 0.1]
        rings = []
        for p_, ww in zip(pts, wd):
            rings.append(
                [tuple(p_ + side * x_ + n * z_) for x_, z_ in ((-ww, 0), (-ww * 0.5, 0.42), (ww * 0.5, 0.42), (ww, 0), (ww * 0.5, -0.42), (-ww * 0.5, -0.42))]
            )
        q.loft("Primary", F, rings)
        for k in (-1, 1):
            pipe(q, "Accent", [p_ + side * k * ww for p_, ww in zip(pts, wd)], 0.2, 6, 1)
        for s_ in (1, -1):
            pipe(q, "Gold", [p_ + n * s_ * 0.46 for p_ in pts], 0.17, 6, 1)
            for p_, ww in zip(pts[1:4], wd[1:4]):
                spun(q, "Gold", p_ + n * s_ * 0.3, p_ + n * s_ * 0.85, [(0, ww * 0.3), (0.7, ww * 0.26), (1, ww * 0.1)], 4)
        spun(q, "Hardware", -(mid - base).normalized() * 1.2, (mid - base).normalized() * 0.8, [(0, 0.4), (0.4, w * 0.5), (1, w * 0.45)], 12)
        b.node(name + "g", base - (mid - base).normalized() * 1.5, None, 0).ball("Foam", (0, 0, 0), 0.55, 14)

    blade("wing0", (3.4, -9.8, 33.6), (7.0, -14.4, 38.4), (5.4, -13.0, 36.8), 2.1, (1, 0.3, 0))
    blade("wing1", (7.6, -10.2, 29.6), (11.6, -14.5, 30.4), (9.8, -13.0, 31.8), 2.0, (0.5, 0.3, 0.8))
    blade("wing2", (6.8, -9.8, 24.8), (10.8, -14.1, 16.2), (9.6, -12.6, 21.4), 1.7, (1, 0.4, 0.2))
    for i, (x_, y_) in enumerate(((11.1, 4.6), (-11.0, 4.0))):
        q = b.node(f"float{i}", (x_, y_, -1.0))
        s_ = 1 if x_ > 0 else -1
        f = face((s_ * 0.0, 0, 0), Y, Z, X_(s_))
        o = [(-1.5, -3.6), (1.5, -3.6), (2.2, -1.0), (0.9, 5.4), (0, 7.0), (-0.9, 5.4), (-2.2, -1.0)]
        q.slab("Primary", f, o, 0.9, 0.28)
        q.band("Accent", f, o, 0.08, 0.4, 0.9, 0.15)
        q.slab("Gold", f @ Matrix.Translation((0, 0, 0.9)), [(-0.3, -2.8), (0.3, -2.8), (0.5, 0), (0, 4.4), (-0.5, 0)], 0.35, 0.12)
        for y2 in (-2.0, 1.2):
            q.bolt(f, -1.1, y2, 0.9, 0.22, "Gold")
            q.bolt(f, 1.1, y2, 0.9, 0.22, "Gold")

    # ================= the hand, closed round the bolt. Its frame: s along the bolt, h up, x out to the knuckles.
    # The bolt runs slantwise (back, outer, high -> front, inner, low), so it crosses the outline from the front AND from the side.
    A = Vector((-0.53, 0.70, -0.48)).normalized()
    U = (Vector((0, 0, 1)) - A * A.z).normalized()
    Xf = A.cross(U)
    C = Vector((0, 0.2, -27.0))
    B = lambda x, s, h: C + (Xf * x + A * s + U * h) * 0.86  # a smaller hand, so the bolt sticks far out of it
    spun(ha, "Hardware", T + Vector((0, 0, 0.6)), T + Vector((0, 0, -3.6)), [(0, 3.8), (0.3, 5.0), (1, 5.0)], 36)
    torus(ha, "Gold", T + Vector((0, 0, -1.6)), Z, 5.2, 0.45, 48, 10)
    spun(ha, "Hardware", T + Vector((0, 0, -3.0)), B(0, 0, 5.0), [(0, 4.6), (1, 4.0)], 28)

    def block(q, ch, pts, c=0.3):
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in pts]
        bmesh.ops.convex_hull(bm, input=vs)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = bpy.data.meshes.new("t")
        bm.to_mesh(m)
        q.mesh[ch].from_mesh(m)
        bpy.data.meshes.remove(m)
        bm.free()

    # palm, above the bolt
    block(ha, "Hardware", [B(x, s, h) for x, h in ((-4.6, 4.0), (-3.2, 6.6), (3.0, 6.8), (5.0, 4.4), (-4.4, 2.2), (3.2, 2.4)) for s in (-6.2, 6.2)])
    f = face(B(0, 0, 6.8), Xf, A, U)
    trimmed(
        ha,
        f,
        [(-3.2, -6.0), (2.8, -6.0), (3.8, -4.0), (3.8, 4.4), (2.4, 6.2), (-2.8, 6.2), (-3.6, 4.4), (-3.6, -4.0)],
        0.8,
        bolts=[(x_, y_) for x_ in (-2.2, 2.2) for y_ in (-4.4, 4.6)],
    )

    def path_piece(q, ch, x0h0, x1h1, s0, s1, t0, t1, c=0.45, cut=0.3):
        """A chamfered block from one point to another in the (x, h) plane, between s0 and s1 along the bolt."""
        a, b_ = Vector(x0h0), Vector(x1h1)
        u = (b_ - a).normalized()
        v = Vector((-u.y, u.x))
        pts = []
        for at_, t in ((a - u * cut, t0), (a + u * 0.5, t0), (b_ - u * 0.5, t1), (b_ + u * cut, t1)):
            e = 0.72 if (at_ - a).dot(u) < 0 or (at_ - b_).dot(u) > 0 else 1.0
            for sv in (-1, 1):
                for s, wt in ((s0, t - c), (s0 + c, t), (s1 - c, t), (s1, t - c)):
                    p_ = at_ + v * sv * wt / 2 * e
                    pts.append(B(p_.x, s, p_.y))
        block(q, ch, pts)

    # four fat fingers, each curling over the bolt and back under it, with a black gap between them
    PATH = [(2.2, 5.4), (6.5, 3.2), (7.0, -2.0), (3.6, -5.2), (-1.6, -4.8)]
    for i, s in enumerate((-4.95, -1.65, 1.65, 4.95)):
        P = [Vector(p) * (0.95, 1.02, 1.0, 0.92)[i] for p in PATH]
        for k in range(4):
            th = (3.4, 3.4, 3.0, 2.5)[k]
            path_piece(ha, "Hardware", P[k], P[k + 1], s - 1.3, s + 1.3, th, th * 0.92)
            u = (P[k + 1] - P[k]).normalized()
            v = Vector((-u.y, u.x))
            if v.dot((P[k] + P[k + 1]) / 2) < 0:
                v = -v
            m0, m1 = P[k].lerp(P[k + 1], 0.2) + v * th * 0.52, P[k].lerp(P[k + 1], 0.8) + v * th * 0.5
            path_piece(ha, "Primary", m0, m1, s - 1.38, s + 1.38, 1.1, 1.0, 0.4, 0.2)
            q0, q1 = m0 + v * 0.58, m1 + v * 0.54
            path_piece(ha, "Accent", q0.lerp(q1, 0.1), q0.lerp(q1, 0.86), s - 0.28, s + 0.28, 0.3, 0.28, 0.06, 0.06)
            mid = q0.lerp(q1, 0.5)
            for s2 in (-0.82, 0.82):
                spun(
                    ha,
                    "Gold",
                    B((mid - v * 0.25).x, s + s2, (mid - v * 0.25).y),
                    B((mid + v * 0.3).x, s + s2, (mid + v * 0.3).y),
                    [(0, 0.34), (0.7, 0.34), (1, 0.18)],
                    8,
                )
            if k:
                spun(
                    ha,
                    "Gold",
                    B(P[k].x, s - 1.48, P[k].y),
                    B(P[k].x, s + 1.48, P[k].y),
                    [(0, 0.5), (0.08, 0.8), (0.18, 0.45), (0.82, 0.45), (0.92, 0.8), (1, 0.5)],
                    14,
                )
        # knuckle stud
        k0 = P[1]
        n = (B(k0.x, s, k0.y) - B(0, s, 0)).normalized()
        c = B(k0.x, s, k0.y) + n * 1.6
        spun(ha, "Hardware", c - n * 0.9, c + n * 0.5, [(0, 1.55), (0.7, 1.55), (1, 1.3)], 24)
        torus(ha, "Gold", c + n * 0.45, n, 1.2, 0.28, 28, 8)
        spun(ha, "Gold", c + n * 0.4, c + n * 1.8, [(0, 0.95), (0.35, 0.75), (1, 0.08)], 8)
    # thumb: closes over the bolt from the other side
    for k, (p0, p1) in enumerate((((-3.6, 4.8), (-6.6, 1.4)), ((-6.6, 1.4), (-5.4, -2.8)), ((-5.4, -2.8), (-2.4, -4.8)))):
        s0, s1 = (0.6, 4.6) if k < 2 else (0.9, 4.3)
        path_piece(ha, "Hardware", p0, p1, s0, s1, 3.0 - k * 0.3, 2.8 - k * 0.35)
        u = (Vector(p1) - Vector(p0)).normalized()
        v = Vector((-u.y, u.x))
        if v.dot((Vector(p0) + Vector(p1)) / 2) < 0:
            v = -v
        path_piece(
            ha, "Primary", Vector(p0).lerp(Vector(p1), 0.15) + v * 1.5, Vector(p0).lerp(Vector(p1), 0.85) + v * 1.35, s0 - 0.1, s1 + 0.1, 1.0, 0.9, 0.4, 0.2
        )
        if k:
            spun(
                ha, "Gold", B(p0[0], s0 - 0.2, p0[1]), B(p0[0], s1 + 0.2, p0[1]), [(0, 0.5), (0.08, 0.8), (0.18, 0.45), (0.82, 0.45), (0.92, 0.8), (1, 0.5)], 14
            )
    # the free back of the palm beside the thumb: a little coil, so the mech's side is dressed too
    for k in range(4):
        spun(ha, "Copper", B(-4.7, -5.8 + k * 1.3, 3.6), B(-4.7, -5.0 + k * 1.3, 3.6), [(0, 0.8), (0.3, 1.1), (0.7, 1.1), (1, 0.8)], 14)
    spun(ha, "Ivory", B(-4.7, -6.3, 3.6), B(-4.7, -0.4, 3.6), [(0, 0.5), (1, 0.5)], 12)
    # the two ends of the palm: a white plate with a coil eye
    for s_, n_ in ((6.3, A), (-6.3, -A)):
        f = face(B(0, s_, 4.9), Xf, U, n_)
        trimmed(ha, f, [(-3.4, -1.3), (3.0, -1.3), (4.2, 0), (2.8, 1.8), (-2.6, 1.8), (-3.8, 0.2)], 0.6, bolts=((-2.4, -0.3), (2.4, -0.3)))
        torus(ha, "Copper", B(0, s_, 5.1) + n_ * 0.75, n_, 0.9, 0.25, 28, 8)

    # ================= the bolt: one long solid jagged spear of light, gripped in the middle
    def plate(q, ch, pts, half):
        """A flat solid from a jagged (s, h) outline, thickness along x of the hand."""
        tris = mathutils.geometry.tessellate_polygon([[Vector((s, h, 0)) for s, h in pts]])
        bm = bmesh.new()
        n = len(pts)
        vs = [bm.verts.new(A * s + U * h + Xf * x) for x in (-half, half) for s, h in pts]
        for t_ in tris:
            bm.faces.new([vs[i] for i in t_])
            bm.faces.new([vs[i + n] for i in reversed(t_)])
        for i in range(n):
            bm.faces.new([vs[i], vs[(i + 1) % n], vs[(i + 1) % n + n], vs[i + n]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = bpy.data.meshes.new("t")
        bm.to_mesh(m)
        q.mesh[ch].from_mesh(m)
        bpy.data.meshes.remove(m)
        bm.free()

    # outline of one half, from the fist out to the point; the other half is the same turned round
    EDGE = [(3.0, 2.8), (11.2, 6.4), (11.0, 3.3), (16.2, 5.3), (15.8, 2.7), (20.7, 0.3), (13.2, -2.7), (13.8, -0.2), (8.2, -5.1), (8.8, -2.1), (3.0, -2.8)]
    CORE = [(3.0, 1.4), (10.2, 4.4), (10.0, 1.8), (15.2, 3.7), (14.8, 1.4), (18.2, 0.3), (14.3, -1.2), (14.9, 1.3), (9.4, -3.0), (10.0, -0.2), (3.0, -1.4)]
    edge, bolt = b.node("edge", C, None, 0), b.node("bolt", C, None, 0)
    for k in (1, -1):
        plate(edge, "Glow", [(k * s, k * h) for s, h in EDGE], 1.0)
        plate(bolt, "Glow", [(k * s, k * h) for s, h in CORE], 1.4)
    prism(edge, "Foam", [A * -6.6, A * 6.6], [2.5, 2.5], 8, 1.0, tuple(Xf))
    # a gold collar where the bolt leaves the hand, and a black-and-gold grip band inside it
    for k in (1, -1):
        spun(ha, "Hardware", B(0, k * 6.2, 0), B(0, k * 7.3, 0), [(0, 3.1), (0.6, 3.1), (1, 2.8)], 28)
        torus(ha, "Gold", B(0, k * 7.3, 0), A, 2.75, 0.38, 32, 10)

    # ================= the rings of law: flat bands of gold with raised marks, floating around the arm
    def ringlaw(name, c, tilt, R_, w, seed):
        q = b.node(name, c, tilt, 0.03)
        dd = random.Random(seed)
        tube_ = [(R_ - 0.3, -w / 2), (R_ + 0.3, -w / 2), (R_ + 0.3, w / 2), (R_ - 0.3, w / 2)]
        for ch_, rr_, z0, z1 in (
            ("Accent", R_, -w / 2, -w / 2 + 0.3),
            ("Accent", R_, w / 2 - 0.3, w / 2),
            ("Hardware", R_ - 0.12, -w / 2 + 0.25, w / 2 - 0.25),
        ):
            q.loft(
                ch_,
                F,
                [
                    [(math.cos(TAU * k / 80) * r_, math.sin(TAU * k / 80) * r_, z) for k in range(56)]
                    for r_, z in ((rr_ - 0.2, z0), (rr_ + 0.2, z0), (rr_ + 0.2, z1), (rr_ - 0.2, z1), (rr_ - 0.2, z0))
                ],
                False,
            )
        g_ = b.node(name + "g", c, tilt, 0)
        for i in range(36):  # marks: bars and hooks that are no letters
            a = TAU * i / 36
            e = Vector((math.cos(a), math.sin(a), 0))
            t_ = Vector((-math.sin(a), math.cos(a), 0))
            f = face(e * (R_ + 0.1), t_, Z, e)
            if i % 9 == 0:
                q.slab("Primary", f, box(-0.85, -w * 0.8, 0.85, w * 0.8, 0.4), 0.55, 0.16)
                q.band("Gold", f, box(-0.85, -w * 0.8, 0.85, w * 0.8, 0.4), 0.06, 0.24, 0.55, 0.1)
                g_.slab("Foam", f @ Matrix.Translation((0, 0, 0.55)), [(0, -0.55), (0.35, 0), (0, 0.55), (-0.35, 0)], 0.14, 0.04)
                continue
            h = dd.uniform(0.25, 0.8)
            y = dd.uniform(-0.3, 0.3)
            q.slab("Gold", f @ Matrix.Translation((dd.uniform(-0.2, 0.2), y * 0.4, 0)), box(-0.09, -h * w * 0.28, 0.09, h * w * 0.28, 0.03), 0.28, 0.05)
            if dd.random() < 0.6:
                q.slab("Gold", f @ Matrix.Translation((dd.uniform(-0.1, 0.2), y, 0)), box(-0.28, -0.07, 0.28, 0.07, 0.02), 0.26, 0.04)

    ringlaw("ring0", at(9.0) + Vector((0, 1.9, 0)), (math.radians(14), math.radians(-12), 0), 10.9, 1.7, 1)
    ringlaw("ring1", at(18.0) + Vector((0, 0.8, 0)), (math.radians(-6), math.radians(12), 0), 11.0, 2.1, 2)
    ringlaw("ring2", S.lerp(E, 0.62) + Vector((0, 1.3, 0)), (math.radians(16), math.radians(16), 0), 8.8, 1.2, 3)

    b.shine = dict(
        Primary=(0.28, 0.3),
        Secondary=(0.5, 0.35),
        Accent=(0.95, 0.24),
        Hardware=(0.7, 0.35),
        Detail=(0.9, 0.3),
        Copper=(0.95, 0.28),
        Gold=(0.95, 0.2),
        Ivory=(0.15, 0.25),
        Red=(0.3, 0.4),
        Foam=(0.55, 0.28),
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # Blender numbers a name that is still taken (Detail.001), and the game would take that mesh for a wheel.
    whole = b.finish

    def finish():
        objects, removed = whole()
        names = [re.sub(r"\.\d+$", "", o.name) for o in objects]
        for o in objects:
            o.name = o.data.name = "free"
        for o, name in zip(objects, names, strict=True):
            o.name = o.data.name = name
        return objects, removed

    b.finish = finish
    return b
