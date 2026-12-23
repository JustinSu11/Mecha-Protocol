"""Drone of grade 1, Junk: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_junk import *  # noqa: F403

GRADE = "Junk"
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 5.8, -3.55)
MESHES = {"Hardware.Fan": [("fan", None), ("keepfan", None)], **meshes()}
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    b = Remake("JunkDrone", (12, 12, 12), JUNK, MESHES)
    p = b.main
    ZR, ZB = 3.7, -0.7  # rotor height, body axis
    e = lambda d: V((math.cos(math.radians(d)), math.sin(math.radians(d)), 0))
    r_at = lambda d, r, z: e(d) * r + V((0, 0, z))

    def band(a0, a1, z0, z1, r0, r1):  # piece of the guard ring, a bent sheet standing on edge
        def P(u, v):
            a = math.radians(a0 + (a1 - a0) * u)
            r = r0 + (r1 - r0) * v + 0.06 * math.sin(u * 9 + v * 5)
            return (math.cos(a) * r, math.sin(a) * r, z0 + (z1 - z0) * v)

        return P

    def skin(a0, a1, y0, y1, r, cz=ZB, rz=0.95):  # curved sheet round the body, angle 0 = +x, 90 = up
        def P(u, v):
            a = math.radians(a1 + (a0 - a1) * u)
            k = r + 0.05 * math.sin(u * 7 + v * 9)
            return (math.cos(a) * k, y0 + (y1 - y0) * v, cz + math.sin(a) * k * rz)

        return P

    # guard ring: four bands from four different scraps, lapped, welded and wired
    for k, (a0, a1, ch, r, dz) in enumerate(
        (
            (-8, 92, "Primary", 5.5, 0),
            (86, 184, "Secondary", 5.42, 0.12),
            (178, 268, "Accent", 5.54, -0.1),
            (262, 356, "Primary", 5.4, 0.05),
        )
    ):
        torn(p, ch, band(a0, a1, ZR - 0.7 + dz, ZR + 0.65 + dz, r, r), 22, 3, 0.36, jag=0.22, seed=60 + k)
        weld(p, [r_at(a0 + 4, r + 0.14, ZR - 0.5), r_at(a0 + 3, r + 0.18, ZR), r_at(a0 + 5, r + 0.14, ZR + 0.5)], 0.17)
        for d in (a0 + 16, a1 - 14):
            p.bolt(face(r_at(d, r + 0.2, ZR + dz), e(d + 90), (0, 0, 1), e(d)), 0, 0, 0, 0.25, "Detail")
    # The wire lies tight on the inside of the ring, clear of the blades, and its loose end points away from them.
    lash = []
    for k in range(4):
        d = 262 + 5 * k
        lash += [r_at(d, 5.76, ZR - 0.85), r_at(d + 0.6, 5.8, ZR + 0.8), r_at(d + 2.2, 5.32, ZR + 0.85), r_at(d + 3.0, 5.28, ZR - 0.85)]
    k = b.node("keeplash", soft=0)
    pipe(k, "Detail", [*lash[:-2], r_at(281, 5.95, ZR + 1.2), r_at(284, 6.0, ZR + 1.5)], 0.14, 5, 1)
    rust(p, band(20, 60, ZR - 0.7, ZR + 0.65, 5.5, 5.5), 0.5, 0.5, 0.3, 0.3, 4, lift=0.24)
    rust(p, band(196, 236, ZR - 0.7, ZR + 0.65, 5.56, 5.56), 0.5, 0.4, 0.25, 0.3, 9, lift=0.24)
    # spokes under the rotor: bent straps, no two the same
    for k, (d, ch) in enumerate(((35, "Red"), (145, "Hardware"), (215, "Accent"), (325, "Hardware"))):
        q0 = r_at(d, 0.7, 2.2)
        m = r_at(d + (4 if k % 2 else -3), 3.0, ZR - 1.15)
        end = r_at(d, 5.3, ZR - 0.55)
        strap(p, [q0, m, end], 0.6, e(d + 90), ch, 0.3)
    # mast and drive
    spun(
        p,
        "Hardware",
        (0, 0, 0.9),
        (0, 0, ZR - 0.15),
        [(0, 1.15), (0.15, 1.2), (0.2, 0.7), (0.55, 0.65), (0.6, 0.85), (0.75, 0.85), (0.8, 0.45), (1, 0.45)],
        20,
    )
    coil(p, "Detail", (0, 0, 1.6), (0, 0, 2.9), 0.75, 4, 0.13)
    # body: dark core, ribs, torn skins; a whole plate is missing on the left
    spun(p, "Hardware", (0, -3.0, ZB), (0, 2.8, ZB), [(0, 0.9), (0.08, 1.55), (0.92, 1.55), (1, 1.0)], 24)
    for y in (-1.6, -0.5, 0.6, 1.7):
        spun(p, "Detail", (0, y, ZB), (0, y + 0.35, ZB), ring(1.4, 1.85, 0.35, 0.08), 20)
    coil(p, "Accent", (-1.75, -1.7, ZB - 0.2), (-1.75, 1.9, ZB - 0.2), 0.34, 8, 0.11)
    torn(p, "Secondary", skin(-35, 128, -2.9, 0.4, 2.25), 12, 8, 0.28, holes=[(0.62, 0.5, 0.13)], jag=0.35, seed=3)
    torn(p, "Primary", skin(-48, 122, 0.2, 3.0, 2.34), 12, 7, 0.28, jag=0.45, seed=5)
    torn(p, "Primary", skin(122, 236, -3.0, -1.4, 2.28), 8, 4, 0.26, jag=0.5, seed=6)
    torn(p, "Secondary", skin(126, 165, 1.3, 3.0, 2.28), 4, 4, 0.26, jag=0.55, seed=7)
    torn(p, "Accent", skin(195, 345, -2.2, 2.0, 2.42), 12, 8, 0.28, holes=[(0.3, 0.3, 0.12)], jag=0.5, seed=8)
    for y in (-2.9, 0.3):
        weld(
            p,
            [
                V((math.cos(math.radians(d)) * 2.38, y + 0.12 * math.sin(d / 30), ZB + math.sin(math.radians(d)) * 2.25))
                for d in range(-35, 126, 32)
            ],
            0.16,
        )
    patch(p, "Accent", face((2.4, -1.5, ZB + 0.4), (0, 1, 0), (0, 0, 1), (1, 0, 0.15)), 2.1, 1.7, 7, -0.22)
    patch(p, "Secondary", face((2.45, 1.7, ZB - 0.2), (0, 1, 0), (0, 0, 1), (1, 0, 0)), 1.7, 1.5, 9, 0.25)
    patch(p, "Primary", face((0.2, -0.9, ZB + 2.3), (0, 1, 0), (1, 0, 0), (0, 0, 1)), 2.4, 2.0, 11, 0.3)
    for k, (a, y) in enumerate(((55, -2.2), (20, 0.9), (70, 2.3), (-10, -0.4), (250, 0.5), (300, -1.2), (195, -2.2))):
        rust(p, skin(a - 22, a + 22, y - 0.8, y + 0.8, 2.46), 0.5, 0.5, 0.3 + 0.07 * (k % 2), 0.32, k, lift=0.18)
    strap(
        p,
        [V((math.cos(math.radians(d)) * 2.55, -0.1, ZB + math.sin(math.radians(d)) * 2.45)) for d in (-60, -20, 25, 70, 110, 140)],
        0.65,
        (0, 1, 0),
        "Hardware",
        0.24,
    )
    braid(p, [(-1.3, -2.4, ZB + 1.2), (-2.7, -1.0, ZB + 1.4), (-2.5, 1.2, ZB + 0.6), (-1.4, 2.6, ZB + 0.3)], 0.24)
    braid(p, [(1.0, -2.9, ZB + 0.6), (1.4, -4.1, ZB + 1.6), (0.3, -2.6, 2.0), (0, -0.9, 2.1)], 0.22)
    # nose: a welded face with one lens, dark glass in a bright rim
    spun(p, "Primary", (0, 2.7, ZB + 0.15), (0, 3.7, ZB + 0.15), [(0, 1.95), (0.35, 1.9), (1, 1.25)], 20)
    spun(p, "Detail", (0.25, 3.5, ZB + 0.3), (0.25, 4.2, ZB + 0.3), ring(0.68, 1.08, 0.7, 0.12), 18)
    spun(p, "Hardware", (0.25, 3.5, ZB + 0.3), (0.25, 4.05, ZB + 0.3), [(0, 0.8), (0.6, 0.72), (0.85, 0.5), (1, 0.12)], 18)
    for x, z in ((-1.2, 0.7), (-1.1, -0.8), (1.35, -0.6)):
        p.bolt(face((x, 3.45, ZB + 0.15 + z), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 0, 0, 0, 0.25, "Detail")
    # tail: a short bent boom with a torn road sheet for a fin
    strap(p, [(0, -2.8, ZB + 0.6), (0, -4.2, ZB + 0.5), (0.15, -5.3, ZB + 1.1)], 0.7, (1, 0, 0), "Red", 0.35)
    tf = face((0.1, -5.15, ZB + 1.0), (0, 1, 0.15), (0, -0.15, 1), (1, 0, 0))
    torn(p, "Accent", flat_(tf, 1.55, 2.8), 5, 8, 0.32, holes=[(0.5, 0.7, 0.2)], jag=0.55, seed=13)
    # gun under the nose: a rusty water pipe in wired clamps, a patched box
    ZG = -3.55
    p.slab("Hardware", frame((-0.95, 0.4, ZG), (0, 1, 0), (0, 0, 1)), box(-1.6, -0.75, 1.5, 0.8, 0.3), 1.9, 0.18)
    pipe(p, "Red", [(0, 1.6, ZG), (0, 3.8, ZG), (0, 5.55, ZG - 0.06)], 0.46, 10, 1)
    for y, ch in ((2.5, "Detail"), (4.1, "Secondary")):
        spun(p, ch, (0, y, ZG), (0, y + 0.5, ZG), ring(0.4, 0.72, 0.5, 0.1), 12)
    spun(p, "Hardware", (0, 5.15, ZG - 0.05), (0, 5.95, ZG - 0.06), ring(0.3, 0.7, 0.8, 0.12), 12)
    wire(p, (0, 3.1, ZG), (0, 3.8, ZG), 0.57, 4.5, 0.11)
    patch(p, "Accent", face((1.0, 0.3, ZG), (0, 1, 0), (0, 0, 1), (1, 0, 0)), 1.9, 1.3, 15, 0.2)
    patch(p, "Primary", face((-1.0, 0.5, ZG), (0, 1, 0), (0, 0, 1), (-1, 0, 0)), 2.1, 1.3, 16, -0.18)
    for x in (-0.55, 0.55):
        pipe(p, "Hardware", [(x, 0.3, ZG + 0.5), (x * 1.8, 0.1, ZB - 1.5)], 0.3, 7, 1)
    braid(p, [(0.3, -1.1, ZG), (0.8, -2.6, ZG + 0.1), (1.1, -2.2, ZB - 1.7)], 0.25)
    # skids: one a round pipe, one a flat bent strip with a welded-on splint
    pipe(p, "Secondary", [(3.0, -3.8, -5.45), (3.05, 2.8, -5.55), (3.05, 3.9, -5.2), (3.05, 4.5, -4.5)], 0.36, 10)
    strap(
        p,
        [(-3.0, -4.3, -5.0), (-3.0, -3.4, -5.6), (-3.05, 2.6, -5.6), (-3.0, 3.7, -5.3), (-2.9, 4.2, -4.6)],
        0.75,
        (1, 0, 0),
        "Primary",
        0.34,
    )
    for s, ys in ((1, (-2.3, 1.9)), (-1, (-2.0, 1.5))):
        for k, y in enumerate(ys):
            pipe(
                p,
                "Hardware" if (k + (s > 0)) % 2 else "Red",
                [(s * 1.4, y * 0.8, ZB - 1.6), (s * 2.55, y, -3.9), (s * 3.0, y + 0.15 * s, -5.45)],
                0.3,
                8,
            )
            wire(p, (s * 2.98, y - 0.35, -5.55), (s * 2.98, y + 0.45, -5.55), 0.47, 3, 0.11)
    strap(p, [(-3.05, -0.7, -5.3), (-3.05, 1.0, -5.3)], 0.5, (1, 0, 0), "Accent", 0.22)
    # rotor: three blades that do not match, one spliced
    q = b.node("fan", (0, 0, ZR))
    spun(q, "Hardware", (0, 0, -0.3), (0, 0, 0.55), [(0, 0.7), (0.2, 1.05), (0.7, 1.0), (1, 0.5)], 16)
    spun(q, "Hardware", (0, 0, 0.5), (0, 0, 1.0), [(0, 0.38), (0.7, 0.38), (1, 0.2)], 6)
    for k, (L, w0, w1) in enumerate(((4.9, 1.0, 1.75), (4.7, 1.4, 1.5), (4.85, 0.9, 1.9))):
        m = Matrix.Rotation(math.radians(k * 120 + 20), 4, "Z") @ Matrix.Rotation(0.14, 4, "X")
        q.slab(
            "Hardware",
            m @ Matrix.Translation((0, 0, -0.1)),
            [
                (0.7, -w0 / 2),
                (L - 0.4, -w1 / 2),
                (L, -w1 * 0.2),
                (L - 0.15, w1 / 2),
                (L * 0.6, w1 * 0.36),
                (L * 0.54, w1 * 0.5),
                (0.7, w0 / 2),
            ],
            0.22,
            0.05,
        )
        q.slab(
            "Hardware",
            m @ Matrix.Translation((L * (0.45 + 0.1 * k), 0, 0.08)) @ Matrix.Rotation(0.3 - 0.25 * k, 4, "Z"),
            box(-0.55, -w1 * 0.55, 0.55, w1 * 0.55, 0.15),
            0.16,
            0.04,
        )
    balance(b, "fan")
    chips(p, 16, 3, "Primary", 0.7)
    chips(p, 14, 5, "Secondary", 0.7)
    chips(p, 8, 6, "Accent", 0.6)
    junk_look(b)
    return b
