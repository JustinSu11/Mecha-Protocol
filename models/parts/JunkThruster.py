"""Junk thruster. A dented barrel in torn sheets, patched and tied with wire. The mech is at +y, the flame goes to -y."""

from kit.tier_junk import *  # noqa: F403

GRADE = "Junk"
MESHES = meshes()
MESHES.pop("Glow")


# How many triangles the model has that every mech carries.
PLAIN = 11000


def build():
    b = Remake("JunkThruster", (12, 20, 12), JUNK, MESHES)
    junk_look(b)
    p = b.main
    e = lambda d: Vector((math.cos(math.radians(d)), 0, math.sin(math.radians(d))))
    at = lambda d, y, r: e(d) * r + Vector((0, y, 0))
    tan = lambda d: e(d + 90)

    def shell_(a0, a1, y0, y1, r0, r1, wob=0.05):  # curved sheet round the y axis, radius r0 at y0 to r1 at y1
        def P(u, v):
            a = math.radians(a0 + (a1 - a0) * u)
            r = r0 + (r1 - r0) * v + wob * math.sin(u * 8 + v * 7)
            return (math.cos(a) * r, y0 + (y1 - y0) * v, math.sin(a) * r)

        return P

    def out(d, y, r, up=(0, 1, 0)):
        return face(at(d, y, r), up, tan(d), e(d))

    # engine body: dark barrel with ribs, the guts
    spun(p, "Hardware", (0, -3.6, 0), (0, 8.2, 0), [(0, 3.3), (0.05, 2.7), (0.4, 2.7), (0.45, 3.1), (0.9, 3.0), (1, 2.6)], 28)
    for y in (-0.4, 0.7, 1.8, 2.9, 4.0):
        spun(p, "Detail", (0, y, 0), (0, y + 0.35, 0), ring(2.6, 3.15, 0.35, 0.08), 28)
    coil(p, "Accent", (0, -2.8, 3.25), (0, 4.6, 3.0), 0.35, 11, 0.1)
    for d, dy in ((70, 0), (112, 0.8), (205, -0.5)):
        braid(p, [at(d, -2.6, 3.0), at(d + 14, 0.4 + dy, 3.6), at(d - 8, 3.0, 3.5), at(d + 4, 6.6, 2.9)], 0.24)
    # collar: four sheets of three colours, one more is gone (the gap at the top)
    torn(
        p, "Secondary", shell_(-52, 50, -1.5, 6.4, 4.75, 4.35), 12, 12, 0.34, holes=[(0.32, 0.42, 0.2), (0.44, 0.6, 0.16)], jag=0.55, seed=2
    )
    torn(p, "Primary", shell_(132, 222, -1.9, 6.0, 4.6, 4.4), 10, 12, 0.34, holes=[(0.4, 0.72, 0.11)], jag=0.55, seed=3)
    torn(p, "Primary", shell_(224, 318, -1.3, 6.8, 5.05, 4.3), 10, 12, 0.34, jag=0.6, seed=4)
    torn(p, "Secondary", shell_(56, 90, -1.6, 2.0, 4.5, 4.45), 4, 6, 0.34, jag=0.6, seed=5)  # what is left of the lost plate
    torn(p, "Accent", shell_(98, 128, 2.2, 6.6, 4.3, 4.3), 4, 5, 0.3, jag=0.5, seed=6)

    def onshell(d, y, w, h, ch, seed, turn, r=4.72):
        patch(p, ch, out(d, y, r), w, h, seed, turn)

    onshell(10, 0.2, 3.6, 2.6, "Accent", 11, 0.22)
    onshell(177, 2.6, 3.2, 2.5, "Primary", 12, -0.2)
    onshell(272, 0.4, 3.4, 2.7, "Secondary", 13, 0.18)
    onshell(-30, 4.6, 2.2, 1.7, "Secondary", 14, -0.3)
    onshell(250, 4.6, 2.2, 1.7, "Accent", 15, 0.35)
    for k, (d, y, r) in enumerate(
        (
            (35, 3.6, 4.6),
            (-20, -1.6, 4.65),
            (150, -1.4, 4.7),
            (205, 4.2, 4.6),
            (245, -0.6, 4.62),
            (300, 3.4, 4.62),
            (20, 5.6, 4.55),
            (165, 4.8, 4.6),
        )
    ):
        rust(p, shell_(d - 20, d + 20, y - 1.2, y + 1.2, r, r), 0.5, 0.5, 0.26 + 0.08 * (k % 2), 0.32, k + 3, lift=0.22)
    for d, y in ((-38, -1.6), (-38, 5.4), (42, 5.4), (142, -2.0), (212, -2.0), (142, 5.0), (234, -1.2), (308, -1.2), (308, 5.8)):
        p.bolt(out(d, y, 4.66), 0, 0, 0, 0.27, "Detail")
    torn(p, "Accent", lambda u, v: tuple(at(62 + 34 * u, 1.2 + 4.6 * v, 4.5 + 1.1 * v * v)), 5, 6, 0.26, jag=0.6, seed=51)
    # clamp bands: one whole, one broken and tied with wire
    for y, a0, a1 in ((-1.0, 128, 410), (5.7, 140, 430)):
        torn(p, "Hardware", shell_(a0, a1, y - 0.45, y + 0.45, 4.95, 4.95, 0.04), 34, 2, 0.28, jag=0.12, seed=int(a0))
        for d in (a0 + 6, a1 - 6):
            spun(p, "Detail", at(d, y - 0.7, 5.1), at(d, y + 0.7, 5.1), [(0, 0.25), (0.15, 0.4), (0.85, 0.4), (1, 0.25)], 6)
    pipe(p, "Detail", [at(50, -1.0, 5.05), at(85, -0.7, 4.3), at(130, -1.1, 5.05)], 0.13, 6)
    wire(p, at(64, -0.8, 4.55), at(108, -0.85, 4.55), 0.5, 5, 0.11)
    weld(p, [at(52, y, 4.6 + 0.05 * math.sin(y * 3)) for y in (-2.4, 0.2, 2.8, 6.0)], 0.2)
    weld(p, [at(221 + 3 * math.sin(y * 2), y, 4.7) for y in (-2.2, 0.6, 3.0, 5.8)], 0.22)

    # nozzle: a dented drum cut open, rusty outside, dark inside
    def noz(u, v, k=0.0):
        a = u * TAU
        y = -9.9 + 6.4 * v
        r = 5.15 - 2.35 * v**0.8 + k
        dent = 0.45 * max(0, 1 - ((u - 0.62) / 0.09) ** 2) * (1 - v)
        return (math.cos(-a) * (r - dent), y, math.sin(-a) * (r - dent))

    torn(p, "Primary", noz, 40, 6, 0.3, jag=0.22, seed=9)
    tube(p, "Hardware", [(-9.6, 3.6), (-9.6, 4.6), (-7.0, 3.6), (-3.5, 2.6), (-2.8, 2.6), (-2.8, 1.9), (-4.4, 2.3)], 36)
    for i in range(10):  # inner petals, one missing
        d = i * 36 + 8
        if i != 3:
            p.bent(
                "Red" if i % 3 else "Detail",
                [at(d, -9.4 + 0.3 * (i % 2), 3.95), at(d, -7.0, 3.05), at(d, -4.4, 2.35)],
                [1.9, 1.6, 1.1],
                0.16,
                tan(d),
            )
    for y, r in ((-6.6, 2.65), (-5.0, 2.3)):
        tube(p, "Hardware", [(y, r - 0.3), (y, r), (y + 0.3, r), (y + 0.3, r - 0.3)], 36)
    spun(p, "Detail", (0, -5.4, 0), (0, -3.6, 0), [(0, 0.25), (0.3, 0.8), (1, 1.1)], 14)
    for i in range(3):
        pipe(p, "Hardware", [at(i * 120 + 90, -4.4, 0.5), at(i * 120 + 90, -4.2, 2.8)], 0.2, 6)
    # the rim: a rusty yellow hoop bent from two pieces, patched
    torn(p, "Accent", shell_(20, 215, -10.0, -8.9, 5.3, 4.95, 0.03), 22, 2, 0.4, jag=0.14, seed=10)
    torn(p, "Hardware", shell_(218, 376, -9.8, -8.8, 5.3, 4.95, 0.03), 18, 2, 0.4, jag=0.3, seed=16)
    for d in (30, 100, 170, 230, 300):
        p.bolt(out(d, -9.35, 5.4), 0, 0, 0, 0.24, "Detail")
    patch(p, "Secondary", out(48, -7.0, 4.25), 2.6, 2.0, 17, 0.2)
    patch(p, "Accent", out(190, -6.4, 4.05), 2.0, 1.7, 18, -0.3)
    patch(p, "Secondary", out(300, -7.0, 4.3), 2.8, 2.0, 19, -0.15)
    for k, d in enumerate((0, 100, 150, 260, 335)):
        rust(p, noz, ((-d) % 360) / 360, 0.45 + 0.1 * (k % 3), 0.045, 0.2, k + 20, lift=0.2)
    for d in (75, 165, 255, 345):
        strap(p, [at(d, -1.4, 4.7), at(d + 4, -3.8, 3.6), at(d, -6.4, 4.35)], 0.7, tan(d))
    # two side pipes that do not match: a piston on one side, a spliced exhaust pipe on the other
    p.piston(at(2, 7.6, 5.05), at(2, -4.6, 5.0), 0.6)
    wire(p, at(2, -0.2, 5.05), at(2, 1.8, 5.05), 0.72, 6, 0.13)
    spun(p, "Accent", at(2, 4.2, 5.04), at(2, 5.6, 5.05), [(0, 0.66), (0.1, 0.75), (0.9, 0.75), (1, 0.66)], 8)
    patch(p, "Secondary", out(-8, -5.8, 4.1), 2.8, 2.0, 61, 0.28)
    patch(p, "Accent", out(24, -7.6, 4.45), 1.9, 1.5, 62, -0.35)
    pipe(p, "Secondary", [at(180, 7.8, 3.6), at(180, 6.6, 5.0), at(180, 1.0, 5.0), at(182, -3.0, 4.9), at(180, -5.2, 3.6)], 0.6, 8)
    for y, ch in ((3.6, "Accent"), (-1.4, "Primary")):
        spun(p, ch, at(181, y, 5.0), at(181, y + 1.2, 5.0), [(0, 0.65), (0.1, 0.65), (0.15, 0.6), (1, 0.65)], 8)
    wire(p, at(178, -1.0, 4.65), at(178, 0.8, 4.65), 0.65, 6, 0.11)
    for d in (2, 180):
        for y in (6.8, -3.8):
            p.slab("Hardware", out(d, y, 4.35), box(-0.7, -0.6, 0.7, 0.6, 0.2), 0.8, 0.15)
    # mount plate: a scrap of yellow and blue sheet on a dark frame
    p.slab("Hardware", frame((0, 9.1, 0), (1, 0, 0), (0, 0, 1)), box(-4.4, -4.4, 4.4, 4.4, 1.4), 0.9, 0.2)
    p.slab("Hardware", frame((0, 8.6, 0), (1, 0, 0), (0, 0, 1)), box(-3.4, -3.4, 3.4, 3.4, 1.0), 0.9, 0.2)
    mf = face((0, 8.0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))
    torn(p, "Accent", flat_(mf @ Matrix.Translation((-2.3, 0.2, 0)), 6.0, 10.4), 9, 14, 0.4, holes=[(0.3, 0.75, 0.1)], jag=0.45, seed=23)
    torn(
        p, "Secondary", flat_(mf @ Matrix.Translation((2.6, -0.4, 0.2)), 5.8, 9.6), 9, 13, 0.4, holes=[(0.7, 0.2, 0.09)], jag=0.45, seed=24
    )
    weld(p, [mf @ Vector((x, y, 0.42)) for x, y in ((0.4, -4.6), (0.1, -1.5), (0.5, 1.6), (0.2, 4.4))], 0.24)
    for x, y in ((-4.4, 4.2), (-4.3, -4.2), (4.5, -4.3), (4.4, 3.6), (-4.5, 0.2)):
        p.bolt(mf, x, y, 0.3, 0.34, "Detail")
    for d in (40, 140, 220, 320):
        pipe(p, "Hardware", [at(d, 8.0, 5.4), at(d, 4.8, 3.6)], 0.34, 8)
    chips(p, 30, 3, "Primary", 0.9)
    chips(p, 24, 5, "Secondary", 0.9)
    chips(p, 14, 6, "Accent", 0.8)
    return b
