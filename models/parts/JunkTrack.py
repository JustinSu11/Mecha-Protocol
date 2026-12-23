"""Junk track. A chain of dented shoes with scrap cleats on four wheels that do not match, under three torn skirt sheets."""

from kit.remake import belt, slab  # noqa: F401
from kit.tier_junk import *  # noqa: F403

GRADE = "Junk"
MESHES = {"Hardware.Belt": [("link*", None)], **{f"Detail.Roller{i}": [(f"roller{i}", None)] for i in range(4)}}
MESHES["Primary"] = [("main", ("Primary", "Red"))]
for _c in ("Secondary", "Accent"):
    MESHES[_c] = [("main", (_c,))]
MESHES["Hardware"] = [("main", ("Hardware", "Detail"))]
PLAIN = 9000

LINKS, Y0, R, ZC = 36, 16.0, 6.0, -3.0
ROAD_R, ROAD_Y = 2.7, 4.4
ROAD_Z = ZC - R + 0.6 + ROAD_R
PITCH = (4 * Y0 + math.tau * R) / LINKS


def link(q):
    h = PITCH / 2
    slab(q, "Hardware", 4.6, [(-h + 0.3, -0.5), (h - 0.3, -0.5), (h - 0.1, -0.1), (h - 0.3, 0.3), (-h + 0.3, 0.3), (-h + 0.1, -0.1)])
    for x in (-2.6, 2.6):  # scrap cleats, bare steel
        q.slab("Detail", frame((x, 0.1 if x < 0 else -0.25, 0.25), (1, 0, 0), (0, 1, 0)), box(-1.7, -0.75, 1.7, 0.75, 0.3), 0.65, 0.15)
    for x in (-4.9, 4.9):
        slab_x = [(-h + 0.15, -0.55), (h - 0.15, -0.55), (h - 0.15, 0.45), (-h + 0.15, 0.45)]
        q.loft("Hardware", FLAT, [[(x + d, y, z) for y, z in slab_x] for d in (-0.45, 0.45)])
    spun(q, "Detail", (-5.6, h - 0.1, -0.05), (5.6, h - 0.1, -0.05), [(0, 0.3), (1, 0.3)], 6)


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 5.3, [(-h + 0.2, -0.45), (h - 0.2, -0.45), (h - 0.2, 0.35), (-h + 0.2, 0.35)])
    for x in (-2.6, 2.6):
        slab(q, "Detail", 1.6, [(-0.75, 0.3), (0.75, 0.3), (0.5, 0.9), (-0.5, 0.9)]) if x < 0 else None
    for x in (-2.6, 2.6):
        q.loft("Detail", FLAT, [[(x + d, y, z) for y, z in [(-0.75, 0.3), (0.75, 0.3), (0.5, 0.9), (-0.5, 0.9)]] for d in (-1.6, 1.6)])


def xs(p, ch, x0, x1, y, z, prof, sides=24):
    spun(p, ch, (x0, y, z), (x1, y, z), prof, sides)


def wheel(q, r, teeth, chs, n, gone):
    """A wheel at its own origin: two rims from different machines, spokes, a hub with bolts."""
    xs(q, "Hardware", -3.3, 3.3, 0, 0, [(0, 1.0), (1, 1.0)], 12)
    for s, ch in zip((-1, 1), chs):
        xs(q, ch, s * 2.0, s * 3.5, 0, 0, ring(r * 0.68, r - 0.25, 1.5, 0.2), 28)
        xs(q, "Hardware", s * 1.8, s * 2.4, 0, 0, ring(r * 0.5, r * 0.75, 0.6, 0.1), 24)
        for i in range(n):
            a = math.tau * i / n + (0.3 if s > 0 else 0)
            d, tt = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
            x = Vector((s * 2.7, 0, 0))
            q.bent("Accent" if ch != "Accent" else "Primary", [x + d * 0.6, x + d * r * 0.75], [r * 0.3, r * 0.22], 0.6, tt, 0.12)
        xs(q, "Hardware", s * 2.4, s * 3.8, 0, 0, [(0, r * 0.3), (0.8, r * 0.3), (1, r * 0.24)], 16)
        xs(q, "Detail", s * 3.7, s * 4.3, 0, 0, [(0, r * 0.13), (1, r * 0.1)], 8)
        for i in range(6):
            if (i, s) != (gone, 1):
                a = math.tau * i / 6
                xs(q, "Detail", s * 3.75, s * 4.1, math.cos(a) * r * 0.21, math.sin(a) * r * 0.21, [(0, 0.24), (1, 0.18)], 6)
    xs(q, "Hardware", -2.0, 2.0, 0, 0, [(0, r - 0.8), (1, r - 0.8)], 24)
    for i in range(teeth):
        a = math.tau * i / teeth
        d, tt = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
        for x in (-2.6, 2.6):
            q.bent("Detail", [Vector((x, 0, 0)) + d * (r - 0.5), Vector((x, 0, 0)) + d * (r + 0.55)], [1.3, 0.6], 0.8, tt, 0.15)


