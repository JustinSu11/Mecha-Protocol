"""MilitaryShield: a shield projector as army kit: eight faceted olive petals in a shallow dish, struts, a finned emitter post."""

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

# the dish's underside: how far out and how high, from the hub to the rim
BOWL = ((2.5, -0.3), (4.4, 0.35), (5.9, 1.55), (6.95, 3.25))


def E(a):
    return V(math.cos(a), math.sin(a), 0)


def petal(p, ch, mid, prof, half0, gap, lo, hi):
    """A piece of the dish between the heights lo and hi above the underside, with a gap of one width to each side."""
    rings = []
    for r, z in prof:
        half = half0 - gap / 2 / r
        ring = []
        for out, h in ((1, lo), (1, hi)):
            for k in (-1, -0.45, 0.45, 1) if h == lo else (1, 0.45, -0.45, -1):
                a = mid + half * k
                ring.append(E(a) * (r - h * 0.72) + V(0, 0, z + h * 0.7))
        rings.append(ring)
    p.loft(ch, FLAT, rings)


def outer(r, z, a, off=0.0):
    """A point on the underside of the dish, and the way out of it."""
    n = (E(a) * 0.63 - V(0, 0, 0.78)).normalized()
    return E(a) * r + V(0, 0, z) + n * off, n


