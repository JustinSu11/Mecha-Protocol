"""Drone of grade 6, Siege: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_siege import *  # noqa: F403

GRADE = "Siege"
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 5.95, -3.7)
MESHES = {"Hardware.Fan": [("fan", None)], **meshes()}
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    # Siege drone: an armored flying block under one rotor in a thick keyed guard ring, short gun under the nose, iron skids
    b = Remake("SiegeDrone", (12, 12, 12), PAINT, MESHES)
    p = b.main
    p.bevel = 0
    ZM = lambda z: Matrix.Translation((0, 0, z))

    def disc(q, ch, z0, z1, r, sides=24, c=0.16):
        spun(q, ch, (0, 0, z0), (0, 0, z1), [(0, r - c), (c / (z1 - z0), r), (1 - c / (z1 - z0), r), (1, r - c)], sides)

    # ---- the guard ring: thick iron with keyed blocks and two bands
    keyring(p, (0, 0, 3.7), Z, 5.6, 0.7, 0.75, 8, "Primary", TAU / 16, 40)
    for z, ch in ((2.35, "Secondary"), (4.5, "Secondary")):
        spun(p, ch, (0, 0, z), (0, 0, z + 0.55), [(0, 4.8), (0, 5.55), (0.25, 5.8), (0.75, 5.8), (1, 5.55), (1, 4.8), (0, 4.8)], 40)
    for i in range(8):
        e, t = E2(TAU * i / 8)
        e = V(e.x, e.z, 0)
        hugerivet(p, e * 5.5 + V(0, 0, 3.7), e, 0.34)
        hugerivet(p, e * 5.3 + V(0, 0, 5.03), Z, 0.3, "Detail")
    spun(p, "Primary", (0, 0, 2.6), (0, 0, 4.8), [(0, 4.82), (0, 5.3), (1, 5.3), (1, 4.82), (0, 4.82)], 40)
    # ---- four thick arms from the body to the ring
    for sx in (-1, 1):
        for sy in (-1, 1):
            e = V(sx, sy, 0).normalized()
            pipe(p, "Primary", [V(sx * 1.6, sy * 1.8, 0.9), e * 3.6 + V(0, 0, 2.5), e * 5.1 + V(0, 0, 3.0)], 0.46, 8, 1)
            pipe(p, "Detail", [V(sx * 2.1, sy * 0.9, -0.6), e * 4.3 + V(0, 0, 2.6)], 0.22, 8, 1)
            spun(p, "Accent", e * 4.6 + V(0, 0, 2.86), e * 5.0 + V(0, 0, 2.97), [(0, 0.66), (1, 0.66)], 14)
    # ---- the motor tower
    disc(p, "Primary", 1.5, 2.2, 1.9, 32)
    disc(p, "Hardware", 2.15, 3.1, 1.25)
    for z in (2.35, 2.75):
        disc(p, "Detail", z, z + 0.18, 1.55, 24, 0.05)
    spun(p, "Detail", (0, 0, 3.0), (0, 0, 4.0), [(0, 0.5), (1, 0.5)], 14)
    # ---- the rotor: a node of its own, four broad blades
    q = b.node("fan", (0, 0, 3.85))
    q.bevel = 0
    spun(q, "Detail", (0, 0, -0.35), (0, 0, 0.4), [(0, 1.0), (0.2, 1.25), (0.8, 1.25), (1, 0.95)], 24)
    spun(q, "Accent", (0, 0, 0.35), (0, 0, 0.95), [(0, 0.8), (0.6, 0.6), (1, 0.2)], 20)
    for i in range(4):
        R = Matrix.Rotation(TAU * i / 4, 4, "Z")
        fr = R @ Matrix.Translation((0, 0, -0.02)) @ Matrix.Rotation(0.2, 4, "X")
        q.slab("Hardware", fr, [(1.0, -0.4), (4.45, -0.75), (4.45, 0.75), (1.0, 0.45)], 0.2, 0.05)
        q.slab("Accent", fr @ Matrix.Translation((0, 0, -0.02)), [(3.85, -0.76), (4.5, -0.76), (4.5, 0.76), (3.85, 0.74)], 0.25, 0.05)
        q.slab("Detail", fr @ Matrix.Translation((0, 0, 0.1)), [(1.0, -0.22), (2.3, -0.28), (2.3, 0.28), (1.0, 0.22)], 0.2, 0.04)
    # ---- the body: dark core behind layered slabs
    p.slab("Hardware", frame((-1.9, -2.9, -2.8), X, Y), box(0, 0, 3.8, 5.6, 0.7), 4.3, 0.3)
    for s in (-1, 1):
        fr = face((s * 1.85, -0.2, -0.55), Y, Z, (s, 0, 0))
        z = stack(
            p,
            fr,
            [(-2.7, -1.5), (-1.9, -2.2), (1.9, -2.2), (2.7, -1.5), (2.7, 1.3), (1.9, 2.0), (-1.9, 2.0), (-2.7, 1.3)],
            ("Primary", "Secondary"),
            0.55,
            0.45,
            0,
        )
        for u in (-1.7, 1.7):
            for v in (-1.2, 1.0):
                hugerivet(p, fr @ V(u, v, z), (s, 0, 0), 0.34)
        keyblock(p, fr @ Matrix.Translation((0, -0.1, z - 0.05)), 1.6, 1.3, 0.35)
        scars(p, fr, 2, 1.0, 0.9, z, 5 + s)
    # deck and belly
    for o, n, zz in ((1, 1, 1.25), (-1, -1, -2.7)):
        fr = face((0, -0.2, zz), X, Y, (0, 0, n))
        stack(p, fr, box(-2.2, -3.0, 2.2, 2.9, 0.9), ("Primary", "Secondary") if n < 0 else ("Primary",), 0.42, 0.45, 0.3)
    # nose: a brow slab with a dark sight slit and a lens
    nf = face((0, 2.65, -0.3), X, Z, (0, 1, 0))
    z = stack(
        p,
        nf,
        [(-2.1, -1.2), (-1.4, -1.8), (1.4, -1.8), (2.1, -1.2), (2.1, 1.0), (1.3, 1.7), (-1.3, 1.7), (-2.1, 1.0)],
        ("Primary", "Secondary"),
        0.45,
        0.4,
        0,
    )
    p.slab("Hardware", nf @ Matrix.Translation((0, 0.35, z - 0.02)), box(-1.35, -0.4, 1.35, 0.4, 0.2), 0.16, 0.04)
    spun(p, "Detail", (0, 3.55, 0.05), (0, 3.95, 0.05), [(0, 0.55), (1, 0.5)], 16)
    spun(p, "Hardware", (0, 3.9, 0.05), (0, 4.02, 0.05), [(0, 0.36), (1, 0.3)], 16)
    p.slab("Primary", frame((-1.9, 2.9, 0.75), X, Y), box(0, 0, 3.8, 1.2, 0.35), 0.45, 0.12)
    for x in (-1.45, -0.75):
        hugerivet(p, (x, -0.0 + 3.55, -0.85), (0, 1, 0), 0.26)
        hugerivet(p, (-x, 3.55, -0.85), (0, 1, 0), 0.26)
    # tail: a blast plate with a cross band
    bf = face((0, -3.0, -0.5), X, Z, (0, -1, 0))
    z = stack(
        p,
        bf,
        [(-2.4, -1.4), (-1.6, -2.1), (1.6, -2.1), (2.4, -1.4), (2.4, 1.2), (1.6, 1.9), (-1.6, 1.9), (-2.4, 1.2)],
        ("Primary", "Secondary"),
        0.55,
        0.45,
        0.34,
    )
    p.slab("Primary", bf @ Matrix.Translation((0, -0.1, z)), box(-2.1, -0.4, 2.1, 0.4, 0.15), 0.3, 0.08)
    keyring(p, (0, -4.5, -0.6), Y, 1.05, 0.35, 0.6, 6, "Accent")
    for s in (-1, 1):
        pipe(p, "Detail", [(s * 1.3, -4.0, 0.7), (s * 1.3, -5.0, 0.2), (s * 1.3, -5.0, -1.5), (s * 1.2, -3.9, -2.1)], 0.3, 8, 3)
    # ---- the gun under the nose
    p.slab("Primary", frame((-1.0, 0.3, -4.35), X, Y), box(0, 0, 2.0, 3.0, 0.45), 1.3, 0.2)
    for s in (-1, 1):
        for y in (1.0, 2.5):
            hugerivet(p, (s * 1.0, y, -3.7), (s, 0, 0), 0.3)
    spun(p, "Hardware", (0, 3.0, -3.75), (0, 5.9, -3.75), [(0, 0.55), (1, 0.55)], 16)
    for y0, r in ((3.25, 0.95), (4.25, 0.82)):
        spun(p, "Secondary", (0, y0, -3.75), (0, y0 + 0.55, -3.75), [(0, r - 0.1), (0.2, r), (0.8, r), (1, r - 0.1)], 16)
    spun(p, "Primary", (0, 5.1, -3.75), (0, 5.98, -3.75), [(0, 0.68), (0.2, 0.92), (0.85, 0.92), (1, 0.72), (1, 0.36), (0.7, 0.34)], 16)
    spun(p, "Accent", (0, 4.8, -3.75), (0, 5.08, -3.75), [(0, 0.6), (1, 0.6)], 16)
    for s in (-1, 1):
        buttress(p, (s * 0.9, 2.9, -3.6), (s * 0.9, 0.5, -3.6), (s, 0, 0), 0.8, 0.5)
    # breech box and feed behind the gun, deck buttresses up to the motor
    keyring(p, (0, 0.2, -3.75), Y, 1.05, 0.35, 0.7, 6, "Accent")
    braid(p, [(-1.0, 0.8, -3.6), (-2.1, -0.4, -3.6), (-1.9, -2.0, -2.7)], 0.28, "Accent")
    for y, sy in ((-3.0, -1), (2.7, 1)):
        buttress(p, (0, y, 1.6), (0, y - sy * 1.9, 1.6), Z, 0.8, 0.9)
    # ---- two iron skids on thick buttressed legs
    for s in (-1, 1):
        pipe(p, "Primary", [(s * 3.7, -4.7, -4.75), (s * 3.7, -3.7, -5.5), (s * 3.7, 3.4, -5.5), (s * 3.7, 4.6, -4.65)], 0.48, 10, 2)
        for y in (-2.3, 1.7):
            pipe(p, "Primary", [(s * 1.7, y, -2.6), (s * 3.7, y, -5.3)], 0.38, 8, 1)
            spun(
                p, "Secondary", (s * 3.7, y - 0.55, -5.5), (s * 3.7, y + 0.55, -5.5), [(0, 0.52), (0.15, 0.64), (0.85, 0.64), (1, 0.52)], 14
            )
            hugerivet(p, (s * 4.3, y, -5.45), (s, 0, 0), 0.3)
        absorber(p, (s * 2.0, -0.3, -1.9), (s * 3.6, -0.3, -5.2), 0.4)
    chips(p, 14, 6, "Secondary", 0.5)
    chips(p, 10, 3, "Primary", 0.4)
    look(b, **LOOK)
    return b
