"""Junk reverse-joint leg. Rusty scrap on a bent frame: torn sheets, crooked patches and wire, one thigh plate gone."""

from kit.tier_junk import *  # noqa: F403

GRADE = "Junk"
MESHES = {
    f"{mesh}.{piece.title()}": [(piece, colors)]
    for piece in ("thigh", "shin", "foot")
    for mesh, colors in (
        ("Primary", ("Primary", "Red")),
        ("Secondary", ("Secondary",)),
        ("Accent", ("Accent",)),
        ("Detail", ("Detail", "Hardware")),
    )
}
PLAIN = 9000

HIP, KNEE, ANKLE = (0.0, 21.0), (-8.0, 3.0), (4.0, -17.0)  # (y, z) of the drums


def bone(a, b):
    """Points along a leg bone: t from 0 to 1, `off` studs out to its front, x to the side."""
    a, b = Vector((0, *a)), Vector((0, *b))
    d = (b - a).normalized()
    front = Vector((0, -d.z, d.y))
    return lambda t, off=0.0, x=0.0: a.lerp(b, t) + front * off + Vector((x, 0, 0)), front


def drum(p, y, z, half, r, cap="Accent"):
    lug(p, (-half, y, z), (half, y, z), r)
    for s in (-1, 1):
        spun(
            p,
            cap if s > 0 else "Secondary",
            (s * half, y, z),
            (s * (half + 0.45), y, z),
            [(0, r * 0.86), (0.6, r * 0.86), (1, r * 0.62)],
            16,
        )
        for i in range(6):
            if i == 4 and s > 0:
                continue  # one bolt is missing
            a = TAU * i / 6 + 0.4 * s
            c = Vector((s * (half + 0.4), y + math.cos(a) * r * 0.42, z + math.sin(a) * r * 0.42))
            spun(p, "Detail", c, c + Vector((s * 0.45, 0, 0)), [(0, 0.3), (1, 0.24)], 6)


