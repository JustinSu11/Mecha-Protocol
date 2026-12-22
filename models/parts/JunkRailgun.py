"""Rebar Rifle: the Junk railgun. Patched shells of concrete and rust, held together by rebar that bridges every gap and sticks
out at the muzzle."""

from mathutils import Vector

from kit.kit import Part
from kit.railgun import cuff, gun
from kit.shell import CHIPS, chips
from kit.weapon import left, right

GRADE = "Junk"
MUZZLE = (0, 21.0, 0)
#         dirty concrete, orange rust, old yellow paint, black iron, tie wire
COLORS = ("#8f897c", "#9a4a20", "#c08f2c", "#1b1b1c", "#7a6a58")


def rebar(p, points, r=0.32, step=1.0):
    """A bar with ribs around it."""
    path = [Vector(q) for q in points]
    p.horn("Secondary", path, [r], 8)
    for a, b in zip(path, path[1:]):
        d = b - a
        n = int(d.length / step)
        for i in range(n):
            c = a + d * ((i + 0.5) / n)
            p.turned("Secondary", c - d.normalized() * 0.09, c + d.normalized() * 0.09, [(0, r * 0.95), (0.5, r * 1.28), (1, r * 0.95)], 6)


def build():
    p = Part("JunkRailgun", (10, 48, 10), seed=211)
    upper, lower = gun(p, 1, strip="Secondary")
    with p.group("Rebar over the gaps"):
        for x in (-1.0, 0.0, 1.0):
            rebar(p, [upper(0.255) @ Vector((x, 0, 0.1)), upper(0.31) @ Vector((x, 0, 0.6)), upper(0.375) @ Vector((x, 0, 0.1))])
            rebar(p, [upper(0.755) @ Vector((x * 0.7, 0, 0.1)), upper(0.81) @ Vector((x * 0.7, 0, 0.7)), upper(0.875) @ Vector((x * 0.7, 0, 0.1))], 0.27)
    with p.group("Bare rebar at the muzzle"):
        for x, y, z, lean in ((-0.55, 24.0, 1.75, 0.35), (0.55, 23.7, 1.9, -0.1), (-0.5, 22.4, -1.85, -0.35), (0.5, 23.4, -1.7, 0.1)):
            rebar(p, [(x, 16.5 if z > 0 else 15.0, z), (x, 21.0, z), (x * 1.3, y - 0.2, z + lean)], 0.3)
    with p.group("Rebar cage"):
        for x in (-2.75, 2.75):
            for z in (-1.7, 0.0, 1.7):
                rebar(p, [(x * 0.7, -21.0, z * 0.7), (x, -18.6, z), (x, -1.0, z)])
            for y in (-16.8, -12.6, -8.4, -4.6):
                rebar(p, [(x * 0.85, y, -2.6), (x * 1.08, y, -1.9), (x * 1.08, y + 0.15, 1.9), (x * 0.85, y + 0.15, 2.6)], 0.27)
    with p.group("Yellow clamps"):
        cuff(p, 12.6, 1, 1.75, 3.75)
        cuff(p, 10.4, -1, 1.65, 3.5)
    with p.group("Bolted patches"):
        p.patch("Secondary", right(1.75, 9.2, 2.3), 0, 0, 2.6, 1.3, 0.12)
        p.patch("Accent", left(-1.72, 6.6, 2.5), 0, 0, 2.4, 1.3, -0.1)
    chips(p, CHIPS[0], 5)
    return p
