"""Street wheel. A deep-dished cobalt five-spoke on a white-striped tyre, drilled brake disc, chrome lip and hub. A polished fork
with coil-overs, V-bands and braided lines carries it under a striped, louvred fender. y is forward, z is up."""

from kit.tier_street import *  # noqa: F403

GRADE = "Street"
MESHES = {
    "Detail.Fork": [("main", None)],
    "Primary": [("wheel", ("Primary",))],
    "Secondary": [("wheel", ("Secondary", "Ivory"))],
    "Accent": [("wheel", ("Accent", "Copper", "Red", "Foam", "Gold"))],
    "Hardware": [("wheel", ("Hardware", "Rock", "Void"))],
    "Detail": [("wheel", ("Detail",))],
}
PLAIN = 11000
X = Vector((1, 0, 0))
# Turns the y axis of a lathe into x, and the z axis of an arc into x.
TO_X = Matrix.Rotation(-math.pi / 2, 4, "Z")
AROUND = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def flush(q, at, out, r=0.17):
    at, n = Vector(at), Vector(out).normalized()
    spun(q, "Accent", at - n * 0.08, at + n * 0.1, [(0, r * 1.25), (0.7, r * 1.25), (1, r)], 14)
    spun(q, "Hardware", at + n * 0.05, at + n * 0.13, [(0, r * 0.55), (1, r * 0.5)], 6)


def ringx(q, ch, x0, x1, r0, r1, c=0.14, sides=40):
    hoop(q, ch, x0, x1, r0, r1, c, sides, TO_X)


def round_yz(a, r, x=0.0):
    return Vector((x, math.cos(a) * r, math.sin(a) * r))


def wheel(q):
    # tyre: a hollow casing with two offset rows of tread blocks and a centre rib
    tube(q, "Hardware", [(-2.7, 7.6), (-3.4, 8.2), (-3.45, 9.6), (-2.8, 10.5), (2.8, 10.5), (3.45, 9.6), (3.4, 8.2), (2.7, 7.6)], 48, TO_X)
    n = 20
    for k in range(n):
        a = TAU * k / n
        step = TAU / n
        arc(q, "Hardware", AROUND, 10.3, 11.2, a, a + step * 0.66, -3.5, -0.55, 0.22, 3, 1.0)
        arc(q, "Hardware", AROUND, 10.3, 11.2, a + step / 2, a + step * 1.16, 0.55, 3.5, 0.22, 3, 1.0)
    ringx(q, "Detail", -0.3, 0.3, 10.3, 10.9, 0.1, 48)
    # barrel of the rim
    tube(q, "Primary", [(-3.1, 7.75), (-3.1, 7.0), (-1.2, 6.5), (1.2, 6.5), (3.1, 7.0), (3.1, 7.75)], 40, TO_X)
    for s in (1, -1):
        o = X * s
        # twin white stripe on the side wall, chrome lip with its bolts
        for r0, r1 in ((8.75, 9.05), (9.3, 9.6)):
            ringx(q, "Secondary", s * 3.3, s * 3.58, r0, r1, 0.06, 48)
        ringx(q, "Accent", s * 2.85, s * 3.7, 6.95, 7.95, 0.22, 48)
        for k in range(10):
            flush(q, round_yz(TAU * k / 10, 7.45, s * 3.66), o, 0.28)
        # drilled brake disc behind the spokes, with its red caliper
        ringx(q, "Detail", s * 0.5, s * 1.05, 2.2, 6.0, 0.1, 40)
        for k in range(10):
            a = TAU * k / 10
            for r, da in ((3.6, 0), (4.95, 0.31)):
                at = round_yz(a + da, r, s * 1.02)
                spun(q, "Hardware", at, at + o * 0.1, [(0, 0.34), (1, 0.34)], 8)
        arc(q, "Red", AROUND, 4.6, 6.45, math.radians(195), math.radians(245), min(s * 0.6, s * 2.0), max(s * 0.6, s * 2.0), 0.25, 8, 0.8)
        # five dished spokes, each with a chrome rib and a lightening hole
        for k in range(5):
            a = TAU * k / 5 + math.pi / 2
            u = round_yz(a, 1)
            v = X.cross(u)
            rings = []
            for r, x, w, t in ((1.7, 2.9, 1.0, 0.9), (4.0, 1.9, 0.75, 0.75), (6.0, 2.4, 1.0, 0.8), (7.2, 3.1, 1.5, 0.8)):
                c = u * r + X * s * x
                rings.append(
                    [
                        tuple(c + v * a_ + o * b_)
                        for a_, b_ in ((-w, -t / 2), (w, -t / 2), (w, t / 4), (w * 0.6, t / 2), (-w * 0.6, t / 2), (-w, t / 4))
                    ]
                )
            q.loft("Primary", FLAT, rings)
            pipe(q, "Accent", [u * 2.2 + X * s * 3.2, u * 4.0 + X * s * 2.35, u * 6.3 + X * s * 3.0], 0.24, 8, 4)
            flush(q, u * 6.5 + X * s * 3.45, o, 0.34)
        # hub: chrome drum, bolt ring, white collar, pointed cap
        spun(q, "Accent", X * s * 1.0, X * s * 3.45, [(0, 2.5), (0.8, 2.5), (1, 2.2)], 32)
        spun(q, "Primary", X * s * 3.4, X * s * 3.8, [(0, 1.75), (1, 1.6)], 28)
        for k in range(8):
            flush(q, round_yz(TAU * k / 8 + 0.2, 1.95, s * 3.47), o, 0.24)
        spun(q, "Ivory", X * s * 3.75, X * s * 3.98, [(0, 1.15), (1, 1.1)], 24)
        spun(q, "Accent", X * s * 3.9, X * s * 4.3, [(0, 0.8), (0.5, 0.75), (1, 0.3)], 16)
    spun(q, "Hardware", X * -2.4, X * 2.4, [(0, 1.8), (1, 1.8)], 24)