def thigh(b):
    p = b.node("thigh")
    T, front = bone(HIP, KNEE)
    # mount plate, yoke and hip drum
    top = frame((0, 0, 23.8), (1, 0, 0), (0, 1, 0))
    p.slab("Hardware", top, box(-4.6, -4.6, 4.6, 4.6, 1.1), 1.2, 0.2)
    p.slab("Secondary", frame((0, 0, 23.3), (1, 0, 0), (0, 1, 0)), box(-3.9, -4.0, 3.6, 3.8, 0.9), 0.6, 0.12)
    for x, y in ((-4.0, -4.6), (0, -4.7), (4.0, -4.6), (-4.0, 4.6), (4.1, 4.5)):
        p.bolt(face((0, y, 24.2), (1, 0, 0), (0, 0, 1), (0, 1 if y > 0 else -1, 0)), x, 0, 0, 0.34, "Detail")
    weld(p, [(x, 4.1, 23.3) for x in (-3.4, -1, 1.4, 3.3)], 0.22)
    drum(p, 0, 20.8, 4.2, 2.7)
    for s in (-1, 1):
        f = face((s * 4.7, 0, 21), (0, 1, 0), (0, 0, 1), (s, 0, 0))
        p.slab("Accent" if s < 0 else "Primary", f, [(-3.0, 2.8), (-1.6, -0.6), (1.4, -0.9), (2.7, 2.8)], 0.55, 0.14)
        for y in (-1.9, 1.8):
            p.bolt(f, y, 2.0, 0.55, 0.3, "Detail")
    wire(p, (-3.9, 0, 20.8), (-2.5, 0, 20.8), 2.85, 5, 0.16)
    # the bent girders inside
    for x in (-1.9, 1.9):
        p.bent("Hardware", [T(0.02, 0.2, x), T(0.5, 0.45 * (x > 0), x), T(0.98, 0, x)], [2.2, 1.8, 2.0], 1.3, front, 0.2)
    for t in (0.22, 0.48, 0.73):
        pipe(p, "Detail", [T(t, 0.2, -3.4), T(t + 0.03, 0.2, 3.4)], 0.45, 8)
        for x in (-2.0, 2.0):
            spun(p, "Hardware", T(t, 0.2, x - 0.5), T(t, 0.2, x + 0.5), [(0, 0.7), (0.2, 0.85), (0.8, 0.85), (1, 0.7)], 10)
    for x0, off, seed in ((-0.7, 0.9, 0), (0.6, -0.9, 1)):
        braid(p, [T(0.1, off, x0), T(0.35, off * 1.9, x0 * 3.4), T(0.65, off, x0 * 1.2), T(0.9, off * 1.5, x0 * 2)], 0.3)

    # front armor: a torn rust sheet with holes, patched
    def fr(u, v):
        x = (u - 0.5) * (8.8 - 1.6 * v)
        return tuple(T(0.07 + 0.74 * v, 3.0 - 1.1 * (2 * u - 1) ** 2 + 0.35 * math.sin(3 * v + u), x))

    torn(p, "Primary", fr, 14, 16, 0.4, holes=[(0.28, 0.34, 0.14), (0.76, 0.74, 0.1)], jag=0.45, seed=3)

    def onfront(u, v, w, h, ch, seed, turn):
        0.07 + 0.74 * v
        d = (T(1) - T(0)).normalized()
        patch(p, ch, face(Vector(fr(u, v)) + front * 0.3, (1, 0, 0), -d, front), w, h, seed, turn)

    onfront(0.62, 0.3, 4.2, 4.0, "Secondary", 5, 0.2)
    onfront(0.34, 0.72, 3.6, 3.0, "Accent", 6, -0.26)
    for k, (u, v) in enumerate(((0.2, 0.58), (0.8, 0.12), (0.62, 0.9), (0.1, 0.9))):
        rust(p, fr, u, v, 0.12, 0.07, k + 2, lift=0.24)
    for t in (0.2, 0.62):
        strap(
            p,
            [T(t, 0.4, -4.3), T(t + 0.02, 3.0, -3.6), T(t + 0.03, 3.6, 0), T(t + 0.06, 3.0, 3.6), T(t + 0.08, 0.4, 4.3)],
            1.0,
            (T(1) - T(0)).normalized(),
        )

    # sides: a blue plate on the left, on the right only what is left of one
    def side(s, t0, t1):
        return lambda u, v: tuple(T(t0 + (t1 - t0) * v, -2.3 + 4.4 * u, s * (4.5 - 0.35 * v + 0.2 * math.sin(u * 4 + v * 5))))

    torn(p, "Secondary", side(-1, 0.1, 0.84), 9, 14, 0.4, holes=[(0.45, 0.66, 0.14)], jag=0.45, seed=7)
    patch(p, "Primary", face(T(0.35, -0.1, -4.85), front, T(0) - T(1), (-1, 0, 0)), 3.4, 3.6, 8, -0.2)
    rust(p, side(-1, 0.1, 0.84), 0.5, 0.88, 0.3, 0.07, 9, lift=0.26)
    torn(p, "Primary", side(1, 0.58, 0.86), 8, 6, 0.4, jag=0.6, seed=10)
    torn(p, "Accent", side(1, 0.1, 0.3), 8, 5, 0.4, holes=[(0.3, 0.5, 0.16)], jag=0.55, seed=11)
    for t in (0.34, 0.54):
        pipe(p, "Detail", [T(t, -2.0, 3.0), T(t + 0.02, 2.0, 3.2)], 0.34, 8)
    wire(p, T(0.4, 0.2, 1.9), T(0.62, 0.2, 1.9), 1.35, 6, 0.16)
    # actuator behind
    p.piston(T(0.04, -2.7, 0.3), T(0.84, -2.5, 0.3), 1.0)
    for t in (0.06, 0.82):
        p.slab("Hardware", face(T(t, -1.6, -0.9), front, (0, 0, 1), (1, 0, 0)), box(-1.5, -0.8, 1.5, 0.8, 0.3), 2.4, 0.15)
    wire(p, T(0.26, -2.65, 0.3), T(0.36, -2.65, 0.3), 1.15, 5, 0.16)
    # knee drum, pointing back
    drum(p, KNEE[0], KNEE[1], 4.3, 2.3, "Accent")
    for x0, x1, ch in ((-2.9, -1.2, "Primary"), (1.6, 2.9, "Secondary")):  # hoops of scrap round the knee drum
        spun(p, ch, (x0, *KNEE), (x1, *KNEE), ring(1.9, 2.5, x1 - x0, 0.12), 20)
    weld(p, [T(0.86, 1.8, x) for x in (-2.8, -0.9, 1.1, 2.7)], 0.24)


