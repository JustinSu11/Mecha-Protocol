"""Forbidden track, "Scorched Path". The belt is a strip of a burnt world: every link carries black ground, a burnt town, dead woods
and a glowing river, and it runs around a small blue-white sun held in two slow orbit rings. Over it stands the world's last
horizon: a broken golden corona, black peaks with burnt cathedrals, and dead moons. y is forward, z is up."""

from kit.remake import *  # noqa: F403

GRADE = "Forbidden"
PAINTS = dict(
    Primary="#1e1924",
    Rock="#4a2c35",
    Red="#c2361a",
    Gold="#e0a02e",
    Ivory="#8f7f78",
    Foam="#3fc4ff",
    Copper="#ff8a24",
    Hardware="#141017",
)
MESHES = {
    "Primary": [("main", ("Primary", "Hardware", "Rock", "Ivory"))],
    "Accent": [("main", ("Gold",))],
    "Detail": [("main", ("Red", "Copper", "Foam"))],
    "Glow": [("main", ("Glow",))],
    "Accent.HaloA": [("orbit", None)],
    "Secondary.HaloB": [("moons", None)],
    "Hardware.Belt": [("link*", None)],
    "Detail.Roller0": [("roller0", None)],
    "Detail.Roller1": [("roller1", None)],
}
GLOW = "#7f9cc8"
PLAIN = 9000

PITCH, LINKS, R, Y0, ZC = 2.57, 40, 6.2, 16.0, -2.3


def sunlight(at):
    hot = 1 - math.hypot(at.y, at.z - ZC) / 6.0
    return [(0.02, 0.08, 0.5), (0.05, 0.35, 1.0), (0.3, 0.75, 1.0), (0.95, 1.0, 1.0)], flicker(at, 0.6) * 0.9 + hot * 0.2 - 0.1


SHADES = {"Glow": lit(GLOW, sunlight)}


def prism(p, ch, x0, x1, pts):
    p.loft(ch, FLAT, [[(x, y, z) for y, z in pts] for x in (x0, x1)])


def spike(p, ch, at, top, wide, sides=5, turn=0.0):
    """A crag or a spire: a base ring, a broken shoulder and a point."""
    a, b = Vector(at), Vector(top)
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    rings = []
    for q, k in ((0.0, 1.0), (0.38, 0.62), (0.45, 0.7), (1.0, 0.03)):
        rings.append([tuple(a.lerp(b, q) + (u * math.cos(TAU * i / sides + turn + q) + v * math.sin(TAU * i / sides + turn + q)) * wide * k) for i in range(sides)])
    p.loft(ch, FLAT, rings)


def cathedral(p, at, s, size):
    """A burnt church on a crag: nave, two broken towers and windows that still glow with embers."""
    x, y, z = at

    def block(ch, y0, y1, z0, z1, deep=0.8):
        prism(p, ch, x - deep * size, x + deep * size, [(y + y0 * size, z + z0 * size), (y + y1 * size, z + z0 * size), (y + y1 * size, z + z1 * size), (y + y0 * size, z + z1 * size)])

    block("Ivory", -1.4, 1.4, -0.3, 1.3)
    prism(p, "Red", x - 0.95 * size, x + 0.95 * size, [(y - 1.6 * size, z + 1.2 * size), (y + 1.6 * size, z + 1.2 * size), (y + 0.2 * size, z + 2.4 * size)])
    for dy, high in ((-1.8, 3.2), (1.8, 2.4)):
        block("Ivory", dy - 0.55, dy + 0.55, -0.6, high * 0.7, 0.55)
        spike(p, "Primary", (x, y + dy * size, z + high * 0.68 * size), (x, y + (dy + 0.15) * size, z + high * 1.25 * size), 0.75 * size, 6)
    for dy in (-0.8, 0.0, 0.8):
        prism(p, "Copper", x + s * 0.8 * size, x + s * 0.9 * size, [(y + (dy - 0.2) * size, z + 0.1 * size), (y + (dy + 0.2) * size, z + 0.1 * size), (y + (dy + 0.2) * size, z + 0.7 * size), (y + dy * size, z + size), (y + (dy - 0.2) * size, z + 0.7 * size)])


