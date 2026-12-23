"""Street track. Cobalt pads on dark links, five-spoke wheels, three louvred and striped skirt plates, a cobalt deck on coil-overs
with polished side pipes. y is forward, z is up."""

from kit.tier_street import *  # noqa: F403

GRADE = "Street"
MESHES = {
    "Primary": [("main", ("Primary",))],
    "Secondary": [("main", ("Secondary", "Ivory"))],
    "Accent": [("main", ("Accent", "Copper", "Red", "Foam", "Gold"))],
    "Hardware": [("main", ("Hardware", "Rock", "Void", "Detail"))],
    "Hardware.Belt": [("link*", None)],
    **{f"Detail.Roller{i}": [(f"roller{i}", None)] for i in range(4)},
}
PLAIN = 12000
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
LINKS, END, ZC, R = 38, 16.0, -4.1, 5.2
ROAD_R = 2.9
ROAD_Z = ZC - R + 0.6 + ROAD_R


def flush(q, at, out, r=0.17):
    at, n = Vector(at), Vector(out).normalized()
    spun(q, "Accent", at - n * 0.08, at + n * 0.1, [(0, r * 1.25), (0.7, r * 1.25), (1, r)], 14)
    spun(q, "Hardware", at + n * 0.05, at + n * 0.13, [(0, r * 0.55), (1, r * 0.5)], 6)


def link(q):
    q.slab("Hardware", frame((0, 0, -0.35), X, Y), box(-4.55, -1.12, 4.55, 1.12, 0.35), 0.55, 0.1)
    for s in (1, -1):
        q.slab("Accent", frame((s * 2.45, 0, 0.18), X, Y), box(-1.65, -0.95, 1.65, 0.95, 0.4), 0.55, 0.16)
        q.slab("Detail", frame((s * 4.7, 0, -0.3), X, Y), box(-0.3, -0.75, 0.3, 0.75, 0.2), 0.7, 0.1)
    q.slab("Primary", frame((0, 0, 0.18), X, Y), box(-0.4, -0.7, 0.4, 0.7, 0.2), 0.3, 0.08)
    q.slab("Hardware", frame((0, 0, -0.6), X, Y), box(-0.45, -0.5, 0.45, 0.5, 0.2), 0.25, 0.05)


def plain_link(q):
    slab(q, "Hardware", 4.9, [(-1.1, -0.45), (1.1, -0.45), (1.0, 0.2), (-1.0, 0.2)])
    for x in (-2.45, 2.45):
        slab(q, "Accent", 1.65, [(-0.95, 0.15), (0.95, 0.15), (0.6, 0.72), (-0.6, 0.72)], x)


def wheel(q, r, teeth=False):
    """Axle along x through the node's origin: a dark tyre, a chrome lip, five cobalt spokes and a bolted hub."""
    tube(q, "Hardware", [(-3.3, r - 1.1), (-3.3, r - 0.25), (-2.9, r), (2.9, r), (3.3, r - 0.25), (3.3, r - 1.1)], 32,
         Matrix.Rotation(-math.pi / 2, 4, "Z"))  # fmt: skip
    spun(q, "Hardware", (-1.6, 0, 0), (1.6, 0, 0), [(0, r - 1.0), (1, r - 1.0)], 24)
    for s in (1, -1):
        o = X * s
        hoop(q, "Accent", s * 2.6, s * 3.5, r - 1.45, r - 0.7, 0.16, 32, Matrix.Rotation(-math.pi / 2, 4, "Z"))
        for k in range(4):
            a = TAU * k / 5 + 0.3
            u = Vector((0, math.cos(a), math.sin(a)))
            q.slab("Primary", face(o * 2.3, X.cross(u), u, o), [(-0.6, 0.6), (0.6, 0.6), (0.4, r - 1.2), (-0.4, r - 1.2)], 0.75, 0.14)
        spun(q, "Accent", o * 2.0, o * 3.55, [(0, r * 0.34), (0.75, r * 0.32), (1, r * 0.22)], 24)
        spun(q, "Secondary", o * 3.45, o * 3.8, [(0, r * 0.17), (1, r * 0.14)], 16)
        for k in range(4):
            a = TAU * k / 5 + 0.3 + TAU / 10
            flush(q, o * 3.45 + Vector((0, math.cos(a), math.sin(a))) * r * 0.26, o, r * 0.045)
        if teeth:
            for k in range(14):
                a = TAU * k / 14
                u = Vector((0, math.cos(a), math.sin(a)))
                t = X.cross(u)
                q.slab("Detail", face(o * 3.0, t, u, o), [(-0.55, r - 0.3), (0.55, r - 0.3), (0.22, r + 0.6), (-0.22, r + 0.6)], 0.45, 0.08)


