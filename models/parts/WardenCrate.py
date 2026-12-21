"""Warden Crate: a prison gate. Two buttressed guard towers in white armor, a spiked portcullis and the furnace behind it."""

from mathutils import Matrix, Vector

from kit.crate import back, ccw, flat, front, mirrored, panel, side, stripes
from kit.kit import Part, box, frame

SIZE = (13.2, 10, 10.4)
LOOK = ("#d6d0bd", "#2a3346", "#e58a1c", "#ffd76a", "#1c2129", "#8f959b")
# The portcullis goes up between the towers.
OPEN = ("slide", (0, 0, 5.6))
move = Matrix.Translation


def body():
    p = Part("WardenCrate", SIZE, seed=31)
    # Base with sockets for the spikes.
    p.slab("Hardware", flat(0, 0, -5.0), box(-6.1, -4.4, 6.1, 4.6, 0.9), 0.95, 0.25)
    stripes(p, "Accent", front(4.6, 0, -4.55), 9.0, 0.5, 14)
    # The cell: back wall, roof block and the light inside.
    p.slab("Secondary", back(-3.9, 0, 0) @ move((0, 0, -1.6)), box(-3.0, -4.3, 3.0, 3.6, 0.4), 1.7, 0.2)
    p.slab("Glow", front(-2.1, 0, -0.9), box(-2.35, -3.2, 2.35, 2.9, 0.2), 0.25, 0.05)
    p.slab("Glow", flat(0, 0.6, -4.1), box(-2.2, -2.5, 2.2, 2.0), 0.14, 0.03)
    p.slab("Secondary", flat(0, -0.9, 2.2), box(-2.6, -2.9, 2.6, 2.5, 0.3), 1.0, 0.2)
    p.fins("Hardware", flat(0, -1.2, 3.1), 3.6, 0.55, 3.6, 6)
    p.slab("Hardware", front(1.5, 0, 2.6), box(-2.3, -0.55, 2.3, 0.55, 0.2), 0.35, 0.1)
    for s in (-1, 1):
        # Tower: a wide foot, a waist and a heavy shoulder that leans out.
        shape = [(2.3, -4.1), (5.7, -4.1), (5.7, -3.1), (5.05, -2.3), (5.05, 1.5), (5.95, 2.6), (5.95, 3.9), (5.0, 4.7), (3.0, 4.7), (2.3, 4.0)]
        shape = mirrored([(s * x, z) for x, z in shape])
        p.slab("Primary", front(-3.7), shape, 7.3, 0.32, both=True)
        # Dark shoulder cap and three collars, so that the tower reads as stacked armor.
        p.slab("Secondary", front(-3.4), mirrored([(s * x, z) for x, z in [(2.7, 4.5), (5.2, 4.5), (4.7, 5.05), (3.2, 5.05)]]), 6.6, 0.16, both=True)
        for z in (-2.0, 1.05):
            p.slab("Hardware", flat(s * 3.68, -0.05, z), box(-1.6, -3.85, 1.6, 3.9, 0.35), 0.42, 0.1)
        # Front: a bolted armor plate, the lamp in its hood and a vent.
        cx = s * 3.7
        panel(p, front(3.6, cx, -0.28), 2.5, 2.2, "Secondary", "Accent", 0.4, 1)
        for i in range(3):
            p.slab("Hardware", front(3.78, cx, -0.78 + i * 0.5), box(-0.62, -0.13, 0.62, 0.13, 0.05), 0.16, 0.04)
        p.slab("Hardware", front(3.6, s * 4.1, 2.95), box(-1.45, -0.85, 1.45, 0.8, 0.3), 0.55, 0.14)
        p.slab("Glow", front(4.12, s * 4.1, 2.9), box(-1.05, -0.4, 1.05, 0.4, 0.12), 0.14, 0.04)
        for k in (-0.42, 0.42):
            p.slab("Hardware", front(4.12, s * 4.1 + k, 2.9), box(-0.07, -0.5, 0.07, 0.5), 0.3, 0.03)
        p.slab("Secondary", frame((s * 4.1, 4.1, 3.65), (-1, 0, 0), (0, 1, -0.35)), [(-1.6, -0.6), (1.6, -0.6), (1.4, 0.55), (-1.4, 0.55)], 0.22, 0.07)
        p.slab("Hardware", front(3.55, s * 4.0, -3.35), box(-1.45, -0.6, 1.45, 0.65, 0.2), 0.5, 0.14)
        for k in (-0.95, 0.95):
            p.bolt(front(4.05, s * 4.0 + k, -3.35), 0, 0, 0, 0.26)
        # Outside: buttress pistons between the foot and the shoulder.
        for y in (-2.0, 2.0):
            p.slab("Hardware", flat(s * 5.65, y, -4.1), box(-0.5, -0.6, 0.5, 0.6, 0.15), 0.7, 0.12)
            p.piston((s * 5.6, y, -3.6), (s * 5.6, y, 2.7), 0.42, 0.42)
        p.vent(side(s * 5.05, 0, -0.4), 2.2, 2.4, 5)
        # The rail that the gate runs in.
        p.slab("Hardware", flat(s * 2.45, 2.75, -4.1), [(-0.35, -0.75), (0.35, -0.75), (0.35, 0.75), (-0.35, 0.75)], 8.0, 0.08)
        # Spikes on the shoulder.
        for y in (-2.4, 0, 2.4):
            p.turned("Detail", (s * 5.75, y, 3.3), (s * 6.5, y, 3.75), [(0, 0.4), (0.15, 0.4), (0.25, 0.28), (1, 0.03)], 10)
    p.vent(back(-3.9 - 0.02, 0, -0.5) , 3.6, 4.0, 7)
    return p


