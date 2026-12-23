"""Extinction skate leg, "Fossil Fuel" (set Fossil): the leg rolls on a giant ammonite, cut open on both sides, whose chambers
hold glowing amber that the mech burns as fuel. Above the wheel a dark bronze fork holds its axle, the shin is a caged column of
amber with pumps and pipes, and the thigh is layered black shale with fossils in relief. Black and gold armor floats off both.

The shell follows real cut ammonites: a coiled, ribbed shell divided into chambers by curved walls (septa)
(https://www.bgs.ac.uk/discoveringGeology/time/fossilfocus/ammonite.html), with the green and red shimmer of ammolite
(https://www.gia.edu/articles/wn13-ammolite-organic-jewel-cole). HIP, KNEE and ANKLE are the fixed joints of a skate leg."""

from kit.kit import inset
from kit.remake import *  # noqa: F403

GRADE = "Extinction"
PAINTS = dict(
    Primary="#34343c", Secondary="#7a5330", Accent="#d89a3c", Hardware="#17161a", Detail="#c99a58",
    Gold="#e8a85c", Red="#c8382c", Foam="#27a86c", Ivory="#e6d8bc", Rock="#4a4750",
)  # fmt: skip
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary", "Hardware", "Rock"))],
    "Secondary.Thigh": [("thigh", ("Secondary", "Detail", "Gold", "Ivory"))],
    "Glow.Thigh": [("thigh", ("Glow",))],
    "Accent.Thigh": [("plates", None)],
    "Primary.Shin": [("shin", ("Primary", "Hardware", "Rock"))],
    "Secondary.Shin": [("shin", ("Secondary", "Detail", "Gold", "Ivory", "Red"))],
    "Glow.Shin": [("shin", ("Glow",))],
    "Accent.Shin": [("guards", None)],
    "Primary.Foot": [("foot", ("Primary", "Hardware", "Rock"))],
    "Secondary.Foot": [("foot", ("Secondary", "Detail", "Gold", "Ivory"))],
    "Accent.Wheels1": [("wheels1", ("Primary", "Secondary", "Hardware", "Detail", "Gold", "Red", "Foam", "Ivory")), ("keeprim", ("Gold",))],
    "Glow.Wheels1": [("wheels1", ("Glow",)), ("keeprim", ("Glow",))],
}
GLOW = "#ff9414"
PLAIN = 9000

KNEE, ANKLE = 3.0, -13.0
AXLE = -18.25
R = 6.75  # the wheel
COIL, WHORL = 5.35, 0.43  # where the spiral starts, and how much smaller each turn is
STEPS = 10  # chambers in one turn
V3 = Vector

AMBER = [(0.16, 0.04, 0.0), (0.55, 0.19, 0.0), (0.92, 0.42, 0.02), (1.0, 0.66, 0.12)]


def chamber_light(at):
    """Dark in the middle of the shell, bright outside, with soft patches as in real amber."""
    r = math.hypot(at.y, at.z - AXLE)
    return AMBER, (r - 0.9) / 5.6 + 0.2 * (flicker(at, 0.9) - 0.5)


def column_light(at):
    """Fuel in the column: hot at the bottom where it is pumped out, with slow swirls, and darker at the sides."""
    way = 0.75 - (at.z + 9) / 14 + 0.75 * (flicker(at, 0.55) - 0.5) - 0.06 * abs(at.x)
    return AMBER, way


SHADES = {"Glow.Wheels1": lit(GLOW, chamber_light), "Glow.Shin": lit(GLOW, column_light), "Glow.Thigh": lit(GLOW, column_light)}


def spiral(a):
    return COIL * WHORL ** (a / TAU)


def yz(x, a, r, mid=(0.0, 0.0)):
    """A point on a face across x, at the angle a and the radius r around mid (y, z)."""
    return V3((x, mid[0] + math.sin(a) * r, mid[1] + math.cos(a) * r))


def fossil_coil(p, ch, x, mid, size, side, turn=0.0):
    """A small ammonite in relief on a face across x: a coiled ribbed shell."""
    pts = [yz(x, turn + i / 24 * TAU * 2.1, size * 0.5 ** (i / 24), mid) for i in range(int(24 * 2.1) + 1)]
    pipe(p, ch, pts, lambda t: size * 0.2 * (1 - 0.75 * t), 6, 1)
    for i in range(14):
        a = turn + i / 14 * TAU
        r = size * 0.5 ** (i / 14)
        pipe(p, ch, [yz(x + side * 0.06, a, r * 0.62, mid), yz(x + side * 0.12, a + 0.2, r * 1.14, mid)], size * 0.055, 5, 1)


