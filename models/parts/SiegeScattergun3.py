"""Shield Pump: a siege pump gun behind a thick gun shield, with a ringed barrel and a pump built like a tank tread.

References on the sheet: World of Guns https://store.steampowered.com/app/262410 , shell saddle photo by Mesa Tactical (CC BY),
pierced heat shield photo by Laineema (CC BY). y is forward."""

from kit.remake import *  # noqa: F403
from kit.tier_siege import LOOK
from parts.SiegeScattergun import MESHES, PAINTS, armor, ball, bearings, block, bore, keyblock, rivet, saddle, wedge

GRADE = "Siege"
MUZZLE = (0, 11.9, 1.8)
PLAIN = 9500


def build():
    b = Remake("SiegeScattergun3", (12, 24, 10), PAINTS, MESHES)
    b.shine = dict(**LOOK)
    k = b.node("keep", soft=0)
    z, tube = 1.8, -0.9

    # ---- receiver behind the shield: dark core, stepped slabs above and below, rails beside the shells
    block(k, "Hardware", 2.1, -10.9, -3.4, -2.7, 3.4, 0.8)
    for v, h in ((1, 3.3), (-1, -2.6)):
        for yc, half in ((-8.9, 2.0), (-5.2, 1.5)):
            fr = face((0, yc, h), X, Y, (0, 0, v))
            armor(k, fr, 2.45, half, 0.65, "Primary", "Secondary", r=0.36, t=0.4, step=0.4)
        for x in (-0.9, 0, 0.9):
            ball(k, "Detail", (x, -7.0, h + v * 0.2), (x, -6.6, h + v * 0.2), 0.36, 8, 0.06)
        keyblock(k, face((0, -6.8, h + v * 0.25), Y, X, (0, 0, v)), 0.75, 1.75, 0.45, "Primary")
    for s in (-1, 1):
        for v, h in ((1, 3.0), (-1, -2.3)):
            block(k, "Primary", max(s * 1.9, s * 2.75), -10.8, -3.6, h - 0.5, h + 0.5, 0.25, min(s * 1.9, s * 2.75))
            for y in (-9.9, -4.5):
                rivet(k, (s * 2.75, y, h), (s, 0, 0), 0.42)
        keyblock(k, face((s * 2.05, -10.3, 0.35), Y, Z, (s, 0, 0)), 0.6, 1.4, 0.75, "Secondary")
    saddle(k, 2.05, -8.95, 0.35, 4, 3.2)
    bk = face((0, -10.85, 0.35), X, Z, (0, -1, 0))
    armor(k, bk, 2.6, 3.2, 1.0, "Primary", "Secondary", r=0.42, t=0.3, step=0.4)
    for h in (1.55, -0.85):
        block(k, "Primary", 1.3, -11.85, -11.4, h - 0.28, h + 0.28, 0.12)
    ball(k, "Hardware", (0, -11.4, 0.35), (0, -11.9, 0.35), 0.75, 10)
    rivet(k, (0, -11.82, 0.35), (0, -1, 0), 0.3)

    # ---- the gun shield: a thick middle plate with a raked flap above and below
    block(k, "Primary", 5.55, -3.5, -2.9, -2.6, 3.4, 1.2)
    block(k, "Secondary", 5.15, -2.95, -2.45, -2.2, 3.0, 1.05)
    for v in (-1, 1):
        edge, back = 0.4 + v * 2.75, 0.4 + v * 4.45
        wedge(k, -4.1, 4.1, [(-3.55, edge), (-2.75, edge), (-3.45, back), (-4.25, back)], "Secondary")
        wedge(k, -3.3, 3.3, [(-2.86, 0.4 + v * 3.0), (-2.66, 0.4 + v * 3.0), (-3.11, 0.4 + v * 4.1), (-3.31, 0.4 + v * 4.1)], "Primary")
        for x in (-2.55, 2.55):
            rivet(k, (x, -3.0, 0.4 + v * 3.55), (0, 0.92, v * 0.39), 0.5)
            # ribs that brace the shield against the receiver
            wedge(k, x - 0.35, x + 0.35, [(-5.9, 0.35 + v * 3.6), (-3.4, 0.35 + v * 3.6), (-3.4, 0.35 + v * 4.35), (-3.9, 0.35 + v * 4.35)], "Primary")
    for s in (-1, 1):
        for h in (-1.4, 2.2):
            rivet(k, (s * 4.3, -2.45, h), (0, 1, 0), 0.48)
            rivet(k, (s * 4.6, -3.5, h), (0, -1, 0), 0.48)
            k.loft("Primary", FLAT, [[(s * u, y, v) for u, y in ((2.0, -5.6), (2.0, -3.4), (4.0, -3.4))] for v in (h - 0.3, h + 0.3)])
        keyblock(k, face((s * 4.45, -2.5, 0.4), Z, X, Y), 1.1, 0.55, 0.3, "Primary")
        # side wings of the shield, raked forward, with a thin oxblood edge
        k.loft("Secondary", FLAT, [[(s * u, y, v) for u, y in ((5.35, -3.45), (5.35, -2.75), (5.6, -1.75), (6.0, -1.9), (6.0, -3.45))] for v in (-1.7, 2.5)])
        for h in (-1.75, 2.3):
            block(k, "Accent", max(s * 5.45, s * 5.95), -3.3, -2.2, h, h + 0.25, 0.06, min(s * 5.45, s * 5.95))

    # sight slots cut through the flaps, one above and one below
    for v in (-1, 1):
        for x in (-1.35, 1.35):
            wedge(k, x - 0.8, x + 0.8, [(-3.0, 0.4 + v * 3.35), (-2.84, 0.4 + v * 3.35), (-3.04, 0.4 + v * 3.75), (-3.2, 0.4 + v * 3.75)], "Hardware")

    # ---- the joint block in front of the shield, which carries the bearings
    block(k, "Primary", 2.4, -2.5, 1.6, -1.9, 2.6, 0.75)
    for v, h in ((1, 2.55), (-1, -1.85)):
        fr = face((0, -0.45, h), X, Y, (0, 0, v))
        k.slab("Secondary", fr, box(-1.6, -1.5, 1.6, 1.5, 0.4), 0.35, 0.1)
        for x in (-0.95, 0.95):
            for u in (-0.85, 0.85):
                rivet(k, fr @ Vector((x, u, 0.33)), (0, 0, v), 0.34)
    block(k, "Secondary", 2.6, 1.3, 1.85, -2.1, 2.8, 0.85)

    # ---- the barrel: thick iron rings with a thin oxblood band each, over collars down its bare length
    ball(k, "Hardware", (0, -2.5, z), (0, 11.4, z), 1.25, 14)
    for y in (5.9, 7.42, 8.94, 10.45):
        ball(k, "Secondary", (0, y, z), (0, y + 1.0, z), 1.95, 14, 0.25)
        ball(k, "Accent", (0, y + 0.35, z), (0, y + 0.65, z), 2.07, 14, 0.05)
    ball(k, "Primary", (0, 3.0, z), (0, 3.8, z), 1.55, 12)
    bore(k, 0, z, 1.35)
    # a top strap over the rings and the barrel, with keys
    block(k, "Primary", 0.45, 3.0, 11.3, z + 1.95, z + 2.4, 0.12)
    for y in (3.4, 6.5, 8.05, 9.6, 11.15):
        rivet(k, (0, y, z + 2.4), Z, 0.36)
    block(k, "Primary", 0.4, 3.1, 3.7, z + 1.3, z + 2.0, 0.1)

    # ---- the tube magazine with its end cap and the bridge to the barrel
    ball(k, "Hardware", (0, 1.6, tube), (0, 8.9, tube), 0.95, 12)
    ball(k, "Primary", (0, 8.7, tube), (0, 9.5, tube), 1.15, 12)
    ball(k, "Detail", (0, 9.4, tube), (0, 9.85, tube), 0.7, 10, 0.1)
    block(k, "Primary", 0.85, 7.6, 8.4, tube - 0.3, z - 0.6, 0.25)
    for s in (-1, 1):
        rivet(k, (s * 0.85, 8.0, 0.25), (s, 0, 0), 0.4)

    # ---- the pump, built like a tank tread: links all round two end wheels, and action bars back to the gun
    y0, y1, lo, hi = 2.4, 6.9, tube - 2.15, tube + 0.75
    block(k, "Hardware", 1.75, y0 + 0.25, y1 - 0.25, lo + 0.3, hi - 0.2, 0.7)
    for i in range(5):
        y = y0 + 0.25 + i * 0.88
        block(k, "Primary", 1.9, y, y + 0.62, lo, lo + 0.5, 0.2)
        block(k, "Primary", 1.9, y, y + 0.62, hi - 0.4, hi + 0.05, 0.16)
        for s in (-1, 1):
            block(k, "Primary", max(s * 1.55, s * 2.3), y, y + 0.62, lo + 0.4, hi - 0.3, 0.2, min(s * 1.55, s * 2.3))
    for s in (-1, 1):
        for y in (y0 + 0.95, y1 - 0.95):
            ball(k, "Secondary", (s * 2.2, y, tube - 0.7), (s * 2.65, y, tube - 0.7), 0.82, 12, 0.1)
            rivet(k, (s * 2.65, y, tube - 0.7), (s, 0, 0), 0.4)
        block(k, "Detail", max(s * 1.6, s * 2.05), 1.4, 3.0, tube + 0.2, tube + 0.65, 0.1, min(s * 1.6, s * 2.05))

    # action bars from the pump back to the joint block, one on each flank, and feed pipes on the receiver
    for s in (-1, 1):
        for h in (-1.75, 2.5):
            ball(k, "Detail", (s * 2.55, -10.0, h), (s * 2.55, -4.0, h), 0.3, 8, 0.05)
            for y in (-9.0, -7.0, -5.0):
                ball(k, "Primary", (s * 2.55, y, h), (s * 2.55, y + 0.45, h), 0.48, 8, 0.06)

    bearings(k)
    return b
