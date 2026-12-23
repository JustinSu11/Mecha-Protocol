"""RepairBeam of grade 4, Riot: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0.4, 10, 0.6)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    # Tier 4 Riot repair beam: a tapering nozzle held by three curved striped fingers, a big hose reel at the back, a caged tank below, a gauge
    b = Remake("RiotRepairBeam", (8, 20, 8), COL, MESHES)
    p = b.main

    def beam(ch, x0, x1, z0, z1, y0, y1, c=0.3):
        o = [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)]
        p.loft(ch, F, [[(x, y0, z) for x, z in o], [(x, y1, z) for x, z in o]], True)

    NX, NZ = 0.4, 0.6
    N = lambda y: V3(NX, y, NZ)

    def turn(ch, y0, y1, prof, n=20):
        spun(p, ch, N(y0), N(y1), prof, n)

    # ---- the nozzle: black handle, white sleeve, a steel tip that tapers, dark mouth with a bright rim
    turn("Hardware", -2.6, 5.0, [(0, 1.0), (1, 0.95)])
    turn("Primary", -1.9, 2.8, [(0, 1.05), (0.06, 1.45), (0.94, 1.45), (1, 1.05)])
    turn("Secondary", -0.5, 1.4, [(0, 1.45), (0.1, 1.6), (0.9, 1.6), (1, 1.45)])
    turn("Accent", 2.9, 3.5, [(0, 1.0), (0.2, 1.3), (0.8, 1.3), (1, 1.0)])
    turn("Secondary", 3.6, 5.6, [(0, 1.3), (0.15, 1.5), (0.75, 1.3), (1, 1.0)])
    turn("Detail", 5.5, 8.2, [(0, 1.05), (1, 0.55)])
    for y in (5.9, 6.6, 7.3):
        turn(
            "Hardware",
            y,
            y + 0.3,
            [(0, 1.05 - (y - 5.5) * 0.17), (0.3, 1.17 - (y - 5.5) * 0.18), (0.7, 1.15 - (y - 5.5) * 0.18), (1, 0.95 - (y - 5.5) * 0.17)],
        )
    turn("Detail", 8.1, 9.0, [(0, 0.5), (0.2, 0.72), (0.85, 0.66), (1, 0.5), (0.99, 0.34), (0.5, 0.3)])
    turn("Hardware", 8.3, 8.75, [(0, 0.36), (1, 0.3)], 14)
    # ---- three curved fingers, like a welding torch: hinged at the collar, striped, pads that close round the tip
    for k, a in enumerate((math.pi / 2, math.pi / 2 + TAU / 3, math.pi / 2 - TAU / 3)):
        e = V3(math.cos(a), 0, math.sin(a))
        t = V3(-math.sin(a), 0, math.cos(a))
        at = lambda y, r: N(y) + e * r
        pts = [at(3.9, 1.3), at(4.9, 2.6), at(6.7, 3.0), at(8.5, 2.55), at(9.6, 1.45)]
        rambar(p, pts, 0.34, (1,))
        spun(p, "Detail", at(4.0, 1.55) - t * 0.65, at(4.0, 1.55) + t * 0.65, [(0, 0.34), (0.15, 0.46), (0.85, 0.46), (1, 0.34)], 12)
        spun(p, "Accent", at(9.55, 1.55), at(9.6, 0.95), [(0, 0.48), (0.6, 0.48), (1, 0.3)], 10)
        pipe(p, "Detail", [at(2.6, 1.4), at(3.6, 2.15), at(4.85, 2.45)], 0.2, 8, 1)
    # ---- hose reel: axle across, two open spoked cheeks, a thick coiled yellow hose
    RY, RZ, RR = -6.4, 0.55, 3.0
    spun(p, "Hardware", (-1.5, RY, RZ), (2.9, RY, RZ), [(0, 0.9), (1, 0.9)], 18)
    for k, R in enumerate((1.35, 1.95, 2.5)):
        coil(p, "Accent" if k == 2 else "Hardware", (-0.5 + 0.12 * k, RY, RZ), (2.0 - 0.12 * k, RY, RZ), R, 4, 0.34, 7, 16, k * 1.7)
    for x, s in ((-0.95, -1), (2.45, 1)):
        m = lambda a, r: V3(x, RY + math.cos(a) * r, RZ + math.sin(a) * r)
        pipe(p, "Secondary", [m(TAU * i / 28, RR) for i in range(29)], 0.34, 10, 1)
        for i in range(6):
            a = TAU * i / 6 + 0.5
            pipe(p, "Secondary", [m(a, 0.8), m(a, RR)], 0.26, 8, 1)
            spun(p, "Detail", m(a, RR) + V3(s * 0.2, 0, 0), m(a, RR) + V3(s * 0.46, 0, 0), [(0, 0.27), (0.7, 0.27), (1, 0.16)], 6)
        spun(p, "Primary", (x - s * 0.25, RY, RZ), (x + s * 0.45, RY, RZ), [(0, 1.25), (0.7, 1.25), (1, 0.9)], 8)
        spun(p, "Accent", (x + s * 0.45, RY, RZ), (x + s * 0.75, RY, RZ), [(0, 0.5), (0.6, 0.5), (1, 0.25)], 8)
    # guard bar over the reel, striped
    for x in (-1.3, 2.9):
        rambar(p, [(x, -3.2, 1.2), (x, -4.6, 3.55), (x, -8.2, 3.55), (x, -9.55, 1.4), (x, -8.6, -2.3)], 0.24, (1,))
    for y in (-4.6, -8.2):
        pipe(p, "Hardware", [(-1.3, y, 3.55), (2.9, y, 3.55)], 0.24, 8, 1)
    shield(p, face((0.8, -6.4, 3.62), Y, X, Z), 2.8, 2.6, "Secondary", "Primary", 0.16, False, False)
    # the hose from the reel into the handle
    pipe(p, "Accent", [(0.6, -5.6, 3.0), (0.5, -4.0, 3.0), (NX, -3.1, 1.6), (NX, -2.4, NZ)], 0.38, 10, 5)
    spun(p, "Detail", (NX, -3.0, NZ), (NX, -2.3, NZ), [(0, 0.6), (0.2, 0.95), (0.8, 0.95), (1, 0.8)], 6)
    # ---- tank below, white with yellow bands, in a mesh cage
    spun(p, "Secondary", (NX, -3.0, -2.3), (NX, 3.4, -2.3), [(0, 0.5), (0.04, 1.05), (0.1, 1.28), (0.9, 1.28), (0.96, 1.05), (1, 0.5)], 24)
    for y in (-2.0, 2.0):
        spun(p, "Accent", (NX, y, -2.3), (NX, y + 0.55, -2.3), [(0, 1.28), (0.2, 1.42), (0.8, 1.42), (1, 1.28)], 24)
    spun(p, "Detail", (NX, 3.35, -2.3), (NX, 4.0, -2.3), [(0, 0.5), (0.4, 0.62), (0.7, 0.4), (1, 0.4)], 12)
    pipe(p, "Detail", [(NX, 3.9, -2.3), (NX, 4.5, -1.8), (NX, 4.3, -0.5)], 0.26, 8, 4)
    cage(p, face((NX + 1.25, 0.3, -2.3), Y, Z, X), 5.6, 2.2, 0.5, 0.8, 0.09, 0.18)
    cage(p, face((NX, 0.3, -3.45), Y, X, (0, 0, -1)), 5.6, 2.2, 0.25, 0.8, 0.09, 0.16)
    for y in (-2.6, 2.9):
        beam("Primary", NX - 0.6, NX + 0.6, -1.4, -0.2, y - 0.35, y + 0.35, 0.15)
    # ---- gauge on the outer side, shield plate beside the handle
    beam("Hardware", NX + 0.6, NX + 1.75, -0.35, 1.55, -2.0, -0.3, 0.25)

    def dial(f, r):
        o = f @ Vector((0, 0, 0))
        n = (f.to_3x3() @ Vector(Z)).normalized()
        spun(
            p,
            "Detail",
            o - n * 0.2,
            o + n * r * 0.55,
            [(0, r), (0.5, r * 1.08), (0.85, r * 1.08), (1, r * 0.94), (0.99, r * 0.84), (0.8, r * 0.82)],
            24,
        )
        spun(p, "Secondary", o, o + n * r * 0.42, [(0, r * 0.84), (1, r * 0.84)], 24)
        for i in range(7):
            m = f @ Matrix.Rotation(-0.7 + (math.pi + 1.4) * i / 6, 4, "Z") @ Matrix.Translation((r * 0.64, 0, r * 0.42))
            p.slab("Hardware", m, box(-r * 0.12, -r * 0.04, r * 0.12, r * 0.04), r * 0.06, 0.005)
        p.slab(
            "Accent",
            f @ Matrix.Rotation(0.7, 4, "Z") @ Matrix.Translation((0, 0, r * 0.45)),
            [(-r * 0.2, -r * 0.1), (r * 0.66, -r * 0.03), (r * 0.66, r * 0.03), (-r * 0.2, r * 0.1)],
            r * 0.07,
            0.005,
        )
        spun(p, "Hardware", o + n * r * 0.42, o + n * r * 0.6, [(0, r * 0.14), (1, r * 0.11)], 10)

    dial(face((NX + 1.95, -1.15, 0.6), Y, Z, X), 0.9)
    shield(p, face((NX + 1.65, 1.35, 0.5), Y, Z, X), 2.9, 2.1, "Secondary", "Primary", 0.28, False, True)
    beam("Hardware", NX + 1.0, NX + 1.65, 0.1, 1.0, 0.5, 2.2, 0.15)
    # ---- spine that carries reel, handle and tank
    beam("Primary", -1.2, 0.0, -1.9, 0.5, -5.2, 1.0, 0.3)
    beam("Primary", -1.0, 1.8, -1.45, -0.55, -4.6, -1.0, 0.25)
    edge(p, face((1.82, -3.2, -1.0), Y, Z, X), 2.6, 0.7)
    for y in (-4.4, -1.4):
        lug(p, (-0.4, y, -0.6), (NX, y, 0.4), 0.55)
    # ---- bearing on the mech side, at the reel axle
    lug(p, (-3.6, RY, RZ), (-1.7, RY, RZ), 2.1)
    spun(p, "Primary", (-2.1, RY, RZ), (-1.3, RY, RZ), [(0, 1.6), (0.4, 1.8), (1, 1.8)], 8)
    for i in range(8):
        a = TAU * i / 8
        q_ = V3(-2.1, RY + math.cos(a) * 1.45, RZ + math.sin(a) * 1.45)
        spun(p, "Detail", q_, q_ - V3(0.3, 0, 0), [(0, 0.24), (0.7, 0.24), (1, 0.15)], 6)
    chips(p, 12, 4, "Secondary", 0.35)
    look(b, **LOOK)
    return b
