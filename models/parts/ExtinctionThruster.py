"""Extinction thruster, "Falling Star". A burning meteorite gripped in one heavy claw of dark iron: it burns as if it were still
falling, and the fire blows out through a closed iron bell behind it. The mech is at +y, the fire goes to -y"""

from kit.remake import *  # noqa: F403

GRADE = "Extinction"
PAINTS = dict(
    Primary="#4d4852",
    Accent="#d9561c",
    Hardware="#201d22",
    Detail="#8d8a90",
    Gold="#d8901f",
    Copper="#b8612e",
    Rock="#5a3f35",
)
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Gold", "Copper"))],
    # The meteorite turns, so it has a mesh of its own, and the black iron shares the steel's.
    "Hardware.HaloA": [("rock", None)],
    "Detail": [("*", ("Detail", "Hardware", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffd2aa"
PLAIN = 9000

# Where the meteorite hangs, and how big it is.
STAR, ROCK = 1.1, 4.45


def fire(point, _facing):
    """The heart under the crust is molten orange with white spots, and the bell is lined with orange fire."""
    if (point - Vector((0, STAR, 0))).length < ROCK * 0.9:
        hot = min(1, max(0, 0.45 + 1.8 * noise.noise(point * 0.8)))
        return (0.4 + 0.6 * hot, 0.07 + 0.93 * hot**2, 0.9 * hot**4)
    if point.y < -4.6:  # the inside of the bell: white deep in the throat, dark red streaks toward the lip
        deep = min(1, max(0, (point.y + 10) / 5))
        streak = min(1, max(0, 0.4 + 1.5 * noise.noise(Vector((point.x * 1.3, point.y * 0.35, point.z * 1.3)))))
        hot = 0.2 + 0.8 * deep * 0.6 + 0.4 * streak * (1 - deep)
        return (min(1, 0.3 + hot), 0.04 + 0.6 * hot**2 * streak, 0.25 * deep**3)
    return (1, 0.55, 0.25)


SHADES = {"Glow": fire}


def radial(a, r, y):
    """A point at an angle around the thrust axis."""
    return across(a)[0] * r + yv(y)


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
        r = ROCK * (1 + 0.08 * noise.noise(v * 1.8) + 0.07 * noise.noise(v * 4.5))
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
            shrink = 0.17 if v in rim else 0.0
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
    b.round = (0, 2)
    p = b.main
    d = random.Random(10)
    claws = [TAU * i / 4 + TAU / 8 for i in range(4)]

    # The mount: an eight-sided iron plate and a short ribbed drum that the four talons are hinged on
    spun(p, "Hardware", yv(10), yv(9.0), [(0, 3.6), (0.2, 4.1), (0.8, 4.1), (1, 3.7)], 8)
    boltring(p, yv(9.0), (1, 0, 0), (0, 0, -1), 3.5, 8, 0.32, TAU / 16)
    spun(p, "Primary", yv(9.05), yv(6.6), [(0, 2.9), (0.1, 3.2), (0.9, 3.2), (1, 2.9)], 8)
    for y in (8.5, 7.2):
        hoop(p, "Hardware", y - 0.24, y + 0.24, 2.9, 3.5, 0.08, 48)
    hoop(p, "Accent", 7.6, 8.1, 3.0, 3.3, 0.07, 8)
    spun(p, "Hardware", yv(6.7), yv(5.6), [(0, 3.0), (0.6, 2.6), (1, 1.6)], 40)

    # The claw: four heavy talons of dark iron, each of three bones with a hooked nail that bites into the meteorite
    for a in claws:
        e, t = across(a)
        at = lambda r, y: e * r + yv(y)
        root, knuckle, joint, tip = at(3.0, 7.4), at(6.0, 5.0), at(6.15, 0.6), at(2.75, -2.4)
        p.horn("Primary", [root, at(4.9, 6.8), knuckle], [0.95, 1.2, 1.1], 8, 0.85, t)
        p.horn("Primary", [knuckle, at(6.55, 2.8), joint], [1.05, 1.25, 1.0], 8, 0.85, t)
        p.horn("Primary", [joint, at(5.9, -1.2), at(5.0, -2.55)], [1.0, 0.92, 0.7], 8, 0.85, t)
        p.horn("Detail", [at(5.2, -2.3), at(4.35, -3.45), at(3.3, -3.35), tip], [0.72, 0.55, 0.36, 0.04], 8, 0.8, t)  # the nail
        # a ridge of overlapping armor down the back of each bone
        for r, y, r2, y2 in ((4.4, 7.55, 6.2, 5.9), (6.6, 4.3, 7.0, 2.4), (7.0, 2.6, 6.75, 1.0), (6.75, -0.1, 5.75, -2.2)):
            p.horn("Hardware", [at(r, y), at((r + r2) / 2 + 0.12, (y + y2) / 2), at(r2, y2)], [0.3, 0.55, 0.14], 4, 0.55, t)
        for c, r in ((knuckle, 1.3), (joint, 1.18)):
            spun(p, "Hardware", c - t * 1.15, c + t * 1.15, [(0, r * 0.7), (0.12, r), (0.88, r), (1, r * 0.7)], 16)
            spun(p, "Copper", c - t * 1.25, c + t * 1.25, [(0, r * 0.45), (0.06, r * 0.55), (0.94, r * 0.55), (1, r * 0.45)], 12)
            for side in (-1, 1):
                spun(p, "Detail", c + t * side * 1.22, c + t * side * 1.42, [(0, 0.36), (1, 0.26)], 6)
        for r, y in ((6.95, 3.6), (6.95, 1.7), (6.3, -1.0)):
            for side in (-0.55, 0.55):
                p.rivet(face(at(r, y) + t * side, t, yv(1), e), 0, 0, 0, 0.2)
        lug(p, root - t * 1.0, root + t * 1.0, 0.9)
        p.piston(at(3.2, 8.3), at(5.3, 5.9), 0.36, 0.42)
        # the heat of the rock shows along the inside of the claw
        hot = b.node(f"edge{int(a * 10)}")
        pipe(hot, "Glow", [at(5.05, 3.6), at(5.3, 1.8), at(5.15, 0.0), at(4.45, -1.8)], 0.2, 6, 4)
    # Chains of forged links tie the talons to each other behind the rock
    for i in range(4):
        u, v = across(claws[i])[0] * 5.6 + yv(5.6), across(claws[(i + 1) % 4])[0] * 5.6 + yv(5.6)
        mid = (u + v) / 2 * 0.93 + yv(0.4)
        way = [u.lerp(mid, k / 4) if k <= 4 else mid.lerp(v, (k - 4) / 4) for k in range(9)]
        for k, (x, y) in enumerate(zip(way, way[1:])):
            side = (x + y).normalized() if k % 2 else yv(1)
            f = frame((x + y) / 2, (y - x).normalized(), side.orthogonal() if abs(side.dot((y - x).normalized())) > 0.9 else side)
            pipe(p, "Detail", [f @ Vector((math.cos(TAU * j / 10) * 0.52, math.sin(TAU * j / 10) * 0.3, 0)) for j in range(11)], 0.13, 6, 1)

    # The throat: a heavy iron ring behind the rock, hung from the nails
    hoop(p, "Hardware", -4.9, -3.9, 2.3, 3.5, 0.2, 48)
    hoop(p, "Accent", -4.6, -4.2, 3.4, 3.7, 0.07, 16)
    boltring(p, yv(-3.9), (1, 0, 0), (0, 0, 1), 3.0, 12, 0.22, 0.13)
    for a in claws:
        e, t = across(a)
        spun(p, "Primary", e * 3.0 + yv(-4.4), e * 4.6 + yv(-3.0), [(0, 0.55), (0.7, 0.45), (1, 0.35)], 8)
        spun(
            p,
            "Hardware",
            e * 4.4 + yv(-3.15) - t * 0.6,
            e * 4.4 + yv(-3.15) + t * 0.6,
            [(0, 0.3), (0.15, 0.45), (0.85, 0.45), (1, 0.3)],
            10,
        )

    # The bell: a closed iron nozzle, thick walled, with riveted bands, cooling ribs and scorched plates
    path = [(-4.8, 2.5), (-6.2, 3.0), (-8.0, 3.85), (-9.9, 4.55)]
    tube(
        p,
        "Primary",
        [(y, r) for y, r in path] + [(-10, 4.45), (-9.95, 4.15)] + [(y, r - 0.4) for y, r in reversed(path)] + [(-4.8, 2.5)],
        48,
    )
    for y, r, w in ((-6.2, 3.0, 0.22), (-8.0, 3.85, 0.22), (-9.7, 4.47, 0.3)):
        hoop(p, "Hardware", y - w, y + w, r - 0.1, r + 0.26, 0.08, 48)
        for i in range(24):
            e, t = across(TAU * i / 24)
            p.rivet(face(e * (r + 0.27) + yv(y), t, yv(1), e), 0, 0, 0, 0.14)
    for i in range(12):
        e, t = across(TAU * i / 12 + TAU / 24)
        p.bent("Detail" if i % 2 else "Hardware", [e * (r + 0.14) + yv(y) for y, r in path], [0.34, 0.42, 0.55, 0.62], 0.24, t, 0.07)
        if i % 3 == 0:
            y, r = -7.1, 3.45
            e, t = across(TAU * i / 12 + TAU / 8)
            p.vent(face(e * (r + 0.05) + yv(y), t, (yv(-1.8) + e * 0.85).normalized() * -1, e), 1.3, 1.0, 3)
    for i in range(16):
        a = TAU * i / 16
        coil(p, "Copper", radial(a - 0.13, 3.05, -5.2), radial(a + 0.13, 3.05, -5.2), 0.42, 3, 0.1, 6, 10)
    liner = b.node("liner")
    fine = [(y + (y1 - y) * k / 4, r + (r1 - r) * k / 4) for (y, r), (y1, r1) in zip(path, path[1:]) for k in range(4)] + [path[-1]]
    tube(liner, "Glow", [(y, r - 0.42) for y, r in fine] + [(y, r - 0.55) for y, r in reversed(fine)], 40)

    # The meteorite, and the white heart that shows in its cracks
    rock = b.node("rock", (0, STAR, 0))
    meteorite(rock)
    heart = b.node("heart", (0, STAR, 0))
    heart.ball("Glow", (0, 0, 0), ROCK * 0.82, 40)
    b.spots["star"] = [0, STAR, 0]

    b.shine = dict(
        Primary=(0.75, 0.42),
        Accent=(0.4, 0.45),
        Detail=(0.9, 0.34),
        Gold=(0.95, 0.27),
        Copper=(0.95, 0.3),
        Hardware=(0.65, 0.42),
        Rock=(0.15, 0.7),
    )
    chips(p, 60, 3, "Primary", 0.8)
    return b
