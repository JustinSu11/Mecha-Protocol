"""Warlord wheel, "War Chariot", Blood Throne. A bronze war chariot wheel: eight turned spokes, an iron tyre with bronze hobnails, and four
curved scythes on its hub. The hub holds a heart of molten red wax that runs out along channels in the spokes and drips off. The axle
is x, +x is the outer side, the mech is on top"""

from kit.remake import *  # noqa: F403
from kit.remake import linear

GRADE = "Warlord"
PAINTS = dict(
    Primary="#b97a30",
    Secondary="#70451f",
    Accent="#8e0f20",
    Gold="#f0bc4c",
    Hardware="#1d161a",
    Detail="#c9cbd4",
)
MESHES = {
    "Detail.Fork": [("main", None)],
    "Glow": [("*", ("Glow",))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Detail": [("*", ("Detail", "Hardware"))],
}
# The points give the glow its color, so the mesh itself is white.
GLOW = "#ffffff"
PLAIN = 9000


def molten_wax(point, _facing):
    """Red wax: a swirl in the heart, and brighter lumps that run down the spokes and the blades."""
    r = math.hypot(point.y, point.z)
    a = math.atan2(point.z, point.y)
    if r < 2.45:
        hot = 0.5 + 0.5 * math.sin(a * 3 + 4 * math.log(r + 0.5)) * min(1, r) + 0.35 * max(0, 1 - r / 1.6)
    else:
        hot = max(0, math.sin(r * 2.2 + a * 1.3)) ** 2
    hot = min(1, max(0, hot))
    low, high = linear("#720a18"), linear("#ff3c38")
    return tuple(c + (h - c) * hot for c, h in zip(low, high))


SHADES = {"Glow": molten_wax}
SPOKES = 8


def W(a, r, x=0):
    """A spot on the wheel: angle around the axle (a quarter turn is up), distance from it, place along it."""
    return Vector((x, math.cos(a) * r, math.sin(a) * r))


def lathe(q, ch, prof, n=96):
    """A ring around the axle from (x, r) points."""
    q.loft(ch, FLAT, [[tuple(W(TAU * i / n, r, x)) for i in range(n)] for x, r in prof + prof[:1]], False)


def side(a, r, x, s):
    """A plane on a face of the wheel, looking out along s: its first axis runs around, its second away from the axle."""
    return face(W(a, r, x), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))


def dome(q, ch, at, out, r, sides=10):
    """A domed hobnail on a washer."""
    at, out = Vector(at), Vector(out).normalized()
    spun(q, ch, at - out * 0.04, at + out * r * 0.9, [(0, r * 1.2), (0.2, r * 1.2), (0.3, r * 0.9), (0.7, r * 0.7), (1, r * 0.15)], sides)


def tyre(w):
    """The bronze felloe with its iron tyre: sixteen shoes, bolted over the joints with straps and studded with hobnails."""
    lathe(w, "Primary", [(-1.7, 8.75), (-1.95, 9.0), (-1.95, 10.55), (-1.6, 10.8), (1.6, 10.8), (1.95, 10.55), (1.95, 9.0), (1.7, 8.75)])
    for s in (1, -1):
        lathe(w, "Gold", [(s * 1.85, 8.85), (s * 2.12, 8.9), (s * 2.12, 9.12), (s * 1.9, 9.2)])
        lathe(w, "Accent", [(s * 1.85, 9.3), (s * 2.03, 9.36), (s * 2.03, 10.2), (s * 1.85, 10.26)])
        lathe(w, "Gold", [(s * 1.85, 10.34), (s * 2.14, 10.4), (s * 2.14, 10.62), (s * 1.85, 10.7)])
        for i in range(48):
            a = TAU * i / 48
            if i % 3:
                dome(w, "Gold", W(a, 9.78, s * 2.0), (s, 0, 0), 0.19)
            else:  # an inlaid lozenge between each pair of studs
                w.slab("Primary", side(a, 9.78, s * 2.0, s), [(-0.36, 0), (0, -0.42), (0.36, 0), (0, 0.42)], 0.17, 0.06)
    for i in range(16):
        a = TAU * i / 16
        gap = TAU / 16
        rings = []
        for k in range(7):
            b = a + 0.012 + (gap - 0.024) * k / 6
            rings.append(
                [tuple(W(b, r, x)) for x, r in ((-2.7, 10.72), (-2.85, 10.95), (-2.45, 11.45), (2.45, 11.45), (2.85, 10.95), (2.7, 10.72))]
            )
        w.loft("Hardware", FLAT, rings)
        for u, x in ((0.3, -1.55), (0.3, 1.55), (0.72, 0.0)):
            b = a + gap * u
            dome(w, "Primary", W(b, 11.42, x), W(b, 1), 0.46)
        for u, x in ((0.3, 0.0), (0.72, -1.7), (0.72, 1.7)):
            b = a + gap * u
            dome(w, "Detail", W(b, 11.42, x), W(b, 1), 0.2)
        # the strap over the joint, and its ends bolted down both sides of the felloe
        rings = [
            [tuple(W(a + d, r, x)) for x, r in ((-3.0, 10.9), (-2.55, 11.62), (2.55, 11.62), (3.0, 10.9), (2.45, 11.2), (-2.45, 11.2))]
            for d in (-0.035, 0.035)
        ]
        w.loft("Secondary", FLAT, rings)
        for s in (1, -1):
            f = side(a, 10.45, s * 2.16, s)
            w.slab("Secondary", f, [(-0.34, 0.62), (-0.34, -0.55), (0, -0.95), (0.34, -0.55), (0.34, 0.62)], 0.4, 0.09)
            w.bolt(f, 0, -0.3, 0.38, 0.19, "Gold")


