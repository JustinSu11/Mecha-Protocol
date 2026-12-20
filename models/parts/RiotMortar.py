"""Checkpoint: the Riot mortar. A huge bore behind riot shields, with a striped barrier in front."""

from mathutils import Matrix

from kit.kit import Part, box
from kit.mortar import DECK, base, pipe
from kit.weapon import bottom, collar, cross, front, top

GRADE = "Riot"


def build():
    p = Part("RiotMortar", (16, 20, 20), seed=421)
    base(p, "Siege mortar", box(-4.6, -7.0, 4.6, 3.7, 1.6), 0)
    with p.placed(pipe("Siege mortar")):
        collar(p, "Primary", -3.0, -0.1, 4.85, 4.85, 1.25, sides=8, chamfer=0.3)
        collar(p, "Accent", -2.2, -0.9, 4.85, 4.85, 1.5, sides=8, chamfer=0.16)
        collar(p, "Primary", -10.6, -8.4, 4.7, 4.7, 0.45, sides=36)
        # Slots in the jacket under the shields.
        for i in range(5):
            p.slab("Detail", bottom(-4.85), box(-2.6, -7.6 + i * 0.85, 2.6, -7.2 + i * 0.85, 0.1), 0.35, 0.08)
    # Three riot shields in front, each with a viewing slit.
    for x, turn in ((-4.75, 0.35), (0.0, 0.0), (4.75, -0.35)):
        m = front(7.6 - abs(x) * 0.17, x) @ _turn(turn if x else 0.0)
        p.armor("Primary", m, box(-2.2, -7.2, 2.2, -0.6, 0.9), 0.75, rivets=False)
        p.band("Accent", m, box(-1.3, -2.9, 1.3, -1.9, 0.3), 0, 0.25, 0.72, 0.3)
        p.vent(m @ _at(0, -5.1, 0.72), 2.4, 1.5, 3, "Accent")
    # The barrier arm, with blocks for stripes.
    p.slab("Primary", front(8.2), box(-7.0, -4.3, 7.0, -3.4, 0.2), 0.6, 0.12)
    for i in range(6):
        x = -6.0 + i * 2.2
        p.slab("Accent", front(8.7), [(x - 0.2, -4.42), (x + 0.8, -4.42), (x + 1.3, -3.28), (x + 0.3, -3.28)], 0.28, 0.06)
    for x in (-6.4, 6.4):
        p.turned("Accent", (x, 7.2, -3.85), (x, 9.1, -3.85), [(0, 0.8), (0.7, 0.8), (0.75, 0.55), (1, 0.45)], 16)
    # The light behind bars on each side, at the back.
    for x in (-1, 1):
        p.slab("Primary", top(DECK - 0.05), [(x * 4.2 - 1.6, -9.0), (x * 4.2 + 1.6, -9.0), (x * 4.2 + 1.6, -5.4), (x * 4.2 - 1.6, -5.4)], 2.4, 0.3)
        p.caged_glow((x * 4.2, -8.4, -4.6), (x * 4.2, -6.0, -4.6), 0.75, 8, "Accent")
        for y in (-8.7, -6.0):
            p.slab("Accent", cross(y + 0.3, x * 4.2), box(-0.95, -5.0, 0.95, -3.75, 0.35), 0.35, 0.08, both=True)
    p.hose([(-2.9, -8.0, -5.8), (0, -8.6, -5.0), (2.9, -8.0, -5.8)], 0.26)
    return p


def _at(x, y, z=0.0):
    return Matrix.Translation((x, y, z))


def _turn(angle):
    return Matrix.Rotation(angle, 4, "Y")
