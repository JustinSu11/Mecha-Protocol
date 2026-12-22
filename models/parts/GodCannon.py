"""Set Final Judgment: a heavy gun of steel and gold with a living shell in its open chamber. Two bands of law turn around it.

Justin asked for a real barrel in place of a column and approved the preview on 2026-12-22. Made from scratch together with its
effect, not from the older cannons."""

import math
import random

import numpy as np
from mathutils import Vector

from kit.fine import between, grain
from kit.kit import Part, along, box, frame
from kit.scratch import across, arc, hoop, rim, share, tube, wander
from kit.shell import KEEL, SQUARE, shell

GRADE = "God"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 7500
# White paint, bright steel, gold and black steel.
COLORS = ("#d8d2c4", "#b9b3a5", "#b98a37", "#17181b", "#5a564c")
# Roblox draws Neon with much more contrast by day, so a warm gold starts out pink.
GLOW = "#ff9676"

TAU = math.tau
Y = Vector((0, 1, 0))
INK = share(COLORS[4], COLORS[1])


def soot(point, _facing):
    """Soft clouds of soot on the white paint."""
    return 0.62 + 0.38 * min(1, max(0, (wander(point, 0.4) - 0.25) / 0.45))


def ink(point, _facing):
    """The signs on the gun are dark. Everything else in this channel is bright steel."""
    r = math.hypot(point.x, point.z)
    return INK if point.y > 17.8 or -5.2 < point.y < -3.4 and 4.05 < r < 4.3 else 1.0


def glow(point, _facing):
    """The signs burn brightest. The light deeper in the gun simmers in slow clouds."""
    r = math.hypot(point.x, point.z)
    if r > 2.87 or -1.9 < point.y < 0.9 and r > 1.85:
        return 1.0
    if r < 2.05:
        return 0.2, 0.17, 0.12
    much = 0.42 + 0.5 * min(1, max(0, (wander(point, 0.8) - 0.3) / 0.4))
    return much, much**1.15, much**1.6


SHADES = {"Primary": soot, "Secondary": ink, "Glow": glow}


def fine_paint(points, _facing, _base):
    """Soot in soft clouds."""
    clouds = 0.7 * grain(points * (0.5, 0.22, 0.5) + 3) + 0.3 * grain(points, 1.7)
    return np.repeat((0.58 + 0.42 * between(0.25, 0.7, clouds))[:, None], 3, 1)


FINE = {"Primary": (fine_paint, 13000, False, 900)}


def sign(p, channel, at, dice, wide, high, thick):
    """A letter of a few strokes on a grid of 3 x 4 points. `at` turns its x and height into a place."""
    points = [(x, y) for x in (0, 1, 2) for y in range(4)]
    strokes = [((1, 0), (1, 3)) if dice.random() < 0.55 else ((0, 0), (0, 3))]
    strokes += [dice.sample(points, 2) for _ in range(dice.choice((2, 2, 3)))]
    for stroke in strokes:
        a, b = (at((x - 1) / 2 * wide, (y - 1.5) / 3 * high) for x, y in stroke)
        out = Vector((a.x + b.x, 0, a.z + b.z)).normalized()
        flat = (b - a).cross(out).normalized() * thick
        up = (b - a).cross(flat).normalized() * thick
        ring = (flat + up, up - flat, -flat - up, flat - up)
        p.loft(channel, frame((0, 0, 0), (1, 0, 0), Y), [[end + q for q in ring] for end in (a, b)])


def band(p, channel, y, r, count, dice, wide, high, thick, skip=0):
    """Signs in a ring around the barrel, with a gap after every few of them."""
    for i in range(count):
        out, side = across(TAU * i / count)
        if not skip or i % skip != skip - 1:
            sign(p, channel, lambda x, up, out=out, side=side: out * r + Y * (y + up) + side * x, dice, wide, high, thick)


def flat_on(side, at, y1, wide):
    """A plane on the outside of the gun, with x around it and y along it to the back."""
    return frame(at + Y * y1 - side * wide / 2, side, -Y)


