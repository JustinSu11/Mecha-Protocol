"""RepairBeam of grade 3, Street: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_street import *  # noqa: F403

GRADE = "Street"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0.3, 9.7, 0.6)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    # Street repair beam: a garage welding rig. A tapering chrome nozzle held by three curved cobalt fingers, a big hose reel behind, a striped gas tank below, a gauge
    _c = coil
    globals()["coil"] = lambda q, ch, a, b, R, turns, r, *k: _c(q, ch, a, b, R, turns, r, 5, 8)  # lighter springs
    b = Remake("StreetRepairBeam", (8, 20, 8), STREET, MESHES)
    p = b.main
    NX, NZ = 0.3, 0.6

    def lathe(ch, prof, x, z, n=24):
        p.loft(ch, F, [[(x + math.cos(TAU * i / n) * r, y, z + math.sin(TAU * i / n) * r) for i in range(n)] for y, r in prof], True)

    # ---- the neck: a polished tube with a drilled heat guard and clamps
    spun(p, "Hardware", (NX, -3.0, NZ), (NX, 4.2, NZ), [(0, 0.75), (1, 0.7)], 20)
    spun(p, "Accent", (NX, 0.9, NZ), (NX, 4.0, NZ), [(0, 0.9), (0.08, 1.08), (0.92, 1.08), (1, 0.9)], 24)
    for y in (1.85, 3.05):
        for k in range(6):
            a = TAU * k / 6
            n = V(math.cos(a), 0, math.sin(a))
            c = V(NX, y, NZ)
            spun(p, "Hardware", c + n * 0.98, c + n * 1.14, [(0, 0.34), (1, 0.32)], 8)
    # ---- cobalt valve body with the twin stripe
    BY = [(-3.6, 1.3), (-3.1, 1.65), (0.1, 1.65), (0.9, 1.25)]
    lathe("Primary", BY, NX, NZ)
    twin(p, BY, 40, 0.0, NX, NZ, -3.0, 0.1, 17)
    twin(p, BY, 140, 0.0, NX, NZ, -3.0, 0.1, 17)
    for y in (-3.0, 0.1):
        vband(p, (NX, y, NZ), (0, 1, 0), 1.67, 0.55)
    # ---- the nozzle: tapering, heat tinted, dark mouth
    vband(p, (NX, 4.3, NZ), (0, 1, 0), 1.3, 0.6)
    for y0, y1, r0, r1, ch in (
        (4.3, 6.0, 1.3, 0.95, "Accent"),
        (6.0, 6.6, 0.95, 0.82, "Copper"),
        (6.6, 7.1, 0.82, 0.72, "Foam"),
        (7.1, 8.1, 0.72, 0.52, "Accent"),
    ):
        spun(p, ch, (NX, y0, NZ), (NX, y1, NZ), [(0, r0), (1, r1)], 24)
    spun(p, "Accent", (NX, 8.05, NZ), (NX, 8.5, NZ), [(0, 0.5), (0.25, 0.66), (0.8, 0.66), (1, 0.54), (1, 0.36), (0.5, 0.34)], 20)
    spun(p, "Hardware", (NX, 7.8, NZ), (NX, 8.4, NZ), [(0, 0.36), (1, 0.35)], 14)
    # ---- three curved fingers around the nozzle: cobalt claws with a white line and chrome tips
    for ang in (90, 210, 330):
        a = math.radians(ang)
        n = V(math.cos(a), 0, math.sin(a))
        o = V(NX, 0, NZ)
        path = [o + n * 1.55 + V(0, 3.6, 0), o + n * 2.75 + V(0, 5.3, 0), o + n * 2.85 + V(0, 7.4, 0), o + n * 1.9 + V(0, 9.0, 0)]
        pipe(p, "Primary", path, lambda t: 0.5 - 0.16 * t, 10, 5)
        pipe(p, "Secondary", [v + n * (0.46 - 0.14 * i / 3) for i, v in enumerate(path)], 0.11, 6, 5)
        pipe(p, "Accent", [path[-1], o + n * 1.25 + V(0, 9.45, 0), o + n * 0.85 + V(0, 9.55, 0)], lambda t: 0.32 - 0.2 * t, 8, 3)
        spun(p, "Detail", path[-1] - V(0, 0.25, -0), path[-1] + V(0, 0.2, 0), [(0, 0.34), (0.3, 0.46), (0.7, 0.46), (1, 0.34)], 10)
        side = V(-n.z, 0, n.x)
        spun(
            p,
            "Accent",
            o + n * 1.55 + V(0, 3.6, 0) - side * 0.7,
            o + n * 1.55 + V(0, 3.6, 0) + side * 0.7,
            [(0, 0.3), (0.2, 0.46), (0.8, 0.46), (1, 0.3)],
            12,
        )
        coilover(p, o + n * 1.55 + V(0, 0.7, 0), o + n * 2.65 + V(0, 5.0, 0), 0.36)
    # ---- hose reel at the back: two drilled cobalt cheeks, a wound red hose, axis along x
    RY, RZ_, RR = -6.7, 0.8, 2.9
    for x in (-1.25, 1.85):
        spun(p, "Primary", (x, RY, RZ_), (x + 0.4, RY, RZ_), [(0, RR), (0.3, RR + 0.12), (0.7, RR + 0.12), (1, RR)], 36)
        spun(p, "Accent", (x - 0.04, RY, RZ_), (x + 0.44, RY, RZ_), ring(RR - 0.12, RR + 0.2, 0.48, 0.1), 36)
    spun(p, "Hardware", (-0.9, RY, RZ_), (1.9, RY, RZ_), [(0, 1.5), (1, 1.5)], 24)
    for rr_, ph in ((2.45, 0), (1.95, 1.6)):
        _c(p, "Red", (-0.72, RY, RZ_), (1.72, RY, RZ_), rr_, 5 if ph == 0 else 4, 0.26, 6, 16, ph)
    for k in range(5):
        a = TAU * k / 5 + 0.3
        c = V(2.25, RY + math.cos(a) * 1.75, RZ_ + math.sin(a) * 1.75)
        spun(p, "Accent", c - V(0.08, 0, 0), c + V(0.1, 0, 0), [(0, 0.62), (1, 0.54), (1, 0.42), (0, 0.38)], 16)
        spun(p, "Hardware", c - V(0.04, 0, 0), c + V(0.03, 0, 0), [(0, 0.43), (1, 0.43)], 16)
    for d in (-0.38, 0.38):
        p.slab("Secondary", frame((2.26, RY + d - 0.16, RZ_ - 0.75), Y, Z), box(0, 0, 0.32, 1.5, 0.08), 0.08, 0.02)
    spun(p, "Accent", (2.2, RY, RZ_), (2.9, RY, RZ_), [(0, 0.85), (0.4, 0.8), (0.7, 0.55), (1, 0.35)], 24)
    boltring(p, (2.72, RY, RZ_), Y, Z, 0.5, 4, 0.14)
    pipe(p, "Accent", [(2.7, RY, RZ_), (3.35, RY, RZ_), (3.55, RY - 1.4, RZ_ - 1.0)], 0.2, 8, 3)
    spun(p, "Red", (3.55, RY - 1.4, RZ_ - 1.0), (3.55, RY - 2.3, RZ_ - 1.6), [(0, 0.25), (0.2, 0.38), (0.85, 0.38), (1, 0.25)], 12)
    # ---- frame carrying reel and valve body
    p.slab("Hardware", frame((-0.9, -8.6, -1.9), X, Y), box(0, 0, 2.4, 7.6, 0.4), 0.65, 0.12)
    for x in (-1.5, 2.1):
        p.slab("Hardware", frame((x, -6.7, -1.6), Y, Z), [(-1.0, 0), (1.0, 0), (0.45, 2.5), (-0.45, 2.5)], 0.3, 0.06)
    p.slab("Hardware", frame((-0.5, -2.6, -1.4), X, Y), box(0, 0, 1.6, 1.6, 0.2), 0.7, 0.1)
    # ---- the gas tank below: cobalt bottle with the twin stripe, two chrome straps, a valve
    TX, TZ = 0.5, -2.7
    TY = [(-4.8, 0.55), (-4.4, 1.0), (-3.8, 1.2), (2.2, 1.2), (2.8, 1.0), (3.25, 0.5)]
    lathe("Primary", TY, TX, TZ)
    twin(p, TY, 10, 0.0, TX, TZ, -3.8, 2.2, 22)
    twin(p, TY, 270, 0.0, TX, TZ, -3.8, 2.2, 22)
    for y in (-2.9, 1.3):
        vband(p, (TX, y, TZ), (0, 1, 0), 1.22, 0.5)
    spun(p, "Accent", (TX, 3.2, TZ), (TX, 4.1, TZ), [(0, 0.5), (0.3, 0.42), (0.6, 0.55), (1, 0.4)], 16)
    spun(p, "Red", (TX, 3.7, TZ - 0.2), (TX, 3.7, TZ - 1.05), [(0, 0.18), (0.7, 0.18), (0.75, 0.5), (1, 0.46)], 10)
    # ---- gauge on +x, facing out, and hoses
    spun(p, "Detail", (1.6, -1.4, NZ + 0.3), (2.6, -1.4, NZ + 0.9), [(0, 0.45), (1, 0.4)], 12)
    gauge(p, frame((2.65, -1.4, NZ + 1.0), Y, Z), 1.05)
    # a dark rim and a fat needle that still show on the game model
    spun(p, "Hardware", (2.95, -1.4, NZ + 1.0), (3.3, -1.4, NZ + 1.0), ring(0.82, 1.0, 0.35, 0.06), 20)
    p.slab("Hardware", frame((3.12, -1.4, NZ + 1.0), Y, Z) @ Matrix.Rotation(0.7, 4, "Z"), box(-0.25, -0.13, 0.8, 0.13, 0.05), 0.14, 0.03)
    anline(p, [(NX + 0.2, -6.0, 3.5), (0.5, -4.0, 3.45), (0.6, -2.2, 2.9), (NX, -1.6, NZ + 1.6)], 0.26)
    anline(p, [(TX, 3.9, TZ), (-1.0, 4.4, -2.0), (-1.6, 2.4, -0.6), (-1.0, 0.2, NZ - 0.2)], 0.22)
    anline(p, [(-0.6, -5.0, -1.8), (-1.8, -5.2, -2.8), (-1.4, -4.6, -3.2), (TX, -4.6, TZ)], 0.2)
    # ---- the bearing to the mech
    lug(p, (-3.6, -2.2, 0), (-2.6, -2.2, 0), 1.9)
    spun(p, "Hardware", (-2.7, -2.2, 0), (-0.8, -2.2, 0.3), [(0, 1.3), (0.5, 1.0), (1, 1.3)], 20)
    vband(p, (-1.9, -2.2, 0.1), (1.9, 0, 0.3), 1.08, 0.4)
    chips(p, 8, 3, "Primary", 0.4)
    look3(b)
    return b