def trilobite(p, x, mid, size, side):
    """A trilobite in relief, head up: a half round head shield, ribbed body and a small tail."""
    y, z = mid
    f = face((x, y, z), V3((0, side, 0)), Z, (side, 0, 0))
    head = [(math.cos(a) * size, math.sin(a) * size * 0.75 + size * 0.75) for a in [math.pi * i / 10 for i in range(11)]]
    head += [(-size * 1.15, size * 0.35), (-size * 0.5, size * 0.6), (size * 0.5, size * 0.6), (size * 1.15, size * 0.35)]
    p.slab("Gold", f, head, 0.35, 0.12)
    for s in (-1, 1):
        spun(
            p,
            "Hardware",
            f @ V3((s * size * 0.45, size * 1.05, 0.25)),
            f @ V3((s * size * 0.45, size * 1.05, 0.6)),
            [(0, 0.24 * size), (1, 0.1)],
            10,
        )
    for i in range(7):
        h = size * (0.45 - i * 0.33)
        w = size * (0.95 - i * 0.09)
        for s in (-1, 1):
            pipe(
                p,
                "Gold",
                [f @ V3((0, h + 0.05, 0.28)), f @ V3((s * w * 0.62, h, 0.3)), f @ V3((s * w, h - size * 0.32, 0.1))],
                size * 0.13,
                5,
                3,
            )
    pipe(
        p,
        "Detail",
        [f @ V3((0, size * 1.25, 0.45)), f @ V3((0, -size * 1.95, 0.3))],
        lambda t: size * 0.27 * (1 - 0.6 * t) * (1 + 0.18 * math.sin(t * 50)),
        8,
        1,
    )


def fern(p, x, base, tip, side):
    a, b = V3((x, *base)), V3((x, *tip))
    d = (b - a).normalized()
    n = V3((0, -d.z, d.y))
    pipe(p, "Ivory", [a, a.lerp(b, 0.5) + n * 0.3, b], lambda t: 0.16 * (1 - 0.7 * t), 6, 4)
    for i in range(1, 9):
        t = i / 9.5
        c = a.lerp(b, t) + n * 0.3 * math.sin(math.pi * t)
        for s in (-1, 1):
            pipe(p, "Ivory", [c, c + n * s * 1.1 * (1 - t * 0.6) + d * 0.6], lambda u: 0.2 * (1 - 0.85 * u), 5, 1)


def drum(p, a, b, r):
    """A bronze joint across the leg with bolted caps."""
    a, b = V3(a), V3(b)
    d = (b - a).normalized()
    spun(
        p, "Hardware", a, b, [(0, r * 0.75), (0.08, r), (0.2, r), (0.24, r * 0.8), (0.76, r * 0.8), (0.8, r), (0.92, r), (1, r * 0.75)], 24
    )
    for e, q in ((a, -d), (b, d)):
        spun(p, "Secondary", e - q * 0.1, e + q * 0.35, [(0, r * 0.72), (0.6, r * 0.7), (1, r * 0.52)], 24)
        spun(p, "Gold", e + q * 0.3, e + q * 0.65, [(0, r * 0.3), (1, r * 0.2)], 8)
        boltring(p, e + q * 0.36, Y, Z, r * 0.52, 6, 0.19, ch="Detail")