def breech(p):
    """The heavy ring at the back with its screw block, four armor plates and three recoil cylinders."""
    p.turned("Hardware", (-6, -9, 0), (-2.4, -9, 0), [(0, 3.3), (0.14, 3.3), (0.2, 2.8), (0.7, 2.6), (1, 2.6)], 28)
    tube(p, "Hardware", [(-15.8, 2.5), (-15.8, 3.7), (-15.3, 4.1), (-12.2, 4.3), (-11.9, 3.8), (-8.4, 3.8), (-8.1, 4.4), (-6.0, 4.4), (-6.0, 2.5)])
    p.turned("Hardware", (0, -17, 0), (0, -13, 0), [(0, 1.3), (0.06, 1.7), (0.3, 1.75), (0.32, 2.2), (1, 2.2)], 32)
    # The threads of the screw are cut away in steps, so that it opens with a short turn.
    for i in range(12):
        for k in range(3):
            y = -16.4 + 0.34 * k
            arc(p, "Secondary", 2.0, (2.75, 2.52, 2.3)[i % 3], TAU * i / 12, TAU * (i + 1) / 12 - 0.04, 0, 0.2, 0.04, 3, along((0, y, 0), (0, y + 1, 0)))
    hoop(p, "Accent", -15.95, -15.35, 2.8, 3.55, 0.14)
    p.turned("Accent", (0, -18, 0), (0, -16.9, 0), [(0, 0.5), (0.35, 1.0), (0.8, 1.15), (1, 1.3)], 24)
    for i in range(4):
        out, side = across(TAU * i / 4 + math.pi / 4)
        line = [out * 3.2 - Y * 16.4, out * 4.6 - Y * 12.8, out * 5.3 - Y * 7.6]
        for start, end in ((0, 0.46), (0.5, 1)):
            shell(p, "Primary", line, [(1.4, 0.7), (2.2, 1.1), (2.4, 1.1), (1.8, 0.8)], out, start, end, side, SQUARE)
        p.slab("Accent", flat_on(side, out * 5.95, -7.0, 0.32), box(0, 0, 0.32, 2.6, 0.06), 0.3, 0.08)
    for i in (0, 1, 3):
        out, side = across(TAU * i / 4)
        at = out * 4.95
        p.turned("Hardware", at - Y * 12.6, at - Y * 5.4, [(0, 0.55), (0.04, 0.8), (0.95, 0.8), (1, 0.5)], 20)
        p.turned("Secondary", at - Y * 5.6, at - Y * 3.2, [(0, 0.36), (1, 0.36)], 14)
        for y in (-11.9, -6.4):
            p.turned("Accent", at + Y * y, at + Y * (y + 0.4), rim(0.6, 0.92, 0.4, 0.08), 20)
        across_rod = frame(out * 3.9 - Y * 3.7 - side * 0.55, side, out)
        p.slab("Accent", across_rod, box(0, 0, 1.1, 1.75, 0.3), 0.5, 0.1, both=True)


def chamber(p, dice):
    """Six ribs hold the barrel. Between them hangs the shell that waits, with three rings of signs around it."""
    tube(p, "Hardware", [(-6.2, 0.4), (-6.2, 3.6), (-2.6, 3.4), (-2.3, 2.4), (-2.3, 0.4)])
    for y, inner, outer, gold in ((-2.8, 2.4, 4.45, 0.62), (4.2, 2.0, 4.1, -0.12)):
        hoop(p, "Hardware", y, y + 0.75, inner, outer)
        hoop(p, "Accent", y + gold, y + gold + 0.25, 2.5, outer - 0.35, 0.06)
    for i in range(6):
        out, side = across(TAU * (i + 0.5) / 6)
        for channel, line, radii, sides in (
            ("Hardware", ((3.95, -2.4), (4.3, -0.6), (4.25, 2.2), (3.75, 4.6)), [0.34, 0.4, 0.4, 0.3], 8),
            ("Accent", ((3.65, -2.2), (3.95, -0.6), (3.9, 2.2), (3.45, 4.4)), [0.12, 0.17, 0.17, 0.12], 6),
        ):
            p.horn(channel, [out * r + Y * y for r, y in line], radii, sides, 0.7, side)
    case = [(-2.4, 0.05), (-2.4, 1.75), (-2.1, 1.95), (-1.8, 1.7), (-1.5, 1.7), (-1.3, 1.9), (0.7, 1.9), (0.9, 1.75), (0.9, 0.05)]
    tube(p, "Accent", case, 40)
    tube(p, "Primary", [(0.9, 0.05), (0.9, 1.72), (1.7, 1.66), (2.7, 1.35), (3.5, 0.85), (4.0, 0.3), (4.1, 0.05)], 40)
    hoop(p, "Accent", 1.05, 1.35, 1.5, 1.8, 0.06, 40)
    with p.turns("LawA", "Glow"):
        band(p, "Glow", -0.3, 1.93, 11, dice, 0.5, 1.1, 0.06)
        band(p, "Glow", -1.0, 2.95, 15, dice, 0.55, 0.95, 0.055, 5)
        band(p, "Glow", 2.75, 2.75, 14, dice, 0.55, 0.85, 0.055, 5)
        band(p, "Glow", -0.3, 5.75, 24, dice, 0.8, 1.35, 0.085, 7)
    with p.turns("LawB", "Glow"):
        band(p, "Glow", 0.9, 3.15, 16, dice, 0.55, 1.15, 0.055, 5)
        band(p, "Glow", 2.7, 5.55, 23, dice, 0.8, 1.35, 0.085, 7)
        tube(p, "Glow", [(5.0, 2.3), (5.0, 2.8), (6.7, 2.71), (8.4, 2.62), (8.4, 2.3)], 40)
        tube(p, "Glow", [(13.65, 2.3), (13.65, 2.55), (14.7, 2.55), (15.8, 2.55), (15.8, 2.3)], 40)
        p.turned("Glow", (0, 4.2, 0), (0, 4.3, 0), [(0, 1.98), (1, 1.95)], 32)
    # The bands of the law hang on thin gold rings.
    for y, r in ((-0.3, 5.75), (2.7, 5.55)):
        for s in (1, -1):
            hoop(p, "Accent", y + s * 1.05 - 0.11, y + s * 1.05 + 0.11, r - 0.13, r + 0.13, 0.05, 64)


