"""Missile of grade 3, Street: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_street import *  # noqa: F403

GRADE = "Street"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (1.05, 12, 2.2)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    # Street missile launcher: a cobalt racing missile in two V-band rings on an open rail, on a hopped-up engine box with a side pipe
    b = Remake("StreetMissile", (16, 24, 14), STREET, MESHES)
    p = b.main
    MX, MZ = 1.0, 2.2
    ax = lambda y, x=0.0, z=0.0: V(MX + x, y, MZ + z)

    def lathe(ch, prof, n=32):
        p.loft(ch, F, [[(MX + math.cos(TAU * i / n) * r, y, MZ + math.sin(TAU * i / n) * r) for i in range(n)] for y, r in prof], True)

    # ---- the missile
    BODY = [(-8.2, 1.9), (-7.6, 2.45), (5.6, 2.45), (7.4, 2.25), (9.0, 1.75), (10.4, 1.05), (11.2, 0.55)]
    lathe("Primary", BODY)
    lathe("Accent", [(11.0, 0.66), (11.45, 0.5), (11.95, 0.1)], 20)
    lathe("Hardware", [(-9.4, 1.55), (-8.9, 1.25), (-8.1, 1.7)], 28)
    spun(p, "Copper", ax(-9.75), ax(-9.3), [(0, 1.7), (0.3, 1.78), (1, 1.55), (1, 1.3), (0, 1.45)], 32)
    twin(p, BODY, 34, 0.0, MX, MZ, -7.6, 11.0, 17)
    for y, w in ((-7.7, 0.5), (5.9, 0.55)):
        spun(p, "Accent", ax(y), ax(y + w), [(0, 2.4), (0.2, 2.58), (0.8, 2.58), (1, 2.4)], 40)
    for y in (-7.45, 6.17):
        for i in range(8):
            a = TAU * (i + 0.5) / 8
            n = V(math.cos(a), 0, math.sin(a))
            flush(p, ax(y) + n * 2.56, n, 0.13)
    # tail fins: cobalt with a white band and a chrome leading edge
    for k in range(4):
        a = math.radians(45 + 90 * k)
        e = V(math.cos(a), 0, math.sin(a))
        t = V(0, 1, 0)
        o = ax(0) + e * 2.3
        fr = face(o - e.cross(t) * 0.14, t, e, e.cross(t))
        if fr.to_3x3().col[1].dot(e) < 0:
            fr = frame(o + e.cross(t) * 0.14, -t, e)
        pt = lambda y, h: fr.inverted() @ (o + t * y + e * h)

        def poly(ch, pts, th, off):
            O = [o + t * y + e * h for y, h in pts]
            nn = e.cross(t)
            p.loft(ch, F, [[tuple(v - nn * off) for v in O], [tuple(v + nn * off) for v in O]], True)

        poly("Primary", [(-3.6, 0), (-6.5, 2.85), (-8.7, 2.85), (-8.1, 0)], 0.28, 0.14)
        poly("Secondary", [(-5.0, 0.85), (-5.8, 1.7), (-8.4, 1.7), (-8.3, 0.85)], 0.36, 0.19)
        pipe(p, "Accent", [o + t * -3.5, o + t * -6.5 + e * 2.88, o + t * -8.75 + e * 2.88], 0.17, 14, 1)
    # ---- the two holding rings, each a fat V-band on a cradle
    for y in (-2.6, 3.6):
        vband(p, ax(y), (0, 1, 0), 2.62, 0.95)
        p.slab("Hardware", frame((MX, y + 0.55, 0), X, Z), [(-1.9, -1.5), (1.9, -1.5), (1.3, 0.25), (-1.3, 0.25)], 1.1, 0.15)
        for s in (1, -1):
            pipe(p, "Accent", [V(MX + s * 1.5, y, -1.4), V(MX + s * 2.45, y, -0.2), V(MX + s * 2.5, y, 1.4)], 0.24, 14, 3)
            flush(p, (MX + s * 2.75, y, 1.4), (s, 0, 0), 0.2)
    # ---- the rail: two chrome tubes and a cobalt beam
    p.slab("Primary", frame((MX - 1.5, -7.6, -1.95), X, Y), box(0, 0, 3.0, 15.2, 0.6), 0.7, 0.18)
    for s in (1, -1):
        pipe(
            p,
            "Accent",
            [(MX + s * 1.75, -8.8, -1.6), (MX + s * 1.75, 7.4, -1.6), (MX + s * 1.35, 8.6, -2.1), (MX + s * 0.9, 8.9, -2.8)],
            0.34,
            14,
            3,
        )
        for y in (-7.0, -0.2, 6.6):
            spun(
                p,
                "Hardware",
                (MX + s * 1.75, y - 0.35, -1.6),
                (MX + s * 1.75, y + 0.35, -1.6),
                [(0, 0.42), (0.2, 0.52), (0.8, 0.52), (1, 0.42)],
                16,
            )

    # ---- the machinery box, below and behind
    def prism(ch, outline, y0, y1):
        p.loft(ch, F, [[(x, y0, z) for x, z in outline], [(x, y1, z) for x, z in outline]], True)

    core = [(-2.4, -2.0), (2.6, -2.0), (3.1, -2.8), (3.1, -5.2), (2.0, -6.2), (-1.8, -6.2), (-2.9, -5.2), (-2.9, -2.8)]
    prism("Hardware", core, -8.4, 2.6)
    for y0, y1 in ((-8.8, -8.0), (-3.3, -2.7), (2.2, 3.0)):
        prism("Hardware", [(x * 1.07, -4.1 + (z + 4.1) * 1.08) for x, z in core], y0, y1)
    # lower cover: cobalt tray with louvres and twin stripe
    louvres(p, frame((0.1, -5.6, -6.22), Y, X), 4.6, 4.2, 4)
    louvres(p, frame((0.1, -0.5, -6.22), Y, X), 4.6, 4.2, 4)
    for s in (0.45, -0.45):
        for y in (-5.6, -0.5):
            p.slab(
                "Secondary",
                frame((0.1 + s - 0.26, y - 2.05, -6.72), Y, X) if False else frame((0.1 + s - 0.26, y - 2.05, -6.6), Y, X),
                box(0, -0.0, 4.1, 0.5, 0.1),
                0.2,
                0.04,
            )
    # the rear cam cover on the +x side, drilled
    drilled(
        p,
        frame((3.12, -5.9, -4.0), Y, Z),
        box(-2.2, -1.5, 2.2, 1.5, 0.55),
        [(-1.2, 0.5), (0, 0.5), (1.2, 0.5), (-0.6, -0.5), (0.6, -0.5)],
        0.38,
    )
    for u in (-1.85, 1.85):
        for v in (-1.05, 1.05):
            flush(p, (3.45, -5.9 + u, -4.0 + v), (1, 0, 0))
    louvres(p, frame((-2.92, -3.0, -4.0), (0, -1, 0), Z), 6.0, 2.6, 3)
    # front of the box: an air horn with a mesh of bars
    spun(
        p,
        "Accent",
        (0.2, 2.8, -4.1),
        (0.2, 4.7, -4.1),
        [(0, 1.35), (0.5, 1.3), (0.75, 1.55), (0.93, 1.95), (1, 1.9), (1, 1.6), (0.55, 1.1)],
        32,
    )
    spun(p, "Hardware", (0.2, 3.6, -4.1), (0.2, 3.9, -4.1), [(0, 1.15), (1, 1.15)], 24)
    for x in (-0.8, -0.27, 0.27, 0.8):
        pipe(p, "Detail", [(0.2 + x, 4.5, -4.1 - math.sqrt(2.6 - x * x)), (0.2 + x, 4.5, -4.1 + math.sqrt(2.6 - x * x))], 0.09, 6, 1)
    vband(p, (0.2, 3.2, -4.1), (0, 1, 0), 1.36)
    # ---- headers and the side pipe on +x
    PX, PZ = 5.6, -5.0
    ports = [((3.0, y, -2.75), (5.0, y - 0.5, -3.0), (PX, y - 1.6, PZ + 0.4)) for y in (1.9, 0.5, -0.9, -2.3)]
    header(p, ports, [None] * 4, 0.4)
    spun(p, "Accent", (PX, 1.4, PZ), (PX, -6.4, PZ), [(0, 0.25), (0.05, 0.7), (0.2, 0.9), (1, 0.92)], 28)
    vband(p, (PX, -6.1, PZ), (0, -1, 0), 0.92)
    pipetip(p, (PX, -6.4, PZ), (0, -1, 0), 5.0, 0.92)
    for y in (-4.4, -1.0):
        p.slab("Hardware", frame((3.0, y - 0.3, PZ - 0.5), X, Z), box(0, 0, 2.2, 0.7, 0.15), 0.6, 0.08)
        spun(p, "Detail", (PX, y - 0.4, PZ), (PX, y + 0.2, PZ), ring(0.86, 1.08, 0.6, 0.1), 28)
    # ---- the blast plate at the back: drilled cobalt with a chrome frame and the stripe
    BP = [(-3.4, -3.0), (3.4, -3.0), (4.1, -1.6), (4.1, 2.5), (2.4, 4.2), (-2.4, 4.2), (-4.1, 2.5), (-4.1, -1.6)]
    fr = frame((MX, -10.9, 1.6), X, Z)  # grows toward -y
    p.slab("Hardware", fr, [(x * 1.09, y * 1.09) for x, y in BP], 0.45, 0.12)
    p.slab("Primary", frame((MX, -11.25, 1.6), X, Z), BP, 0.5, 0.14)
    for x in (-0.55, 0.55):
        p.slab("Secondary", frame((MX + x - 0.35, -11.72, 1.6), X, Z), box(0, -2.9, 0.7, 4.1), 0.12, 0.03)
    for x, z in ((-2.6, 2.2), (-2.6, 0.5), (-2.6, -1.2), (2.6, 2.2), (2.6, 0.5), (2.6, -1.2)):
        c = V(MX + x, -11.7, 1.6 + z)
        spun(p, "Accent", c + V(0, 0.1, 0), c - V(0, 0.15, 0), [(0, 0.72), (1, 0.62), (1, 0.46), (0, 0.42)], 20)
        spun(p, "Hardware", c + V(0, 0.05, 0), c - V(0, 0.04, 0), [(0, 0.47), (1, 0.47)], 20)
    for x, z in ((-3.6, 2.3), (3.6, 2.3), (-3.6, -1.5), (3.6, -1.5), (-1.9, 3.75), (1.9, 3.75), (-1.9, -2.6), (1.9, -2.6)):
        flush(p, (MX + x, -11.72, 1.6 + z), (0, -1, 0), 0.2)
    for s in (1, -1):
        pipe(p, "Accent", [(MX + s * 1.75, -8.6, -1.6), (MX + s * 2.6, -10.0, -1.4), (MX + s * 2.8, -10.9, 0.2)], 0.34, 14, 3)
        coilover(p, (MX + s * 2.3, -7.4, -2.7), (MX + s * 3.2, -10.6, 2.6), 0.55)
    # ---- the arm to the mech
    lug(p, (-7.6, -2.8, -2.4), (-5.6, -2.8, -2.4), 2.7)
    spun(p, "Hardware", (-5.7, -2.8, -2.4), (-2.6, -2.8, -3.6), [(0, 1.9), (0.2, 1.5), (0.85, 1.5), (1, 2.0)], 24)
    vband(p, (-4.3, -2.8, -2.95), (3.1, 0, -1.2), 1.55)
    for s in (1, -1):
        coilover(p, (-5.5, -2.8 + s * 2.3, -1.4), (-1.6, -2.8 + s * 3.0, -1.9), 0.48)
    anline(p, [(-5.6, -2.2, -0.4), (-4.4, -0.2, 0.2), (-2.6, 1.4, -1.0), (-1.4, 1.9, -2.2)], 0.24)
    anline(p, [(-2.6, -7.2, -3.0), (-4.4, -7.6, -1.6), (-3.2, -8.0, 0.2), (MX - 1.9, -8.6, 0.2)], 0.24)
    anline(p, [(1.8, 2.6, -5.6), (3.4, 4.2, -5.2), (3.2, 5.6, -3.0), (MX + 1.2, 6.2, -2.0)], 0.22)
    chips(p, 14, 3, "Primary", 0.6)
    look3(b)
    return b
