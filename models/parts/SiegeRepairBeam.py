"""RepairBeam of grade 6, Siege: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_siege import *  # noqa: F403

GRADE = "Siege"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 9.95, 0.3)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    # Siege repair beam: a tapering nozzle held by three thick iron fingers, a big hose reel at the back, a banded tank below, a gauge
    def dial(q, fr, r):
        """A gauge in the tier's own channels: thick ring, bright face, dark marks, oxblood needle. fr looks outwards."""
        o = fr @ Vector((0, 0, 0))
        n = (fr.to_3x3() @ Vector((0, 0, 1))).normalized()
        spun(
            q,
            "Accent",
            o - n * 0.2,
            o + n * r * 0.55,
            [(0, r), (0.5, r * 1.08), (0.85, r * 1.08), (1, r * 0.94), (0.99, r * 0.84), (0.8, r * 0.82)],
            24,
        )
        spun(q, "Detail", o, o + n * r * 0.42, [(0, r * 0.84), (1, r * 0.84)], 24)
        for i in range(7):
            m = fr @ Matrix.Rotation(-0.6 + (math.pi + 1.2) * i / 6, 4, "Z") @ Matrix.Translation((r * 0.64, 0, r * 0.4))
            q.slab("Hardware", m, box(-r * 0.13, -r * 0.045, r * 0.13, r * 0.045), r * 0.07, 0.005)
        q.slab(
            "Accent",
            fr @ Matrix.Rotation(0.7, 4, "Z") @ Matrix.Translation((0, 0, r * 0.46)),
            [(-r * 0.2, -r * 0.08), (r * 0.62, -r * 0.025), (r * 0.62, r * 0.025), (-r * 0.2, r * 0.08)],
            r * 0.06,
            0.005,
        )
        hugerivet(q, o + n * r * 0.42, n, r * 0.14, "Hardware")

    b = Remake("SiegeRepairBeam", (8, 20, 8), PAINT, MESHES)
    p = b.main
    p.bevel = 0
    NZ = 0.3

    def cyl(ch, x, z, y0, y1, r, sides=24, c=0.16):
        spun(p, ch, (x, y0, z), (x, y1, z), [(0, r - c), (c / (y1 - y0), r), (1 - c / (y1 - y0), r), (1, r - c)], sides)

    def xcyl(ch, y, z, x0, x1, r, sides=32, c=0.14):
        spun(p, ch, (x0, y, z), (x1, y, z), [(0, r - c), (c / (x1 - x0), r), (1 - c / (x1 - x0), r), (1, r - c)], sides)

    # ---- the nozzle: stepped and tapering to a fine tip
    spun(p, "Primary", (0, 1.4, NZ), (0, 3.2, NZ), [(0, 1.45), (0.85, 1.5), (1, 1.3)], 24)
    spun(p, "Secondary", (0, 3.1, NZ), (0, 6.2, NZ), [(0, 1.15), (1, 0.78)], 24)
    for y, r in ((3.5, 1.32), (4.45, 1.2), (5.4, 1.08)):
        cyl("Primary", 0, NZ, y, y + 0.4, r, 24, 0.1)
    spun(p, "Detail", (0, 6.1, NZ), (0, 8.1, NZ), [(0, 0.72), (1, 0.46)], 20)
    cyl("Accent", 0, NZ, 6.3, 6.75, 0.88, 20, 0.08)
    spun(p, "Primary", (0, 8.0, NZ), (0, 9.0, NZ), [(0, 0.66), (0.35, 0.66), (1, 0.34)], 16)
    spun(p, "Hardware", (0, 8.95, NZ), (0, 9.2, NZ), [(0, 0.28), (1, 0.2)], 12)
    # ---- three curved fingers, thick and stepped, on a keyed collar
    keyring(p, (0, 2.1, NZ), Y, 1.95, 0.6, 0.95, 6, "Primary", TAU / 12, 32)
    for a in (90, 210, 330):
        e = V(math.cos(math.radians(a)), 0, math.sin(math.radians(a)))
        o = V(0, 0, NZ) + e * 0.1
        f = frame(o, yv(1), e)
        n = f.to_3x3() @ V(0, 0, 1)

        def plate(ch, outline, th):
            g = f.copy()
            g.translation -= n * th / 2
            p.slab(ch, g, outline, th, 0.12)

        plate(
            "Primary",
            [(1.8, 1.3), (3.7, 2.85), (6.7, 3.0), (9.3, 1.6), (9.8, 0.7), (9.2, 0.7), (8.6, 1.3), (6.5, 1.95), (4.4, 1.85), (2.9, 0.95)],
            0.95,
        )
        plate("Secondary", [(3.6, 2.3), (4.2, 2.72), (6.55, 2.85), (8.4, 1.9), (8.05, 1.65), (6.45, 2.3), (4.5, 2.25)], 1.3)
        for y, r in ((2.6, 1.55), (4.6, 2.4), (6.55, 2.48)):
            for s in (-1, 1):
                hugerivet(p, o + yv(y) + e * r + n * s * 0.62, n * s, 0.34)
        plate("Accent", [(9.05, 0.66), (9.85, 0.66), (9.65, 1.35), (9.15, 1.5)], 1.05)
    # ---- the body: dark machinery under slab armor
    p.slab("Hardware", frame((-1.5, -3.6, -1.4), X, Y), box(0, 0, 3.0, 5.2, 0.6), 2.9, 0.25)
    top = face((0, -1.0, 1.45), X, Y, (0, 0, 1))
    z = stack(p, top, box(-1.75, -2.4, 1.75, 2.4, 0.7), ("Primary", "Secondary"), 0.42, 0.4, 0.34)
    keyblock(p, top @ Matrix.Translation((0, 0, z - 0.05)), 2.1, 1.1, 0.35)
    scars(p, top, 3, 0.9, 1.6, z, 4)
    side = face((1.45, -1.0, 0.15), Y, Z, X)
    z = stack(p, side, box(-2.4, -1.55, 2.4, 1.55, 0.6), ("Primary", "Secondary"), 0.45, 0.4, 0.34)
    scars(p, side, 2, 1.4, 0.6, z, 9)
    # the gauge on the outer side and on the roof edge
    dial(p, face((2.45, -1.0, 0.2), Y, Z, X), 1.05)
    # ---- the hose reel at the back: two thick flanges and a heavy coiled hose
    RY, RZ, RR = -6.4, 0.75, 2.75
    xcyl("Hardware", RY, RZ, -1.6, 2.6, 1.1)
    for i in range(5):
        coil(p, "Hardware" if i % 2 else "Detail", (-1.15 + i * 0.62, RY, RZ), (-0.75 + i * 0.62, RY, RZ), 1.72, 1.0, 0.33, 6, 20)
    xcyl("Primary", RY, RZ, -1.0, 2.0, 1.55)
    for x0, s in ((-1.9, -1), (2.0, 1)):
        xcyl("Primary", RY, RZ, x0, x0 + 0.65, RR, 36)
        spun(
            p,
            "Secondary",
            (x0 - 0.1, RY, RZ),
            (x0 + 0.75, RY, RZ),
            [(0, RR - 0.75), (0, RR - 0.05), (0.2, RR + 0.1), (0.8, RR + 0.1), (1, RR - 0.05), (1, RR - 0.75), (0, RR - 0.75)],
            36,
        )
        face_x = x0 + (0.75 if s > 0 else -0.1)
        for i in range(8):
            t = TAU * i / 8
            hugerivet(p, (face_x, RY + math.cos(t) * (RR - 0.35), RZ + math.sin(t) * (RR - 0.35)), (s, 0, 0), 0.34)
        xcyl("Primary", RY, RZ, min(face_x, face_x + s * 0.35), max(face_x, face_x + s * 0.35), 1.05, 24, 0.08)
        hugerivet(p, (face_x + s * 0.35, RY, RZ), (s, 0, 0), 0.6)
        buttress(p, (s * 1.3 + 0.3, -3.4, -1.3), (s * 1.3 + 0.3, -7.2, -1.3), Z, 1.9, 0.5)
    braid(p, [(0.8, -6.0, 2.55), (1.2, -3.8, 3.3), (1.1, 0.2, 3.3), (0.4, 2.1, 2.2), (0, 2.6, 1.4)], 0.36, "Accent", "Hardware")
    # ---- the tank below, iron bands and end caps
    cyl("Secondary", 0, -2.65, -6.4, 2.6, 1.15, 28, 0.3)
    for y in (-5.6, -2.9, -0.2, 1.7):
        cyl("Primary", 0, -2.65, y, y + 0.6, 1.34, 28, 0.12)
        for s in (-1, 1):
            hugerivet(p, (s * 1.3, y + 0.3, -2.65), (s, 0, 0), 0.34)
    keyring(p, (0, 2.85, -2.65), Y, 1.05, 0.4, 0.55, 6, "Accent")
    keyring(p, (0, -6.6, -2.65), Y, 1.05, 0.4, 0.55, 6, "Accent")
    braid(p, [(0, 3.1, -2.65), (-0.9, 3.9, -2.0), (-1.2, 3.0, -0.7), (-0.9, 1.9, -0.2)], 0.28, "Accent")
    for y in (-4.2, 0.9):
        p.slab("Primary", frame((-0.7, y, -1.8), X, Y), box(0, 0, 1.4, 0.7, 0.2), 0.7, 0.1)
    # blast plate at the tail
    bf = face((0, -8.7, -0.1), X, Z, (0, -1, 0))
    z = stack(
        p,
        bf,
        [(-1.7, -2.3), (1.7, -2.3), (2.3, -1.6), (2.3, 1.2), (1.6, 1.9), (-1.6, 1.9), (-2.3, 1.2), (-2.3, -1.6)],
        ("Primary", "Secondary"),
        0.45,
        0.4,
        0.34,
    )
    for s in (-1, 1):
        pipe(p, "Primary", [(s * 1.6, -8.7, -1.4), (s * 1.7, -6.4, -1.5), (s * 1.3, -3.4, -1.2)], 0.36, 8, 1)
    # ---- the bearing to the mech
    lug(p, (-3.6, -1.2, 0), (-2.2, -1.2, 0), 1.55)
    keyring(p, (-2.45, -1.2, 0), X, 2.05, 0.55, 0.7, 6, "Primary")
    p.slab("Primary", face((-2.15, -1.2, 0), Y, Z, X), box(-2.2, -1.7, 2.2, 1.7, 0.7), 0.75, 0.18)
    chips(p, 14, 6, "Secondary", 0.5)
    chips(p, 10, 3, "Primary", 0.4)
    look(b, **LOOK)
    return b
