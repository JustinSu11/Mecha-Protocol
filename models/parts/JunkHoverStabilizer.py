"""Junk hover stabilizer. An old flywheel in a welded fork, half covered by a torn guard, held together with wire and straps."""

from kit.tier_junk import *  # noqa: F403

GRADE = "Junk"
MESHES = meshes()
MESHES.pop("Glow")
PLAIN = 9000

HUB = 0.5  # height of the axle


def build():
    b = Remake("JunkHoverStabilizer", (12, 12, 12), JUNK, MESHES)
    junk_look(b)
    p = b.main
    Vector((0, 0, 1))
    yz = lambda a, r, x=0.0: Vector((x, math.cos(a) * r, HUB + math.sin(a) * r))
    # round bolted base with a bearing
    spun(p, "Hardware", (0, 0, -6), (0, 0, -4.9), [(0, 4.9), (0.2, 5.2), (0.8, 5.2), (1, 4.8)], 28)
    spun(p, "Primary", (0, 0, -5.0), (0, 0, -4.3), [(0, 4.5), (0.7, 4.5), (1, 4.1)], 24)
    spun(p, "Detail", (0, 0, -4.4), (0, 0, -3.8), ring(2.0, 3.0, 0.6, 0.12), 24)
    spun(p, "Accent", (0, 0, -4.4), (0, 0, -3.7), [(0, 1.7), (0.7, 1.7), (1, 1.3)], 16)
    top = frame((0, 0, -4.3), (1, 0, 0), (0, 1, 0))
    for i in range(8):
        if i != 5:  # one bolt is missing
            a = TAU * i / 8 + 0.2
            p.bolt(top, math.cos(a) * 3.65, math.sin(a) * 3.65, 0, 0.34, "Detail")
    weld(p, [(math.cos(a) * 4.45, math.sin(a) * 4.45, -4.45) for a in [k * 0.3 for k in range(10)]], 0.22)
    # two yoke arms that do not match
    for s, ch, seed in ((-1, "Secondary", 3), (1, "Primary", 4)):
        f = face((s * 3.5, 0, 0), (0, 1, 0), (0, 0, 1), (s, 0, 0))
        p.slab("Hardware", f, [(-2.7, -4.9), (2.7, -4.9), (1.4, HUB + 1.2), (-1.4, HUB + 1.2)], 0.75, 0.2)

        def plate(u, v, s=s):
            w = 4.6 - 2.2 * v
            return (s * (4.5 + 0.12 * math.sin(5 * u + 4 * v)), s * (u - 0.5) * w, -4.3 + 4.2 * v)

        torn(p, ch, plate, 8, 9, 0.35, holes=[(0.6, 0.45, 0.13)] if s < 0 else [], jag=0.4, seed=seed)
        rust(p, plate, 0.35, 0.3, 0.17, 0.12, seed + 7, lift=0.24)
        for u, v in ((0.2, 0.12), (0.8, 0.14), (0.3, 0.8)):
            c = Vector(plate(u, v))
            spun(p, "Detail", c, c + Vector((s * 0.5, 0, 0)), [(0, 0.36), (1, 0.27)], 6)
        # axle end: bearing cap with bolts
        lug(p, (s * 3.3, 0, HUB), (s * 5.2, 0, HUB), 1.35)
        wire(p, (s * 4.55, 0, HUB), (s * 4.95, 0, HUB), 1.45, 3, 0.14)
        # cable from the base to the axle
        braid(
            p, [(s * 2.6, 3.4, -4.3), (s * 4.3, 3.9, -2.8), (s * 5.3, 2.2, -0.8), (s * 5.4, 0.3, HUB)], 0.28, "Accent" if s < 0 else "Red"
        )
    spun(p, "Detail", (-3.6, 0, HUB), (3.6, 0, HUB), [(0, 0.6), (1, 0.6)], 12)
    # the flywheel: thick rim, spokes, bolts
    side = FLAT @ Matrix.Translation((0, 0, HUB)) @ Matrix.Rotation(math.pi / 2, 4, "Z")
    tube(p, "Hardware", [(-1.3, 2.8), (-1.45, 3.7), (-1.0, 4.0), (1.0, 4.0), (1.45, 3.7), (1.3, 2.8)], 36, side)
    for x in (-1, 1):
        tube(
            p,
            "Accent" if x < 0 else "Red",
            [(x * 1.3 - 0.2, 3.0), (x * 1.3 - 0.2, 3.5), (x * 1.3 + 0.2, 3.5), (x * 1.3 + 0.2, 3.0)],
            28,
            side,
        )
    for i in range(5):
        a = TAU * i / 5 + 0.25
        _d, t = yz(a, 1) - yz(a, 0), yz(a + math.pi / 2, 1) - yz(a, 0)
        p.bent("Detail" if i == 2 else "Primary" if i % 2 else "Accent", [yz(a, 0.8), yz(a, 3.0)], [1.3, 0.95], 1.0, t, 0.2)
    for x in (-1, 1):
        for i in range(10):
            if (x, i) != (1, 7):
                c = yz(TAU * i / 10 + 0.1, 3.75, x * 1.2)
                spun(p, "Detail", c, c + Vector((x * 0.6, 0, 0)), [(0, 0.28), (1, 0.2)], 6)
    spun(p, "Secondary", (-1.6, 0, HUB), (1.6, 0, HUB), [(0, 0.9), (0.15, 1.35), (0.85, 1.35), (1, 0.9)], 16)

    # guard over the top and back
    def guard(u, v):
        a = math.radians(55 + 150 * v)
        r = 4.85 + 0.15 * math.sin(6 * v + 3 * u) - 0.25 * (2 * u - 1) ** 2
        return tuple(yz(a, r, (0.5 - u) * 4.8))

    torn(p, "Primary", guard, 10, 18, 0.4, holes=[(0.72, 0.6, 0.1)], jag=0.35, seed=11)

    def over(v, w, h, ch, seed, turn):
        a = math.radians(55 + 150 * v)
        out = yz(a, 1) - yz(a, 0)
        patch(p, ch, face(yz(a, 5.05), (1, 0, 0), yz(a + math.pi / 2, 1) - yz(a, 0), out), w, h, seed, turn)

    over(0.3, 3.0, 2.6, "Secondary", 12, 0.22)
    over(0.72, 2.8, 2.2, "Accent", 13, -0.28)
    for k, (u, v) in enumerate(((0.2, 0.12), (0.8, 0.45), (0.25, 0.9))):
        rust(p, guard, u, v, 0.15, 0.08, k + 20, lift=0.26)
    strap(
        p,
        [
            yz(math.radians(105), 4.4, -3.4),
            yz(math.radians(108), 5.2, -2.6),
            yz(math.radians(110), 5.35),
            yz(math.radians(112), 5.2, 2.6),
            yz(math.radians(115), 4.4, 3.4),
        ],
        0.8,
        (0, 1, 0),
    )
    for s in (-1, 1):  # struts that carry the guard
        pipe(p, "Hardware", [(s * 2.2, -3.6, -4.3), yz(math.radians(195), 4.6, s * 2.0)], 0.45, 8)
        pipe(p, "Hardware", [(s * 3.9, 0, HUB + 0.6), yz(math.radians(110), 4.7, s * 2.2)], 0.32, 8)
    # scrap welded round the base, a coil of wire on each strut and a bent strap over the front
    for a0, a1, ch, seed in ((0.5, 1.9, "Secondary", 31), (3.5, 4.4, "Accent", 32)):
        skirt = lambda u, v, a0=a0, a1=a1: (math.cos(a0 + (a1 - a0) * u) * 5.4, math.sin(a0 + (a1 - a0) * u) * 5.4, -4.3 - 1.4 * v)
        torn(p, ch, skirt, 8, 3, 0.3, jag=0.3, seed=seed)
        for u in (0.18, 0.82):
            c = Vector(skirt(u, 0.5))
            out = Vector((c.x, c.y, 0)).normalized()
            spun(p, "Detail", c, c + out * 0.45, [(0, 0.34), (1, 0.26)], 6)
    for x in (-2.2, 2.2):
        a, c = Vector((x * 1.0, -3.6, -4.3)), yz(math.radians(195), 4.6, x * 0.91)
        wire(p, a.lerp(c, 0.3), a.lerp(c, 0.6), 0.62, 4, 0.13)
    strap(p, [(-3.0, 3.2, -4.2), (-2.0, 4.5, -3.4), (0, 4.9, -3.2), (2.0, 4.5, -3.4), (3.0, 3.2, -4.2)], 0.8, (0, 0, 1))
    spring(p, (-1.8, 3.6, -4.1), yz(math.radians(20), 4.45, -1.8), 0.55, 6, 0.16, "Detail")
    return b