def fork(p):
    # mount plate
    p.slab("Hardware", frame((0, 0, 11.62), X, Y), box(-4.8, -4.4, 4.8, 4.4, 1.2), 0.38, 0.12)
    p.slab("Primary", frame((0, 0, 11.45), X, Y), box(-4.3, -3.9, 4.3, 3.9, 1.0), 0.22, 0.06)
    for x in (-3.9, 3.9):
        for y in (-3.0, 0, 3.0):
            flush(p, (x, y, 12.0), (0, 0, 1), 0.34)
    # fender over the top quarter: cobalt shell, twin stripe, chrome edges
    a0, a1 = math.radians(42), math.radians(138)
    arc(p, "Primary", AROUND, 11.3, 11.72, a0, a1, -3.9, 3.9, 0.16, 20, 0.92)
    for x0 in (-1.15, 0.3):
        arc(p, "Secondary", AROUND, 11.68, 11.9, a0 + 0.05, a1 - 0.05, x0, x0 + 0.85, 0.05, 20)
    for x0 in (-4.15, 3.55):
        arc(p, "Accent", AROUND, 11.22, 11.82, a0, a1, x0, x0 + 0.6, 0.15, 20, 0.9)
    for deg in (48, 60, 120, 132):
        a = math.radians(deg)
        for x in (-2.4, 2.4):
            flush(p, round_yz(a, 11.72, x), round_yz(a, 1), 0.3)
    for s in (1, -1):
        o = X * s
        # the arm
        g = face((s * 3.85, 0, 0), Y, Z, (s, 0, 0))
        p.slab("Primary", g, [(-1.7, -1.4), (1.7, -1.4), (2.2, 3.0), (4.3, 11.3), (-4.3, 11.3), (-2.2, 3.0)], 0.55, 0.16)
        p.slab("Hardware", g @ Matrix.Translation((0, 0, 0.5)), [(-0.9, 2.2), (0.9, 2.2), (2.6, 9.9), (-2.6, 9.9)], 0.14, 0.05)
        for y in (8.9, 7.6, 6.3):
            p.slab(
                "Detail",
                g @ Matrix.Translation((0, y, 0.6)),
                box(-1.7 + (8.9 - y) * 0.2, -0.3, 1.7 - (8.9 - y) * 0.2, 0.3, 0.2),
                0.22,
                0.06,
            )
        for x0 in (-0.6, 0.1):
            p.slab("Secondary", g @ Matrix.Translation((0, 0, 0.62)), box(x0, 2.4, x0 + 0.5, 5.3, 0.1), 0.14, 0.04)
        for x, y in ((-3.5, 10.7), (-1.2, 10.7), (1.2, 10.7), (3.5, 10.7), (-1.5, 2.8), (1.5, 2.8)):
            flush(p, g @ Vector((x, y, 0.57)), o, 0.28)
        # coil-overs on both edges of the arm
        for e in (1, -1):
            coilover(p, (s * 4.52, e * 3.9, 10.4), (s * 4.52, e * 1.5, 1.3), 0.4)
        # axle end in a V-band
        spun(p, "Hardware", X * s * 3.9, X * s * 4.55, [(0, 1.7), (1, 1.6)], 24)
        vband(p, X * s * 4.45, o, 1.15, 0.36)
        spun(p, "Accent", X * s * 4.4, X * s * 4.92, [(0, 0.9), (0.6, 0.85), (1, 0.45)], 20)
        flush(p, X * s * 4.9, o, 0.3)
        anline(p, [(s * 4.4, -3.2, 10.8), (s * 4.7, -0.4, 8.4), (s * 4.7, 0.5, 4.6), (s * 4.6, -0.5, 1.7)], 0.23)


def build():
    b = Remake("StreetWheel", (10, 24, 24), STREET, MESHES)
    b.round = (1, 2)
    look3(b)
    fork(b.main)
    wheel(b.node("wheel"))
    return b