def thigh(p):
    # The hip mount.
    p.slab("Secondary", frame((0, -0.5, 23.9), X, Y), box(-5, -4.2, 5, 4.2, 1.4), 1.0, 0.3)
    p.slab("Hardware", frame((0, -0.5, 23.2), X, Y), box(-3.9, -3.3, 3.9, 3.3, 1.1), 0.8, 0.2)
    for x in (-4.0, 0, 4.0):
        for y in (-3.7, 2.7):
            p.bolt(frame((x, y, 24.55), X, Y), 0, 0, 0, 0.36)
    drum(p, (-3.7, -0.5, 21.2), (3.7, -0.5, 21.2), 1.9)
    # Five strata of black shale, leaning forward down to the knee. Each is a rough slab of its own width and tilt.
    rr = random.Random(10)
    layers = [  # middle y, z, half depth, height, half width, tilt
        (-2.3, 18.6, 3.5, 2.9, 3.5, 0.24),
        (-1.5, 15.6, 4.2, 2.7, 4.3, 0.18),
        (-0.1, 12.7, 4.0, 2.8, 3.9, 0.32),
        (1.4, 9.7, 3.9, 2.7, 4.4, 0.24),
        (2.4, 6.9, 3.2, 2.5, 3.6, 0.36),
    ]
    for k, (y, z, d, h, w, tilt) in enumerate(layers):

        def ring_(x, shrink):
            pts = [
                (-1, -0.5),
                (-0.45, -0.55),
                (0.3, -0.46),
                (1, -0.52),
                (1.08, 0.1),
                (0.92, 0.5),
                (0.2, 0.44),
                (-0.5, 0.54),
                (-1.06, 0.4),
                (-0.92, -0.05),
            ]
            jag = random.Random(k)
            out = []
            for u, v in pts:
                yy = u * d * shrink * (1 + jag.uniform(-0.08, 0.08))
                zz = v * h * shrink * (1 + jag.uniform(-0.1, 0.1))
                out.append((x, y + yy * math.cos(tilt) - zz * math.sin(tilt), z - yy * math.sin(tilt) * 0.6 + zz))
            return out

        p.loft("Primary" if k % 2 == 0 else "Rock", FLAT, [ring_(-w, 0.86), ring_(-w + 0.45, 1), ring_(w - 0.45, 1), ring_(w, 0.86)])
        # A thin bronze seam and a band of amber between two layers.
        if k < 4:
            zz, yy = z - 1.55, y + 0.45
            p.slab("Secondary", frame((0, yy, zz - 0.25), X, Y), box(-3.5, -3.3, 3.5, 3.3, 0.9), 0.5, 0.14)
            for s in (-1, 1):
                p.slab("Glow", face((s * 3.55, yy, zz), V3((0, s, 0)), Z, (s, 0, 0)), box(-2.6, -0.24, 2.6, 0.24, 0.2), 0.2, 0.06)
                for dy in (-2.9, -1.0, 1.0, 2.9):
                    p.slab(
                        "Hardware",
                        face((s * 3.7, yy + dy, zz), V3((0, s, 0)), Z, (s, 0, 0)),
                        box(-0.22, -0.55, 0.22, 0.55, 0.1),
                        0.25,
                        0.06,
                    )
        # Cracks of chipped shale along the front.
        for _ in range(4):
            bx = rr.uniform(-w + 0.8, w - 0.8)
            shard(
                p, "Primary",
                lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr.uniform(0.55, 0.95), matrix=Matrix.Translation((bx, y + d * 0.93, z + rr.uniform(-0.7, 0.7)))),
                [],
            )  # fmt: skip
    # On both sides a bronze frame holds a slab with fossils.
    for s in (-1, 1):
        f = face((s * 3.9, -0.1, 13.0), V3((0, s, s * 0.34)), (0, -0.34, 1), (s, 0, 0))
        out = box(-4.2, -5.4, 4.2, 5.4, 1.6)
        p.slab("Hardware", f, out, 0.7, 0.2)
        p.band("Secondary", f, out, 0.0, 0.75, 0.65, 0.55)
        p.rivets(f, inset(out, 0.38), 1.2, 2.2)
        x = s * 4.75
        trilobite(p, x, (0.5, 14.0), 1.65, s)
        fossil_coil(p, "Ivory", x, (-3.4, 16.0), 1.45, s, 0.4)
        fossil_coil(p, "Gold", x, (-0.6, 9.6), 1.75, s, 2.0)
        fern(p, x, (3.0, 8.4), (0.9, 17.0), s)
    # The bronze knee: two strong cheeks down to the joint, and a cap with a small ammonite in front.
    for s in (-1, 1):
        f = face((s * 3.0, 0, 0), V3((0, s, 0)), Z, (s, 0, 0))
        cheek = [(s * y, z) for y, z in ((-1.8, 2.6), (1.8, 1.4), (5.6, 4.6), (4.6, 7.6), (0.0, 6.8))]
        p.slab("Secondary", f, cheek[::s], 0.8, 0.25)
        p.bolt(f, s * 2.4, 5.2, 0.8, 0.45)
    drum(p, (-4.3, 0, KNEE), (4.3, 0, KNEE), 2.25)