def sun(p, b):
    """A small sun: a rough boiling ball of light, flares that loop out of it, and claws of the frame that hold its poles."""
    dice = random.Random(5)
    rings, n = [], 20
    for j in range(13):
        a = math.pi * (j + 0.02) / 12.04
        ring = []
        for i in range(n):
            t = TAU * i / n
            d = Vector((math.cos(t) * math.sin(a), math.sin(t) * math.sin(a), -math.cos(a)))
            r = 3.5 * (1 + 0.09 * noise.noise(d * 2.6) + (0.05 if (i + j) % 2 else -0.02))
            ring.append(tuple(Vector((0, 0, ZC)) + d * r))
        rings.append(ring)
    p.loft("Glow", FLAT, rings)
    for i in range(14):  # flares, curled like tongues of fire
        a = TAU * i / 14 + 0.2
        s = 1 if i % 2 else -1
        d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
        c = Vector((s * dice.uniform(0.3, 1.6), 0, ZC))
        way = [c + d * 3.1, c + d * 4.3 + t * 0.4, c + d * 4.7 + t * 1.4, c + d * 3.9 + t * 2.0]
        pipe(p, "Glow" if i % 3 else "Foam", way, lambda k: 0.42 * (1 - k) + 0.05, 6, 3)
    for s in (-1, 1):
        z = ZC + s * 3.3
        spun(p, "Gold", (0, 0, z + s * 0.1), (0, 0, z + s * 0.9), [(0, 2.0), (0.4, 1.7), (1, 0.7)], 14)
        for i in range(6):
            a = TAU * i / 6
            d = Vector((math.cos(a), math.sin(a), 0))
            pipe(p, "Gold", [Vector((0, 0, z + s * 0.5)) + d * 1.6, Vector((0, 0, z + s * 0.1)) + d * 3.1, Vector((0, 0, z - s * 1.2)) + d * 3.7], lambda k: 0.36 - 0.28 * k, 6, 3)


def orbit(q):
    """Two thin golden orbit rings around the sun, each with marks and a little burnt planet."""
    for r, tilt, x in ((5.0, 0.42, 1.0), (5.3, -0.5, -1.0)):
        pts = []
        for i in range(33):
            a = TAU * i / 32
            y, z = math.cos(a) * r, math.sin(a) * r
            pts.append(Vector((x * math.cos(a + 0.6) * r * tilt, y, z)))
        pipe(q, "Gold", pts, 0.19, 6, 1)
        for i in range(0, 32, 4):
            q.ball("Gold", tuple(pts[i]), 0.34, 8)
        q.ball("Gold", tuple(pts[5 if x > 0 else 21]), 0.85, 10)


def moons(q):
    """Three dead moons that sail slowly round over the world."""
    for x, y, z, r in ((5.4, -6.5, 7.6, 1.15), (-5.4, 6.5, 7.6, 1.15), (5.6, 8.5, 8.6, 0.6), (-5.6, -8.5, 8.6, 0.6)):
        q.ball("Rock", (x, y, z), r, 14)
        for k, tilt in ((0, 0.5), (1, -0.9), (2, 1.9)):  # lava cracks across the dead crust
            d, t = Vector((0, math.cos(tilt), math.sin(tilt))), Vector((0, -math.sin(tilt), math.cos(tilt)))
            way = [Vector((x, y, z)) + (Vector((math.copysign(math.cos(u), x), 0, 0)) + d * math.sin(u)) * r * 1.02 + t * (0.18 * r * ((i % 2) - 0.5)) for i, u in enumerate([-1.3 + 0.433 * i for i in range(7)])]
            pipe(q, "Copper", way, 0.07 * r, 4, 1)
        # a ring of broken gold round it
        pipe(q, "Gold", [(x + math.cos(a) * r * 0.35, y + math.cos(a) * r * 1.6, z + math.sin(a) * r * 0.5) for a in [TAU * i / 16 for i in range(14)]], 0.11, 5, 1)