def spokes(w, wax):
    """Eight turned spokes with collars, a forked foot at the felloe, and a channel of wax down both faces."""
    for i in range(SPOKES):
        a = TAU * i / SPOKES + 0.2
        e = W(a, 1)
        spun(
            w,
            "Accent",
            e * 3.1,
            e * 9.0,
            [(0, 1.05), (0.1, 1.0), (0.16, 0.72), (0.38, 0.95), (0.55, 0.9), (0.78, 0.6), (0.88, 0.62), (1, 0.85)],
            20,
        )
        for r0, r1, k in ((3.25, 3.9, 1.22), (4.45, 4.75, 0.98), (7.35, 7.75, 0.88), (8.45, 9.0, 1.05)):
            spun(w, "Primary", e * r0, e * r1, [(0, k * 0.85), (0.2, k), (0.45, k * 1.08), (0.8, k), (1, k * 0.82)], 20)
        t = W(a + math.pi / 2, 1)
        for d in (1, -1):  # the forked foot: a curl of bronze to each side along the felloe
            w.horn(
                "Primary",
                [e * 7.6 + t * d * 0.4, e * 8.35 + t * d * 0.9, e * 8.75 + t * d * 1.65, e * 8.25 + t * d * 2.05],
                [0.36, 0.34, 0.27, 0.1],
                8,
                0.8,
            )
            dome(w, "Gold", e * 8.25 + t * d * 2.05, (1, 0, 0), 0.17, 8)
        for s in (1, -1):  # the channel: two bronze lips and the wax between them
            for d in (1, -1):
                pipe(
                    w,
                    "Gold",
                    [e * r + t * d * 0.36 + Vector((s * x, 0, 0)) for r, x in ((3.9, 1.0), (5.3, 1.05), (7.0, 0.8), (8.5, 0.95))],
                    0.09,
                    6,
                    3,
                )
            pipe(
                wax,
                "Glow",
                [e * r + Vector((s * x, 0, 0)) for r, x in ((3.4, 1.05), (5.3, 1.04), (7.0, 0.78), (8.6, 0.95), (9.1, 1.9), (9.75, 2.1))],
                0.27,
                8,
                4,
            )
        # the lashing of dark hide where the spoke leaves the hub
        coil(w, "Hardware", e * 3.95, e * 4.4, 0.93, 3, 0.13, 6, 12)


def hub(w, wax):
    """The nave: a lacquered drum with bronze hoops, and on each end a pierced rosette that holds the molten heart."""
    lathe(w, "Accent", [(-2.5, 2.4), (-2.6, 3.15), (-1.6, 3.55), (1.6, 3.55), (2.6, 3.15), (2.5, 2.4)])
    for s in (1, -1):
        lathe(w, "Primary", [(s * 1.35, 3.45), (s * 1.45, 3.85), (s * 2.05, 3.82), (s * 2.15, 3.35)])
        lathe(w, "Primary", [(s * 2.3, 2.6), (s * 2.4, 3.4), (s * 3.0, 3.25), (s * 3.25, 2.7), (s * 3.25, 2.3), (s * 2.4, 2.2)])
        lathe(w, "Gold", [(s * 3.2, 2.2), (s * 3.45, 2.28), (s * 3.45, 2.52), (s * 3.2, 2.6)])
        for i in range(16):
            dome(w, "Gold", W(TAU * i / 16, 2.93, s * 3.12), (s, 0, 0), 0.19, 8)
        # the heart behind the rosette
        spun(wax, "Glow", (s * 2.2, 0, 0), (s * 3.05, 0, 0), [(0, 2.3), (0.6, 2.25), (0.75, 2.0), (0.85, 1.7), (0.93, 1.1), (1, 0.5)], 48)
        # the rosette: eight curled tongues of bronze that meet at a boss
        for i in range(8):
            a = TAU * i / 8 + 0.2
            e, t = W(a, 1), W(a + math.pi / 2, 1)
            out = Vector((s, 0, 0))
            for d in (1, -1):
                pipe(
                    w,
                    "Primary",
                    [e * 0.8 + out * 3.35, e * 1.25 + t * d * 0.5 + out * 3.3, e * 1.85 + t * d * 0.5 + out * 3.22, e * 2.32 + out * 3.25],
                    0.14,
                    7,
                    4,
                )
        lathe(w, "Gold", [(s * 3.1, 1.75), (s * 3.34, 1.8), (s * 3.34, 1.98), (s * 3.1, 2.04)], 48)
        spun(w, "Primary", (s * 2.9, 0, 0), (s * 3.55, 0, 0), [(0, 0.95), (0.75, 0.92), (1, 0.75)], 24)
        spun(w, "Gold", (s * 3.5, 0, 0), (s * 3.75, 0, 0), [(0, 0.62), (0.6, 0.55), (1, 0.3)], 8)