def build():
    b = Remake("JunkTrack", (14, 48, 20), JUNK, MESHES)
    b.round = (1, 2)
    junk_look(b)
    p = b.main
    # frame inside the belt
    for s in (-1, 1):
        f = face((s * 1.4, 0, 0), (0, 1, 0), (0, 0, 1), (s, 0, 0))
        p.slab(
            "Hardware",
            f,
            [(s * y, z) for y, z in ((-16.0, -3.6), (-7.0, -6.0), (7.0, -6.0), (16.0, -3.6), (13.0, 0.5), (-13.0, 0.5))][::s],
            0.7,
            0.2,
        )
    for y in (-16, 16):
        xs(p, "Hardware", -4.0, 4.0, y, ZC, [(0, 1.3), (1, 1.3)], 16)
    for y in (-ROAD_Y, ROAD_Y):
        xs(p, "Hardware", -3.6, 3.6, y, ROAD_Z, [(0, 0.8), (1, 0.8)], 12)
    # upper body: dark box with guts
    p.slab("Hardware", frame((0, 0, 3.9), (1, 0, 0), (0, 1, 0)), box(-4.2, -15.0, 4.2, 15.0, 1.2), 3.0, 0.3)
    for s in (-1, 1):
        for y in (-9.0, -7.6, -6.2, 6.2, 7.6, 9.0):
            p.slab("Detail", face((s * 4.2, y, 5.4), (0, 1, 0), (0, 0, 1), (s, 0, 0)), box(-0.4, -1.6, 0.4, 1.6, 0.2), 0.45, 0.1)
        braid(
            p, [(s * 4.4, -13.0, 6.2), (s * 5.2, -5.0, 7.4), (s * 4.9, 4.0, 6.6), (s * 4.3, 13.5, 6.0)], 0.42, "Accent" if s < 0 else "Red"
        )
        for y in (-3.0, 3.0):
            spring(p, (s * 4.8, y, 3.0), (s * 4.3, y, 7.0), 0.7, 5, 0.2)
    # three skirt sheets a side, none of them matching
    sets = {-1: ("Primary", "Secondary", "Accent"), 1: ("Secondary", "Accent", "Primary")}
    for s, chs in sets.items():
        for k, ch in enumerate(chs):
            y = -12.2 + 12.2 * k
            low = -1.6 if (s, k) != (1, 1) else 0.6  # one plate is torn short
            sag = 0.9 if (s, k) == (-1, 2) else 0.0

            def skirt(u, v, s=s, y=y, low=low, sag=sag, k=k):
                yy = y + s * (u - 0.5) * 10.8
                z = low + (7.2 - low) * v - sag * (u if s > 0 else 1 - u)
                return (s * (6.1 + 0.15 * math.sin(7 * u + 4 * v + k) - 0.5 * max(v, 0) ** 3), yy, z)

            torn(p, ch, skirt, 13, 9, 0.4, holes=[(0.35, 0.45, 0.13)] if (k + s) % 2 == 0 else [], jag=0.3, seed=k * 7 + s + 9)
            rust(p, skirt, 0.7, 0.3, 0.13, 0.17, k + s + 20, lift=0.25)
            for u, v in ((0.09, 0.85), (0.91, 0.85), (0.09, 0.14), (0.91, 0.14)):
                c = Vector(skirt(u, v))
                if (k, v) != (1, 0.14):
                    spun(p, "Detail", c, c + Vector((s * 0.55, 0, 0)), [(0, 0.48), (1, 0.34)], 6)
            weld(p, [Vector(skirt(u, 0.88)) + Vector((s * 0.2, 0, 0)) for u in (0.15, 0.4, 0.65, 0.85)], 0.22)
            weld(p, [(s * 4.2, y + q, 6.9) for q in (-4, -1.3, 1.3, 4)], 0.24)
            for q in (-3.2, 3.2):
                pipe(p, "Hardware", [(s * 4.0, y + q, 4.8), (s * 6.0, y + q, 4.8)], 0.45, 8)
        other = {"Primary": "Accent", "Secondary": "Primary", "Accent": "Secondary"}
        for k, w, h, turn in ((0, 4.6, 3.8, 0.2), (2, 3.8, 3.2, -0.25)):
            patch(
                p, other[chs[k]], face((s * 6.35, -12.2 + 12.2 * k + s * 1.6, 2.8), (0, s, 0), (0, 0, 1), (s, 0, 0)), w, h, 40 + k + s, turn
            )
        strap(p, [(s * 6.1, -6.9, 6.2), (s * 6.55, -6.1, 3.0), (s * 6.2, -5.2, 0.0)], 1.1, (0, 1, 0))
        wire(p, (s * 6.25, 6.1, 1.0), (s * 6.25, 6.1, 3.2), 0.6, 4, 0.14)
    # mount plate
    top = frame((0, 0, 8.6), (1, 0, 0), (0, 1, 0))
    p.slab("Hardware", frame((0, 0, 6.6), (1, 0, 0), (0, 1, 0)), box(-3.2, -5.0, 3.2, 5.0, 0.8), 2.2, 0.25)
    p.slab("Secondary", top, box(-4.8, -7.0, 4.8, 7.0, 1.4), 1.0, 0.2)
    for x, y in ((-3.8, -5.8), (3.8, -5.8), (3.8, 5.8), (-3.8, 0.0)):
        p.bolt(top, x, y, 0.8, 0.45, "Detail")
    patch(p, "Accent", frame((0.6, 11.0, 7.1), (1, 0, 0), (0, 1, 0)), 5.6, 5.0, 51, 0.16)
    patch(p, "Primary", frame((-0.5, -11.2, 7.1), (1, 0, 0), (0, 1, 0)), 6.0, 5.4, 52, -0.12)
    # front and back ends
    for y, ch in ((15.2, "Primary"), (-15.2, "Accent")):
        torn(
            p,
            ch,
            lambda u, v, y=y: ((u - 0.5) * 8.6, y + math.copysign(0.3 * math.sin(5 * u), y), 3.4 + 3.8 * v),
            9,
            5,
            0.4,
            jag=0.35,
            seed=int(y) + 60,
        )
    belt(b, LINKS, link, plain_link)
    wheels = [
        ("roller0", (0, Y0, ZC), R, 11, ("Accent", "Primary"), 5, 2),
        ("roller1", (0, -Y0, ZC), R, 0, ("Secondary", "Accent"), 4, 4),
        ("roller2", (0, -ROAD_Y, ROAD_Z), ROAD_R, 0, ("Primary", "Secondary"), 3, 1),
        ("roller3", (0, ROAD_Y, ROAD_Z), ROAD_R, 0, ("Secondary", "Accent"), 3, 5),
    ]
    for name, at, r, teeth, chs, n, gone in wheels:
        wheel(b.node(name, at, soft=0), r - (0.6 if name in ("roller0", "roller1") else 0), teeth, chs, n, gone)
    chips(p, 50, 3, "Primary", 1.0)
    chips(p, 40, 5, "Secondary", 1.0)
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [[name, r] for name, _, r, *_ in wheels]
    return b
