"""God hover stabilizer, "Divine Balance" (Final Judgment). A balance of gold and black iron that sits low in a turning crown of
rays: a tall needle in the middle, long arms out to two pans, and in each pan a thin branching bolt"""

from kit.remake import *  # noqa: F403

GRADE = "God"
PAINTS = dict(
    Primary="#f1eadb",
    Secondary="#1c36b0",
    Accent="#d98e12",
    Hardware="#1c1830",
    Ivory="#fbf3df",
    Gold="#f7bb2c",
)
MESHES = {
    "Accent.LawA": [("beam*", None)],
    "Glow.LawA": [("bolt*", None)],
    "Accent.HaloA": [("sun*", None)],
    "Primary": [("*", ("Primary", "Ivory", "Secondary"))],
    "Accent": [("*", ("Accent", "Gold", "Hardware"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"
PLAIN = 9000
# The middle of the rocking ring, low in the crown, how far out the pans hang and the height of their rims.
PIVOT = Vector((0, 0, -2.7))
OUT, RIM = 4.4, -0.5


def jag(a, c, n, sway, seed):
    """A crooked line from a to c."""
    rnd = random.Random(seed)
    a, c = Vector(a), Vector(c)
    return [a.lerp(c, i / n) + (Vector((rnd.uniform(-1, 1), rnd.uniform(-0.6, 0.6), 0)) * sway * (0 < i < n)) for i in range(n + 1)]


def P2(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def zt(q, ch, prof, n=64, at=(0, 0, 0)):
    """A lathed ring around an upright axis from (z, r) points."""
    q.loft(
        ch,
        Matrix.Translation(at),
        [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof + prof[:1]],
        False,
    )


def forks(s):
    """The strokes of one bolt over its pan, with the thickness at each point: a trunk and three side branches."""
    foot = Vector((s * OUT, 0, RIM))
    trunk = jag(foot, foot + Vector((s * 0.35, 0, 5.6)), 9, 0.55, 5 + s)
    yield trunk, [0.24 - 0.022 * i for i in range(10)]
    for k, (at, dx, dz) in enumerate(((2, 1.25, 1.3), (4, -1.45, 1.4), (6, 1.0, 1.3))):
        tip = trunk[at] + Vector((s * dx, 0, dz))
        yield jag(trunk[at], tip, 4, 0.34, 20 + k + s), [0.14, 0.12, 0.09, 0.06, 0.02]


def stroke(q, path, wide):
    """One stroke of lightning, thin and sharp at every turn."""
    rings = []
    for i, (c, w) in enumerate(zip(path, wide)):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        u = Vector(Y).cross(d).normalized()
        v = d.cross(u)
        rings.append([tuple(c + (u * math.cos(TAU * k / 6) + v * math.sin(TAU * k / 6)) * w) for k in range(6)])
    q.loft("Glow", Matrix.Translation(-PIVOT), rings)


def build():
    b = Remake("GodHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    trim = b.node("trim", ornament=True)
    # the mount: a low black iron dais with gold mouldings and ivory gems, no drum and no stem
    zt(p, "Hardware", [(-6, 0.4), (-6, 3.3), (-5.6, 3.5), (-4.9, 2.9), (-4.5, 2.0), (-4.5, 0.4)], 48)
    for z, r in ((-5.55, 3.55), (-4.85, 2.98)):
        zt(p, "Gold", [(z - 0.13, r - 0.4), (z - 0.13, r), (z, r + 0.1), (z + 0.13, r), (z + 0.13, r - 0.4)], 48)
    for i in range(12):
        a = TAU * i / 12
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        p.slab("Primary", face(e * 3.3 + Vector((0, 0, -5.2)), t, Z, e), poly(4, 0.34, 0), 0.3, 0.06)
    zt(p, "Primary", [(-4.55, 0.4), (-4.55, 1.9), (-4.15, 1.7), (-3.9, 0.9), (-3.0, 0.75), (-3.0, 0.4)], 32)
    spun(p, "Glow", (0, 0, -4.2), (0, 0, -3.8), ring(0, 0.4, 1.75, 0.1), 32)
    for s in (-1, 1):
        spun(p, "Gold", (0, s * 0.5, PIVOT.z), (0, s * 2.95, PIVOT.z), ring(0, 0.3, 0.55, 0.08), 12)
        p.bent("Gold", [(0, s * 1.2, -4.4), (0, s * 2.6, -3.9), (0, s * 2.75, PIVOT.z)], [0.9, 0.7, 0.8], 0.36, X, 0.08)
    # the crown of rays: a black hoop with gold lips, long curved rays, gold and black iron in turn
    sun = b.node("sun", (0, 0, 0))
    zt(sun, "Hardware", [(-4.75, 3.45), (-4.75, 4.05), (-4.25, 4.2), (-4.1, 3.9), (-4.1, 3.5)])
    for z, r in ((-4.75, 4.05), (-4.12, 3.95)):
        zt(sun, "Gold", [(z - 0.1, r - 0.3), (z - 0.1, r + 0.1), (z + 0.1, r + 0.1), (z + 0.1, r - 0.3)])
    for i in range(16):
        a = TAU * i / 16
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        big = i % 2 == 0
        v = lambda r, z: e * r + Vector((0, 0, z))
        path = [v(3.95, -4.45), v(5.0, -3.9), v(5.55, -2.8), v(5.95, -1.0) if big else v(5.7, -2.1)]
        sun.bent("Gold" if big else "Hardware", path, [1.0, 0.85, 0.55, 0.04], 0.24, t, 0.06)
        if big:
            sun.bent("Hardware", [c + e * 0.14 for c in path[:3]], [0.42, 0.36, 0.2], 0.12, t, 0.03)
            sun.ball("Ivory", v(4.35, -4.05), 0.22, 10)
        else:
            sun.bent("Gold", [c + e * 0.13 for c in path[:3]], [0.2, 0.18, 0.1], 0.1, t, 0.02)
    # the balance: a ring low in the crown, two curved arms to the pans and the needle that shows the verdict
    q = b.node("beam", PIVOT)
    q_loft = q.loft
    q.loft = lambda ch, place, rings, caps=True: q_loft(ch, Matrix.Translation(-PIVOT) @ place, rings, caps)
    z = PIVOT.z
    zt(q, "Gold", [(z - 0.25, 1.9), (z - 0.25, 2.25), (z, 2.4), (z + 0.25, 2.25), (z + 0.25, 1.9)])
    zt(q, "Hardware", [(z - 0.4, 1.7), (z - 0.4, 2.0), (z + 0.4, 2.0), (z + 0.4, 1.7)])
    for i in range(12):
        q.ball("Ivory", P2(TAU * i / 12, 2.4, z), 0.16, 8)

    # the needle: a black blade with a gold spine, a ring of gold around its light and a point on top
    def blade(ch, pts, deep):
        q.loft(ch, FLAT, [[(w, 0, h), (0, deep, h), (-w, 0, h), (0, -deep, h)] for h, w in pts])

    blade("Hardware", [(z - 0.2, 0.5), (z + 1.4, 0.75), (z + 2.2, 0.35), (1.6, 0.3), (2.6, 0.45), (4.4, 0.03)], 0.34)
    blade("Gold", [(z, 0.14), (1.2, 0.12), (3.9, 0.03)], 0.44)
    f = face(Vector((0, 0, 1.1)), X, Z, (0, 1, 0))
    for turn in range(16):
        a, c = TAU * turn / 16, TAU * (turn + 1) / 16
        pts = [Vector((math.cos(k) * 1.25, 0, 1.1 + math.sin(k) * 1.25)) for k in (a, (a + c) / 2, c)]
        q.bent("Gold", pts, [0.3, 0.3, 0.3], 0.3, Y, 0.05)
    for y in (-0.5, 0.5):
        spun(q, "Ivory", (0, y * 0.5, 1.1), (0, y * 1.2, 1.1), [(0, 0.6), (0.6, 0.45), (1, 0.05)], 8)
    for s in (-1, 1):
        v = lambda x, y, h: Vector((s * x, y, h))
        arm = [v(1.9, 0, z), v(3.1, 0, z - 0.5), v(4.1, 0, z - 0.1), v(OUT, 0, RIM - 0.9)]
        q.bent("Gold", arm, [0.75, 0.6, 0.55, 0.5], 0.42, Y, 0.1)
        q.bent("Hardware", [c + Vector((0, 0.3, 0)) for c in arm], [0.3, 0.24, 0.22, 0.2], 0.2, Y, 0.04)
        q.horn("Gold", [v(1.95, 0, z + 0.2), v(2.9, 0, z + 1.0), v(2.5, 0, z + 1.8)], [0.24, 0.16, 0.03], 6)
        at = (s * OUT, 0, 0)
        zt(
            q,
            "Hardware",
            [(RIM - 1.0, 0.2), (RIM - 0.8, 0.9), (RIM - 0.35, 1.38), (RIM, 1.5), (RIM - 0.2, 1.25), (RIM - 0.6, 0.2)],
            36,
            at=at,
        )
        zt(q, "Gold", [(RIM - 0.1, 1.38), (RIM - 0.1, 1.55), (RIM + 0.12, 1.6), (RIM + 0.22, 1.42)], 36, at=at)
        zt(q, "Gold", [(RIM - 0.52, 1.12), (RIM - 0.52, 1.32), (RIM - 0.36, 1.44), (RIM - 0.3, 1.25)], 36, at=at)
        zt(q, "Secondary", [(RIM - 0.45, 0.05), (RIM - 0.35, 0.8), (RIM - 0.12, 1.22), (RIM - 0.3, 0.05)], 36, at=at)
        for j in range(6):
            a = TAU * j / 6
            q.bent(
                "Gold",
                [v(OUT, 0, 0) + P2(a, 0.45, RIM - 0.93), v(OUT, 0, 0) + P2(a, 1.4, RIM - 0.22)],
                [0.16, 0.24],
                0.12,
                P2(a + math.pi / 2, 1),
                0.03,
            )
        spun(q, "Gold", v(OUT, 0, RIM - 1.7), v(OUT, 0, RIM - 0.9), [(0, 0.04), (0.4, 0.3), (0.6, 0.16), (1, 0.36)], 10)
        bolt = b.node(f"bolt{(s + 1) // 2}", PIVOT)
        for path, wide in forks(s):
            stroke(bolt, path, wide)
    b.shine = dict(Primary=(0.1, 0.32), Secondary=(0.6, 0.28), Accent=(0.8, 0.36), Gold=(0.8, 0.34), Ivory=(0.2, 0.3))
    b.spots["pivot"] = list(PIVOT)
    b.spots["pans"] = [[s * OUT, 0, RIM] for s in (-1, 1)]
    b.spots["strokes"] = [[[list(c) for c in path] for path, _ in forks(s)] for s in (-1, 1)]
    return b


def near(point):
    """How far a point is from the middle of the nearest stroke."""
    best = 9.0
    for s in (-1, 1):
        for path, _ in forks(s):
            for a, c in zip(path, path[1:]):
                d = c - a
                t = min(1, max(0, (point - a).dot(d) / d.dot(d)))
                best = min(best, (point - a - d * t).length)
    return best


def judged(point):
    """The bolts: white in the middle, blue violet towards the edges."""
    return [(1.00, 1.00, 1.00), (0.66, 0.55, 1.00), (0.36, 0.16, 0.95)], (near(point) - 0.05) / 0.14


SHADES = {"Glow.LawA": lit(GLOW, judged), "Glow": lambda point, _facing: (1.0, 0.72, 0.2)}
