"""MilitaryEmp: three wound coil rings stacked on a finned core, held by four stepped steel brackets on bone insulators."""

from kit.remake import *  # noqa: F403
from kit.tier_military import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(COL)
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
}
PLAIN = 9500

COILS = ((-3.5, 6.5), (0.4, 5.5), (4.0, 4.5))  # height and outer radius


def E(a):
    return V(math.cos(a), math.sin(a), 0)


def winding(p, z, c, turns):
    """Thick wire wound around a ring of radius c."""
    pts = []
    for i in range(turns * 6):
        a = TAU * i / (turns * 6)
        t = TAU * i / 6
        pts.append(E(a) * (c + math.cos(t) * 0.8) + V(0, 0, z + math.sin(t) * 0.8))
    p.loop("Detail", pts, 0.19, 5)


def build():
    b = Remake("MilitaryEmp", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    b.shine = dict(Primary=(0.3, 0.5), Secondary=(0.3, 0.55), Accent=(0.1, 0.5), Detail=(0.85, 0.35), Hardware=(0.65, 0.45))
    rad = math.radians

    # the three coils: a dark former, the winding, and faceted olive guards where the brackets hold them
    for k, (z, R) in enumerate(COILS):
        c = R - 0.95
        place = Matrix.Translation((0, 0, z))
        arc(p, "Hardware", place, c - 0.55, c + 0.55, 0, TAU, -0.55, 0.55, 0.25, 24)
        winding(p, z, c, (44, 36, 28)[k])
        for i in range(4):
            a = rad(45 + 90 * i)
            half = rad((15, 17, 20)[k])
            arc(p, "Primary", place, c - 1.0, R + 0.15, a - half, a + half, 0.82, 1.3, 0.2, 2)
            arc(p, "Primary", place, R - 0.1, R + 0.15, a - half * 0.7, a + half * 0.7, -0.95, 0.9, 0.1, 2)
            arc(p, "Secondary", place, c - 0.85, R - 0.15, a - half * 0.8, a + half * 0.8, -1.15, -0.7, 0.15, 2)
            for da in (-0.55, 0.55):
                e = E(a + half * da)
                flush(p, FR(e * (c + 0.1) + V(0, 0, z + 1.3), Z, e), 0, 0, 0, 0.21)
            # the bone insulator between guard and bracket
            e = E(a)
            spun(p, "Accent", e * (R + 0.05) + V(0, 0, z), e * (R + 0.6) + V(0, 0, z), [(0, 0.62), (0.25, 0.62), (0.35, 0.4), (0.55, 0.62), (0.75, 0.62), (0.85, 0.4), (1, 0.4)], 14)
        # dark spokes to the core
        for i in range(4):
            e = E(rad(45 + 90 * i))
            p.slab("Hardware", frame((0, 0, z - 0.3), e, E(rad(135 + 90 * i))), box(1.6, -0.45, c, 0.45, 0.1), 0.6, 0.1)

    # the core with cooling fins in the gaps
    spun(p, "Hardware", (0, 0, -6.2), (0, 0, 5.4), [(0, 1.9), (1, 1.9)], 14)
    for z, R in COILS:
        spun(p, "Secondary", (0, 0, z - 0.8), (0, 0, z + 0.8), [(0, 1.9), (0.2, 2.45), (0.8, 2.45), (1, 1.9)], 8)
    for z0 in (-2.1, 1.7):
        for i in range(3):
            z = z0 + i * 0.42
            spun(p, "Detail", (0, 0, z), (0, 0, z + 0.2), [(0, 2.5), (0.3, 2.8), (0.7, 2.8), (1, 2.5)], 12)

    # four stepped brackets outside the coils
    for i in range(4):
        a = rad(45 + 90 * i)
        e = E(a)
        side = E(a + math.pi / 2)
        # a pad at each coil, joined by two slim steel rods, so that the gaps stay open
        pads = ((7.25, -5.9, -2.7), (6.25, -0.8, 1.55), (5.25, 3.0, 4.9))
        for r, z0, z1 in pads:
            f = FR(e * (r - 0.2) + V(0, 0, (z0 + z1) / 2), e, Z)
            h = (z1 - z0) / 2
            p.slab("Secondary", f, box(-0.8, -h, 0.8, h, 0.3), 0.45, 0.12)
            p.slab("Primary", f @ Matrix.Translation((0, 0, 0.4)), box(-0.55, -h + 0.25, 0.55, h - 0.25, 0.25), 0.25, 0.08)
            for v in (-1, 1):
                flush(p, f, 0, v * (h - 0.55), 0.65, 0.22)
        for du in (-0.45, 0.45):
            for (r0, _, top), (r1, low, _) in zip(pads, pads[1:]):
                pipe(p, "Hardware", [e * r0 + side * du + V(0, 0, top - 0.2), e * r1 + side * du + V(0, 0, low + 0.2)], 0.24, 8, 1)
            pipe(p, "Hardware", [e * 5.1 + side * du + V(0, 0, 4.7), e * 2.7 + side * du + V(0, 0, 5.8)], 0.24, 8, 1)
        stencil(p, FR(e * 7.72 + V(0, 0, -4.3), e, Z), "5", 1.5)
        eye(p, e * 3.9 + V(0, 0, 5.2), V(0, 0, 1) + e * 0.6, 0.55, side)

    # the cap: faceted, with a ribbed cover
    spun(p, "Secondary", (0, 0, 5.2), (0, 0, 5.6), [(0, 2.4), (1, 3.1)], 8)
    spun(p, "Primary", (0, 0, 5.6), (0, 0, 6.45), [(0, 3.2), (0.55, 3.2), (1, 2.75)], 8)
    ribbed(p, frame((0, 0, 6.3), X, Y), 3.4, 3.0, "Secondary", 0.4, 3)

    # the foot: a faceted deck with bolts and two terminal boxes
    spun(p, "Secondary", (0, 0, -7), (0, 0, -6.1), [(0, 6.6), (0.3, 7.0), (0.75, 7.0), (1, 6.6)], 8)
    spun(p, "Hardware", (0, 0, -6.15), (0, 0, -5.8), [(0, 4.6), (1, 4.4)], 8)
    for i in range(16):
        e = E(TAU * (i + 0.5) / 16)
        flush(p, FR(e * 5.7 + V(0, 0, -6.1), Z, e), 0, 0, 0, 0.22)
    for i in range(4):
        e = E(rad(90 * i))
        side = E(rad(90 * i + 90))
        ribbed(p, frame(e * 4.9 + V(0, 0, -6.1), side, -e), 3.0, 1.9, "Primary", 0.55, 3)
        latch(p, FR(e * 5.95 + V(0, 0, -6.45), e, Z), 0.45)
    # cables: from a terminal box up to each coil
    for a, k in ((90, 0), (0, 1), (180, 2), (270, 1)):
        e = E(rad(a))
        s = E(rad(a + 90))
        z, R = COILS[k]
        for du in (-0.7, 0.7) if k < 2 else (-0.6, 0.6):
            reach = max(R + 0.35, 5.4)
            pts = [e * 4.9 + s * du + V(0, 0, -5.6), e * reach + s * du * 1.2 + V(0, 0, -4.9 if k == 0 else -3.0), e * (R - 0.2) + s * du + V(0, 0, z - 0.6)]
            if k == 0:
                pts = [e * 5.4 + s * du + V(0, 0, -5.6), e * 5.7 + s * du * 1.3 + V(0, 0, -5.0), e * 5.5 + s * du + V(0, 0, z - 0.5)]
            braid(p, pts, 0.25, "Detail", "Hardware")
    return b
