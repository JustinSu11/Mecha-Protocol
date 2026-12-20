"""Scrap Frame: the Junk frame. A plain block of cast plates from old machines, with a hatch, a vent and a fuse box left on."""

from mathutils import Matrix, Vector

from kit.block import BACK, FACES, FRONT, LEFT, RIGHT, TOP, on, quarter, skeleton
from kit.kit import Part, box

GRADE = "Junk"
# The corners, as (face, turn), that only get a plain sheet, because something from an old machine sits there.
PLAIN = {(0, 0), (1, 1), (2, 1), (3, 1), (3, 2), (4, 3)}


def build():
    p = Part("JunkFrame", (20, 20, 20), seed=631)
    p.rays = 1200
    p.keeps = 1.0
    skeleton(p)
    for n, face in enumerate(FACES):
        for turn in range(4):
            kind = (n * 3 + turn) % 4
            low = 0.35 + 0.15 * ((n + turn) % 3)
            p.slab("Primary", on(face, 7.5, turn), p.chipped(quarter(low, 8.6, 1.3, 4.5), 1), 1.0, 0.25, both=True)
            at = on(face, 8.4, turn)
            if (n, turn) in PLAIN:
                p.slab("Primary", at, quarter(0.8, 8.7, 1.8, 5.0), 0.45, 0.16)
            elif kind == 0:
                # A thick casting with its trim still on.
                p.armor("Primary", at, quarter(0.9, 8.7, 2.0, 5.1), 0.95, chips=2)
            elif kind == 1:
                # A ribbed cover.
                p.slab("Primary", at, quarter(0.8, 8.7, 1.8, 5.0), 0.45, 0.16)
                for y in (2.2, 4.0, 5.8):
                    p.slab("Accent", at, box(5.3, y - 0.4, 8.2, y + 0.4, 0.14), 1.0, 0.18)
                p.bolt(at, 2.2, 7.0, 0.45, 0.4)
                p.bolt(at, 7.0, 7.4, 0.45, 0.3)
            elif kind == 2:
                # Two sheets that don't line up.
                p.slab("Primary", at, p.chipped(quarter(0.6, 8.8, 1.2, 5.2), 2), 0.6, 0.18)
                p.patch("Accent", on(face, 9.0, turn), 6.2, 6.0, 3.4, 2.4, 0.5, (n + turn) % 2 == 0)
            else:
                # An open corner with a strap over the cage.
                strap = at @ Matrix.Translation((6.0, 6.0, 0)) @ Matrix.Rotation(-0.785, 4, "Z")
                p.slab("Accent", strap, box(-3.3, -0.75, 3.3, 0.75, 0.25), 0.85, 0.18)
                for x in (-2.5, 2.5):
                    p.bolt(strap, x, 0, 0.85, 0.34)
    # Left over from the machines: a vent, a fuse box with a lever, a pipe with two flanges, and a lifting hook.
    p.vent(on(RIGHT, 8.8, 0, -6.5, 6.2), 3.4, 2.8, 4, "Accent")
    p.slab("Primary", on(FRONT, 8.4, 0, 6.4, 6.4), box(-1.9, -1.6, 1.9, 1.6, 0.35), 1.45, 0.25)
    p.horn("Accent", [FRONT @ Vector(v) for v in ((6.0, 5.6, 9.5), (6.1, 6.6, 9.75), (6.8, 7.3, 9.6))], [0.3, 0.24, 0.3], 8)
    pipe = [(0, 0.95), (0.05, 0.95), (0.06, 0.6), (0.94, 0.6), (0.95, 0.95), (1, 0.95)]
    p.turned("Accent", LEFT @ Vector((-6.9, -6.6, 8.95)), LEFT @ Vector((-6.9, 6.6, 8.95)), pipe, 16)
    for y in (-3.0, 3.0):
        p.slab("Primary", on(LEFT, 8.2, 0, -6.9, y), box(-1.2, -0.45, 1.2, 0.45, 0.15), 1.6, 0.15)
    p.slab("Primary", on(TOP, 8.7, 3, 6.2, 6.2) @ Matrix.Rotation(0.785, 4, "Z"), box(-2.0, -1.0, 2.0, 1.0, 0.3), 0.5, 0.15)
    hook = [TOP @ Vector(v) for v in ((7.0, -7.0, 8.2), (7.0, -7.0, 9.3), (6.2, -6.2, 9.6), (5.4, -5.4, 9.2), (5.4, -5.4, 8.2))]
    p.horn("Accent", hook, [0.36], 10)
    p.hose([BACK @ Vector(v) for v in ((-7.6, -5.4, 8.9), (-5.6, -3.2, 9.5), (-5.8, 0.4, 9.4), (-7.4, 3.2, 8.9))], 0.26)
    return p
