"""God thruster, "Wings of Light", Seraph. A slim ivory and gold rocket engine from whose nozzle two wings of pure light unfold.
The mech is at +y, the exhaust goes to -y. The wings are the two moving groups and breathe"""

from mathutils.kdtree import KDTree

from kit.remake import *  # noqa: F403
from kit.remake import coded_neon, linear

GRADE = "God"
PAINTS = dict(
    Primary="#e6dcc4",
    Secondary="#16307c",
    Accent="#c98a18",
    Hardware="#171a2c",
    Detail="#8f8674",
    Gold="#f0b23a",
    Copper="#b5661e",
    Ivory="#f4ead0",
)
MESHES = {
    "Glow.HaloA": [("wing_r*", None)],
    "Glow.HaloB": [("wing_l*", None)],
    "Glow": [("*", ("Glow",))],
    "Primary": [("*", ("Primary", "Ivory", "Detail"))],
    "Accent": [("*", ("Accent", "Gold", "Copper"))],
    "Secondary": [("*", ("Secondary", "Hardware"))],
}
# The glowing meshes are white, and `SHADES` gives each of their points its color.
GLOW = "#ffffff"
PLAIN = 9000

# The wings: the hinge lies this far from the axis, the wing's plane leans this far up, and its drawing is stretched this much.
LEAN = math.radians(60)
HINGE = (2.55, 1.2)
SPAN = 1.22
# How much slimmer the engine is than it was drawn.
SLIM = 0.85
# Every point of the wings and its color by day, filled while they are built.
PAINTED = []


def seen(color):
    """What Neon has to be given so that it shows about this color: it shows 2.6 times what is over 55."""
    return tuple(linear(coded_neon(color)))


# Colors by day: the gold of a spine, and for each row the middle and the edge of its feathers at the root and at the tip.
SPINE = (0.86, 0.50, 0.04)
ROWS = [
    ((1.0, 0.90, 0.66), (0.80, 0.66, 0.42), (0.62, 0.84, 1.0), (0.22, 0.46, 0.96)),
    ((1.0, 0.82, 0.46), (0.80, 0.56, 0.18), (1.0, 0.95, 0.80), (0.62, 0.66, 0.78)),
    ((1.0, 0.94, 0.78), (0.86, 0.64, 0.26), (1.0, 0.88, 0.58), (0.84, 0.58, 0.18)),
]


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


