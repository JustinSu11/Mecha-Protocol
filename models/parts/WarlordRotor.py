"""Warlord rotor, "War Drum", set Red Banner. Four glaive blades (spine, bevel, battle notches, a back hook) turn on a taiko war
drum of red lacquer and iron, and a torn red banner trails from every blade root. The drum's crest glows. It stands on the mech (-z)."""

from kit.remake import *  # noqa: F403
from kit.specials import balance, meshes

GRADE = "Warlord"
PAINTS = dict(
    Primary="#a3142c", Secondary="#3b343c", Accent="#dca64a", Hardware="#141115", Detail="#878d9c", Foam="#c4215c", Ivory="#d9c7a4"
)
GLOW = "#ff4fa0"
MESHES = meshes({"Primary.Fan": [("fan", None), ("keepfan*", None), ("keepkeepfan*", None)], "Secondary.Fan": [("banners", None)]})
PLAIN = 11000

BLADE_Z = 3.2
# The glaive along its way out from the hub: x, the back of the spine, the cutting edge.
GLAIVE = (
    (12.6, -1.5, 1.6),
    (15.0, -1.9, 3.0),
    (17.0, -2.1, 3.9),
    (17.8, -2.15, 2.7),  # a notch from battle
    (18.6, -2.2, 4.3),
    (21.5, -2.3, 4.9),
    (22.2, -2.35, 3.6),  # and a second one
    (23.2, -2.4, 4.9),
    (25.0, -2.7, 4.3),
    (27.0, -3.3, 2.7),
    (28.6, -4.1, 0.4),
    (29.6, -4.9, -2.6),
)


WIDE = 1.35  # how much broader the blade is than drawn


def at_x(x):
    for a, b in zip(GLAIVE, GLAIVE[1:]):
        if x <= b[0]:
            k = max(0, (x - a[0]) / (b[0] - a[0]))
            return (a[1] + (b[1] - a[1]) * k) * WIDE, (a[2] + (b[2] - a[2]) * k) * WIDE
    return tuple(v * WIDE for v in GLAIVE[-1][1:])


def P3(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def zring(q, ch, z0, z1, r0, r1, c=0.16, sides=48):
    prof = [(z0, r0 + c), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0 + c), (z1 - c, r0), (z0 + c, r0)]
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, z) for i in range(sides)] for z, r in prof + prof[:1]],
        False,
    )


