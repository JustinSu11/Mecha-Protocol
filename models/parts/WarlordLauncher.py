"""Set Red Banner: a revolver launcher. Six fat grenades in a cylinder, and a short iron barrel that opens like a bowl.

Justin approved the preview on 2026-12-22. Made from scratch together with its effect, not from the older launchers. The four
banners on its poles come from the effect in the game, because they wave behind the block."""

import math
import random

from mathutils import Matrix, Vector

from kit.kit import Part
from kit.scratch import across, hoop, rim, tube, wander
from kit.shell import KEEL, shell

GRADE = "Warlord"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 11000
# Red lacquer, rope, brass and cast iron.
COLORS = ("#7a1a1c", "#c9b99a", "#b08a45", "#1c1d20", "#2a2422")
GLOW = "#ff3b4e"

TAU = math.tau
Y = Vector((0, 1, 0))


def soot(point, _facing):
    return 0.7 + 0.3 * min(1, max(0, (wander(point, 0.4) - 0.25) / 0.45))


def embers(point, _facing):
    """The bore is dark, and embers creep out of its edge."""
    r = math.hypot(point.x, point.z)
    edge = min(1, max(0, (r - 1.2) / 1.25))
    return 0.03 + 0.85 * edge * min(1, max(0, (wander(point, 1.6) - 0.32) / 0.4))


SHADES = {"Primary": soot, "Glow": embers}


def barrel(p):
    """Cast iron, thick at the chamber, with hoops on it, a brass mouth, and red lacquer that leaves the iron open in between."""
    p.turned("Hardware", (-7, -5, 0), (-2, -5, 0), [(0, 3.4), (0.14, 3.4), (0.2, 2.8), (0.6, 2.4), (1, 2.2)], 28)
    outside = [(-2.8, 2.0), (-2.8, 4.7), (-2.3, 5.1), (-0.7, 5.1), (-0.3, 4.6), (1.0, 4.2), (6.5, 3.7), (8.0, 3.85), (9.6, 4.7), (11.2, 5.5)]
    tube(p, "Hardware", [*outside, (12.4, 5.75), (12.4, 4.6), (10.6, 3.6), (8.8, 2.5), (7.4, 2.05)])
    for y, r in ((0.6, 4.75), (3.2, 4.5), (5.8, 4.3)):
        hoop(p, "Hardware", y, y + 1.0, 3.5, r, 0.2)
        for i in range(16):
            out, _ = across(TAU * i / 16)
            p.turned("Accent", out * (r - 0.1) + Y * (y + 0.5), out * (r + 0.2) + Y * (y + 0.5), [(0, 0.27), (0.5, 0.24), (1, 0.08)], 8)
    tube(p, "Accent", [(12.0, 4.5), (12.0, 5.75), (12.3, 6.1), (13.3, 6.1), (13.8, 5.75), (13.8, 4.95), (13.2, 4.6), (12.4, 4.45)], 56)
    hoop(p, "Accent", -0.95, -0.4, 4.3, 5.35, 0.14)
    for y, r in ((9.0, 2.75), (10.7, 3.8)):
        tube(p, "Accent", [(y, r), (y, r - 0.22), (y + 0.3, r - 0.05), (y + 0.3, r + 0.3)])
    bore = [(7.7, 2.3), *((8.15 - 0.1 * (2.3 - r), r) for r in (2.3, 2.05, 1.8, 1.55, 1.3, 1.0, 0.6, 0.02))]
    rings = [[(math.cos(TAU * i / 40) * r, y, math.sin(TAU * i / 40) * r) for i in range(40)] for y, r in bore]
    p.loft("Glow", Matrix.Identity(4), rings)
    for i in range(4):
        out, side = across(TAU * i / 4 + math.pi / 4)
        line = [out * r + Y * y for r, y in ((5.1, -1.6), (4.7, 2.5), (4.7, 7.0), (5.7, 11.4))]
        shell(p, "Primary", line, [(1.7, 0.75), (1.9, 0.8), (1.7, 0.75), (2.0, 0.6)], out, 0, 1, side, KEEL)
        for y, r in ((1.7, 4.73), (7.0, 4.63)):
            strap = [out * r + Y * (y + k * 0.25) for k in range(3)]
            shell(p, "Accent", strap, [(1.98, 0.92), (1.98, 0.92)], out, 0, 1, side, KEEL)
    # The rope the crew lifted it with.
    for k in range(4):
        y = 4.0 + 0.42 * k
        tube(p, "Secondary", [(y, 4.05), (y, 4.4), (y + 0.12, 4.5), (y + 0.28, 4.5), (y + 0.4, 4.4), (y + 0.4, 4.05)], 40)


