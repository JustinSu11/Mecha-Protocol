"""Extinction rotor, "Deep Time", Fossil. Four pterosaur wings as blades: the massive wing finger bone is the leading spar, thick
panels of amber are stretched between bone struts behind it, and dark iron armor floats over the roots. The hub is a cracked
block of amber with an ammonite in it, held by iron claws. It stands on the mech (-z)."""

from kit.specials import *  # noqa: F403

GRADE = "Extinction"
PAINTS = dict(Primary="#3a3640", Accent="#9a6426", Ivory="#d2bf94", Hardware="#17131a", Detail="#948b80", Rock="#46301c")
GLOW = "#d28214"
MESHES = {
    "Primary.Fan": [("fan*", ("Primary", "Accent", "Ivory", "Hardware", "Detail", "Rock")), ("keepfan_amber", ("Rock",))],
    "Glow.Fan": [("fan*", ("Glow",)), ("keepfan_amber", ("Glow",))],
    "Primary": [("*", ("Primary", "Accent", "Ivory"))],
    "Hardware": [("*", ("Hardware", "Detail", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
PLAIN = 11000

HIGH = 2.6  # the height of the blades
P3 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z))


def amber_at(at):
    """Honey with light in it: dark red brown where it is thick, orange, and clouds that shine."""
    steps = ((0.3, 0.05, 0.0), (0.62, 0.16, 0.0), (0.92, 0.42, 0.01), (1.0, 0.74, 0.18))
    return steps, 0.56 + 1.15 * noise.noise(at * 0.3) + 0.45 * noise.noise(at * 0.85)


SHADES = {"Glow": lit(GLOW, amber_at)}


def zring(q, ch, z0, z1, r0, r1, c=0.16, sides=40):
    """A thick ring round the mast."""
    prof = [(z0, r0 + c), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0 + c), (z1 - c, r0), (z0 + c, r0)]
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, z) for i in range(sides)] for z, r in prof + prof[:1]],
        False,
    )


TRIM = []  # the node for the ridges, cracks and rivets, which only show close up


def bone(q, a, b, ra, rb, sides=12, bend=(0, 0, 0)):
    """A long bone: swollen ends, a waisted shaft, a ridge along its top."""
    a, b, bend = Vector(a), Vector(b), Vector(bend)
    prof = (
        (0, 0.9),
        (0.04, 1.45),
        (0.11, 1.5),
        (0.2, 1.02),
        (0.34, 0.8),
        (0.55, 0.76),
        (0.74, 0.86),
        (0.86, 1.22),
        (0.95, 1.36),
        (1, 0.85),
    )
    f = along(a, b)
    length = (b - a).length
    rings = []
    for t, k in prof:
        r = (ra + (rb - ra) * t) * k
        c = a.lerp(b, t) + bend * math.sin(math.pi * t)
        u, v = f.col[0].to_3d(), f.col[1].to_3d()
        rings.append([tuple(c + u * math.cos(TAU * i / sides) * r + v * math.sin(TAU * i / sides) * r * 0.86) for i in range(sides)])
    q.loft("Ivory", FLAT, rings)
    top = [a.lerp(b, t) + bend * math.sin(math.pi * t) + Vector((0, 0, (ra + (rb - ra) * t) * 0.74)) for t in (0.16, 0.34, 0.5, 0.66, 0.82)]
    pipe(TRIM[0], "Ivory", top, lambda t: (ra * 0.24) * (0.4 + math.sin(math.pi * t)), 6, 2)
    # old cracks across the shaft
    for t, turn in ((0.38, 0.5), (0.63, -0.4)):
        c = a.lerp(b, t) + bend * math.sin(math.pi * t)
        d = (b - a).normalized()
        across_ = d.cross(Vector(Z)).normalized()
        r = (ra + (rb - ra) * t) * 0.8
        pipe(
            TRIM[0],
            "Rock",
            [
                c + across_ * r * 0.9 + Vector((0, 0, r * 0.45)),
                c + d * turn * r + Vector((0, 0, r * 0.9)),
                c - across_ * r * 0.8 + Vector((0, 0, r * 0.5)),
            ],
            0.11,
            5,
            1,
        )