def lid():
    p = Part("WardenCrateLid", SIZE, seed=32)
    y = 2.75
    for x in (-1.5, -0.5, 0.5, 1.5):
        p.turned("Hardware", (x, y, -3.3), (x, y, 2.6), [(0, 0.25), (0.02, 0.31), (0.22, 0.31), (0.23, 0.38), (0.27, 0.38), (0.28, 0.31), (0.72, 0.31), (0.73, 0.38), (0.77, 0.38), (0.78, 0.31), (0.98, 0.31), (1, 0.25)], 16)
        p.turned("Detail", (x, y, -3.25), (x, y, -4.05), [(0, 0.4), (0.2, 0.4), (0.3, 0.3), (1, 0.04)], 12)
    for z in (-2.55, 2.2):
        p.slab("Secondary", front(y - 0.42, 0, z), box(-2.1, -0.36, 2.1, 0.36, 0.1), 0.84, 0.12)
        for x in (-1.75, -1.0, 0, 1.0, 1.75):
            p.rivet(front(y + 0.42, x, z), 0, 0, 0, 0.13)
    # The locking bar, with the lens in the middle that watches you.
    p.slab("Accent", front(y - 0.4, 0, -0.1), mirrored([(-2.15, -0.5), (2.15, -0.5), (2.15, 0.5), (-2.15, 0.5)]), 0.98, 0.14)
    stripes(p, "Hardware", front(y + 0.58, 0, -0.1), 4.1, 0.74, 7)
    c = front(y + 0.5, 0, -0.1)
    p.slab("Hardware", c, box(-1.25, -1.25, 1.25, 1.25, 0.5), 0.5, 0.16)
    a = Vector((0, y + 0.95, -0.1))
    p.turned("Detail", a, a + Vector((0, 0.35, 0)), [(0, 0.95), (0.6, 0.95), (1, 0.82), (1, 0.62), (0.4, 0.6)], 28)
    p.turned("Glow", a, a + Vector((0, 0.24, 0)), [(0, 0.6), (0.6, 0.55), (1, 0.3)], 24)
    for i in range(4):
        at = c @ Matrix.Rotation(1.5708 * i + 0.7854, 4, "Z")
        p.bolt(at, 1.32, 0, 0.5, 0.17)
    return p
