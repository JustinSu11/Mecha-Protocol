"""Extinction wing, "Ashfall". One great wing of forged feathers: heavy blades that sweep back like a bird of prey's, lie on each
other like roof tiles and float. A river of lava under a cracked black crust runs between them and the armored arm of the wing.
The mech is at -x."""

from kit.remake import *  # noqa: F403
from kit.specials import meshes

GRADE = "Extinction"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = dict(Primary="#282226", Secondary="#470c04", Accent="#d09a4c", Hardware="#141012", Detail="#9d968e", Rock="#1d1719")
GLOW = "#ffa860"
# The long feathers float as one group: their painted metal in one mesh, their trim in another and their lava in a third, so
# that the light in them moves with them and stays light.
MESHES = {
    "Primary.HaloA": [("blade*", ("Primary", "Secondary"))],
    "Hardware.HaloA": [("blade*", ("Accent", "Hardware", "Detail"))],
    "Glow.HaloB": [("blade*", ("Glow",))],
    "Primary": [("*", ("Primary", "Secondary", "Rock"))],
    "Hardware": [("*", ("Accent", "Hardware", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
PLAIN = 11000

# The lava river, from the furnace to the wingtip: x, y, z and half width.
RIVER = (
    (-21.6, 4.4, 0.5, 1.9),
    (-15.0, 6.0, 0.6, 1.75),
    (-8.0, 7.4, 0.8, 1.6),
    (-1.0, 8.7, 0.9, 1.5),
    (5.0, 9.4, 1.0, 1.35),
    (11.0, 9.2, 1.1, 1.15),
    (16.5, 8.4, 1.2, 0.95),
    (21.0, 7.0, 1.3, 0.7),
)
# The long flight feathers from root to tip: where each starts, where it ends and how wide it is.
BLADES = (
    ((-18.0, 4.0), (-19.6, -9.6), 7.6),
    ((-12.6, 4.6), (-13.2, -11.0), 7.8),
    ((-7.2, 5.4), (-6.2, -12.2), 8.0),
    ((-1.8, 6.2), (1.2, -13.4), 8.0),
    ((2.8, 6.8), (9.6, -14.4), 7.6),
    ((6.0, 7.0), (18.4, -13.2), 7.0),
    ((7.6, 7.6), (26.0, -8.8), 6.4),
    ((8.4, 8.4), (29.6, -2.6), 5.8),
    ((6.0, 9.4), (30.0, 6.6), 5.6),
)
# The shorter covert feathers that lie over the roots of the long ones: rounded and plain, so that the long ones stand out.
COVERTS = (
    ((-18.4, 3.0), (-19.0, -3.8), 5.6),
    ((-13.8, 3.9), (-14.2, -3.9), 5.6),
    ((-9.2, 4.8), (-8.8, -3.4), 5.6),
    ((-4.6, 5.7), (-3.4, -2.8), 5.6),
    ((0.0, 6.4), (2.4, -2.2), 5.6),
    ((4.6, 6.7), (8.4, -1.6), 5.4),
    ((8.8, 6.6), (14.6, -0.8), 5.0),
    ((12.6, 6.3), (20.4, 0.4), 4.4),
    ((15.8, 6.2), (25.2, 2.4), 3.6),
)
# The armored arm ahead of the river: overlapping scales that run out along the leading edge.
ARM = (
    ((-22.0, 9.6), (-11.4, 12.0), 5.0),
    ((-14.0, 10.8), (-3.2, 13.0), 4.9),
    ((-5.8, 12.0), (5.0, 13.4), 4.7),
    ((2.4, 12.4), (12.4, 12.6), 4.3),
    ((10.0, 11.8), (19.2, 10.8), 3.8),
    ((16.4, 10.0), (23.6, 8.0), 3.0),
)


def river(x):
    """y, z and half width of the river at x."""
    x = min(max(x, RIVER[0][0]), RIVER[-1][0])
    for a, b in zip(RIVER, RIVER[1:]):
        if x <= b[0]:
            t = (x - a[0]) / (b[0] - a[0])
            return [i + (j - i) * t for i, j in zip(a[1:], b[1:])]


def glow_shade(point, facing):
    """Lava: white-yellow veins through orange, with a deep red crust in between."""

    def shown(at):
        vein = 0.5 + 0.7 * noise.noise(at * 0.6) + 0.45 * noise.noise(at * 1.7)
        steps = ((0.55, 0.02, 0.0), (0.92, 0.16, 0.0), (1.0, 0.42, 0.01), (1.0, 0.68, 0.06), (1.0, 0.95, 0.45))
        return steps, vein * 1.15 - 0.08

    return lit(GLOW, shown)(point, facing)


SHADES = {"Glow": glow_shade}


class Vane:
    """A forged feather from `root` to `tip`. u goes across it from the inner edge (-1) to the cutting edge (1), which curves in
    to the point, and s goes along it. The inner edge is raised, so that it lies over the feather before it like a roof tile."""

    def __init__(self, root, tip, wide, thick, roll, point=1.0):
        self.point = point
        self.root, self.tip = Vector(root), Vector(tip)
        self.long = (self.tip - self.root).length
        self.d = (self.tip - self.root) / self.long
        side = Vector((-self.d.y, self.d.x, 0)).normalized()
        up = self.d.cross(side).normalized()
        if up.z < 0:
            up = -up
        self.side = side * math.cos(roll) - up * math.sin(roll)
        self.up = up * math.cos(roll) + side * math.sin(roll)
        self.half, self.thick = wide / 2, thick

    def edges(self, s):
        start = 0.66 + 0.34 * min(1, s * 4)
        # `point` 1 is a sharp flight feather, 0 a rounded one
        k = self.point
        from_ = 0.82 - 0.24 * k
        outer = start * (1 - (0.45 + 0.27 * k) * max(0, (s - from_ - 0.06) / (0.94 - from_)) ** 2)
        inner = -start * (1 - (0.55 + 0.71 * k) * max(0, (s - from_) / (1 - from_)) ** (2.2 - 0.85 * k))
        return inner * self.half, max(outer, inner + 0.03) * self.half

    def t(self, s):
        return self.thick * (1 - 0.5 * s)

    def at(self, s, u, h=0.0):
        """u from 0 (inner edge) to 1 (cutting edge), h in studs above the middle."""
        a, b = self.edges(s)
        return self.root + self.d * (s * self.long) + self.side * (a + (b - a) * u) + self.up * h

    def loft(self, q, ch, s0, s1, section, n=10, lift=0.0):
        rings = []
        for k in range(n + 1):
            s = s0 + (s1 - s0) * k / n
            rings.append([tuple(self.at(s, u, lift + v * self.t(s))) for u, v in section])
        q.loft(ch, FLAT, rings)


BODY = ((0.02, 0.0), (0.07, 0.3), (0.40, 0.42), (0.5, 0.5), (0.60, 0.42), (0.80, 0.34), (0.82, -0.3), (0.08, -0.32))
BEVEL = ((0.80, 0.34), (1.0, 0.0), (0.80, -0.3))
SPINE = ((0.39, 0.34), (0.47, 0.82), (0.53, 0.82), (0.61, 0.34))


def surface(v, u):
    """How high the upper face is at u."""
    pts = ((0.0, 0.0), (0.07, 0.3), (0.40, 0.42), (0.5, 0.5), (0.60, 0.42), (0.80, 0.34), (1.0, 0.0))
    for (a, h0), (b, h1) in zip(pts, pts[1:]):
        if u <= b:
            return h0 + (h1 - h0) * (u - a) / (b - a)
    return 0.0


def skin(v, s, u, off=0.0):
    return v.at(s, u, surface(v, u) * v.t(s) + off)


def feather(q, fine, v, zones, seed, seam=True, cracks=2, plain=False):
    """One heavy blade: `zones` lists (from, to, color) along it. What goes into `fine` only shows close up."""
    rnd_ = random.Random(seed)
    for s0, s1, ch in zones:
        v.loft(q, ch, s0, s1, BODY, max(3, int((s1 - s0) * 9)))
    # the beveled cutting edge, with a worn bright rim of brass on it and a thin steel one inside
    v.loft(q, "Hardware", 0.02, 1.0, BEVEL, 10)
    pipe(q, "Accent", [v.at(0.02 + 0.98 * k / 9, 1.0, 0.02) for k in range(10)], 0.28, 4, 1)
    pipe(fine, "Detail", [v.at(0.05 + 0.93 * k / 12, 0.0, 0.04) for k in range(13)], 0.15, 6, 1)
    # the raised spine, with a brass shoe at the root and rivets
    v.loft(q, "Primary", 0.04, 0.9, SPINE, 7, 0.02)
    pipe(fine, "Accent", [skin(v, s, 0.5, v.t(s) * 0.33) for s in (0.64, 0.74, 0.84, 0.92)], lambda t: 0.2 - 0.12 * t, 6, 2)
    for s in (0.14,) if plain else (0.2, 0.44):
        for u in (0.32, 0.68):
            fine.bolt(frame(skin(v, s, u), v.side, v.d), 0, 0, 0, 0.26, "Accent")
    # a fuller ground into each half, and the band where the two metals were forged together
    for u in () if plain else (0.2, 0.8 - 0.09):
        pipe(fine, "Hardware", [skin(v, 0.1 + 0.62 * k / 8, u, -0.04) for k in range(9)], 0.17, 6, 1)
    for s0, _, _ in zones[1:]:
        pipe(
            fine,
            "Accent",
            [skin(v, s0 + (0.035 if u == 0.5 else -0.02 * abs(u - 0.5)), u, 0.04) for u in (0.02, 0.2, 0.4, 0.5, 0.6, 0.8, 0.99)],
            0.17,
            6,
            1,
        )
    # ember cracks that start at the root
    for c in range(cracks):
        u = 0.3 if c == 0 else 0.66
        pts = []
        for k in range(6):
            s = 0.05 + (0.2 + 0.22 * rnd_.random() * (k > 0)) * k / 2.6
            pts.append(skin(v, min(s, 0.55), u + rnd_.uniform(-0.09, 0.09), 0.02))
            u += rnd_.uniform(-0.03, 0.03)
        pipe(q, "Glow", pts, lambda t: 0.24 * (1 - 0.8 * t), 6, 1)
    # the light in the gap below the edge that lies over the next feather
    if seam:
        pipe(q, "Glow", [v.at(0.14 + 0.68 * k / 10, 0.035, -v.t(0.14 + 0.68 * k / 10) * 0.42 - 0.08) for k in range(11)], 0.28, 6, 1)
    # under side: a keel and three ribs
    v.loft(fine, "Hardware", 0.06, 0.7, ((0.36, -0.28), (0.45, -0.55), (0.55, -0.55), (0.64, -0.28)), 6)
    for s in (0.24, 0.42, 0.6):
        pipe(
            fine,
            "Hardware",
            [v.at(s - 0.05, 0.1, -v.t(s) * 0.33), v.at(s, 0.5, -v.t(s) * 0.5), v.at(s - 0.05, 0.8, -v.t(s) * 0.31)],
            0.22,
            6,
            1,
        )


def build():
    b = Remake("ExtinctionWing", (60, 30, 10), PAINTS, MESHES)
    b.shine = dict(Primary=(0.75, 0.36), Secondary=(0.5, 0.5), Accent=(0.9, 0.28), Hardware=(0.6, 0.45), Detail=(0.9, 0.3))
    p = b.main
    # what the plain model must not lose, and what only shows close up
    solid = b.node("keepsolid", soft=0.07)
    fine = b.node("fine", ornament=True)

    # ---- the root: a furnace block on the cube, and two jaws that hold the spar's heel on a glowing pin
    face_ = frame((-30, 1.6, 0), (0, 1, 0), (0, 0, 1))
    solid.slab("Primary", face_, box(-9.4, -5.0, 9.4, 5.0, 2.6), 1.5, 0.35)
    p.slab("Hardware", face_ @ Matrix.Translation((0, 0, 1.4)), box(-8.0, -3.8, 8.0, 3.8, 2.0), 0.6, 0.12)
    for y in (-8.3, 8.3):
        for z in (-3.0, 0.0, 3.0):
            fine.bolt(face_, y, z, 1.5, 0.55, "Accent")
    for y in (-5.4, 5.4):
        for z in (-4.2, 4.2):
            fine.bolt(face_, y, z, 1.5, 0.48, "Accent")
    jaw = [(-28.8, -6.8), (-24.6, -6.0), (-18.8, -1.4), (-17.4, 2.6), (-18.8, 6.6), (-24.6, 10.2), (-28.8, 10.8)]
    for z, up in ((3.1, 1), (-4.7, -1)):
        f = frame((0, 0, z), (1, 0, 0), (0, 1, 0))
        solid.slab("Primary", f, jaw, 1.6, 0.4)
        top = z + 1.6 if up > 0 else z
        o = up * 0.32
        spun(p, "Accent", (-20.8, 2.6, top), (-20.8, 2.6, top + o), [(0, 2.5), (0.6, 2.5), (1, 2.1)], 32)
        spun(p, "Hardware", (-20.8, 2.6, top + o * 0.8), (-20.8, 2.6, top + o * 1.2), [(0, 1.75), (1, 1.6)], 32)
        spun(p, "Glow", (-20.8, 2.6, top + o * 0.6), (-20.8, 2.6, top + o * 1.5), [(0, 1.2), (0.7, 1.1), (1, 0.6)], 24)
        for i in range(10):
            a = TAU * i / 10
            c = Vector((-20.8 + math.cos(a) * 2.12, 2.6 + math.sin(a) * 2.12, top + o * 0.7))
            spun(fine, "Detail", c, c + Vector((0, 0, o)), [(0, 0.26), (1, 0.2)], 6)
        g = frame((0, 0, top), (1, 0, 0) if up > 0 else (0, 1, 0), (0, 1, 0) if up > 0 else (1, 0, 0))
        at = lambda x, y: (x, y) if up > 0 else (y, x)
        for x, y in ((-27.6, -5.4), (-27.6, 9.4), (-25.4, -4.2), (-25.4, 8.4)):
            fine.bolt(g, *at(x, y), 0, 0.46, "Accent")
        # a raised vent with three hot slots
        for y in (-0.2, 1.8, 3.8, 5.8):
            p.slab("Glow", frame((-26.2, y - 0.3, top), (1, 0, 0), (0, up, 0)), box(-1.6, -0.34, 1.6, 0.34, 0.2), 0.14, 0.03)
            p.bent("Hardware", [(-28.0, y + 0.55, top + up * 0.28), (-24.4, y + 0.55, top + up * 0.28)], [0.62, 0.62], 0.36, (0, 1, 0))
    spun(p, "Glow", (-20.8, 2.6, -3.1), (-20.8, 2.6, 3.1), [(0, 1.7), (1, 1.7)], 28)
    for z in (-2.3, -0.8, 0.8, 2.3):
        spun(p, "Hardware", (-20.8, 2.6, z - 0.32), (-20.8, 2.6, z + 0.32), [(0, 1.75), (0.2, 2.15), (0.8, 2.15), (1, 1.75)], 28)
    for y, z in ((-4.0, 1.6), (-4.0, -2.0), (8.2, 1.6), (8.2, -2.0)):  # ash-steel rams from the block to the spar's heel
        p.piston(Vector((-28.6, y, z)), Vector((-20.6, 2.6 + (y - 2.6) * 0.34, z * 0.7)), 0.8, 0.4)

    # ---- the shoulder: two small feathers over the jaw, and a brass rim round it, so that the root is part of the wing
    for i, (root_, tip_, wide) in enumerate((((-29.0, 6.6), (-19.6, 8.6), 4.6), ((-28.4, -2.6), (-20.6, -5.2), 4.4))):
        v = Vane((*root_, 4.0), (*tip_, 3.6), wide, 1.0, 0.0, 0.5)
        feather(p, fine, v, ((0.0, 0.6, "Secondary"), (0.6, 1.0, "Primary")), 30 + i, seam=False, cracks=1, plain=True)
    rim = [(x, y, 4.75) for x, y in ((-28.6, -6.5), (-24.6, -5.7), (-19.1, -1.3), (-17.75, 2.6), (-19.1, 6.5), (-24.6, 9.9), (-28.6, 10.5))]
    pipe(p, "Accent", rim, 0.28, 8, 1)

    # ---- the river: lava from the furnace to the tip, under a crust that broke into black slabs
    xs = [RIVER[0][0] + (RIVER[-1][0] - RIVER[0][0]) * k / 30 for k in range(31)]
    bed = []
    for x in xs:
        y, z, half = river(x)
        bed.append(
            [(x, y - half, z - 0.2), (x, y - half * 0.7, z + 0.25), (x, y + half * 0.7, z + 0.25), (x, y + half, z - 0.2), (x, y, z - 0.75)]
        )
    p.loft("Glow", FLAT, bed)
    for side in (-1, 1):  # the two black banks
        pipe(p, "Hardware", [(x, river(x)[0] + side * (river(x)[2] + 0.25), river(x)[1] - 0.15) for x in xs], lambda t: 0.6 - 0.3 * t, 8, 1)
    pipe(
        p,
        "Accent",
        [(x, river(x)[0] + river(x)[2] + 0.72 - 0.2 * (x + 22) / 43, river(x)[1] - 0.2) for x in xs],
        lambda t: 0.26 - 0.1 * t,
        6,
        1,
    )
    crust = random.Random(9)
    cols, x = [], RIVER[0][0] + 0.6
    while x < 20.4:
        cols.append([x + crust.uniform(-0.55, 0.55) for _ in range(3)])
        x += crust.uniform(1.7, 2.7)
    mids = [crust.uniform(-0.35, 0.35) for _ in cols]
    for i, (a, c) in enumerate(zip(cols, cols[1:])):
        for lane in (0, 1):
            if crust.random() < 0.12:
                continue
            quad = []
            for col, m, end in ((a, mids[i], lane), (c, mids[i + 1], lane), (c, mids[i + 1], lane + 1), (a, mids[i], lane + 1)):
                x = col[end]
                y, z, half = river(x)
                quad.append(Vector((x, y + half * (-0.85, m, 0.85)[end], z + 0.3)))
            mid = sum(quad, Vector()) / 4
            gap = crust.uniform(0.76, 0.88)
            lean = Vector((0, 0, crust.uniform(0.0, 0.3)))
            low = [mid + (q - mid) * gap for q in quad]
            top = [mid + (q - mid) * gap * 0.72 + Vector((0, 0, 0.34)) + lean for q in quad]
            solid.loft("Rock", FLAT, [[tuple(q) for q in low], [tuple(q) for q in top]])

    # ---- the arm: heavy scales along the leading edge, each over the root of the next, each smaller
    for i, (root_, tip_, wide) in enumerate(ARM):
        z = 0.9 + 0.12 * i - 0.04 * i
        v = Vane((*root_, z + 0.55), (*tip_, z - 0.05), wide, 2.3 - 0.22 * i, 0.06)
        feather(p, fine, v, ((0.0, 0.62, "Primary"), (0.62, 1.0, "Secondary" if i % 2 else "Primary")), 40 + i, seam=False, cracks=1)
        # a brass-cheeked knuckle where the next scale starts
        at = v.at(0.1, 0.5, v.t(0.1) * 0.55)
        spun(p, "Hardware", at - v.up * 0.3, at + v.up * 0.45, [(0, 1.15 - 0.1 * i), (0.7, 1.05 - 0.1 * i), (1, 0.8 - 0.08 * i)], 16)
        spun(p, "Glow", at + v.up * 0.4, at + v.up * 0.62, [(0, 0.5 - 0.04 * i), (1, 0.3 - 0.03 * i)], 14)

    # ---- the covert feathers: a second, shorter row over the roots of the long ones
    for i, (root_, tip_, wide) in enumerate(COVERTS):
        z = 0.55 + 0.05 * i
        v = Vane((*root_, z + 0.85), (*tip_, z + 0.35), wide, 1.25 - 0.04 * i, 0.11)
        v.point = 0.1
        feather(p, fine, v, ((0.0, 0.72, "Secondary"), (0.72, 1.0, "Primary")), 60 + i, seam=True, cracks=0, plain=True)

    # ---- the long feathers, in two groups that float
    for i, (root_, tip_, wide) in enumerate(BLADES):
        q = next((part for n, part, _, _ in b.nodes if n == "blade"), None) or b.node("blade")
        z = -1.0 + 0.09 * i
        v = Vane((*root_, z), (*tip_, z + 0.1 + 0.08 * i), wide, 1.55 - 0.05 * i, 0.12)
        v.point = min(1.0, max(0.25, (i - 1) / 5))
        small = next((part for n, part, _, _ in b.nodes if n == "bladefine"), None) or b.node("bladefine", ornament=True)
        feather(q, small, v, ((0.0, 0.64, "Primary"), (0.64, 1.0, "Secondary")), 80 + i, seam=True, cracks=2)
        b.spots.setdefault("feathers", []).append([list(v.at(0.95, 0.5)), list(v.at(0.6, 0.05)), "blade"])

    # ---- the tip of the river: a claw that lets the lava out
    y, z, _ = river(21.0)
    spun(p, "Hardware", (20.4, y + 0.15, z), (22.6, y - 0.6, z), [(0, 1.0), (0.35, 1.2), (0.8, 0.8), (1, 0.6)], 14)
    spun(p, "Glow", (22.5, y - 0.56, z), (23.6, y - 0.95, z), [(0, 0.55), (0.6, 0.4), (1, 0.08)], 12)

    # ---- two lift vents under the wing: bronze throats that open downward, with fire inside
    for x, r in ((-13.6, 2.5), (1.0, 2.1)):
        c = Vector((x, river(x)[0], river(x)[1] - 1.0))
        zz = lambda ch, prof, c=c, r=r: p.loft(
            ch,
            FLAT,
            [
                [tuple(c + Vector((math.cos(TAU * i / 32) * pr * r, math.sin(TAU * i / 32) * pr * r, z))) for i in range(32)]
                for z, pr in prof + prof[:1]
            ],
            False,
        )
        zz("Primary", [(0.4, 0.6), (0.4, 1.1), (-1.2, 1.25), (-2.2, 1.05), (-2.2, 0.82)])
        zz("Accent", [(-1.7, 1.1), (-1.7, 1.32), (-2.35, 1.2), (-2.35, 1.0)])
        spun(p, "Glow", c + Vector((0, 0, -1.3)), c + Vector((0, 0, -1.55)), [(0, r * 0.84), (1, r * 0.84)], 32)
        for k in (-0.4, 0.05, 0.5):
            h = math.sqrt(1 - k * k) * r * 0.86
            p.bent("Hardware", [c + Vector((-h, k * r, -1.95)), c + Vector((h, k * r, -1.95))], [0.34, 0.34], 0.3, (0, 1, 0))
        b.spots.setdefault("vents", []).append([c.x, c.y, c.z - 2.4, r])
    b.spots["spar"] = [[x, river(x)[0], river(x)[1] + 0.3] for x in xs[::3]]
    return b
