"""Siege hover stabilizer: a heavy iron flywheel between two slab yoke arms, under a layered guard, on a riveted base.
Joined at the bottom. y is forward, z is up."""

from kit.tier_siege import *  # noqa: F403

GRADE = "Siege"
MESHES = meshes()
MESHES.pop("Glow")

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
C = Vector((0, 0, 0.7))  # the middle of the flywheel


# How many triangles the model has that every mech carries.
PLAIN = 11000


def build():
    b = Remake("SiegeHoverStabilizer", (12, 12, 12), PAINT, MESHES)
    look(b, **LOOK)
    p = b.main
    p.bevel = 0
    # ---- the base: a thick bolted disc, a bearing and a keyed band
    spun(p, "Primary", Z * -6.0, Z * -4.9, [(0, 5.2), (0.2, 5.6), (0.75, 5.6), (1, 5.2)], 32)
    for i in range(10):
        a = TAU * i / 10 + 0.2
        hugerivet(p, (math.cos(a) * 4.7, math.sin(a) * 4.7, -4.95), Z, 0.4)
    spun(p, "Hardware", Z * -5.0, Z * -4.2, [(0, 3.9), (1, 3.9)], 32)
    spun(p, "Detail", Z * -4.75, Z * -4.3, [(0, 4.15), (1, 4.15)], 32)
    spun(p, "Secondary", Z * -4.3, Z * -3.65, [(0, 4.2), (0.75, 4.2), (1, 3.7)], 32)
    keyring(p, (0, 0, -5.45), Z, 5.72, 0.75, 0.6, 10, "Secondary", 0.1, 64)
    for i in range(20):
        a = TAU * (i + 0.5) / 20
        hugerivet(p, (math.cos(a) * 3.95, math.sin(a) * 3.95, -3.68), Z, 0.2, "Detail")
    # ---- two yoke arms of layered slabs, with a buttress on the outside
    for s in (-1, 1):
        side = face(Vector((s * 2.0, 0, 0)), Y, Z, X * s)
        flip = 1 if (side.to_3x3() @ X).y > 0 else -1
        o = [(-3.2, -4.2), (3.2, -4.2), (2.6, -1.8), (1.7, 1.6), (0.9, 2.5), (-0.9, 2.5), (-1.7, 1.6), (-2.6, -1.8)]
        o = [(u * flip, v) for u, v in o]
        z = stack(p, side, o if flip > 0 else o[::-1], ("Primary", "Secondary"), 0.75, 0.45, 0)
        for u, v in ((-1.9, -3.1), (1.9, -3.1), (-1.0, -1.6), (1.0, -1.6)):
            hugerivet(p, side @ Vector((u, v, z)), X * s, 0.38)
        p.slab("Accent", side @ Matrix.Translation((0, 0, z - 0.08)), box(-1.7, -2.6, 1.7, -2.15), 0.2, 0.05)
        # axle cap: a keyed ring and a huge rivet
        a = C + X * s * 3.3
        spun(p, "Hardware", a - X * s * 0.2, a + X * s * 0.6, [(0, 1.7), (1, 1.6)], 24)
        keyring(p, a + X * s * 0.65, X, 1.55, 0.6, 0.7, 6, "Primary", 0.2, 24)
        spun(p, "Secondary", a + X * s * 0.6, a + X * s * 1.25, [(0, 0.95), (0.7, 0.95), (1, 0.75)], 18)
        hugerivet(p, a + X * s * 1.25, X * s, 0.55)
        # the cable from the base to the axle
        pts = [Vector((s * 3.9, 2.9, -4.3)), Vector((s * 4.9, 3.4, -2.6)), Vector((s * 5.0, 2.7, -0.4)), Vector((s * 4.3, 1.3, 0.4))]
        pipe(p, "Hardware", pts, 0.45, 9, 4)
        fitting(p, pts[0] - Vector((0, 0, 0.4)), (s * 0.3, 0.2, 1), 0.34, "Detail")
        fitting(p, pts[-1], (-s * 0.6, -1, 0.2), 0.34, "Detail")
    # ---- the flywheel: a thick rim, five fat spokes and riveted faces
    spun(p, "Detail", C - X * 3.4, C + X * 3.4, [(0, 0.6), (1, 0.6)], 16)
    tube(
        p,
        "Primary",
        [(-1.35, 2.85), (-1.35, 3.7), (-1.05, 4.0), (1.05, 4.0), (1.35, 3.7), (1.35, 2.85), (1.0, 2.7), (-1.0, 2.7)],
        36,
        Matrix.Translation(C) @ Matrix.Rotation(-TAU / 4, 4, "Z"),
    )
    spun(p, "Secondary", C - X * 1.0, C + X * 1.0, [(0, 1.0), (0.15, 1.35), (0.85, 1.35), (1, 1.0)], 24)
    for s in (-1, 1):
        side = face(C + X * s * 0.4, Y, Z, X * s)
        for i in range(5):
            m = side @ Matrix.Rotation(TAU * i / 5 + 0.3, 4, "Z")
            p.slab("Secondary", m, [(0.9, -0.55), (2.9, -0.42), (2.9, 0.42), (0.9, 0.55)], 0.55, 0.14)
        for i in range(10):
            a = TAU * i / 10
            hugerivet(p, C + X * s * 1.35 + (Y * math.cos(a) + Z * math.sin(a)) * 3.3, X * s, 0.3, "Accent")
    ring = Matrix.Translation(C) @ Matrix.Rotation(-TAU / 4, 4, "Z")
    for x in (-1.2, 1.2):
        tube(
            p,
            "Secondary",
            [(x - 0.17, 3.6), (x - 0.17, 3.95), (x - 0.07, 4.07), (x + 0.07, 4.07), (x + 0.17, 3.95), (x + 0.17, 3.6)],
            64,
            ring,
        )
    for i in range(24):  # cleats across the rim
        a = TAU * i / 24
        arc(p, "Hardware", frame(C, Y, Z), 3.9, 4.12, a - 0.05, a + 0.05, -0.85, 0.85, 0.08, 2)
    for s in (-1, 1):
        for i in range(20):
            a = TAU * (i + 0.5) / 20
            hugerivet(p, C + X * s * 1.33 + (Y * math.cos(a) + Z * math.sin(a)) * 3.0, X * s, 0.16, "Detail")
    # ---- the guard over the top and the back: two layers with stepped edges, keyed
    place = frame(C, Y, Z)
    a0, a1 = math.radians(52), math.radians(205)
    arc(p, "Primary", place, 4.25, 4.8, a0, a1, -1.95, 1.95, 0.18, 16)
    arc(p, "Hardware", place, 4.75, 4.95, a0 + 0.1, a1 - 0.1, -1.3, 1.3, 0.06, 14)
    arc(p, "Secondary", place, 4.9, 5.3, a0 + 0.16, a1 - 0.16, -1.5, 1.5, 0.14, 14)
    for deg in (70, 100, 130, 160, 188):
        a = math.radians(deg)
        n = Vector((0, math.cos(a), math.sin(a)))
        for x in (-0.95, 0.95):
            hugerivet(p, C + n * 5.3 + X * x, n, 0.3)
    for deg in (85, 145):
        arc(p, "Accent", place, 5.25, 5.45, math.radians(deg - 3), math.radians(deg + 3), -1.55, 1.55, 0.05, 3)
    # stays from the guard to the yoke arms, and two shock absorbers that hold its back
    for s in (-1, 1):
        p.slab(
            "Primary",
            frame(Vector((s * 1.9 - 0.4, 0, 0)), Y, Z),
            [(-3.6, 2.6), (-0.6, 1.4), (0.6, 2.3), (0.4, 4.9), (-1.6, 4.9)],
            0.8,
            0.18,
        )
        for y, z in ((0, 2.0), (-0.6, 4.2)):
            hugerivet(p, (s * 2.3, y, z), X * s, 0.34)
        absorber(p, Vector((s * 1.5, -4.2, -4.0)), Vector((s * 1.5, -4.6, -0.6)), 0.55)
    buttress(p, (0, -2.4, -3.8), (0, -2.4, -1.4), (0, -1, 0), 1.8, 1.2)
    return b