def plate(p, f, outline, depth=0.75):
    """A piece of the floating armor: black, with a gold rim, a gold rib and gold studs."""
    p.slab("Hardware", f, outline, depth, 0.25)
    p.band("Gold", f, outline, 0.05, 0.55, depth - 0.05, 0.3)
    low, high = min(v for _, v in outline), max(v for _, v in outline)
    mid = sum(u for u, _ in outline) / len(outline)
    p.slab("Gold", f, box(mid - 0.22, low + 1.0, mid + 0.22, high - 1.0, 0.15), depth + 0.32, 0.1)
    for v in (low + 1.6, high - 1.6):
        p.slab("Gold", f, box(mid - 1.2, v - 0.18, mid + 1.2, v + 0.18, 0.1), depth + 0.25, 0.07)
    size, middle = min(1.7, (high - low) * 0.2), (low + high) / 2
    coil_ = [
        f @ V3((mid + math.sin(t) * size * 0.5 ** (t / TAU), middle + math.cos(t) * size * 0.5 ** (t / TAU), depth + 0.25))
        for t in [i / 24 * TAU for i in range(58)]
    ]
    pipe(p, "Gold", coil_, lambda t: size * 0.19 * (1 - 0.7 * t), 6, 1)
    for i in range(10):
        t = i / 10 * TAU
        r = size * 0.5 ** (i / 10)
        pipe(
            p,
            "Gold",
            [f @ V3((mid + math.sin(t + d) * r * k, middle + math.cos(t + d) * r * k, depth + 0.3)) for d, k in ((0, 0.65), (0.2, 1.1))],
            0.09,
            5,
            1,
        )
    p.rivets(f, inset(outline, 0.95), depth + 0.05, 1.7)


def plates(p):
    # Thigh: a great plate in front, one behind, a hand's width off the shale.
    f = face((0, 5.0, 12.0), X, (0, -0.4, 1), (0, 1, 0.4))
    plate(p, f, [(-1.6, -5.4), (1.6, -5.4), (3.4, -2.4), (3.0, 3.6), (1.4, 5.8), (-1.4, 5.8), (-3.0, 3.6), (-3.4, -2.4)], 0.65)
    f = face((0, -5.3, 14.0), X, (0, -0.4, 1), (0, -1, -0.4))
    plate(p, f, [(-1.2, -4.8), (1.2, -4.8), (3.2, -0.6), (2.6, 3.4), (0, 5.0), (-2.6, 3.4), (-3.2, -0.6)], 0.65)


def guards(p):
    # Shin: a slim blade on each flank, set back so that the fuel stays in view, and a pointed knee guard.
    for s in (-1, 1):
        f = face((s * 4.9, -1.7, -3.8), V3((0, s, 0)), Z, (s, 0, 0))
        out = [(s * y, z) for y, z in ((-2.2, -3.0), (0.2, -5.6), (1.6, -2.6), (1.3, 3.6), (-0.4, 5.2), (-3.0, 4.2))][::s]
        plate(p, f, out, 0.55)
    f = face((0, 6.45, 3.2), X, (0, 0, 1), (0, 1, 0))
    plate(p, f, [(0, -3.6), (2.6, -0.6), (2.2, 2.4), (0, 3.4), (-2.2, 2.4), (-2.6, -0.6)], 0.7)