def build():
    b = Remake("MilitaryShield", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    b.shine = dict(Primary=(0.3, 0.5), Secondary=(0.3, 0.55), Accent=(0.1, 0.5), Detail=(0.85, 0.35), Hardware=(0.65, 0.45))
    rad = math.radians

    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        half = TAU / 16
        petal(p, "Primary", a, BOWL, half, 0.8, 0.0, 0.6)
        # a second facet outside, a dark lip on the rim, a dark liner inside
        petal(p, "Secondary", a, ((3.4, 0.0), (4.4, 0.35), (5.9, 1.55), (6.4, 2.35)), half * 0.62, 0.0, -0.3, 0.05)
        petal(p, "Secondary", a, ((6.4, 2.35), (7.0, 3.35)), half, 0.85, -0.12, 0.75)
        petal(p, "Hardware", a, ((2.7, -0.2), (4.4, 0.4), (5.9, 1.6)), half, 0.9, 0.55, 0.75)
        petal(p, "Accent", a, ((6.78, 2.95), (6.98, 3.4)), half * 0.5, 0.0, 0.55, 0.9)
        # flush bolts down both edges
        for r, z in ((3.4, 0.0), (4.6, 0.51), (5.6, 1.31), (6.4, 2.36)):
            for s in (-1, 1):
                at, n = outer(r, z, a + s * (half - 0.68 / r), 0.0)
                flush(p, FR(at, n, V(0, 0, 1)), 0, 0, 0, 0.19)
        at, n = outer(5.2, 0.99, a, 0.28)
        if i % 2 == 0:
            stencil(p, FR(at, n, V(0, 0, 1)), "05", 1.55, 0.05)
        else:
            ribbed(p, FR(at, n, V(0, 0, 1)) @ Matrix.Translation((0, 0, -0.1)), 2.0, 1.9, "Primary", 0.2, 3)
        # a latch over every other joint, a lifting eye on every other rim
        j = a + half
        if i % 2 == 1:
            at, n = outer(5.9, 1.55, j, 0.1)
            latch(p, FR(at, n, V(0, 0, 1)), 0.7)
        else:
            eye(p, E(a) * 6.45 + V(0, 0, 3.95), V(0, 0, 1), 0.55, E(a + math.pi / 2))
        # the strut from the neck to the petal
        e = E(a)
        p.piston(e * 2.4 + V(0, 0, -5.0), e * 5.3 + V(0, 0, 0.85), 0.45, 0.42)
        at, n = outer(5.3, 1.07, a, 0.0)
        spun(p, "Secondary", at - n * 0.1, at + n * 0.35, [(0, 0.75), (0.6, 0.75), (1, 0.55)], 8)
        # inside: a rib on every joint
        p.bent("Secondary", [E(j) * r + V(0, 0, z) for r, z in ((2.0, 0.6), (4.0, 1.1), (5.5, 2.35), (6.3, 3.4))], [0.5] * 4, 0.45, E(j + math.pi / 2), 0.1)
        for r, z in ((3.2, 1.12), (4.9, 2.08)):
            flush(p, FR(E(j) * r + V(0, 0, z), E(j) * -0.5 + V(0, 0, 0.86), e), 0, 0, 0, 0.2)

    # inside: the dark floor, two ring ribs and the emitter post
    spun(p, "Hardware", (0, 0, -0.6), (0, 0, 0.45), [(0, 2.6), (1, 3.1)], 16)
    for r, z in ((3.5, 0.95), (4.85, 1.85)):
        p.loop("Detail", [E(TAU * i / 24) * r + V(0, 0, z) for i in range(24)], 0.2, 6)
    spun(p, "Secondary", (0, 0, 0.4), (0, 0, 1.3), [(0, 2.3), (0.7, 2.3), (1, 1.8)], 14)
    spun(p, "Hardware", (0, 0, 1.0), (0, 0, 5.4), [(0, 1.25), (1, 1.25)], 14)
    for i in range(4):
        z = 2.0 + 0.6 * i
        spun(p, "Detail", (0, 0, z), (0, 0, z + 0.3), [(0, 1.6), (0.3, 2.05 - i * 0.05), (0.7, 2.05 - i * 0.05), (1, 1.6)], 12)
    spun(p, "Accent", (0, 0, 4.4), (0, 0, 4.8), [(0, 1.65), (1, 1.65)], 14)
    spun(p, "Primary", (0, 0, 4.75), (0, 0, 6.4), [(0, 1.55), (0.15, 1.85), (0.85, 1.85), (1, 1.6)], 8)
    spun(p, "Secondary", (0, 0, 6.35), (0, 0, 7.0), [(0, 1.45), (0.5, 1.45), (1, 1.1)], 8)
    for i in range(8):
        e = E(TAU * (i + 0.5) / 8)
        p.slab("Secondary", frame(V(0, 0, 0), e, V(0, 0, 1)) @ Matrix.Translation((0, 0, -0.16)), box(1.5, 4.95, 2.2, 6.2, 0.25), 0.32, 0.08)
    for i in range(4):
        e = E(TAU * i / 4)
        flush(p, FR(e * 1.73 + V(0, 0, 5.25), e, V(0, 0, 1)), 0, 0, 0, 0.3)
        flush(p, FR(e * 0.7 + V(0, 0, 7.0), V(0, 0, 1), e), 0, 0, -0.04, 0.22)

    # the neck with cooling fins, the hub collar and the foot
    spun(p, "Hardware", (0, 0, -6.2), (0, 0, -0.5), [(0, 2.0), (1, 2.0)], 14)
    for i in range(5):
        z = -5.0 + 0.6 * i
        spun(p, "Detail", (0, 0, z), (0, 0, z + 0.22), [(0, 2.3), (0.3, 2.65), (0.7, 2.65), (1, 2.3)], 12)
    spun(p, "Secondary", (0, 0, -1.15), (0, 0, -0.3), [(0, 2.3), (0.4, 3.0), (1, 2.8)], 8)
    spun(p, "Secondary", (0, 0, -7.0), (0, 0, -6.1), [(0, 4.9), (0.3, 5.3), (0.7, 5.3), (1, 4.9)], 8)
    spun(p, "Primary", (0, 0, -6.15), (0, 0, -5.4), [(0, 3.4), (0.6, 3.4), (1, 2.8)], 8)
    for i in range(8):
        e = E(TAU * (i + 0.5) / 8)
        flush(p, FR(e * 4.25 + V(0, 0, -6.1), V(0, 0, 1), e), 0, 0, 0, 0.3)
    for i in range(4):
        e = E(TAU * i / 4)
        s = E(TAU * i / 4 + math.pi / 2)
        braid(p, [e * 4.6 + V(0, 0, -5.9), e * 4.7 + s * 0.4 + V(0, 0, -4.2), e * 3.6 + s * 0.8 + V(0, 0, -1.8), e * 3.3 + s * 0.8 + V(0, 0, -0.1)], 0.27, "Detail", "Hardware")
    return b
