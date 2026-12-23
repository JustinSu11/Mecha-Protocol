"""Salvage missile, "Jumper Cable". A missile welded from an oil drum and car doors, slung from a tow truck boom and jump-started by two batteries. y is forward, the mech is at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Salvage"
PAINTS = dict(
    Primary="#f2ae12",
    Secondary="#b9241b",
    Accent="#dfe3e2",
    Hardware="#18191c",
    Detail="#a9b0b5",
    Copper="#dd7f3a",
    Red="#e0261c",
    Gold="#ffd12a",
    Ivory="#e9e4d4",
    Foam="#1f5f8c",
)
MESHES = meshes()
GLOW = "#6496ff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    from kit.kit import _curve

    b = Remake("SalvageMissile", (16, 24, 14), PAINTS, MESHES)
    p = b.main
    rr = random.Random(5)
    V3 = Vector
    CX, CZ, R = 2.7, -0.2, 2.75

    def P(a, r, y):
        return V3((CX + math.cos(a) * r, y, CZ + math.sin(a) * r))

    def E(a):
        return V3((math.cos(a), 0, math.sin(a)))

    def T(a):
        return V3((-math.sin(a), 0, math.cos(a)))

    M = Matrix.Translation((CX, 0, CZ))

    def cyl(q, ch, y0, y1, prof, sides=40):
        spun(q, ch, (CX, y0, CZ), (CX, y1, CZ), prof, sides)

    def around(q, ch, y0, y1, r0, r1, c=0.1, sides=40):
        hoop(q, ch, y0, y1, r0, r1, c, sides, M)

    # ---- the body: a red oil drum with its rolling hoops and chimes, one end cut open for the tail
    cyl(p, "Secondary", -3.4, 5.6, [(0, R - 0.12), (0.02, R), (0.98, R), (1, R - 0.12)])
    for y in (-3.45, 5.3):
        around(p, "Detail", y, y + 0.34, R - 0.15, R + 0.22, 0.1)
    for y in (-0.6, 2.65):
        tube(p, "Secondary", [(y - 0.34, R - 0.05), (y - 0.2, R + 0.2), (y, R + 0.28), (y + 0.2, R + 0.2), (y + 0.34, R - 0.05)], 40, M)
    around(p, "Gold", 0.1, 1.9, R - 0.05, R + 0.07, 0.03)
    for k in range(12):  # black warning slashes on the yellow band
        a = TAU * k / 12
        p.bent(
            "Hardware", [P(a, R + 0.1, 0.16), P(a + 0.12, R + 0.1, 1.0), P(a + 0.24, R + 0.1, 1.84)], [0.55] * 3, 0.06, T(a + 0.12), 0.01
        )

    def plate(a, y, w, h, ch, t_=0.16, riv=True):
        f = face(P(a, R - 0.02, y), Y, T(a), E(a))
        p.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, 0.22), t_, 0.05)
        if riv:
            for i in (-1, 1):
                for j in (-1, 1):
                    p.rivet(f, i * (w / 2 - 0.25), j * (h / 2 - 0.25), t_, 0.13)
        return f

    f = plate(0.02, 3.95, 2.2, 1.9, "Ivory")
    label(p, f @ Matrix.Translation((0, 0, 0.14)), 1.6, 1.3, "Gold", 3, 2)
    plate(-0.9, -1.9, 1.6, 2.0, "Accent")
    plate(1.0, -2.0, 1.4, 1.7, "Detail")
    plate(2.5, 3.9, 1.8, 1.5, "Accent")
    for a in (0.55, -0.5):
        spun(p, "Hardware", P(a, R - 0.1, -2.0), P(a, R + 0.3, -2.0), [(0, 0.55), (0.6, 0.55), (0.65, 0.4), (1, 0.36)], 6)  # bungs
    for y in (-3.0, 5.0):
        for i in range(22):
            p.rivet(face(P(TAU * i / 22, R, y), Y, T(TAU * i / 22), E(TAU * i / 22)), 0, 0, 0, 0.12)

    # ---- the nose: a faceted cone welded from sheet, two colors, with a trailer hitch ball at the tip
    def facet(y0, y1, r0, r1, a0, a1, ch, th=0.2):
        q0 = [P(a0, r0, y0), P(a1, r0, y0), P(a1, r1, y1), P(a0, r1, y1)]
        q1 = [P(a0, r0 - th, y0), P(a1, r0 - th, y0), P(a1, max(r1 - th, 0.05), y1), P(a0, max(r1 - th, 0.05), y1)]
        p.loft(ch, F, [[tuple(v) for v in q1], [tuple(v) for v in q0]])

    for i in range(8):
        a0, a1 = TAU * i / 8, TAU * (i + 1) / 8
        facet(5.62, 8.1, R + 0.02, 2.05, a0 + 0.012, a1 - 0.012, "Accent" if i % 2 else "Secondary")
        facet(8.12, 10.6, 2.02, 0.75, a0 + 0.012, a1 - 0.012, "Secondary" if i % 2 else "Gold")
        bead(p, [P(a0, R + 0.02, 5.65), P(a0, 2.04, 8.1), P(a0, 0.76, 10.55)], 0.11, "Detail", 1)
    around(p, "Hardware", 8.0, 8.3, 1.8, 2.2, 0.06, 8)
    cyl(p, "Detail", 10.5, 11.1, [(0, 0.95), (0.5, 0.95), (0.55, 0.5), (1, 0.42)], 16)
    p.ball("Detail", (CX, 11.35, CZ), 0.6, 16)
    # ---- the tail: an exhaust can with the ignition coil behind a cage, and a muffler nozzle
    cyl(p, "Hardware", -3.6, -3.35, [(0, 2.3), (1, 2.5)])
    for y in (-5.9, -3.75):
        around(p, "Detail", y, y + 0.34, 1.55, 2.15, 0.08)
    for i in range(7):
        a = TAU * i / 7 + 0.45
        p.slab("Hardware", face(P(a, 1.86, -4.8), Y, T(a), E(a)), box(-1.1, -0.2, 1.1, 0.2, 0.06), 0.22, 0.05)
    cyl(p, "Copper", -5.6, -3.6, [(0, 0.5), (1, 0.5)], 16)
    coil(p, "Copper", (CX, -5.5, CZ), (CX, -3.75, CZ), 1.0, 7, 0.17, 6, 14)
    g = b.node("ign", (0, 0, 0))
    spun(g, "Glow", (CX, -5.55, CZ), (CX, -3.65, CZ), [(0, 0.55), (0.5, 0.66), (1, 0.55)], 14)
    b.spots["ign"] = [CX, -4.65, CZ]
    cyl(p, "Hardware", -6.3, -5.85, [(0, 1.9), (1, 2.2)], 24)
    tube(p, "Detail", [(-7.5, 0.95), (-7.5, 1.45), (-7.2, 1.75), (-6.3, 1.5), (-6.3, 0.95)], 28, M)
    boltring(p, (CX, -6.32, CZ), X, Z, 1.75, 6, 0.18)

    # ---- the fins: four cut from car doors, each with its window hole, handle and a mirror on one
    def fin(a, ch, k):
        e, t = E(a), T(a)
        o = P(a, R - 0.25, 0)
        o.y = 0

        def plane(th):
            return face(o + t * th, Y, e, t)  # x along the missile, y out from it

        def put(c, poly, th, up=0.0, ch2=None):
            poly = [(x, y * 0.92) for x, y in poly]
            p.slab(
                c,
                face(o + t * (up - th / 2), Y, e, t),
                poly if Vector(Y).cross(e).dot(t) > 0 else [(-x, y) for x, y in poly][::-1],
                th,
                0.05,
            )

        # body of the door below the window, then the window frame
        put(ch, [(-7.4, 0), (-2.2, 0), (-1.95, 2.35), (-8.0, 2.55)], 0.36)
        put(ch, [(-8.0, 2.55), (-7.35, 2.55), (-7.0, 3.75), (-7.75, 3.95)], 0.3)
        put(ch, [(-7.75, 3.95), (-7.0, 3.75), (-4.6, 3.4), (-4.4, 3.98)], 0.3)
        put(ch, [(-4.6, 3.4), (-2.75, 2.35), (-1.95, 2.35), (-4.4, 3.98)], 0.3)
        put("Foam", [(-7.35, 2.5), (-2.8, 2.35), (-4.6, 3.45), (-7.0, 3.78)], 0.12)
        put("Ivory", [(-6.4, 2.55), (-5.9, 2.54), (-5.0, 3.45), (-5.5, 3.5)], 0.16)
        put("Hardware", [(-7.75, 2.38), (-2.05, 2.2), (-2.0, 2.55), (-7.8, 2.75)], 0.5)
        for s in (1, -1):
            base = o + t * s * 0.18
            fs = face(base, Y, e, t * s)
            q = lambda x, y: (x, y) if Vector(Y).cross(e).dot(t * s) > 0 else (-x, y)

            def sl(c, pts, th, lift=0.0):
                pts2 = [q(x, y * 0.92) for x, y in pts]
                pts2 = pts2 if Vector(Y).cross(e).dot(t * s) > 0 else pts2[::-1]
                p.slab(c, fs @ Matrix.Translation((0, 0, lift)), pts2, th, 0.03)

            sl("Hardware", [(-7.0, 0.35), (-2.7, 0.35), (-2.65, 0.62), (-7.0, 0.62)], 0.1)
            sl("Detail", [(-4.3, 1.35), (-2.8, 1.35), (-2.8, 1.95), (-4.3, 1.95)], 0.14)
            sl("Hardware", [(-4.05, 1.52), (-3.05, 1.52), (-3.05, 1.76), (-4.05, 1.76)], 0.16, 0.12)
            sl("Gold" if k % 2 else "Secondary", [(-6.9, 0.95), (-4.9, 0.95), (-5.4, 2.0), (-6.9, 2.0)], 0.08)
            for x, y in ((-7.1, 0.2), (-5.6, 0.2), (-4.1, 0.2), (-2.5, 0.2), (-7.6, 2.2), (-2.35, 2.05)):
                v = q(x, y)
                p.rivet(fs, v[0], v[1], 0.02, 0.13)
        for y in (-6.6, -3.0):
            p.slab("Hardware", face(P(a, R - 0.15, y) - t * 0.45, Y, t, e), box(-0.55, 0, 0.55, 0.9, 0.1), 0.6, 0.08)
            p.bolt(face(P(a, R + 0.45, y), Y, t, e), 0, 0, 0, 0.22)

    for k, a in enumerate((math.radians(48), math.radians(132), math.radians(-150), math.radians(-33))):
        fin(a, "Accent" if k % 3 else "Accent", k)
    e, t = E(math.radians(48)), T(math.radians(48))
    o = P(math.radians(48), R + 1.7, -2.3)  # one door kept its mirror
    p.horn("Hardware", [o + V3((0, -0.2, 0)), o + t * -0.6 + V3((0, 0.5, 0))], [0.16, 0.14], 6)
    spun(
        p, "Hardware", o + t * -0.6 + V3((0, 0.3, 0)), o + t * -0.6 + V3((0, 1.25, 0)), [(0, 0.2), (0.25, 0.66), (0.9, 0.72), (1, 0.66)], 10
    )
    spun(p, "Detail", o + t * -0.6 + V3((0, 0.22, 0)), o + t * -0.6 + V3((0, 0.34, 0)), [(0, 0.55), (1, 0.55)], 10)
    # ---- tail lugs that the clamps bite: two copper tabs on bolted blocks
    lugs = []
    for a in (math.radians(23), math.radians(-9)):
        e, t = E(a), T(a)
        p.slab("Hardware", face(P(a, 1.9, -6.55), Y, t, e), box(-0.55, -0.55, 0.55, 0.55, 0.12), 0.7, 0.08)
        c = P(a, 3.05, -6.6)
        p.slab("Copper", face(P(a, 2.45, -6.6) - t * 0.14, Y, e, t), [(-0.55, 0), (0.55, 0), (0.5, 1.3), (-0.5, 1.3)], 0.28, 0.06)
        p.bolt(face(P(a, 2.62, -6.6), Y, T(a), E(a)), 0, 0, 0, 0.2) if False else None
        for s in (-1, 1):
            p.bolt(face(P(a, 2.85, -6.6) + t * 0.14 * s, Y, e, t * s), 0, 0, 0, 0.2, "Detail")
        lugs.append(P(a, 3.5, -6.6))
    b.spots["lugs"] = [list(v) for v in lugs]

    # ---- the clamps: toothed copper jaws, a coil spring and two insulated handles
    def clamp(tip, back, ch, side):
        tip, back = V3(tip), V3(back).normalized()
        s = V3((0, 0, 1)) if abs(back.z) < 0.8 else V3((1, 0, 0))
        s = (s - back * s.dot(back)).normalized() * side
        w = back.cross(s)
        hinge = tip + back * 1.45
        for u in (1, -1):
            jaw = [tip + s * u * 0.2, tip + back * 0.5 + s * u * 0.42, hinge + s * u * 0.3]
            p.bent("Copper", jaw, [0.62, 0.8, 0.9], 0.24, [w] * 3, 0.04)
            for i in range(4):
                q0 = tip + back * (i * 0.26) + s * u * (0.14 + i * 0.045)
                p.loft(
                    "Detail",
                    F,
                    [
                        [tuple(q0 + w * a + back * c) for a, c in ((-0.34, -0.1), (0.34, -0.1), (0.34, 0.1), (-0.34, 0.1))],
                        [
                            tuple(q0 - s * u * 0.2 + w * a + back * c)
                            for a, c in ((-0.3, -0.015), (0.3, -0.015), (0.3, 0.015), (-0.3, 0.015))
                        ],
                    ],
                )
            h = [hinge + s * u * 0.3, hinge + back * 0.7 - s * u * 0.15, hinge + back * 2.0 - s * u * 0.6]
            p.bent("Copper", [tip + back * 1.1 + s * u * 0.34, h[1]], [0.66, 0.6], 0.2, [w] * 2, 0.03)
            p.horn(ch, [h[1], hinge + back * 1.35 - s * u * 0.42, h[2]], [0.34, 0.46, 0.4], 10)
            for i in range(3):
                c = h[1].lerp(h[2], 0.3 + i * 0.28)
                spun(p, ch, c - back * 0.09, c + back * 0.09, [(0, 0.46), (0.3, 0.54), (0.7, 0.54), (1, 0.46)], 10)
        spun(p, "Detail", hinge - w * 0.58, hinge + w * 0.58, [(0, 0.2), (0.1, 0.3), (0.9, 0.3), (1, 0.2)], 10)
        coil(p, "Detail", hinge - w * 0.42, hinge + w * 0.42, 0.42, 5, 0.07, 5, 10)
        return hinge + back * 2.2

    ends = []
    for tip, ch, side, back in ((lugs[0], "Red", 1, (0.2, -0.97, 0.12)), (lugs[1], "Hardware", -1, (0.2, -0.97, -0.2))):
        ends.append(clamp(V3(tip) - V3(back).normalized() * 0.15, back, ch, side))

    # ---- two car batteries underneath with their posts on the outer side, in a welded tray with a hold-down bar
    def battery(y0, ch, k):
        x0, x1, z0, z1 = 0.2, 4.9, -6.65, -3.75
        y1 = y0 + 4.3
        p.slab(
            "Hardware",
            frame(((x0 + x1) / 2, (y0 + y1) / 2, z0), (1, 0, 0), (0, 1, 0)),
            box(-(x1 - x0) / 2, -2.15, (x1 - x0) / 2, 2.15, 0.3),
            z1 - z0 - 0.45,
            0.14,
        )
        p.slab(
            ch,
            frame(((x0 + x1) / 2, (y0 + y1) / 2, z1 - 0.55), (1, 0, 0), (0, 1, 0)),
            box(-(x1 - x0) / 2 - 0.14, -2.28, (x1 - x0) / 2 + 0.14, 2.28, 0.3),
            0.55,
            0.12,
        )
        for i in range(6):
            spun(
                p,
                "Gold",
                (x0 + 0.7, y0 + 0.55 + i * 0.64, z1 - 0.05),
                (x0 + 0.7, y0 + 0.55 + i * 0.64, z1 + 0.16),
                [(0, 0.26), (0.7, 0.26), (1, 0.18)],
                8,
            )
        f = face((x1, (y0 + y1) / 2, (z0 + z1) / 2 - 0.3), Y, Z, X)
        p.slab("Ivory" if k else "Gold", f, box(-1.7, -0.85, 1.7, 0.6, 0.15), 0.14, 0.04)
        for i in range(3):
            p.slab(
                "Hardware",
                f @ Matrix.Translation((-1.45 + i * 0.15, 0.28 - i * 0.36, 0.12)),
                box(0, -0.09, 2.6 - i * 0.5, 0.09),
                0.06,
                0.01,
            )
        p.slab(
            "Red",
            f @ Matrix.Translation((1.2, -0.45, 0.12)),
            [(0, -0.3), (0.3, 0.15), (0.05, 0.1), (0.2, 0.42), (-0.22, -0.05), (0.02, -0.02)],
            0.07,
            0.01,
        )
        for y in [y0 + 0.35 + i * 0.45 for i in range(9)]:
            p.slab("Hardware", frame((x1 - 0.05, y - 0.09, z0 + 0.1), (0, 1, 0), (0, 0, 1)), box(0, 0, 0.18, 0.55, 0.03), 0.18, 0.03)
        posts = []
        for y, c in ((y0 + 0.7, "Red"), (y1 - 0.7, "Hardware")):
            at = V3((x1, y, z1 - 0.28))
            spun(p, "Detail", at, at + V3((0.45, 0, 0)), [(0, 0.34), (0.4, 0.34), (0.45, 0.24), (1, 0.22)], 10)
            spun(p, c, at, at + V3((0.18, 0, 0)), [(0, 0.52), (1, 0.46)], 12)
            posts.append(at + V3((0.5, 0, 0)))
        return posts

    rear, front = battery(-6.1, "Secondary", 0), battery(-1.1, "Accent", 1)
    for y in (-6.45, -1.45, 3.55):
        p.slab("Primary", frame((2.55, y, -6.95), (1, 0, 0), (0, 1, 0)), box(-2.9, -0.25, 2.9, 0.25, 0.1), 0.4, 0.08)
    for x in (-0.15, 5.2):
        p.horn("Primary", [(x, -6.6, -6.75), (x, 3.7, -6.75)], [0.22, 0.22], 8)
    for y in (-4.0, 1.0):  # hold-down bars over the batteries on threaded rods
        p.slab("Detail", frame((-0.1, y - 0.2, -3.72), (1, 0, 0), (0, 1, 0)), box(0, 0, 5.4, 0.4, 0.06), 0.26, 0.06)
        for x in (-0.02, 5.2):
            spun(p, "Detail", (x, y, -6.8), (x, y, -3.3), [(0, 0.12), (1, 0.12)], 8)
            spun(p, "Hardware", (x, y, -3.5), (x, y, -3.28), [(0, 0.24), (1, 0.24)], 6)

    # the jumper cables: fat, red and black, from the posts to the clamps, and a bridge between the batteries
    def cable(ch, pts, r=0.27):
        pipe(p, ch, pts, r, 8, 6)
        for q_, q2 in ((pts[0], pts[1]), (pts[-1], pts[-2])):
            a = V3(q_)
            d = (V3(q2) - a).normalized()
            spun(p, "Copper", a, a + d * 0.5, [(0, r * 1.25), (1, r * 1.2)], 10)
            spun(p, ch, a + d * 0.45, a + d * 1.0, [(0, r * 1.3), (1, r * 1.05)], 10)

    cable(
        "Red",
        [
            rear[0],
            rear[0] + V3((1.3, -0.7, -0.2)),
            V3((5.6, -7.8, -4.4)),
            V3((5.2, -10.3, -1.0)),
            ends[0] + (ends[0] - lugs[0]).normalized() * 0.9,
            ends[0] - (ends[0] - lugs[0]).normalized() * 0.2,
        ],
    )
    cable(
        "Hardware",
        [
            rear[1],
            rear[1] + V3((1.2, -0.2, -0.6)),
            V3((6.2, -5.2, -6.4)),
            V3((5.2, -9.4, -6.0)),
            ends[1] + (ends[1] - lugs[1]).normalized() * 0.9,
            ends[1] - (ends[1] - lugs[1]).normalized() * 0.2,
        ],
    )
    cable(
        "Red",
        [front[0], front[0] + V3((1.1, -0.3, 0.1)), V3((6.6, -1.4, -5.6)), rear[0] + V3((1.6, 0.8, 0.4)), rear[0] + V3((0.3, 0.1, 0))],
        0.27,
    )
    cable(
        "Hardware",
        [
            front[1],
            front[1] + V3((1.2, 0.8, -0.3)),
            V3((5.4, 5.2, -5.6)),
            V3((2.0, 5.6, -5.4)),
            V3((-1.6, 4.0, -4.6)),
            V3((-3.6, 2.0, -2.8)),
        ],
        0.25,
    )
    # the voltmeter on the front battery's side: a round black dial with a live needle
    gx, gy, gz = 5.35, 4.45, -5.0
    spun(p, "Primary", (4.3, gy, gz), (gx, gy, gz), [(0, 1.2), (0.3, 1.3), (0.85, 1.42), (1, 1.32)], 28)
    spun(p, "Ivory", (gx - 0.05, gy, gz), (gx + 0.04, gy, gz), [(0, 1.1), (1, 1.1)], 28)
    tube(
        p,
        "Detail",
        [(-0.05, 1.08), (-0.05, 1.34), (0.18, 1.4), (0.3, 1.22), (0.12, 1.08)],
        28,
        Matrix.Translation((gx, gy, gz)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"),
    )
    for i in range(9):
        a = math.radians(25 + i * 16.25)
        d = V3((0, math.cos(a), math.sin(a)))
        p.bent(
            "Red" if i > 5 else "Hardware",
            [V3((gx + 0.07, gy, gz)) + d * 0.72, V3((gx + 0.07, gy, gz)) + d * 0.96],
            [0.1, 0.1],
            0.05,
            V3((0, -d.z, d.y)),
            0.01,
        )
    n = b.node("needle", (gx + 0.12, gy, gz - 0.15))
    n.slab("Red", frame((0, 0, 0), (0, 1, 0), (0, 0, 1)), [(-0.09, -0.2), (0.09, -0.2), (0.03, 1.0), (-0.03, 1.0)], 0.07, 0.01)
    spun(n, "Hardware", (0, 0, 0), (0.16, 0, 0), [(0, 0.2), (1, 0.14)], 10)
    # ---- the tow truck: a post on the bearing, a box boom that reaches over, a ram, a winch, sheaves, cable, hooks and slings
    lug(p, (-8, -1.0, 0), (-5.4, -1.0, 0), 2.9)
    p.slab("Hardware", frame((-5.5, -1.0, 0), (0, 1, 0), (0, 0, 1)), box(-4.2, -3.4, 4.2, 3.4, 0.9), 0.7, 0.15)
    # post
    p.slab("Primary", frame((-3.55, -4.2, -6.4), (1, 0, 0), (0, 1, 0)), box(-1.25, -1.15, 1.25, 1.15, 0.3), 11.9, 0.25)
    for z in (-5.7, -0.4, 3.9):
        p.slab("Hardware", frame((-3.55, -4.2, z), (1, 0, 0), (0, 1, 0)), box(-1.42, -1.32, 1.42, 1.32, 0.35), 0.55, 0.08)
    stripes(p, face((-2.28, -4.2, 1.9), Z, Y, X), 3.0, 1.9, 6, "Gold", "Hardware")
    p.slab("Hardware", frame((-3.6, -4.2, -6.75), (1, 0, 0), (0, 1, 0)), box(-1.5, -1.6, 4.0, 1.4, 0.3), 0.55, 0.1)
    for y in (-4.6,):
        p.horn("Primary", [(-3.0, y, -5.0), (0.3, y, -6.6)], [0.4, 0.4], 8)
    for z in (-2.6, 1.6):
        p.slab("Hardware", frame((-4.9, -4.2, z), (1, 0, 0), (0, 1, 0)), box(-0.3, -1.0, 0.6, 3.2, 0.1), 0.7, 0.08)

    # the boom: a heel at the post top, then across to the line over the missile
    def beam_(a, c_, w, h, ch="Primary", up=(0, 0, 1)):
        f = along(a, c_, up)
        L = (V3(c_) - V3(a)).length
        p.loft(ch, f, [[(x, y, z) for x, y in box(-w / 2, -h / 2, w / 2, h / 2, 0.25)] for z in (0, L)])

    ZB = 5.7
    beam_((-3.55, -4.3, 5.0), (CX, -3.6, ZB), 1.6, 1.5)
    beam_((CX, -5.4, ZB), (CX, 4.4, ZB), 1.5, 1.45)
    beam_((CX, 4.2, ZB), (CX, 8.3, ZB - 0.35), 1.1, 1.05, "Detail")
    p.slab("Hardware", frame((CX, -3.6, ZB - 1.0), (1, 0, 0), (0, 1, 0)), box(-1.15, -1.3, 1.15, 1.3, 0.35), 2.0, 0.14)
    for y in (-1.9, 1.4, 4.1):
        p.slab("Hardware", frame((CX, y + 0.2, ZB), (1, 0, 0), (0, 0, 1)), box(-1.0, -0.95, 1.0, 0.95, 0.25), 0.4, 0.08)
        boltring(p, (CX + 1.0, y, ZB), Y, Z, 0.42, 4, 0.13, 0.78)
    for s in (1, -1):
        for i in range(5):
            p.slab(
                "Hardware",
                face((CX + s * 0.76, -0.9 + i * 0.5, ZB), Y, Z, (s, 0, 0)),
                [(-0.3, -0.6), (-0.05, -0.6), (0.3, 0.6), (0.05, 0.6)],
                0.05,
                0.01,
            )
        for i in range(3):
            p.rivet(face((CX + s * 0.76, 2.2 + i * 0.65, ZB), Y, Z, (s, 0, 0)), 0, 0, 0, 0.15)
    # the hydraulic ram under the heel
    p.piston((-3.0, -4.6, 1.6), (0.9, -3.9, ZB - 0.75), 0.55, 0.4)
    pipe(p, "Hardware", [(-3.0, -5.2, 1.8), (-1.8, -5.6, 2.6), (-0.6, -4.8, 3.4), (-0.2, -4.2, 3.7)], 0.14, 6, 5)
    pipe(p, "Red", [(-2.6, -3.6, 1.6), (-1.6, -2.9, 2.4), (-0.3, -3.3, 3.1)], 0.14, 6, 5)
    # the winch at the back of the boom: a drum wound with wire rope between two flanges
    wy = -6.6
    for s in (-1, 1):
        spun(p, "Hardware", (CX + s * 1.25, wy, ZB - 0.1), (CX + s * 1.6, wy, ZB - 0.1), [(0, 1.15), (0.5, 1.2), (1, 0.9)], 24)
        boltring(p, (CX + s * 1.62, wy, ZB - 0.1), Y, Z, 0.62, 5, 0.14)
    spun(p, "Detail", (CX - 1.3, wy, ZB - 0.1), (CX + 1.3, wy, ZB - 0.1), [(0, 0.55), (1, 0.55)], 20)
    coil(p, "Detail", (CX - 1.15, wy, ZB - 0.1), (CX + 1.15, wy, ZB - 0.1), 0.68, 9, 0.14, 5, 12)
    spun(p, "Secondary", (CX + 1.6, wy, ZB - 0.1), (CX + 3.0, wy, ZB - 0.1), [(0, 0.7), (0.1, 0.9), (0.8, 0.9), (1, 0.6)], 20)
    spun(p, "Gold", (CX + 2.2, wy, ZB - 0.1), (CX + 2.45, wy, ZB - 0.1), [(0, 0.98), (1, 0.98)], 20)
    for s in (-1, 1):
        p.slab(
            "Primary",
            frame((CX + s * 0.95 - 0.15, wy - 1.0, ZB - 0.9), (0, 1, 0), (0, 0, 1)),
            [(0, 0), (2.4, 0), (2.4, 0.6), (1.3, 1.0), (0.2, 0.8)],
            0.3,
            0.06,
        )

    def sheave(y, z, r=0.8):
        spun(p, "Detail", (CX - 0.2, y, z), (CX + 0.2, y, z), [(0, r), (0.3, r), (0.5, r * 0.7), (0.7, r), (1, r)], 20)
        spun(p, "Gold", (CX - 0.65, y, z), (CX + 0.65, y, z), [(0, 0.22), (1, 0.22)], 8)
        for s in (-1, 1):
            p.slab(
                "Hardware", face((CX + s * 0.42, y, z), Y, Z, (s, 0, 0)), [(-0.4, -0.4), (0.4, -0.4), (0.55, 0.9), (-0.55, 0.9)], 0.18, 0.04
            )

    sheave(8.6, ZB - 0.45)
    sheave(-2.0, ZB - 1.05, 0.6)
    pipe(
        p,
        "Hardware",
        [(CX, wy, ZB + 0.65), (CX, -4.0, ZB + 0.9), (CX, 4.0, ZB + 0.85), (CX, 8.6, ZB + 0.42), (CX, 9.15, ZB - 0.2), (CX, 8.9, ZB - 1.1)],
        0.13,
        6,
        4,
    )

    # the slings around the drum, each on a hook from a short chain
    def hook(at, d=1):
        at = V3(at)
        p.horn(
            "Gold",
            [at, at + V3((0, 0, -0.55)), at + V3((0, 0.32 * d, -0.95)), at + V3((0, 0.65 * d, -0.7)), at + V3((0, 0.55 * d, -0.35))],
            [0.22, 0.24, 0.22, 0.17, 0.1],
            8,
        )
        p.loop("Detail", [at + V3((math.cos(a) * 0.26, 0, math.sin(a) * 0.26 + 0.18)) for a in [TAU * i / 8 for i in range(8)]], 0.09, 6)

    def chain(a, c_, r=0.3):
        a, c_ = V3(a), V3(c_)
        n_ = max(1, int((c_ - a).length / (r * 1.5)))
        for i in range(n_):
            o = a.lerp(c_, (i + 0.5) / n_)
            u = V3((1, 0, 0)) if i % 2 else V3((0, 1, 0))
            w = (c_ - a).normalized()
            p.loop("Detail", [o + u * math.cos(t) * r * 0.62 + w * math.sin(t) * r for t in [TAU * j / 8 for j in range(8)]], 0.08, 5)

    for y in (-1.95, 4.25):
        around(p, "Hardware", y - 0.42, y + 0.42, R + 0.1, R + 0.36, 0.06)
        around(p, "Gold", y - 0.1, y + 0.1, R + 0.3, R + 0.42, 0.03)
        chain((CX, y, ZB - 0.7), (CX, y, CZ + R + 1.25))
        hook((CX, y, CZ + R + 1.45))
        p.slab("Detail", frame((CX - 0.5, y - 0.35, CZ + R + 0.3), (1, 0, 0), (0, 1, 0)), box(0, 0, 1.0, 0.7, 0.2), 0.3, 0.06)
        p.loop(
            "Detail",
            [V3((CX + math.cos(a) * 0.42, y, CZ + R + 0.62 + math.sin(a) * 0.34)) for a in [TAU * i / 10 for i in range(10)]],
            0.12,
            6,
        )
    chain((CX, 8.9, ZB - 1.15), (CX, 8.9, ZB - 1.9))
    hook((CX, 8.9, ZB - 2.05), -1)
    # the beacon on the boom heel, and a work lamp at the tip
    bx, by, bz = 0.2, -3.9, 6.0
    spun(p, "Hardware", (bx, by, 5.6), (bx, by, 6.25), [(0, 0.8), (0.6, 0.95), (1, 0.85)], 20)
    spun(p, "Hardware", (bx, by, 7.15), (bx, by, 7.0 + 0.45), [(0, 0.8), (0.6, 0.6), (1, 0.2)], 20) if False else None
    spun(p, "Detail", (bx, by, 6.25), (bx, by, 6.4), [(0, 0.7), (1, 0.65)], 16)
    # the amber lamp dome, ribbed like the glass of a warning beacon
    spun(
        p,
        "Gold",
        (bx, by, 6.36),
        (bx, by, 7.36),
        [(0, 0.6), (0.08, 0.68), (0.14, 0.6), (0.45, 0.58), (0.5, 0.64), (0.55, 0.56), (0.8, 0.42), (0.95, 0.2), (1, 0.05)],
        20,
    )
    b.spots["beacon"] = [bx, by, 6.62]
    for i in range(3):
        a = TAU * i / 3
        pipe(
            p,
            "Detail",
            [
                (bx + math.cos(a) * 0.72, by + math.sin(a) * 0.72, 6.2),
                (bx + math.cos(a) * 0.72, by + math.sin(a) * 0.72, 7.0),
                (bx, by, 7.14),
            ],
            0.07,
            5,
            1,
        )
    spun(p, "Hardware", (CX + 0.7, 6.9, ZB - 0.2), (CX + 0.9, 7.9, ZB - 0.35), [(0, 0.3), (0.3, 0.55), (1, 0.6)], 12)
    # a toolbox under the post, and a number plate
    p.slab("Secondary", frame((-3.0, -8.2, -6.6), (1, 0, 0), (0, 1, 0)), box(-1.5, -1.5, 1.5, 1.6, 0.25), 2.0, 0.14)
    p.slab("Hardware", frame((-3.0, -8.2, -4.62), (1, 0, 0), (0, 1, 0)), box(-1.55, -1.55, 1.55, 1.65, 0.25), 0.28, 0.06)
    p.horn("Detail", [(-3.6, -8.2, -4.35), (-3.6, -8.2, -3.8), (-2.4, -8.2, -3.8), (-2.4, -8.2, -4.35)], [0.14] * 4, 6)
    label(p, face((-1.47, -8.2, -5.6), Y, Z, X), 2.2, 1.1, "Gold", 2, 6)
    p.horn("Primary", [(-3.4, -7.4, -5.6), (-3.55, -5.0, -5.6)], [0.5, 0.5], 8)
    b.shine = dict(
        Primary=(0.2, 0.5),
        Secondary=(0.15, 0.55),
        Accent=(0.3, 0.5),
        Hardware=(0.5, 0.5),
        Detail=(0.85, 0.35),
        Copper=(0.9, 0.28),
        Red=(0.1, 0.42),
        Gold=(0.15, 0.45),
        Ivory=(0, 0.55),
        Foam=(0.1, 0.5),
    )
    chips(p, 45, 3, "Secondary", 0.8)
    chips(p, 30, 4, "Primary", 0.7)
    chips(p, 30, 6, "Accent", 0.8)
    return b
