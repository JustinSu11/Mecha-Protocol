"""Glacier Tread: the Colossus track. A nuclear icebreaker cut down to one wedge over chunky links, with a toothed drum in front."""

import math

from mathutils import Matrix, Vector

from kit.blend import scars
from kit.block import TOP, on
from kit.kit import Part, box, frame
from kit.panel import pad
from kit.track import belt
from kit.weapon import left, right, top

GRADE = "Colossus"
GLOW = "#6fe3ff"
#         hull gray, bow edge and teeth, red skirts, core and belts, bare steel
COLORS = ("#3a474b", "#cfc6ae", "#a23c28", "#1c1f22", "#9aa7aa")


def build():
    p = Part("ColossusTrack", (14, 48, 20), seed=3)
    wheels = [(-17.0, -4.6, 4.0), (-8.2, -5.9, 2.7), (-1.6, -5.9, 2.7), (5.6, -5.0, 3.6)]
    with p.group("Two belts of chunky links"):
        for s in (1, -1):
            belt(p, s * 4.0, 4.6, wheels, 2.5, cleat=0.85)
    with p.group("Wheels with lit hubs"):
        for s in (1, -1):
            for y, z, r in wheels:
                p.turned("Glow", (s * 5.7, y, z), (s * 6.1, y, z), [(0, r * 0.5), (1, r * 0.5)], 20)
                p.turned("Hardware", (s * 5.7, y, z), (s * 6.5, y, z), [(0, r * 0.36), (0.8, r * 0.36), (1, r * 0.26)], 16)
        # Each axle turns as one piece with the wheels of both belts. The round hubs look the same turned, so they stay.
        for i, (y, z, r) in enumerate(wheels):
            with p.turns(f"Wheels{i + 1}", "Primary"):
                for s in (1, -1):
                    a, b = s * 2.0, s * 6.25
                    p.turned("Primary", (a, y, z), (b, y, z), [(0, r * 0.95), (0.05, r), (0.95, r), (1, r * 0.9), (1, r * 0.66), (0.9, r * 0.6), (0.9, 0.05)], 24)
                    face = frame((s * 5.9, y, z), (0, s, 0), (0, 0, 1))
                    for k in range(3):
                        p.slab("Primary", face @ Matrix.Rotation(math.tau * k / 3 + 0.4, 4, "Z"), [(r * 0.28, -r * 0.26), (r * 0.72, -r * 0.34), (r * 0.72, r * 0.34), (r * 0.28, r * 0.26)], 0.5, 0.12)
    with p.group("Black core with the light strip"):
        p.slab("Hardware", right(-2.0), [(-20.5, -5.5), (-17, -7.5), (6, -7.5), (9.5, -4), (10.5, 1), (20, 5.0), (19, 6.0), (-20.5, 6.0)], 4.0, 0.3, both=True)
        for s in (1, -1):
            p.loft("Hardware", Matrix.Identity(4), [[(s * a, y, b) for a, b in box(1.5, 0.6, 5.7, 5.6, 0.4)] for y in (-20.5, 9.5)])
            p.loft("Glow", Matrix.Identity(4), [[(s * a, y, b) for a, b in box(5.5, 2.25, 6.05, 2.7)] for y in (-19.4, 10.5)])
    with p.group("Upper shell, cut like a bow"):

        def ring(y, w, lo, hi, top):
            return [(-w, y, lo), (w, y, lo), (w * 1.02, y, hi - 0.9), (w * top, y, hi), (-w * top, y, hi), (-w * 1.02, y, hi - 0.9)]

        p.loft("Primary", Matrix.Identity(4), [ring(-22.5, 5.0, 3.6, 6.2, 0.8), ring(-20.5, 6.4, 3.0, 7.0, 0.8), ring(9.0, 6.4, 3.0, 7.0, 0.8), ring(17.0, 3.9, 4.6, 7.9, 0.8), ring(23.8, 0.45, 7.6, 9.2, 0.8)])
        for s in (1, -1):
            p.bent("Secondary", [(s * 6.3, 8.6, 6.8), (s * 3.95, 17.0, 7.75), (s * 0.45, 23.7, 9.05)], [1.5, 1.3, 0.9], 0.7, (0, 0, 1), 0.18)
        # Seams, a deck hatch and ice damage on the deck.
        for y in (-9.0, 7.2):
            p.slab("Hardware", top(6.95, y), box(-5.0, -0.14, 5.0, 0.14), 0.1, 0.02)
        p.slab("Primary", top(7.0, 10.2), box(-2.6, -1.9, 2.6, 1.6, 0.6), 0.75, 0.25)
        p.slab("Hardware", top(7.7, 10.1), box(-1.5, -0.35, 1.5, 0.35, 0.1), 0.15, 0.04)
        for s, side in ((1, right), (-1, left)):
            scars(p, side(s * 6.46) @ Matrix.Translation((s * -6, 4.6, 0)), 12.0, 1.0, 14, "Detail")
    with p.group("Red skirts"):
        for s, side in ((1, right), (-1, left)):
            sh = [(-21.5, 0.2), (-19.0, -1.6), (-13.2, -1.6), (-11.8, -2.9), (2.0, -2.9), (3.4, -1.4), (10.6, -1.4), (13.6, 1.9), (-21.5, 1.9)]
            sh = sh if s > 0 else [(-a, b) for a, b in reversed(sh)]
            p.slab("Accent", side(s * 5.7), p.chipped(sh, 3, 1.1), 0.95, 0.4)
            for y in (-16.5, -5.0, 6.8):
                p.bolt(side(s * 6.62), s * y, 0.4, 0, 0.33)
            scars(p, side(s * 6.67) @ Matrix.Translation((s * -5.5, 0.1, 0)), 13.5, 1.0, 16, "Detail")
    with p.group("Drum with 24 teeth on two arms"):
        dy, dz, dr = 16.2, -4.5, 3.2
        p.turned("Hardware", (-4.6, dy, dz), (4.6, dy, dz), [(0, dr * 0.9), (0.03, dr), (0.97, dr), (1, dr * 0.9)], 24)
        p.turned("Hardware", (-6.0, dy, dz), (6.0, dy, dz), [(0, 0.8), (1, 0.8)], 12)
        # Evenly spaced all around, so the middle of the teeth is on the axle.
        with p.turns("Teeth", "Secondary"):
            for row in range(3):
                for i in range(8):
                    a = math.tau * (i + row / 3) / 8
                    out, ahead = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
                    m = frame(Vector((-3.0 + row * 3.0, dy, dz)) - Vector((1.2, 0, 0)), ahead, out)
                    p.slab("Secondary", m if (m.to_3x3() @ Vector((0, 0, 1))).x > 0 else frame(Vector((-3.0 + row * 3.0 + 1.2, dy, dz)), ahead, out), [(-1.3, dr - 0.3), (1.0, dr - 0.3), (1.35, dr + 1.85), (0.6, dr + 1.1)], 2.4, 0.3, both=True)
        for s, side in ((1, right), (-1, left)):
            arm = [(9.0, 1.0), (9.6, -1.4), (13.8, -6.0), (17.0, -6.6), (18.4, -4.6), (17.6, -2.4), (13.4, 1.8)]
            arm = arm if s > 0 else [(-a, b) for a, b in reversed(arm)]
            p.slab("Primary", side(s * 4.75), p.chipped(arm, 2, 0.9), 1.3, 0.35)
            p.turned("Glow", (s * 5.9, dy, dz), (s * 6.25, dy, dz), [(0, 1.35), (1, 1.35)], 20)
            p.turned("Hardware", (s * 5.9, dy, dz), (s * 6.6, dy, dz), [(0, 0.9), (0.8, 0.9), (1, 0.7)], 16)
    with p.group("Turntable mount"):
        p.turned("Hardware", (0, 0, 6.6), (0, 0, 8.7), [(0, 5.3), (0.5, 5.3), (0.6, 4.7), (1, 4.7)], 28)
        pad(p, on(TOP, 9.93), 5.0, 1.6)
    with p.group("Reactor block with two stacks"):
        p.loft("Secondary", Matrix.Identity(4), [[(a * k, y * j - 14.4, z) for a, y in box(-4.8, -5.4, 4.8, 5.4, 1.5)] for k, j, z in ((1, 1, 6.6), (1, 1, 7.6), (0.78, 0.82, 9.0))])
        for y in (-16.6, -14.9, -13.2, -11.5):
            p.loft("Hardware", Matrix.Identity(4), [[(a, b, z) for a, b in box(-2.8, y - 0.45, 2.8, y + 0.45, 0.2)] for z in (8.8, 9.3)])
        for s in (1, -1):
            p.turned("Accent", (s * 3.0, -21.0, 5.6), (s * 3.0, -21.9, 9.7), [(0, 1.3), (0.72, 1.3), (0.76, 1.5), (0.94, 1.5), (1, 1.35), (1, 0.95), (0.7, 0.9), (0.7, 0.05)], 16)
    return p
