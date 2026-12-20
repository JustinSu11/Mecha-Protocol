"""War Room: the Military CPU. An armored block with a window to the core on every side, a battle plan on its plates and a periscope."""

from mathutils import Vector

from kit.block import BOTTOM, TOP, WALLS, on, quarter, skeleton
from kit.kit import Part, box

GRADE = "Military"


def build():
    p = Part("MilitaryCpu", (20, 20, 20), seed=617)
    skeleton(p)
    # The core: two rings around the vessel, with four lamps behind bars.
    for a, b in (((0, 0, -0.45), (0, 0, 0.45)), ((-0.45, 0, 0), (0.45, 0, 0))):
        p.turned("Accent", a, b, [(0, 4.3), (0.15, 4.75), (0.85, 4.75), (1, 4.3)], 32)
    for x in (1, -1):
        for y in (1, -1):
            p.caged_glow((x * 3.5, y * 3.5, -1.9), (x * 3.5, y * 3.5, 1.9), 0.75, 10, "Accent")
            for z in (1, -1):
                p.turned("Primary", (x * 3.5, y * 3.5, z * 1.8), (x * 3.5, y * 3.5, z * 3.0), [(0, 1.05), (0.5, 1.05), (1, 0.6)], 14)
    for n, face in enumerate(WALLS):
        # Armor below, and a frame around the window above.
        for turn in (2, 3):
            p.armor("Primary", on(face, 8.4, turn), quarter(0.7), 1.1, layer="Primary" if (n + turn) % 2 else None, chips=1)
        for s in (1, -1):
            hole = [(s * x, y) for x, y in ((1.2, 5.1), (5.1, 1.2), (8.5, 1.2), (8.5, 7.2), (7.2, 8.5), (1.2, 8.5))]
            p.band("Primary", face, hole if s > 0 else hole[::-1], 0, 0.95, 8.2, 1.2)
            for k in range(3):
                y = 3.4 + k * 1.75
                p.slab("Accent", on(face, 8.75), box(min(s * 1.9, s * 7.8), y - 0.2, max(s * 1.9, s * 7.8), y + 0.2, 0.08), 0.4, 0.08, both=True)
        # The battle plan: an arrow and a cross on one plate.
        plain = on(face, 9.5, 0, 5.4 if (n + 3) % 2 == 0 else -5.4, -5.2)
        p.slab("Accent", plain, [(-1.7, -1.1), (-1.3, -1.5), (0.5, 0.1), (1.1, -0.5), (1.5, 1.4), (-0.4, 1.0), (0.1, 0.5)], 0.22, 0.05)
    # Hatches on the roof and the floor.
    for turn in range(4):
        p.armor("Primary", on(BOTTOM, 8.4, turn), quarter(0.8), 1.0)
        p.armor("Primary", on(TOP, 8.4, turn), quarter(0.8), 1.0, layer=None, chips=turn % 2)
    p.vent(on(TOP, 9.35, 0, 6.3, 6.1), 2.6, 2.6, 4, "Accent")
    p.vent(on(TOP, 9.35, 2, 6.3, 6.1), 2.6, 2.6, 4, "Accent")
    # The periscope, down at the corner until someone needs it.
    p.turned("Primary", (-6.3, 6.1, 8.8), (-6.3, 6.1, 9.95), [(0, 1.5), (0.3, 1.5), (0.4, 1.15), (0.9, 1.15), (1, 0.95)], 18)
    p.turned("Detail", (-6.3, 6.9, 9.55), (-6.3, 7.5, 9.55), [(0, 0.3), (0.7, 0.3), (1, 0.2)], 12)
    # Cable trunks up the corners.
    for x in (1, -1):
        for y in (1, -1):
            for k in (-0.75, 0.75):
                a, b = Vector((x * 9.05, y * 9.05, -6.4)), Vector((x * 9.05, y * 9.05, 6.4))
                shift = Vector((x * k, -y * k, 0)) * 0.7
                p.turned("Detail", a + shift, b + shift, [(0, 0.3), (1, 0.3)], 10)
            for z in (-5.0, 0.0, 5.0):
                p.slab("Primary", on(TOP, z - 0.5), [(x * u, y * v) for u, v in ((8.2, 9.75), (9.75, 8.2), (8.4, 7.6), (7.6, 8.4))][:: x * y * -1], 1.0, 0.15, both=True)
    return p
