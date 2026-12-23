"""Extinction hover stabilizer, "Still Point" (Ice Age). A great spinning top that froze in mid-turn over its cup: the air it threw up
stands around it as curled ice hung with needles, and plates of its own armor float in the cold."""

from kit.remake import *  # noqa: F403

GRADE = "Extinction"
PAINTS = dict(Primary="#1d3f86", Secondary="#62bdf0", Hardware="#141826", Detail="#c6d2de", Gold="#e2a646", Ivory="#eaf8ff")
MESHES = {
    "Primary.HaloA": [("top", ("Primary", "Gold", "Hardware", "Detail", "Ivory"))],
    "Glow.HaloA": [("top", ("Glow",))],
    "Secondary.HaloB": [("plates*", None)],
    "Secondary": [("*", ("Secondary", "Ivory"))],
    "Primary": [("*", ("Primary", "Gold", "Hardware", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#86dcff"
PLAIN = 9000


U = Vector((0, 0, 1))


def P2(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def zt(q, ch, prof, n=48, turn=0.0):
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / n + turn) * r, math.sin(TAU * i / n + turn) * r, z) for i in range(n)] for z, r in prof + prof[:1]],
        False,
    )


def needle(q, at, d, r, ch="Ivory"):
    """An icicle: a thin six sided point with a knot at its root."""
    at, d = Vector(at), Vector(d)
    spun(q, ch, at, at + d, [(0, r * 0.7), (0.12, r), (0.3, r * 0.55), (1, 0.01)], 6)


def curl(q, a0):
    """One sheet of frozen air: it leaves the foot, winds up and outwards and ends in a thin tip. Teeth stand back from its edge."""
    n = 22

    def spine(s):
        return P2(a0 + 2.0 * s, 2.3 + 3.25 * math.sin(s * math.pi * 0.62), -4.7 + 7.9 * s**1.15)

    rings, inner = [], []
    for i in range(n + 1):
        s = i / n
        c = spine(s)
        out = Vector((c.x, c.y, 0)).normalized()
        h = 1.5 * math.sin(math.pi * min(0.97, s * 0.85 + 0.12)) * (1 - 0.35 * s) + 0.04
        t = 0.45 * (1 - s) + 0.05
        lean = (out * 0.45 + U).normalized()
        flat = lean.cross(spine(min(1, s + 0.02)) - spine(max(0, s - 0.02))).normalized()
        rings.append([tuple(v) for v in (c - lean * h * 0.55, c + flat * t, c + lean * h, c - flat * t)])
        inner.append(c + lean * h * 0.1)
    q.loft("Secondary", FLAT, rings)
    pipe(q, "Ivory", [Vector(r[2]) for r in rings], lambda s: 0.17 * (1 - s) + 0.04, 6, 1)
    pipe(q, "Primary", [Vector(r[0]) for r in rings[:-2]], lambda s: 0.2 * (1 - s) + 0.05, 6, 1)
    # frost facets and lines of light on the outer face
    for i in range(2, n - 3, 2):
        lo, mid, hi, far = (Vector(v) for v in rings[i])
        nxt = Vector(rings[i + 1][3])
        for a_, c in ((far, nxt),):
            pipe(q, "Glow", [a_.lerp(hi, 0.25), c.lerp(lo, 0.45)], 0.09, 5, 1)
            pipe(q, "Glow", [mid.lerp(Vector(rings[i][1]), 1.0).lerp(hi, 0.25), Vector(rings[i + 1][1]).lerp(lo, 0.45)], 0.09, 5, 1)
        for side in (1, 3):
            v = Vector(rings[i + 1][side])
            out = (v - (Vector(rings[i + 1][0]) + Vector(rings[i + 1][2])) / 2).normalized()
            spun(q, "Ivory", v - out * 0.1, v + out * 0.22, [(0, 0.3 * (1 - i / n) + 0.08), (1, 0.03)], 4)
    for i in range(3, n, 3):
        s = i / n
        top = Vector(rings[i][2])
        back = (spine(s - 0.06) - spine(s)).normalized()
        needle(q, top - U * 0.1, back * (0.8 + 0.5 * math.sin(i)) + U * 0.55, 0.19)
        needle(q, Vector(rings[i][0]) + U * 0.1, -U * (0.7 + 0.5 * math.cos(i * 1.7)) + back * 0.3, 0.15)


