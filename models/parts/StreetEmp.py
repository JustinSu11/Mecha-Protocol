"""StreetEmp: three rings wound with polished wire under striped cobalt covers, four damper brackets and a louvred flat cap."""

from kit.remake import *  # noqa: F403
from kit.tier_street import *  # noqa: F403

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
PLAIN = 9500
# height, outer radius and wire turns of each coil
COILS = ((-3.5, 6.55, 28), (0.0, 5.55, 24), (3.4, 4.55, 20))
TUBE = 1.0


def build():
    b = Remake("StreetEmp", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    look3(b)

    def on(deg, r, z):
        a = math.radians(deg)
        return V(math.cos(a) * r, math.sin(a) * r, z)

    def up(ch, z0, z1, prof, sides=24, x=0.0, y=0.0):
        spun(p, ch, (x, y, z0), (x, y, z1), prof, sides)

    # foot: octagon sole, drilled deck, cobalt drum
    p.slab("Hardware", frame((0, 0, -7.0), X, Y), box(-5.8, -5.8, 5.8, 5.8, 2.4), 0.55, 0.14)
    p.slab("Detail", frame((0, 0, -6.5), X, Y), box(-5.0, -5.0, 5.0, 5.0, 2.1), 0.3, 0.08)
    up("Primary", -6.2, -5.0, [(0, 3.5), (0.25, 3.8), (0.75, 3.8), (1, 3.3)], 24)
    for a in range(0, 360, 45):
        flush(p, on(a + 22.5, 4.7, -6.2), Z, 0.34)
    # the core
    up("Hardware", -5.2, 5.6, [(0, 1.9), (1, 1.7)], 16)
    for z in (-1.75, 1.7):
        vband(p, (0, 0, z), Z, 1.95, 0.6)
    for z, R, turns in COILS:
        mid = R - TUBE
        # ring former
        pipe(p, "Hardware", [on(a, mid, z) for a in range(0, 361, 15)], 0.58, 8, 1)
        # the winding: one wire many times round the former
        per = 8
        n = turns * per
        wire = []
        for i in range(n + 1):
            t = TAU * i / n
            u = TAU * i / per
            r = mid + math.cos(u) * 0.8
            wire.append((math.cos(t) * r, math.sin(t) * r, z + math.sin(u) * 0.8))
        pipe(p, "Copper", wire, 0.23, 5, 1)
        # covers over the winding, twin stripe, at the four brackets
        for a in (45, 135, 225, 315):
            span = math.degrees(1.6 / mid)
            striped = z != 0.0
            bands = [("Primary", R - 0.45, R + 0.08, -1.12, 1.12, 0.12)]
            if striped:
                bands += [("Secondary", R + 0.02, R + 0.18, 0.2, 0.5, 0.04), ("Secondary", R + 0.02, R + 0.18, -0.5, -0.2, 0.04)]
            for ch, r0, r1, z0, z1, c in bands:
                arc(p, ch, frame((0, 0, z), X, Y), r0, r1, math.radians(a - span), math.radians(a + span), z0, z1, c, 5)
            if not striped:
                for k in (-0.5, 0.0, 0.5):
                    d = on(a + k * span, 1, 0)
                    o = on(a + k * span, R + 0.07, z)
                    spun(p, "Accent", o - d * 0.1, o + d * 0.12, [(0, 0.47), (1, 0.42), (1, 0.31), (0, 0.27)], 14)
                    spun(p, "Hardware", o - d * 0.05, o + d * 0.04, [(0, 0.33), (1, 0.33)], 14)
            for s in (-1, 1):
                d = on(a + s * span * 0.7, 1, 0)
                flush(p, on(a + s * span * 0.7, R + 0.06, z + 0.84), d, 0.17)
                flush(p, on(a + s * span * 0.7, R + 0.06, z - 0.84), d, 0.17)
        # spokes to the core
        for a in (0, 90, 180, 270):
            pipe(p, "Detail", [on(a, 1.7, z), on(a, mid - 0.6, z)], 0.34, 8, 1)
            spun(p, "Hardware", on(a, mid - 1.15, z), on(a, mid - 0.55, z), [(0, 0.55), (1, 0.7)], 8)
    # four brackets: a chrome rod leaning in with the stack, white insulators, a cobalt shoe per coil
    for a in (45, 135, 225, 315):
        pipe(p, "Accent", [on(a, 4.6, -6.3), on(a, 4.55, -4.7), on(a, 3.55, -1.6), on(a, 2.55, 1.8), on(a, 2.2, 5.6)], 0.33, 10, 1)
        for z, R, _ in COILS:
            rod = 4.55 if z < -2 else (3.05 if z < 2 else 2.35)
            for dz in (-1.42, 1.42):
                if -5 < z + dz < 5:
                    c = on(a, rod + (-0.3 if dz > 0 else 0.3), z + dz)
                    spun(p, "Ivory", c - V(0, 0, 0.3), c + V(0, 0, 0.3), [(0, 0.45), (0.25, 0.72), (0.5, 0.5), (0.75, 0.72), (1, 0.45)], 10)
            pipe(p, "Hardware", [on(a, rod, z), on(a, R - 0.3, z)], 0.42, 8, 1)
        spun(p, "Red", on(a, 4.55, -5.2), on(a, 4.5, -4.75), [(0, 0.55), (1, 0.55)], 12)
    # cap: blunt, flat, louvred and striped
    up("Hardware", 4.9, 5.6, [(0, 2.2), (1, 2.9)], 24)
    up("Primary", 5.5, 6.75, [(0, 3.05), (0.2, 3.3), (0.7, 3.3), (1, 2.85)], 28)
    up("Accent", 5.55, 5.95, [(0, 3.3), (0.3, 3.5), (0.7, 3.5), (1, 3.3)], 28)
    for y in (-0.75, 0.75):
        p.slab("Secondary", frame((0, 0, 6.72), X, Y), box(-2.55, y - 0.42, 2.55, y + 0.42, 0.25), 0.14, 0.04)
    up("Accent", 6.7, 7.0, [(0, 0.55), (0.6, 0.55), (1, 0.4)], 16)
    for a in range(0, 360, 45):
        flush(p, on(a + 22.5, 2.4, 6.75), Z, 0.24)
    for a in (0, 90, 180, 270):
        d = on(a, 1, 0)
        for dz in (0.0, 0.35):
            p.slab("Hardware", face(on(a, 3.24, 5.98 + dz), (-d.y, d.x, 0), Z, d), box(-0.9, -0.11, 0.9, 0.11, 0.08), 0.1, 0.02)
    # cables from the foot to each coil, with red and violet fittings
    for a, (z, R, _) in zip((-90, 0, 180), COILS):
        mid = R - TUBE
        anline(p, [on(a - 20, 3.6, -5.6), on(a - 24, mid + 0.9, -5.0 if z < -2 else z - 2.4), on(a - 14, mid + 0.55, z - 1.0), on(a - 8, mid + 0.2, z - 0.7)], 0.27)
    # polished side pipe round the back of the foot
    pipe(p, "Accent", [on(a, 5.0, -5.6) for a in range(30, 151, 15)], 0.55, 12, 1)
    for a, s in ((30, -1), (150, 1)):
        t = on(a + s * 90, 1, 0)
        pipetip(p, on(a, 5.0, -5.6) - t * 0.1, t, 2.2, 0.6)
    for a in (65, 115):
        vband(p, on(a, 5.0, -5.6), on(a + 90, 1, 0), 0.57)
    return b
