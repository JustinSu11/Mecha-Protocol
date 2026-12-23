"""Extinction thruster, "Falling Star". A burning meteorite held in an iron claw: it burns as if it were still falling, and the
fire blows out through a bell of heat shields that float behind it. The mech is at +y, the fire goes to -y"""

from kit.remake import *  # noqa: F403

GRADE = "Extinction"
PAINTS = dict(
    Primary="#eee6d4",
    Secondary="#2f5fe0",
    Accent="#d9561c",
    Hardware="#201d22",
    Detail="#a9adb8",
    Gold="#f0b22c",
    Copper="#b8612e",
    Rock="#57423a",
)
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold", "Copper"))],
    # The meteorite turns, so it has a mesh of its own, and the black iron shares the steel's.
    "Hardware.HaloA": [("rock", None)],
    "Detail": [("*", ("Detail", "Hardware", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffd2aa"
PLAIN = 9000

# Where the meteorite hangs, and how big it is.
STAR, ROCK = 0.6, 4.0


def fire(point, _facing):
    """The heart under the crust is molten orange with white spots, and the bell is lined with orange fire."""
    if (point - Vector((0, STAR, 0))).length < ROCK * 0.9:
        hot = min(1, max(0, 0.45 + 1.8 * noise.noise(point * 0.8)))
        return (0.4 + 0.6 * hot, 0.07 + 0.93 * hot**2, 0.9 * hot**4)
    if point.y < -3:
        return (0.8, 0.22, 0.05)
    return (1, 0.55, 0.25)


SHADES = {"Glow": fire}


def radial(a, r, y):
    """A point at an angle around the thrust axis."""
    return across(a)[0] * r + yv(y)


def curved(q, ch, a, path, half, thick, n=8):
    """A piece of a bell: it follows the (y, r) path to the back and is bent round the axis, `half` radians to each side of `a`."""
    rings = []
    for y, r in path:
        inner = [radial(a + half * (2 * k / n - 1), r - thick / 2, y) for k in range(n + 1)]
        outer = [radial(a + half * (2 * k / n - 1), r + thick / 2, y) for k in range(n, -1, -1)]
        rings.append([tuple(v) for v in inner + outer])
    q.loft(ch, FLAT, rings)


def meteorite(p, seed=5):
    """The rock: a fusion crust broken into plates, so that the white heat shows in the cracks, with the thumbprint pits of a fall."""
    d = random.Random(seed)

    def way():
        return Vector([d.gauss(0, 1) for _ in range(3)]).normalized()

    ico = bmesh.new()
    bmesh.ops.create_icosphere(ico, subdivisions=4, radius=1)
    plates = [way() for _ in range(20)]
    pits = [(way(), d.uniform(0.18, 0.34)) for _ in range(34)]

    def height(v):
        r = ROCK * (1 + 0.1 * noise.noise(v * 1.8) + 0.09 * noise.noise(v * 4.5))
        for c, size in pits:
            r -= 0.34 * math.exp(-(((v - c).length / size) ** 2))
        return r

    owner = {}
    for f in ico.faces:
        m = f.calc_center_median().normalized()
        m = (
            m + Vector((noise.noise(m * 3), noise.noise(m * 3 + Vector((5, 0, 0))), noise.noise(m * 3 + Vector((0, 7, 0))))) * 0.35
        ).normalized()
        owner.setdefault(max(range(len(plates)), key=lambda i: m.dot(plates[i])), []).append(f)
    for faces in owner.values():
        verts = {v for f in faces for v in f.verts}
        middle = sum((v.co for v in verts), Vector()).normalized()
        rim = {v for f in faces for e in f.edges if sum(1 for g in e.link_faces if g in faces) == 1 for v in e.verts}
        lift = d.uniform(-0.14, 0.2)
        bm = p.mesh["Rock"]
        out, inn = {}, {}
        for v in verts:
            u = v.co.normalized()
            shrink = 0.12 if v in rim else 0.0
            u2 = u.lerp(middle, shrink).normalized()
            out[v] = bm.verts.new(u2 * (height(u) + lift - (0.3 if v in rim else 0)))
            inn[v] = bm.verts.new(u2 * (ROCK * 0.8))
        for f in faces:
            bm.faces.new([out[v] for v in f.verts])
            bm.faces.new([inn[v] for v in reversed(f.verts)])
            for loop in f.loops:
                e = loop.edge
                if sum(1 for g in e.link_faces if g in faces) == 1:
                    a, b = loop.vert, loop.link_loop_next.vert
                    bm.faces.new((out[b], out[a], inn[a], inn[b]))
    ico.free()


def build():
    b = Remake("ExtinctionThruster", (12, 20, 12), PAINTS, MESHES)
    p = b.main
    corners = [TAU * i / 4 + TAU / 8 for i in range(4)]
    flanks = [TAU * i / 4 for i in range(4)]

    # The mount: an eight-sided iron plate and a gold-foil drive drum behind it
    spun(p, "Hardware", yv(10), yv(9.0), [(0, 3.9), (0.2, 4.4), (0.8, 4.4), (1, 4.0)], 8)
    boltring(p, yv(9.0), (1, 0, 0), (0, 0, -1), 3.75, 8, 0.32, TAU / 16)
    spun(p, "Gold", yv(9.05), yv(5.2), [(0, 3.0), (0.06, 3.3), (0.94, 3.3), (1, 3.0)], 8)
    for y in (8.6, 7.1, 5.6):
        hoop(p, "Hardware", y - 0.2, y + 0.2, 2.9, 3.5, 0.08, 48)
    for i in range(24):  # crumpled foil: small raised diamonds
        a = TAU * i / 24 + 0.1
        e, t = across(a)
        for k, y in enumerate((7.85, 6.35)):
            f = face(e * 3.17 + yv(y + (0.18 if (i + k) % 2 else -0.18)), t, yv(1), e)
            p.slab("Gold", f, [(0, -0.55), (0.4, 0), (0, 0.55), (-0.4, 0)], 0.13 + 0.07 * ((i * 7 + k) % 3), 0.04)
    for y, r in ((5.25, 3.7), (4.55, 3.4)):
        hoop(p, "Detail", y - 0.28, y + 0.28, 2.4, r, 0.14, 48)
    # the drive face behind the rock: a stepped iron dish with a ring of injector ports
    spun(p, "Hardware", yv(4.6), yv(3.7), [(0, 3.0), (0.5, 2.8), (1, 2.0)], 40)
    hot = b.node("hot")
    for i in range(10):
        a = TAU * i / 10
        spun(p, "Gold", radial(a, 2.4, 4.3), radial(a, 2.4, 3.8), [(0, 0.34), (0.5, 0.42), (1, 0.3)], 8)
        spun(hot, "Glow", radial(a, 2.4, 3.81), radial(a, 2.4, 3.74), [(0, 0.22), (1, 0.2)], 8)

    # Four armor plates float off the drum, each with a lit seam under it
    for i, a in enumerate(flanks):
        n = b.node(f"plate{i}")
        arc_at = lambda r, y, u: radial(a + u, r, y)
        for y0, y1, r, col in ((9.0, 7.0, 4.75, "Primary"), (6.8, 4.9, 4.9, "Primary")):
            rings = []
            for k in range(13):
                u = -0.55 + 1.1 * k / 12
                q = abs(k - 6) / 6
                top, bot = y0 - 0.35 * q**2, y1 + 0.35 * q**2
                rings.append(
                    [
                        tuple(arc_at(rr_, y, u))
                        for y, rr_ in (
                            (top, r - 0.25),
                            (top, r + 0.05),
                            (top - 0.25, r + 0.3),
                            (bot + 0.25, r + 0.3),
                            (bot, r + 0.05),
                            (bot, r - 0.25),
                        )
                    ]
                )
            n.loft(col, FLAT, rings)
            for u in (-0.4, 0.4):
                for y in (y0 - 0.55, y1 + 0.55):
                    e, t = across(a + u)
                    n.bolt(face(e * (r + 0.28) + yv(y), t, yv(1), e), 0, 0, 0, 0.19)
        pipe(n, "Gold", [arc_at(5.1, 6.9, -0.55 + 1.1 * k / 12) for k in range(13)], 0.19, 8, 1)
        e, t = across(a)
        f = face(e * 5.18 + yv(8.0), t, yv(1), e)
        n.slab("Accent", f, box(-1.5, -0.34, 1.5, 0.34, 0.16), 0.16, 0.05)
        for k in range(-2, 3):
            n.slab(
                "Hardware", f @ Matrix.Translation((k * 0.55, 0, 0.12)), [(-0.2, -0.3), (0.03, -0.3), (0.2, 0.3), (-0.03, 0.3)], 0.08, 0.02
            )
        f = face(e * 5.2 + yv(5.85), t, yv(1), e)
        n.vent(f @ Matrix.Translation((0, 0, -0.1)), 2.2, 1.2, 4)
        s = b.node(f"seam{i}")
        pipe(s, "Glow", [radial(a - 0.42 + 0.84 * k / 8, 3.6, 6.9) for k in range(9)], 0.17, 8, 1)
        for u in (-0.3, 0.3):  # the posts of light's sockets, on the drum
            spun(p, "Detail", radial(a + u, 3.0, 6.9), radial(a + u, 3.75, 6.9), [(0, 0.45), (0.6, 0.38), (1, 0.22)], 10)

    # The claw: four strong iron fingers that hold the meteorite, open windows between them
    for a in corners:
        e, t = across(a)
        at = lambda r, y: e * r + yv(y)
        root, knuckle, joint, tip = at(3.1, 5.3), at(5.35, 3.4), at(5.45, 0.5), at(3.55, -1.9)
        # three bones, each thick in the middle, and a hooked talon that bites into the rock
        p.horn("Detail", [root, at(4.5, 4.7), knuckle], [0.75, 0.88, 0.75], 8, 0.85, t)
        p.horn("Detail", [knuckle, at(5.85, 2.0), joint], [0.72, 0.85, 0.66], 8, 0.85, t)
        p.horn("Detail", [joint, at(5.1, -0.9), at(4.4, -1.75), tip], [0.66, 0.66, 0.42, 0.08], 8, 0.85, t)
        for c, r in ((knuckle, 0.95), (joint, 0.85)):
            spun(p, "Gold", c - t * 0.8, c + t * 0.8, [(0, r * 0.7), (0.15, r), (0.85, r), (1, r * 0.7)], 14)
            spun(p, "Hardware", c - t * 0.95, c + t * 0.95, [(0, 0.3), (1, 0.3)], 8)
        # a navy guard over the first two bones
        p.horn("Secondary", [at(4.5, 5.1), at(5.95, 3.9), at(6.4, 2.1), at(6.15, 0.9)], [0.6, 0.95, 0.95, 0.55], 6, 0.6, t)
        for r, y in ((6.45, 3.0), (6.75, 2.0)):
            f = face(at(r, y), t, yv(1), e)
            p.rivet(f, 0, 0, 0, 0.22)
        lug(p, root - t * 0.85, root + t * 0.85, 0.75)
        p.piston(at(3.4, 5.6), at(4.8, 4.2), 0.34, 0.4)

    # The throat: a heavy ring behind the rock that the claws close on, wound with copper
    hoop(p, "Hardware", -4.5, -3.55, 2.55, 3.55, 0.2, 56)
    hoop(p, "Gold", -3.7, -3.4, 2.5, 3.1, 0.08, 48)
    for i in range(16):
        a = TAU * i / 16
        e, t = across(a)
        coil(p, "Copper", radial(a - 0.13, 3.5, -4.05), radial(a + 0.13, 3.5, -4.05), 0.5, 3, 0.11, 6, 10)
    hoop(p, "Detail", -4.85, -4.45, 2.55, 3.15, 0.1, 48)
    liner = b.node("liner")
    tube(liner, "Glow", [(-3.6, 2.35), (-3.6, 2.57), (-4.95, 2.75), (-4.95, 2.55)], 40)

    # The bell: eight heat shields that float behind the throat, each its own node
    path = [(-5.25, 3.05), (-6.5, 3.55), (-8.2, 4.45), (-9.9, 5.45)]
    for i in range(8):
        a = TAU * i / 8
        e, t = across(a)
        n = b.node(f"petal{i}")
        o = lambda r, y: e * r + yv(y)
        curved(n, "Hardware", a, path, 0.355, 0.3)
        for k, (s0, s1) in enumerate(((0, 1), (1, 2), (2, 3))):  # three ceramic tiles down the outside
            (y0, r0), (y1, r1) = path[s0], path[s1]
            tile = [(y0 + (y1 - y0) * q, r0 + (r1 - r0) * q + 0.24) for q in (0.07, 0.5, 0.93)]
            curved(n, "Primary" if k == 2 else "Secondary", a, tile, 0.3, 0.26)
            for side in (-1, 1):
                y, r = tile[1]
                ee, tt = across(a + side * 0.22)
                n.rivet(face(ee * (r + 0.13) + yv(y), tt, yv(1), ee), 0, 0, 0, 0.14)
        # on the tiles: a scorched cooling slot, and two orange bands
        f = face(o(4.37, -7.35), t, (o(4.45, -8.2) - o(3.55, -6.5)).normalized(), e)
        n.vent(f, 1.4, 1.0, 3)
        for q in (-9.35, -9.05):
            n.bent(
                "Accent",
                [o(r + 0.44, y) + t * u * 0.9 for u, r, y in ((-1, 5.06, q), (0, 5.06, q), (1, 5.06, q))],
                [0.14, 0.14, 0.14],
                0.1,
                yv(1),
                0.03,
            )
        for side in (-1, 1):
            pipe(n, "Gold", [radial(a + side * 0.355, r + 0.1, y) for y, r in path], 0.15, 8, 4)
        pipe(n, "Gold", [radial(a + 0.355 * (k / 4 - 1), 5.55, -9.95) for k in range(9)], 0.2, 8, 1)
        n.horn("Accent", [o(3.6, -5.5), o(4.25, -6.6), o(4.9, -7.7)], [0.16, 0.24, 0.1], 6)
        spun(n, "Detail", o(2.9, -5.3), o(3.6, -5.3), [(0, 0.3), (0.5, 0.42), (1, 0.3)], 10)
        for u in (-0.22, 0.0, 0.22):  # cooling pipes down the inside
            pipe(n, "Copper", [radial(a + u, r - 0.2, y) for y, r in path], 0.17, 8, 4)
        for y, r in path[1:]:  # and the ribs that hold them
            pipe(n, "Gold" if y < -9 else "Detail", [radial(a + 0.355 * (k / 4 - 1), r - 0.34, y) for k in range(9)], 0.15, 8, 1)
        g = b.node(f"inner{i}")
        g.bent("Glow", [o(r - 0.19, y) for y, r in path[:2]], [0.14, 0.14], 0.06, t, 0.02)

    # The meteorite, and the white heart that shows in its cracks
    rock = b.node("rock", (0, STAR, 0))
    meteorite(rock)
    heart = b.node("heart", (0, STAR, 0))
    heart.ball("Glow", (0, 0, 0), ROCK * 0.82, 40)
    b.spots["star"] = [0, STAR, 0]

    b.shine = dict(
        Primary=(0.1, 0.42),
        Secondary=(0.7, 0.35),
        Accent=(0.4, 0.45),
        Detail=(0.9, 0.3),
        Gold=(0.95, 0.27),
        Copper=(0.95, 0.3),
        Hardware=(0.65, 0.42),
        Rock=(0.15, 0.7),
    )
    chips(p, 40, 3, "Hardware", 0.8)
    return b
