"""Seeker of grade 2, Salvage: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0.1, 10, -0.3)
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
        full(ch, a, b, prof, min(sides, 16 if r >= 1.5 else 12 if r >= 0.8 else 8 if r >= 0.4 else 6))

    def bolt(place, x, y, z, r=0.34, channel="Detail"):
        m = place @ Matrix.Translation((x, y, z))
        for n, rings in ((6, ((1.3, -0.1), (1.3, 0.65))), (6, ((1, 0.6), (1, 1.1), (0.72, 1.3)))):
            q.loft(channel, m, [[(math.cos(TAU * i / n) * r * k, math.sin(TAU * i / n) * r * k, h * r) for i in range(n)] for k, h in rings])

    q.turned, q.bolt = turned, bolt


def build():
    b = Remake("SalvageSeeker", (8, 20, 8), PAINT, MESHES)
    p = b.node("keep", soft=0)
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

    def E(a):
        return V(math.cos(a), 0, math.sin(a))

    k = p
    BX, BZ = 0.1, -0.3
    # ---- the barrel: long and thin, off another gun, held by two bolted flanges
    spun(p, "Hardware", (BX, 0.8, BZ), (BX, 9.3, BZ), [(0, 0.62), (0.3, 0.62), (0.32, 0.42), (1, 0.4)], 16)
    HY = 4.2
    # the sleeve: a tube of 12 sides, an orange collar at each end and a spring of 5 closed rings between them
    spun(p, "Hardware", (BX, 1.9, BZ), (BX, 4.2, BZ), [(0, 0.72), (1, 0.72)], 12)
    for y0, y1 in ((1.88, 2.38), (3.97, 4.47)):
        spun(p, "Primary", (BX, y0, BZ), (BX, y1, BZ), [(0, 0.92), (0.2, 1.14), (0.8, 1.14), (1, 0.92)], 12)
    for i in range(5):
        y = 2.55 + 0.305 * i
        tube(p, "Ivory", [(y - 0.1, 0.7), (y - 0.1, 0.92), (y - 0.04, 1.02), (y + 0.04, 1.02), (y + 0.1, 0.92), (y + 0.1, 0.7)], 12, Matrix.Translation((BX, 0, BZ)))
    # the bracket that carries the yoke: a plate on each side of the front collar, bolted to it and to the yoke
    for s in (1, -1):
        f = frame((BX + s * 1.04, HY, BZ), (0, s, 0), Z)
        p.slab("Ivory", f, [(-0.45, -0.35), (0.45, -0.35), (0.65, 0.3), (0.65, 0.65), (-0.65, 0.65), (-0.65, 0.3)], 0.3, 0.06)
        p.bolt(f, 0, 0, 0.3, 0.24)
    flange(p, (BX, 1.6, BZ), Y, 0.55, 1.35, 0.5, 8)
    flange(p, (BX, 6.0, BZ), Y, 0.36, 0.9, 0.4, 6)
    spun(
        k,
        "Ivory",
        (BX, 8.6, BZ),
        (BX, 10, BZ),
        [(0, 0.45), (0.15, 0.72), (0.4, 0.72), (0.45, 0.52), (0.6, 0.72), (0.9, 0.72), (1, 0.46)],
        10,
    )
    spun(p, "Hardware", (BX, 9.95, BZ), (BX, 9.99, BZ), [(0, 0.3), (1, 0.26)], 10)
    # ---- the searching head: a lamp-sized eye off a truck, in a yoke, above the barrel
    HZ, HY = 2.2, 4.2
    C = Matrix.Translation((BX, 0, HZ))
    spun(k, "Secondary", (BX, HY - 1.6, HZ), (BX, HY + 0.9, HZ), [(0, 0.8), (0.12, 1.3), (0.45, 1.42), (0.9, 1.45), (1, 1.3)], 14)
    spun(k, "Primary", (BX, HY + 0.7, HZ), (BX, HY + 1.6, HZ), [(0, 1.45), (0.15, 1.62), (0.85, 1.62), (1, 1.45)], 14)
    spun(k, "Hardware", (BX, HY + 1.5, HZ), (BX, HY + 2.0, HZ), [(0, 1.3), (0.3, 1.2), (0.75, 0.85), (1, 0.2)], 14)
    tube(k, "Detail", [(HY + 1.55, 1.18), (HY + 1.55, 1.48), (HY + 1.7, 1.56), (HY + 1.92, 1.44), (HY + 1.92, 1.18)], 14, C)
    spun(p, "Ivory", (BX, HY - 2.1, HZ), (BX, HY - 1.5, HZ), [(0, 0.45), (0.4, 0.7), (1, 0.75)], 16)
    for s in (1, -1):  # yoke arms in two paints of bracket, with a big pivot bolt
        x = BX + s * 1.72
        p.slab(
            "Accent",
            frame((x - 0.17, HY, HZ), Y, Z) if s > 0 else frame((x - 0.17, HY, HZ), Y, Z),
            [(-0.75, -2.0), (0.75, -2.0), (0.55, 0.5), (0.25, 0.75), (-0.25, 0.75), (-0.55, 0.5)],
            0.34,
            0.08,
        )
        spun(p, "Ivory", (x - s * 0.3, HY, HZ), (x + s * 0.26, HY, HZ), [(0, 0.55), (0.8, 0.55), (1, 0.45)], 14)
        spun(p, "Detail", (x + s * 0.2, HY, HZ), (x + s * 0.5, HY, HZ), [(0, 0.36), (0.6, 0.34), (1, 0.2)], 6)
    block("Accent", BX - 1.9, BX + 1.9, HY - 0.75, HY + 0.75, 0.05, 0.5, 0.12)
    kept_plate(k, frame((BX, HY, 0.5), X, Y), 2.6, 1.3, 0.2, 0.25)
    hose = pipe(p, "Ivory", [(BX - 0.6, HY - 1.5, HZ), (BX - 1.2, HY - 2.8, HZ + 0.7), (BX - 1.0, 1.0, 2.4), (BX - 0.8, -2.2, 1.6)], 0.22, 8, 3)
    for a, c in ((hose[0], hose[1]), (hose[-1], hose[-2])):
        spun(p, "Hardware", a, a + (c - a).normalized() * 0.55, [(0, 0.3), (0.2, 0.36), (1, 0.3)], 8)
    # a white beam carries the head back to the machinery
    p.slab("Secondary", frame((BX, -3.0, 0.75), X, Y), box(-0.6, 0, 0.6, 7.6, 0.15), 0.5, 0.1)
    for y in (-0.4, 1.6, 3.6):
        k.slab("Ivory", frame((BX, y, 1.2), X, Y), box(-0.8, -0.3, 0.8, 0.3, 0.1), 0.16, 0.04)
    twin_bracket(p, (BX, -2.6, 2.0), (BX, 2.4, 1.35), 0.5, X, 0.18, "Ivory", "Primary")

    # ---- the open cell block with five finned darts, noses forward
    def dart(x, z, body, nose):
        spun(k, body, (x, -2.9, z), (x, 2.5, z), [(0, 0.26), (0.05, 0.42), (0.97, 0.42), (1, 0.34)], 8)
        spun(k, nose, (x, 2.45, z), (x, 4.3, z), [(0, 0.46), (0.3, 0.46), (0.75, 0.27), (1, 0.05)], 8)
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            e = E(a)
            k.slab(nose, frame(V(x, 0, z), Y, e), [(-2.9, 0.36), (-0.9, 0.36), (-1.9, 1.0), (-2.9, 1.0)], 0.16, 0.03)

    CELLS = [
        (3.1, 1.0, "Secondary", "Primary"),
        (3.1, -0.65, "Secondary", "Accent"),
        (3.1, -2.3, "Secondary", "Primary"),
        (1.9, -1.5, "Secondary", "Accent"),
        (1.9, -3.1, "Secondary", "Primary"),
    ]
    for c in CELLS:
        dart(*c)
    # two end frames with a collar round each dart, and two rails
    for y, ch in ((1.35, "Primary"), (-3.15, "Accent")):
        for x, z, *_ in CELLS:
            tube(p, ch, [(y - 0.3, 0.44), (y - 0.3, 0.7), (y - 0.18, 0.8), (y + 0.18, 0.8), (y + 0.3, 0.7), (y + 0.3, 0.44)], 10, Matrix.Translation((x, 0, z)))
        block(ch, 1.3, 2.75, y - 0.28, y + 0.28, -2.6, 0.9, 0.15)
    block("Ivory", 1.25, 2.6, -3.4, 1.6, 1.25, 1.6, 0.12)
    block("Ivory", 1.0, 1.55, -3.4, 1.6, -3.7, -3.1, 0.1)
    for y in (1.35, -3.15):
        block("Ivory", 1.2, 1.7, y - 0.21, y + 0.21, -3.7, 1.55, 0.08)
    # ---- the machinery behind: dark core clad in donors
    block("Hardware", -1.5, 2.0, -9.3, -2.9, -2.9, 1.2)
    f = frame((2.0, -6.4, -0.85), Y, Z)
    donor(
        p,
        "Secondary",
        f,
        [(-2.9, -1.9), (2.1, -1.9), (2.8, -1.2), (2.8, 1.9), (-2.9, 1.9)],
        0.55,
        holes=((-2.35, 1.35), (2.2, 1.35), (-2.35, -1.35)),
    )
    plain_number(k, f @ Matrix.Translation((-0.25, -0.05, 0.53)), "38", 2.1)
    kept_plate(k, f @ Matrix.Translation((1.95, -0.2, 0.5)), 1.2, 2.6, 0.25)
    donor(p, "Primary", frame((0.25, -6.1, 1.2), X, Y), box(-1.75, -2.9, 1.75, 2.9, 0.5), 0.55, 4, 2.5, 0.7)
    donor(p, "Accent", frame((0.25, -6.3, -2.9), X, (0, -1, 0)), box(-1.75, -2.6, 1.75, 2.6, 0.5), 0.5, 3, 2.7, 0.8)
    donor(p, "Primary", frame((-1.5, -6.6, -0.85), (0, -1, 0), Z), box(-2.2, -1.85, 2.2, 1.8, 0.4), 0.42, 3, 3.3, 0.8)
    donor(p, "Accent", frame((0.25, -9.3, -0.85), X, Z), box(-1.8, -2.0, 1.8, 1.9, 0.6), 0.45, holes=((-1.3, 1.4), (1.3, -1.4)))
    spun(p, "Primary", (-0.55, -9.6, 1.0), (1.3, -9.6, 1.0), [(0, 0.2), (0.08, 0.4), (0.92, 0.4), (1, 0.2)], 14)
    spun(p, "Ivory", (0.25, -9.4, -1.0), (0.25, -10.0, -1.0), [(0, 1.1), (0.5, 0.95), (1, 0.6)], 20)
    buckles = b.node("keepbuckle", soft=0)
    for y in (-8.2, -4.0):
        strap(
            p,
            [
                (-2.05, y, -2.6),
                (-2.05, y, 1.3),
                (-1.2, y, 2.05),
                (1.9, y, 2.05),
                (2.75, y, 1.2),
                (2.75, y, -2.6),
                (1.9, y, -3.6),
                (-1.2, y, -3.6),
            ],
            Y,
            0.6,
            0.18,
        )
        ratchet(buckles, (0.2, y, 1.78), X, Z, 0.7)
    hose = pipe(p, "Ivory", [(1.0, -8.0, -3.4), (1.8, -5.5, -3.8), (2.0, -3.9, -3.5), (2.1, -3.2, -3.1)], 0.22, 8, 3)
    for a, c in ((hose[0], hose[1]), (hose[-1], hose[-2])):
        spun(p, "Hardware", a, a + (c - a).normalized() * 0.55, [(0, 0.3), (0.2, 0.36), (1, 0.3)], 8)
    p.piston((-0.6, -2.8, -2.2), (BX, 1.5, BZ - 0.8), 0.4, 0.3)
    # ---- the bearing at the mech side
    # the side drum: 16 sides, a grey ring with 8 bolts, a teal cap and one hex nut in the middle
    DY, DZ = -5.8, -0.6
    spun(p, "Hardware", (-3.6, DY, DZ), (-2.3, DY, DZ), [(0, 2.05), (0.15, 2.3), (0.85, 2.3), (1, 2.1)], 16)
    spun(p, "Ivory", (-3.75, DY, DZ), (-3.55, DY, DZ), [(0, 1.82), (0.4, 1.95), (1, 1.95)], 16)
    ring_face = frame((-3.75, DY, DZ), (0, -1, 0), Z)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        p.bolt(ring_face, math.cos(a) * 1.55, math.sin(a) * 1.55, 0, 0.24)
    spun(p, "Accent", (-3.93, DY, DZ), (-3.7, DY, DZ), [(0, 0.82), (0.4, 1.05), (1, 1.05)], 16)
    spun(p, "Detail", (-4.02, DY, DZ), (-3.9, DY, DZ), [(0, 0.4), (0.4, 0.52), (1, 0.52)], 6)
    adapter(p, face_((-2.05, -5.8, -0.6), Y, Z, (-1, 0, 0)), 4.6, 3.2, 0.35, 0.6, 0.24, (3, 2))
    look(b, **MAT)
    return b