def scythes(w, wax):
    """Four curved blades on a bronze ring at the end of the axle, swept back against the roll. The ring is open, so the heart shows
    through it. Each blade has a dark spine, a ground edge and a groove that the wax runs along."""
    ring_x = 4.3
    lathe(w, "Hardware", [(4.05, 2.55), (4.05, 3.3), (4.4, 3.35), (4.55, 3.1), (4.55, 2.6), (4.4, 2.45)], 64)
    lathe(w, "Gold", [(4.5, 2.62), (4.68, 2.66), (4.68, 2.82), (4.5, 2.86)], 64)
    for i in range(8):  # the stays that hold the ring off the hub
        a = TAU * i / 8 + 0.6
        spun(w, "Primary", W(a, 2.9, 2.9), W(a, 2.9, 4.1), [(0, 0.32), (0.25, 0.22), (0.75, 0.22), (1, 0.34)], 10)
    for i in range(4):
        a = TAU * i / 4 + 0.6
        # spine and edge as (radius, angle back) from the root to the point
        spine = [(2.9, -0.18), (4.6, -0.1), (6.4, -0.04), (8.2, 0.07), (9.6, 0.25), (10.6, 0.52), (11.0, 0.85)]
        edge = [(2.9, 0.34), (4.2, 0.20), (5.9, 0.17), (7.6, 0.25), (9.0, 0.40), (10.2, 0.63), (11.0, 0.85)]
        rings, ground = [], []
        for (r0, d0), (r1, d1) in zip(spine, edge):
            p0, p1 = W(a + d0, r0, ring_x), W(a + d1, r1, ring_x)
            m = p0.lerp(p1, 0.55)
            out = Vector((1, 0, 0))
            rings.append([tuple(v) for v in (p0 - out * 0.3, p0 + out * 0.3, m + out * 0.24, m - out * 0.24)])
            ground.append([tuple(v) for v in (m - out * 0.17, m + out * 0.17, p1 + out * 0.02, p1 - out * 0.02)])
        w.loft("Secondary", FLAT, rings)
        w.loft("Detail", FLAT, ground)
        back = [W(a + d, r + 0.05, ring_x) for r, d in spine]
        pipe(w, "Hardware", back, lambda t: 0.36 * (1 - t) + 0.06, 8, 4)
        groove = [W(a + d0, r0, 4.6).lerp(W(a + d1, r1, 4.6), 0.32) for (r0, d0), (r1, d1) in zip(spine[:-1], edge[:-1])]
        pipe(wax, "Glow", groove, lambda t: 0.15 * (1 - t) + 0.04, 6, 4)
        for k in (1, 2, 3, 4):  # hooked teeth on the back of the spine, and a rivet under each
            (r, d), (r2, d2) = spine[k], spine[k + 1]
            base, on = W(a + d, r, ring_x), W(a + d + (d2 - d) * 0.45, r + (r2 - r) * 0.45, ring_x)
            tip = W(a + d - 0.06 - 0.01 * k, r + 0.75, ring_x)
            w.loft("Hardware", FLAT, [[tuple(v + Vector((x, 0, 0))) for v in (base, on, tip)] for x in (-0.16, 0.16)])
            dome(w, "Gold", W(a + d, r, ring_x).lerp(W(a + edge[k][1], edge[k][0], ring_x), 0.14) + Vector((0.3, 0, 0)), (1, 0, 0), 0.17, 8)
        # the socket that holds the blade to the ring
        f = side(a + 0.08, 3.1, 4.55, 1)
        w.slab("Primary", f, [(-0.95, -0.75), (0.95, -0.75), (0.75, 0.6), (0, 1.3), (-0.75, 0.6)], 0.3, 0.1)
        for x, y in ((-0.45, -0.3), (0.45, -0.3), (0, 0.55)):
            w.bolt(f, x, y, 0.28, 0.18, "Gold")


