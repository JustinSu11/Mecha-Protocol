"""Siege track: thick iron pads on black links, iron wheels with slab spokes, and a skirt of three layered slabs on each side,
keyed together, under a riveted deck with buttress ribs and a square mount plate. y is forward, z is up."""

from kit.tier_siege import *  # noqa: F403

GRADE = "Siege"
MESHES = {
    **{c: [("main", (c,))] for c in ("Primary", "Secondary", "Accent")},
    "Hardware": [("main", ("Hardware", "Detail"))],
    "Hardware.Belt": [("link*", None)],
    **{f"Detail.Roller{i}": [(f"roller{i}", None)] for i in range(4)},
}
PLAIN = 9000

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
LINKS, R, Y0, ZC = 36, 6.2, 16.0, -3.0
ROAD_R, ROAD_Y = 2.6, 4.4
ROAD_Z = ZC - R + 0.6 + ROAD_R
PITCH = (4 * Y0 + TAU * R) / LINKS


def link(q):
    """A black link with a thick iron pad in two steps and two guide horns."""
    h = PITCH / 2
    q.slab("Hardware", frame(Vector((0, 0, -0.35)), X, Y), box(-4.5, -h + 0.14, 4.5, h - 0.14, 0.3), 0.7, 0.14)
    for x in (-2.55, 2.55):
        q.slab("Secondary", frame(Vector((x, 0, 0.3)), X, Y), box(-2.2, -h + 0.3, 2.2, h - 0.3, 0.35), 0.45, 0.14)
        q.slab("Primary", frame(Vector((x, 0, 0.7)), X, Y), box(-1.5, -0.55, 1.5, 0.55, 0.2), 0.3, 0.1)
        spun(q, "Detail", (x, 0, 0.95), (x, 0, 1.2), [(0, 0.34), (1, 0.18)], 6)
    for x in (-1.5, 1.5):
        q.slab("Hardware", frame(Vector((x * 2.95, 0, -0.55)), X, Y), box(-0.3, -0.6, 0.3, 0.6), 0.5, 0.1)


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 4.6, [(-h + 0.1, -0.4), (h - 0.1, -0.4), (h - 0.1, 0.35), (-h + 0.1, 0.35)])
    for x in (-2.55, 2.55):
        slab(q, "Secondary", 2.2, [(-h + 0.3, 0.3), (h - 0.3, 0.3), (h - 0.6, 0.9), (-h + 0.6, 0.9)], x)


def end_wheel(q, teeth):
    """A thick iron wheel: keyed outer band, five slab spokes and a bolted hub. The front one has teeth."""
    spun(q, "Hardware", X * -2.6, X * 2.6, [(0, 3.9), (1, 3.9)], 32)
    for s in (-1, 1):
        keyring(q, X * s * 3.5, X * s, 5.25, 1.3, 1.3, 8, "Secondary", 0.2, 40)
        for i in range(4):
            fr = face(
                X * s * 2.5,
                *[Vector((0, math.cos(TAU * i / 5), math.sin(TAU * i / 5))), Vector((0, -math.sin(TAU * i / 5), math.cos(TAU * i / 5)))],
                X * s,
            )
            q.slab("Primary", fr, box(0.8, -0.85, 4.4, 0.85, 0.2), 1.1, 0.22)
            hugerivet(q, fr @ Vector((3.1, 0, 1.1)), X * s, 0.45)
        spun(q, "Secondary", X * s * 2.5, X * s * 4.3, [(0, 1.9), (0.75, 1.8), (1, 1.5)], 20)
        hugerivet(q, X * s * 4.3, X * s, 0.9)
        for i in range(8):
            a = TAU * i / 8
            hugerivet(q, Vector((s * 4.15, math.cos(a) * 4.6, math.sin(a) * 4.6)), X * s, 0.28, "Detail")
    if teeth:
        for i in range(14):
            e = Vector((0, math.cos(TAU * i / 14), math.sin(TAU * i / 14)))
            t = Vector((0, -e.z, e.y))
            for x in (-3.5, 3.5):
                pts = [e * 4.9 - t * 0.65, e * (R - 0.2) - t * 0.25, e * (R - 0.2) + t * 0.25, e * 4.9 + t * 0.65]
                q.loft("Detail", FLAT, [[tuple(v + X * (x + d)) for v in pts] for d in (-0.4, 0.4)])


