"""RepairBeam of grade 1, Junk: it looks like the name of its grade, with no theme and no effect."""

from kit.tier_junk import *  # noqa: F403

GRADE = "Junk"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 9.9, 0.9)
MESHES = meshes()
MESHES.pop("Glow", None)
# How many triangles the model has that every mech carries.
PLAIN = 9000


def build():
    b = Remake("JunkRepairBeam", (8, 20, 8), JUNK, MESHES)
    p = b.main
    NZ = 0.9  # nozzle axis
    A = lambda y: V((0, y, NZ))
    e = lambda d: V((math.cos(math.radians(d)), 0, math.sin(math.radians(d))))

    def side(x, y, z, s=1):
        return face((x, y, z), (0, 1, 0), (0, 0, 1), (s, 0, 0))

    def shell_(a0, a1, y0, y1, r0, r1, cz=NZ):  # curved sheet round the y direction
        def P(u, v):
            a = math.radians(a1 + (a0 - a1) * u)
            r = r0 + (r1 - r0) * v + 0.04 * math.sin(u * 8 + v * 7)
            return (math.cos(a) * r, y0 + (y1 - y0) * v, cz + math.sin(a) * r)

        return P

    # the torch body: a dark pipe in torn covers
    spun(p, "Hardware", A(-3.2), A(4.0), [(0, 0.9), (0.08, 1.15), (0.92, 1.15), (1, 0.9)], 18)
    for y in (0.1, 0.9, 1.7):
        spun(p, "Detail", A(y), A(y + 0.35), ring(1.0, 1.4, 0.35, 0.08), 18)
    torn(p, "Primary", shell_(-50, 130, -3.0, -0.1, 1.65, 1.62), 10, 7, 0.26, holes=[(0.45, 0.5, 0.13)], jag=0.45, seed=3)
    torn(p, "Secondary", shell_(-40, 145, 2.3, 4.1, 1.72, 1.55), 9, 5, 0.26, jag=0.5, seed=4)
    torn(p, "Accent", shell_(160, 300, -2.0, 3.0, 1.6, 1.6), 9, 9, 0.26, holes=[(0.5, 0.7, 0.14)], jag=0.5, seed=5)
    for y in (-2.9, 2.4):
        weld(
            p,
            [
                V((math.cos(math.radians(d)) * 1.76, y + 0.1 * math.sin(d / 30), NZ + math.sin(math.radians(d)) * 1.76))
                for d in range(-35, 131, 33)
            ],
            0.15,
        )
    patch(p, "Accent", face((1.25, -1.2, NZ + 1.3), (0, 1, 0), (-1, 0, 1), (1, 0, 1)), 1.8, 1.4, 7, 0.25)
    coil(p, "Accent", A(0.3), A(2.3), 1.55, 4, 0.14)
    # the nozzle: three lengths of scrap pipe, each thinner, and a yellow tip
    spun(p, "Primary", A(3.8), A(5.7), [(0, 1.5), (0.12, 1.62), (0.3, 1.3), (1, 1.05)], 18)
    spun(p, "Hardware", A(5.6), A(7.3), [(0, 1.0), (0.1, 1.08), (1, 0.78)], 16)
    spun(p, "Secondary", A(7.2), A(8.3), [(0, 0.9), (0.15, 0.92), (1, 0.66)], 14)
    spun(p, "Accent", A(8.2), A(9.45), [(0, 0.72), (0.3, 0.72), (1, 0.45)], 14)
    spun(p, "Hardware", A(9.0), A(9.5), ring(0.2, 0.4, 0.5, 0.08), 12)
    for y, r in ((5.55, 1.2), (7.2, 0.95)):
        spun(p, "Detail", A(y), A(y + 0.4), ring(r - 0.35, r, 0.4, 0.08), 14)
    wire(p, A(6.0), A(6.8), 1.05, 5, 0.12)
    # three curved fingers round the nozzle, no two alike
    for k, (d, ch, w) in enumerate(((90, "Accent", 0.85), (212, "Primary", 1.0), (328, "Secondary", 0.9))):
        at = lambda y, r: e(d) * r + A(y)
        pts = [at(4.2, 1.6), at(5.5, 2.55 + 0.1 * k), at(7.2, 2.75), at(8.7, 2.2), at(9.75, 1.15)]
        p.bent(ch, pts, [w, w * 1.05, w, w * 0.75, w * 0.4], 0.46, e(d + 90))
        for y, r in ((4.4, 1.9), (7.2, 3.02)):
            spun(p, "Detail", at(y, r - 0.35), at(y, r + 0.08), [(0, 0.3), (0.8, 0.3), (1, 0.2)], 6)
        weld(p, [at(4.3, 1.75) + e(d + 90) * s for s in (-0.5, 0, 0.5)], 0.16)
    wire(p, e(212) * 2.72 + A(6.2), e(212) * 2.8 + A(7.0), 0.55, 4, 0.1)
    # two feed pipes from the reel end to the nozzle
    pipe(p, "Red", [(0.75, -3.6, NZ + 1.7), (0.8, 0, NZ + 2.0), (0.7, 3.6, NZ + 1.9), (0.35, 5.2, NZ + 1.0)], 0.22, 7)
    pipe(p, "Detail", [(-0.8, -3.0, NZ + 1.6), (-1.0, 0.5, NZ + 2.1), (-0.8, 3.9, NZ + 1.85), (-0.3, 5.6, NZ + 0.9)], 0.18, 7)
    for y, x in ((1.0, 0.8), (1.0, -0.95)):
        spun(p, "Hardware", (x, y, NZ + 2.0), (x, y + 0.7, NZ + 2.0), [(0, 0.35), (0.2, 0.45), (0.8, 0.45), (1, 0.35)], 8)
    # valve wheel
    spun(p, "Detail", (0, 3.0, NZ + 1.4), (0, 3.0, 3.35), [(0, 0.24), (1, 0.2)], 8)
    pipe(p, "Red", [(math.cos(TAU * i / 12) * 0.75, 3.0 + math.sin(TAU * i / 12) * 0.75, 3.35) for i in range(13)], 0.17, 6, 1)
    for i in range(3):
        pipe(p, "Red", [(0, 3.0, 3.35), (math.cos(TAU * i / 3) * 0.75, 3.0 + math.sin(TAU * i / 3) * 0.75, 3.35)], 0.11, 5, 1)
    # gauges: one on the outer side, a cracked smaller one on top
    gauge(p, side(2.3, 1.2, NZ + 0.1), 1.05, "Accent", "Detail", 1.9)
    pipe(p, "Hardware", [(2.2, 1.2, NZ + 0.1), (1.0, 1.2, NZ)], 0.35, 8, 1)
    gauge(p, face((0, -1.2, 3.2), (0, 1, 0), (1, 0, 0), (0, 0, 1)), 0.65, "Secondary", "Detail", 0.3)
    pipe(p, "Hardware", [(0, -1.2, 3.1), (0, -1.2, NZ + 1.0)], 0.25, 7, 1)
    # hose reel at the back: two torn wheels that do not match, hose wound in loose layers
    RY, RZ = -6.3, 0.4
    C = lambda x: V((x, RY, RZ))

    def disc(x, r0, r1):
        def P(u, v):
            a = -TAU * u
            r = r0 + (r1 - r0) * v
            return (x + 0.05 * math.sin(u * 19), RY + math.cos(a) * r, RZ + math.sin(a) * r)

        return P

    for x, ch, seed in ((2.6, "Primary", 11), (-1.35, "Accent", 12)):
        torn(p, ch, disc(x, 2.55, 3.45), 34, 2, 0.36, jag=0.3, seed=seed)
        for k in range(4):
            a = math.radians(45 + 90 * k + seed * 3)
            strap(
                p,
                [C(x), C(x) + V((0, math.cos(a), math.sin(a))) * 2.85],
                0.6,
                (0, -math.sin(a), math.cos(a)),
                "Hardware" if (k + seed) % 2 else "Red",
                0.3,
            )
    spun(p, "Hardware", C(-1.6), C(3.0), [(0, 0.5), (0.05, 0.75), (0.95, 0.75), (1, 0.5)], 12)
    spun(p, "Hardware", C(-1.2), C(2.4), [(0, 1.4), (1, 1.4)], 18)
    spun(p, "Detail", C(2.75), C(3.4), [(0, 0.9), (0.6, 0.9), (1, 0.5)], 8)
    for k, (R_, x0, n) in enumerate(((1.95, -0.95, 5), (2.5, -0.55, 3.6))):
        m = int(n * 16)
        pipe(
            p,
            "Secondary" if k == 0 else "Hardware",
            [V((x0 + (2.9 - 0.7 * k) * i / m, RY + math.cos(TAU * i / 16) * R_, RZ + math.sin(TAU * i / 16) * R_)) for i in range(m + 1)],
            0.37,
            8,
            1,
        )
    pipe(p, "Detail", [C(3.2), V((3.35, RY - 0.4, RZ + 1.4)), V((3.4, RY - 1.5, RZ + 1.6))], 0.2, 6, 1)
    spun(p, "Primary", (2.9, RY - 1.5, RZ + 1.6), (3.95, RY - 1.5, RZ + 1.6), [(0, 0.3), (0.2, 0.38), (0.85, 0.38), (1, 0.25)], 8)
    braid(p, [V((1.0, RY + 1.0, RZ + 2.3)), V((1.6, -4.0, 3.4)), V((1.2, -2.8, 3.0)), V((0.5, -2.6, NZ + 1.2))], 0.34)
    # tank below, dented, with mismatched bands
    TZ = -2.55
    T = lambda y: V((0.25, y, TZ))
    spun(
        p,
        "Secondary",
        T(-3.4),
        T(3.9),
        [(0, 0.5), (0.05, 1.05), (0.12, 1.3), (0.45, 1.3), (0.52, 1.15), (0.6, 1.3), (0.9, 1.3), (0.96, 1.0), (1, 0.4)],
        18,
    )
    for y, ch in ((-2.2, "Hardware"), (2.2, "Primary")):
        spun(p, ch, T(y), T(y + 0.7), ring(1.1, 1.45, 0.7, 0.1), 18)
        strap(p, [V((-1.15, y + 0.35, TZ + 0.8)), V((-1.25, y + 0.35, -0.7)), V((-0.7, y + 0.35, 0.1))], 0.65, (0, 1, 0), "Hardware", 0.26)
    patch(p, "Accent", side(1.65, 0.1, TZ), 2.2, 1.7, 21, -0.2)
    for k, (d, y) in enumerate(((-30, -1.0), (30, 2.9), (-80, 1.0), (-110, -2.4))):
        rust(p, shell_(d - 28, d + 28, y - 0.8, y + 0.8, 1.34, 1.34, TZ), 0.5, 0.5, 0.3, 0.3, k, lift=0.14)
    spun(p, "Detail", T(3.8), T(4.5), [(0, 0.45), (0.7, 0.45), (1, 0.3)], 8)
    braid(p, [T(4.4), V((0.3, 5.3, -2.0)), V((0.2, 5.2, -0.9)), A(4.4)], 0.27)
    braid(p, [T(-3.3), V((0.4, -3.9, -3.3)), V((1.6, -4.6, -3.0)), C(1.8) + V((0, 0.9, -2.4))], 0.25)
    # frame under the reel and the bearing to the mech
    for x in (-0.9, 2.1):
        strap(p, [V((x, RY - 1.8, -3.0)), V((x, RY + 0.4, -3.3)), V((x, -2.6, -2.6))], 0.55, (1, 0, 0), "Red", 0.3)
        strap(p, [V((x, RY - 1.8, -3.0)), V((x, RY, RZ))], 0.5, (1, 0, 0), "Hardware", 0.24)
    strap(p, [V((2.95, RY - 1.7, -2.4)), V((2.95, RY, RZ))], 0.55, (0, 1, 0), "Secondary", 0.24)
    lug(p, (-3.6, -2.0, 0), (-1.7, -2.0, 0), 2.0)
    pipe(p, "Hardware", [(-2.2, -2.0, 0), (-1.0, -2.0, NZ)], 0.9, 9, 1)
    pipe(p, "Hardware", [(-2.2, -2.6, -0.4), (-1.9, -5.0, 0.2), (-1.0, RY, RZ)], 0.5, 8)
    p.piston((-2.6, -1.0, -1.0), (-0.7, 1.6, -1.6), 0.36)
    for k, (y, z) in enumerate(((-2.2, 0.2), (3.2, 1.6))):
        rust(p, shell_(-20, 70, y - 0.7, y + 0.7, 1.76, 1.76), 0.5, 0.5, 0.3, 0.3, 30 + k, lift=0.16)
    for k, d in enumerate((30, 150, 265)):
        rust(p, disc(2.82, 2.55, 3.45), d / 360, 0.5, 0.07, 0.4, 40 + k, lift=0.16)
    chips(p, 18, 3, "Primary", 0.6)
    chips(p, 18, 5, "Secondary", 0.6)
    chips(p, 10, 6, "Accent", 0.5)
    junk_look(b)
    return b