def shin(p):
    # The fuel column: amber in glass, caged in bronze, with dark shells and bubbles in it.
    def lean(z):
        return 0.4 + 2.3 * min(1.0, max(0.0, (z + 9) / 8.3))

    y0 = 1.3
    rings = [(-9.0, 1.9), (-8.2, 2.6), (-5.5, 2.85), (-2.6, 2.5), (-0.9, 2.2)]
    steps = []
    for (za, ra), (zb, rb) in zip(rings, rings[1:]):
        steps += [(za + (zb - za) * i / 4, ra + (rb - ra) * i / 4) for i in range(4)]
    steps.append(rings[-1])
    p.loft("Glow", FLAT, [[(math.cos(TAU * i / 28) * r, lean(z) + math.sin(TAU * i / 28) * r, z) for i in range(28)] for z, r in steps])
    for z, r in ((-9.3, 2.5), (-5.6, 3.0), (-0.7, 2.6)):
        y0 = lean(z)
        spun(p, "Secondary", (0, y0, z - 0.45), (0, y0, z + 0.45), [(0, r * 0.93), (0.25, r * 1.08), (0.75, r * 1.08), (1, r * 0.93)], 28)
        for i in range(10):
            a = TAU * i / 10 + 0.3
            spun(
                p,
                "Gold",
                (math.cos(a) * r, y0 + math.sin(a) * r, z),
                (math.cos(a) * (r * 1.17 + 0.1), y0 + math.sin(a) * (r * 1.17 + 0.1), z),
                [(0, 0.22), (1, 0.13)],
                6,
            )
    for a in (0.55, math.pi - 0.55, -0.55, math.pi + 0.55):
        pipe(p, "Secondary", [(math.cos(a) * r * 1.09, lean(z) + math.sin(a) * r * 1.09, z) for z, r in rings], 0.3, 8, 4)
    # Shells that float in the fuel, seen as dark coils against the light.
    for z, a, size in ((-7.3, 1.45, 0.95), (-3.2, 1.9, 0.75), (-4.3, 0.95, 0.5), (-6.2, -1.3, 0.85), (-3.0, -1.85, 0.7)):
        r = 2.85
        out = V3((math.cos(a), math.sin(a), 0))
        across_ = V3((-math.sin(a), math.cos(a), 0))
        c = V3((0, lean(z), z)) + out * r
        pipe(
            p,
            "Hardware",
            [c + (across_ * math.sin(t / 20 * TAU * 2) + V3(Z) * math.cos(t / 20 * TAU * 2)) * size * 0.5 ** (t / 20) for t in range(41)],
            lambda t: size * 0.2 * (1 - 0.6 * t),
            6,
            1,
        )
    for z, a, r in (
        (-8.0, 1.0, 0.3),
        (-6.6, 2.1, 0.22),
        (-4.6, 2.2, 0.34),
        (-2.0, 1.2, 0.26),
        (-1.8, 2.0, 0.18),
        (-6.4, 0.95, 0.18),
        (-2.8, 0.8, 0.22),
        (-7.6, -1.9, 0.26),
        (-4.8, -1.0, 0.3),
        (-2.2, -1.4, 0.2),
    ):
        c = V3((math.cos(a) * 2.65, lean(z) + math.sin(a) * 2.65, z))
        spun(p, "Ivory", c - V3((0, 0, r)), c + V3((0, 0, r)), [(0, 0.04), (0.2, r * 0.8), (0.5, r), (0.8, r * 0.8), (1, 0.04)], 10)
    # The head of the column up to the knee, and the yoke under it that stays clear of the wheel.
    spun(p, "Hardware", (0, lean(-0.3), -0.3), (0, 0.6, 1.6), [(0, 2.3), (0.4, 1.7), (1, 1.5)], 20)
    spun(p, "Gold", (0, lean(-0.3), -0.3), (0, 1.7, 0.45), [(0, 2.2), (1, 1.9)], 20)
    p.slab("Primary", frame((0, 0.2, -10.9), X, Y), box(-4.6, -2.6, 4.6, 3.4, 1.4), 1.3, 0.4)
    for s in (-1, 1):
        for y in (-1.5, 2.2):
            p.bolt(frame((s * 3.4, y, -9.6), X, Y), 0, 0, 0, 0.36)
        # Arms from the yoke down to the ankle drums, outside the wheel.
        pipe(p, "Secondary", [(s * 4.1, 0, -10.2), (s * 4.55, 0, -11.6), (s * 4.55, 0, ANKLE)], 0.9, 10, 3)
        drum(p, (s * 3.55, 0, ANKLE), (s * 5.25, 0, ANKLE), 1.5)
    # Behind: the frame spine, two pumps with cooling rings, valves with hand wheels, pipes and a gauge.
    for s in (-1, 1):
        pipe(p, "Primary", [(s * 2.3, -0.6, KNEE - 0.8), (s * 3.3, -1.6, -2.0), (s * 3.1, -1.4, -9.8)], 0.75, 10, 4)
        a, b = V3((s * 3.1, -2.4, -7.6)), V3((s * 3.1, -2.4, -1.6))
        spun(p, "Primary", a, b, [(0, 0.6), (0.1, 1.0), (0.9, 1.0), (1, 0.6)], 20)
        for i in range(5):
            t = 0.2 + i * 0.14
            spun(p, "Detail", a.lerp(b, t - 0.03), a.lerp(b, t + 0.03), [(0, 1.08), (0.5, 1.25), (1, 1.08)], 20)
        spun(p, "Gold", b, b + V3((0, 0, 0.9)), [(0, 0.75), (0.7, 0.65), (1, 0.3)], 16)
        pipe(p, "Gold", [b + V3((0, 0, 0.7)), V3((s * 3.0, -3.0, 0.9)), V3((s * 1.6, -2.2, 1.8))], 0.32, 8, 5)
        braid(p, [(s * 3.1, -2.4, -7.8), (s * 3.0, -2.2, -9.4), (s * 1.6, 0.2, -9.3)], 0.36, "Gold", "Hardware")
        wheel_at = V3((s * 4.8, -2.4, -4.4))
        spun(p, "Secondary", (s * 4.0, -2.4, -4.4), wheel_at, [(0, 0.45), (1, 0.3)], 10)
        pipe(p, "Red", [wheel_at + V3((0, math.cos(TAU * i / 14), math.sin(TAU * i / 14))) * 0.9 for i in range(15)], 0.2, 6, 1)
        for i in range(3):
            d = V3((0, math.cos(TAU * i / 3), math.sin(TAU * i / 3))) * 0.85
            pipe(p, "Red", [wheel_at, wheel_at + d], 0.12, 5, 1)
        # A feed pipe down the front from the knee.
        pipe(p, "Detail", [(s * 2.2, 1.0, 1.4), (s * 3.5, 2.8, -0.6), (s * 3.5, 3.0, -6.8), (s * 2.3, 2.2, -8.8)], 0.36, 8, 5)
        for z in (-2.2, -5.2):
            spun(p, "Hardware", (s * 3.52, 2.95, z - 0.35), (s * 3.52, 2.95, z + 0.35), [(0, 0.5), (0.5, 0.62), (1, 0.5)], 12)
    gauge(p, frame((0, -1.9, -9.0), X, Z), 0.9, ch="Gold", face_="Ivory", turn=1.1)


