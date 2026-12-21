"""Last Light: the God flak gun. A lighthouse lantern room on the gun's back, with a Fresnel lens that burns, a red cone roof and a railed gallery, on worn and patched armor."""

import math
from mathutils import Matrix, Vector
from kit.kit import Part, box
from kit.flak import at, base
from kit.weapon import SIDES, collar, top, right, left, flank, cross

GRADE = "God"
GLOW = "#f7c97a"
SIZE = (12, 30, 14)

Y = -2.2


def ring(r, n, rot=0.0):
    return [(math.cos(rot + math.tau * i / n) * r, math.sin(rot + math.tau * i / n) * r) for i in range(n)]


def build():
    p = Part("GodFlak", SIZE, seed=4401)
    plate = ring(5.3, 8, math.pi / 8)
    base(p, "Flak", plate, plate, (3, 2))
    # Gallery deck with red band.
    p.slab("Accent", top(4.1, Y), p.chipped(ring(3.3, 8, math.pi / 8), 2, 0.5), 0.45, 0.12)
    p.slab("Primary", top(4.55, Y), ring(3.0, 8, math.pi / 8), 0.2, 0.06)
    p.rivets(top(4.1, Y), [Vector(v) for v in ring(3.05, 8, math.pi / 8)], 0.45)
    # Gallery railing: 16 posts, 2 rails.
    for i, (x, y) in enumerate(ring(3.05, 16)):
        h = 5.2 if i == 5 else 5.55
        p.turned("Detail", (x, Y + y, 4.75), (x, Y + y, h), [(0, 0.1), (0.1, 0.08), (0.9, 0.08), (1, 0.11)], 6)
    for z in (5.15, 5.55):
        p.band("Detail", top(z, Y), ring(3.12, 24), 0, 0.1, 0, 0.07)
    # Lens drum: Fresnel grooves, glowing.
    prof = []
    for k in range(7):
        t = k / 6
        prof += [(min(t, 1), 1.85 - abs(t - 0.5) * 0.3), (min(t + 0.06, 1), 1.72 - abs(t - 0.5) * 0.3)]
    p.turned("Glow", (0, Y, 4.75), (0, Y, 6.05), prof[:-1] + [(1, 1.7)], 24)
    # Glazing frame: 8 bars, 2 rings.
    for x, y in ring(2.05, 8, math.pi / 8):
        p.turned("Detail", (x, Y + y, 4.75), (x, Y + y, 6.1), [(0, 0.1), (1, 0.1)], 6)
    for z in (5.2, 5.6):
        p.band("Detail", top(z, Y), ring(2.12, 16, math.pi / 16), 0, 0.12, 0, 0.08)
    # Cone roof: 8 ribs, vent ball, rod.
    p.turned("Accent", (0, Y, 6.05), (0, Y, 6.7), [(0, 2.35), (0.15, 2.25), (0.3, 2.0), (0.75, 0.85), (1, 0.3)], 24)
    for x, y in ring(1.0, 8):
        p.horn("Accent", [(x * 2.2, Y + y * 2.2, 6.1), (x * 1.3, Y + y * 1.3, 6.5), (x * 0.4, Y + y * 0.4, 6.72)], [0.09, 0.08, 0.06], 6)
    p.ball("Detail", (0, Y, 6.72), 0.2, 12)
    p.turned("Detail", (0.35, Y - 0.35, 6.4), (0.35, Y - 0.35, 6.98), [(0, 0.05), (1, 0.03)], 6)
    # Lantern struts and pistons.
    for s in (1, -1):
        p.turned("Hardware", (s * 2.2, Y - 2.6, 4.1), (s * 2.2, Y - 2.6, 4.55), [(0, 0.35), (0.5, 0.42), (1, 0.32)], 10)
        p.piston((s * 2.6, Y - 4.6, 4.15), (s * 2.3, Y - 2.5, 4.5), 0.22, 0.4)
    # Barrel bands, red and white.
    for x in (-2.3, 2.3):
        with p.placed(at(x)):
            for k in range(4):
                collar(p, "Accent" if k % 2 == 0 else "Primary", 6.0 + k * 1.7, 7.4 + k * 1.7, 1.25, 1.25, 0.3, sides=26)
                p.ring_of_bolts(cross(6.0 + k * 1.7), 1.45, 6, 0, 0.12)
    # Worn armor: chipped plates, welded patches, hoses.
    outline = [(-12.2, -2.4), (-10.4, -3.8), (-5.6, -3.8), (-5.6, 3.8), (-10.4, 3.8), (-12.2, 2.4)]
    flank(p, 3.1, outline, 0.6, "Primary", layer="Accent", chips=5)
    p.patch("Primary", right(3.86), -8.4, 1.9, 1.8, 1.4, 0.25, welded=True)
    p.patch("Accent", left(-3.86), 8.6, -1.6, 1.6, 1.2, -0.2, welded=False)
    p.patch("Primary", left(-3.86), 10.8, 1.5, 1.2, 1.0, 0.3, welded=True)
    p.vent(right(3.86) @ Matrix.Translation((-10.5, -1.4, 0)), 1.6, 1.8, 4)
    # Roof armor behind the lantern, layered, with cooling fins.
    p.armor("Primary", top(4.1), [(-2.9, -11.8), (2.9, -11.8), (2.9, -6.6), (2.2, -5.8), (-2.2, -5.8), (-2.9, -6.6)], 0.5, layer="Accent", chips=3)
    p.fins("Hardware", top(4.85, -8.6), 2.6, 0.7, 2.6, 6)
    # Recoil buffers under each barrel, bare.
    for x in (-2.3, 2.3):
        p.piston((x, 1.2, -1.9), (x, 6.4, -1.5), 0.32, 0.45)
    for s in (1, -1):
        p.hose([(s * 3.0, -11.4, 3.6), (s * 3.7, -9.0, 4.4), (s * 3.2, Y - 3.0, 4.6)], 0.2, "Detail")
    return p