class Wing:
    """One wing: `s` is the way out from the axis in the plane of the wing, `y` runs along the engine and `h` stands off the plane."""

    def __init__(self, b, side, name):
        self.side = side
        self.out = Vector((side * math.cos(LEAN), 0, math.sin(LEAN)))
        self.up = Vector((-side * math.sin(LEAN), 0, math.cos(LEAN)))
        self.at = Vector((side * HINGE[0], 0, 0)) + yv(HINGE[1])
        self.q = b.node(name, tuple(self.at), None, 0)

    def point(self, s, y, h=0.0):
        return self.out * ((s - 2.6) * SPAN) + Vector((self.side * HINGE[0], y, 0)) + self.up * h - self.at

    def keep(self, at, color):
        PAINTED.append((at + self.at, color))

    def feather(self, root, tip, bend, wide, h, row):
        """A thin curved blade with a raised gold spine. It leaves its root along `bend` and gets thin and pointed at its tip."""
        n = 11
        r0, r1 = Vector((root[0], root[1], 0)), Vector((tip[0], tip[1], 0))
        mid = (r0 + r1) / 2 + Vector((bend, 0, 0))
        line = [r0 * (1 - t) ** 2 + mid * 2 * t * (1 - t) + r1 * t**2 for t in [i / n for i in range(n + 1)]]
        cross = [-1, -0.62, -0.17, 0, 0.17, 0.62, 1, 0.55, 0, -0.55]
        rings = []
        mid0, edge0, mid1, edge1 = ROWS[row]
        for i, c in enumerate(line):
            t = i / n
            d = (line[min(i + 1, n)] - line[max(i - 1, 0)]).normalized()
            across_ = Vector((-d.y, d.x, 0))
            if across_.x < 0:
                across_ = -across_
            w = wide / 2 * SPAN * 0.92 * min(1, 0.55 + t * 2.2) * (1 - max(0, (t - 0.62) / 0.38) ** 2 * 0.9)
            ring = []
            for k, u in enumerate(cross):
                under = k > 6
                high = h - 0.2 * u * u * min(1, t * 3) + (0.0 if under else 0.04)
                if under:
                    high -= 0.07 if u == 0 else 0.03
                elif u == 0:
                    high += 0.14 * (1 - t * 0.7)
                elif abs(u) < 0.2:
                    high += 0.06 * (1 - t * 0.7)
                p = c + across_ * u * w
                at = self.point(p.x, p.y, high)
                ring.append(tuple(at))
                body = mix(mid0, mid1, min(1, max(0, t * 1.25 - 0.2)))
                rim = mix(edge0, edge1, min(1, max(0, t * 1.25 - 0.2)))
                if abs(u) < 0.2 and not under and t < 0.86:
                    color = SPINE
                else:
                    color = mix(body, rim, min(1, max(0, (abs(u) - 0.3) / 0.6)))
                self.keep(at, color)
            rings.append(ring)
        self.q.loft("Glow", FLAT, rings)

    def bar(self, points, radii, color, sides=8):
        """A tapered round bar, such as the bone along the front edge."""
        path = self.q.horn("Glow", [self.point(*p) for p in points], radii, sides)
        rmax = max(radii)
        for c in path:
            for dx in (-rmax, 0, rmax):
                self.keep(c + Vector((dx, 0, 0)), color)
                self.keep(c + Vector((0, 0, dx)), color)

    def build(self):
        # the long flight feathers: root, tip, how far they bow out, width
        long = [
            ((6.55, -0.6), (7.45, -8.6), 0.55, 1.15),
            ((6.15, 0.2), (6.75, -9.95), 0.55, 1.3),
            ((5.55, 0.8), (5.65, -9.55), 0.45, 1.35),
            ((4.95, 1.2), (4.8, -8.3), 0.4, 1.3),
            ((4.35, 1.3), (4.2, -6.9), 0.35, 1.2),
            ((3.7, 1.3), (3.75, -5.4), 0.25, 1.1),
        ]
        for i, (r, t, bend, w) in enumerate(long):
            self.feather(r, t, bend, w, 0.09 * i, 0)
        second = [
            ((6.6, -0.6), (7.15, -5.0), 0.3, 1.05),
            ((6.05, 0.4), (6.35, -4.8), 0.3, 1.15),
            ((5.35, 1.0), (5.55, -4.0), 0.25, 1.15),
            ((4.65, 1.4), (4.75, -3.0), 0.2, 1.1),
            ((3.95, 1.5), (4.0, -2.2), 0.15, 1.05),
            ((3.3, 1.5), (3.45, -1.3), 0.1, 0.95),
        ]
        for i, (r, t, bend, w) in enumerate(second):
            self.feather(r, t, bend, w, 0.55 + 0.07 * i, 1)
        short = [
            ((6.5, -0.2), (6.9, -2.3), 0.15, 0.85),
            ((5.9, 0.9), (6.2, -1.7), 0.15, 0.95),
            ((5.1, 1.55), (5.35, -0.9), 0.12, 0.95),
            ((4.3, 1.9), (4.5, -0.3), 0.1, 0.9),
            ((3.45, 1.9), (3.65, 0.1), 0.08, 0.85),
        ]
        for i, (r, t, bend, w) in enumerate(short):
            self.feather(r, t, bend, w, 1.0 + 0.06 * i, 2)
        # the gold arm along the front edge, with its wrist
        arm = [(2.6, 1.2, 0.3), (3.4, 2.1, 1.05), (4.6, 2.25, 1.15), (5.8, 1.45, 1.1), (6.55, 0.2, 0.9), (6.95, -1.5, 0.5)]
        self.bar(arm, [0.45, 0.42, 0.36, 0.34, 0.24, 0.1], SPINE)
        self.bar([(5.8, 1.45, 1.1), (6.2, 2.2, 1.15), (6.3, 2.9, 1.0)], [0.26, 0.17, 0.04], SPINE)
        self.bar([(2.6, 1.2, -0.05), (2.6, 1.2, 0.75)], [0.62, 0.5], (0.95, 0.66, 0.14), 10)