def build():
    b = Remake("WarlordWheel", (10, 24, 24), PAINTS, MESHES)
    w = b.node("wheel", (0, 0, 0), None, 0.05)
    wax = b.node("wax", (0, 0, 0), None, 0)
    tyre(w)
    spokes(w, wax)
    hub(w, wax)
    scythes(w, wax)
    fork(b.main)
    b.shine = dict(
        Primary=(0.92, 0.3),
        Secondary=(0.85, 0.42),
        Accent=(0.45, 0.28),
        Gold=(1.0, 0.22),
        Hardware=(0.6, 0.45),
        Detail=(0.95, 0.22),
    )
    return b


def fork(p):
    """The still arm on the inner side, the chariot's yoke: two lacquered arms bound with hide, a bronze war shield on the axle."""
    spun(p, "Hardware", (-4.1, 0, 0), (-2.4, 0, 0), [(0, 1.5), (1, 1.5)], 24)
    for y in (-1.0, 1.0):
        pts = [(-4.1, y * 0.9, 0.5), (-4.15, y * 2.1, 3.6), (-4.15, y * 2.4, 7.0), (-3.8, y * 1.6, 10.0), (-2.9, y * 1.1, 11.5)]
        pipe(p, "Accent", pts, 0.62, 12, 5)
        for z, at in ((3.6, 2.1), (7.0, 2.4)):
            spun(
                p,
                "Primary",
                (-4.15, y * at, z - 0.55),
                (-4.15, y * at * 1.02, z + 0.55),
                [(0, 0.66), (0.2, 0.86), (0.8, 0.86), (1, 0.66)],
                16,
            )
        coil(p, "Hardware", (-4.15, y * 2.22, 4.7), (-4.15, y * 2.36, 5.9), 0.68, 5, 0.13, 6, 12)
        dome(p, "Gold", (-4.95, y * 2.1, 3.6), (-1, 0, 0), 0.26)
        dome(p, "Gold", (-4.95, y * 2.4, 7.0), (-1, 0, 0), 0.26)
    p.slab(
        "Primary",
        face((-4.2, 0, 8.6), (0, -1, 0), Z, (-1, 0, 0)),
        [(-2.6, 0.5), (0, -0.7), (2.6, 0.5), (2.4, 1.1), (0, 0.5), (-2.4, 1.1)],
        0.45,
        0.12,
    )
    # the war shield over the axle: a bronze boss in a crimson field, a gold rim and nails
    for x, r, ch in ((-4.55, 3.0, "Primary"), (-4.72, 2.55, "Accent")):
        spun(p, ch, (x + 0.55, 0, 0), (x, 0, 0), [(0, r), (0.7, r), (1, r - 0.22)], 48)
    hoop(p, "Gold", 4.6, 4.95, 2.45, 2.75, 0.1, 48, frame((0, 0, 0), Z, (-1, 0, 0)))
    for i in range(16):
        dome(p, "Gold", (-4.6, math.cos(TAU * i / 16) * 2.8, math.sin(TAU * i / 16) * 2.8), (-1, 0, 0), 0.17, 8)
    for i in range(8):
        a = TAU * i / 8
        f = face((-4.7, math.cos(a) * 1.25, math.sin(a) * 1.25), (0, math.sin(a), -math.cos(a)), (0, math.cos(a), math.sin(a)), (-1, 0, 0))
        p.slab("Gold", f, [(-0.3, -0.2), (0.3, -0.2), (0, 1.05)], 0.15, 0.05)
    spun(p, "Primary", (-4.6, 0, 0), (-5.0, 0, 0), [(0, 1.15), (0.4, 1.05), (0.75, 0.7), (1, 0.25)], 24)
    # the mounting plate with its bronze edge
    p.slab("Hardware", frame((0, 0, 11.35), X, Y), box(-4.4, -3.2, 2.4, 3.2, 0.9), 0.65, 0.12)
    p.band("Primary", frame((0, 0, 11.3), X, Y), box(-4.4, -3.2, 2.4, 3.2, 0.9), 0.0, 0.45, 0.2, 0.35)
    for x in (-3.3, 1.3):
        for y in (-2.2, 2.2):
            p.bolt(frame((x, y, 11.45), Y, X), 0, 0, 0, 0.3, "Gold")