def knuckle(q, at, r):
    """The joint between two bones: an iron collar with a bronze pin."""
    at = Vector(at)
    spun(q, "Hardware", at - Vector((0, 0, r * 0.9)), at + Vector((0, 0, r * 0.9)), [(0, r * 0.7), (0.14, r), (0.86, r), (1, r * 0.7)], 16)
    for s in (-1, 1):
        spun(
            q,
            "Accent",
            at + Vector((0, 0, s * r * 0.82)),
            at + Vector((0, 0, s * (r * 0.9 + 0.32))),
            [(0, r * 0.62), (0.6, r * 0.56), (1, r * 0.3)],
            12,
        )


def claw(q, pts, r):
    q.horn("Hardware", pts, [r, r * 0.85, r * 0.55, 0.08], 8)
    spun(
        q,
        "Accent",
        Vector(pts[0]) - Vector((0, 0, r)),
        Vector(pts[0]) + Vector((0, 0, r)),
        [(0, r * 0.8), (0.2, r * 1.1), (0.8, r * 1.1), (1, r * 0.8)],
        10,
    )


# The leading spar: shoulder, elbow, wrist, then the four joints of the wing finger to the tip.
SPAR = ((8.6, 0.0), (12.6, 2.4), (16.6, 3.9), (21.2, 4.5), (25.0, 4.0), (27.8, 2.4), (29.6, -0.6))
THICK = (1.05, 0.95, 1.15, 0.92, 0.68, 0.46, 0.24)
# Where the struts reach the trailing edge, one for each joint of the spar that has one.
BACK = ((7.0, -4.6), (11.4, -8.2), (17.0, -9.2), (21.8, -7.8), (25.6, -5.6), (29.6, -0.6))
ROOTS = ((8.6, 0.0), (12.6, 2.4), (16.6, 3.9), (21.2, 4.5), (25.0, 4.0), (29.6, -0.6))


def drop(x, y):
    """The membrane hangs a little lower towards its back edge."""
    return HIGH - 0.075 * max(0.0, 2.5 - y)


def panel(q, i, flat):
    """One thick pane of amber between strut i and strut i + 1, with a scalloped back edge and veins in it."""
    a0, a1, b0, b1 = (Vector((*p, 0)) for p in (ROOTS[i], ROOTS[i + 1], BACK[i], BACK[i + 1]))
    n, m = 6, 4

    def at(s, t):
        """s from strut to strut, t from the spar to the back edge."""
        front = a0.lerp(a1, s)
        back = b0.lerp(b1, s)
        back = back + (front - back) * (0.2 * math.sin(math.pi * s))  # the scallop
        p = front.lerp(back, t)
        return Vector((p.x, p.y, drop(p.x, p.y)))

    rings = []
    for j in range(n + 1):
        s = 0.035 + 0.93 * j / n
        top = [
            at(s, t) + Vector((0, 0, 0.18 + 0.22 * math.sin(math.pi * s) * math.sin(math.pi * (0.1 + 0.8 * t))))
            for t in (k / m for k in range(m + 1))
        ]
        low = [at(s, t) - Vector((0, 0, 0.3)) for t in (k / m for k in range(m, -1, -1))]
        rings.append([tuple(v) for v in top + low])
    flat.loft("Glow", FLAT, rings)
    # the back edge: a tough bronze cord
    pipe(q, "Accent", [at(k / 10, 1.0) + Vector((0, 0, 0.05)) for k in range(11)], 0.3, 6, 1)
    # veins in the membrane, which run out towards the tip as a pterosaur's fibres do
    for k, s in enumerate((0.3, 0.68)):
        pts = [at(s - 0.22 + 0.34 * t, t) + Vector((0, 0, 0.44 - 0.14 * t)) for t in (0.08, 0.35, 0.62, 0.9)]
        pipe(flat, "Rock", pts, lambda t: 0.3 - 0.12 * t, 4, 1)
        fork = at(s - 0.22 + 0.34 * 0.4, 0.4)
        pipe(q, "Rock", [fork + Vector((0, 0, 0.42)), at(s + 0.1, 0.6) + Vector((0, 0, 0.36))], 0.11, 5, 1)