def road_wheel(q):
    spun(q, "Hardware", X * -3.9, X * 3.9, [(0, 1.0), (1, 1.0)], 16)
    for s in (-1, 1):
        x = s * 3.3
        spun(q, "Hardware", X * (x - s * 0.7), X * (x + s * 0.7), [(0, 2.4), (0.15, ROAD_R), (0.85, ROAD_R), (1, 2.4)], 28)
        spun(q, "Secondary", X * (x + s * 0.55), X * (x + s * 0.95), [(0, 2.0), (1, 1.85)], 24)
        for i in range(4):
            a = TAU * i / 4
            fr = face(X * (x + s * 0.9), Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a))), X * s)
            q.slab("Primary", fr, box(0.4, -0.38, 1.75, 0.38, 0.1), 0.35, 0.1)
            hugerivet(q, fr @ Vector((1.35, 0, 0.35)), X * s, 0.25, "Detail")
        hugerivet(q, X * (x + s * 0.95), X * s, 0.7)


def body(p):
    # the frame between the wheels: a dark beam and two iron girders
    p.slab("Hardware", frame(Vector((0, 0, -5.4)), X, Y), box(-2.0, -15.5, 2.0, 15.5, 0.8), 5.6, 0.3)
    for s in (-1, 1):
        p.slab(
            "Primary",
            frame(Vector((s * 2.2 - 0.35, 0, 0)), Y, Z),
            [(-17.0, -4.0), (-14.0, -6.0), (14.0, -6.0), (17.0, -4.0), (17.0, -2.0), (-17.0, -2.0)],
            0.7,
            0.2,
        )
        for y in (-ROAD_Y, ROAD_Y):
            p.slab(
                "Secondary", frame(Vector((s * 2.3 - 0.3, y, 0)), Y, Z), [(-1.3, -2.4), (-0.8, -7.0), (0.8, -7.0), (1.3, -2.4)], 0.6, 0.15
            )
        for y in (-11.6, -3.8, 3.8, 11.6):
            hugerivet(p, (s * 2.55, y, -3.8), X * s, 0.55)
        for y in (-11.8, 11.8):
            absorber(p, (s * 3.0, y - 2.6, -5.0), (s * 3.0, y + 2.6, -0.6), 0.75)
    # the deck over the top run of the belt: two layers with stepped edges
    p.slab("Primary", frame(Vector((0, 0, 4.4)), X, Y), box(-5.7, -19.0, 5.7, 19.0, 1.8), 0.9, 0.25)
    p.slab("Secondary", frame(Vector((0, 0, 5.35)), X, Y), box(-4.9, -17.6, 4.9, 17.6, 1.6), 0.6, 0.2)
    for x in (-4.1, 4.1):
        for y in (-15.6, -11.0, 11.0, 15.6):
            hugerivet(p, (x, y, 5.95), Z, 0.55)
    for y in (-13.3, 13.3):
        p.slab("Accent", frame(Vector((0, y, 5.9)), X, Y), box(-4.9, -0.3, 4.9, 0.3), 0.18, 0.05)
    # the skirt: three thick slabs on each side, keyed together
    for s in (-1, 1):
        side = face(Vector((s * 5.4, 0, 0)), Y, Z, X * s)
        flip = 1 if (side.to_3x3() @ X).y > 0 else -1
        for y0, y1 in ((-20.5, -7.4), (-6.2, 6.2), (7.4, 20.5)):
            low0 = 0.4 if y0 < -10 else -2.6
            low1 = 0.4 if y1 > 10 else -2.6
            o = [
                (y0, low0 + 1.4),
                (y0 + 2.4, -2.6),
                (y1 - 2.4, -2.6),
                (y1, low1 + 1.4),
                (y1, 4.0),
                (y1 - 1.4, 5.4),
                (y0 + 1.4, 5.4),
                (y0, 4.0),
            ]
            o = [(u * flip, v) for u, v in o]
            o = o if flip > 0 else o[::-1]
            z = stack(p, side, o, ("Primary", "Secondary"), 0.5, 0.55, 0)
            mid = (y0 + y1) / 2
            for y in (y0 + 2.0, mid - 2.0, mid + 2.0, y1 - 2.0):
                for h in (-0.9, 3.7):
                    hugerivet(p, (s * (5.4 + z), y, h), X * s, 0.42, "Accent" if h > 0 else "Detail")
            p.slab("Primary", side @ Matrix.Translation((mid * flip, 1.4, z - 0.08)), box(-3.6, -1.3, 3.6, 1.3, 0.4), 0.3, 0.1)
            for u in (-2.6, 0, 2.6):
                hugerivet(p, (s * (5.4 + z + 0.2), mid + u, 1.4), X * s, 0.34)
            scars(p, side @ Matrix.Translation(((mid + 4.3) * flip, 1.4, 0)), 2, 0.5, 0.8, z, int(mid) + 40 + s)
        for y in (-6.8, 6.8):
            keyblock(p, face((s * 6.15, y, 1.4), Y, Z, X * s), 3.0, 2.0, 0.55, "Primary")
        buttress(p, (s * 4.0, -19.0, 5.3), (s * 4.0, -12.0, 5.3), Z, 2.4, 0.9)
        buttress(p, (s * 4.0, 19.0, 5.3), (s * 4.0, 12.0, 5.3), Z, 2.4, 0.9)
    # the mount: a dark neck with ribs under a square plate
    p.slab("Hardware", frame(Vector((0, 0, 5.8)), X, Y), box(-3.0, -4.2, 3.0, 4.2, 1.0), 3.0, 0.3)
    for s in (-1, 1):
        for y in (-3.0, 3.0):
            buttress(p, (s * 2.8, y, 5.9), (s * 5.4, y, 5.9), Z, 2.8, 0.9)
        buttress(p, (0, s * 3.9, 5.9), (0, s * 9.5, 5.9), Z, 2.8, 1.2)
        for y in (-2.0, 2.0):
            pipe(p, "Detail", [(s * 3.0, y, 8.4), (s * 4.4, y * 1.6, 7.6), (s * 4.2, y * 3.2, 5.9)], 0.45, 8, 4)
    p.slab("Primary", frame(Vector((0, 0, 8.6)), X, Y), box(-5.6, -6.0, 5.6, 6.0, 1.6), 0.8, 0.22)
    p.slab("Secondary", frame(Vector((0, 0, 9.35)), X, Y), box(-4.9, -5.3, 4.9, 5.3, 1.4), 0.65, 0.2)
    for x in (-3.9, 3.9):
        for y in (-4.2, 0, 4.2):
            hugerivet(p, (x, y, 9.95), Z, 0.5)


def build():
    b = Remake("SiegeTrack", (14, 48, 20), PAINT, MESHES)
    look(b, **LOOK)
    b.round = (1, 2)
    p = b.main
    p.bevel = 0
    body(p)
    belt(b, LINKS, link, plain_link)
    wheels = [
        ("roller0", lambda q: end_wheel(q, False), (0, -Y0, ZC), R),
        ("roller1", lambda q: end_wheel(q, True), (0, Y0, ZC), R),
        *[(f"roller{i + 2}", road_wheel, (0, y, ROAD_Z), ROAD_R) for i, y in enumerate((-ROAD_Y, ROAD_Y))],
    ]
    for name, make, at, _ in wheels:
        make(b.node(name, at, soft=0))
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [[name, r] for name, _, _, r in wheels]
    return b