def horizon(p, b):
    """The crown over the belt: a long ridge of black peaks with burnt cathedrals and lava cracks, under a broken golden corona."""
    dice = random.Random(9)
    top = ZC + R + 1.45
    prism(p, "Primary", -3.4, 3.4, [(-18.0, top - 0.1), (18.0, top - 0.1), (15.5, top + 1.2), (-15.5, top + 1.2)])
    for s in (-1, 1):
        pipe(p, "Gold", [(s * 3.5, -17.6, top + 0.15), (s * 3.5, 17.6, top + 0.15)], 0.22, 6, 1)
        way = [(s * 3.5, y, top + 0.55 + 0.4 * math.sin(y * 1.3)) for y in [-15.0 + 1.5 * i for i in range(21)]]
        pipe(p, "Copper", way, 0.13, 4, 1)
        for y, high, w in ((-14.5, 3.4, 1.5), (-12.0, 2.2, 1.2), (-4.5, 2.6, 1.3), (4.0, 3.0, 1.4), (13.0, 2.4, 1.2), (15.5, 3.6, 1.4)):
            spike(p, "Rock", (s * 2.6, y, top + 0.6), (s * 3.6, y + math.copysign(0.8, y), top + 0.8 + high), w, 6, y)
            spike(p, "Primary", (s * 3.0, y + 1.3, top + 0.6), (s * 3.9, y + 1.9, top + 0.6 + high * 0.55), w * 0.7, 5, y)
        cathedral(p, (s * 3.6, -9.4, top + 1.35), s, 1.1)
        cathedral(p, (s * 3.6, 9.8, top + 1.35), s, 0.95)
        # the great horns of the horizon at both ends
        for e in (-1, 1):
            way = [(s * 3.0, e * 15.0, top + 0.6), (s * 4.2, e * 20.0, top + 1.2), (s * 4.8, e * 23.0, top + 3.0), (s * 4.0, e * 22.4, top + 4.6)]
            pipe(p, "Primary", way, lambda k: 1.15 * (1 - k) + 0.08, 8, 5)
            pipe(p, "Gold", [(x + s * 0.55 * (1 - i / 3), y, z + 0.45) for i, (x, y, z) in enumerate(way)], lambda k: 0.3 * (1 - k) + 0.05, 6, 5)
        # the broken corona: an arc of gold in two pieces, with rays
        for a0, a1 in ((0.1, 1.42), (1.72, 3.04)):
            arc_pts = [(s * 2.2, math.cos(a0 + (a1 - a0) * i / 14) * 8.6, top + 0.2 + math.sin(a0 + (a1 - a0) * i / 14) * 3.75) for i in range(15)]
            pipe(p, "Gold", arc_pts, 0.6, 8, 1)
            pipe(p, "Red", [(x, y * 0.82, top + 0.2 + (z - top - 0.2) * 0.8) for x, y, z in arc_pts], 0.2, 6, 1)
            for i in range(1, 14, 3):
                x, y, z = arc_pts[i]
                spike(p, "Gold", (x, y, z), (x, y * 1.3, top + 0.2 + (z - top - 0.2) * 1.18), 0.55, 4)
    # the mount, held between the two halves of the corona
    for y in (-2.0, 2.0):
        pipe(p, "Primary", [(0, y * 1.6, top + 1.0), (0, y, 8.8)], 0.8, 8, 1)
    p.loft("Primary", FLAT, [poly_at(z, box(-3.4 + d, -3.8 + d, 3.4 - d, 3.8 - d, 1.3)) for z, d in ((8.7, 0.35), (9.0, 0), (9.7, 0), (10.0, 0.25))])
    p.loft("Gold", FLAT, [poly_at(z, box(-3.6, -4.0, 3.6, 4.0, 1.4)) for z in (9.15, 9.45)])
    # islands of rock torn from the world, hanging still at the corners
    for s in (-1, 1):
        for y, z in ((-21.5, -0.5 + top - 4.6), (21.0, top - 3.6)):
            if abs(y) > 0:
                spike(p, "Rock", (s * 5.8, y * 1.08, z + 4.6), (s * 5.8, y * 1.08, z + 2.2), 0.9, 6)
                spike(p, "Primary", (s * 5.8, y * 1.08, z + 4.5), (s * 5.8, y * 1.08 + 0.3, z + 6.0), 0.35, 4)