def blade(q, flat):
    """One wing, built out along +x with its front to +y."""
    for i in range(5):
        panel(q, i, flat)
    # struts of bone from the joints to the back edge
    for i in range(5):
        r, t = Vector((*ROOTS[i], 0)), Vector((*BACK[i], 0))
        mid = r.lerp(t, 0.5) + Vector((-0.5, 0, 0))
        pts = [Vector((v.x, v.y, drop(v.x, v.y) + lift)) for v, lift in ((r, 0.35), (mid, 0.55), (t, 0.25))]
        q.horn("Ivory", pts, [0.72 - 0.05 * i, 0.46 - 0.03 * i, 0.24], 8)
        end = pts[-1]
        spun(q, "Hardware", end - Vector((0, 0, 0.45)), end + Vector((0, 0, 0.45)), [(0, 0.34), (0.3, 0.52), (0.7, 0.52), (1, 0.34)], 8)
    # the spar
    for i in range(len(SPAR) - 1):
        a, b = Vector((*SPAR[i], HIGH + 0.25)), Vector((*SPAR[i + 1], HIGH + 0.25))
        d = (b - a).normalized()
        bone(q, a + d * 0.25, b - d * 0.25, THICK[i], THICK[i + 1] + 0.06, bend=(0, 0.3, 0.1))
        if i < 2:  # the second bone of the forearm, beside the first
            out = Vector((d.y, -d.x, 0))
            bone(q, a + out * 1.45 - Vector((0, 0, 0.35)), b + out * 1.35 - Vector((0, 0, 0.35)), 0.52, 0.5, 8)
    for i in (1, 2, 3, 4):
        knuckle(q, (*SPAR[i], HIGH + 0.25), THICK[i] * 1.12)
    spun(q, "Accent", (29.3, -0.2, HIGH + 0.2), (29.9, -1.6, HIGH + 0.0), [(0, 0.34), (0.5, 0.24), (1, 0.04)], 8)
    # three small fingers with claws at the wrist
    for k, (dx, dy) in enumerate(((-0.6, 1.0), (0.9, 1.05), (2.3, 0.7))):
        s = Vector((16.4 + 0.4 * k, 4.3, HIGH + 0.3 - 0.1 * k))
        claw(
            q,
            [s, s + Vector((dx, 1.5 + dy, 0.3)), s + Vector((dx + 1.0, 2.0 + dy, -0.1)), s + Vector((dx + 2.1, 1.4 + dy, -0.7))],
            0.55 - 0.06 * k,
        )
    # the sinew that draws the wing tight, from the shoulder to the wrist
    pipe(q, "Accent", [(8.0, 1.9, HIGH + 0.6), (11.5, 4.3, HIGH + 0.9), (15.8, 4.9, HIGH + 0.5)], 0.26, 6, 3)
    # the root: a flap hinge and a pitch sleeve in iron
    lug(q, Vector((7.6, -2.2, HIGH)), Vector((7.6, 2.2, HIGH)), 1.0)
    for x, r in ((6.0, 1.5), (7.0, 1.3), (8.6, 1.55)):
        spun(
            q,
            "Accent" if x == 7.0 else "Hardware",
            (x - 0.4, 0, HIGH),
            (x + 0.4, 0, HIGH),
            [(0, r - 0.25), (0.25, r), (0.75, r), (1, r - 0.25)],
            20,
        )
    spun(q, "Detail", (4.6, 0, HIGH), (9.4, 0, HIGH), [(0, 0.8), (1, 0.8)], 14)
    for s in (-1, 1):
        q.slab(
            "Primary",
            frame((0, 0, HIGH + s * 1.35), X, Y),
            [(4.4, -1.7), (7.0, -2.2), (10.0, -1.1), (10.0, 0.9), (7.0, 1.9), (4.4, 1.4)],
            0.42,
            0.14,
            both=True,
        )
        for x, y in ((6.0, -1.1), (6.0, 0.8), (8.8, -0.1)):
            TRIM[0].bolt(frame((x, y, HIGH + s * 1.35 + 0.22), X, Y), 0, 0, 0, 0.28)
    q.slab("Primary", frame((0, 0, HIGH - 1.0), X, Y), [(5.0, 1.0), (7.4, 1.0), (6.0, 3.8), (4.6, 3.6)], 0.55, 0.14)