def foot(p):
    for s in (-1, 1):
        f = face((s * 3.35, 0, 0), V3((0, s, 0)), Z, (s, 0, 0))
        # The fork: two slim bronze struts from the ankle down to the axle, so that the cut shell shows between them.
        pipe(p, "Secondary", [(s * 3.9, 0.9, ANKLE), (s * 3.9, 0.5, AXLE)], 0.6, 10, 1)
        pipe(p, "Secondary", [(s * 3.9, -1.2, ANKLE), (s * 3.9, -2.9, -15.2), (s * 3.9, -0.7, AXLE)], 0.48, 10, 5)
        for z in (-14.4, -16.0):
            spun(p, "Gold", (s * 3.9, 0.75, z - 0.25), (s * 3.9, 0.75, z + 0.25), [(0, 0.75), (0.5, 0.9), (1, 0.75)], 12)
        # The axle: a stepped hub with a ring of bolts.
        spun(p, "Hardware", (s * 3.6, 0, AXLE), (s * 5.0, 0, AXLE), [(0, 1.25), (0.7, 1.25), (1, 1.0)], 28)
        spun(p, "Gold", (s * 4.9, 0, AXLE), (s * 5.55, 0, AXLE), [(0, 1.05), (0.6, 1.0), (1, 0.65)], 20)
        spun(p, "Hardware", (s * 5.45, 0, AXLE), (s * 5.95, 0, AXLE), [(0, 0.5), (1, 0.36)], 6)
        boltring(p, (s * 5.02, 0, AXLE), Y, Z, 0.95, 6, 0.15)
        # Guard rails to the back guard and the front scraper.
        pipe(p, "Detail", [(s * 4.2, -1.0, -14.4), (s * 4.0, -4.6, -12.9), (s * 3.4, -6.2, -13.6)], 0.34, 8, 4)

    # The guard over the back of the wheel: black with bronze lips and gold ribs.
    def arcline(r, x, a0, a1, n=14):
        return [yz(x, a0 + (a1 - a0) * i / n, r, (0, AXLE)) for i in range(n + 1)]

    rings = []
    for i in range(13):
        a = -1.2 + 0.85 * i / 12
        rings.append(
            [yz(x, a, r, (0, AXLE)) for x, r in ((-3.4, 6.95), (-2.2, 7.6), (0, 7.8), (2.2, 7.6), (3.4, 6.95), (2.2, 7.1), (-2.2, 7.1))]
        )
    p.loft("Primary", FLAT, rings)
    for x in (-3.3, 3.3):
        pipe(p, "Secondary", arcline(7.1, x, -1.2, -0.05), 0.33, 8, 1)
    for i in range(3):
        a = -1.05 + i * 0.3
        pipe(p, "Gold", [yz(x, a, r, (0, AXLE)) for x, r in ((-3.3, 7.15), (-2.1, 7.7), (0, 7.92), (2.1, 7.7), (3.3, 7.15))], 0.19, 6, 1)
    # The scraper in front, a toothed blade that rides just off the tread.
    p.slab(
        "Hardware",
        face((0, 6.45, AXLE - 4.0), X, (0, -0.55, 0.83), (0, 0.83, 0.55)),
        [(-3.2, -0.9), (-2.1, -0.2), (-1, -0.9), (0, -0.2), (1, -0.9), (2.1, -0.2), (3.2, -0.9), (3.2, 1.3), (-3.2, 1.3)],
        0.5,
        0.14,
    )
    pipe(p, "Secondary", [(-3.4, 6.2, AXLE - 3.0), (3.4, 6.2, AXLE - 3.0)], 0.45, 10, 1)
    # The brake: a caliper on each side that grips the rim at the back.
    for s in (-1, 1):
        f = face((s * 3.25, -5.6, AXLE + 1.6), V3((0, s, 0)), Z, (s, 0, 0))
        p.slab("Primary", f, box(-0.9, -1.4, 0.9, 1.4, 0.5), 0.8, 0.3)
        p.slab("Gold", f @ Matrix.Translation((0, 0, 0.85)), box(-0.35, -1.2, 0.35, 1.2, 0.2), 0.3, 0.1)
        for z in (-1.0, 1.0):
            p.bolt(f, 0.65 * s, z, 0.9, 0.24)


