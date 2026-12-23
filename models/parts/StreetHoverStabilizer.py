"""Street hover stabilizer. A chromed flywheel in a cobalt yoke, a vented guard with twin white stripes over it, coil-overs, V-bands and braided lines."""

from kit.tier_street import *  # noqa: F403

GRADE = "Street"
MESHES = meshes()
MESHES.pop("Glow")
X = Vector((1, 0, 0))
CZ = 0.25


def flush(q, at, out, r=0.17):
    at, n = Vector(at), Vector(out).normalized()
    spun(q, "Accent", at - n * 0.08, at + n * 0.1, [(0, r * 1.25), (0.7, r * 1.25), (1, r)], 14)
    spun(q, "Hardware", at + n * 0.05, at + n * 0.13, [(0, r * 0.55), (1, r * 0.5)], 6)


# How many triangles the model has that every mech carries.
PLAIN = 11000


def build():
    b = Remake("StreetHoverStabilizer", (12, 12, 12), STREET, MESHES)
    look3(b)
    p = b.main
    Y_, Z_ = Vector((0, 1, 0)), Vector((0, 0, 1))
    up = lambda ch, z0, z1, prof, n=36: spun(p, ch, (0, 0, z0), (0, 0, z1), prof, n)
    # ---- base: a round bolted foot and its bearing
    up("Hardware", -6.0, -5.4, [(0, 4.9), (0.2, 5.2), (0.8, 5.2), (1, 4.9)])
    up("Primary", -5.4, -4.7, [(0, 4.85), (0.6, 4.85), (1, 4.4)])
    for k in range(10):
        a = TAU * (k + 0.5) / 10
        flush(p, (math.cos(a) * 4.0, math.sin(a) * 4.0, -4.7), Z_, 0.34)
    up("Accent", -4.75, -4.35, [(0, 3.2), (0.7, 3.2), (1, 2.9)])
    up("Detail", -4.4, -3.95, [(0, 2.7), (1, 2.5)])
    for k in range(12):
        a = TAU * k / 12
        up_at = Vector((math.cos(a) * 2.95, math.sin(a) * 2.95, -4.35))
        spun(p, "Detail", up_at - Z_ * 0.1, up_at + Z_ * 0.22, [(0, 0.2), (1, 0.16)], 6)
    # ---- yoke arms
    for s in (1, -1):
        g = face((s * 2.55, 0, 0), Y_, Z_, (s, 0, 0))
        out = [(-3.0, -4.6), (3.0, -4.6), (1.6, CZ - 0.4), (1.3, CZ + 1.4), (-1.3, CZ + 1.4), (-1.6, CZ - 0.4)]
        p.slab("Primary", g, out, 0.85, 0.2)
        for x0 in (-0.7, 0.15):
            p.slab("Secondary", g @ Matrix.Translation((0, 0, 0.85)), box(x0, -4.3, x0 + 0.55, -1.5, 0.1), 0.14, 0.04)
        for x, y in ((-2.0, -4.0), (2.0, -4.0), (-1.1, -2.0), (1.1, -2.0)):
            flush(p, g @ Vector((x, y, 0.87)), (s, 0, 0), 0.25)
        # axle cap in a V-band
        vband(p, (s * 3.7, 0, CZ), (s, 0, 0), 1.3, 0.55)
        spun(p, "Accent", (s * 3.3, 0, CZ), (s * 4.5, 0, CZ), [(0, 1.15), (0.6, 1.1), (1, 0.8)], 24)
        spun(p, "Primary", (s * 4.45, 0, CZ), (s * 4.85, 0, CZ), [(0, 0.75), (1, 0.55)], 20)
        flush(p, (s * 4.85, 0, CZ), (s, 0, 0), 0.34)
        # coil-over bracing and the line from the base to the axle
        coilover(p, (s * 4.3, 3.2, -4.3), (s * 4.0, 0.9, CZ - 0.9), 0.55)
        anline(p, [(s * 3.2, -3.0, -4.4), (s * 4.7, -3.4, -3.0), (s * 4.9, -2.0, -0.8), (s * 4.3, -0.6, CZ - 0.5)], 0.27)
    # ---- the flywheel, axle along x
    spun(p, "Detail", (-3.4, 0, CZ), (3.4, 0, CZ), [(0, 0.55), (1, 0.55)], 16)
    where = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, CZ), (0, 0, 0, 1)))
    for a0 in (0, 1):
        arc(p, "Accent", where, 2.95, 4.0, math.pi * a0, math.pi * (a0 + 1), -1.25, 1.25, 0.3, 18, 1.0)
        arc(p, "Hardware", where, 3.75, 4.12, math.pi * a0, math.pi * (a0 + 1), -0.45, 0.45, 0.1, 18, 1.0)
    for s in (1, -1):
        e, o = Vector((s * 1.25, 0, CZ)), Vector((s, 0, 0))
        for k in range(10):
            a = TAU * k / 10
            flush(p, e + Vector((0, math.cos(a), math.sin(a))) * 3.47, o, 0.24)
        for k in range(5):
            a = TAU * k / 5 + 0.3
            u = Vector((0, math.cos(a), math.sin(a)))
            p.slab("Accent", face((s * 0.45, 0, CZ), X.cross(u), u, o), [(-0.55, 0.9), (0.55, 0.9), (0.32, 3.1), (-0.32, 3.1)], 0.45, 0.1)
        spun(p, "Primary", (s * 0.3, 0, CZ), (s * 1.5, 0, CZ), [(0, 1.35), (0.7, 1.3), (1, 1.0)], 24)
        for k in range(5):
            a = TAU * k / 5 + 0.3 + TAU / 10
            flush(p, Vector((s * 1.45, 0, CZ)) + Vector((0, math.cos(a), math.sin(a))) * 0.82, o, 0.17)
    # ---- the guard over the top and the back: two cobalt rails, a striped spine, chrome bars
    a0, a1 = math.radians(48), math.radians(208)
    for x0 in (-2.2, 1.0):
        arc(p, "Primary", where, 4.55, 5.15, a0, a1, x0, x0 + 1.2, 0.18, 14, 0.85)
    arc(p, "Primary", where, 4.7, 5.2, a0 + 0.12, a1 - 0.12, -1.05, 1.05, 0.14, 14, 0.9)
    for x0 in (-0.75, 0.15):
        arc(p, "Secondary", where, 5.17, 5.34, a0 + 0.12, a1 - 0.12, x0, x0 + 0.6, 0.05, 14)
    for deg in (65, 100, 135, 170, 195):
        t = math.radians(deg)
        n = Vector((0, math.cos(t), math.sin(t)))
        c = Vector((0, 0, CZ)) + n * 5.22
        for x in (-1.6, 1.6):
            flush(p, c - n * 0.05 + X * x, n, 0.25)
    for s in (1, -1):
        for deg in (90, 160):
            t = math.radians(deg)
            a = Vector((s * 2.9, math.cos(t) * 1.2, CZ + math.sin(t) * 1.2))
            c = Vector((s * 1.9, math.cos(t) * 4.8, CZ + math.sin(t) * 4.8))
            pipe(p, "Accent", [a, c], 0.3, 14, 1)
            fitting(p, a, c - a, 0.22, "Red", "Foam")
    # polished twin pipes at the back of the base, heat tinted
    for x in (-1.3, 1.3):
        pipe(p, "Accent", [(x, -1.8, -4.4), (x, -3.6, -3.9), (x, -4.6, -3.2)], 0.55, 16, 4)
        pipetip(p, (x, -4.5, -3.3), (0, -1, 0.7), 1.2, 0.55)
    chips(p, 8, 3, "Primary", 0.35)
    return b