def glaive(q, flat):
    """One blade, along +x. Its cutting edge leads (+y)."""
    z = BLADE_Z
    xs = sorted({r[0] for r in GLAIVE} | {13.8, 16.0, 20.0, 24.0, 26.0, 27.8})
    body, bevel = [], []
    for x in xs:
        back, edge = at_x(x)
        wide = edge - back
        h = 0.95 - 0.55 * (x - 12.6) / 17
        line = edge - min(1.7, wide * 0.42)  # where the grind starts
        body.append(
            [
                (x, back, z - h * 0.55),
                (x, back + wide * 0.05, z + h * 0.75),
                (x, back + wide * 0.2, z + h),
                (x, line, z + h * 0.55),
                (x, line, z - h * 0.55),
                (x, back + wide * 0.2, z - h),
            ]
        )
        bevel.append([(x, line, z + h * 0.55), (x, edge, z), (x, line, z - h * 0.55)])
    flat.loft("Secondary", FLAT, body)
    flat.loft("Detail", FLAT, bevel)
    pipe(
        q,
        "Accent",
        [(x, at_x(x)[1] - min(1.7, (at_x(x)[1] - at_x(x)[0]) * 0.42), z + 0.6 - 0.2 * (x - 12) / 18) for x in xs[:-1]],
        0.16,
        6,
        1,
    )
    # a red lacquer panel along the spine, framed in brass, with a running cloud on it
    for side in (1, -1):
        lift = lambda x, s=side: z + s * (0.98 - 0.55 * (x - 12.6) / 17)
        xs_ = [13.4 + i for i in range(14)]
        lo = [(x, at_x(x)[0] + 0.7, lift(x)) for x in xs_]
        hi = [(x, at_x(x)[0] + 3.9 - 2.2 * max(0, x - 21) / 6, lift(x)) for x in xs_]
        rings = [
            [
                (a[0], a[1], a[2] - 0.2 * side),
                (a[0], a[1] + 0.2, a[2] + 0.15 * side),
                (b[0], b[1] - 0.2, b[2] + 0.15 * side),
                (b[0], b[1], b[2] - 0.2 * side),
            ]
            for a, b in zip(lo, hi)
        ]
        q.loft("Primary", FLAT, rings)
        for line in (lo, hi):
            pipe(q, "Accent", [(x, y, w + 0.12 * side) for x, y, w in line], 0.17, 6, 1)
    cloud = []
    for i in range(40):
        e = i / 39
        x = 14.2 + 11.0 * e
        cloud.append((x, at_x(x)[0] + 2.25 - 0.7 * e + 0.8 * math.sin(e * 5 * TAU) * (1 - 0.5 * e), z + 1.18 - 0.55 * (x - 12.6) / 17))
    pipe(q, "Accent", cloud, lambda t: 0.19 - 0.09 * t, 6, 1)
    # the thick spine and its hook, for pulling riders down
    pipe(q, "Hardware", [(x, at_x(x)[0], z) for x in xs], lambda t: 0.62 - 0.42 * t, 8, 1)
    hook = [(19.0, -2.6), (20.8, -4.4), (20.2, -6.2), (17.8, -8.4), (21.8, -7.8), (24.0, -5.4), (24.4, -3.0)]
    q.slab("Secondary", frame((0, 0, z - 0.3), X, Y), [Vector(p) for p in hook][::1], 0.6, 0.18, both=True)
    pipe(q, "Detail", [(x, y, z) for x, y in hook[1:5]], lambda t: 0.1 + 0.18 * math.sin(math.pi * t), 6, 1)
    spun(q, "Accent", (22.0, -5.3, z - 0.55), (22.0, -5.3, z + 0.55), [(0, 0.6), (0.3, 0.8), (0.7, 0.8), (1, 0.6)], 12)
    # socket, langets and the collar
    spun(q, "Hardware", (9.0, 0, z), (13.4, 0, z), [(0, 1.35), (0.1, 1.55), (0.75, 1.2), (0.85, 1.5), (1, 1.3)], 20)
    for x0 in (9.3, 10.7, 12.8):
        spun(q, "Accent", (x0, 0, z), (x0 + 0.5, 0, z), [(0, 1.6), (0.3, 1.82), (0.7, 1.82), (1, 1.6)], 20)
    for s in (1, -1):
        q.slab(
            "Detail",
            frame((0, 0, z + s * 1.0 - 0.18), X, Y),
            [(10.0, -0.9), (14.4, -0.75), (16.2, 0.0), (14.4, 0.75), (10.0, 0.9)],
            0.36,
            0.1,
            both=True,
        )
        for x in (10.6, 12.0, 14.0):
            q.bolt(frame((x, 0, z + s * 1.2), X, Y if s > 0 else (0, -1, 0)), 0, 0, 0, 0.26, "Accent")
    # the flap hinge at the drum, and the pitch horn
    lug(q, Vector((8.5, -1.7, z)), Vector((8.5, 1.7, z)), 0.85)
    for s in (-1, 1):
        q.slab(
            "Hardware",
            frame((0, 0, z + s * 1.15 - 0.22), X, Y),
            [(6.6, -1.6), (9.2, -1.3), (9.8, 0), (9.2, 1.3), (6.6, 1.6)],
            0.44,
            0.12,
            both=True,
        )
    q.bent("Detail", [(9.6, 0.8, z - 0.8), (9.0, 2.2, z - 1.2), (7.6, 2.8, z - 2.0)], [0.9, 0.8, 0.6], 0.5, (0, 0, 1))


