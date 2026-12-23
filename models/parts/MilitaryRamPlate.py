"""MilitaryRamPlate: a bolted two-face olive dozer wedge with two ram studs, on sprung struts in front of a back plate."""

from kit.kit import inset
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


def face(x):
    """How far forward the wedge reaches at x."""
    return 3.0 - 3.5 * abs(x) / 12


def plank(p, ch, s, outline, off, thick, c=0.2):
    """A plate that lies on one face of the wedge: its outline in (distance from the ridge, height)."""
    top = [(q.x, q.y) for q in inset(outline, c)]
    rings = []
    for pts, d in ((outline, off - thick), (outline, off - c), (top, off)):
        rings.append([(s * x, face(x) + d, z) for x, z in pts])
    p.loft(ch, FLAT, rings)


def on(s, x, z, off):
    """A frame on one face, growing out of it, with its text the right way round."""
    return FR((s * x, face(x) + off, z), (s * 3.5 / 12, 1, 0), Z)


def build():
    b = Remake("MilitaryRamPlate", (24, 8, 16), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    b.shine = dict(Primary=(0.3, 0.5), Secondary=(0.3, 0.55), Accent=(0.1, 0.5), Detail=(0.85, 0.35), Hardware=(0.65, 0.45))

    for s in (-1, 1):
        # dark backing that shows in the gaps
        plank(p, "Hardware", s, [(0.1, -7.0), (11.6, -7.0), (11.6, 3.3), (7.9, 6.9), (0.1, 6.9)], -0.9, 0.6, 0.1)
        # the face: an inner and an outer plate with an exact gap, each with a second facet
        inner = [(0.75, -4.6), (6.2, -4.6), (6.2, 6.3), (5.4, 7.15), (1.55, 7.15), (0.75, 6.3)]
        outer = [(6.5, -4.6), (11.95, -4.6), (11.95, 3.4), (8.2, 7.15), (6.5, 7.15)]
        plank(p, "Primary", s, inner, -0.4, 0.7, 0.22)
        plank(p, "Primary", s, outer, -0.4, 0.7, 0.22)
        plank(p, "Primary", s, [(2.0, 2.0), (5.2, 2.0), (5.2, 6.0), (2.0, 6.0)], -0.18, 0.35, 0.18)
        plank(p, "Secondary", s, [(7.3, -3.6), (10.9, -3.6), (10.9, 3.0), (8.0, 5.9), (7.3, 5.9)], -0.18, 0.35, 0.2)
        # flush bolt rows
        for x, z0, z1, n in ((1.25, -3.9, 5.9, 8), (5.75, -3.9, 5.9, 8), (6.95, -3.9, 6.5, 8), (11.45, -3.9, 2.9, 6)):
            for i in range(n):
                flush(p, on(s, x, z0 + (z1 - z0) * i / (n - 1), -0.4), 0, 0, 0, 0.22)
        # ribbed cover on the outer plate
        ribbed(p, on(s, 9.1, -0.3, -0.2), 2.9, 4.6, "Primary", 0.25, 3)
        # quick latches across the gap
        for z in (-2.6, 3.6):
            latch(p, FR((s * 6.35, face(6.35) - 0.3, z), (s * 3.5 / 12, 1, 0), (s, -3.5 / 12, 0)), 0.8)
        # the heavier bottom lip
        plank(p, "Secondary", s, [(0.2, -8.0), (11.2, -8.0), (12.0, -7.2), (12.0, -4.9), (0.2, -4.9)], 0.0, 1.25, 0.35)
        for x in (1.5, 6.2, 10.6):
            plank(p, "Hardware", s, [(x - 0.75, -7.55), (x + 0.75, -7.55), (x + 0.75, -5.35), (x - 0.75, -5.35)], 0.12, 0.2, 0.08)
            plank(p, "Primary", s, [(x - 0.55, -7.35), (x + 0.55, -7.35), (x + 0.55, -5.55), (x - 0.55, -5.55)], 0.3, 0.3, 0.15)
        for i in range(6):
            x = [2.9, 3.85, 4.8, 7.6, 8.4, 9.2][i]
            flush(p, on(s, x, -6.45, 0.0), 0, 0, 0, 0.27)

        # a short blunt ram stud in a bolted collar
        x, z = 3.7, -1.2
        y = face(x)
        spun(p, "Secondary", (s * x, y - 0.9, z), (s * x, y + 0.2, z), [(0, 2.05), (0.75, 2.05), (1, 1.75)], 14)
        spun(p, "Hardware", (s * x, y, z), (s * x, 3.4, z), [(0, 1.42), (1, 1.42)], 14)
        spun(p, "Detail", (s * x, 3.0, z), (s * x, 4.0, z), [(0, 1.5), (0.7, 1.5), (1, 1.15)], 14)
        for i in range(8):
            a = TAU * i / 8
            flush(p, FR((s * x + math.cos(a) * 1.75, y + 0.2, z + math.sin(a) * 1.75), Y, Z), 0, 0, 0, 0.2)
        # lifting eye on the top edge
        eye(p, (s * 4.0, face(4.0) - 0.85, 7.05), Z, 0.55, X)

        # frame rails behind the face, springs and struts to the back plate
        for z in (-5.9, 0.0, 5.0):
            rings = [[(s * x, face(x) + d, z + h) for d, h in ((-2.1, -0.55), (-1.35, -0.55), (-1.35, 0.55), (-2.1, 0.55))] for x in (0.0, 11.3 if z < 2 else 9.0)]
            p.loft("Hardware", FLAT, rings)
        p.slab("Secondary", frame((s * 10.6, face(10.6) - 1.75, 0), Y, Z) @ Matrix.Translation((0, 0, -0.4)), box(-0.75, -6.6, 0.75, 3.8, 0.4), 0.8, 0.18)
        for z in (-3.6, 3.4):
            a, c = V(s * 6.8, -2.9, z), V(s * 6.8, face(6.8) - 1.4, z)
            spring(p, a, c, 1.25, 5, 0.27)
            for e, d in ((a, 1), (c, -1)):
                spun(p, "Secondary", e, e + V(0, 0.45 * d, 0), [(0, 1.75), (0.6, 1.75), (1, 1.4)], 14)
        braid(p, [(s * 7.4, -2.9, -5.0), (s * 9.4, -2.5, -4.4), (s * 9.8, -2.2, -2.0), (s * 10.3, face(10.3) - 1.8, -1.2)], 0.32, "Detail", "Hardware")

    # the ridge: a bolted spine down the middle
    for z0, z1 in ((-4.6, 1.1), (1.4, 7.1)):
        rings = [[(x, y, z) for x, y in ((-0.85, 2.45), (-0.3, 3.0), (0.3, 3.0), (0.85, 2.45), (0.4, 2.0), (-0.4, 2.0))] for z in (z0, z1)]
        p.loft("Secondary", FLAT, rings)
        for i in range(4):
            flush(p, FR((0, 2.98, z0 + 0.6 + (z1 - z0 - 1.2) * i / 3), Y, Z), 0, 0, 0, 0.22)
    # stencils and marks
    stencil(p, on(1, 3.6, 4.0, -0.18), "05", 2.1)
    stencil(p, on(-1, 3.6, 4.0, -0.18), "15", 2.1)

    # the back plate, joined to the mech: two ribbed covers, cooling fins between them, a bolt row along both sides
    p.slab("Secondary", FR((0, -2.9, 0), (0, -1, 0), Z), box(-5.4, -5.7, 5.4, 5.7, 1.6), 0.65, 0.22)
    for u in (-3.45, 3.45):
        ribbed(p, FR((u, -3.55, 0), (0, -1, 0), Z), 3.2, 8.6, "Primary", 0.14, 2)
    p.slab("Hardware", FR((0, -3.5, 0), (0, -1, 0), Z), box(-1.6, -4.6, 1.6, 4.6, 0.5), 0.12, 0.04)
    for k in range(9):
        p.slab("Detail", FR((0, -3.55, -3.6 + 0.9 * k), (0, -1, 0), Z), box(-1.35, -0.17, 1.35, 0.17, 0.1), 0.4, 0.06)
    for x in (-5.05, 5.05):
        for i in range(5):
            flush(p, FR((x, -3.55, -4.0 + 2.0 * i), (0, -1, 0), Z), 0, 0, 0, 0.32)
    # top and bottom mounting ears
    for x in (-3.6, 0.0, 3.6):
        for z in (-5.9, 5.9):
            p.slab("Primary", frame((x, -2.9, z), X, Z), box(-1.0, -0.55, 1.0, 0.55, 0.3), 0.8, 0.18)
            flush(p, FR((x, -2.9, z + (0.55 if z > 0 else -0.55)), (0, 0, 1 if z > 0 else -1), Y), 0, -0.4, 0, 0.28)
    return b
