"""Spine of the Mountain: the Colossus railgun. A heavy one with rails like cliffs and a row of glowing vertebrae on top."""

from kit.kit import Part, box
from kit.railgun import RAILS, base, mantlet, shoe
from kit.weapon import SIDES, bottom, cross, flank, out, right, top

GRADE = "Colossus"
GLOW = "#9fdcff"


def build():
    p = Part("ColossusRailgun", (10, 48, 10), seed=313)
    half, _ = RAILS["Heavy rail"]
    slab = box(-5.6, -4.8, 5.4, 4.8, 1.7)
    base(p, "Heavy rail", slab, slab, chips=(2, 2))

    # Cast plates hold the capacitors from both ends, with the dark cells showing between them.
    for y0, y1 in ((-20.4, -16.3), (-16.0, -12.5), (-12.2, -8.4)):
        for side, z in ((top, 3.4), (bottom, -3.4)):
            p.slab("Primary", side(z), p.chipped(box(-4.5, y0, 4.5, y1, 0.9), 1), 1.0, 0.32)
        for x in (-4.45, 3.95):
            p.slab("Accent", right(x), box((y0 + y1) / 2 - 0.5, -3.9, (y0 + y1) / 2 + 0.5, 3.9, 0.2), 0.5, 0.14, both=True)
    p.slab("Primary", cross(-20.0), p.chipped(box(-4.3, -4.3, 4.3, 4.3, 1.5), 2), 1.6, 0.4, both=True)
    p.slab("Primary", cross(-7.0), box(-4.1, -4.4, 4.1, 4.4, 1.2), 1.6, 0.35, both=True)

    mantlet(p, box(-4.3, -4.8, 4.3, 4.8, 1.5), 6.6, 2.6, chips=2)
    for s in (1, -1):
        for k, (y0, y1) in enumerate(((6.4, 11.4), (11.8, 15.8), (16.2, 19.4))):
            low = 1.35 + k * 0.1
            shoe(p, s, half, [(y0, low), (y1, low), (y1, 3.3), (y1 - 0.8, 4.2), (y0 + 0.5, 4.2), (y0, 3.6)], 1.35 - k * 0.2)
        shoe(p, s, half, [(20.0, 1.6), (23.3, 1.6), (23.9, 2.4), (23.2, 4.0), (21.6, 4.6), (20.0, 4.4)], 1.0)
        p.slab("Primary", out(s)(3.9 * s), p.chipped(box(-2.6, 20.2, 2.6, 23.0, 0.6), 1), 0.95, 0.3)
        for side, sign in SIDES:
            for y, x in ((8.0, 1.3), (10.2, 1.3), (12.8, 1.1), (14.8, 1.1), (17.8, 0.9), (21.4, 0.95)):
                p.bolt(side((half + x) * sign), y * sign, 3.0 * s, 0, 0.32)
    p.slab("Primary", bottom(-3.95), p.chipped(box(-1.7, 6.4, 1.7, 19.6, 0.5), 2), 0.8, 0.25)

    # The vertebrae: broken wings of stone around a core of light, from the breech to the muzzle.
    for y in (-18.4, -14.3, -10.3, 7.8, 10.4, 13.0, 15.6, 18.2):
        low = 4.3 if y < 0 else 4.05
        high = min(4.98, low + 0.9)
        p.turned("Glow", (0, y - 1.15, low + 0.1), (0, y + 1.15, low + 0.1), [(0, 0.35), (0.3, 0.55), (0.7, 0.55), (1, 0.35)], 10)
        wing = [(y - 0.7, low - 0.5), (y + 0.6, low - 0.5), (y + 0.4, high - 0.25), (y - 0.1, high), (y - 0.55, high - 0.1)]
        p.slab("Primary", right(-0.7), wing, 1.4, 0.18, both=True)
        for x in (-1, 1):
            p.horn("Primary", [(x * 0.5, y, low), (x * 1.3, y - 0.2, low + 0.2), (x * 2.0, y - 0.7, low)], [0.4, 0.42, 0.15], 6, 0.7)
    flank(p, 2.9, box(-7.6, -1.8, -5.0, 1.8, 0.4), 1.4, rivets=False)
    for x in (-1, 1):
        for z in (-2.4, 2.4):
            p.hose([(x * 3.2, -7.4, z), (x * 4.5, -6.6, z * 1.2), (x * 4.4, -5.0, z * 1.3), (x * 2.9, -3.8, z * 1.3)], 0.3)
    return p