def banner(q, a):
    """A torn war banner that hangs from a yard under the blade root and streams out behind it."""
    rnd_ = random.Random(int(a * 10) + 3)
    yard0, yard1 = P3(a, 8.2, 1.4), P3(a - 0.035, 18.6, 1.6)
    spun(q, "Hardware", yard0, yard1, [(0, 0.45), (0.95, 0.38), (1, 0.6)], 10)
    for k in (0.12, 0.55, 0.94):
        c = yard0.lerp(yard1, k)
        d = (yard1 - yard0).normalized()
        spun(q, "Accent", c - d * 0.25, c + d * 0.25, [(0, 0.55), (0.5, 0.72), (1, 0.55)], 10)
    spun(q, "Accent", yard1, yard1 + (yard1 - yard0).normalized() * 1.5, [(0, 0.62), (0.3, 0.75), (1, 0.05)], 8)
    n, m = 22, 10
    tail = [1.0, 0.93, 0.72, 0.86, 0.98, 0.9, 0.6, 0.55, 0.74, 0.92, 0.84]  # torn ends

    def cloth(e, v):
        long = 1.12 * (1 - (1 - tail[round(v * m)]) * max(0, (e - 0.45) / 0.55))
        u = e * long
        r = 9.0 + 7.6 * v + 2.2 * u * u + 0.8 * math.sin(u * 5.0 + 0.5) * u
        z = 1.3 - 1.2 * u - 1.2 * u * (v - 0.2) + 1.2 * u**0.6 * math.sin(u * 8.0 + v * 2.6)
        return P3(a - 0.035 * v - u, r - 0.3 * u, z)

    def sheet_(ch, e0, e1, v0, v1, lift, thick, steps=n):
        rings = []
        for i in range(steps + 1):
            e = e0 + (e1 - e0) * i / steps
            vs = [v0 + (v1 - v0) * j / m for j in range(m + 1)]
            up = [cloth(e, v) + Vector((0, 0, lift + thick)) for v in vs]
            down = [cloth(e, v) + Vector((0, 0, lift - thick)) for v in reversed(vs)]
            rings.append([tuple(p) for p in up + down])
        q.loft(ch, FLAT, rings)

    sheet_("Foam", 0.0, 1.0, 0.0, 1.0, 0.0, 0.09)
    # deep folds: darker stripes that run with the cloth
    for v in (0.25, 0.75):
        sheet_("Primary", 0.22, 0.66, v - 0.05, v + 0.05, 0.0, 0.12, 12)
    # the dark red top band, a brass hem and the war lord's three rings
    sheet_("Primary", 0.02, 0.2, 0.0, 1.0, 0.0, 0.15, 6)
    sheet_("Accent", 0.2, 0.235, 0.0, 1.0, 0.0, 0.19, 1)
    for v in (0.035, 0.965):
        pipe(q, "Primary", [cloth(i / 20 * 0.9, v) + Vector((0, 0, 0.14)) for i in range(21)], 0.22, 5, 1)
    # the war lord's crest: a ring round three commas
    at_ = lambda e, v: cloth(e, v) + Vector((0, 0, 0.2))
    pipe(q, "Ivory", [at_(0.45 + 0.14 * math.cos(TAU * i / 24), 0.5 + 0.3 * math.sin(TAU * i / 24)) for i in range(25)], 0.3, 6, 1)
    for k in range(3):
        a0 = TAU * k / 3
        comma = [
            at_(0.45 + r_ * 0.14 * math.cos(a0 + t_), 0.5 + r_ * 0.3 * math.sin(a0 + t_))
            for r_, t_ in ((0.45, 0), (0.55, 0.7), (0.6, 1.3), (0.68, 1.9))
        ]
        pipe(q, "Ivory", comma, lambda t: 0.6 * (1 - t) + 0.06, 6, 2)
    for v in (0.1, 0.5, 0.9):  # the cords that tie it to the yard
        p0 = cloth(0.0, v)
        coil(q, "Ivory", p0 + Vector((0, 0, -0.1)), p0 + Vector((0, 0, 0.7)), 0.45, 2, 0.1, 5, 10)
    rnd_.random()


