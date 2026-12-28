"""MilitaryEmp: three wound coil rings stacked on a finned core, held by four stepped steel brackets on bone insulators."""

from kit.remake import *  # noqa: F403
from kit.tier_military import *  # noqa: F403
from parts.RiotEmp import block, turns
from parts.RiotEmp import low as studs

GRADE = "Military"
PAINTS = dict(COL)
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
}
PLAIN = 10500

COILS = ((-3.5, 6.5), (0.4, 5.5), (4.0, 4.5))  # height and outer radius


def E(a):
    return V(math.cos(a), math.sin(a), 0)


def brick(p, ch, place, x0, y0, x1, y1, d):
    """A plain box, for pieces too thin to show a cut edge."""
    p.loft(ch, place, [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (0, d)])


def cover(p, f, w, h, ch, t):
    """A ribbed box cover with a bolt in each corner, as `ribbed` of the tier, with few triangles."""
    brick(p, "Hardware", f, -w / 2 - 0.14, -h / 2 - 0.14, w / 2 + 0.14, h / 2 + 0.14, 0.14)
    p.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, 0.45), t, 0.14)
    for x in (-w / 2 + 0.9, 0, w / 2 - 0.9):
        brick(p, ch, f @ Matrix.Translation((x, 0, t - 0.05)), -0.2, -h / 2 + 0.55, 0.2, h / 2 - 0.55, 0.3)
    for x in (-w / 2 + 0.4, w / 2 - 0.4):
        for y in (-h / 2 + 0.34, h / 2 - 0.34):
            p.bolt(f, x, y, t, 0.22)


def lifteye(p, at, up, s, turn):
    """A lifting eye: a collar and a ring."""
    up, u = up.normalized(), turn.normalized()
    u = (u - up * u.dot(up)).normalized()
    spun(p, "Hardware", at - up * 0.1, at + up * 0.3 * s, [(0, 0.55 * s), (1, 0.44 * s)], 8)
    c = at + up * 0.68 * s
    pipe(p, "Detail", [c + u * math.cos(TAU * i / 8) * 0.52 * s + up * math.sin(TAU * i / 8) * 0.52 * s for i in range(9)], 0.17 * s, 4, 1)


def quicklatch(p, f, s):
    """A latch: two keepers and a lever over them."""
    brick(p, "Hardware", f, -0.45 * s, -1.0 * s, 0.45 * s, -0.25 * s, 0.2 * s)
    brick(p, "Hardware", f, -0.45 * s, 0.55 * s, 0.45 * s, 1.0 * s, 0.2 * s)
    brick(p, "Accent", f @ Matrix.Translation((0, 0.1 * s, 0.15 * s)), -0.24 * s, -0.65 * s, 0.24 * s, 0.65 * s, 0.2 * s)


