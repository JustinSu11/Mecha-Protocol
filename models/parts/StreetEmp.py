"""StreetEmp: three rings wound with polished wire under striped cobalt covers, four damper brackets and a louvred flat cap."""

from kit.remake import *  # noqa: F403
from kit.tier_street import *  # noqa: F403
from parts.RiotEmp import block, low, turns

GRADE = "Street"
PAINTS = dict(STREET)
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Foam"))],
}
# How many triangles the model has in the game. Close up it's the same one.
PLAIN = 10500
# height, outer radius, loops between two covers and the width of their bar along the ring
COILS = ((-3.5, 6.55, 7, 0.42), (0.0, 5.55, 7, 0.36), (3.4, 4.55, 7, 0.27))
TUBE = 1.0


def band(p, c, d, r, w=0.5):
    """A V-band clamp: a collar and its bolt block."""
    c, d = Vector(c), Vector(d).normalized()
    spun(p, "Accent", c - d * w / 2, c + d * w / 2, [(0, r), (0.3, r + 0.16), (0.7, r + 0.16), (1, r)], 9)
    u = d.orthogonal().normalized()
    spun(p, "Hardware", c + u * r, c + u * (r + 0.4), [(0, 0.24), (1, 0.2)], 6)


def plate(p, ch, z, r0, r1, a0, a1, z0, z1, c):
    """A curved cover in three straight steps, with its two outer edges cut."""
    profile = ((r0, z0), (r1 - c, z0), (r1, z0 + c), (r1, z1 - c), (r1 - c, z1), (r0, z1))
    steps = [a0 + (a1 - a0) * k / 3 for k in range(4)]
    p.loft(ch, Matrix.Translation((0, 0, z)), [[(math.cos(a) * r, math.sin(a) * r, h) for r, h in profile] for a in steps])


def hole(p, o, d):
    """A round drilled hole with a bright rim of 12 sides and a dark floor."""
    u = d.orthogonal().normalized()
    w = d.cross(u)
    ring = [u * math.cos(TAU * i / 12) + w * math.sin(TAU * i / 12) for i in range(12)]
    bm = p.mesh["Accent"]
    loops = [[bm.verts.new(o + e * r + d * h) for e in ring] for h, r in ((-0.1, 0.47), (0.12, 0.42), (0.12, 0.31), (0.0, 0.29))]
    for low_, high in zip(loops, loops[1:]):
        for i in range(12):
            bm.faces.new((low_[i], low_[(i + 1) % 12], high[(i + 1) % 12], high[i]))
    floor = p.mesh["Hardware"]
    # a shallow cone, or a flat floor shines like a mirror when seen head-on
    mid, edge = floor.verts.new(o - d * 0.02), [floor.verts.new(o + e * 0.3 + d * 0.09) for e in ring]
    for i in range(12):
        floor.faces.new((mid, edge[i], edge[(i + 1) % 12]))


