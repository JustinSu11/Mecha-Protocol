"""Fathom: a small sun looks out of three golden rings that turn into each other, over a long barrel in floating marble sleeves."""

import math

from kit.tracker import Matrix, Vector, ball, bearings, lens, muzzle, pipe, receiver, start

GRADE = "God"
MUZZLE = (0, 9.9, -1.9)
COLORS = ("#e9e4d8", "#2f7f86", "#c08a2c", "#22252c", "#8d8a80")
GLOW = "#5af0c8"


def ring(p, channel, y, z, r, turn, lean, thick=0.34):
    with p.placed(Matrix.Translation((0, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "X")):
        p.turned(channel, (0, -0.35, 0), (0, 0.35, 0), [(0, r - 0.12), (0.3, r), (0.7, r), (1, r - 0.12), (1, r - thick), (0, r - thick), (0, r - 0.12)], 48)


def build():
    p = start("GodSeeker")
    with p.group("Housing"):
        receiver(p, 11, [(-9.0, 1.0, -2.8, -1.2), (-7.0, 1.8, -3.7, -0.7), (-1.6, 2.0, -3.8, -0.6), (0.4, 1.6, -3.2, -0.9)], 0.5)
    with p.group("Barrel"):
        pipe(p, "Glow", 0.0, 6.9, [(0, 0.78), (1, 0.78)], 0, -1.9)
        for y0, y1, r in ((0.7, 2.9, 1.35), (3.2, 5.4, 1.22), (5.7, 7.7, 1.1)):
            pipe(p, "Primary", y0, y1, [(0, r - 0.15), (0.12, r), (0.88, r - 0.06), (1, r - 0.2), (1, 0.9), (0, 0.9), (0, r - 0.15)], 0, -1.9, sides=8)
        muzzle(p, 0, -1.9, 1.0, 9.9, 0.7, 0.5)
        pipe(p, "Accent", 8.2, 9.3, [(0, 0.75), (0.2, 1.1), (0.8, 1.1), (1, 0.75), (0, 0.75)], 0, -1.9)
    with p.group("Eye"):
        ball(p, "Glow", -1.6, 1.5, 1.45, seam=False)
        lens(p, -0.3, 1.5, 1.3, 11, "Accent", long=1.2)
        p.turned("Hardware", (0, -1.6, -1.0), (0, -1.6, 0.5), [(0, 1.1), (0.4, 0.7), (1, 0.55)], 20)
    with p.group("Golden rings"):
        ring(p, "Accent", -1.6, 1.5, 2.4, 0, 0)
        ring(p, "Primary", -1.6, 1.5, 2.12, 62, 0)
        ring(p, "Accent", -1.6, 1.5, 1.84, -62, 0)
        p.turned("Accent", (0, -1.6, -0.95), (0, -1.6, -0.45), [(0, 0.8), (1, 0.5)], 8)
        for z0, z1 in ((3.3, 3.95),):
            p.turned("Accent", (0, -1.6, z0), (0, -1.6, z1), [(0, 0.5), (0.5, 0.5), (1, 0.2)], 8)
    with p.group("Antenna"):
        p.turned("Hardware", (0, -6.0, -1.2), (0, -6.0, 0.0), [(0, 1.1), (0.5, 1.1), (1, 0.7)], 8)
        for x, y, z, k in ((0, -7.6, 3.6, "Accent"), (1.6, -7.2, 2.9, "Secondary"), (-1.6, -7.2, 2.9, "Secondary"), (2.9, -6.8, 1.6, "Secondary"), (-2.9, -6.8, 1.6, "Secondary")):
            tip = Vector((x, y, z))
            foot = Vector((0, -6.0, -0.4))
            p.turned(k, foot, tip, [(0, 0.24), (0.5, 0.2), (0.52, 0.32), (0.58, 0.32), (0.6, 0.15), (0.94, 0.1), (0.95, 0.22), (1, 0.1)], 10)
    with p.group("Bearings"):
        bearings(p, -3.6, -2.0, 1.8)
    return p