def build():
    b = Remake("MilitaryEmp", (14, 14, 14), PAINTS, MESHES)
    # Everything is built low and clean and kept exactly as it is, so that nothing gets torn by taking triangles away.
    p = b.node("keep", soft=0)
    studs(p)
    b.shine = dict(Primary=(0.3, 0.5), Secondary=(0.3, 0.55), Accent=(0.1, 0.5), Detail=(0.85, 0.35), Hardware=(0.65, 0.45))
    rad = math.radians

    # the three coils: a dark former, the winding, and faceted olive guards where the brackets hold them
    for n, (z, R) in enumerate(COILS):
        c = R - 0.95
        place = Matrix.Translation((0, 0, z))
        block(p, "Hardware", c - 0.67, c + 0.67, 0, TAU, z - 0.67, z + 0.67, 24)
        for i in range(4):
            a = rad(45 + 90 * i)
            half = rad((15, 17, 20)[n])
            block(p, "Primary", c - 1.0, R + 0.15, a - half, a + half, z + 0.82, z + 1.3, 1)
            block(p, "Primary", R - 0.1, R + 0.15, a - half * 0.7, a + half * 0.7, z + -0.95, z + 0.9, 1)
            block(p, "Secondary", c - 0.85, R - 0.15, a - half * 0.8, a + half * 0.8, z + -1.15, z + -0.7, 1)
            # the winding from this block to the next, and a flat bolted clamp where it ends at each of them
            clamp = 0.3 / R
            turns(p, "Detail", z, c - 0.98, R + 0.03, 0.98, 0.32, a + half + clamp, a + math.pi / 2 - half - clamp, (12, 10, 9)[n], (0.3, 0.26, 0.23)[n], inner=False)
            for v in (-1, 1):
                a0, a1 = sorted((a + v * half * 0.65, a + v * (half + clamp)))
                block(p, "Secondary", R - 0.15, R + 0.2, a0, a1, z + -0.85, z + 0.85, 1)
                e = E(a + v * (half + clamp * 0.45))
                for up in (-0.5, 0.5):
                    p.bolt(FR(e * (R + 0.2) + V(0, 0, z + up), e, Z), 0, 0, 0, 0.17)
            e = E(a)
            flush = FR(e * (c + 0.1) + V(0, 0, z + 1.3), Z, e)
            p.bolt(flush, 0, 0, 0, 0.28)
            # the bone insulator between guard and bracket
            e = E(a)
            for r0, r1, wide in ((0.05, 0.6, 0.4), (0.1, 0.26, 0.64), (0.36, 0.52, 0.64)):
                spun(p, "Accent", e * (R + r0) + V(0, 0, z), e * (R + r1) + V(0, 0, z), [(0, wide), (1, wide)], 10 if wide > 0.5 else 6)
        # dark spokes to the core
        for i in range(4):
            e = E(rad(45 + 90 * i))
            brick(p, "Hardware", frame((0, 0, z - 0.3), e, E(rad(135 + 90 * i))), 1.6, -0.45, c, 0.45, 0.6)

    # the core with cooling fins in the gaps
    spun(p, "Hardware", (0, 0, -6.2), (0, 0, 5.4), [(0, 1.9), (1, 1.9)], 14)
    for z, R in COILS:
        spun(p, "Secondary", (0, 0, z - 0.8), (0, 0, z + 0.8), [(0, 1.9), (0.2, 2.45), (0.8, 2.45), (1, 1.9)], 8)
    for z0 in (-2.1, 1.7):
        for i in range(3):
            z = z0 + i * 0.42
            spun(p, "Detail", (0, 0, z), (0, 0, z + 0.2), [(0, 2.75), (1, 2.75)], 12)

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
            brick(p, "Secondary", f, -0.8, -h, 0.8, h, 0.45)
            p.slab("Primary", f @ Matrix.Translation((0, 0, 0.4)), box(-0.55, -h + 0.25, 0.55, h - 0.25, 0.25), 0.25, 0.08)
        for du in (-0.45, 0.45):
            for (r0, _, top), (r1, low, _) in zip(pads, pads[1:]):
                pipe(p, "Hardware", [e * r0 + side * du + V(0, 0, top - 0.2), e * r1 + side * du + V(0, 0, low + 0.2)], 0.24, 6, 1)
            pipe(p, "Hardware", [e * 5.1 + side * du + V(0, 0, 4.7), e * 2.7 + side * du + V(0, 0, 5.8)], 0.24, 6, 1)
        stencil(p, FR(e * 7.72 + V(0, 0, -4.3), e, Z), "5", 1.5)
        lifteye(p, e * 3.9 + V(0, 0, 5.2), V(0, 0, 1) + e * 0.6, 0.55, side)

    # the cap: faceted, with a ribbed cover
    spun(p, "Secondary", (0, 0, 5.2), (0, 0, 5.6), [(0, 2.4), (1, 3.1)], 8)
    spun(p, "Primary", (0, 0, 5.6), (0, 0, 6.45), [(0, 3.2), (0.55, 3.2), (1, 2.75)], 8)
    cover(p, frame((0, 0, 6.3), X, Y), 3.4, 3.0, "Secondary", 0.4)

    # the foot: a faceted deck with bolts and two terminal boxes
    spun(p, "Secondary", (0, 0, -7), (0, 0, -6.1), [(0, 6.6), (0.3, 7.0), (0.75, 7.0), (1, 6.6)], 8)
    spun(p, "Hardware", (0, 0, -6.15), (0, 0, -5.8), [(0, 4.6), (1, 4.4)], 8)
    for i in range(8):
        e = E(TAU * (i + 0.5) / 8)
        p.bolt(FR(e * 5.7 + V(0, 0, -6.1), Z, e), 0, 0, 0, 0.3)
    for i in range(4):
        e = E(rad(90 * i))
        side = E(rad(90 * i + 90))
        cover(p, frame(e * 4.9 + V(0, 0, -6.1), side, -e), 3.0, 1.9, "Primary", 0.55)
        quicklatch(p, FR(e * 5.95 + V(0, 0, -6.45), e, Z), 0.45)
    # cables: from a terminal box up to each coil, inside the lower rings, into a socket under their own
    for a, n in ((90, 0), (0, 1), (180, 2), (270, 1)):
        e = E(rad(a))
        s = E(rad(a + 90))
        z, R = COILS[n]
        c = R - 0.95
        wide = 0.7 if n < 2 else 0.6
        for du in (-wide, wide):

            def at(r, h, du=du):
                return e * r + s * du + V(0, 0, h)

            end = at(c, z - 1.2)
            if n == 0:
                pts = [at(4.7, -5.6), at(5.1, -4.8), end]
            elif n == 1:
                pts = [at(4.9, -5.6), at(4.0, -4.0), at(3.9, -2.0), end]
            else:
                pts = [at(4.9, -5.6), at(3.9, -3.8), at(3.0, -1.2), at(2.95, 1.6), end]
            run = pipe(p, "Detail", pts, 0.25, 6, 2)
            for i, j in ((0, 1), (-1, -2)):
                d = (run[j] - run[i]).normalized()
                spun(p, "Hardware", run[i] - d * 0.1, run[i] + d * 0.7, [(0, 0.4), (1, 0.36)], 6)
        p.slab("Primary", frame(e * c + V(0, 0, z - 1.3), e, s), box(-0.45, -wide - 0.4, 0.45, wide + 0.4, 0.2), 0.42, 0.08)
    return b
