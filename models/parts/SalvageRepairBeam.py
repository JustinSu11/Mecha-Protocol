"""RepairBeam of grade 2, Salvage: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 10, 0.5)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 10500


def lean(q):
    """The game shows one model of this grade, so every shape is built low and clean in a "keep" node: nothing gets reduced,
    and nothing tears. Lathed pieces get as many sides as their size needs, and a bolt is a hex head on a washer."""
    full = q.turned

    def turned(ch, a, b, prof, sides=24):
        r = max(r for _, r in prof)
        full(ch, a, b, prof, min(sides, 14 if r >= 1.5 else 10 if r >= 0.75 else 8 if r >= 0.45 else 6))

    def bolt(place, x, y, z, r=0.34, channel="Detail"):
        m = place @ Matrix.Translation((x, y, z))
        for n, rings in ((6, ((1.3, -0.1), (1.3, 0.65))), (6, ((1, 0.6), (0.85, 1.25)))):
            q.loft(channel, m, [[(math.cos(TAU * i / n) * r * k, math.sin(TAU * i / n) * r * k, h * r) for i in range(n)] for k, h in rings])

    q.turned, q.bolt = turned, bolt


def build():
    b = Remake("SalvageRepairBeam", (8, 20, 8), PAINT, MESHES)
    p = b.node("keep", soft=0)
    full = p.turned
    lean(p)
    face_ = lambda o, t, u, e: frame(o, t, u) if Vector(t).cross(Vector(u)).dot(Vector(e)) > 0 else frame(o, -Vector(t), u)

    def block(ch, x0, x1, y0, y1, z0, z1, c=0.4):
        p.slab(
            ch,
            frame(((x0 + x1) / 2, (y0 + y1) / 2, z0), X, Y),
            box(-(x1 - x0) / 2, -(y1 - y0) / 2, (x1 - x0) / 2, (y1 - y0) / 2, c),
            z1 - z0,
            min(0.18, c / 2),
        )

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

    k = p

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
        spun(q, "Ivory", o, o + n * r * 0.52, [(0, r * 0.78), (1, r * 0.78)], 16)
        for i in range(9):
            a = -0.7 + (math.pi + 1.4) * i / 8
            q.slab(
                "Hardware",
                f @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((r * 0.66, 0, r * 0.5)),
                box(-r * 0.11, -r * 0.03, r * 0.11, r * 0.03),
                r * 0.05,
                0.005,
            )
        q.slab(
            "Primary",
            f @ Matrix.Rotation(0.7, 4, "Z") @ Matrix.Translation((0, 0, r * 0.54)),
            [(-r * 0.2, -r * 0.07), (r * 0.62, -r * 0.02), (r * 0.62, r * 0.02), (-r * 0.2, r * 0.07)],
            r * 0.05,
            0.005,
        )
        spun(q, "Hardware", o + n * r * 0.52, o + n * r * 0.68, [(0, r * 0.12), (1, r * 0.1)], 8)

    NZ = 0.5

    def radial(a):
        return V(math.cos(a), 0, math.sin(a))

    # ---- the nozzle: a welding head off another machine, tapering to a fine tip
    spun(p, "Hardware", (0, 2.6, NZ), (0, 6.0, NZ), [(0, 1.3), (0.1, 1.5), (0.9, 1.4), (1, 1.1)], 24)
    # the collar: two clean rings with six bolts
    for y0 in (3.22, 3.66):
        spun(p, "Ivory", (0, y0, NZ), (0, y0 + 0.28, NZ), [(0, 1.2), (0, 2.13), (0.3, 2.25), (0.7, 2.25), (1, 2.13), (1, 1.2), (0, 1.2)], 16)
    for i in range(6):
        a = TAU * i / 6
        for y, way in ((3.94, 1),):
            p.bolt(frame(V(math.cos(a) * 1.9, y, NZ + math.sin(a) * 1.9), (-way, 0, 0), Z), 0, 0, 0, 0.24)
    spun(k, "Secondary", (0, 3.9, NZ), (0, 5.3, NZ), [(0, 1.55), (0.08, 1.75), (0.8, 1.7), (1, 1.45)], 14)
    spun(k, "Primary", (0, 5.25, NZ), (0, 7.9, NZ), [(0, 1.4), (0.1, 1.5), (1, 0.72)], 14)
    # black stripes as closed bands, with the cone's own 14 sides, 0.15 studs off it
    cone = lambda y: 1.5 - (y - 5.515) * 0.78 / 2.385
    for y0, y1 in ((5.85, 6.15), (6.5, 6.8)):
        full("Hardware", (0, y0, NZ), (0, y1, NZ), [(0, cone(y0) - 0.08), (0, cone(y0) + 0.15), (1, cone(y1) + 0.15), (1, cone(y1) - 0.08), (0, cone(y0) - 0.08)], 14)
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
    adapter(p, frame((0.05, 2.45, 2.1), X, Y), 2.8, 0.8, 0.3, 0.2, 0.17, (2, 2))
    spun(p, "Ivory", (0, 2.62, NZ), (0, 3.08, NZ), [(0, 1.88), (0.25, 2.0), (0.75, 2.0), (1, 1.88)], 16)
    # ---- the hose reel at the back: two spoked wheels, a drum and the coiled hose
    RY, RZ, RR = -6.2, 1.15, 2.65
    spun(p, "Hardware", (-1.3, RY, RZ), (1.7, RY, RZ), [(0, 1.0), (0.1, 1.25), (0.9, 1.25), (1, 1.0)], 20)
    for x0, x1, ch in ((-1.75, -1.25, "Primary"), (1.65, 2.15, "Secondary")):
        n = 16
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
        k.loop("Gold", [V(x, RY + math.cos(TAU * j / 14) * R, RZ + math.sin(TAU * j / 14) * R) for j in range(14)], 0.4, 5)
    pipe(p, "Gold", [(0.65, RY, RZ + 2.05), (0.9, -4.2, 3.35), (0.9, -2.6, 3.35), (0.6, -0.6, 3.15), (0.2, 1.2, 2.9), (0, 3.0, 2.0)], 0.34, 8, 3)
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
            # a flat foot with a bolt
            out = 0.2 if x > 0 else -0.2
            block("Ivory", x - 0.6, x + 0.6, y - 0.85, y + 0.85, -1.72, -1.28, 0.12)
            p.bolt(frame((x + out, y - 0.6 if y < -6 else y + 0.6, -1.28), X, Y), 0, 0, 0, 0.24)
    # ---- the chassis: a white beam off a truck, with a bolted adapter
    p.slab("Secondary", frame((0.05, -3.3, -1.75), X, Y), box(-1.5, -5.9, 1.5, 6.0, 0.4), 0.5, 0.12)
    for x in (-1.9, 2.3):
        block("Ivory", x - 0.45, x + 0.45, -8.8, -3.3, -1.75, -1.35, 0.15)
    block("Ivory", -2.3, 2.7, -8.7, -7.9, -1.72, -1.4, 0.1)
    block("Ivory", -2.3, 2.7, -4.3, -3.5, -1.72, -1.4, 0.1)
    # ---- the tank under it: off a fire truck, held by two straps
    TX, TZ = 0.1, -2.62
    at = Matrix.Translation((TX, 0, TZ))
    turn = [(math.cos(TAU * i / 14), math.sin(TAU * i / 14)) for i in range(14)]
    skin = [(-8.6, 0.6), (-8.4, 1.0), (-8.1, 1.22), (0.1, 1.22), (0.4, 1.0), (0.6, 0.55)]
    p.loft("Accent", at, [[(c * r, y, s * r) for c, s in turn] for y, r in skin])
    for y in (-6.7, -4.2, -1.4):  # three straps that lie on it
        tube(p, "Gold", [(y - 0.4, 1.17), (y - 0.34, 1.4), (y + 0.34, 1.4), (y + 0.4, 1.17)], 14, at)
        ratchet(p, (TX + 1.4, y, TZ), Z, X, 0.55)
        block("Ivory", TX - 0.5, TX + 0.5, y - 0.45, y + 0.45, -1.65, -1.2, 0.12)
    # the valve: collar, short neck, round hand wheel, and a hose to the nozzle
    spun(p, "Ivory", (TX, -8.55, TZ), (TX, -9.0, TZ), [(0, 0.72), (0.6, 0.72), (1, 0.55)], 12)
    spun(p, "Ivory", (TX, -8.95, TZ), (TX, -9.6, TZ), [(0, 0.36), (1, 0.36)], 10)
    spun(p, "Primary", (TX, -9.18, TZ), (TX, -9.48, TZ), [(0, 0.42), (0.2, 0.52), (0.8, 0.52), (1, 0.42)], 10)
    tube(p, "Primary", [(-9.82, 0.62), (-9.82, 0.8), (-9.74, 0.88), (-9.62, 0.88), (-9.56, 0.8), (-9.56, 0.62)], 14, at)
    for d in ((1, 0), (0, 1)):
        p.slab("Primary", frame((TX, -9.69, TZ), (d[0], 0, d[1]), (-d[1], 0, d[0])), box(-0.68, -0.11, 0.68, 0.11), 0.1, 0.02)
    spun(p, "Detail", (TX, -9.5, TZ), (TX, -9.92, TZ), [(0, 0.24), (1, 0.2)], 6)
    hose = pipe(p, "Gold", [(TX - 0.3, -9.25, TZ), (-1.3, -9.15, TZ), (-1.55, -7.8, TZ), (-1.6, -4.0, TZ), (-1.6, 0.4, TZ), (-1.45, 2.3, -1.6), (-0.9, 3.35, -0.5)], 0.24, 8, 3)
    for a, c in ((hose[0], hose[1]), (hose[-1], hose[-2])):
        spun(p, "Ivory", a, a + (c - a).normalized() * 0.5, [(0, 0.32), (0.3, 0.38), (1, 0.3)], 8)
    pipe(p, "Ivory", [(TX, 0.5, TZ), (TX, 1.9, TZ), (TX, 2.4, -1.8), (TX, 2.4, -0.8)], 0.36, 10, 3)
    spun(p, "Primary", (TX, 0.85, TZ), (TX, 1.5, TZ), [(0, 0.42), (0.2, 0.6), (0.8, 0.6), (1, 0.42)], 12)
    hose = pipe(p, "Ivory", [(1.9, -0.6, -1.2), (2.5, 0.8, -1.9), (2.0, 2.6, -1.8), (0.9, 3.2, -0.4)], 0.22, 8, 3)
    for a, c in ((hose[0], hose[1]), (hose[-1], hose[-2])):
        spun(p, "Hardware", a, a + (c - a).normalized() * 0.55, [(0, 0.3), (0.2, 0.36), (1, 0.3)], 8)
    # ---- the bearing at the mech side
    # the drum at the mech side
    spun(p, "Hardware", (-3.6, -0.6, 0.1), (-2.3, -0.6, 0.1), [(0, 1.3), (0.12, 1.75), (0.88, 1.75), (1, 1.3)], 16)
    spun(p, "Accent", (-3.82, -0.6, 0.1), (-3.55, -0.6, 0.1), [(0, 0.86), (0.4, 0.98), (1, 0.98)], 16)
    spun(p, "Detail", (-4.02, -0.6, 0.1), (-3.78, -0.6, 0.1), [(0, 0.38), (0.3, 0.46), (1, 0.46)], 6)
    for i in range(6):
        t = TAU * i / 6 + 0.3
        p.bolt(frame((-3.6, -0.6 + math.cos(t) * 1.28, 0.1 + math.sin(t) * 1.28), (0, -1, 0), Z), 0, 0, -0.1, 0.17)
    flange(p, (-2.35, -0.6, 0.1), X, 1.0, 2.2, 0.5, 8)
    adapter(p, face_((-2.0, -0.6, 0.1), Y, Z, (-1, 0, 0)), 4.4, 3.0, 0.35, 0.6, 0.24, (3, 2))
    look(b, **MAT)
    return b
