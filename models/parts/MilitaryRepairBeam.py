"""RepairBeam of grade 5, Military: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_military import *  # noqa: F403

GRADE = "Military"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0.4, 10, 0.5)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    # Military repair beam: a nozzle held by three curved fingers, a pump box with a gauge, a hose reel at the back, a tank below. Mech at -x
    b = Remake("MilitaryRepairBeam", (8, 20, 8), dict(COL), MESHES)
    p = b.main
    NX, NZ = 0.4, 0.5  # the nozzle's axis
    A = V(NX, 0, NZ)

    def beam(ch, y0, y1, x0, x1, z0, z1, c=0.25, e=0.14):
        p.loft(
            ch,
            F,
            [[(x, y, z) for x, z in box(x0 + i, z0 + i, x1 - i, z1 - i, c)] for y, i in ((y0, e), (y0 + e, 0), (y1 - e, 0), (y1, e))],
            True,
        )

    def tubey(ch, x, z, prof, sides=16):
        spun(p, ch, (x, prof[0][0], z), (x, prof[-1][0], z), [((y - prof[0][0]) / (prof[-1][0] - prof[0][0]), r) for y, r in prof], sides)

    # ---- the pump box: a dark core in olive faceted plates
    beam("Hardware", -3.3, 1.7, -1.25, 1.95, -1.25, 1.95, 0.6)
    for s in (-1, 1):
        f = FR((NX + s * 1.6, -0.85, 0.35), (s, 0, 0), Z)
        plate(p, f, 4.4, 2.5, "Primary", 0.3, 0.55, False, False)
        for u in (-1.8, 1.8):
            row(p, f, (u, -0.65), (u, 0.65), 0.3, 3, 0.15)
        p.slab("Secondary", f @ Matrix.Translation((0, 0, 0.28)), box(-1.42, -1.0, 1.42, 1.0, 0.28), 0.14, 0.05)
        stencil(p, f @ Matrix.Translation((0, 0, 0.28)), "05", 1.62, 0.14)
        for u in (-1.2, 1.2):
            latch(p, FR((NX + s * 1.58, -0.85 + u, 1.75), (s, 0, 0), Z), 0.5)
    ribbed(p, FR((NX, -0.85, 1.95), Z, Y), 2.3, 3.9, "Secondary", 0.4, 3)
    # front face and the collar that carries the fingers
    p.slab("Primary", FR((NX, 1.6, NZ - 0.15), Y, Z), box(-1.8, -1.75, 1.8, 1.75, 0.7), 0.55, 0.2)
    for s in (-1, 1):
        row(p, FR((NX + s * 1.4, 2.15, NZ - 0.15), Y, Z), (0, -0.9), (0, 0.9), 0, 3, 0.15)
    tubey("Secondary", NX, NZ, [(2.1, 1.5), (2.3, 1.65), (3.5, 1.65), (3.7, 1.45)], 16)
    boltring(p, (NX, 3.72, NZ), X, Z, 1.25, 8, 0.16)
    # ---- the nozzle: tapering, ribbed, with a bright tip
    tubey("Hardware", NX, NZ, [(3.6, 1.1), (4.2, 1.05), (4.6, 0.8)], 18)
    tubey("Detail", NX, NZ, [(4.4, 0.9), (7.6, 0.5), (8.0, 0.45)], 20)
    for y, r in ((4.8, 0.95), (5.4, 0.88), (6.0, 0.8)):
        tubey("Secondary", NX, NZ, [(y, r - 0.12), (y + 0.06, r), (y + 0.3, r - 0.03), (y + 0.36, r - 0.17)], 18)
    tubey("Accent", NX, NZ, [(6.9, 0.62), (6.95, 0.74), (7.55, 0.66), (7.6, 0.52)], 20)
    tubey("Detail", NX, NZ, [(7.9, 0.55), (8.1, 0.66), (8.7, 0.58), (8.9, 0.42)], 18)
    tubey("Hardware", NX, NZ, [(8.85, 0.3), (9.0, 0.24)], 12)

    # ---- three curved fingers around the tip, like a welding torch's cradle
    def finger(a):
        e, t = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a))
        path = [
            (3.0, 1.55, 0.6, 0.65),
            (4.4, 2.45, 0.58, 0.6),
            (6.0, 2.85, 0.52, 0.55),
            (7.8, 2.6, 0.46, 0.5),
            (9.1, 1.85, 0.38, 0.42),
            (9.85, 1.05, 0.28, 0.3),
        ]

        def sec(y, r, w, th, ch_w=1.0, lift=0.0):
            c = 0.1
            return [
                tuple(A + e * (r + lift + d) + t * u * ch_w + V(0, y, 0))
                for u, d in (
                    (-w + c, -th / 2),
                    (w - c, -th / 2),
                    (w, -th / 2 + c),
                    (w, th / 2 - c),
                    (w - c, th / 2),
                    (-w + c, th / 2),
                    (-w, th / 2 - c),
                    (-w, -th / 2 + c),
                )
            ]

        p.loft("Primary", F, [sec(*q) for q in path], True)
        p.loft("Secondary", F, [sec(y, r, w, 0.42, 0.55, th / 2 + 0.06) for y, r, w, th in path[1:4]], True)
        tip = A + e * 1.05 + V(0, 9.85, 0)
        spun(p, "Detail", tip + e * 0.2 - V(0, 0.2, 0), tip - e * 0.45 + V(0, 0.12, 0), [(0, 0.36), (0.6, 0.3), (1, 0.12)], 10)
        for y, r, w, th in (path[0], path[3]):
            c = A + e * r + V(0, y, 0)
            spun(p, "Detail", c - t * (w + 0.14), c + t * (w + 0.14), [(0, 0.24), (0.15, 0.32), (0.85, 0.32), (1, 0.24)], 10)
        p.piston(A + e * 1.45 + V(0, 3.4, 0), A + e * 2.55 + V(0, 5.2, 0), 0.24, 0.5)

    for a in (90, 215, 325):
        finger(math.radians(a))
    # ---- the gauge on top, turned to the outside
    GN = V(0.55, 0, 0.83).normalized()
    G = V(1.45, 0.2, 2.75)
    spun(p, "Hardware", G - GN * 0.7, G - GN * 0.1, [(0, 0.5), (1, 0.6)], 12)
    spun(p, "Detail", G - GN * 0.2, G + GN * 0.3, [(0, 0.82), (0.5, 0.98), (1, 0.9)], 20)
    spun(p, "Accent", G + GN * 0.22, G + GN * 0.36, [(0, 0.76), (1, 0.74)], 20)
    gf = FR(G + GN * 0.36, GN, Y)
    p.slab("Hardware", gf @ Matrix.Rotation(-0.7, 4, "Z"), [(-0.12, -0.16), (0.14, -0.1), (0.04, 0.68), (-0.04, 0.68)], 0.08, 0.01)
    spun(p, "Detail", G + GN * 0.36, G + GN * 0.52, [(0, 0.15), (1, 0.1)], 8)
    # ---- the hose reel at the back: two spoked olive flanges, coiled black hose, a crank
    RC = V(0, -6.5, 0.75)
    RR = 3.0

    def rp(x, a, r):
        return V(x, RC.y + math.cos(a) * r, RC.z + math.sin(a) * r)

    for x0 in (-0.95, 2.15):

        def sec(a):
            return [
                tuple(rp(x, a, r))
                for x, r in (
                    (x0 + 0.1, RR - 0.65),
                    (x0 + 0.5, RR - 0.65),
                    (x0 + 0.6, RR - 0.5),
                    (x0 + 0.6, RR - 0.15),
                    (x0 + 0.5, RR),
                    (x0 + 0.1, RR),
                    (x0, RR - 0.15),
                    (x0, RR - 0.5),
                )
            ]

        for k in range(8):
            p.loft("Primary", F, [sec(TAU * (k + i / 2) / 8 + (0.012 if i == 0 else -0.012 if i == 2 else 0)) for i in range(3)], True)
        for i in range(6):
            a = TAU * i / 6 + 0.5
            p.slab(
                "Primary",
                frame((x0 + 0.1, RC.y, RC.z), (0, math.cos(a), math.sin(a)), (0, -math.sin(a), math.cos(a))),
                box(0.6, -0.32, RR - 0.4, 0.32, 0.08),
                0.3,
                0.07,
            )
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        flush(p, FR(rp(2.65, a, RR - 0.3), X, Z), 0, 0, 0, 0.16)
    spun(p, "Secondary", (-1.0, RC.y, RC.z), (2.6, RC.y, RC.z), [(0, 1.25), (1, 1.25)], 16)
    for R, turns, ph in ((2.05, 3.4, 0.0), (1.5, 3.4, 1.0)):
        coil(p, "Hardware", (-0.3, RC.y, RC.z), (1.95, RC.y, RC.z), R, turns, 0.36, 8, 14, ph)
    spun(p, "Detail", (2.5, RC.y, RC.z), (3.15, RC.y, RC.z), [(0, 0.95), (0.4, 0.95), (0.7, 0.65), (1, 0.55)], 14)
    pipe(p, "Detail", [(3.2, RC.y, RC.z), (3.45, RC.y - 0.8, RC.z - 0.8), (3.45, RC.y - 1.3, RC.z - 1.3)], 0.2, 8, 1)
    spun(p, "Accent", (3.0, RC.y - 1.3, RC.z - 1.3), (3.95, RC.y - 1.3, RC.z - 1.3), [(0, 0.3), (0.2, 0.38), (0.85, 0.38), (1, 0.28)], 14)
    # the frame that carries the reel
    beam("Hardware", -9.4, -2.0, -1.3, 0.1, -2.7, -1.7, 0.25)
    beam("Secondary", -3.1, -2.1, -1.2, 0, -2.0, -1.0, 0.2)
    beam("Secondary", -9.2, -3.4, -1.45, -0.95, -2.5, -1.0, 0.15)
    for y0, y1 in ((-9.6, -8.9), (-3.9, -3.2)):
        beam("Secondary", y0, y1, -1.5, 2.9, -3.0, -2.3, 0.2)
    p.slab("Primary", FR((-1.25, -6.3, 0.3), (-1, 0, 0), Z), box(-3.0, -2.0, 3.0, 2.0, 0.8), 0.4, 0.15)
    for s in (-1, 1):
        row(p, FR((-1.66, -6.3, 0.3), (-1, 0, 0), Z), (s * 2.55, -1.2), (s * 2.55, 1.2), 0, 3, 0.15)
    eye(p, (-1.2, -5.2, 2.55), Z, 0.6, Y)
    eye(p, (-1.2, -7.6, 2.55), Z, 0.6, Y)
    # the hose from the reel to the pump, over the top
    braid(p, [(0.9, -6.0, 2.95), (0.7, -4.9, 3.45), (0.2, -3.8, 2.9), (-0.4, -3.0, 1.9), (-0.4, -2.5, 1.5)], 0.34, "Hardware")
    # ---- the tank below
    TX, TZ = 0.7, -2.4
    tubey("Primary", TX, TZ, [(-2.9, 0.9), (-2.5, 1.32), (2.5, 1.32), (2.9, 0.9)], 16)
    for y in (-2.0, 1.55):
        tubey("Secondary", TX, TZ, [(y, 1.4), (y + 0.1, 1.58), (y + 0.6, 1.58), (y + 0.7, 1.4)], 20)
    for y in (-0.55, 0.05):
        tubey("Accent", TX, TZ, [(y, 1.36), (y + 0.06, 1.52), (y + 0.34, 1.52), (y + 0.4, 1.36)], 20)
    for y in (-1.65, 1.9):
        latch(p, FR((TX + 1.45, y, TZ), X, Z), 0.5)
    tubey("Detail", TX, TZ, [(2.8, 0.55), (3.2, 0.55), (3.45, 0.35)], 12)
    tubey("Hardware", TX, TZ, [(-3.3, 0.45), (-2.85, 0.7)], 12)
    braid(p, [(TX, 3.3, TZ), (TX, 4.1, TZ + 0.1), (NX + 0.2, 3.9, -1.5), (NX, 3.0, -0.9)], 0.24, "Hardware")
    chevrons(p, FR((TX, 0.1, TZ - 1.38), (0, 0, -1), X), 3, 0.9, -0.06)
    # ---- the bearing on the mech side
    lug(p, (-3.6, -1.0, -0.1), (-2.4, -1.0, -0.1), 1.7)
    spun(p, "Secondary", (-2.55, -1.0, -0.1), (-1.85, -1.0, -0.1), [(0, 2.0), (0.2, 2.2), (0.75, 2.2), (1, 2.0)], 8)
    boltring(p, (-2.57, -1.0, -0.1), Z, Y, 1.9, 8, 0.17, TAU / 16)
    spun(p, "Hardware", (-1.95, -1.0, -0.1), (-1.1, -1.0, -0.1), [(0, 1.5), (1, 1.3)], 16)
    look(b, Primary=(0.3, 0.5), Secondary=(0.3, 0.55), Accent=(0.1, 0.5), Detail=(0.85, 0.35), Hardware=(0.65, 0.45))
    return b