def cradle(p):
    """Black rails that carry the two end wheels, low enough to leave the sun in sight."""
    for s in (-1, 1):
        for up in (1, -1):
            z = ZC + up * 4.6
            pipe(p, "Primary", [(s * 4.6, -Y0, ZC + up * 0.8), (s * 4.6, -9.5, z), (s * 4.6, -4.2, z)], 0.55, 8, 1)
            pipe(p, "Primary", [(s * 4.6, 4.2, z), (s * 4.6, 9.5, z), (s * 4.6, Y0, ZC + up * 0.8)], 0.55, 8, 1)
            pipe(p, "Gold", [(s * 4.6, 4.2, z), (s * 3.0, 2.4, z + up * 0.2), (0, 0, ZC + up * 4.2)], 0.3, 6, 1)
            pipe(p, "Gold", [(s * 4.6, -4.2, z), (s * 3.0, -2.4, z + up * 0.2), (0, 0, ZC + up * 4.2)], 0.3, 6, 1)
            for y in (-9.5, -4.6, 4.6, 9.5):
                spun(p, "Gold", (s * 4.3, y, z), (s * 5.4, y, z), [(0, 0.75), (0.7, 0.65), (1, 0.2)], 10)
        for y in (-9.0, 9.0):
            pipe(p, "Hardware", [(s * 4.6, y, ZC - 4.6), (s * 4.6, y, ZC + 4.6)], 0.4, 6, 1)


def link(q):
    """A slab of the burnt world: black crust with a lava crack in its edge, a blue river along it, a burnt town and dead trees."""
    h = PITCH / 2
    prism(q, "Hardware", -5.0, 5.0, [(-h + 0.06, -0.55), (h - 0.06, -0.55), (h - 0.1, 0.05), (-h + 0.1, 0.05)])
    for s in (-1, 1):
        prism(q, "Rock", s * 2.0, s * 6.1, [(-h + 0.07, -0.05), (h - 0.07, -0.05), (h - 0.2, 0.3), (-h + 0.2, 0.3)])
        # river: runs the whole link, so that it flows on round the belt
        prism(q, "Foam", s * 6.05, s * 6.35, [(-h + 0.03, -0.3), (h - 0.03, -0.3), (h - 0.03, 0.12), (-h + 0.03, 0.12)])
        prism(q, "Copper", s * 5.0, s * 5.2, [(-0.8, -0.5), (-0.2, -0.3), (0.3, -0.55), (0.8, -0.35), (0.3, -0.62), (-0.2, -0.45)])
        # the town: two burnt houses with lit windows and a broken tower
        for y, w, high in ((-0.55, 0.42, 0.55), (0.35, 0.34, 0.4)):
            prism(q, "Ivory", s * 4.4, s * 5.5, [(y - w, 0.25), (y + w, 0.25), (y + w, 0.25 + high), (y - w, 0.25 + high)])
            prism(q, "Red", s * 4.3, s * 5.6, [(y - w - 0.08, 0.2 + high), (y + w + 0.08, 0.2 + high), (y, 0.65 + high)])
            prism(q, "Copper", s * 5.5, s * 5.56, [(y - 0.14, 0.35), (y + 0.14, 0.35), (y + 0.14, 0.2 + high), (y - 0.14, 0.2 + high)])
        spike(q, "Ivory", (s * 3.5, 0.8, 0.2), (s * 3.6, 0.85, 1.3), 0.34, 4)
        # burnt woods
        for y, x, tall in ((-0.7, 2.7, 1.2), (0.1, 3.2, 0.9), (0.75, 5.6, 1.0)):
            spike(q, "Primary", (s * x, y, 0.2), (s * (x + 0.15), y + 0.15, 0.2 + tall), 0.26, 4)
    # a lake of light in the middle of the road
    prism(q, "Foam", -1.3, 1.3, [(-h + 0.3, 0.0), (h - 0.3, 0.0), (h - 0.6, 0.18), (-h + 0.6, 0.18)])


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 5.2, [(-h + 0.06, -0.55), (h - 0.06, -0.55), (h - 0.1, 0.15), (-h + 0.1, 0.15)])
    for s in (-1, 1):
        slab(q, "Foam", 0.2, [(-h + 0.05, -0.3), (h - 0.05, -0.3), (0, 0.15)], s * 6.0)
        slab(q, "Ivory", 0.55, [(-0.9, 0.15), (0.0, 0.15), (-0.45, 1.1)], s * 4.9)
        slab(q, "Primary", 0.25, [(0.2, 0.15), (0.9, 0.15), (0.6, 1.2)], s * 3.0)


