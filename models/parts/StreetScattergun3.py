"""Alley Twins: a short, wide double barrel in chrome, two barrels side by side that step down at the tips, with a curved lever over a cobalt breech.

References: pump and semi-auto shotguns in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
shell saddle, photo by Mesa Tactical, CC BY, pierced heat shield, photo by Laineema, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_street import V, look3
from parts.StreetScattergun import PAINTS as _PAINTS
from parts.StreetScattergun import MESHES as _MESHES
from parts.StreetScattergun import bearings, bolt, coilover, collar, cross, deck, deck_louvres, hole, lathe, pipetip, plate, prism, rect, shell, start, vband

GRADE = "Street"
PAINTS = dict(_PAINTS)
MESHES = dict(_MESHES)
PLAIN = 9000
MUZZLE = (0, 11.9, 1.0)


def build():
    b, k = start("StreetScattergun3")
    z, x = 1.0, 1.42

    # ---- receiver: short and wide, a dark core between cobalt sides
    prism(k, "Hardware", -2.45, 2.45, [(-11.3, -1.8), (-10.3, -2.6), (-3.2, -2.6), (-2.2, -1.9), (-2.2, 2.2), (-3.2, 2.7), (-10.0, 2.7), (-11.3, 1.9)], 0.4)
    for s in (1, -1):
        plate(k, "Primary", s, 2.35, 0.55, [(-11.2, -1.6), (-10.2, -2.4), (-3.3, -2.4), (-2.3, -1.7), (-2.3, 2.0), (-3.3, 2.55), (-9.9, 2.55), (-11.2, 1.7)], 0.16)
        for zz in (1.55, 2.0):
            plate(k, "Secondary", s, 2.85, 0.22, rect(-10.1, zz, -2.8, zz + 0.27, 0.08), 0.03)
        # four shells lying along the flank, one over the other, under two straps
        plate(k, "Hardware", s, 2.85, 0.25, rect(-9.8, -2.2, -5.1, 1.3, 0.35), 0.06)
        for i in range(4):
            shell(k, (s * 3.68, -9.5, -1.75 + i * 1.04), (0, 1, 0), 4.3, 0.52)
        for y in (-7.35, -5.85):
            plate(k, "Hardware", s, 4.22, 0.26, rect(y - 0.22, -2.3, y + 0.22, 1.9, 0.12), 0.05)
            for zz in (-2.05, 1.65):
                bolt(k, (s * 4.48, y, zz), (s, 0, 0), 0.2)
        for y, zz in ((-10.55, 0.75), (-10.55, -0.75), (-3.85, -0.2)):
            hole(k, (s * 2.9, y, zz), (s, 0, 0), 0.34)
        bolt(k, (s * 2.9, -3.1, -1.8), (s, 0, 0), 0.24)
    deck_louvres(k, 1, 2.65, 2.0, -9.6, -4.0, 4)
    deck_louvres(k, -1, -2.55, 2.0, -9.6, -4.0, 3)

    # ---- breech: a chrome frame and a cobalt door with a hub behind each barrel
    cross(k, "Accent", -11.65, -11.2, rect(-2.8, -1.9, 2.8, 2.2, 0.9))
    cross(k, "Primary", -11.9, -11.55, rect(-2.4, -1.5, 2.4, 1.8, 0.7), 0.08)
    for s in (1, -1):
        collar(k, "Hardware", s * 1.15, 0.2, -12.0, -11.82, 0.85, 10, 0.04)
        collar(k, "Accent", s * 1.15, 0.2, -12.0, -11.92, 0.42, 8, 0.02)
        for zz in (-1.05, 1.4):
            bolt(k, (s * 2.05, -11.85, zz), (0, -1, 0), 0.22)

    # ---- the curved lever over the breech
    lever = [(0, -3.4, 2.7), (0, -4.6, 4.0), (0, -7.0, 4.55), (0, -9.4, 4.45), (0, -11.1, 3.7), (0, -11.8, 2.5)]
    pipe(k, "Accent", lever, 0.46, 8, 3)
    for y, zz, dz in ((-5.5, 4.26, 0.22), (-8.3, 4.53, 0.0), (-10.55, 3.98, -0.5)):
        spun(k, "Primary", (0, y - 0.45, zz - dz * 0.45), (0, y + 0.45, zz + dz * 0.45), [(0, 0.55), (0.2, 0.7), (0.8, 0.7), (1, 0.55)], 10)
    for y in (-3.4, -11.4):
        prism(k, "Detail", -0.65, 0.65, [(y - 0.6, 2.45), (y + 0.6, 2.45), (y + 0.35, 3.35), (y - 0.35, 3.35)], 0.15)
        for s in (1, -1):
            bolt(k, (s * 0.65, y, 2.95), (s, 0, 0), 0.24)
    spun(k, "Red", (-0.75, -11.8, 2.5), (0.75, -11.8, 2.5), [(0, 0.28), (0.2, 0.4), (0.8, 0.4), (1, 0.28)], 8)

    # ---- the two barrels, side by side, stepping down at the tips
    for s in (1, -1):
        cx = s * x
        collar(k, "Detail", cx, z, -2.4, -1.6, 1.52, 14)
        lathe(k, "Accent", cx, z, [(-1.8, 1.36), (8.7, 1.36)], 14)
        for y in (4.35, 5.0):
            collar(k, "Primary", cx, z, y, y + 0.4, 1.5, 14, 0.06)
        lathe(k, "Accent", cx, z, [(8.6, 1.06), (10.6, 1.06)], 12)
        collar(k, "Copper", cx, z, 9.55, 10.05, 1.14, 12, 0.04)
        collar(k, "Foam", cx, z, 10.05, 10.4, 1.13, 12, 0.04)
        lathe(k, "Hardware", cx, z, [(10.5, 0.92), (11.8, 0.92), (11.95, 0.8), (11.95, 0.6), (11.3, 0.58)], 12, False)
        lathe(k, "Hardware", cx, z, [(10.9, 0.62), (11.5, 0.62)], 8)
        hole(k, (s * (x + 1.32), 7.2, z), (s, 0, 0), 0.34)
    # clamps round both, with bolts
    for y0, y1, r, ch in ((2.75, 3.5, 1.52, "Detail"), (6.2, 6.85, 1.52, "Detail"), (8.45, 9.1, 1.46, "Hardware")):
        w = x + r
        cross(k, ch, y0, y1, [(-x - 0.6, z - r), (-0.5, z - r), (0, z - r + 0.55), (0.5, z - r), (x + 0.6, z - r), (w, z - 0.6), (w, z + 0.6), (x + 0.6, z + r), (0.5, z + r), (0, z + r - 0.55), (-0.5, z + r), (-x - 0.6, z + r), (-w, z + 0.6), (-w, z - 0.6)])
        for s in (1, -1):
            bolt(k, (s * w, (y0 + y1) / 2, z), (s, 0, 0), 0.26)

    # ---- the rib between the barrels: cobalt, drilled, with the twin stripe
    prism(k, "Primary", -0.68, 0.68, [(-2.3, 1.9), (8.3, 1.9), (7.7, 2.85), (-2.3, 2.85)], 0.16)
    for u in (-0.33, 0.33):
        prism(k, "Secondary", u - 0.13, u + 0.13, [(-2.0, 2.8), (7.5, 2.8), (7.4, 3.03), (-1.9, 3.03)], 0.03)
    for y in (-0.9, 4.9):
        for s in (1, -1):
            hole(k, (s * 0.64, y, 2.45), (s, 0, 0), 0.2)

    # ---- under the barrels: a cobalt wedge that thins to the front, and a coil-over along it
    prism(k, "Hardware", -1.5, 1.5, [(-2.4, -2.6), (1.0, -2.6), (7.0, -0.9), (7.0, -0.1), (-2.4, -0.1)], 0.2)
    for s in (1, -1):
        plate(k, "Primary", s, 1.4, 0.75, [(-2.3, -2.95), (1.0, -2.95), (7.5, -1.1), (7.5, -0.25), (-2.3, -0.25)], 0.22)
        plate(k, "Secondary", s, 2.1, 0.22, [(-2.0, -2.6), (1.0, -2.6), (6.6, -1.0), (6.6, -0.65), (0.9, -2.22), (-2.0, -2.22)], 0.03)
        for i in range(4):
            y = 0.1 + i * 1.15
            top = -0.6
            low = -1.75 + i * 0.3
            plate(k, "Hardware", s, 2.1, 0.18, rect(y, low, y + 0.5, top, 0.14), 0.03)
    coilover(k, (0, -1.6, -3.75), (0, 6.9, -2.05), 0.6)
    prism(k, "Detail", -0.42, 0.42, [(-2.0, -4.0), (-1.2, -3.9), (-1.1, -2.6), (-2.3, -2.4)], 0.1)
    prism(k, "Detail", -0.42, 0.42, [(6.5, -2.45), (7.3, -2.2), (7.1, -0.8), (6.3, -0.9)], 0.1)

    # ---- two short polished pipes under the breech
    for s in (1, -1):
        pipe(k, "Accent", [(s * 0.9, -3.4, -2.4), (s * 1.35, -4.4, -3.45), (s * 1.35, -6.0, -3.55), (s * 1.35, -10.0, -3.55)], 0.55, 8, 2)
        for y in (-5.6, -8.4):
            vband(k, y, s * 1.35, -3.55, 0.55, 10)
            prism(k, "Hardware", *sorted((s * 1.0, s * 1.7)), [(y - 0.3, -3.2), (y + 0.3, -3.2), (y + 0.3, -2.4), (y - 0.3, -2.4)], 0.08)
        pipetip(k, s * 1.35, -3.55, -9.9, -1, 0.6, 1.8)
    # the hinge the barrels break on
    spun(k, "Hardware", (-3.0, -2.2, -2.15), (3.0, -2.2, -2.15), [(0, 0.7), (1, 0.7)], 12)
    for s in (1, -1):
        spun(k, "Accent", (s * 2.9, -2.2, -2.15), (s * 3.35, -2.2, -2.15), [(0, 0.95), (0.6, 0.95), (1, 0.75)], 12)
        bolt(k, (s * 3.35, -2.2, -2.15), (s, 0, 0), 0.4, "Detail")

    # ---- the cheeks that carry the bearings
    for s in (1, -1):
        plate(k, "Primary", s, 2.45, 0.8, [(-2.5, -1.6), (0.9, -1.6), (2.2, -0.4), (2.2, 1.7), (1.2, 2.5), (-2.5, 2.5)], 0.2)
        bolt(k, (s * 3.25, -2.05, 2.0), (s, 0, 0), 0.24)
    bearings(k, 3.15, 0.0, 0.2, 2.15)
    look3(b)
    return b
