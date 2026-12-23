"""Junk hover pad. A duct ring welded from scrap, four crooked armor segments, a mount plate on bent arms and a five-blade fan."""

from kit.tier_junk import *  # noqa: F403

GRADE = "Junk"
MESHES = {"Hardware.Fan": [("fan", None)], "Primary": [("main", ("Primary", "Red"))]}
for _c in ("Secondary", "Accent", "Hardware", "Detail"):
    MESHES[_c] = [("main", (_c,))]
PLAIN = 9000


def pt(a, r, z):
    a = math.radians(a)
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def ringz(p, ch, z0, z1, r0, r1, sides=40):
    spun(p, ch, (0, 0, z0), (0, 0, z1), ring(r0, r1, z1 - z0), sides)


def bolt(p, c, d, r=0.42, ch="Detail"):
    spun(p, ch, c, c + Vector(d).normalized() * r, [(0, r), (1, r * 0.7)], 6)


def build():
    b = Remake("JunkHoverPad", (20, 20, 8), JUNK, MESHES)
    b.round = (0, 1)
    junk_look(b)
    p = b.main
    # duct: dark ring, rusty lips
    ringz(p, "Hardware", -2.6, 1.3, 7.5, 9.0)
    ringz(p, "Primary", -3.2, -2.3, 7.4, 9.4)
    ringz(p, "Detail", 1.1, 1.8, 7.4, 9.2)
    for k, ch in enumerate(("Secondary", "Primary", "Accent", "Secondary")):
        a0, a1 = 90 * k + 11, 90 * k + 79

        def wall(u, v, a0=a0, a1=a1, k=k):
            return tuple(pt(a0 + (a1 - a0) * u, 9.45 + 0.1 * math.sin(6 * u + 3 * v + k), -2.5 + 3.9 * v))

        torn(p, ch, wall, 14, 6, 0.4, holes=[(0.66, 0.5, 0.13)] if k == 1 else [], jag=0.3, seed=k + 2)
        arc(p, ch, FLAT, 7.9, 9.7, math.radians(a0 + 3), math.radians(a1 - (22 if k == 2 else 3)), 1.5, 2.25, 0.2, 10, 0.75)
        rust(p, wall, 0.25 + 0.15 * k, 0.45, 0.13, 0.25, k + 9, lift=0.24)
        for u in (0.12, 0.88):
            for v in (0.2, 0.78):
                c = Vector(wall(u, v))
                bolt(p, c, (c.x, c.y, 0), 0.44)
        bolt(p, pt(a0 + 14, 8.8, 2.2), (0, 0, 1))
        bolt(p, pt(a0 + 48, 8.8, 2.2), (0, 0, 1))
        # the gap: a welded strap over it
        g = 90 * k
        strap(p, [pt(g - 10, 9.6, -1.6), pt(g, 9.55, -0.7), pt(g + 10, 9.6, 0.2)], 1.1, (0, 0, 1), "Hardware" if k % 2 else "Detail")
        weld(p, [pt(g + q, 8.7, 1.9) for q in (-9, -3, 3, 9)], 0.24)
    patch(p, "Accent", face(pt(58, 9.75, -0.5), pt(148, 1, 0), (0, 0, 1), pt(58, 1, 0)), 3.6, 2.6, 21, 0.18)
    patch(p, "Secondary", face(pt(238, 9.75, -0.4), pt(328, 1, 0), (0, 0, 1), pt(238, 1, 0)), 3.4, 2.7, 22, -0.22)
    patch(p, "Primary", face(pt(316, 8.8, 2.35), pt(316, 1, 0), pt(46, 1, 0), (0, 0, 1)), 1.9, 2.8, 23, 0.25)
    wire(p, pt(188, 8.5, 1.1), pt(204, 8.5, 1.1), 1.35, 4, 0.16)
    # mount plate on four arms that do not match
    top = frame((0, 0, 3.0), (1, 0, 0), (0, 1, 0))
    p.slab("Hardware", top, box(-4.2, -4.2, 4.2, 4.2, 1.2), 0.95, 0.2)
    p.slab("Accent", frame((0, 0, 2.5), (1, 0, 0), (0, 1, 0)), box(-3.3, -3.6, 3.6, 3.3, 0.7), 0.6, 0.15)
    for x, y in ((-3.3, -3.3), (3.3, -3.3), (3.3, 3.3)):
        p.bolt(top, x, y, 0.72, 0.36, "Detail")
    weld(p, [(-3.6, 1.2, 3.72), (-1.0, 0.9, 3.75), (1.4, 1.4, 3.72), (3.6, 1.0, 3.75)], 0.2)
    for k, ch in enumerate(("Secondary", "Primary", "Secondary", "Primary")):
        a = 90 * k + 45
        p.bent(ch, [pt(a, 3.6, 2.8), pt(a, 6.0, 2.9), pt(a, 8.5, 2.0)], [2.2, 1.7, 2.0], 0.8, pt(a + 90, 1, 0), 0.18)
        bolt(p, pt(a, 6.0, 3.25), (0, 0, 1), 0.45)
        bolt(p, pt(a, 8.2, 2.5), (0, 0, 1), 0.45)
    # two hoses over the top
    braid(p, [pt(160, 3.8, 2.9), pt(178, 6.0, 3.15), pt(192, 8.4, 2.9), pt(196, 9.2, 1.4)], 0.42, "Accent")
    braid(p, [pt(-20, 3.8, 2.9), pt(2, 5.8, 3.15), pt(16, 8.0, 2.8), pt(22, 9.2, 1.4)], 0.42, "Red")
    spring(p, pt(90, 3.9, 3.0), pt(90, 8.5, 2.1), 0.6, 6, 0.17)
    p.piston(pt(270, 4.0, 3.0), pt(270, 8.6, 2.0), 0.55)
    # motor above the fan, guard bars and vanes under it
    spun(p, "Hardware", (0, 0, -0.2), (0, 0, 2.6), [(0, 1.8), (0.1, 2.4), (0.9, 2.4), (1, 1.8)], 24)
    for z in (0.4, 1.2, 2.0):
        ringz(p, "Detail", z, z + 0.3, 2.2, 2.7, 24)
    for k in range(3):  # struts to the duct
        a = 120 * k + 20
        pipe(p, "Hardware", [pt(a, 2.0, 0.6), pt(a, 7.8, 0.6)], 0.4, 8)
    for y, ch in ((-3.2, "Detail"), (3.4, "Hardware")):
        x = math.sqrt(8.0**2 - y * y)
        pipe(p, ch, [(-x, y, -2.9), (-2.0, y + 0.3, -3.5), (2.5, y - 0.2, -3.45), (x, y, -2.9)], 0.34, 8)
    pipe(p, "Hardware", [(0.4, -8.0, -2.9), (-0.2, -3.0, -3.6), (0.3, 3.0, -3.6), (0, 8.0, -2.9)], 0.32, 8)
    coil(p, "Detail", (-0.2, -3.9, -3.45), (-0.1, -2.5, -3.6), 0.38, 4, 0.12, 5, 14)
    # fan: five blades, one of them a replacement from another sheet
    f = b.node("fan", (0, 0, -1.3))
    spun(f, "Hardware", (0, 0, -1.3), (0, 0, 0.9), [(0, 1.2), (0.2, 2.1), (1, 2.1)], 20)
    spun(f, "Detail", (0, 0, -1.8), (0, 0, -1.2), [(0, 0.6), (1, 1.2)], 8)
    for k in range(5):
        a = 72 * k + 8
        ch = "Accent" if k == 2 else "Secondary" if k == 4 else "Detail"
        f.bent(
            ch,
            [pt(a, 1.6, 0), pt(a + 8, 4.5, 0), pt(a + 18, 7.0 - (0.5 if k == 2 else 0), 0)],
            [1.8, 3.0, 3.3],
            0.35,
            pt(a + 100, 1, 0) + Vector((0, 0, 0.45)),
            0.12,
        )
        bolt(f, pt(a + 4, 2.7, 0.2), (0, 0, 1), 0.34)
    chips(p, 28, 3, "Primary", 0.9)
    chips(p, 20, 5, "Secondary", 0.9)
    return b