def build():
    b = Remake("WarlordRotor", (60, 60, 20), PAINTS, MESHES)
    b.shine = dict(
        Primary=(0.45, 0.3), Secondary=(0.8, 0.34), Accent=(0.85, 0.34), Hardware=(0.6, 0.45), Detail=(0.65, 0.55), Foam=(0.05, 0.8)
    )
    p = b.main
    p.bevel = 0.05
    # ---- the foot
    p.slab("Hardware", frame((0, 0, -10), X, Y), box(-5, -5, 5, 5, 1.6), 0.8, 0.22)
    p.slab("Primary", frame((0, 0, -9.3), X, Y), box(-4.6, -4.6, 4.6, 4.6, 1.5), 0.45, 0.1)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            if x or y:
                p.bolt(frame((x * 3.9, y * 3.9, -8.9), X, Y), 0, 0, 0, 0.45, "Accent")
    # ---- the gearbox: an iron core wearing a skirt of lacquered lames, like armor, with a pink light in the gaps
    spun(p, "Hardware", (0, 0, -9.0), (0, 0, -2.6), [(0, 3.4), (0.7, 2.8), (1, 2.4)], 32)
    for i in range(6):
        a = TAU * i / 6 + TAU / 12
        out, side = P3(a, 1), P3(a + math.pi / 2, 1)
        for k in range(4):
            z = -3.0 - 1.35 * k
            r = 3.2 + 0.55 * k
            w = 1.45 + 0.28 * k
            f = frame(out * r + Vector((0, 0, z)), side, Vector((0, 0, 1)) - out * 0.55)
            p.slab("Primary", f, [(-w, -1.25), (-w * 0.4, -1.5), (w * 0.4, -1.5), (w, -1.25), (w * 0.85, 0.3), (-w * 0.85, 0.3)], 0.5, 0.12)
            pipe(p, "Accent", [f @ Vector((x * w, y, 0.55)) for x, y in ((-1, -1.22), (-0.4, -1.45), (0.4, -1.45), (1, -1.22))], 0.13, 6, 1)
            for x in (-0.5, 0.5):
                p.rivet(f, x * w, -0.5, 0.5, 0.2)
        g = P3(a + TAU / 12, 3.25)
        spun(p, "Glow", g + Vector((0, 0, -7.4)), P3(a + TAU / 12, 2.75, -3.2), [(0, 0.12), (0.2, 0.55), (0.8, 0.5), (1, 0.12)], 8)
    for z, r in ((-8.95, 5.3), (-3.0, 3.6)):
        zring(p, "Hardware", z - 0.1, z + 0.6, r - 1.3, r, 0.18)
        zring(p, "Accent", z + 0.15, z + 0.38, r - 0.15, r + 0.18, 0.05)
    # ---- swash plate on three jacks
    zring(p, "Secondary", -2.0, -1.3, 1.6, 4.4, 0.2)
    zring(p, "Accent", -1.8, -1.5, 4.3, 4.65, 0.08)
    for i in range(3):
        a = TAU * i / 3 + 0.6
        p.piston(P3(a, 5.2, -6.2), P3(a, 4.1, -1.8), 0.55, 0.4)
        lug(p, P3(a, 5.2, -6.2) - P3(a + math.pi / 2, 0.7), P3(a, 5.2, -6.2) + P3(a + math.pi / 2, 0.7), 0.55)
    # ---- the drum's crest stands still on a spindle: a brass boss with three glowing commas
    spun(p, "Hardware", (0, 0, -2.6), (0, 0, 6.2), [(0, 1.1), (1, 1.1)], 20)
    spun(p, "Hardware", (0, 0, 6.0), (0, 0, 7.0), [(0, 3.0), (0.3, 4.1), (0.8, 4.1), (1, 3.7)], 40)
    zring(p, "Accent", 6.7, 7.3, 3.35, 3.95, 0.14)
    for i in range(3):
        a0 = TAU * i / 3
        head = P3(a0, 1.85, 7.0)
        spun(p, "Glow", head, head + Vector((0, 0, 0.45)), [(0, 0.86), (0.6, 0.8), (1, 0.45)], 20)
        tail = [P3(a0 + 2.1 * e, 1.85 + 1.15 * math.sin(e * math.pi / 2) * (0.6 + 0.4 * e), 7.2) for e in (k / 10 for k in range(11))]
        pipe(p, "Glow", tail, lambda t: 0.56 * (1 - t) ** 0.8 + 0.05, 8, 1)
    for i in range(12):
        p.bolt(frame(P3(TAU * i / 12 + 0.13, 3.65, 7.25), X, Y), 0, 0, 0, 0.2, "Accent")

    # ======== what spins: the drum and its four blades ========
    f = b.node("fan", soft=0)
    drum = Matrix.Translation((0, 0, 3.2)) @ Matrix.Diagonal((0.88, 0.88, 1, 1)) @ Matrix.Translation((0, 0, -3.2))
    zring(f, "Hardware", -2.8, 0.6, 1.2, 1.9, 0.12, 24)  # the hollow mast
    zring(f, "Accent", -1.2, -0.5, 2.0, 4.0, 0.16)  # the upper swash plate
    with f.placed(drum):
        # the drum's shell: a bulging barrel of red lacquer, open around the spindle
        rows = ((0.3, 5.6), (1.2, 6.9), (2.4, 7.55), (3.3, 7.7), (4.2, 7.55), (5.4, 6.9), (6.3, 5.9))
        sides = 48
        f.loft(
            "Primary",
            FLAT,
            [[tuple(P3(TAU * i / sides, r, z)) for i in range(sides)] for z, r in rows]
            + [[tuple(P3(TAU * i / sides, 4.4, z)) for i in range(sides)] for z in (6.3, 0.3)]
            + [[tuple(P3(TAU * i / sides, 5.6, 0.3)) for i in range(sides)]],
            False,
        )
        for z, r in ((0.15, 5.75), (5.95, 6.3)):
            zring(f, "Secondary", z, z + 0.65, r - 0.7, r + 0.4, 0.16)
        zring(f, "Ivory", 6.2, 6.6, 4.3, 5.75, 0.1)  # the hide head
        zring(f, "Accent", 6.35, 6.8, 4.15, 4.55, 0.1)
        for z, r, turn in ((1.35, 7.0, 0.0), (5.2, 7.08, 0.06)):  # the big tacks
            for i in range(32):
                a = TAU * i / 32 + turn
                n = P3(a, 1)
                spun(f, "Accent", P3(a, r - 0.15, z), P3(a, r + 0.5, z), [(0, 0.45), (0.55, 0.4), (1, 0.14)], 8)
        for i in range(4):
            a = TAU * i / 4 + TAU / 8
            # an iron ring handle on its plate, between two blades
            base = P3(a, 7.6, 3.5)
            side = P3(a + math.pi / 2, 1)
            out = P3(a, 1)
            f.slab(
                "Secondary",
                frame(base - out * 0.1, side, Z),
                [(-1.5, -1.0), (0, -1.6), (1.5, -1.0), (1.5, 1.0), (0, 1.6), (-1.5, 1.0)],
                0.5,
                0.14,
            )
            ringpts = [
                base + out * (0.8 + 0.55 * (1 - math.cos(t))) + side * (1.5 * math.sin(t)) + Vector((0, 0, -1.5 + 1.5 * math.cos(t)))
                for t in (TAU * k / 20 for k in range(21))
            ]
            pipe(f, "Secondary", ringpts, 0.36, 8, 1)
            spun(f, "Accent", base, base + out * 1.1, [(0, 0.55), (0.7, 0.5), (1, 0.3)], 10)
            for k in (-1, 1):
                f.bolt(frame(base + side * k * 1.0 + out * 0.4, side, Z), 0, 0, 0, 0.24, "Accent")
    flat = b.node("keepfan_blade", soft=0)  # the blades themselves, whole on every mech
    for i in range(4):
        a = TAU * i / 4
        with f.placed(Matrix.Rotation(a, 4, "Z")), flat.placed(Matrix.Rotation(a, 4, "Z")):
            glaive(f, flat)
            spun(f, "Detail", (3.6, 2.2, -0.9), (7.6, 2.8, 1.2), [(0, 0.3), (1, 0.3)], 10)
    balance(b, "keepfan_blade")  # the blades reach furthest

    # ======== the banners ========
    c = b.node("banners", soft=0)
    for i in range(4):
        banner(c, TAU * i / 4)
    b.spots["tips"] = [29.0, BLADE_Z]
    return b