def build():
    b = Remake("ExtinctionHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    trim = b.node("trim", ornament=True)
    # the cup: a heavy foot with a gold lip, clamps, and frost that runs over it
    zt(p, "Hardware", [(-6, 0.3), (-6, 3.3), (-5.6, 3.55), (-5.2, 3.2), (-5.2, 0.3)])
    zt(p, "Primary", [(-5.3, 0.3), (-5.3, 2.9), (-4.7, 3.3), (-4.2, 3.25), (-4.05, 2.8), (-4.5, 2.0), (-4.6, 0.3)])
    zt(p, "Gold", [(-4.3, 2.9), (-4.3, 3.35), (-4.1, 3.5), (-3.9, 3.35), (-3.9, 2.9)])
    zt(p, "Glow", [(-4.6, 0.2), (-4.55, 1.9), (-4.35, 1.5), (-4.3, 0.2)])
    for i in range(8):
        a = TAU * i / 8 + 0.2
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        p.bent(
            "Gold", [e * 3.0 - U * 5.75, e * 3.65 - U * 5.0, e * 3.55 - U * 4.0, e * 2.9 - U * 3.6], [0.75, 0.7, 0.55, 0.3], 0.35, t, 0.08
        )
        trim.bolt(face(e * 3.9 - U * 4.85, t, Z, e), 0, 0, 0, 0.22)
        needle(p, e * 3.45 - U * 4.25, -U * (0.9 + 0.5 * math.sin(i * 2)) + e * 0.25, 0.2)
    # ice grown on the cup, in clumps of three
    for i in range(8):
        a = TAU * i / 8 + 0.6
        e, tn = P2(a, 1), P2(a + math.pi / 2, 1)
        for side, tall in ((-0.45, 0.9), (0.0, 1.7), (0.45, 1.2)):
            foot = e * 2.9 + tn * side - U * 4.0
            needle(p, foot, U * tall * (1 + 0.3 * math.sin(i * 1.9)) + e * 0.45 + tn * side * 0.5, 0.3, "Secondary" if side else "Ivory")
    # the sheets of frozen air
    for i in range(4):
        curl(p, TAU * i / 4 + 0.35)
    # the top itself
    t_ = b.node("top", (0, 0, 0))
    zt(t_, "Detail", [(-4.45, 0.02), (-3.7, 0.42), (-3.2, 0.5), (-3.2, 0.02)], 16)
    zt(t_, "Primary", [(-3.35, 0.2), (-2.5, 1.15), (-1.4, 2.35), (-0.55, 3.15), (-0.45, 2.7), (-0.45, 0.2)], 16)
    zt(t_, "Gold", [(-0.75, 2.8), (-0.75, 3.25), (-0.55, 3.55), (-0.3, 3.25), (-0.3, 2.8)])
    # the heart: a band of light behind sixteen bars
    zt(t_, "Glow", [(-0.4, 0.2), (-0.4, 2.85), (0.2, 3.05), (0.8, 2.85), (0.8, 0.2)], 32)
    for i in range(12):
        a = TAU * i / 12
        e, tn = P2(a, 1), P2(a + math.pi / 2, 1)
        t_.bent("Hardware", [e * 3.05 - U * 0.45, e * 3.28 + U * 0.2, e * 3.05 + U * 0.85], [0.3, 0.42, 0.3], 0.25, tn, 0.05)
        t_.bolt(face(e * 3.42 + U * 0.2, tn, Z, e), 0, 0, 0, 0.17)
        # raised ribs down the point and over the shoulder
        t_.bent("Gold", [e * 3.05 - U * 0.75, e * 2.3 - U * 1.5, e * 1.2 - U * 2.55], [0.3, 0.22, 0.12], 0.2, tn, 0.04)
        t_.bent("Detail", [e * 3.0 + U * 1.05, e * 2.35 + U * 1.85, e * 1.3 + U * 2.4], [0.34, 0.26, 0.16], 0.2, tn, 0.04)
    zt(t_, "Gold", [(0.75, 2.6), (0.75, 3.15), (0.95, 3.35), (1.15, 3.1), (1.15, 2.6)])
    zt(t_, "Primary", [(1.05, 0.2), (1.05, 3.0), (1.8, 2.55), (2.4, 1.55), (2.65, 0.9), (2.65, 0.2)], 24)
    for i in range(6):
        a = TAU * i / 6 + 0.3
        e, tn = P2(a, 1), P2(a + math.pi / 2, 1)
        lo, hi = e * 2.82 + U * 1.6, e * 1.95 + U * 2.35
        up = (hi - lo).normalized()
        nn = tn.cross(up).normalized()
        if nn.dot(e) < 0:
            nn = -nn
        t_.slab("Glow", face(lo.lerp(hi, 0.5), tn, up, nn), [(0, -0.55), (0.3, 0), (0, 0.55), (-0.3, 0)], 0.18, 0.03)
    # the stem with its collars and the knob the string was wound on
    spun(t_, "Detail", Vector((0, 0, 2.6)), Vector((0, 0, 5.1)), [(0, 0.8), (0.1, 0.42), (0.9, 0.36), (1, 0.5)], 14)
    for z, r in ((2.75, 1.05), (3.5, 0.68), (3.85, 0.68), (4.2, 0.68)):
        zt(t_, "Gold", [(z - 0.13, 0.3), (z - 0.13, r - 0.1), (z, r), (z + 0.13, r - 0.1), (z + 0.13, 0.3)], 20)
    zt(t_, "Primary", [(5.0, 0.1), (5.05, 0.7), (5.4, 0.9), (5.75, 0.7), (5.85, 0.1)], 12)
    spun(t_, "Glow", Vector((0, 0, 5.75)), Vector((0, 0, 6.0)), [(0, 0.45), (1, 0.15)], 6)
    # its armor, loose in the cold: four curved plates with a gold rim, a frost crest and a lamp
    for i in range(4):
        a = TAU * i / 4 + 1.1
        e, tn = P2(a, 1), P2(a + math.pi / 2, 1)
        q = b.node(f"plates{i}", (0, 0, 0))
        at = e * 5.05 + U * 2.9
        up = (U - e * 0.45).normalized()
        nn = tn.cross(up).normalized()
        if nn.dot(e) < 0:
            nn = -nn
        f = face(at, tn, up, nn)
        out = [(-1.15, -0.6), (0, -1.45), (1.15, -0.6), (0.95, 0.9), (0.35, 0.65), (0, 1.35), (-0.35, 0.65), (-0.95, 0.9)]
        q.slab("Secondary", f, out, 0.3, 0.07)
        q.slab("Ivory", f @ Matrix.Translation((0, 0, 0.14)), [(x * 0.66, y * 0.66) for x, y in out], 0.24, 0.05)
        q.slab("Secondary", f @ Matrix.Translation((0, 0, 0.27)), [(0, -0.75), (0.22, 0), (0, 0.75), (-0.22, 0)], 0.2, 0.05)
        for x in (-0.6, 0.6):
            needle(q, at + tn * x - up * 0.95, -up * 1.1, 0.16)
    b.shine = dict(
        Primary=(0.75, 0.3), Secondary=(0.3, 0.12), Gold=(0.85, 0.3), Detail=(0.85, 0.28), Ivory=(0.2, 0.15), Hardware=(0.6, 0.4)
    )
    chips(p, 24, 10, "Primary", 0.6)
    return b


def cold(point):
    n = flicker(point, 0.8)
    return [(0.02, 0.2, 0.55), (0.1, 0.5, 0.9), (0.45, 0.82, 1.0), (0.92, 0.99, 1.0)], (n + 0.12) * 0.85


SHADES = {"Glow": lit(GLOW, cold)}