def wheel(p):
    """The ammonite, built around its axle: a ribbed outer whorl as the tread, cut open on both sides to show its chambers."""
    # The tread: the outer whorl of the shell.
    prof = [(0, 5.45), (0, 5.95), (0.12, 6.3), (0.32, 6.45), (0.5, 6.25), (0.68, 6.45), (0.88, 6.3), (1, 5.95), (1, 5.45), (0, 5.45)]
    spun(p, "Primary", (-2.9, 0, 0), (2.9, 0, 0), prof, 56)
    # Curved shell ribs across it, each with a knob at both shoulders.
    for i in range(22):
        a = TAU * i / 22
        pipe(
            p,
            "Secondary",
            [yz(x, a + bend, r) for x, bend, r in ((-2.95, 0, 5.8), (-2.4, 0.04, 6.4), (0, 0.17, 6.45), (2.4, 0.04, 6.4), (2.95, 0, 5.8))],
            0.34,
            6,
            3,
        )
        for s in (-1, 1):
            c = yz(s * 2.45, a + 0.05, 6.2)
            out = yz(0, a + 0.05, 1)
            spun(p, "Gold", c, c + out * 0.55, [(0, 0.42), (0.6, 0.3), (1, 0.08)], 8)
    shimmer = ("Foam", "Foam", "Red", "Gold", "Red")
    for i in range(22):
        a0, a1 = TAU * (i + 0.2) / 22, TAU * (i + 0.86) / 22
        for k, (x0, x1) in enumerate(((-2.3, -0.85), (-0.7, 0.7), (0.85, 2.3))):
            lift_ = 0.0 if k == 1 else -0.04
            p.loft(
                shimmer[(i + k) % 5],
                FLAT,
                [
                    [
                        yz(x, a + 0.13 * (1 - abs(x) / 2.4), r + lift_)
                        for x, a, r in ((x0, a0, 6.2), (x1, a0, 6.2), (x1, a1, 6.2), (x0, a1, 6.2))
                    ],
                    [
                        yz(x, a + 0.13 * (1 - abs(x) / 2.4), r + lift_)
                        for x, a, r in (
                            (x0 + 0.15, a0 + 0.03, 6.62),
                            (x1 - 0.15, a0 + 0.03, 6.62),
                            (x1 - 0.15, a1 - 0.03, 6.62),
                            (x0 + 0.15, a1 - 0.03, 6.62),
                        )
                    ],
                ],
            )
    # A dark core behind the chambers.
    spun(p, "Hardware", (-2.15, 0, 0), (2.15, 0, 0), [(0, 5.4), (0.1, 5.6), (0.9, 5.6), (1, 5.4)], 48)
    pearl = ("Foam", "Red", "Foam", "Gold", "Red")
    for s in (-1, 1):
        # Ammolite: the band of shell around the cut face, in shimmering plates of green, red and gold.
        for i in range(30):
            a0, a1 = TAU * i / 30, TAU * (i + 0.92) / 30
            am = (a0 + a1) / 2
            outline = [(a0, 5.42), (am, 5.38), (a1, 5.42), (a1 + 0.05, 5.98), (am + 0.05, 6.08), (a0 + 0.05, 5.98)]
            high = 3.0 + 0.1 * (i % 3)
            p.loft(pearl[i % 5], FLAT, [[yz(s * x, a, r) for a, r in outline][::s] for x in (2.4, high)])
        # The spiral wall, in the same shimmer, thinner toward the middle.
        n = 70
        for k in range(12):
            pts = [yz(s * 2.85, t / 8 * TAU / 5, spiral(t / 8 * TAU / 5)) for t in range(k * 8, k * 8 + 9)]
            thick = 0.45 * WHORL ** (k / 14)
            pipe(p, pearl[(k + (s > 0)) % 5], pts, thick, 8, 1)
        # Septa: curved walls from each whorl to the next, and the amber in every chamber.
        step = TAU / STEPS
        for i in range(-STEPS, int(STEPS * 2.3)):
            a = i * step
            ro, ri = min(spiral(a), 5.45), min(spiral(a + TAU), 5.45)
            bow = 0.55 * step

            if ro - ri < 0.1:
                continue

            def at(u, v, x):
                """u goes across the chamber from one septum to the next, v from the inner wall to the outer one."""
                ang = a + u * step + bow * math.sin(math.pi * v)
                inner, outer = min(spiral(ang + TAU), 5.45), min(spiral(ang), 5.45)
                return yz(s * x, ang, inner + (outer - inner) * v)

            pipe(p, "Ivory", [at(0, v / 6, 2.82) for v in range(7)], 0.1 + 0.1 * ro / COIL, 6, 1)
            bm = p.mesh["Glow"]
            grid = [
                [
                    bm.verts.new(at(u / 4, v / 4, 2.35 + 0.35 * (math.sin(math.pi * u / 4) * math.sin(math.pi * v / 4)) ** 0.5))
                    for u in range(5)
                ]
                for v in range(5)
            ]
            for v in range(4):
                for u in range(4):
                    q = [grid[v][u], grid[v][u + 1], grid[v + 1][u + 1], grid[v + 1][u]]
                    bm.faces.new(q[::-1] if s > 0 else q)
        # The middle: a bronze hub with gold bolts that carries the shell on its axle.
        spun(p, "Secondary", (s * 2.2, 0, 0), (s * 3.25, 0, 0), [(0, 1.2), (0.8, 1.2), (1, 0.9)], 24)
        boltring(p, (s * 3.27, 0, 0), Y, Z, 0.75, 6, 0.17, ch="Gold")
        # Amber lamps in the shoulders of the tread, which also give the glowing mesh the size of the whole wheel.
        for i in range(11):
            a = TAU * i / 11 + 0.14
            p.loft(
                "Glow",
                FLAT,
                [[yz(s * x, a + d, r) for d, r in ((-0.04, 6.1), (0.04, 6.1), (0.025, 6.66), (-0.025, 6.66))][::s] for x in (1.0, 1.55)],
            )


