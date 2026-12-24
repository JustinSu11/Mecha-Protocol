"""Door Knocker: a siege shotgun with two barrels side by side that end in one thick toothed block on two big shock absorbers.

References on the sheet: World of Guns https://store.steampowered.com/app/262410 , shell saddle photo by Mesa Tactical (CC BY),
pierced heat shield photo by Laineema (CC BY). y is forward."""

from kit.remake import *  # noqa: F403
from kit.tier_siege import LOOK
from parts.SiegeScattergun import MESHES, PAINTS, absorber, armor, ball, bearings, block, bore, keyblock, rivet, saddle, wedge

GRADE = "Siege"
MUZZLE = (0, 11.9, 1.1)
PLAIN = 9500


def build():
    b = Remake("SiegeScattergun2", (12, 24, 10), PAINTS, MESHES)
    b.shine = dict(**LOOK)
    k = b.node("keep", soft=0)
    z = 1.1

    # ---- receiver: low and long, crossed by three thick keyed bands
    block(k, "Hardware", 2.3, -10.8, -1.8, -2.3, 3.3, 0.8)
    for y in (-10.7, -6.6, -3.05):
        block(k, "Secondary", 2.75, y, y + 1.1, 2.2, 3.95, 0.55)
        block(k, "Secondary", 2.75, y, y + 1.1, -2.9, -1.2, 0.55)
        for x in (-1.75, 1.75):
            rivet(k, (x, y + 0.55, 3.95), Z, 0.42)
            rivet(k, (x, y + 0.55, -2.9), (0, 0, -1), 0.42)
    for y0, y1 in ((-9.6, -6.6), (-5.5, -2.9)):
        block(k, "Primary", 2.05, y0, y1, 2.9, 3.65, 0.3)
        block(k, "Primary", 2.05, y0, y1, -2.6, -1.9, 0.3)
    saddle(k, 2.3, -8.45, 0.45, 4, 3.3)
    for s in (-1, 1):
        keyblock(k, face((s * 2.25, -10.1, 0.45), Y, Z, (s, 0, 0)), 0.7, 1.4, 0.85, "Primary")
        keyblock(k, face((s * 2.25, -2.6, 0.45), Y, Z, (s, 0, 0)), 0.7, 1.4, 0.85, "Primary")
    # the back: a layered plate with two buffers
    bk = face((0, -10.75, 0.5), X, Z, (0, -1, 0))
    armor(k, bk, 2.7, 3.1, 1.0, "Primary", "Secondary", r=0.42, t=0.3, step=0.4)
    for x in (-0.85, 0.85):
        ball(k, "Hardware", (x, -11.3, 0.5), (x, -11.8, 0.5), 0.7, 10)
        ball(k, "Detail", (x, -11.7, 0.5), (x, -11.95, 0.5), 0.45, 10, 0.05)
    block(k, "Primary", 1.4, -11.75, -11.3, 1.75, 2.35, 0.15)
    block(k, "Primary", 1.4, -11.75, -11.3, -1.35, -0.75, 0.15)

    # ---- the hinge where the gun breaks open: a thick pin under the barrels, and a locking lever on top
    ball(k, "Primary", (-3.0, -1.7, -1.4), (3.0, -1.7, -1.4), 1.05, 12)
    for s in (-1, 1):
        ball(k, "Secondary", (s * 2.2, -1.7, -1.4), (s * 2.9, -1.7, -1.4), 1.25, 12)
        rivet(k, (s * 3.0, -1.7, -1.4), (s, 0, 0), 0.55)
    wedge(k, -0.45, 0.45, [(-4.6, 3.6), (-4.0, 3.6), (-2.6, 4.3), (-1.4, 4.3), (-1.4, 4.85), (-2.9, 4.85), (-4.6, 4.2)], "Detail")
    block(k, "Secondary", 0.75, -2.0, -1.2, 2.6, 4.45, 0.2)

    # ---- the two barrels, with keyed collars, and iron bridges between them
    for x in (-1.65, 1.65):
        ball(k, "Hardware", (x, -2.0, z), (x, 11.3, z), 1.2, 12)
        for y in (2.0, 5.2):
            ball(k, "Primary", (x, y, z), (x, y + 0.8, z), 1.45, 12, 0.14)
            ball(k, "Accent", (x, y + 0.8, z), (x, y + 1.05, z), 1.33, 12, 0.05)
        bore(k, x, z, 1.3)
    for y in (2.0, 5.2):
        keyblock(k, face((0, y + 0.45, z + 1.2), X, Y, Z), 1.0, 0.55, 0.45, "Secondary")
        block(k, "Secondary", 0.6, y + 0.05, y + 0.85, z - 1.5, z + 1.25, 0.15)
    # the joint block that carries the bearings
    block(k, "Primary", 3.0, -1.5, 1.35, -0.6, 2.8, 0.75)
    for y in (-1.5, 1.35):
        block(k, "Secondary", 3.15, y - 0.25, y + 0.25, -0.75, 2.95, 0.8)
    for x in (-1.9, 1.9):
        for y in (-0.8, 0.65):
            rivet(k, (x, y, 2.8), Z, 0.42)
            rivet(k, (x, y, -0.6), (0, 0, -1), 0.42)

    # ---- two heavy shock absorbers that take the blow of the knock
    for x in (-1.75, 1.75):
        absorber(k, (x, -1.4, z - 2.75), (x, 8.6, z - 2.75), 0.85)
    for y0 in (3.3, 8.0):
        block(k, "Primary", 2.5, y0, y0 + 0.75, z - 3.25, z - 0.9, 0.3)

    # ---- the knocker: one thick block in layers, an oxblood band, ribs behind it and teeth in front
    block(k, "Primary", 3.75, 8.2, 8.8, z - 2.55, z + 2.45, 1.0)
    block(k, "Hardware", 3.45, 8.75, 9.2, z - 2.25, z + 2.15, 0.9)
    block(k, "Secondary", 4.15, 9.15, 11.0, z - 2.9, z + 2.8, 1.2)
    block(k, "Accent", 4.3, 9.75, 10.15, z - 3.05, z + 2.95, 1.25)
    for x in (-1.65, 1.65):
        ball(k, "Primary", (x, 10.9, z), (x, 11.45, z), 1.55, 12)
    for x in (-3.45, 3.45):
        for v in (-1.3, 1.3):
            rivet(k, (x, 11.0, z + v), (0, 1, 0), 0.45)
    # teeth: thick iron wedges above and below, and one on each flank
    for x in (-2.55, -0.85, 0.85, 2.55):
        for v in (-1, 1):
            pts = [(10.55, 2.0), (11.0, 2.0), (12.0, 2.4), (12.0, 2.75), (10.9, 3.3), (10.55, 3.3)]
            wedge(k, x - 0.55, x + 0.55, [(y, z + v * h) for y, h in pts], "Detail")
    for s in (-1, 1):
        k.loft("Detail", FLAT, [[(s * u, y, v) for y, u in ((10.3, 3.9), (10.95, 3.9), (12.0, 4.2), (12.0, 4.5), (10.6, 4.75), (10.3, 4.75))] for v in (z - 0.7, z + 0.7)])
    for x in (-1.65, 1.65):
        rivet(k, (x, 10.1, z + 3.0), Z, 0.45)
        rivet(k, (x, 10.1, z - 3.05), (0, 0, -1), 0.45)
        wedge(k, x - 0.3, x + 0.3, [(6.9, z + 1.05), (8.25, z + 1.05), (8.25, z + 2.3), (7.8, z + 2.3)], "Secondary")
    for s in (-1, 1):
        k.loft("Secondary", FLAT, [[(s * u, y, v) for y, u in ((6.9, 2.75), (8.25, 2.75), (8.25, 3.6), (7.8, 3.6))] for v in (z - 0.35, z + 0.35)])

    # ---- two armored feed lines along the barrels, clamped to them with struts
    for s in (-1, 1):
        x, h = s * 3.05, z + 1.15
        ball(k, "Hardware", (x, 1.2, h), (x, 8.4, h), 0.42, 8, 0.05)
        for y in (1.45, 7.9):
            ball(k, "Detail", (x, y, h), (x, y + 0.45, h), 0.62, 8, 0.06)
        for y in (3.6, 5.9):
            ball(k, "Secondary", (x, y, h), (x, y + 0.6, h), 0.64, 8, 0.08)
            k.loft("Primary", FLAT, [[(s * u, v, w) for u, w in ((2.4, h - 0.3), (3.0, h - 0.3), (3.0, h + 0.3), (2.4, h + 0.3))] for v in (y + 0.08, y + 0.52)])
    # ---- loading gate under the receiver and cooling slats on top of the bands
    for v, h in ((1, 3.6), (-1, -2.55)):
        for y in (-9.1, -8.2, -7.3):
            block(k, "Hardware", 1.55, y - 0.22, y + 0.22, h - 0.12 if v < 0 else h, h if v < 0 else h + 0.22, 0.08)
        keyblock(k, face((0, -4.2, h - 0.05 * v), X, Y, (0, 0, v)), 1.5, 0.85, 0.35, "Secondary")
        for x in (-1.5, 1.5):
            for y in (-8.2, -4.2):
                rivet(k, (x * 1.15, y, h), (0, 0, v), 0.36)
    # hatches on the joint block
    for v, h in ((1, 2.75), (-1, -0.55)):
        fr = face((0, -0.08, h), X, Y, (0, 0, v))
        k.slab("Primary", fr, box(-1.15, -0.8, 1.15, 0.8, 0.3), 0.3, 0.08)
        keyblock(k, fr @ Matrix.Translation((0, 0, 0.25)), 0.75, 0.5, 0.25, "Secondary")
    # heat collars on the barrels before the block
    for x in (-1.65, 1.65):
        ball(k, "Detail", (x, 6.9, z), (x, 7.25, z), 1.42, 12, 0.08)
        ball(k, "Primary", (x, 7.6, z), (x, 8.3, z), 1.5, 12, 0.14)

    bearings(k)
    return b
