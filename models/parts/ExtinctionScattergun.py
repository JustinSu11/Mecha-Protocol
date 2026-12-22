"""Bone Rain: two long bone plates float along one fat barrel like jaws, over two shell tubes."""

from kit.scatter import FLAT, barrel, pipe, start

GRADE = "Extinction"
MUZZLE = (0, 11.9, 0.8)
# A jaw plate cut across: (out from the barrel, up).
JAW = [(-0.5, -0.9), (0.25, -0.95), (0.75, -0.4), (0.75, 0.45), (0.2, 1), (-0.6, 0.9), (0.05, 0.4), (0.05, -0.4)]
COLORS = ("#c9bc9c", "#6e675c", "#9a7430", "#17191c", "#4b5056")
GLOW = "#d28214"


def build():
    p = start("ExtinctionScattergun", 10, [(-11.8, 2.6, -0.6, 3.0), (-8.4, 4.0, -2.8, 4.8), (-2.6, 4.4, -3.6, 4.0), (1.4, 3.6, -3.4, 2.9)], 0.65, clips=False)
    z = 0.8
    with p.group("Spine"):
        for i, y in enumerate((-9.4, -7.0, -4.6, -2.2)):
            up = (3.6, 4.0, 3.8, 3.4)[i]
            p.loft("Accent", FLAT, [[(x * k, y + back, up + rise) for x, back in ((-0.8, -0.9), (0.8, -0.9), (0.5, 0.9), (-0.5, 0.9))] for k, rise in ((1, -0.8), (0.9, 0.5), (0.35, 0.95))])
    with p.group("Barrel"):
        barrel(p, 11.6, 2.2, z=z)
        pipe(p, "Glow", 2.0, 9.6, [(0, 2.35), (1, 2.35)], z=z)
    with p.group("Jaw plates"):
        for s in (1, -1):
            for i, (a, b, wide) in enumerate(((1.6, 5.2, 2.5), (5.6, 8.8, 2.2), (9.2, 11.95, 1.7))):
                out = 3.25 - i * 0.12
                p.loft("Primary", FLAT, [[(s * (out + x * k), y, z + 0.5 - i * 0.25 + up * wide * k) for x, up in JAW[::s]] for y, k in ((a, 0.9), (a + 0.25, 1), (b - 0.25, 0.94), (b, 0.8))])
    with p.group("Links"):
        for y in (3.4, 6.4, 9.0):
            p.turned("Hardware", (-3.2, y, z), (3.2, y, z), [(0, 0.45), (1, 0.45)], 10)
    with p.group("Shell tubes"):
        for x in (-1.5, 1.5):
            pipe(p, "Hardware", 0.4, 9.6, [(0, 1.3), (0.97, 1.3), (1, 1.05)], x, -3.0)
            for y in (2.4, 7.6):
                pipe(p, "Accent", y, y + 1.0, [(0, 1.35), (0.15, 1.5), (0.85, 1.5), (1, 1.35)], x, -3.0)
    return p