def plates(q):
    """The armor of this grade floats: two iron plates over the root of a blade."""
    for outline, z in (
        ([(8.6, -3.0), (11.6, -4.6), (13.4, -2.0), (13.0, 2.2), (10.8, 3.6), (8.6, 1.8)], HIGH + 3.3),
        ([(14.4, -1.6), (17.4, -0.4), (21.8, 3.0), (21.4, 5.2), (16.6, 5.6), (13.9, 3.6)], HIGH + 2.7),
    ):
        f = frame((0, 0, z), X, Y)
        q.slab("Primary", f, outline, 0.6, 0.2, both=True)
        mid = sum((Vector(p) for p in outline), Vector((0, 0))) / len(outline)
        small = [tuple(mid + (Vector(p) - mid) * 0.66) for p in outline]
        q.slab("Primary", f @ Matrix.Translation((0, 0, 0.55)), small, 0.35, 0.14)
        q.band("Accent", f, outline, 0.3, 0.66, 0.6, 0.16)
        for p in small:
            v = mid + (Vector(p) - mid) * 0.74
            TRIM[0].bolt(f, v.x, v.y, 0.9, 0.28)
        # a low keel along it
        pipe(
            q,
            "Accent",
            [Vector((mid.x - 1.7, mid.y - 0.7, z + 0.9)), Vector((mid.x, mid.y, z + 1.25)), Vector((mid.x + 1.7, mid.y + 0.9, z + 0.9))],
            lambda t: 0.16 + 0.3 * math.sin(math.pi * t),
            6,
            3,
        )
        # the light of the field that holds it up
        pipe(q, "Glow", [Vector((mid.x - 1.5, mid.y - 0.8, z - 0.14)), Vector((mid.x + 1.5, mid.y + 0.4, z - 0.14))], 0.3, 6, 1)


def amber(p):
    """The block of amber on a spindle that stands still in the hollow hub, with an ammonite in it."""
    c = HIGH + 2.1
    rnd_ = random.Random(5)
    n = 14
    jag = [1 + rnd_.uniform(-0.09, 0.08) for _ in range(n)]
    rings = []
    for z, r, turn in ((c - 1.6, 3.5, 0), (c - 0.6, 4.55, 0.1), (c + 0.9, 4.45, 0), (c + 1.75, 3.7, 0.1), (c + 2.05, 2.6, 0.05)):
        rings.append([(math.cos(TAU * i / n + turn) * r * jag[i], math.sin(TAU * i / n + turn) * r * jag[i], z) for i in range(n)])
    p.loft("Glow", FLAT, rings)
    # the ammonite: a coil of ribbed chambers, dark inside the honey
    top = c + 2.2
    turns = 2.35
    coil_ = lambda t: Vector(
        (math.cos(t * TAU * turns) * 0.42 * math.exp(2.05 * t), math.sin(t * TAU * turns) * 0.42 * math.exp(2.05 * t), top)
    )
    pts = [coil_(k / 70) for k in range(71)]
    pipe(p, "Rock", pts, lambda t: 0.16 + 0.62 * t**1.4, 8, 1)
    for k in range(10, 70, 3):
        at, d = coil_(k / 70), (coil_((k + 1) / 70) - coil_((k - 1) / 70)).normalized()
        side = Vector((-d.y, d.x, 0))
        r = 0.2 + 0.62 * (k / 70) ** 1.4
        pipe(
            p,
            "Accent" if k % 6 == 4 else "Hardware",
            [at - side * r, at + Vector((0, 0, r * 1.02)) + d * r * 0.3, at + side * r],
            0.1 + 0.05 * (k / 70),
            5,
            2,
        )
    # cracks over the block
    for a in (0.5, 2.4, 3.7, 5.4):
        pts = [P3(a, 3.0, c + 2.08), P3(a + 0.16, 3.9, c + 1.75), P3(a - 0.05, 4.55, c + 0.9), P3(a + 0.12, 4.65, c - 0.4)]
        pipe(p, "Rock", pts, lambda t: 0.19 - 0.1 * t, 5, 1)