def cylinder(p):
    """Six grenades between two iron discs, open to the sides, so that everybody sees what is loaded."""
    for y in (-7.7, -3.5):
        p.turned("Hardware", (0, y, 0), (0, y + 0.6, 0), [(0, 4.9), (0.3, 5.4), (0.7, 5.4), (1, 4.9)], 36)
    p.turned("Hardware", (0, -7.4, 0), (0, -3.0, 0), [(0, 1.9), (1, 1.9)], 24)
    for i in range(6):
        at = across(TAU * i / 6 + math.pi / 6)[0] * 3.75 - Y * 5.4
        p.turned("Accent", at - Y * 1.8, at + Y * 0.3, [(0, 1.6), (0.08, 1.75), (0.9, 1.75), (1, 1.6)], 24)
        p.turned("Primary", at + Y * 0.3, at + Y * 2.2, [(0, 1.6), (0.4, 1.55), (0.8, 1.1), (1, 0.5)], 24)
        p.turned("Secondary", at - Y * 0.7, at - Y * 0.3, rim(1.65, 1.85, 0.4, 0.08), 24)


def back(p):
    """The breech with four lacquered plates and the four poles of the banners."""
    p.turned("Hardware", (0, -13.2, 0), (0, -7.6, 0), [(0, 1.6), (0.12, 2.7), (0.45, 3.0), (0.5, 3.9), (0.92, 4.4), (1, 3.8)], 32)
    hoop(p, "Accent", -10.4, -9.8, 2.7, 3.4, 0.15)
    for i in range(4):
        out, side = across(TAU * i / 4 + math.pi / 4)
        line = [out * 2.6 - Y * 13.6, out * 4.2 - Y * 10.6, out * 5.5 - Y * 7.4]
        for start, end in ((0, 0.52), (0.55, 1)):
            shell(p, "Primary", line, [(1.1, 0.6), (2.1, 1.1), (2.3, 1.1), (1.7, 0.8)], out, start, end, side, KEEL)
        tip = out * 6.2 - Y * 13.2
        p.horn("Hardware", [out * 4.6 - Y * 9.6, tip], [0.34, 0.28], 8)
        p.turned("Accent", tip - side * 1.7, tip + side * 1.7, [(0, 0.1), (0.06, 0.36), (0.12, 0.2), (0.88, 0.2), (0.94, 0.36), (1, 0.1)], 10)


def banner():
    """One torn banner that hangs from a pole along x and streams back. Its waves are in its shape, and the game sways it. The
    black mark is a wheel over a line of kills."""
    p = Part("WarBanner", (4, 14, 4), seed=3)
    dice = random.Random(8)
    columns = 25
    ends = [dice.uniform(11.4, 13.4) - (1.3 if i % 2 else 0) for i in range(columns)]

    def at(v, y, lift=0.0):
        """A point of the cloth: `v` across it from -1 to 1, and `y` studs down."""
        u = y / 12
        wide = 1.6 * (1 - 0.08 * u)
        return Vector((v * wide, -y, 0.9 * u**1.4 + math.sin(u * 7) * 0.55 * u**0.8 + 0.16 * math.sin(v * 3 + u * 5) * u + lift))

    rings = []
    for k in range(31):
        u = k / 30
        row = [(2 * i / (columns - 1) - 1, 11 * u + (ends[i] - 11) * u**8) for i in range(columns)]
        rings.append([at(v, y, 0.05) for v, y in row] + [at(v, y, -0.05) for v, y in reversed(row)])
    p.loft("Primary", Matrix.Identity(4), rings)
    p.loop("Hardware", [at(0.6 * math.cos(a), 2.5 + 0.95 * math.sin(a)) for a in (TAU * i / 28 for i in range(28))], 0.19, 6)
    for a in (0.5, 0.5 + TAU / 3, 0.5 + 2 * TAU / 3):
        p.horn("Hardware", [at(0, 2.5), at(0.3 * math.cos(a), 2.5 + 0.48 * math.sin(a)), at(0.58 * math.cos(a), 2.5 + 0.92 * math.sin(a))], [0.16, 0.18, 0.16], 6)
    p.horn("Hardware", [at(0, 4.0 + i * 0.75) for i in range(6)], [0.13] * 6, 6)
    for i in range(4):
        wide = 0.34 - 0.04 * i
        p.horn("Hardware", [at(-wide, 4.6 + 0.9 * i), at(0, 4.7 + 0.9 * i), at(wide, 4.6 + 0.9 * i)], [0.1, 0.15, 0.1], 6)
    p.bevel = 0
    return p.finish()[0]


# What the game hangs on the poles.
EFFECTS = {"WarBanner": banner}


def build():
    p = Part("WarlordLauncher", (14, 28, 14), seed=6)
    p.bevel = 0.06
    p.raw = ("Accent", "Secondary")
    barrel(p)
    cylinder(p)
    back(p)
    return p
