"""Cataclysm wing, "Last Payload", Doomsday. The wing of the last bomber: its bays are torn open, and thick glass tanks between
the ribs hold churning yellow-green poison that lights the ribs from inside. A few of its skin panels have come off and hang ahead
of it, and gas leaks from the tip. The mech is at -x."""

from kit.remake import coded_neon, linear
from kit.specials import *  # noqa: F403
from parts.JunkWing import Foil, along_skin, beam, panel, section, span

GRADE = "Cataclysm"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = dict(Primary="#4a4f55", Secondary="#2b2f35", Accent="#c29410", Hardware="#14161a", Detail="#98968a")
GLOW = "#c8ff80"
MESHES = {
    "Detail.LawA": [("nozzle", None)],
    "Secondary.Slide": [("loose*", None), ("keeploose", None)],
    "Primary": [("*", ("Primary", "Secondary"))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
PLAIN = 10800


# The bubbles in the tanks, as (middle, radius). `tank` fills it, and the shade keeps them pale.
BUBBLES = []


def glow_shade(point, facing):
    """Poison in several greens: deep swirls, acid patches, a bright core along the top of each tank and pale bubbles."""
    if any((point - at).length < r + 0.06 for at, r in BUBBLES):
        return tuple(c / p for c, p in zip(linear(coded_neon((0.92, 1.0, 0.62))), linear(GLOW)))

    def shown(at):
        swirl = 0.5 + 0.75 * noise.noise(at * 0.55) + 0.35 * noise.noise(at * 1.3)
        core = max(0, facing.z) ** 6
        steps = ((0.02, 0.16, 0.0), (0.14, 0.42, 0.0), (0.42, 0.66, 0.0), (0.74, 0.9, 0.06), (0.95, 1.0, 0.4))
        return steps, swirl * 0.8 - 0.08 + core * 0.3

    return lit(GLOW, shown)(point, facing)


SHADES = {"Glow": glow_shade}

WING = Foil(
    [
        (-22, 14.2, -11.4, 0.0, 5.4),
        (-8, 10.6, -12.2, 0.1, 4.6),
        (8, 4.6, -12.8, 0.3, 3.5),
        (21, -1.0, -13.0, 0.5, 2.6),
        (27.4, -4.4, -12.6, 0.6, 2.0),
    ]
)
# The open bays: from x, to x, and from and to where on the chord.
BAYS = ((-17.0, -7.4, 0.19, 0.69), (-6.0, 3.0, 0.19, 0.69), (4.4, 12.4, 0.2, 0.68))
# The nozzles that hold the mech up: x of each, and where they swivel.
NOZZLES, SWIVEL = (-20.0, -13.8), -12.0


def rows(p, x0, u0, x1, u1, n, side=1, r=0.2, off=0.02):
    for i in range(n):
        t = i / max(1, n - 1)
        f = WING.frame(x0 + (x1 - x0) * t, u0 + (u1 - u0) * t, side, off)
        a, up = f @ Vector((0, 0, 0)), f.to_3x3() @ Vector(Z)
        spun(p, "Detail", a - up * 0.05, a + up * 0.14, [(0, r), (0.6, r), (1, r * 0.7)], 6)


def skin(p, fine, x0, x1, u0, u1, ch="Primary", sides=(1, -1), rivets=True, nx=4, nu=5):
    for side in sides:
        panel(p, ch, WING, x0 + 0.1, x1 - 0.1, u0, u1, side, 0.34, 0.0, nx, nu)
        if rivets and side > 0:
            for u in (u0 + 0.028, u1 - 0.028):
                rows(fine, x0 + 0.5, u, x1 - 0.5, u, max(2, int((x1 - x0) / 1.5)), side)


def rib(p, x, u0, u1):
    """A rib of a bay: a forged girder with round holes, its top edge standing proud with a hazard cap."""
    n = 14
    rings = []
    for i in range(n + 1):
        u = u0 + (u1 - u0) * i / n
        top, low = WING.pt(x, u, 1, 0.3), WING.pt(x, u, -1, -0.2)
        rings.append([(x - 0.36, top.y, top.z), (x + 0.36, top.y, top.z), (x + 0.36, low.y, low.z), (x - 0.36, low.y, low.z)])
    p.loft("Secondary", FLAT, rings)
    pipe(p, "Accent", [WING.pt(x, u0 + (u1 - u0) * i / n, 1, 0.34) for i in range(n + 1)], 0.34, 6, 1)
    for k in (0.14, 0.38, 0.62, 0.86):
        u = u0 + (u1 - u0) * k
        for s in (-1, 1):
            at = WING.mid(x, u) + Vector((s * 0.34, 0, 0))
            r = min(0.95, WING.half(x, u) * 0.55)
            spun(p, "Hardware", at, at + Vector((s * 0.14, 0, 0)), [(0, r), (1, r * 0.9)], 12)
            spun(p, "Glow", at + Vector((s * 0.1, 0, 0)), at + Vector((s * 0.2, 0, 0)), [(0, r * 0.55), (1, r * 0.45)], 10)


def tank(p, bubbles, caps, a, b, r, seed):
    """A thick glass tank of poison: rounded ends in steel cradles, two clamp bands, a glint along the glass and a feed valve."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    ends = ((0, 0.45), (0.04, 0.78), (0.1, 0.97), (0.16, 1))
    middle = [(0.16 + 0.68 * k / 14, 1) for k in range(1, 14)]
    profile = [*ends, *middle, (0.84, 1), (0.9, 0.97), (0.96, 0.78), (1, 0.45)]
    spun(p, "Glow", a, b, [(t, r * k) for t, k in profile], 24)
    for e, q in ((a, d), (b, -d)):
        spun(caps, "Hardware", e - q * 0.55, e + q * 0.85, [(0, r * 0.55), (0.25, r), (0.8, r * 1.13), (1, r * 0.98)], 10)
        spun(p, "Accent", e + q * 0.55, e + q * 0.95, [(0, r * 1.12), (0.3, r * 1.2), (0.7, r * 1.2), (1, r * 1.1)], 14)
        boltring(bubbles, e - q * 0.55, d.cross(Vector(Z)), Vector(Z), r * 0.34, 6, 0.17)
    for t in (0.37, 0.63):
        c = a.lerp(b, t)
        spun(bubbles, "Hardware", c - d * 0.28, c + d * 0.28, [(0, r * 0.98), (0.15, r * 1.1), (0.85, r * 1.1), (1, r * 0.98)], 14)
    across_ = d.cross(Vector(Z)).normalized()
    glint = (Vector(Z) * 0.82 - across_ * 0.57).normalized() * r * 1.01
    pipe(p, "Detail", [a.lerp(b, t) + glint for t in (0.14, 0.24, 0.32)], 0.12, 5, 1)
    rnd_ = random.Random(seed + 5)
    for k in range(10):
        t = rnd_.choice((0.2, 0.3, 0.46, 0.54, 0.71, 0.79)) + rnd_.uniform(-0.03, 0.03)
        lean = rnd_.choice((-1, 1)) * rnd_.uniform(0.3, 1.0)
        out = Vector(Z) * math.cos(lean) + across_ * math.sin(lean)
        size = rnd_.uniform(0.25, 0.55)
        at = a.lerp(b, t) + out * r * 0.99
        BUBBLES.append((at, size))
        spun(bubbles, "Glow", at - out * size * 0.4, at + out * size * 0.55, [(0, size), (0.55, size * 0.9), (1, size * 0.35)], 9)
    top = a.lerp(b, 0.5) + Vector((0, 0, r))
    spun(p, "Detail", top, top + Vector((0, 0, 0.5)), [(0, 0.55), (0.6, 0.45), (1, 0.3)], 8)


def armored(p, fine, pts, r, every=2.6):
    """A pipe in armor: collars along it, every other one in hazard yellow."""
    path = pipe(p, "Hardware", pts, r, 10, 4)
    far, k = 0.0, 0
    for a, b in zip(path, path[1:]):
        far += (b - a).length
        if far >= every:
            far, k, d = 0.0, k + 1, (b - a).normalized()
            spun(
                p if k % 2 else fine,
                "Accent" if k % 2 else "Detail",
                a - d * 0.4,
                a + d * 0.4,
                [(0, r * 1.1), (0.2, r * 1.45), (0.8, r * 1.45), (1, r * 1.1)],
                12,
            )


def build():
    BUBBLES.clear()
    b = Remake("CataclysmWing", (60, 30, 10), PAINTS, MESHES)
    p, w = b.main, WING
    # bolts and rivets only show close up, and the stencil and the windows stay whole on the plain model
    fine = b.node("fine", ornament=True, soft=0)
    sign = b.node("keepsign", soft=0)
    caps = b.node("keeptank", soft=0)
    bubbles = b.node("bubbles", ornament=True, soft=0)

    # ---- the mount: a thick plate on the cube, and two forged jaws with a pin as big as a bomb
    face_ = frame((-30, 1.2, 0), (0, 1, 0), (0, 0, 1))
    p.slab("Secondary", face_, box(-9.6, -5.0, 9.6, 5.0, 2.4), 1.4, 0.34)
    for y in (-8.4, -5.0, 5.0, 8.4):
        for z in (-3.6, 3.6):
            fine.bolt(face_, y, z, 1.4, 0.55)
    for z, up in ((3.0, 1), (-4.4, -1)):
        f = frame((0, 0, z), X, Y)
        p.slab(
            "Primary", f, [(-28.8, -7.4), (-24.4, -6.0), (-19.6, -1.6), (-19.0, 2.4), (-20.0, 6.4), (-24.4, 9.8), (-28.8, 10.8)], 1.4, 0.34
        )
        top = z + 1.4 if up > 0 else z
        spun(p, "Accent", (-22.0, 2.0, top), (-22.0, 2.0, top + up * 0.4), [(0, 2.3), (0.7, 2.3), (1, 1.9)], 28)
        spun(p, "Glow", (-22.0, 2.0, top + up * 0.3), (-22.0, 2.0, top + up * 0.6), [(0, 1.25), (1, 0.9)], 20)
        for i in range(8):
            a = TAU * i / 8
            spun(
                p,
                "Detail",
                (-22 + math.cos(a) * 1.75, 2 + math.sin(a) * 1.75, top),
                (-22 + math.cos(a) * 1.75, 2 + math.sin(a) * 1.75, top + up * 0.66),
                [(0, 0.28), (1, 0.2)],
                6,
            )
        for x, y in ((-27.4, -5.6), (-27.4, 9.0), (-24.8, -4.0), (-24.8, 7.6)):
            spun(p, "Detail", (x, y, top), (x, y, top + up * 0.4), [(0, 0.5), (0.6, 0.45), (1, 0.3)], 6)
    spun(p, "Hardware", (-22.0, 2.0, -3.2), (-22.0, 2.0, 3.2), [(0, 2.0), (0.05, 2.4), (0.95, 2.4), (1, 2.0)], 24)
    for y in (8.4, -5.6):
        p.piston(Vector((-28.6, y, -3.8)), w.pt(-18.0, w.u(-18.0, y * 0.8), -1, -0.3), 0.8, 0.4)

    # ---- the box of the wing: the nose and the tail of the section are whole, the middle holds the bays
    xs = (-21.8, -17.0, -7.4, -6.0, 3.0, 4.4, 12.4, 19.8, 27.4)
    for x0, x1 in zip(xs, xs[1:]):
        section(p, "Hardware", w, x0, x1, 0.01, 0.17, 3, 8, 0.28)
        section(p, "Hardware", w, x0, x1, 0.71, 0.8, 3, 3, 0.3)
    for x0, x1 in ((-21.8, -17.0), (-7.4, -6.0), (3.0, 4.4), (12.4, 19.8), (19.8, 27.4)):
        section(p, "Hardware", w, x0, x1, 0.17, 0.71, 3, 8, 0.32)
    # the leading edge: dark armor with hazard chevrons
    cuts = (-21.8, -16.2, -10.6, -5.0, 0.6, 6.2, 11.8, 17.2, 22.4, 27.4)
    for i, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
        for side in (1, -1):
            panel(p, "Secondary", w, x0 + 0.1, x1 - 0.1, 0.004, 0.11, side, 0.36, 0.06, 3, 6)
        if i % 2 == 0:
            for k in (0.18, 0.55):
                x = x0 + (x1 - x0) * k
                pipe(p, "Accent", [w.pt(x + 0.9 - 1.8 * u / 0.11, u, 1, 0.12) for u in (0.004, 0.03, 0.065, 0.108)], 0.36, 4, 2)
        rows(fine, x0 + 0.6, 0.09, x1 - 0.6, 0.09, 4)
    # skin between the bays and out to the tip
    for x0, x1, ch in ((-21.8, -17.0, "Primary"), (-7.4, -6.0, "Secondary"), (3.0, 4.4, "Secondary")):
        skin(p, fine, x0, x1, 0.12, 0.70, ch, rivets=x1 - x0 > 2)
    for x0, x1, ch in ((12.4, 17.2, "Primary"), (17.2, 22.4, "Primary"), (22.4, 27.4, "Secondary")):
        skin(p, fine, x0, x1, 0.12, 0.42, ch, nx=3)
        skin(p, fine, x0, x1, 0.44, 0.70, "Primary", nx=3)
    for x0, x1, u0, u1 in BAYS:
        skin(p, fine, x0, x1, 0.12, u0 - 0.01, "Primary", sides=(1,))
        skin(p, fine, x0, x1, 0.12, u1, "Secondary", sides=(-1,))
        skin(p, fine, x0, x1, u1 + 0.01, 0.71, "Primary", sides=(1,), rivets=False, nu=2)
    for side in (1, -1):  # the trailing strip
        for x0, x1 in zip(cuts, cuts[1:]):
            panel(p, "Primary", w, x0 + 0.1, x1 - 0.1, 0.715, 0.775, side, 0.3, 0.0, 3, 3)

    # ---- the open bays: ribs on both sides, a lit floor, and tanks of poison that lie from front to back
    for n, (x0, x1, u0, u1) in enumerate(BAYS):
        rib(p, x0, u0 - 0.02, u1 + 0.02)
        rib(p, x1, u0 - 0.02, u1 + 0.02)
        r = (2.05, 1.85, 1.6)[n]
        for k, at in enumerate((0.27, 0.73)):
            x = x0 + (x1 - x0) * at
            a, c = w.mid(x, u0 + 0.075), w.mid(x, u1 - 0.07)
            tank(p, bubbles, caps, a + Vector((0, 0, 0.25)), c + Vector((0, 0, 0.25)), r, n * 2 + k)
        x = (x0 + x1) / 2
        armored(
            p,
            fine,
            [
                w.pt(x, u0 - 0.02, 1, 0.2),
                w.pt(x, u0 + 0.1, 1, 0.9),
                w.pt(x, (u0 + u1) / 2, 1, 1.0),
                w.pt(x, u1 - 0.08, 1, 0.8),
                w.pt(x, u1 + 0.02, 1, 0.1),
            ],
            0.42,
            2.2,
        )
        for u in (u0 - 0.005, u1 + 0.005):  # the frames of the torn openings, with their empty screw seats
            pipe(p, "Accent", [w.pt(x0 + (x1 - x0) * i / 8, u, 1, 0.14) for i in range(9)], 0.28, 6, 1)
            rows(fine, x0 + 0.8, u + (0.025 if u > 0.5 else -0.025), x1 - 0.8, u + (0.025 if u > 0.5 else -0.025), 6, r=0.22, off=0.1)

    # ---- the armored mains that feed the tanks, along the front and along the back
    armored(p, fine, [(-27.6, 9.0, 2.0)] + [w.pt(x, 0.145, 1, 0.55) for x in (-21, -12, -2, 8, 17, 25.6)], 0.72)
    armored(p, fine, [(-27.6, -4.0, 2.0)] + [w.pt(x, 0.745, 1, 0.45) for x in (-20, -12, -2, 8, 17)], 0.55)
    # two buried engines: square intakes in the leading edge at the root
    for x in (-18.6, -13.4):
        f = frame((x, w.y(x, 0.0) - 0.2, w.at(x)[2]), (-1, 0.25, 0), Z)
        p.slab("Primary", f, box(-2.3, -1.8, 2.3, 1.8, 0.7), 1.0, 0.3)
        p.slab("Hardware", f @ Matrix.Translation((0, 0, 0.9)), box(-1.8, -1.3, 1.8, 1.3, 0.5), 0.2, 0.06)
        for k in (-1.0, 0.0, 1.0):
            p.slab("Detail", f @ Matrix.Translation((k, 0, 1.05)), box(-0.14, -1.2, 0.14, 1.2), 0.2, 0.04)
        for k in (-2.0, 2.0):
            fine.bolt(f, k, 1.3, 1.0, 0.24)
    # the stencil on the outer wing: our own warning, three drops of poison in a ring, in hazard yellow
    f = w.frame(20.0, 0.47, 1, 0.1)
    spun(sign, "Accent", f @ Vector((0, 0, 0)), f @ Vector((0, 0, 0.22)), [(0, 3.45), (1, 3.35)], 24)
    ring_ = [(math.cos(TAU * i / 24) * 2.82, math.sin(TAU * i / 24) * 2.82) for i in range(25)]
    pipe(sign, "Hardware", [f @ Vector((x, y, 0.24)) for x, y in ring_], 0.27, 4, 1)
    for cx, cy in ((0.0, 0.78), (-1.17, -1.14), (1.17, -1.14)):
        # one drop above two, each with its point toward the front of the wing
        belly = [(cx + 0.82 * math.cos(t), cy + 0.82 * math.sin(t)) for t in (math.radians(150 + 24 * k) for k in range(11))]
        sign.slab("Hardware", f @ Matrix.Translation((0, 0, 0.2)), [*belly, (cx, cy + 1.62)], 0.16, 0.04)
    for u in (0.3, 0.55):  # poison windows in the outer wing
        for x in (14.0, 15.6, 24.0, 25.4):
            f = w.frame(x, u, 1, 0.02)
            sign.slab("Glow", f, box(-0.42, -1.3, 0.42, 1.3, 0.3), 0.16, 0.04)
            sign.band("Hardware", f, box(-0.42, -1.3, 0.42, 1.3, 0.3), -0.34, 0.0, 0.0, 0.3)

    # ---- elevons: two thick slabs behind a hinge pipe
    pipe(caps, "Detail", [w.mid(x, 0.8) for x in (-9.0, 8.0, 27.2)], 0.55, 8, 1)
    for x0, x1 in ((-8.6, 2.6), (3.0, 14.6), (15.0, 27.2)):
        section(p, "Hardware", w, x0 + 0.2, x1 - 0.2, 0.812, 0.95, 4, 4, 0.22)
        for side in (1, -1):
            panel(p, "Primary", w, x0, x1, 0.812, 0.985, side, 0.28, 0.0, 6, 4)
        rows(fine, x0 + 0.6, 0.845, x1 - 0.6, 0.845, 7)
        panel(p, "Accent", w, x0 + 0.5, x1 - 0.5, 0.925, 0.955, 1, 0.14, 0.09, 6, 1)
        for x in (x0 + 2.0, x1 - 2.0):
            beam(p, "Secondary", w.pt(x, 0.74, 1, 0.3), w.pt(x, 0.86, 1, 0.35), 0.6, 0.45)

    # ---- the tip: a burst pod with a cracked vent, where the gas gets out
    x, y, z = 27.4, w.y(27.4, 0.42), w.at(27.4)[2] + 0.3
    spun(
        p,
        "Secondary",
        (x + 0.9, y + 4.6, z),
        (x + 0.9, y - 4.2, z),
        [(0, 0.15), (0.14, 1.05), (0.34, 1.35), (0.8, 1.35), (0.92, 1.1), (1, 0.9)],
        20,
    )
    for t in (2.2, -1.2, -3.4):
        spun(p, "Accent", (x + 0.9, y + t, z), (x + 0.9, y + t - 0.6, z), [(0, 1.3), (0.2, 1.5), (0.8, 1.5), (1, 1.3)], 20)
    spun(p, "Glow", (x + 0.9, y - 4.1, z), (x + 0.9, y - 4.5, z), [(0, 0.78), (1, 0.6)], 16)
    for i in range(5):  # torn petals round the vent
        a = TAU * i / 5 + 0.4
        o = Vector((math.cos(a), 0, math.sin(a)))
        at = Vector((x + 0.9, y - 4.1, z))
        p.bent(
            "Detail",
            [at + o * 0.9, at + o * 1.15 + Vector((0, -0.8, 0)), at + o * 1.55 + Vector((0, -1.25, 0))],
            [0.8, 0.6, 0.1],
            0.18,
            o.cross(Vector(Y)),
        )
    b.spots["vent"] = [x + 0.9, y - 4.6, z]

    # ---- the nozzles: two fat jet pipes behind the root that tilt down to hover
    n = b.node("nozzle", ((NOZZLES[0] + NOZZLES[1]) / 2, SWIVEL, 0))
    mid = (NOZZLES[0] + NOZZLES[1]) / 2
    spun(n, "Hardware", (NOZZLES[0] - mid - 2.2, 0, 0), (NOZZLES[1] - mid + 2.2, 0, 0), [(0, 0.7), (1, 0.7)], 14)
    for x in NOZZLES:
        at = x - mid
        yy = lambda y: (at, y, 0)
        spun(n, "Secondary", yy(1.0), yy(-1.6), [(0, 1.6), (0.25, 2.5), (0.8, 2.5), (1, 2.25)], 24)
        spun(n, "Accent", yy(-0.6), yy(-1.1), [(0, 2.5), (0.2, 2.72), (0.8, 2.72), (1, 2.5)], 24)
        for i in range(10):
            a = TAU * i / 10
            o = Vector((math.cos(a), 0, math.sin(a)))
            pts = [Vector(yy(-1.5)) + o * 2.2, Vector(yy(-2.4)) + o * 2.15, Vector(yy(-3.2)) + o * 1.75]
            n.bent("Primary" if i % 2 else "Detail", pts, [1.45, 1.35, 1.0], 0.3, o.cross(Vector(Y)))
        spun(n, "Hardware", yy(-1.4), yy(-2.9), [(0, 1.9), (1, 1.55)], 20)
        spun(p, "Detail", (x - 2.9, SWIVEL, 0), (x - 2.3, SWIVEL, 0), [(0, 0.8), (1, 1.1)], 14)
        p.bent("Hardware", [(x - 2.6, SWIVEL, 0.1), (x - 2.6, w.y(x, 0.8), w.at(x)[2])], [1.2, 1.6], 0.7, (0, 0, 1))
        p.bent("Hardware", [(x + 2.6, SWIVEL, 0.1), (x + 2.6, w.y(x, 0.8), w.at(x)[2])], [1.2, 1.6], 0.7, (0, 0, 1))
    b.spots["nozzles"] = [[x, SWIVEL, 0] for x in NOZZLES]

    # ---- the panels that came off: curved pieces of skin with their frames and torn corners, hanging ahead of the outer wing
    q = b.node("loose", soft=0)
    studs = b.node("loosefine", ornament=True, soft=0)
    for cx, cy, cz, wide, long, yaw, roll, pitch, ch in (
        (2.4, 11.2, 2.4, 7.2, 5.2, -0.42, 0.34, 0.22, "Primary"),
        (11.4, 7.4, 1.2, 6.4, 5.0, -0.2, -0.3, -0.12, "Secondary"),
        (19.6, 3.4, 2.6, 5.4, 4.2, -0.55, 0.42, 0.1, "Primary"),
        (26.6, 0.2, 0.4, 3.4, 3.0, -0.2, -0.45, 0.3, "Secondary"),
    ):
        f = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(roll, 4, "Y") @ Matrix.Rotation(pitch, 4, "X")
        a, c = wide / 2, long / 2
        edge = [
            (-a, -c + 0.6),
            (-a + 0.8, -c),
            (a * 0.3, -c),
            (a * 0.45, -c + 0.9),
            (a * 0.62, -c),
            (a, -c),
            (a, c * 0.2),
            (a - 0.9, c * 0.4),
            (a, c * 0.7),
            (a - 0.5, c),
            (-a * 0.2, c),
            (-a * 0.35, c - 0.8),
            (-a * 0.55, c),
            (-a, c),
        ]
        q.slab(ch, f @ Matrix.Translation((0, 0, -0.25)), edge, 0.5, 0.14)
        inner = box(-a * 0.66, -c * 0.62, a * 0.66, c * 0.62, 0.6)
        q.band("Accent", f, inner, -0.1, 0.34, 0.25, 0.2)
        for k in range(3):
            q.slab(
                "Accent" if k % 2 == 0 else "Hardware",
                f @ Matrix.Translation((-a * 0.3 + k * a * 0.28, 0, 0.22)),
                [(-0.3, -c * 0.45), (0.3, -c * 0.45), (1.1, c * 0.45), (0.5, c * 0.45)],
                0.16,
                0.04,
            )
        for x in (-a * 0.82, a * 0.82):
            for y in (-c * 0.72, 0, c * 0.72):
                studs.bolt(f, x, y, 0.25, 0.26)
        for x in (-a * 0.4, a * 0.4):
            q.slab("Hardware", f @ Matrix.Translation((x, 0, -0.65)), box(-0.3, -c * 0.8, 0.3, c * 0.8), 0.4, 0.08)
    b.spots["tanks"] = [
        [
            list(w.mid(x0 + (x1 - x0) * at, u0 + 0.09) + Vector((0, 0, 0.25))),
            list(w.mid(x0 + (x1 - x0) * at, u1 - 0.085) + Vector((0, 0, 0.25))),
            (2.05, 1.85, 1.6)[n],
        ]
        for n, (x0, x1, u0, u1) in enumerate(BAYS)
        for at in (0.27, 0.73)
    ]
    b.shine = dict(Primary=(0.75, 0.42), Secondary=(0.7, 0.46), Accent=(0.55, 0.42), Hardware=(0.65, 0.45), Detail=(0.85, 0.36))
    return b
