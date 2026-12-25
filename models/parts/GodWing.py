"""God wing, "Archangel", Seraph. A wing in three tiers that opens like a fan: white porcelain armor with gold trim on the bone,
under it long clean feathers of armor, and past those the last feathers, which are pure light. The mech is at -x."""

from kit.specials import *  # noqa: F403

GRADE = "God"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = dict(Primary="#7c7a73", Accent="#7c4c02", Gold="#b87c04", Hardware="#4a3818", Detail="#b49a5c")
GLOW = "#fff0d2"
MESHES = {
    "Primary.HaloA": [("fanA", None), ("keepfanA", None)],
    "Glow.HaloB": [("fanB", None), ("fallB", None)],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
PLAIN = 9000


# The pivot the two tiers of feathers open around.
PIVOT = Vector((-22.0, 3.0, 0.0))
# The long feathers of armor: where the quill starts, where the tip is, the width, and how much the middle bows.
ARMOR = (
    ((-19.0, 4.0), (-20.4, -9.0), 6.4, 0.5),
    ((-13.4, 6.6), (-11.6, -10.0), 7.0, 0.9),
    ((-7.6, 8.6), (-1.6, -10.0), 7.2, 1.2),
    ((-1.4, 9.8), (8.6, -8.6), 7.0, 1.3),
    ((4.6, 10.0), (17.8, -5.4), 6.6, 1.2),
    ((10.4, 9.4), (25.0, -0.6), 5.8, 1.0),
)
# The feathers of light, longer and slimmer, which show between and past the others.
LIGHT = (
    ((-20.0, 1.0), (-23.6, -12.0), 4.4, 0.6),
    ((-15.0, 3.0), (-16.4, -14.0), 4.8, 0.9),
    ((-9.0, 5.0), (-6.4, -14.3), 4.9, 1.3),
    ((-3.0, 6.5), (3.8, -14.0), 4.9, 1.5),
    ((3.0, 7.5), (13.8, -12.2), 4.8, 1.6),
    ((8.5, 8.0), (22.4, -8.6), 4.5, 1.5),
    ((13.5, 8.4), (28.6, -3.6), 4.1, 1.3),
    ((17.0, 9.0), (29.6, 4.2), 3.4, 0.9),
)
# The small feathers that have come loose and drift past the row: root, tip, width and bow.
FALL = (
    ((-18.4, -11.3), (-21.6, -14.9), 1.5, 0.6),
    ((-12.8, -11.4), (-9.8, -14.9), 1.4, -0.6),
    ((-3.0, -11.6), (0.8, -14.8), 1.5, 0.7),
    ((7.0, -11.6), (10.2, -14.9), 1.4, -0.6),
    ((16.4, -10.0), (20.8, -13.4), 1.4, 0.7),
    ((24.6, -7.8), (29.3, -10.2), 1.3, -0.6),
)


def glow_shade(point, facing):
    """Light: white-hot along the quill, falling off softly to a warm gold rim, and paler toward the tip. Everything that
    shines and is no feather, such as the rosettes, is bright."""

    def shown(at):
        if at.z > 0.5:
            return ((1.0, 0.86, 0.45), (1.0, 1.0, 0.85)), 0.6
        best = (1e9, 0.0, 0.0)
        flat = Vector((at.x, at.y, 0))
        for i, (root, tip, wide, bow) in enumerate(LIGHT + FALL):
            v = (Feather if i < len(LIGHT) else Down)(root, tip, wide, bow, *light_height(i))
            a, d = Vector((*root, 0)), Vector((tip[0] - root[0], tip[1] - root[1], 0))
            s = min(1, max(0, (flat - a).dot(d) / d.length_squared))
            u = (flat - a - d * s - v.side * (bow * math.sin(math.pi * s))).dot(v.side) / v.half(s)
            # feathers overlap: the one whose surface the point lies on
            far = abs(at.z - v.pt(s, max(-1, min(1, u))).z) + 4 * max(0, abs(u) - 1.05)
            if far < best[0]:
                best = (far, s, min(1, abs(u)))
        _, s, out = best
        # the quill, the vane beside it, the broad of the vane, and the rim
        steps = ((1.0, 1.0, 0.94), (1.0, 0.92, 0.6), (1.0, 0.85, 0.4), (1.0, 0.75, 0.2), (0.96, 0.62, 0.05))
        pale = min(1, max(0, s - 0.7) / 0.3)
        steps = [tuple(c + (p - c) * pale * 0.55 for c, p in zip(step, (1.0, 0.92, 0.66))) for step in steps[:-1]] + [steps[-1]]
        return steps, max(0, out - 0.08) / 0.92

    return lit(GLOW, shown)(point, facing)


def light_height(i):
    """How high the quill and the tip of a feather of light lie."""
    return (-2.0 + 0.1 * i, -2.4 + 0.2 * i) if i < len(LIGHT) else (-2.4, -2.4)


SHADES = {"Glow": glow_shade}
# How see-through the light is.
CLEAR = {"Glow": 0.3}

# Short rounded feathers that lie from the bone over the long ones.
COVERTS = (
    ((-16.6, 7.0), (-17.2, 0.4), 4.6),
    ((-10.8, 9.4), (-10.0, 2.2), 4.8),
    ((-4.8, 10.4), (-2.6, 3.0), 4.8),
    ((1.4, 10.6), (4.8, 3.6), 4.6),
    ((7.6, 10.4), (12.0, 4.2), 4.2),
    ((13.6, 9.6), (18.8, 4.6), 3.6),
)
# The bone of the wing, from the shoulder to the tip.
ARM = ((-23.0, 3.2), (-15.0, 8.0), (-5.0, 11.0), (6.0, 11.2), (16.0, 10.0), (24.6, 7.2))


class Feather:
    """A clean feather from `root` to `tip`: narrow at the quill, broad past the middle, round into a point. u goes across it from
    -1 (inner edge) to 1 (outer edge)."""

    def __init__(self, root, tip, wide, bow, z0, z1):
        self.root, self.tip = Vector((*root, z0)), Vector((*tip, z1))
        self.wide, self.bow = wide, bow
        d = self.tip - self.root
        self.side = Vector((-d.y, d.x, 0)).normalized()  # toward the tip of the wing

    def mid(self, s):
        return self.root.lerp(self.tip, s) + self.side * (self.bow * math.sin(math.pi * s))

    def half(self, s):
        rows = ((0, 0.16), (0.12, 0.34), (0.3, 0.42), (0.55, 0.5), (0.72, 0.48), (0.84, 0.39), (0.93, 0.24), (1.0, 0.02))
        for (a, w0), (b, w1) in zip(rows, rows[1:]):
            if s <= b:
                return (w0 + (w1 - w0) * (s - a) / (b - a)) * self.wide
        return 0.02

    def pt(self, s, u, lift=0.0):
        # a shallow roof with the spine on top, and each feather tilted so that it lies over the next
        return self.mid(s) + self.side * (u * self.half(s)) + Vector((0, 0, 0.55 * (1 - abs(u)) - 0.34 * u + lift))

    def body(self, q, ch, s0=0.0, s1=1.0, u0=-1.0, u1=1.0, lift=0.0, thick=0.42, n=18, across=None):
        rings = []
        for k in range(n + 1):
            s = s0 + (s1 - s0) * k / n
            us = across or [u0 + (u1 - u0) * i / 4 for i in range(5)]
            top = [self.pt(s, u, lift) for u in us]
            low = [self.pt(s, u, lift) - Vector((0, 0, thick)) for u in reversed(us)]
            rings.append([tuple(v) for v in top + low])
        q.loft(ch, FLAT, rings)

    def line(self, q, ch, u, s0, s1, r0, r1, lift=0.0, n=16):
        pipe(q, ch, [self.pt(s0 + (s1 - s0) * i / n, u, lift) for i in range(n + 1)], lambda t: r0 + (r1 - r0) * t, 7, 1)


def armor_feather(q, v):
    v.body(q, "Primary")
    v.body(q, "Accent", 0.02, 0.99, -1.14, 1.12, -0.4, 0.3)
    # the gold shaft, the gold leading edge and the tip
    v.line(q, "Gold", 0.0, 0.02, 0.9, 0.58, 0.12, 0.14)
    v.line(q, "Accent", 1.0, 0.04, 0.99, 0.3, 0.22)
    v.line(q, "Detail", -1.0, 0.06, 0.99, 0.14, 0.14)
    v.body(q, "Gold", 0.87, 1.012, -1.04, 1.04, 0.08, 0.5, 8)
    # a second plate of porcelain on the broad part, with gold under its front edge
    v.body(q, "Gold", 0.26, 0.66, 0.1, 0.8, 0.16, 0.24, 10)
    v.body(q, "Primary", 0.28, 0.64, 0.14, 0.72, 0.38, 0.3, 10)
    # three barbs engraved into the inner half, set in gold
    for k, s in enumerate((0.3, 0.46, 0.62)):
        pipe(q, "Accent", [v.pt(s, -0.08, 0.06), v.pt(s + 0.09, -0.5, 0.05), v.pt(s + 0.17, -0.9, 0.04)], lambda t: 0.19 - 0.1 * t, 6, 2)
    at = v.pt(0.08, 0.0, 0.3)
    spun(q, "Gold", at, at + Vector((0, 0, 0.55)), [(0, 0.95), (0.6, 0.85), (1, 0.45)], 14)


def vane(q, v, s0, thick, across, n=16):
    """One smooth sheet of light from `s0` to the point. It gets flat and thin toward both ends, so that the point stays clean."""
    rings = []
    for k in range(n + 1):
        s = s0 + (1 - s0) * k / n
        half = v.half(s)
        much = min(1, half / (0.3 * v.wide))
        top = [v.mid(s) + v.side * (u * half) + Vector((0, 0, (0.55 * (1 - abs(u)) - 0.34 * u) * much)) for u in across]
        low = [p - Vector((0, 0, thick * much + 0.02)) for p in reversed(top)]
        rings.append([tuple(p) for p in top + low])
    q.loft("Glow", FLAT, rings)


def light_feather(q, v):
    """One smooth vane that ends in a point, and a thin quill up its middle."""
    # close together at the quill and the rim, where the light changes fastest
    vane(q, v, 0.02, 0.3, (-1.0, -0.84, -0.52, -0.16, 0.0, 0.16, 0.52, 0.84, 1.0))
    v.line(q, "Glow", 0.0, 0.0, 0.94, 0.24, 0.05, 0.1)


class Down(Feather):
    """A small loose feather: a bare quill, and a slim vane that starts above its end."""

    def half(self, s):
        x = min(1, max(0, (s - 0.2) / 0.8))
        rows = ((0, 0.05), (0.15, 0.36), (0.4, 0.5), (0.6, 0.45), (0.8, 0.28), (1.0, 0.02))
        for (a, w0), (b, w1) in zip(rows, rows[1:]):
            if x <= b:
                return (w0 + (w1 - w0) * (x - a) / (b - a)) * self.wide
        return 0.02


def shell_(q, a, b, wa, wb, z, first):
    """A plate of porcelain armor along one stretch of the bone: domed, with a gold rim at its outer end."""
    a, b = Vector((*a, z)), Vector((*b, z))
    d = (b - a).normalized()
    side = Vector((-d.y, d.x, 0))
    a, b = a - d * (0.3 if first else 1.2), b + d * 0.5
    section_ = ((-0.62, -0.3), (-0.55, 0.28), (-0.3, 0.72), (0.0, 0.9), (0.3, 0.72), (0.52, 0.28), (0.56, -0.3))

    def ring(s, grow=0.0):
        at = a.lerp(b, s)
        w = (wa + (wb - wa) * s) * (1 + grow) * (0.88 + 0.12 * math.sin(math.pi * min(1, s * 1.1)))
        return [tuple(at + side * (x * w) + Vector((0, 0, y * w * 0.44 + 0.05 * s))) for x, y in section_]

    q.loft("Primary", FLAT, [ring(s) for s in (0, 0.2, 0.45, 0.7, 0.9, 1.0)])
    q.loft("Gold", FLAT, [ring(s, g) for s, g in ((0.86, 0.02), (0.89, 0.12), (0.99, 0.12), (1.03, 0.0))])
    q.loft("Accent", FLAT, [ring(s, g) for s, g in ((0.08, 0.0), (0.1, 0.07), (0.15, 0.07), (0.17, 0.0))])
    # two curved lines of gold engraved down the flanks
    for i, j in ((1, 2), (5, 4)):
        pipe(q, "Accent", [Vector(ring(s)[k]) + Vector((0, 0, 0.06)) for s, k in ((0.2, i), (0.36, j), (0.6, j), (0.8, i))], 0.17, 6, 3)
    # a raised crest of gold and two studs
    pipe(
        q,
        "Gold",
        [Vector(ring(s)[3]) + Vector((0, 0, 0.1)) for s in (0.2, 0.4, 0.6, 0.82)],
        lambda t: 0.16 + 0.24 * math.sin(math.pi * t),
        6,
        3,
    )
    for k in (1, 5):
        at = Vector(ring(0.5)[k])
        spun(q, "Detail", at, at + Vector((0, 0, 0.45)), [(0, 0.38), (0.6, 0.34), (1, 0.18)], 8)


def rosette(q, at, r, petals=8):
    """A gold medallion with a light in it."""
    at = Vector(at)
    spun(q, "Gold", at - Vector((0, 0, 0.5)), at + Vector((0, 0, 0.5)), [(0, r * 0.8), (0.25, r), (0.8, r * 0.95), (1, r * 0.72)], 28)
    spun(q, "Glow", at + Vector((0, 0, 0.45)), at + Vector((0, 0, 0.95)), [(0, r * 0.45), (0.6, r * 0.38), (1, r * 0.15)], 18)
    for i in range(petals):
        a = TAU * i / petals
        o = Vector((math.cos(a), math.sin(a), 0))
        q.bent(
            "Primary",
            [at + o * r * 0.55 + Vector((0, 0, 0.55)), at + o * r * 0.95 + Vector((0, 0, 0.6)), at + o * r * 1.3 + Vector((0, 0, 0.25))],
            [r * 0.3, r * 0.34, 0.06],
            0.22,
            o.cross(Vector(Z)),
        )


def build():
    b = Remake("GodWing", (60, 30, 10), PAINTS, MESHES)
    p = b.main

    # ---- the root: a white and gold saddle on the cube, and a hinge as thick as a pillar
    face_ = frame((-30, 1.0, 0), (0, 1, 0), (0, 0, 1))
    p.slab("Primary", face_, box(-9.0, -5.0, 9.0, 5.0, 3.0), 1.5, 0.45)
    p.slab("Gold", face_ @ Matrix.Translation((0, 0, 1.4)), box(-7.6, -3.8, 7.6, 3.8, 2.4), 0.6, 0.18)
    for y in (-8.0, 8.0):
        for z in (-2.2, 2.2):
            p.bolt(face_, y, z, 1.5, 0.5, "Detail")
    for z, up in ((2.4, 1), (-3.8, -1)):
        f = frame((0, 0, z), X, Y)
        outline = [(-28.8, -5.6), (-24.6, -4.8), (-20.4, -0.8), (-19.4, 3.2), (-20.6, 6.6), (-24.6, 9.2), (-28.8, 9.6)]
        p.slab("Primary", f, outline, 1.4, 0.4)
        top = z + 1.4 if up > 0 else z
        pipe(p, "Gold", [(x, y, top) for x, y in outline], 0.34, 8, 1)
    spun(
        p,
        "Gold",
        (PIVOT.x, PIVOT.y, -4.0),
        (PIVOT.x, PIVOT.y, 4.0),
        [(0, 1.6), (0.08, 2.0), (0.18, 1.5), (0.82, 1.5), (0.92, 2.0), (1, 1.6)],
        24,
    )
    rosette(p, (PIVOT.x, PIVOT.y, 4.0), 2.6)

    # ---- the bone: a spar of gold under four great shells of porcelain, and a bright rod along the front
    pipe(p, "Hardware", [(x, y - 0.3, 1.0) for x, y in ARM], lambda t: 1.3 - 0.8 * t, 10, 3)
    widths = (6.6, 6.0, 5.3, 4.4, 3.6, 2.4)
    for i in range(len(ARM) - 1):
        shell_(p, ARM[i], ARM[i + 1], widths[i], widths[i + 1], 1.7 + 0.04 * i, i == 0)
    # short coverts of porcelain over the quills of the long feathers, each with a gold edge
    for i, (root_, tip_, wide) in enumerate(COVERTS):
        v = Feather(root_, tip_, wide, 0.35, 1.9 + 0.05 * i, 1.35 + 0.08 * i)
        v.body(p, "Primary", n=12)
        v.body(p, "Gold", 0.02, 0.98, -1.16, 1.14, -0.4, 0.28, 12)
        v.line(p, "Gold", 0.0, 0.1, 0.82, 0.32, 0.08, 0.1)
    front = [(x - 0.9 if i < 2 else x, y + (widths[i] * 0.6 + 0.3), 1.4) for i, (x, y) in enumerate(ARM)]
    pipe(p, "Gold", front, lambda t: 0.56 - 0.34 * t, 8, 4)
    spun(p, "Gold", (24.6, 7.2, 1.7), (29.0, 5.6, 1.2), [(0, 1.0), (0.3, 0.9), (0.6, 0.5), (1, 0.04)], 12)
    rosette(p, (ARM[2][0], ARM[2][1] - 0.2, 4.0), 2.5)

    # ---- the halo that holds the mech up: a round mouth of light behind the shoulder, with vanes of gold
    cx, cy = -23.6, -6.4
    prof = [(1.6, 2.9), (1.6, 3.5), (0.4, 4.1), (-1.4, 3.8), (-1.4, 2.9)]
    mouth = b.node("keepmouth")
    mouth.loft(
        "Gold",
        FLAT,
        [[(cx + math.cos(TAU * i / 32) * r, cy + math.sin(TAU * i / 32) * r, z) for i in range(32)] for z, r in prof + prof[:1]],
        False,
    )
    prof = [(2.0, 3.05), (2.0, 3.35), (1.55, 3.4), (1.55, 3.0)]
    p.loft(
        "Primary",
        FLAT,
        [[(cx + math.cos(TAU * i / 32) * r, cy + math.sin(TAU * i / 32) * r, z) for i in range(32)] for z, r in prof + prof[:1]],
        False,
    )
    spun(p, "Glow", (cx, cy, -0.9), (cx, cy, -0.4), [(0, 2.8), (1, 2.8)], 32)
    for i in range(8):
        a = TAU * i / 8
        o = Vector((math.cos(a), math.sin(a), 0))
        p.bent(
            "Gold",
            [Vector((cx, cy, 0.6)) + o * 0.6, Vector((cx, cy, 0.3)) + o * 2.9],
            [0.5, 0.95],
            0.22,
            o.cross(Vector(Z)) + Vector((0, 0, 0.55)),
        )
        p.bolt(frame((cx + o.x * 3.75, cy + o.y * 3.75, 1.0), X, Y), 0, 0, 0, 0.26, "Detail")
    spun(p, "Gold", (cx, cy, -0.6), (cx, cy, 2.0), [(0, 1.0), (0.6, 0.85), (1, 0.2)], 14)
    p.bent("Primary", [(cx - 0.4, cy + 3.2, 0.3), (PIVOT.x - 0.6, PIVOT.y - 1.0, 0.6)], [2.4, 2.8], 1.2, (1, 0, 0))
    p.piston(Vector((-28.4, -5.2, -2.6)), Vector((cx - 2.6, cy - 1.2, -0.6)), 0.7, 0.4)
    b.spots["halo"] = [cx, cy, -1.4]

    # ---- the two tiers of feathers, each a fan that turns about the shoulder
    a_ = b.node("fanA", tuple(PIVOT))
    light = b.node("fanB", tuple(PIVOT), soft=0)
    with a_.placed(Matrix.Translation(-PIVOT)):
        for i, (root, tip, wide, bow) in enumerate(ARMOR):
            armor_feather(a_, Feather(root, tip, wide, bow, 0.2 + 0.1 * i, -0.2 + 0.16 * i))
    with light.placed(Matrix.Translation(-PIVOT)):
        for i, (root, tip, wide, bow) in enumerate(LIGHT):
            light_feather(light, Feather(root, tip, wide, bow, *light_height(i)))
    # the loose ones only show close up: their quill sticks out bare under the vane
    fall = b.node("fallB", tuple(PIVOT), soft=0, ornament=True)
    with fall.placed(Matrix.Translation(-PIVOT)):
        for i, (root, tip, wide, bow) in enumerate(FALL):
            v = Down(root, tip, wide, bow, *light_height(len(LIGHT) + i))
            vane(fall, v, 0.2, 0.2, (-1.0, -0.6, -0.16, 0.0, 0.16, 0.6, 1.0), 10)
            v.line(fall, "Glow", 0.0, -0.06, 0.82, 0.13, 0.05, 0.06)
    b.spots["light"] = [[[*root, -2.4], [*tip, -2.7 + 0.2 * i], wide, bow] for i, (root, tip, wide, bow) in enumerate(LIGHT)]
    b.spots["tips"] = [[*tip, -2.4 + 0.2 * i] for i, (_, tip, _, _) in enumerate(LIGHT)]
    b.shine = dict(Primary=(0.1, 0.46), Accent=(0.9, 0.44), Gold=(0.9, 0.42), Hardware=(0.8, 0.42), Detail=(0.8, 0.36))
    return b