def barrel(p, dice):
    """Hoops that get thinner in steps, as on a ship's gun."""
    tube(p, "Hardware", [(4.5, 1.95), (4.5, 2.5), (12.4, 2.3), (12.4, 1.95)])
    for y0, y1, r0, r1 in ((-5.9, -2.75, 4.2, 4.15), (4.9, 7.9, 3.35, 3.2)):
        tube(p, "Primary", [(y0, 2.7), (y0, r0 - 0.2), (y0 + 0.2, r0), (y1 - 0.2, r1), (y1, r1 - 0.2), (y1, 2.7)])
    tube(p, "Primary", [(8.3, 2.4), (8.3, 2.8), (8.5, 2.95), (11.4, 2.62), (11.4, 2.4)])
    for y, r in ((-5.6, 4.28), (-3.25, 4.26), (5.15, 3.44), (7.4, 3.32)):
        hoop(p, "Accent", y, y + 0.34, r - 0.3, r, 0.08)
    for i in range(12):
        arc(p, "Hardware", 2.8, 3.1, TAU * i / 12, TAU * (i + 0.72) / 12, 0, 0.3, 0.04, 4, along((0, 7.94, 0), (0, 9, 0)))
    band(p, "Secondary", -4.35, 4.18, 20, dice, 0.55, 1.0, 0.06)


def leaves(p):
    """Four plates of armor that float over the barrel."""
    for i in range(4):
        out, side = across(TAU * i / 4 + math.pi / 4)
        line = [out * r + Y * y for r, y in ((4.29, 3.9), (4.29, 6.2), (4.49, 8.6), (5.04, 11.1))]
        shell(p, "Primary", line, [(0.7, 0.5), (1.45, 0.7), (1.5, 0.7), (0.5, 0.45)], out, 0, 1, side, KEEL)
        shell(p, "Accent", [q - out * 0.16 for q in line], [(0.85, 0.42), (1.65, 0.55), (1.7, 0.55), (0.65, 0.4)], out, 0, 1, side, KEEL)
        p.slab("Accent", flat_on(side, out * 4.97, 8.6, 0.2), box(0, 0, 0.2, 3.0, 0.05), 0.14, 0.04)


def muzzle(p, dice):
    """A crown of rays, a cage that lets the blast out, and the big gold ring with words around the bore."""
    for i in range(16):
        out, _ = across(TAU * i / 16)
        long = i % 2 == 0
        line = [out * 3.2 + Y * 12.6, out * (4.8 if long else 4.4) + Y * 12.0, out * (5.95 if long else 5.1) + Y * 11.0]
        p.horn("Accent", line, [0.34, 0.26, 0.04], 4, 0.55, Y)
    hoop(p, "Hardware", 10.6, 11.6, 2.3, 3.35, 0.2)
    tube(p, "Accent", [(11.4, 2.1), (11.4, 3.3), (11.6, 3.5), (11.95, 3.5), (12.1, 3.35), (12.1, 2.1)])
    hoop(p, "Accent", 12.9, 13.6, 2.1, 4.55)
    for i in range(8):
        out, side = across(TAU * (i + 0.5) / 8)
        p.slab("Hardware", frame(out * 2.2 + Y * 13.5 - side * 0.3, side, out), [(0, 0), (0.6, 0), (0.55, 2.0), (0.05, 2.0)], 2.4, 0.08)
    hoop(p, "Accent", 14.55, 14.95, 2.6, 4.35, 0.1)
    tube(p, "Hardware", [(13.6, 1.95), (13.6, 2.25), (15.9, 2.25), (15.9, 1.95)], 40)
    ring = [(15.8, 2.1), (15.8, 4.6), (16.1, 4.9), (16.3, 4.9), (16.45, 5.25), (17.45, 5.25), (17.6, 4.95), (17.72, 4.9)]
    tube(p, "Accent", [*ring, (17.88, 4.65), (17.88, 3.05), (17.75, 2.95), (17.6, 2.35), (16.9, 2.1)], 56)
    tube(p, "Hardware", [(12.0, 1.7), (12.0, 2.15), (17.3, 2.15), (17.6, 2.38), (17.45, 1.95), (16.8, 1.7)], 40)
    for i in range(20):
        out, side = across(TAU * i / 20)
        sign(p, "Secondary", lambda x, up, out=out, side=side: Y * 17.92 + out * (3.8 + up) + side * x, dice, 0.62, 0.85, 0.07)
    for i in range(16):
        out, _ = across(TAU * i / 16)
        p.turned("Accent", out * 5.15 + Y * 16.9, out * 5.42 + Y * 16.9, [(0, 0.3), (0.6, 0.26), (1, 0.08)], 8)


def build():
    p = Part("GodCannon", (12, 36, 12), seed=8)
    p.bevel = 0.06
    p.raw = ("Accent", "Secondary")
    dice = random.Random(8)
    breech(p)
    leaves(p)
    chamber(p, dice)
    barrel(p, dice)
    muzzle(p, dice)
    return p
