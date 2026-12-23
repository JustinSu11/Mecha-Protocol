"""RepairBeam of grade 2, Salvage: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 10, 0.5)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    b = Remake("SalvageRepairBeam", (8, 20, 8), PAINT, MESHES)
    p = b.main
    face_ = lambda o, t, u, e: frame(o, t, u) if Vector(t).cross(Vector(u)).dot(Vector(e)) > 0 else frame(o, -Vector(t), u)

    def block(ch, x0, x1, y0, y1, z0, z1, c=0.4):
        p.slab(
            ch,
            frame(((x0 + x1) / 2, (y0 + y1) / 2, z0), X, Y),
            box(-(x1 - x0) / 2, -(y1 - y0) / 2, (x1 - x0) / 2, (y1 - y0) / 2, c),
            z1 - z0,
            min(0.18, c / 2),
        )

    def kept(b):
        """A node the plain game model keeps as it is ("keep..." names): for the numbers and the big new bolts."""
        return dict((n[0], n[1]) for n in b.nodes).get("keep") or b.node("keep", (0, 0, 0))

    def kept_plate(q, f, w, h, th=0.3, cut=0.35, r=0.33, ch="Ivory"):
        """A small adapter plate with four cheap bolt heads, for a kept node."""
        q.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, cut), th, 0.08)
        n = (f.to_3x3() @ V(0, 0, 1)).normalized()
        for sx in (1, -1):
            for sy in (1, -1):
                o = f @ V(sx * (w / 2 - r * 1.45), sy * (h / 2 - r * 1.45), th - 0.04)
                spun(q, "Detail", o, o + n * 0.24, [(0, r), (0.6, r), (1, r * 0.6)], 6)

    def plain_number(q, f, text, h, ch="Hardware"):
        """The donor's number as whole bars (each over 0.6 studs, so the game model keeps them); one bar half gone."""
        w, t = h * 0.62, h * 0.17
        x = -(len(text) * (w + t) - t) / 2
        with q.readable(f):
            for n, c in enumerate(text):
                P = dict(
                    a=(0, h / 2 - t, w, h / 2),
                    g=(0, -t / 2, w, t / 2),
                    d=(0, -h / 2, w, -h / 2 + t),
                    f=(0, 0, t, h / 2),
                    b=(w - t, 0, w, h / 2),
                    e=(0, -h / 2, t, 0),
                    c=(w - t, -h / 2, w, 0),
                )
                for i, k in enumerate(SEG[c]):
                    x0, y0, x1, y1 = P[k]
                    if n == 0 and i == 3:
                        x1 = x0 + 0.68
                    q.slab(ch, f, box(x + x0, y0, x + x1, y1), 0.09 + 0.004 * i, 0.02)
                x += w + t * 1.5

    k = kept(b)

    def dial(q, f, r):
        """A dial off the donor: rim, pale face, marks and an orange needle."""
        o = f @ V(0, 0, 0)
        n = (f.to_3x3() @ V(0, 0, 1)).normalized()
        spun(
            q,
            "Accent",
            o - n * 0.2,
            o + n * r * 0.55,
            [(0, r), (0.5, r * 1.08), (0.85, r * 1.08), (1, r * 0.94), (0.99, r * 0.84), (0.8, r * 0.82)],
            16,
        )
        spun(q, "Ivory", o, o + n * r * 0.42, [(0, r * 0.84), (1, r * 0.84)], 16)
        for i in range(9):
            a = -0.7 + (math.pi + 1.4) * i / 8
            q.slab(
                "Hardware",
                f @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((r * 0.66, 0, r * 0.4)),
                box(-r * 0.11, -r * 0.03, r * 0.11, r * 0.03),
                r * 0.05,
                0.005,
            )
        q.slab(
            "Primary",
            f @ Matrix.Rotation(0.7, 4, "Z") @ Matrix.Translation((0, 0, r * 0.44)),
            [(-r * 0.2, -r * 0.07), (r * 0.62, -r * 0.02), (r * 0.62, r * 0.02), (-r * 0.2, r * 0.07)],
            r * 0.05,
            0.005,
        )
        spun(q, "Hardware", o + n * r * 0.42, o + n * r * 0.56, [(0, r * 0.12), (1, r * 0.1)], 8)

    NZ = 0.5

    def radial(a):
        return V(math.cos(a), 0, math.sin(a))

    # ---- the nozzle: a welding head off another machine, tapering to a fine tip
    spun(p, "Hardware", (0, 2.6, NZ), (0, 6.0, NZ), [(0, 1.3), (0.1, 1.5), (0.9, 1.4), (1, 1.1)], 24)
    flange(p, (0, 3.5, NZ), Y, 1.2, 2.25, 0.55, 8)
    spun(k, "Secondary", (0, 3.9, NZ), (0, 5.3, NZ), [(0, 1.55), (0.08, 1.75), (0.8, 1.7), (1, 1.45)], 14)
    spun(k, "Primary", (0, 5.25, NZ), (0, 7.9, NZ), [(0, 1.4), (0.1, 1.5), (1, 0.72)], 14)
    for y, r in ((6.0, 1.38), (6.6, 1.18)):
        spun(p, "Hardware", (0, y - 0.12, NZ), (0, y + 0.12, NZ), [(0, r - 0.1), (0.3, r + 0.1), (0.7, r + 0.08), (1, r - 0.14)], 20)
    spun(k, "Ivory", (0, 7.85, NZ), (0, 9.0, NZ), [(0, 0.85), (0.2, 0.82), (0.7, 0.55), (0.75, 0.68), (1, 0.62)], 12)
    spun(p, "Hardware", (0, 8.98, NZ), (0, 9.05, NZ), [(0, 0.4), (1, 0.34)], 12)
    # ---- three curved fingers, each cut from a different machine, on bolted roots
    for a, ch in ((math.pi / 2, "Primary"), (math.radians(210), "Secondary"), (math.radians(330), "Accent")):
        e = radial(a)
        t = V(-e.z, 0, e.x)
        P = lambda y, r: V(0, y, NZ) + e * r
        k.bent(ch, [P(4.1, 1.8), P(5.4, 2.55), P(7.0, 2.85), P(8.6, 2.45), P(9.8, 1.25)], [1.25, 1.1, 0.9, 0.72, 0.42], 0.5, t, 0.1)
        k.bent("Ivory", [P(4.0, 1.9), P(5.6, 2.9)], [1.5, 1.3], 0.3, t)
        for y, r in ((4.5, 2.45), (5.2, 2.9)):
            o = P(y, r - 0.08)
            n = (e * 1.0 - V(0, 0.6, 0)).normalized()
            spun(k, "Detail", o, o + n * 0.34, [(0, 0.34), (0.6, 0.32), (1, 0.2)], 6)
        spun(k, "Hardware", P(9.55, 1.45), P(10.0, 0.98), [(0, 0.28), (0.4, 0.36), (1, 0.14)], 8)
    # ---- the pump box: dark core clad in donors
    block("Hardware", -1.5, 1.6, -3.0, 2.7, -1.3, 1.9)
    f = frame((1.6, -0.2, 0.3), Y, Z)
    donor(p, "Secondary", f, [(-2.8, -1.65), (2.0, -1.65), (2.9, -0.8), (2.9, 1.65), (-2.8, 1.65)], 0.5, holes=((-2.3, 1.15), (2.4, 0.9)))
    plain_number(k, f @ Matrix.Translation((-1.0, -0.1, 0.48)), "64", 1.9)
    dial(k, f @ Matrix.Translation((1.55, 0.1, 0.55)), 0.95)
    donor(
        p,
        "Primary",
        frame((-1.5, -0.2, 0.3), (0, -1, 0), Z),
        box(-2.75, -1.6, 2.75, 1.6, 0.5),
        0.45,
        3,
        4.0,
        0.75,
        ((-2.3, 1.1), (2.3, -1.1)),
    )
    donor(p, "Primary", frame((0.05, -0.3, 1.9), X, Y), box(-1.75, -2.5, 1.75, 2.5, 0.5), 0.5, 3, 2.6, 0.65)
    adapter(p, frame((0.05, 2.45, 2.1), X, Y), 2.8, 0.8, 0.3, 0.2, 0.17, (3, 2))
    flange(p, (0, 2.85, NZ), Y, 1.0, 2.0, 0.45, 8)
    # ---- the hose reel at the back: two spoked wheels, a drum and the coiled hose
    RY, RZ, RR = -6.2, 1.15, 2.65
    spun(p, "Hardware", (-1.3, RY, RZ), (1.7, RY, RZ), [(0, 1.0), (0.1, 1.25), (0.9, 1.25), (1, 1.0)], 20)
    for x0, x1, ch in ((-1.75, -1.25, "Primary"), (1.65, 2.15, "Secondary")):
        n = 24
        prof = [(RR - 0.55, x0), (RR - 0.12, x0), (RR, x0 + 0.12), (RR, x1 - 0.12), (RR - 0.12, x1), (RR - 0.55, x1)]
        k.loft(ch, F, [[(x, RY + math.cos(TAU * i / n) * r, RZ + math.sin(TAU * i / n) * r) for r, x in prof] for i in range(n + 1)], False)
        for i in range(4):
            a = TAU * i / 4 + math.pi / 4
            d = V(0, math.cos(a), math.sin(a))
            o = V((x0 + x1) / 2, RY, RZ)
            k.bent("Ivory", [o + d * 0.5, o + d * (RR - 0.4)], [0.62, 0.5], 0.34, V(1, 0, 0).cross(d))
    for s, x in ((1, 2.1), (-1, -1.7)):
        spun(k, "Accent", (x, RY, RZ), (x + s * 0.55, RY, RZ), [(0, 1.0), (0.6, 0.95), (1, 0.6)], 12)
        spun(k, "Detail", (x + s * 0.5, RY, RZ), (x + s * 0.85, RY, RZ), [(0, 0.45), (1, 0.35)], 6)
    for i, x in enumerate((-0.85, -0.1, 0.65, 1.3)):
        R = 1.95 if i % 2 == 0 else 2.05
        k.loop("Gold", [V(x, RY + math.cos(TAU * j / 22) * R, RZ + math.sin(TAU * j / 22) * R) for j in range(22)], 0.4, 6)
    pipe(
        p,
        "Gold",
        [(0.65, RY, RZ + 2.05), (0.9, -4.2, 3.35), (0.9, -2.6, 3.35), (0.6, -0.6, 3.15), (0.2, 1.2, 2.9), (0, 3.0, 2.0)],
        0.34,
        10,
        4,
    )
    for y, z in ((-2.6, 3.35), (1.2, 2.9)):
        spun(
            k,
            "Detail",
            (0.8 if y < 0 else 0.2, y - 0.25, z),
            (0.8 if y < 0 else 0.2, y + 0.25, z),
            [(0, 0.45), (0.2, 0.55), (0.8, 0.55), (1, 0.45)],
            8,
        )
    # the reel stands on doubled brackets from two machines
    for x, c in ((2.55, "Primary"), (-2.1, "Accent")):
        for y in (-8.3, -3.9):
            twin_bracket(p, (x, y, -1.5), (x, RY, RZ), 0.4, X, 0.2, "Ivory", c)
    # ---- the chassis: a white beam off a truck, with a bolted adapter
    p.slab("Secondary", frame((0.05, -3.3, -1.75), X, Y), box(-1.5, -5.9, 1.5, 6.0, 0.4), 0.5, 0.12)
    for x in (-1.9, 2.3):
        block("Ivory", x - 0.45, x + 0.45, -8.8, -3.3, -1.75, -1.35, 0.15)
    block("Ivory", -2.3, 2.7, -8.7, -7.9, -1.72, -1.4, 0.1)
    block("Ivory", -2.3, 2.7, -4.3, -3.5, -1.72, -1.4, 0.1)
    # ---- the tank under it: off a fire truck, held by two straps
    TX, TZ = 0.1, -2.62
    spun(k, "Accent", (TX, -9.1, TZ), (TX, 0.6, TZ), [(0, 0.55), (0.04, 1.0), (0.1, 1.22), (0.9, 1.22), (0.96, 1.0), (1, 0.55)], 16)
    for y in (-4.6, -3.9):
        tube(p, "Hardware", [(y - 0.12, 1.18), (y - 0.12, 1.3), (y + 0.12, 1.3), (y + 0.12, 1.18)], 20, Matrix.Translation((TX, 0, TZ)))
    for y in (-7.2, -1.4):
        strap(p, [(TX + math.cos(a) * 1.35, y, TZ + math.sin(a) * 1.24) for a in (TAU * i / 14 for i in range(14))], Y, 0.8, 0.18)
        ratchet(p, (TX + 1.38, y, TZ), Z, X, 0.6)
        block("Ivory", TX - 0.5, TX + 0.5, y - 0.5, y + 0.5, -1.65, -1.2, 0.12)
    pipe(p, "Ivory", [(TX, 0.5, TZ), (TX, 1.9, TZ), (TX, 2.4, -1.8), (TX, 2.4, -0.8)], 0.36, 10, 3)
    spun(p, "Primary", (TX, 0.85, TZ), (TX, 1.5, TZ), [(0, 0.42), (0.2, 0.6), (0.8, 0.6), (1, 0.42)], 12)
    spun(p, "Ivory", (TX, -9.0, TZ), (TX, -9.75, TZ), [(0, 0.5), (0.5, 0.42), (0.6, 0.65), (1, 0.6)], 12)
    braid(p, [(1.9, -0.6, -1.2), (2.5, 0.8, -1.9), (2.0, 2.6, -1.8), (0.9, 3.2, -0.4)], 0.22, "Ivory", "Hardware")
    # ---- the bearing at the mech side
    lug(p, (-3.6, -0.6, 0.1), (-2.3, -0.6, 0.1), 1.75)
    flange(p, (-2.35, -0.6, 0.1), X, 1.0, 2.2, 0.5, 8)
    adapter(p, face_((-2.0, -0.6, 0.1), Y, Z, (-1, 0, 0)), 4.4, 3.0, 0.35, 0.6, 0.24, (3, 2))
    for ch, n, s in (("Primary", 24, 3), ("Secondary", 16, 5), ("Accent", 16, 8)):
        chips(p, n, s, ch, 0.6)
    look(b, **MAT)
    return b