def nozzle_glow(at, _normal):
    """White gold deep in the throat, gold further out and pale blue at the lip."""
    t = min(1, max(0, (0.6 - at.y) / 4.6))
    steps = [(0.96, 0.84, 0.52), (0.92, 0.56, 0.10), (0.22, 0.44, 0.92)]
    way = t * 2
    i = min(int(way), 1)
    return tuple(min(1, c) for c in seen(mix(steps[i], steps[i + 1], way - i)))


TREE = []


def wing_glow(at, _normal):
    if not TREE:
        tree = KDTree(len(PAINTED))
        for i, (point, _) in enumerate(PAINTED):
            tree.insert(point, i)
        tree.balance()
        TREE.append(tree)
    _, i, _ = TREE[0].find(at)
    return seen(PAINTED[i][1])


SHADES = {"Glow": nozzle_glow, "Glow.HaloA": wing_glow, "Glow.HaloB": wing_glow}


def build():
    PAINTED.clear()
    TREE.clear()
    b = Remake("GodThruster", (12, 20, 12), PAINTS, MESHES)
    p = b.main
    fine = b.node("fine", soft=0.03, ornament=True)

    def ring_(q, ch, y, R, r, n=40):
        """A round pipe in a ring around the axis."""
        pipe(q, ch, [across(TAU * i / n)[0] * R + yv(y) for i in range(n + 1)], r, 8, 1)

    # the mounting plate: ivory with a gold rim, a blue field and a ring of bolts
    spun(p, "Ivory", yv(9.85), yv(9.25), [(0, 3.3), (0.25, 3.75), (0.8, 3.75), (1, 3.45)], 16)
    hoop(p, "Gold", 9.05, 9.5, 3.35, 3.95, 0.14, 48)
    spun(p, "Secondary", yv(9.3), yv(8.95), [(0, 3.0), (1, 2.8)], 32)
    boltring(fine, yv(8.95), Vector(X), Vector(Z), 2.35, 12, 0.22, 0.1, "Gold")
    # its face against the mech: a blue field, a gold ring and a locating boss
    spun(p, "Secondary", yv(9.8), yv(9.95), [(0, 2.9), (1, 2.8)], 32)
    ring_(p, "Gold", 9.9, 2.95, 0.08)
    spun(p, "Gold", yv(9.9), yv(10.0), [(0, 1.1), (0.6, 1.0), (1, 0.6)], 16)
    # the gimbal: a dark ball joint, four crossed gold struts and two actuators hold the engine
    spun(p, "Hardware", yv(9.0), yv(7.2), [(0, 1.3), (0.2, 1.0), (0.5, 0.75), (0.8, 1.2), (1, 1.45)], 20)
    hoop(p, "Gold", 7.9, 8.3, 0.7, 1.15, 0.1, 24)
    hoop(p, "Ivory", 6.85, 7.45, 1.7, 2.55, 0.18, 36)
    for i in range(4):
        a = TAU * i / 4 + TAU / 8
        for d in (-0.42, 0.42):
            u, v = across(a + d)[0] * 2.85, across(a - d * 0.2)[0] * 2.25
            pipe(p, "Gold", [u + yv(9.1), v + yv(7.3)], 0.19, 8, 1)
        for u, y in ((across(a + 0.42)[0] * 2.85, 9.05), (across(a - 0.42)[0] * 2.85, 9.05)):
            spun(fine, "Detail", u + yv(y + 0.2), u + yv(y - 0.35), [(0, 0.34), (1, 0.26)], 8)
    for a in (0, math.pi):
        e, _ = across(a)
        p.piston(e * 3.15 + yv(9.0), e * 2.35 + yv(5.9), 0.34)
    # the injector head: an ivory dome with gold bands
    spun(p, "Ivory", yv(7.1), yv(5.0), [(0, 1.3), (0.2, 2.1), (0.5, 2.55), (1, 2.7)], 36)
    hoop(p, "Gold", 5.0, 5.45, 2.4, 2.95, 0.12, 44)
    hoop(p, "Secondary", 5.9, 6.3, 2.1, 2.62, 0.08, 40)
    # the turbopump across the top: a drum with a gold snail housing at one end and a blue cap at the other
    A, B_ = Vector((-2.0, 6.25, 3.3)), Vector((2.0, 6.25, 3.3))
    spun(p, "Ivory", A, B_, [(0, 0.5), (0.08, 0.95), (0.3, 1.0), (0.34, 0.78), (0.66, 0.78), (0.7, 1.0), (0.92, 0.95), (1, 0.5)], 24)
    for x in (-1.45, 1.45):
        spun(p, "Gold", Vector((x - 0.22, 6.25, 3.3)), Vector((x + 0.22, 6.25, 3.3)), [(0, 1.05), (0.5, 1.2), (1, 1.05)], 24)
    spun(p, "Secondary", Vector((-0.55, 6.25, 3.3)), Vector((0.55, 6.25, 3.3)), [(0, 0.9), (0.5, 1.0), (1, 0.9)], 24)
    for x, s in ((-2.0, -1), (2.0, 1)):
        spun(p, "Gold", Vector((x, 6.25, 3.3)), Vector((x + s * 0.55, 6.25, 3.3)), [(0, 0.66), (0.5, 0.56), (0.55, 0.3), (1, 0.22)], 12)
    pipe(
        p,
        "Gold",
        [
            Vector((2.15 + 0.0, 6.25 + math.cos(t) * (0.45 + t * 0.09), 3.3 + math.sin(t) * (0.45 + t * 0.09)))
            for t in [i * 0.5 for i in range(14)]
        ],
        lambda t: 0.14 + 0.16 * t,
        8,
        2,
    )
    for x in (-1.0, 1.0):
        pipe(p, "Gold", [Vector((x, 6.25, 3.0)), Vector((x, 6.4, 2.1)), Vector((x * 0.8, 6.3, 1.2))], 0.36, 10)
    # the combustion chamber: a deep blue enamel drum with gold threads, under eight ivory armor petals with gold trims
    spun(p, "Secondary", yv(5.1), yv(1.6), [(0, 2.45), (0.25, 2.6), (0.6, 2.35), (1, 2.15)], 40)
    for y in (4.45, 2.35):
        ring_(fine, "Gold", y, 2.62 if y > 3 else 2.3, 0.09)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        e, t = across(a)
        o = lambda r, y, s=0.0: e * r + yv(y) + t * s
        pts = [o(2.75, 5.2), o(3.2, 4.1), o(3.2, 2.9), o(2.85, 2.0), o(2.95, 1.35)]
        p.bent("Ivory", pts, [1.45, 1.6, 1.35, 0.8, 0.18], 0.24, t, 0.07)
        for s in (-1, 1):
            pipe(
                p,
                "Gold",
                [o(2.86, 5.25, s * 0.72), o(3.32, 4.1, s * 0.8), o(3.32, 2.9, s * 0.67), o(2.98, 2.0, s * 0.4), o(3.05, 1.35, s * 0.08)],
                0.12,
                6,
            )
        spun(fine, "Secondary", o(3.2, 3.6), o(3.55, 3.6), [(0, 0.34), (0.6, 0.3), (1, 0.14)], 8)
        ring_at = o(3.34, 3.6)
        spun(fine, "Gold", ring_at, ring_at + e * 0.12, [(0, 0.46), (1, 0.4)], 8)
        fine.rivet(face(o(3.3, 4.6), t, yv(1), e), 0, 0, 0, 0.14)
    # gold and copper feed pipes from the pump down to the injector ring, in the gaps between the petals
    for a, ch, r in ((TAU / 4 + 0.39, "Copper", 0.3), (TAU / 4 - 0.39, "Gold", 0.2), (-TAU / 4, "Copper", 0.3), (-TAU / 8, "Gold", 0.18)):
        e, t = across(a)
        o = lambda rr, y, s=0.0: e * rr + yv(y) + t * s
        pipe(p, ch, [o(2.3, 6.3), o(3.45, 5.5), o(3.55, 4.2), o(3.45, 2.4), o(3.1, 1.2)], r, 10)
        for y, rr in ((5.0, 3.55), (2.6, 3.5)):
            spun(fine, "Detail", o(rr, y + 0.2), o(rr, y - 0.2), [(0, r * 1.5), (1, r * 1.5)], 8)
    # the ring of small injectors, each with a lit mouth
    ring_(p, "Gold", 1.1, 3.0, 0.34, 48)
    ring_(p, "Secondary", 1.6, 2.6, 0.2)
    lights = b.node("lights", soft=0)
    for i in range(12):
        e, _ = across(TAU * i / 12)
        spun(p, "Ivory", e * 3.0 + yv(1.15), e * 3.05 + yv(0.35), [(0, 0.34), (0.45, 0.36), (0.5, 0.24), (1, 0.28)], 8)
        spun(lights, "Glow", e * 3.05 + yv(0.38), e * 3.06 + yv(0.18), [(0, 0.2), (1, 0.08)], 8)
    # the deep bell nozzle: ivory with a blue band, gold cooling tubes and a gold lip
    bell = [(1.5, 1.75), (0.6, 1.95), (-0.6, 2.3), (-1.9, 2.75), (-3.2, 3.1), (-4.2, 3.32)]
    inner = [(y, r - 0.32) for y, r in bell]
    tube(p, "Ivory", bell + [(-4.3, 3.15)] + inner[::-1], 48)
    hoop(p, "Secondary", -2.55, -1.45, 2.5, 3.05, 0.14, 48)
    for y, r in ((-1.35, 2.68), (-2.66, 3.04), (0.5, 2.08)):
        ring_(p, "Gold", y, r, 0.17)
    ring_(p, "Gold", -4.2, 3.38, 0.3, 48)
    for i in range(16):
        e, _ = across(TAU * i / 16)
        pipe(fine if i % 2 else p, "Gold", [e * (r + 0.04) + yv(y) for y, r in bell], 0.11, 6)
    # eight small ivory shields that stand off the lip, like the ends of feathers
    for i in range(8):
        e, t = across(TAU * i / 8 + TAU / 16)
        o = lambda r, y: e * r + yv(y)
        p.bent("Ivory", [o(3.25, -2.9), o(3.65, -3.9), o(3.85, -4.95)], [1.05, 1.0, 0.12], 0.18, t, 0.06)
        pipe(fine, "Gold", [o(3.38, -2.9), o(3.78, -3.9), o(3.95, -4.9)], 0.09, 6)
    # inside: the lit throat
    q = b.node("liner", soft=0)
    tube(
        q,
        "Glow",
        [
            (1.0, 1.3),
            (-0.6, 1.88),
            (-1.9, 2.36),
            (-3.2, 2.73),
            (-4.05, 2.92),
            (-4.05, 2.86),
            (-3.2, 2.66),
            (-1.9, 2.28),
            (-0.6, 1.8),
            (1.0, 1.2),
        ],
        40,
    )
    spun(q, "Glow", yv(1.2), yv(0.7), [(0, 1.3), (1, 1.15)], 24)
    for i in range(3):
        e, _ = across(TAU * i / 3 + 0.5)
        pipe(p, "Hardware", [yv(0.3), e * 1.95 + yv(-0.2)], 0.14, 6, 1)
    spun(p, "Gold", yv(0.6), yv(-0.7), [(0, 0.6), (0.5, 0.55), (1, 0.05)], 16)
    # the hinges of the wings: a gold drum on a blue bracket at each side
    for side in (1, -1):
        e = Vector((side, 0, 0))
        c = e * HINGE[0] + yv(HINGE[1])
        lug(p, c + yv(-0.75), c + yv(0.75), 0.55)
        for y in (2.0, 0.6):
            pipe(p, "Gold", [e * 1.4 + yv(y + 0.3), c + yv((y - 1.2) * 0.5)], 0.3, 8, 1)
    # slim the engine down, so that the wings are what makes the outline
    for _, part, _, _ in b.nodes:
        for bm in part.mesh.values():
            for v in bm.verts:
                v.co.x *= SLIM
                v.co.z *= SLIM
    Wing(b, 1, "wing_r").build()
    Wing(b, -1, "wing_l").build()
    b.spots["paint"] = [[round(v, 3) for v in (*pt, *c)] for pt, c in PAINTED]
    b.shine = dict(
        Primary=(0.25, 0.38),
        Ivory=(0.2, 0.36),
        Secondary=(0.45, 0.22),
        Accent=(0.85, 0.3),
        Gold=(0.9, 0.26),
        Copper=(0.9, 0.3),
        Detail=(0.8, 0.35),
        Hardware=(0.5, 0.45),
    )
    return b
