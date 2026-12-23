"""MilitaryBlink: a jump gate as army kit: six olive faceted segments on a dark ring, held by two bolted C clamps over a foot."""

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

C = V(0, 0, 1)  # the middle of the ring
RING = frame(C, X, Z)  # arcs: angle 0 is right, 90 degrees is up


def E(a):
    return V(math.cos(a), 0, math.sin(a))


def build():
    b = Remake("MilitaryBlink", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    b.shine = dict(Primary=(0.3, 0.5), Secondary=(0.3, 0.55), Accent=(0.1, 0.5), Detail=(0.85, 0.35), Hardware=(0.65, 0.45))
    rad = math.radians

    # the dark carrier ring that shows in the joints
    arc(p, "Hardware", RING, 3.6, 5.2, 0, TAU, -1.3, 1.3, 0.2, 24)
    # six segments with exact joints, a face plate on each side and a cover on the rim
    for i in range(6):
        mid = rad(30 + 60 * i)
        a0, a1 = mid - rad(27.5), mid + rad(27.5)
        arc(p, "Primary", RING, 3.45, 5.55, a0, a1, -1.75, 1.75, 0.35, 3)
        arc(p, "Secondary", RING, 5.4, 6.0, mid - rad(17), mid + rad(17), -1.35, 1.35, 0.2, 2)
        for side in (-1, 1):
            y = side * 1.75
            arc(p, "Secondary", RING, 3.9, 5.15, mid - rad(20), mid + rad(20), *sorted((-side * 1.6, -side * 2.1)), 0.18, 2)
            for da in (-23.5, 23.5):
                for r in (3.95, 5.0):
                    flush(p, FR(C + E(mid + rad(da)) * r + V(0, y, 0), (0, side, 0), Z), 0, 0, 0, 0.17)
            if i not in (1, 4):
                for da in (-12, 12):
                    flush(p, FR(C + E(mid + rad(da)) * 4.52 + V(0, side * 2.1, 0), (0, side, 0), Z), 0, 0, 0, 0.19)
        # rim cover: a row of bolts
        for da in (-11, 11):
            for y in (-0.85, 0.85):
                flush(p, FR(C + E(mid + rad(da)) * 5.96 + V(0, y, 0), E(mid + rad(da)), Y), 0, 0, 0, 0.16)
    # quick latches over two joints
    for a in (60, 120):
        latch(p, FR(C + E(rad(a)) * 5.56, E(rad(a)), -E(rad(a + 90)) if a < 90 else E(rad(a + 90))), 0.75)

    # four dark prongs into the hole, each on a bolted shoe
    for a in (45, 135, 225, 315):
        e = E(rad(a))
        t = E(rad(a + 90))
        fr = frame(C, t, e)  # v points out from the middle
        p.slab("Hardware", fr @ Matrix.Translation((0, 0, -0.55)), [(-0.42, 2.6), (0.42, 2.6), (0.85, 3.75), (-0.85, 3.75)], 1.1, 0.14)
        for side in (-1, 1):
            p.slab("Secondary", FR(C + e * 3.6 + V(0, side * 1.7, 0), (0, side, 0), e), box(-0.6, -0.4, 0.6, 0.45, 0.2), 0.3, 0.08)
        spun(p, "Detail", C + e * 2.6, C + e * 3.0, [(0, 0.45), (1, 0.45)], 8)

    # two C clamps, left and right
    for s in (-1, 1):
        p.slab("Hardware", frame((s * 6.0, 0, 1), Y, Z) @ Matrix.Translation((0, 0, -0.35)), box(-2.55, -1.6, 2.55, 1.6, 0.5), 0.7, 0.15)
        out = FR((s * 6.28, 0, 1), (s, 0, 0), Z)
        p.slab("Primary", out, box(-2.6, -1.55, 2.6, 1.55, 0.65), 0.45, 0.15)
        for u in (-1.9, 1.9):
            row(p, out, (u, -0.85), (u, 0.85), 0.45, 3, 0.17)
        latch(p, out @ Matrix.Translation((0, 0, 0.12)), 0.75)
        for v in (-1.3, 1.3):
            p.slab("Primary", out @ Matrix.Translation((0, v, 0.4)), box(-1.3, -0.22, 1.3, 0.22, 0.15), 0.28, 0.08)
        for side in (-1, 1):
            jaw = FR((s * 5.0, side * 2.15, 1), (0, side, 0), Z)
            u = s * -side  # +u of the jaw plate that points outward
            pts = [(-1.7, -0.75), (-1.0, -1.38), (1.75, -1.38), (1.75, 1.38), (-1.0, 1.38), (-1.7, 0.75)]
            p.slab("Secondary", jaw, [(x * u, z) for x, z in (pts if u > 0 else pts[::-1])], 0.5, 0.15)
            for x, z in ((-0.75, -1.05), (-0.75, 1.05), (1.4, -1.05), (1.4, 1.05)):
                flush(p, jaw, x * u, z, 0.5, 0.2)
            stencil(p, jaw @ Matrix.Translation((0.15 * u, 0, 0.5)), "05" if s > 0 else "15", 1.45)
        eye(p, (s * 6.15, 0, 2.6), Z, 0.7, Y)
        # the strut under the clamp
        p.piston((s * 6.2, 0, -5.6), (s * 6.2, 0, -0.6), 0.55, 0.4)
        spun(p, "Secondary", (s * 6.2, 0, -6.1), (s * 6.2, 0, -5.4), [(0, 0.8), (0.7, 0.8), (1, 0.6)], 14)

    # the foot: a faceted deck, a saddle under the ring, ribbed covers
    deck = frame((0, 0, -7), X, Y)
    p.slab("Secondary", deck, box(-7, -4.2, 7, 4.2, 1.3), 0.85, 0.25)
    p.slab("Hardware", deck @ Matrix.Translation((0, 0, 0.8)), box(-5.2, -2.9, 5.2, 2.9, 0.8), 0.4, 0.08)
    for y in (-3.5, 3.5):
        row(p, deck, (-4.9, y), (4.9, y), 0.85, 8, 0.2)
    for side in (-1, 1):
        f = FR((0, side * 2.05, -5.0), (0, side, 0), Z)
        p.slab("Primary", f, [(-4.3, -1.05), (4.3, -1.05), (4.3, -0.4), (2.3, 1.15), (-2.3, 1.15), (-4.3, -0.4)], 0.65, 0.2)
        ribbed(p, f @ Matrix.Translation((0, -0.1, 0.6)), 4.0, 1.7, "Secondary", 0.3, 3)
        for u in (-3.0, 3.0):
            latch(p, f @ Matrix.Translation((u, -0.35, 0.62)), 0.55)
    p.slab("Hardware", frame((0, 0, -6.1), X, Y), box(-3.6, -2.05, 3.6, 2.05, 0.4), 1.6, 0.1)
    for s in (-1, 1):
        # cooling fins beside the saddle
        for k in range(6):
            p.slab("Detail", frame((s * (3.9 + 0.3 * k), 0, -6.15), Y, Z), box(-1.6, 0, 1.6, 1.15 - 0.09 * k, 0.3), 0.13, 0.04)
        # cables from the foot up into the lower segments
        for side in (-1, 1):
            braid(p, [(s * 4.6, side * 3.1, -6.1), (s * 4.7, side * 3.3, -4.6), (s * 4.0, side * 2.9, -3.0), (s * 3.55, side * 2.0, -2.0)], 0.27, "Detail", "Hardware")
    return b