def shin(b):
    p = b.node("shin")
    T, front = bone(KNEE, ANKLE)
    d = (T(1) - T(0)).normalized()
    for s in (-1, 1):  # fork cheeks at the knee
        f = face(T(0.0, 0, s * 4.75), front, -d, (s, 0, 0))
        p.slab("Hardware", f, [(-1.3, 1.3), (1.4, 1.3), (1.6, -3.6), (-1.2, -4.2)], 0.55, 0.14)
        p.bolt(f, 0.1, -2.4, 0.55, 0.36, "Detail")
        spun(p, "Detail", T(0, 0, s * 5.1), T(0, 0, s * 5.55), [(0, 0.75), (1, 0.6)], 6)
    p.slab("Hardware", face(T(0.14, -0.6, -4.3), front, -d, (1, 0, 0)), box(-1.0, -0.9, 1.0, 0.9, 0.3), 8.6, 0.2)
    p.bent("Hardware", [T(0.08, 0.2), T(0.55, 0.0), T(0.96, 0)], [2.4, 2.0, 2.6], 1.8, (1, 0, 0), 0.3)
    for x, r in ((-2.3, 0.85), (2.3, 0.72)):  # twin pistons behind, not a pair
        p.piston(T(0.1, -1.7, x), T(0.95, -1.5, x), r)
        for t in (0.13, 0.92):
            pipe(p, "Detail", [T(t, -1.6, x), T(t, 0, x * 0.3)], 0.4, 8)
    wire(p, T(0.3, -1.65, -2.3), T(0.44, -1.63, -2.3), 1.0, 5, 0.15)
    braid(p, [T(0.15, 0.4, 1.4), T(0.3, -0.4, 3.4), T(0.62, 0.3, 2.0), T(0.93, 0.4, 3.0)], 0.3)
    braid(p, [T(0.2, 0.2, -1.4), T(0.45, 0.8, -3.3), T(0.85, 0, -2.4)], 0.26, "Accent")
    for t in (0.36, 0.64):
        pipe(p, "Detail", [T(t, 0, -3.1), T(t, 0, 3.1)], 0.36, 8)

    # one front plate, narrow under the knee and wide like a shield at the bottom
    def plate(u, v):
        w = 4.2 + 3.6 * v
        return tuple(T(0.2 + 0.66 * v, 2.5 - 0.9 * (2 * u - 1) ** 2 + 0.6 * math.sin(math.pi * v), (u - 0.5) * w))

    torn(p, "Secondary", plate, 12, 14, 0.45, holes=[(0.7, 0.3, 0.13)], jag=0.45, seed=21)
    patch(p, "Accent", face(Vector(plate(0.4, 0.68)) + front * 0.3, (1, 0, 0), -d, front), 3.8, 3.6, 22, 0.24)
    patch(p, "Primary", face(Vector(plate(0.45, 0.2)) + front * 0.3, (1, 0, 0), -d, front), 2.6, 2.2, 23, -0.3)
    for k, (u, v) in enumerate(((0.15, 0.4), (0.85, 0.82), (0.55, 0.45))):
        rust(p, plate, u, v, 0.13, 0.08, k + 30, lift=0.27)
    strap(p, [T(0.46, 0.2, -3.6), T(0.47, 3.0, -2.6), T(0.49, 3.5, 0), T(0.51, 3.0, 2.6), T(0.53, 0.2, 3.6)], 0.9, d)
    weld(p, [Vector(plate(u, 0.04)) + front * 0.28 for u in (0.08, 0.35, 0.65, 0.92)], 0.24)
    for u, v in ((0.1, 0.12), (0.88, 0.14), (0.12, 0.9)):
        p.bolt(face(Vector(plate(u, v)) + front * 0.2, (1, 0, 0), -d, front), 0, 0, 0, 0.34, "Detail")

    # scrap bolted to the sides: a long rust sheet on one, two short ones on the other
    def flank(s, t0, t1):
        return lambda u, v: tuple(T(t0 + (t1 - t0) * v, -0.7 + (2.6 + 1.2 * v) * u, s * (3.55 + 0.35 * v + 0.15 * math.sin(u * 5 + v * 3))))

    torn(p, "Primary", flank(1, 0.3, 0.83), 8, 11, 0.45, holes=[(0.5, 0.3, 0.17)], jag=0.45, seed=24)
    torn(p, "Primary", flank(-1, 0.56, 0.84), 8, 7, 0.45, jag=0.55, seed=25)
    torn(p, "Accent", flank(-1, 0.24, 0.45), 7, 5, 0.45, jag=0.5, seed=26)
    for s, t in ((1, 0.4), (1, 0.74), (-1, 0.34), (-1, 0.7)):
        pipe(p, "Hardware", [T(t, 0.3, s * 0.8), T(t, 0.3, s * 3.7)], 0.45, 8)
        spun(p, "Detail", T(t, 0.3, s * 3.7), T(t, 0.3, s * 4.35), [(0, 0.45), (1, 0.34)], 6)
    # round ankle
    drum(p, ANKLE[0], ANKLE[1], 3.5, 2.0, "Primary")
    wire(p, (1.4, ANKLE[0], ANKLE[1]), (2.7, ANKLE[0], ANKLE[1]), 2.1, 5, 0.15)