def build():
    b = Remake("ExtinctionRotor", (60, 60, 20), PAINTS, MESHES)
    p = b.main
    p.bevel = 0.05
    # ---- the foot, on the 10 stud cube
    p.slab("Primary", frame((0, 0, -10), X, Y), box(-5, -5, 5, 5, 1.6), 0.9, 0.24)
    p.slab("Hardware", frame((0, 0, -9.2), X, Y), box(-4.4, -4.4, 4.4, 4.4, 1.4), 0.45, 0.1)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            if x or y:
                p.bolt(frame((x * 4.0, y * 4.0, -9.2), X, Y), 0, 0, 0, 0.45)
    # ---- the gearbox: a drum of black iron with windows of amber, caged by four ribs of some huge animal
    spun(p, "Hardware", (0, 0, -9.0), (0, 0, -2.6), [(0, 3.4), (0.15, 3.1), (0.8, 2.7), (1, 2.9)], 28)
    for i in range(4):
        a = TAU * i / 4
        with p.placed(Matrix.Rotation(a, 4, "Z")):
            p.slab(
                "Glow",
                frame((2.86, -0.8, -7.6), Y, Z),
                [(0, 0.5), (0.5, 0), (1.1, 0), (1.6, 0.5), (1.6, 3.4), (1.1, 4.0), (0.5, 4.0), (0, 3.4)],
                0.3,
                0.08,
            )
            for z in (-6.6, -5.4, -4.2):
                p.bent("Hardware", [(3.3, -1.05, z), (3.3, 1.05, z)], [0.36, 0.36], 0.26, (0, 0, 1))
        a += TAU / 8
        rib = [P3(a, 4.3, -9.0), P3(a, 5.5, -6.8), P3(a, 5.3, -4.0), P3(a, 3.5, -2.2)]
        p.horn("Ivory", rib, [0.95, 0.85, 0.66, 0.34], 10)
        for k, r in ((0, 1.15), (3, 0.55)):
            spun(
                p,
                "Accent",
                rib[k] - Vector((0, 0, 0.45)),
                rib[k] + Vector((0, 0, 0.45)),
                [(0, r * 0.8), (0.3, r), (0.7, r), (1, r * 0.8)],
                12,
            )
    zring(p, "Primary", -2.8, -2.0, 1.8, 4.1, 0.2)
    zring(p, "Accent", -2.55, -2.3, 4.0, 4.35, 0.06)
    for i in range(12):
        p.bolt(frame(P3(TAU * i / 12, 3.4, -2.0), X, Y), 0, 0, 0, 0.28)
    # ---- the lower swash plate on three jacks
    zring(p, "Primary", -0.9, -0.3, 1.8, 4.0, 0.18)
    zring(p, "Detail", -0.72, -0.48, 3.9, 4.25, 0.07)
    for i in range(3):
        a = TAU * i / 3 + 0.4
        p.piston(P3(a, 4.4, -4.4), P3(a, 3.6, -0.8), 0.45, 0.4)
        p.slab("Primary", frame(P3(a, 2.4, -4.7), P3(a, 1), Z), box(0, -0.5, 2.4, 0.6, 0.25), 0.7, 0.14, both=True)
    spun(p, "Hardware", (0, 0, -2.2), (0, 0, HIGH + 0.8), [(0, 1.1), (1, 1.1)], 20)
    zring(p, "Accent", HIGH + 0.25, HIGH + 0.6, 1.0, 3.4, 0.1)
    amber(p)

    # ======== what spins ========
    f = b.node("fan", soft=0)
    flat = b.node("keepfan_amber", soft=0)  # the wing panes and their veins, whole on every mech
    zring(f, "Primary", 0.0, 0.6, 2.0, 4.0, 0.16)  # the upper swash plate
    zring(f, "Hardware", -0.2, HIGH - 0.6, 1.2, 1.8, 0.1, 28)  # the hollow mast
    zring(f, "Detail", 1.0, 1.35, 1.7, 2.05, 0.08, 28)
    # the hub: a heavy iron ring under the amber
    zring(f, "Primary", HIGH - 0.9, HIGH + 0.75, 4.75, 6.4, 0.3, 48)
    zring(f, "Accent", HIGH - 0.15, HIGH + 0.15, 6.3, 6.65, 0.08, 48)
    zring(f, "Hardware", HIGH - 1.5, HIGH - 0.9, 3.4, 5.6, 0.16, 48)
    for i in range(8):
        a = TAU * i / 8
        f.bent("Hardware", [P3(a, 1.6, HIGH - 1.4), P3(a, 4.9, HIGH - 0.9)], [1.0, 1.2], 0.7, (0, 0, 1))
    for i in range(24):
        f.bolt(frame(P3(TAU * (i + 0.5) / 24, 5.6, HIGH + 0.75), X, Y), 0, 0, 0, 0.26)
    for i in range(4):
        a = TAU * i / 4
        TRIM[:] = [b.node("fanfine", soft=0, ornament=True) if i == 0 else TRIM[0]]
        turned = Matrix.Rotation(a, 4, "Z")
        with f.placed(turned), flat.placed(turned), TRIM[0].placed(turned):
            blade(f, flat)
            plates(f)
            # the pitch link from the swash plate to the horn
            spun(f, "Detail", (3.6, 1.8, 0.5), (4.9, 3.0, HIGH - 0.8), [(0, 0.3), (1, 0.3)], 8)
            for v in ((3.6, 1.8, 0.5), (4.9, 3.0, HIGH - 0.8)):
                spun(
                    f,
                    "Hardware",
                    Vector(v) - Vector((0, 0, 0.35)),
                    Vector(v) + Vector((0, 0, 0.35)),
                    [(0, 0.3), (0.3, 0.5), (0.7, 0.5), (1, 0.3)],
                    8,
                )
            # a claw of dark iron that reaches up from the ring and hooks over the amber
            a2 = TAU / 8
            pts = [P3(a2, 6.0, HIGH + 0.4), P3(a2, 6.7, HIGH + 3.0), P3(a2, 5.5, HIGH + 5.2), P3(a2, 3.6, HIGH + 4.6)]
            f.horn("Hardware", pts, [1.25, 1.0, 0.7, 0.08], 8)
            pipe(f, "Accent", [v + P3(a2, 0.5 - 0.12 * k, 0.35) for k, v in enumerate(pts[:3])], lambda t: 0.24 - 0.1 * t, 6, 3)
            f.slab(
                "Primary",
                frame(P3(a2, 6.3, HIGH + 0.75), P3(a2 + math.pi / 2, 1), Z),
                [(-1.6, 0), (1.6, 0), (1.0, 1.1), (-1.0, 1.1)],
                0.6,
                0.14,
            )

    b.spots["tips"] = [list(Vector((29.6, -0.6, HIGH))), list(Vector((*BACK[2], drop(*BACK[2]))))]
    b.spots["amber"] = [0, 0, HIGH + 4.2]
    b.shine = dict(Primary=(0.75, 0.38), Accent=(0.85, 0.3), Ivory=(0.05, 0.62), Hardware=(0.7, 0.42), Detail=(0.8, 0.4), Rock=(0.2, 0.55))
    return b