def chassis(p):
    for s in (1, -1):
        o = X * s
        # beam from axle to axle, with the road wheel mounts
        g = face((s * 3.7, 0, 0), Y, Z, o)
        p.slab("Hardware", g, [(-END - 1, ZC - 0.7), (-10, ZC - 1.0), (10, ZC - 1.0), (END + 1, ZC - 0.7), (END + 1, ZC + 0.9),
                               (10, ZC + 2.2), (-10, ZC + 2.2), (-END - 1, ZC + 0.9)], 0.75, 0.16)  # fmt: skip
        for y in (-4.4, 4.4):
            p.slab(
                "Detail",
                face((s * 4.4, y, 0), Y, Z, o),
                [(-0.9, ROAD_Z - 0.7), (0.9, ROAD_Z - 0.7), (1.4, ZC + 1.8), (-1.4, ZC + 1.8)],
                0.5,
                0.12,
            )
            spun(p, "Accent", (s * 4.6, y, ROAD_Z), (s * 5.45, y, ROAD_Z), [(0, 0.85), (0.6, 0.8), (1, 0.45)], 16)
        for y in (-END, END):
            vband(p, (s * 4.6, y, ZC), o, 1.2, 0.5)
            spun(p, "Primary", (s * 4.5, y, ZC), (s * 5.5, y, ZC), [(0, 0.95), (0.6, 0.9), (1, 0.5)], 20)
        # skirt: three plates with gaps, over the upper half
        for i, y in enumerate((-12.6, 0, 12.6)):
            g = face((s * 5.55, y, 0), Y, Z, o)
            p.slab("Primary", g, [(-6.0, -1.9), (-4.6, -3.5), (4.6, -3.5), (6.0, -1.9), (6.0, 2.7), (-6.0, 2.7)], 0.6, 0.18)
            for z in (0.35, 1.2):
                p.slab("Secondary", g @ Matrix.Translation((0, 0, 0.6)), box(-5.95, z, 5.95, z + 0.55, 0.1), 0.14, 0.04)
            if i == 1:
                louvres(p, face((s * 6.15, y, -1.45), Y, Z, o), 7.4, 2.8, 3)
            else:
                for dy in (-3.0, 0, 3.0):
                    at = Vector((s * 6.15, y + dy, -1.5))
                    spun(p, "Accent", at - o * 0.08, at + o * 0.14, [(0, 1.05), (1, 0.95), (1, 0.7), (0, 0.6)], 18)
                    spun(p, "Hardware", at - o * 0.05, at + o * 0.05, [(0, 0.72), (1, 0.72)], 16)
            for dy in (-5.2, 5.2):
                for z in (-1.6, 2.15):
                    flush(p, (s * 6.15, y + dy, z), o, 0.3)
                p.slab("Detail", face((s * 4.9, y + dy * 0.7, 2.0), X * s, Z, Y), box(-0.9, -0.45, 0.9, 0.45, 0.2), 0.5, 0.1)
        # fenders over the end wheels
        for e in (1, -1):
            f = face((s * 3.3, 0, 0), Y * e, Z, o)
            p.slab("Primary", f, [(13.0, 2.6), (21.0, 2.3), (23.4, -0.4), (22.6, -0.9), (20.4, 1.2), (13.0, 1.5)], 2.9, 0.18)
            for x0 in (3.9, 4.9):
                p.slab("Secondary", frame((s * x0, e * 17.0, 2.62), X, Y), box(-0.3, -3.6, 0.3, 3.6, 0.1), 0.14, 0.04)
            for y in (14.0, 20.2):
                flush(p, (s * 5.8, e * y, 2.55), (0, 0, 1), 0.28)
            coilover(p, (s * 4.7, e * 10.6, 6.0), (s * 4.7, e * 16.6, 2.9), 0.85)
        # polished side pipes along the deck
        header(p, [((s * 4.6, y, 7.0), (s * 5.7, y - 0.8, 6.3), (s * 5.95, y - 2.6, 4.7)) for y in (8.6, 6.2, 3.8)], [None] * 3, 0.45)
        spun(p, "Accent", (s * 5.95, 7.6, 4.6), (s * 5.95, -13.0, 4.6), [(0, 0.3), (0.03, 0.7), (0.1, 0.8), (1, 0.8)], 24)
        for y in (-0.5, -11.0):
            vband(p, (s * 5.95, y, 4.6), (0, -1, 0), 0.8)
        pipetip(p, (s * 5.95, -13.0, 4.6), (0, -1, 0.12), 6.0, 0.8)
        anline(p, [(s * 4.4, -9.0, 6.8), (s * 5.3, -6.0, 7.6), (s * 5.2, -1.0, 6.6), (s * 4.4, 1.5, 7.0)], 0.34)
        anline(p, [(s * 3.0, 11.0, 6.4), (s * 4.0, 13.5, 6.0), (s * 4.6, 16.0, 3.0)], 0.32)
    # belly between the beams
    for y in (-11.0, -3.8, 3.8, 11.0):
        spun(
            p, "Detail", (-4.0, y, ZC + 0.6), (4.0, y, ZC + 0.6), [(0, 0.7), (0.1, 0.95), (0.2, 0.6), (0.8, 0.6), (0.9, 0.95), (1, 0.7)], 14
        )