def foot(b):
    p = b.node("foot")
    y0, z0 = ANKLE
    for s in (-1, 1):
        f = face((s * 3.75, y0, z0), (0, 1, 0), (0, 0, 1), (s, 0, 0))
        p.slab("Primary" if s < 0 else "Accent", f, [(-2.2, -4.6), (2.4, -4.6), (1.2, 0.9), (-1.1, 0.9)], 0.6, 0.15)
        for y, z in ((-1.2, -3.6), (1.3, -3.7)):
            p.bolt(f, y, z, 0.6, 0.34, "Detail")
        spun(p, "Detail", (s * 4.2, y0, z0), (s * 4.75, y0, z0), [(0, 0.8), (1, 0.65)], 6)
    p.slab("Hardware", frame((0, 3.6, -23.6), (1, 0, 0), (0, 1, 0)), [(-3.8, -2.6), (3.8, -2.6), (4.2, 1.4), (-4.2, 1.4)], 2.4, 0.35)
    wire(p, (-1.8, 3.4, -21.2), (1.8, 3.4, -21.2), 1.5, 8, 0.17)
    pipe(p, "Hardware", [(-2.4, y0, z0 - 1), (-2.8, 3.6, -22)], 0.8, 10)
    pipe(p, "Hardware", [(2.4, y0, z0 - 1), (2.8, 3.6, -22)], 0.8, 10)
    # two thick toes, each with its own cap
    for s, x, tip, ch, seed in ((-1, -3.3, 9.4, "Secondary", 41), (1, 3.3, 8.7, "Primary", 43)):
        p.bent("Hardware", [(x * 0.8, 3.6, -22.6), (x, 6.6, -23.2), (x * 1.08, tip, -23.8)], [3.0, 2.8, 2.2], 1.8, (1, 0, 0), 0.4)
        p.slab("Detail", frame((x, 0, -25), (1, 0, 0), (0, 1, 0)), [(-1.2, 4.2), (1.2, 4.2), (1.0, tip + 0.6), (-1.0, tip + 0.6)], 0.8, 0.2)

        def cap(u, v, x=x, tip=tip):
            a = math.pi * (0.04 + 0.92 * u)
            w, h = 2.15 - 0.45 * v, 2.3 - 1.0 * v
            return (x - math.cos(a) * w, 4.9 + (tip - 4.6) * v, -23.9 + math.sin(a) * h + 0.2 * (1 - v))

        torn(p, ch, cap, 10, 8, 0.4, holes=[(0.66, 0.4, 0.13)] if s > 0 else [], jag=0.35, seed=seed)
        weld(p, [Vector(cap(u, 0.08)) + Vector((0, 0, 0.2)) for u in (0.1, 0.35, 0.65, 0.9)], 0.22)
        for u in (0.25, 0.72):
            c = Vector(cap(u, 0.75))
            spun(p, "Detail", c, c + Vector((0, 0, 0.5)), [(0, 0.34), (1, 0.26)], 6)
        rust(p, cap, 0.35, 0.45, 0.14, 0.18, seed + 1, lift=0.25)
        strap(
            p, [(x - 2.3, 6.3, -24.3), (x - 1.6, 6.4, -22.0), (x, 6.5, -21.3), (x + 1.6, 6.6, -22.0), (x + 2.3, 6.7, -24.3)], 0.7, (0, 1, 0)
        )
    patch(p, "Accent", face((-3.3, 7.2, -21.55), (1, 0, 0), (0, 1, -0.3), (0, 0.3, 1)), 2.4, 2.0, 45, 0.3)
    # heel spur
    p.bent("Hardware", [(0, 3.0, -22.2), (0, -0.6, -23.0), (0, -3.6, -24.3)], [2.6, 2.0, 1.2], 1.5, (1, 0, 0), 0.35)
    p.bent("Accent", [(0, 1.8, -21.2), (0, -0.8, -21.9), (0, -3.8, -23.6)], [2.9, 2.4, 1.4], 0.4, (1, 0, 0), 0.1)
    p.slab("Detail", frame((0, 0, -25), (1, 0, 0), (0, 1, 0)), box(-0.8, -4.4, 0.8, -2.8, 0.3), 0.6, 0.15)
    wire(p, (0, -1.5, -22.6), (0, -0.1, -22.4), 1.55, 4, 0.15)


def build():
    b = Remake("JunkReverseLeg", (12, 20, 50), JUNK, MESHES)
    junk_look(b)
    thigh(b)
    shin(b)
    foot(b)
    return b