def wheel(q):
    """End wheels: a black gear of the world with a golden sun face of eight rays."""
    w = R - 0.65
    for s in (-1, 1):
        for ch, x0, x1, r0, r1 in (("Primary", 3.2, 4.9, w - 1.0, w), ("Gold", 4.8, 5.3, w - 1.15, w - 0.65), ("Red", 4.7, 5.1, 2.3, 2.8)):
            spun(q, ch, (s * x0, 0, 0), (s * x1, 0, 0), [(0, r1 - 0.1), (0.3, r1), (0.7, r1), (1, r1 - 0.1), (1, r0), (0, r0), (0, r1 - 0.1)], 30)
        for i in range(8):
            a = TAU * i / 8
            d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
            for ch, r0, r1, wide, x in (("Gold", 1.2, w - 0.9, 0.55, 5.0), ("Primary", 1.0, w - 0.8, 0.22, 4.4)):
                pts = [d * r0 + t * wide, d * r1, d * r0 - t * wide]
                q.loft(ch, FLAT, [[tuple(v + Vector((s * xx, 0, 0))) for v in pts] for xx in (x - 0.5, x)])
            q.ball("Copper", (s * 5.25, math.sin(a + TAU / 16) * (w - 0.9), math.cos(a + TAU / 16) * (w - 0.9)), 0.3, 8)
        spun(q, "Gold", (s * 3.2, 0, 0), (s * 5.6, 0, 0), [(0, 1.6), (0.8, 1.55), (1, 1.1)], 16)
        spun(q, "Foam", (s * 5.55, 0, 0), (s * 6.1, 0, 0), [(0, 0.85), (0.6, 0.6), (1, 0.05)], 10)


def build():
    b = Remake("ForbiddenTrack", (14, 48, 20), PAINTS, MESHES)
    b.round = (1, 2)
    p = b.main
    sun(p, b)
    cradle(p)
    horizon(p, b)
    orbit(b.node("orbit", (0, 0, ZC), soft=0))
    moons(b.node("moons", soft=0))
    belt(b, LINKS, link, plain_link)
    for name, y in (("roller0", -Y0), ("roller1", Y0)):
        wheel(b.node(name, (0, y, ZC), soft=0))
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [["roller0", R], ["roller1", R]]
    b.shine = dict(
        Primary=(0.55, 0.3),
        Rock=(0.1, 0.8),
        Red=(0.2, 0.45),
        Gold=(0.9, 0.3),
        Ivory=(0.05, 0.5),
        Foam=(0.2, 0.2),
        Copper=(0.3, 0.35),
        Hardware=(0.5, 0.5),
    )
    return b
