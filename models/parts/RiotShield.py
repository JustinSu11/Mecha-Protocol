"""RiotShield: a dish of eight white riot-shield petals on hinges and struts, with a caged emitter post on a striped foot."""

from kit.remake import *  # noqa: F403
from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(COL)
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory"))],
}
# How many triangles the model has in the game. Close up it's the same one.
PLAIN = 9800
UP = Matrix.Identity(4)
DISH = ((2.9, -0.7), (4.9, 0.3), (6.15, 1.7), (6.75, 3.4))  # the outside of the dish: radius and height


def polar(r, a, z):
    return V3(math.cos(a) * r, math.sin(a) * r, z)


def shell_(p, ch, a0, a1, profile, out, thick, n=4):
    """A curved plate on the dish: from angle a0 to a1, `out` off the dish and `thick` thick (inwards)."""
    rings = []
    for r, z in profile:
        angles = [a0 + (a1 - a0) * k / n for k in range(n + 1)]
        rings.append([tuple(polar(r + out, a, z - out * 0.5)) for a in angles] + [tuple(polar(r + out - thick, a, z - out * 0.5 + thick * 0.5)) for a in angles[::-1]])
    p.loft(ch, UP, rings)


def build():
    b = Remake("RiotShield", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    b.shine = dict(LOOK)
    D = math.radians

    # ---- the dark dish with ribs
    shell_(p, "Hardware", 0, TAU, ((1.4, -0.7), (4.2, 0.4), (5.6, 1.7), (6.2, 3.1)), 0, 0.45, 24)
    for i in range(8):
        a = TAU * i / 8
        pipe(p, "Primary", [polar(1.8, a, -0.1), polar(3.8, a, 0.6), polar(5.1, a, 1.9), polar(5.8, a, 3.2)], 0.28, 6, 2)
    for r, z in ((3.5, 0.45), (5.15, 1.95)):
        arc(p, "Detail", UP, r - 0.45, r - 0.1, 0, TAU, z - 0.05, z + 0.3, 0.08, 24)

    # ---- eight petals
    for i in range(8):
        c = TAU * i / 8 + D(22.5)
        shell_(p, "Secondary", c - D(20), c + D(20), DISH, 0, 0.5)
        shell_(p, "Primary", c - D(14), c + D(14), ((4.9, 0.3), (5.85, 1.3), (6.25, 2.0)), 0.2, 0.25, 2)
        # warning edge on the lip
        for k in range(4):
            a0 = c - D(20) + D(10) * k
            arc(p, "Accent" if k % 2 == 0 else "Primary", UP, 6.15, 7.0, a0, a0 + D(10), 3.1, 3.65, 0.08, 1)
        for k in (-8, 8):
            at = polar(6.1, c + D(k), 1.5)
            spun(p, "Detail", at, at + polar(0.33, c, -0.2), [(0, 0.3), (0.7, 0.3), (1, 0.18)], 6)
            at = polar(4.3, c + D(k), -0.1)
            spun(p, "Detail", at, at + polar(0.2, c, -0.3), [(0, 0.3), (0.7, 0.3), (1, 0.18)], 6)
        # hinge at the foot of the petal, and a strut from the neck
        e, t = polar(1, c, 0), V3(-math.sin(c), math.cos(c), 0)
        for s, ch in ((-0.55, "Hardware"), (0, "Detail"), (0.55, "Hardware")):
            spun(p, ch, e * 3.05 + t * (s - 0.27) + V3(0, 0, -0.85), e * 3.05 + t * (s + 0.27) + V3(0, 0, -0.85), [(0, 0.36), (1, 0.36)], 10)
        p.piston(polar(2.3, c, -4.8), polar(5.0, c, 0.25), 0.45, 0.45)
        spun(p, "Accent", polar(5.0, c, 0.25) - t * 0.55, polar(5.0, c, 0.25) + t * 0.55, [(0, 0.35), (0.2, 0.48), (0.8, 0.48), (1, 0.35)], 14)

    # ---- emitter post: thick and blunt, in a guard of thick steel bars
    spun(p, "Hardware", (0, 0, -0.9), (0, 0, 0.5), [(0, 2.1), (0.7, 2.1), (1, 1.7)], 16)
    spun(p, "Primary", (0, 0, 0.4), (0, 0, 6.3), [(0, 1.3), (1, 1.15)], 16)
    for z in (1.4, 2.8, 4.2):
        spun(p, "Secondary" if z == 2.8 else "Accent", (0, 0, z - 0.3), (0, 0, z + 0.3), [(0, 1.3), (0.2, 1.65), (0.8, 1.65), (1, 1.3)], 16)
    spun(p, "Detail", (0, 0, 6.2), (0, 0, 7.0), [(0, 1.45), (0.55, 1.6), (1, 1.1)], 12)
    for i in range(6):
        a = TAU * i / 6
        pipe(p, "Detail", [polar(2.55, a, 0.1), polar(2.6, a, 4.9), polar(1.5, a, 6.4)], 0.2, 6, 1)
    for z in (2.0, 4.9):
        pipe(p, "Hardware", [polar(2.6, TAU * i / 12, z) for i in range(13)], 0.26, 6, 1)

    # ---- neck with bolted collars
    spun(p, "Hardware", (0, 0, -6.1), (0, 0, -0.7), [(0, 2.3), (1, 2.3)], 14)
    for z in (-5.5, -1.9):
        spun(p, "Primary", (0, 0, z - 0.45), (0, 0, z + 0.45), [(0, 2.45), (0.2, 2.85), (0.8, 2.85), (1, 2.45)], 16)
        for i in range(8):
            a = TAU * i / 8
            spun(p, "Detail", polar(2.8, a, z), polar(3.08, a, z), [(0, 0.27), (0.7, 0.27), (1, 0.16)], 6)

    # ---- foot: black octagon with a warning edge and bolt rows
    base = frame((0, 0, -7), X, Y)
    p.slab("Primary", base, box(-5.6, -5.6, 5.6, 5.6, 2.2), 0.95, 0.2)
    p.slab("Secondary", base @ Matrix.Translation((0, 0, 0.9)), box(-4.5, -4.5, 4.5, 4.5, 1.6), 0.3, 0.1)
    for a in (0, 90, 180, 270):
        e, t = polar(1, D(a), 0), polar(1, D(a + 90), 0)
        edge(p, face(e * 5.6 + V3(0, 0, -6.52), t, Z, e), 6.4, 0.75, 0)
        hexrow(p, base, ((e * 5.05 - t * 2.4).x, (e * 5.05 - t * 2.4).y), ((e * 5.05 + t * 2.4).x, (e * 5.05 + t * 2.4).y), 4, 0.95, 0.24)

    # ---- on the foot: hinged shield plates front and back, mesh over the drums left and right
    for s in (-1, 1):
        f = face((0, s * 4.9, -4.5), X, (0, -s * 0.35, 0.94), (0, s * 0.94, 0.35))
        shield(p, f, 5.4, 2.6, "Secondary", "Primary", 0.3, False, False)
        for x in (-1.5, 1.5):
            hinge(p, face((x, s * 5.1, -5.75), X, Z, (0, s, 0)), 0, 0, 1.3, 0.3, 0.1)
            pipe(p, "Hardware", [(x, s * 2.2, -4.0), (x, s * 4.6, -4.4)], 0.34, 6, 1)
        for y in (-1.1, 1.1):
            spun(p, "Detail", (s * 3.5, y, -5.8), (s * 3.5, y, -3.5), [(0, 0.85), (0.85, 0.85), (1, 0.5)], 8)
            spun(p, "Accent", (s * 3.5, y, -5.0), (s * 3.5, y, -4.45), [(0, 0.95), (1, 0.95)], 14)
            pipe(p, "Hardware", [(s * 3.5, y, -3.6), (s * 3.3, y * 0.8, -2.7), (s * 2.1, y * 0.6, -2.9)], 0.3, 6, 3)
        cage(p, face((s * 3.8, 0, -4.7), Y, Z, (s, 0, 0)), 4.4, 2.3, 0.85, 1.1, 0.16, 0.26)

    chips(p, 9, 3, "Secondary", 0.6)
    return b
