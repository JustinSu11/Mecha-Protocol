"""Powder Keg: the Siege splash launcher. An oak wine barrel with iron hoops is the wide barrel, and two kegs of powder ride behind it."""

import math


from kit.blend import FLAT, scars, spot
from kit.kit import Part
from kit.launcher import barrel, base, plate, shell
from kit.weapon import collar, cross, top

GRADE = "Siege"
MUZZLE = (0, 14, 0)
GLOW = "#ffa436"
#         aged oak, iron hoop, wine-stained oak, black, rope
COLORS = ("#8a6238", "#5b5f63", "#5d2a2c", "#1a1a1b", "#b59b6c")


def staves(p, channel, at, r0, r1, count, thick=0.7, other=None):
    """A barrel of separate staves. `at` gives (length, bulge from 0 to 1) and a frame turns (x, y, z) into the gun."""
    (y0, y1, x, z) = at
    for i in range(count):
        a0, a1 = math.tau * (i + 0.05) / count, math.tau * (i + 0.95) / count
        rings = []
        for t in (0, 0.2, 0.5, 0.8, 1):
            r = r0 + (r1 - r0) * math.sin(math.pi * t) - (0.0 if 0 < t < 1 else 0.05)
            y = y0 + (y1 - y0) * t
            q = [spot(a0, r, y), spot((a0 + a1) / 2, r * 1.012, y), spot(a1, r, y), spot(a1, r - thick, y), spot(a0, r - thick, y)]
            rings.append([(v.x + x, v.y, v.z + z) for v in q])
        p.loft(other if other and i % 5 == 2 else channel, FLAT, rings)


def build():
    p = Part("SiegeLauncher", (14, 28, 14), seed=411)
    base(p, "Accent")
    with p.group("Upper and lower shell"):
        scars(p, top(5.72, 1.6), 1.6, 1.8, 6)
    with p.group("Oak barrel of 18 staves"):
        staves(p, "Primary", (4.6, 13.2, 0, 0), 5.75, 6.55, 18, 0.9, "Accent")
        p.turned("Hardware", (0, 4.4, 0), (0, 5.4, 0), [(0, 5.0), (1, 5.4)], 36)
        barrel(p, "Hardware", [(5.2, 5.3), (12.8, 5.3)], 0.3, 5.8)
    with p.group("Iron hoops"):
        for y, r, w in ((5.0, 5.88, 0.7), (6.7, 6.32, 0.55), (10.6, 6.32, 0.55)):
            collar(p, "Secondary", y, y + w, r, r, 0.26, sides=44, chamfer=0.08)
            for a in (0.5, 0.62, 2.6, 2.72):
                p.turned("Detail", spot(a, r + 0.2, y + w / 2), spot(a, r + 0.42, y + w / 2), [(0, 0.2), (1, 0.12)], 6)
        barrel(p, "Secondary", [(12.3, 6.0), (12.4, 6.45), (13.7, 6.75), (14, 6.55)], 1.35, 12.4, 44, floor=False)
    with p.group("Loaded round shell"):
        shell(p, "Accent", (0, 8.4, 0), 4.5)
    with p.group("Bung and burning fuse"):
        p.turned("Detail", (0, 8.6, 6.3), (0, 8.6, 6.98), [(0, 0.75), (0.7, 0.7), (1, 0.55)], 14)
    with p.group("Iron cradle"):
        plate(p, "Hardware", -13.0, -6.0, 5.6, 3.2, 0.8, 0.35, 0, -2.6)
        for y in (-11.6, -8.0):
            p.bent("Secondary", [(-6.5, y, 1.4), (-6.0, y, -1.0), (-3.2, y, -2.3), (0, y, -0.4), (3.2, y, -2.3), (6.0, y, -1.0), (6.5, y, 1.4)], [0.9] * 7, 0.4, (0, 1, 0), 0.1)
        for i in range(4):
            x = (i - 1.5) * 2.4
            p.bolt(cross(-13.0, x, -4.2), 0, 0, 0, 0.36)
    with p.group("Two powder kegs"):
        for s in (-1, 1):
            staves(p, "Primary", (-13.6, -6.4, s * 3.3, 1.5), 2.7, 3.2, 12, 0.6, "Accent")
            for y, r in ((-13.4, 2.78), (-11.8, 3.12), (-8.7, 3.12), (-7.1, 2.78)):
                p.turned("Secondary", (s * 3.3, y, 1.5), (s * 3.3, y + 0.5, 1.5), [(0, r - 0.4), (0.05, r + 0.14), (0.95, r + 0.14), (1, r - 0.4)], 30)
            p.turned("Accent", (s * 3.3, -13.3, 1.5), (s * 3.3, -6.7, 1.5), [(0, 2.5), (1, 2.5)], 24)
            p.turned("Secondary", (s * 3.3, -13.2, 0.4), (s * 3.3, -14, 0.4), [(0, 0.7), (0.4, 0.7), (0.5, 0.45), (1, 0.45)], 12)
        fuse = [(-3.3, -10.0, 4.4), (-3.2, -9.8, 5.4), (-1.2, -9.4, 6.2), (1.2, -10.4, 6.1), (3.2, -10.2, 5.4), (3.3, -10.0, 4.4)]
        p.horn("Hardware", fuse, [0.32] * 3, 8)
        p.ball("Glow", (0, -9.9, 6.2), 0.62, 12)
    return p