def rim(p):
    """Four studs on the tread in each of the wheel's two meshes, farther out than anything else on it. The game turns each mesh
    by its own size, so both have to be exactly as wide, or the amber would slide out of its chambers. The plain model keeps them."""
    for ch, x in (("Glow", 1.55), ("Gold", -1.55)):
        for i in range(4):
            a = TAU * i / 4
            p.loft(ch, FLAT, [[yz(x + dx, a + d, r) for d, r in ((-0.035, 6.25), (0.035, 6.25), (0.0, 6.85))] for dx in (-0.25, 0.25)])


def build():
    b = Remake("ExtinctionSkateLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(
        Primary=(0.2, 0.6), Rock=(0.1, 0.75), Secondary=(0.75, 0.4), Accent=(0.85, 0.32), Hardware=(0.4, 0.55),
        Detail=(0.85, 0.35), Gold=(0.85, 0.3), Red=(0.75, 0.2), Foam=(0.75, 0.2), Ivory=(0.4, 0.3),
    )  # fmt: skip
    b.round = (1, 2)
    b.node("thigh")
    nodes = {name: made for name, made, _, _ in b.nodes}
    thigh(nodes["thigh"])
    plates(b.node("plates"))
    shin(b.node("shin"))
    guards(b.node("guards"))
    foot(b.node("foot"))
    wheel(b.node("wheels1", at=(0, 0, AXLE)))
    rim(b.node("keeprim", at=(0, 0, AXLE), soft=0))
    return b
