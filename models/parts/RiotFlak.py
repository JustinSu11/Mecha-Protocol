"""Flare Gun: the Riot flak gun. Four short barrels behind a riot shield, with a row of flares on each side."""

from kit.flak import at, base, roof
from kit.kit import Part, box, frame
from kit.weapon import collar, cross, front, right, top

GRADE = "Riot"


def build():
    p = Part("RiotFlak", (12, 30, 14), seed=509)
    base(p, "Pom-pom", box(-5.1, -5.0, 5.1, 5.0, 1.6), box(-5.1, -5.0, 5.1, 5.0, 1.6), (0, 0))
    # The shield has four openings, so it is a cross and a frame.
    for x0, z0, x1, z1 in ((-1.2, -4.6, 1.2, 4.6), (-4.6, -1.25, 4.6, 1.25)):
        p.slab("Primary", front(8.0), box(x0, z0, x1, z1, 0.3), 0.9, 0.2)
    ring = box(-4.6, -4.6, 4.6, 4.6, 1.6)
    p.band("Primary", front(8.0), ring, 0.0, 0.85, 0, 0.95)
    p.band("Accent", front(8.9), ring, 0.15, 0.4, 0, 0.16)
    for z in (-0.35, 0.35):
        p.slab("Accent", front(8.85), box(-3.9, z - 0.12, 3.9, z + 0.12, 0.05), 0.18, 0.04)
    for x, z in ((x, z) for x in (-2.1, 2.1) for z in (-2.15, 2.15)):
        with p.placed(at(x, z)):
            collar(p, "Accent", 11.4, 12.0, 0.95, 0.95, 0.42, sides=22)
            for k in range(3):
                p.turned("Detail", (0, 9.3 + k * 0.6, 1.2), (0, 9.3 + k * 0.6, 1.5), [(0, 0.2), (0.5, 0.2), (1, 0.12)], 8)
    # Flares in loops, like cartridges on a belt. Two of them on each side are lit behind bars.
    for s in (1, -1):
        p.slab("Primary", right(s * 3.9 - 0.9), box(-11.8, -3.3, -5.7, 3.3, 0.8), 1.8, 0.28, both=True)
        for i in range(4):
            y = -10.8 + i * 1.4
            p.turned("Accent", (s * 5.15, y, -2.6), (s * 5.15, y, 1.5), [(0, 0.5), (0.04, 0.62), (0.12, 0.62), (0.14, 0.52), (0.95, 0.52), (1, 0.4)], 16)
            if i % 2:
                p.caged_glow((s * 5.15, y, 1.4), (s * 5.15, y, 2.5), 0.42, 6, "Accent")
                p.turned("Accent", (s * 5.15, y, 2.4), (s * 5.15, y, 2.9), [(0, 0.55), (0.5, 0.55), (1, 0.25)], 14)
            else:
                p.turned("Primary", (s * 5.15, y, 1.4), (s * 5.15, y, 2.6), [(0, 0.5), (0.4, 0.5), (1, 0.12)], 14)
        for z in (-1.7, 0.5):
            p.slab("Primary", right(s * 5.2 - 0.72), box(-11.6, z - 0.35, -5.9, z + 0.35, 0.15), 1.44, 0.14, both=True)
    roof(p, -2.2, 4.4, 3.0, 0.9, chips=0)
    p.slab("Primary", top(4.0), box(-3.0, -12.2, 3.0, -11.6, 0.2), 0.8, 0.15)
    p.slab("Primary", cross(-11.8), box(-3.2, -3.4, 3.2, 3.4, 1.1), 1.2, 0.3, both=True)
    p.vent(top(4.85, 0.2), 2.8, 1.8, 4, "Accent")
    # A grip like a pistol's below the breech.
    p.slab("Primary", right(-0.8), [(-11.4, -3.8), (-12.0, -6.8), (-10.0, -6.8), (-9.0, -5.0), (-8.4, -3.8)], 1.6, 0.35, both=True)
    p.hose([(1.4, -8.0, -4.0), (2.2, -6.8, -5.2), (2.2, -5.0, -5.0), (1.6, -3.6, -4.0)], 0.26)
    return p
