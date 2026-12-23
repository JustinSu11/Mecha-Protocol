"""Military thruster. A jet engine in army steel: square mount plate, faceted collar, afterburner petals. The mech is at +y, the flame goes to -y."""

from kit.tier_military import *  # noqa: F403

GRADE = "Military"
MESHES = meshes()
MESHES.pop("Glow")


# How many triangles the model has that every mech carries.
PLAIN = 11000


def build():
    # Military thruster: a jet engine in army steel. Square mount plate at +y, faceted collar, afterburner petals opening to -y
    b = Remake("MilitaryThruster", (12, 20, 12), COL, MESHES)
    look(b, **LOOK)
    p = b.main
    marks = b.node("keep", soft=0)  # painted numbers, which the game model keeps as they are
    E = lambda a: Vector((math.cos(a), 0, math.sin(a)))
    D = math.pi / 180
    # ---- the mount plate
    p.slab("Secondary", FR((0, 8.9, 0), (0, 1, 0), Z), box(-5.5, -5.5, 5.5, 5.5, 1.5), 0.85, 0.22)
    p.slab("Hardware", FR((0, 8.4, 0), (0, 1, 0), Z), box(-5.0, -5.0, 5.0, 5.0, 1.4), 0.6, 0.1)
    BK = FR((0, 8.9, 0), (0, -1, 0), Z)  # the face of the plate that looks back
    for s in (-1, 1):
        row(p, BK, (s * 4.95, -3.4), (s * 4.95, 3.4), 0, 5, 0.24)
        row(p, BK, (-3.4, s * 4.95), (3.4, s * 4.95), 0, 5, 0.24)
    BM = FR((0, 9.75, 0), (0, 1, 0), Z)
    for z in (-2.6, 2.6):
        p.slab("Primary", BM @ Matrix.Translation((0, z, -0.1)), box(-3.6, -0.9, 3.6, 0.9, 0.5), 0.35, 0.08)
    boltring(p, (0, 9.72, 0), X, Z, 1.5, 8, 0.2)
    # ---- the engine body: a dark core with steel cooling fins
    spun(p, "Hardware", (0, 8.5, 0), (0, -4.6, 0), [(0, 3.5), (0.04, 3.0), (0.5, 3.2), (0.55, 3.7), (0.9, 3.7), (1, 4.0)], 28)
    for i in range(6):
        y = 7.9 - i * 0.55
        hoop(p, "Detail", y - 0.2, y, 2.9, 3.95, 0.07, 28)

    # ---- the collar: four olive armor plates on the sides, four dark ones on the corners, with exact gaps
    def shellplate(a, ch, hw0, hw1, r0, r1, y0, y1, th):
        e, t = E(a), E(a + 90 * D)

        def sec(y, r, w, k):
            return [
                tuple(e * (r - th + rr) + t * u + Vector((0, y, 0)))
                for u, rr in ((-w + k, 0), (w - k, 0), (w, k), (w, th - k), (w - k * 2, th), (-w + k * 2, th), (-w, th - k), (-w, k))
            ]

        p.loft(
            ch,
            F,
            [
                sec(y0, r0 - 0.25, hw0 - 0.2, 0.2),
                sec(y0 + 0.35, r0, hw0, 0.2),
                sec(y1 - 0.35, r1, hw1, 0.2),
                sec(y1, r1 - 0.25, hw1 - 0.2, 0.2),
            ],
            True,
        )

    def surf(a, y, y0, y1, r0, r1):
        """A frame on the outside of a collar plate at height y along the engine."""
        k = (y - y0) / (y1 - y0)
        e = E(a)
        n = Vector((e.x, -(r1 - r0) / (y1 - y0), e.z)).normalized()
        return FR(e * (r0 + (r1 - r0) * k) + Vector((0, y, 0)), n, (0, 1, 0))

    for i in range(4):
        a = i * 90 * D
        for y0, y1, r0, r1 in ((-3.6, 1.5, 5.45, 5.55), (1.8, 4.9, 5.55, 5.0)):
            shellplate(a, "Primary", 2.25, 2.25, r0, r1, y0, y1, 0.75)
            f = surf(a, (y0 + y1) / 2, y0, y1, r0, r1)
            L = y1 - y0
            for u in (-1.85, 1.85):
                row(p, f, (u, -L / 2 + 0.65), (u, L / 2 - 0.65), 0, 4 if L > 4 else 3, 0.17)
        f = surf(a, -1.05, -3.6, 1.5, 5.45, 5.55)
        if i in (0, 2):  # flanks: a stencil and arrows
            p.slab("Secondary", f, box(-1.35, -1.9, 1.35, 1.9, 0.4), 0.14, 0.06)
            sf = surf(a, -1.05, -3.6, 1.5, 5.45, 5.55)
            n = sf.to_3x3() @ Vector((0, 0, 1))
            o = sf @ Vector((0, 0, 0.14))
            stencil(marks, FR(o, n, Z if abs(n.z) < 0.5 else X), "05", 1.2)
        else:  # top and bottom: a ribbed cover with latches
            ribbed(p, f @ Matrix.Rotation(math.pi / 2, 4, "Z"), 3.8, 2.7, "Secondary", 0.3, 3)
        fg = surf(a, 3.35, 1.8, 4.9, 5.55, 5.0)
        for u in (-0.9, 0, 0.9):
            p.slab("Hardware", fg @ Matrix.Translation((u, 0, -0.02)), box(-0.2, -1.0, 0.2, 1.0, 0.12), 0.1, 0.03)
        for u in (-1.2, 1.2):
            latch(p, surf(a, 1.65, 1.8, 4.9, 5.55, 5.0) @ Matrix.Translation((u, 0, 0.02)), 0.6)
        # dark corner plates and a brace back to the mount
        c = a + 45 * D
        shellplate(c, "Secondary", 0.95, 0.95, 4.9, 4.9, -2.9, 4.2, 0.6)
        for y in (-2.2, -0.4, 1.6, 3.5):
            flush(p, FR(E(c) * 4.9 + Vector((0, y, 0)), E(c), Y), 0, 0, 0, 0.2)
        p.piston(E(c) * 4.9 + Vector((0, 8.7, 0)), E(c) * 4.5 + Vector((0, 3.9, 0)), 0.5, 0.4)
    # lifting eyes on the upper corners
    for a in (45 * D, 135 * D):
        eye(p, E(a) * 4.8 + Vector((0, 0.6, 0)), E(a), 0.75, Y)
    # bone band where the collar ends, and the unison ring that drives the petals
    hoop(p, "Accent", -4.5, -3.9, 3.9, 5.15, 0.14, 32)
    hoop(p, "Hardware", -4.95, -4.5, 3.9, 4.95, 0.1, 32)
    for i in range(16):
        a = TAU * i / 16
        flush(p, FR(E(a) * 4.72 + Vector((0, -4.95, 0)), (0, -1, 0), Z), 0, 0, 0, 0.15)
    # ---- side pipes with fittings
    for s in (1, -1):
        for dz in (-0.0,):
            a = (0 if s > 0 else math.pi) - s * 45 * D
            pts = [
                E(a) * 3.6 + Vector((0, 8.4, 0)),
                E(a) * 5.45 + Vector((0, 6.6, 0)),
                E(a) * 5.6 + Vector((0, 1.0, 0)),
                E(a) * 5.4 + Vector((0, -2.6, 0)),
                E(a) * 4.5 + Vector((0, -3.6, 0)),
            ]
            braid_ = pipe(p, "Detail", pts, 0.34, 10, 6)
            fitting(p, braid_[0], braid_[1] - braid_[0], 0.3, "Accent")
            fitting(p, braid_[-1], braid_[-2] - braid_[-1], 0.3, "Accent")
            for y in (4.6, -0.6):
                spun(
                    p,
                    "Hardware",
                    E(a) * 5.55 + Vector((0, y + 0.3, 0)),
                    E(a) * 5.55 + Vector((0, y - 0.3, 0)),
                    [(0, 0.5), (0.2, 0.6), (0.8, 0.6), (1, 0.5)],
                    10,
                )
    # ---- the nozzle: twelve afterburner flaps over dark seals, each with a rib and its own actuator
    N = 12

    def flap(a, ch, pts, th, lift=0.0):
        e, t = E(a), E(a + 90 * D)
        rings = []
        for y, r, w in pts:
            c = min(0.12, th * 0.3)
            rings.append(
                [
                    tuple(e * (r + lift + dr) + t * u + Vector((0, y, 0)))
                    for u, dr in ((-w + c, 0), (w - c, 0), (w, c), (w, th - c), (w - c, th), (-w + c, th), (-w, th - c), (-w, c))
                ]
            )
        p.loft(ch, F, rings, True)

    for i in range(N):
        a = TAU * (i + 0.5) / N
        flap(
            a,
            "Primary" if i % 2 == 0 else "Secondary",
            [(-4.7, 4.05, 1.02), (-6.3, 4.25, 1.02), (-9.5, 3.05, 0.68), (-10.0, 2.95, 0.62)],
            0.42,
        )
        flap(a, "Hardware", [(-5.2, 4.6, 0.2), (-6.3, 4.72, 0.2), (-9.0, 3.75, 0.14)], 0.25)
        flap(a + TAU / N / 2, "Detail", [(-5.0, 3.7, 0.6), (-6.3, 3.95, 0.62), (-9.7, 2.92, 0.36)], 0.2)
        e = E(a)
        p.piston(e * 5.0 + Vector((0, -4.6, 0)), e * 4.55 + Vector((0, -7.3, 0)), 0.24, 0.45)
        spun(p, "Hardware", e * 4.2 + Vector((0, -7.3, 0)), e * 4.7 + Vector((0, -7.3, 0)), [(0, 0.28), (1, 0.22)], 8)
        flush(p, FR(e * 3.2 + Vector((0, -9.86, 0)), (0, -1, 0), e), 0, 0, 0, 0.14)
    # ---- inside: liner rings, flame holder and burner, all dark
    tube(p, "Hardware", [(-4.4, 3.95), (-6.0, 4.1), (-9.4, 3.1), (-9.4, 2.9), (-6.0, 3.7), (-4.4, 3.5)], 36)
    for y, r in ((-8.4, 3.25), (-7.2, 3.6), (-6.0, 3.75)):
        hoop(p, "Secondary", y - 0.25, y, r - 0.3, r, 0.06, 32)
    spun(p, "Hardware", (0, -4.0, 0), (0, -4.6, 0), [(0, 3.9), (1, 3.9)], 32)
    for r in (1.5, 2.8):
        p.loop("Detail", [E(TAU * i / 24) * r + Vector((0, -5.3, 0)) for i in range(24)], 0.18, 6)
    for i in range(8):
        a = TAU * i / 8
        p.slab("Secondary", FR(E(a) * 2.1 + Vector((0, -4.75, 0)), (0, -1, 0), E(a)), box(-0.22, -1.5, 0.22, 1.5, 0.1), 0.3, 0.08)
    spun(p, "Detail", (0, -4.5, 0), (0, -6.6, 0), [(0, 1.0), (0.3, 0.95), (0.7, 0.55), (1, 0.15)], 16)
    return b
