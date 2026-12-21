"""Horizon Breach: the Siege railgun. A trebuchet: two long beams of old timber with iron bands, an axle between two A-frames,
and a crate of rocks as the counterweight."""

from mathutils import Vector

from kit.blend import core, scars, side_mount
from kit.kit import Part, box
from kit.railgun import rails, scope
from kit.weapon import SIDES, bottom, cross, flip, out, right, top

GRADE = "Siege"
MUZZLE = (0, 23.0, 0)
GLOW = "#ff9a3c"
#         tarred oak, pale rope, forged iron, black, rock
COLORS = ("#6b4a2b", "#b09a6c", "#5d6066", "#1a1918", "#77746c")


def timber(p, a, b, w, h, up=(0, 0, 1), channel="Primary"):
    """A squared beam from a to b with a dark end grain."""
    a, b = Vector(a), Vector(b)
    p.bent(channel, [a, a.lerp(b, 0.5), b], [w] * 3, h, Vector(up).cross(b - a), 0.16)


def lash(p, y, z, w, h, turns=3):
    """Rope wound around a beam that runs along the gun."""
    for i in range(turns):
        p.loop("Secondary", [(a, y + (i - (turns - 1) / 2) * 0.46, b + z) for a, b in box(-w - 0.12, -h - 0.12, w + 0.12, h + 0.12, 0.3)], 0.25, 8)


def build():
    p = Part("SiegeRailgun", (10, 48, 10), seed=239)
    with p.group("Black core with the light strip"):
        core(p, -17.0, 6.4, 1.95)
    with p.group("Shared weapon mount"):
        side_mount(p, "Accent", side=5.0, inner=2.35)
    with p.group("Two long timbers"):
        rails(p, "Primary", [(-4.4, 1.25), (23.4, 1.25), (24, 1.6), (24, 2.6), (23.6, 2.95), (-4.4, 2.95)], 1.15, y1=22.8)
        for s in (1, -1):
            for side, sg in SIDES:
                for z, y0, y1 in ((1.75, 6.4, 13.0), (2.35, 9.0, 19.4)):
                    p.slab("Hardware", side(1.13 * sg), flip([(y0, z - 0.05), (y1, z - 0.05), (y1, z + 0.05), (y0, z + 0.05)], s)[:: 1] if sg > 0 else flip([(-y1, z - 0.05), (-y0, z - 0.05), (-y0, z + 0.05), (-y1, z + 0.05)], s), 0.06, 0.02)
            scars(p, out(s)(2.95 * s, 13), 0.7, 6.0, 6, "Hardware")
    with p.group("Iron bands"):
        for s in (1, -1):
            for y in (5.6, 14.6, 22.6):
                hoop = [(-1.3, 1.35), (-1.3, 2.75), (-1.0, 3.1), (1.0, 3.1), (1.3, 2.75), (1.3, 1.35)]
                p.bent("Accent", [Vector((a, y, b * s)) for a, b in hoop], [1.1] * 6, 0.34, (0, 1, 0))
                for side, sg in SIDES:
                    p.bolt(side(1.45 * sg), y * sg, 2.1 * s, 0, 0.28)
    with p.group("Rope lashings"):
        for s in (1, -1):
            for y in (10.0, 18.6):
                lash(p, y, 2.21 * s, 1.15, 0.73)
    with p.group("A-frames and axle"):
        for x in (-3.3, 3.3):
            for y0, y1 in ((-16.4, -12.0), (-6.4, -10.8)):
                timber(p, (x, y0, -4.4), (x, y1, 3.6), 1.1, 1.3, (1, 0, 0))
            timber(p, (x, -15.4, -1.9), (x, -7.4, -1.9), 0.9, 0.9, (1, 0, 0))
            timber(p, (x, -17.0, -4.35), (x, -5.4, -4.35), 1.2, 1.1, (1, 0, 0))
        p.turned("Accent", (-4.6, -11.4, 2.5), (4.6, -11.4, 2.5), [(0, 0.7), (0.03, 1.0), (0.1, 1.0), (0.1, 0.65), (0.9, 0.65), (0.9, 1.0), (0.97, 1.0), (1, 0.7)], 16)
        for y in (-15.4, -7.4):
            timber(p, (-3.6, y, -3.6), (3.6, y, -3.6), 0.9, 1.0, (0, 1, 0))
        for x in (-3.3, 3.3):
            for i in range(3):
                p.loop("Secondary", [(x + a, -11.4 + b, 1.2 + i * 0.44) for a, b in box(-0.85, -1.75, 0.85, 1.75, 0.4)], 0.24, 8)
    with p.group("Counterweight crate"):
        for x in (-3.9, 3.3):
            for i in range(4):
                p.slab("Primary", right(x), p.chipped(box(-23.7, -4.3 + i * 1.9, -17.0, -2.6 + i * 1.9, 0.12), 1, 0.4), 0.6, 0.1, both=True)
        for y in (-17.0, -23.3):
            for i in range(4):
                p.slab("Primary", cross(y), box(-3.6, -4.25 + i * 1.9, 3.6, -2.65 + i * 1.9, 0.12), 0.6, 0.1, both=True)
        p.slab("Hardware", bottom(-4.0, -20.3), box(-3.5, -3.1, 3.5, 3.1), 0.5, 0.1)
        p.slab("Hardware", top(-3.5, -20.3), box(-3.4, -3.0, 3.4, 3.0), 5.2, 0.1)
    with p.group("Crate irons"):
        for x in (-3.55, 3.55):
            for y in (-23.3, -17.3):
                p.slab("Accent", top(-4.6, y, x), box(-0.62, -0.62, 0.62, 0.62, 0.1), 8.0, 0.1)
        for side, s in SIDES:
            p.slab("Accent", side(3.85 * s), [(a * s, b) for a, b in box(-23.0, -1.2, -17.6, -0.3)][:: s], 0.25, 0.06)
    with p.group("Rocks"):
        for x, y, r in ((-1.9, -18.7, 1.5), (1.6, -18.9, 1.7), (-0.1, -20.2, 1.6), (-1.8, -21.7, 1.6), (1.8, -21.6, 1.5)):
            p.boulder("Detail" if r == 1.5 else "Accent", (x, y, 2.2), (r, r * 0.95, r * 0.9))
        p.turned("Glow", (0, -20.3, 1.6), (0, -20.3, 1.8), [(0, 2.7), (1, 2.7)], 12)
    with p.group("Spyglass scope"):
        scope(p, 4.1, y0=-9.6, y1=2.6)
        for y in (-6.4, -0.6):
            p.slab("Hardware", right(-0.6), [(y - 0.9, 2.6), (y + 0.9, 2.6), (y + 0.45, 3.5), (y + 0.45, 4.6), (y - 0.45, 4.6), (y - 0.45, 3.5)], 1.2, 0.1, both=True)
    return p