def deck(p):
    f = frame((0, 0, 2.1), X, Y)
    p.slab("Hardware", f, box(-4.6, -13.0, 4.6, 13.0, 1.4), 1.3, 0.2)
    p.slab("Primary", frame((0, 0, 3.4), X, Y), box(-5.2, -11.6, 5.2, 11.6, 1.8), 3.0, 0.4)
    p.slab("Detail", frame((0, 0, 6.4), X, Y), box(-4.4, -10.4, 4.4, 10.4, 1.4), 0.5, 0.14)
    p.slab("Hardware", frame((0, 0, 6.9), X, Y), box(-3.6, -7.0, 3.6, 7.0, 1.4), 1.9, 0.2)
    for y in (-5.0, -3.0, 3.0, 5.0):
        p.slab("Detail", frame((0, y, 7.3), X, Y), box(-4.1, -0.4, 4.1, 0.4, 0.2), 0.7, 0.1)
    # square mount plate on top
    p.slab("Primary", frame((0, 0, 8.7), X, Y), box(-5.6, -5.6, 5.6, 5.6, 1.4), 0.75, 0.18)
    p.slab("Hardware", frame((0, 0, 9.4), X, Y), box(-4.8, -4.8, 4.8, 4.8, 1.2), 0.6, 0.12)
    for x in (-4.5, 0, 4.5):
        for y in (-4.5, 0, 4.5):
            if x or y:
                flush(p, (x * 1.1, y * 1.1, 9.45), (0, 0, 1), 0.34)
    for s in (1, -1):
        louvres(p, face((s * 5.2, -4.0, 5.0), Y, Z, X * s), 6.4, 2.5, 3)
        for x0 in (0.45, 1.75):
            for y in (-8.9, 8.9):
                p.slab("Secondary", frame((s * x0, y, 6.9), X, Y), box(-0.4, -2.0, 0.4, 2.0, 0.1), 0.14, 0.04)
        for y in (-10.0, -7.6, 7.6, 10.0):
            flush(p, (s * 3.6, y, 6.9), (0, 0, 1), 0.3)
    for e in (1, -1):  # drilled end covers
        g = face((0, e * 11.6, 4.9), X, Z, Y * e)
        drilled(p, g, box(-4.0, -1.3, 4.0, 1.3, 0.5), [(x, 0) for x in (-2.4, 0, 2.4)], 0.7, "Primary", 0.45)


def build():
    b = Remake("StreetTrack", (14, 48, 20), STREET, MESHES)
    b.round = (1, 2)
    look3(b)
    chassis(b.main)
    deck(b.main)
    belt(b, LINKS, link, plain_link)
    wheels = [("roller0", END, ZC, R, True), ("roller1", -END, ZC, R, False)]
    wheels += [(f"roller{i + 2}", y, ROAD_Z, ROAD_R, False) for i, y in enumerate((-4.4, 4.4))]
    for name, y, z, r, teeth in wheels:
        wheel(b.node(name, (0, y, z), soft=0), r - 0.55, teeth)
    b.spots["belt"] = [LINKS, END, ZC, R]
    b.spots["wheels"] = [[name, r] for name, _, _, r, _ in wheels]
    return b