def build():
    b = Remake("StreetEmp", (14, 14, 14), PAINTS, MESHES)
    # Everything is built low and clean and kept exactly as it is, so that nothing gets torn by taking triangles away.
    p = b.node("keep", soft=0)
    low(p)
    look3(b)

    def on(deg, r, z):
        a = math.radians(deg)
        return V(math.cos(a) * r, math.sin(a) * r, z)

    def up(ch, z0, z1, prof, sides=24, x=0.0, y=0.0):
        spun(p, ch, (x, y, z0), (x, y, z1), prof, sides)

    # foot: octagon sole, drilled deck, cobalt drum
    p.slab("Hardware", frame((0, 0, -7.0), X, Y), box(-5.8, -5.8, 5.8, 5.8, 2.4), 0.55, 0.14)
    p.slab("Detail", frame((0, 0, -6.5), X, Y), box(-5.0, -5.0, 5.0, 5.0, 2.1), 0.3, 0.08)
    up("Primary", -6.2, -5.0, [(0, 3.5), (0.25, 3.8), (0.75, 3.8), (1, 3.3)], 16)
    for a in range(0, 360, 90):
        p.bolt(frame(on(a + 22.5, 4.7, -6.2), X, Y), 0, 0, 0.0, 0.34)
    # the core
    up("Hardware", -5.2, 5.6, [(0, 1.9), (1, 1.7)], 16)
    for z in (-1.75, 1.7):
        band(p, (0, 0, z), Z, 1.95, 0.6)
    for z, R, loops, wide in COILS:
        mid = R - TUBE
        # a round dark ring, and the winding on it from cover to cover
        block(p, "Hardware", mid - 0.61, mid + 0.61, 0, TAU, z - 0.61, z + 0.61, 20)
        span = 1.6 / mid
        for q in range(4):
            a = math.radians(90 * q)
            free = math.pi / 4 - span
            turns(p, "Copper", z, R - 2.0, R, 1.0, 0.4, a - free, a + free, loops, wide, inner=False)
        # covers over the winding, twin stripe, at the four brackets
        for a in (45, 135, 225, 315):
            span = math.degrees(1.6 / mid)
            striped = z != 0.0
            bands = [("Primary", R - 0.45, R + 0.08, -1.12, 1.12, 0.12)]
            if striped:
                bands += [("Secondary", R + 0.02, R + 0.18, 0.2, 0.5, 0.04), ("Secondary", R + 0.02, R + 0.18, -0.5, -0.2, 0.04)]
            for ch, r0, r1, z0, z1, c in bands:
                plate(p, ch, z, r0, r1, math.radians(a - span), math.radians(a + span), z0, z1, c)
            if not striped:
                for k in (-0.5, 0.0, 0.5):
                    d = on(a + k * span, 1, 0)
                    o = on(a + k * span, R + 0.07, z)
                    hole(p, o, d)
            for s in (-1, 1):
                d = on(a + s * span * 0.7, 1, 0)
                c = on(a + s * span * 0.7, R + 0.02, z + s * 0.84)
                p.bolt(frame(c, (-d.y, d.x, 0), Z), 0, 0, 0.05, 0.24)
        # spokes to the core
        for a in (0, 90, 180, 270):
            pipe(p, "Detail", [on(a, 1.7, z), on(a, mid - 0.6, z)], 0.34, 6, 1)
            spun(p, "Hardware", on(a, mid - 1.45, z), on(a, mid - 0.95, z), [(0, 0.55), (1, 0.7)], 8)
    # four brackets: a chrome rod leaning in with the stack, white insulators, a cobalt shoe per coil
    for a in (45, 135, 225, 315):
        pipe(p, "Accent", [on(a, 4.6, -6.3), on(a, 4.55, -4.7), on(a, 3.55, -1.6), on(a, 2.55, 1.8), on(a, 2.2, 5.6)], 0.33, 6, 1)
        # a stack of three round discs on a neck, in each gap between two rings
        for z, rod in ((-1.75, 3.55), (1.7, 2.55), (4.85, 2.25)):
            c = on(a, rod, z)
            spun(p, "Ivory", c - V(0, 0, 0.45), c + V(0, 0, 0.45), [(0, 0.4), (1, 0.4)], 5)
            for h in (-0.48, -0.11, 0.26):
                spun(p, "Ivory", c + V(0, 0, h), c + V(0, 0, h + 0.22), [(0, 0.72), (1, 0.72)], 12)
        for z, R, _, _ in COILS:
            rod = 4.55 if z < -2 else (3.05 if z < 2 else 2.35)
            pipe(p, "Hardware", [on(a, rod, z), on(a, R - 0.3, z)], 0.42, 6, 1)
        spun(p, "Red", on(a, 4.55, -5.2), on(a, 4.5, -4.75), [(0, 0.55), (1, 0.55)], 12)
    # cap: blunt, flat, louvred and striped
    up("Hardware", 4.9, 5.6, [(0, 2.2), (1, 2.9)], 16)
    up("Primary", 5.5, 6.75, [(0, 3.05), (0.2, 3.3), (0.7, 3.3), (1, 2.85)], 18)
    up("Accent", 5.55, 5.95, [(0, 3.3), (0.3, 3.5), (0.7, 3.5), (1, 3.3)], 18)
    for y in (-0.75, 0.75):
        p.slab("Secondary", frame((0, 0, 6.72), X, Y), box(-2.55, y - 0.42, 2.55, y + 0.42, 0.25), 0.14, 0.04)
    up("Accent", 6.7, 7.0, [(0, 0.55), (0.6, 0.55), (1, 0.4)], 10)
    for a in range(0, 360, 45):
        p.bolt(frame(on(a + 22.5, 2.4, 6.75), X, Y), 0, 0, 0.0, 0.24)
    for a in (0, 90, 180, 270):
        d = on(a, 1, 0)
        for dz in (0.0, 0.35):
            p.slab("Hardware", face(on(a, 3.24, 5.98 + dz), (-d.y, d.x, 0), Z, d), box(-0.9, -0.11, 0.9, 0.11, 0.08), 0.1, 0.02)
    # cables from the foot to each coil, with red and violet fittings. They climb inside the lower rings and end under their own.
    for a, n in zip((-90, 0, 180), range(3)):
        z, R, _, _ = COILS[n]
        mid = R - TUBE
        way = [on(a - 20, 3.6, -5.6)]
        if n == 0:
            way += [on(a - 22, 5.2, -5.5)]
        elif n == 1:
            way += [on(a - 20, 4.0, -4.0), on(a - 16, 3.9, -2.2)]
        else:
            way += [on(a - 20, 3.8, -3.4), on(a - 16, 2.9, -0.6), on(a - 12, 2.9, 1.4)]
        way += [on(a - 10, mid, z - 1.25)]
        run = pipe(p, "Detail", way, 0.27, 5, 2)
        for i, j, ch in ((0, 1, "Red"), (-1, -2, "Foam")):
            d = (run[j] - run[i]).normalized()
            spun(p, ch, run[i] - d * 0.1, run[i] + d * 0.75, [(0, 0.48), (1, 0.44)], 6)
        p.slab("Hardware", frame(on(a - 10, mid, z - 1.3), on(a - 10, 1, 0), on(a + 80, 1, 0)), box(-0.55, -0.5, 0.55, 0.5, 0.2), 0.4, 0.08)
    # polished side pipe round the back of the foot
    pipe(p, "Accent", [on(a, 5.0, -5.6) for a in range(30, 151, 15)], 0.55, 8, 1)
    for a, s in ((30, -1), (150, 1)):
        t = on(a + s * 90, 1, 0)
        e = on(a, 5.0, -5.6) - t * 0.1
        for k0, k1, ch, r in ((0, 1.25, "Accent", 0.6), (1.25, 1.55, "Copper", 0.6), (1.55, 1.8, "Foam", 0.6), (1.8, 2.2, "Accent", 0.68)):
            spun(p, ch, e + t * k0, e + t * k1, [(0, r), (1, r)], 12)
        spun(p, "Hardware", e + t * 2.15, e + t * 2.24, [(0, 0.45), (1, 0.45)], 10)
    for a in (65, 115):
        band(p, on(a, 5.0, -5.6), on(a + 90, 1, 0), 0.57, 0.34)
    return b
