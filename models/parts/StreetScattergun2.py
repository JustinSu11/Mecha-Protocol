"""Rail Rider: a slim pump gun in an open frame of two polished pipes that run from the back to the tip.

References: pump and semi-auto shotguns in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
shell saddle, photo by Mesa Tactical, CC BY, pierced heat shield, photo by Laineema, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_street import V, look3
from parts.StreetScattergun import PAINTS as _PAINTS
from parts.StreetScattergun import MESHES as _MESHES
from parts.StreetScattergun import bearings, bolt, coilover, collar, cross, deck, hole, lathe, pipetip, plate, port, prism, rect, shell, start, vband

GRADE = "Street"
PAINTS = dict(_PAINTS)
MESHES = dict(_MESHES)
PLAIN = 9000
MUZZLE = (0, 11.9, 1.2)


def build():
    b, k = start("StreetScattergun2")
    z, mz, rail = 1.2, -1.2, 4.35

    # ---- receiver: low and flat, a dark core between cobalt sides
    prism(k, "Hardware", -1.45, 1.45, [(-11.2, -2.2), (-10.4, -2.75), (-2.6, -2.75), (-1.7, -2.0), (-1.7, 2.35), (-2.6, 2.85), (-10.2, 2.85), (-11.2, 2.0)], 0.3)
    for s in (1, -1):
        plate(k, "Primary", s, 1.4, 0.55, [(-11.1, -1.9), (-10.2, -2.55), (-2.7, -2.55), (-2.0, -1.8), (-2.0, 2.1), (-2.9, 2.65), (-10.0, 2.65), (-11.1, 1.8)], 0.16)
        for zz in (1.62, 2.07):
            plate(k, "Secondary", s, 1.9, 0.22, rect(-10.2, zz, -2.3, zz + 0.27, 0.08), 0.03)

        # ---- four shells that stick out of a loading block, brass heads first
        plate(k, "Hardware", s, 1.9, 0.75, rect(-10.1, -1.75, -3.3, 1.1, 0.5), 0.14)
        for i in range(4):
            y = -9.15 + i * 1.62
            shell(k, (s * 4.7, y, -0.32), (-s, 0, 0), 2.5, 0.72)
            spun(k, "Hardware", (s * 4.6, y, -0.32), (s * 4.78, y, -0.32), [(0, 0.46), (1, 0.44)], 8)
            spun(k, "Accent", (s * 2.55, y, -0.32), (s * 3.0, y, -0.32), [(0, 0.95), (0.6, 0.95), (1, 0.78)], 10)
        for zz in (-1.45, 0.8):
            bolt(k, (s * 2.65, -9.85, zz), (s, 0, 0), 0.24)
        for y, zz in ((-10.55, -0.1), (-2.65, -0.1)):
            hole(k, (s * 1.95, y, zz), (s, 0, 0), 0.28)
    # the breech: a chrome frame, a cobalt door and a hub
    cross(k, "Accent", -11.45, -11.1, rect(-1.85, -2.0, 1.85, 2.2, 0.8))
    cross(k, "Primary", -11.62, -11.3, rect(-1.4, -1.55, 1.4, 1.75, 0.6), 0.08)
    port(k, 0, 0.1, 0.9)
    for x in (-0.95, 0.95):
        for zz in (-1.0, 1.2):
            bolt(k, (x, -11.62, zz), (0, -1, 0), 0.22)

    # ---- two dampers on the receiver, under the rails
    for s in (1, -1):
        coilover(k, (0, -10.2, s * 3.45), (0, -3.0, s * 3.45), 0.52, 6)
        for y in (-10.2, -3.0):
            prism(k, "Detail", -0.42, 0.42, [(y - 0.45, min(s * 2.6, s * 3.5)), (y + 0.45, min(s * 2.6, s * 3.5)), (y + 0.45, max(s * 2.6, s * 3.5)), (y - 0.45, max(s * 2.6, s * 3.5))], 0.1)

    # ---- the frame: two thin polished pipes, from the back to the tip
    for s in (1, -1):
        edge = 2.2 if s > 0 else -2.0
        spun(k, "Accent", (0, -11.27, edge - s * 0.05), (0, -11.27, edge + s * 0.4), [(0, 0.72), (0.6, 0.72), (1, 0.55)], 12)
        pipe(k, "Accent", [(0, -11.27, edge + s * 0.3), (0, -11.57, s * 3.25), (0, -10.7, s * rail), (0, -6.0, s * rail), (0, 2.0, s * rail), (0, 9.7, s * rail)], 0.42, 8, 2)
        pipetip(k, 0, s * rail, 9.4, 1, 0.46, 1.5)
        for y in (-7.8, -4.6, -1.4, 3.4, 6.6):
            vband(k, y, 0, s * rail, 0.42, 8)

    # ---- barrel and tube magazine
    lathe(k, "Hardware", 0, z, [(-1.9, 0.95), (10.6, 0.95)], 12)
    collar(k, "Detail", 0, z, -1.9, -1.1, 1.4, 12)
    lathe(k, "Hardware", 0, mz, [(-1.9, 0.8), (8.9, 0.8)], 10)
    collar(k, "Accent", 0, mz, 8.7, 9.4, 1.0, 10)
    collar(k, "Red", 0, mz, 9.35, 9.8, 0.6, 6, 0.05)
    # pierced heat shield
    lathe(k, "Primary", 0, z, [(2.9, 1.15), (3.1, 1.34), (7.5, 1.34), (7.7, 1.15)], 12)
    for i, a in enumerate((0.0, 1.05, 2.09, math.pi, -1.05 + TAU, 4.19)):
        d = V(math.cos(a), 0, math.sin(a))
        if d.z < -0.5:
            continue
        for y in (4.2, 6.2):
            hole(k, V(0, y + (0.35 if i % 2 else 0), z) + d * 1.3, d, 0.3)
    for y in (2.6, 7.7):
        collar(k, "Secondary", 0, z, y, y + 0.35, 1.48, 12, 0.06)
    # choke at the mouth, heat tint and a dark bore
    collar(k, "Accent", 0, z, 10.2, 10.75, 1.15, 12, 0.08)
    collar(k, "Copper", 0, z, 10.75, 11.1, 1.0, 12, 0.04)
    collar(k, "Foam", 0, z, 11.1, 11.35, 0.99, 12, 0.04)
    lathe(k, "Accent", 0, z, [(11.3, 0.95), (11.4, 1.14), (11.88, 1.14), (11.95, 1.0), (11.95, 0.68), (11.6, 0.66)], 12, False)
    lathe(k, "Hardware", 0, z, [(10.9, 0.7), (11.92, 0.7)], 10)
    # clamps that hold barrel and tube together
    for y0, y1 in ((8.2, 8.9), (-0.4, 0.3)):
        cross(k, "Detail", y0, y1, [(-0.8, mz - 1.0), (0.8, mz - 1.0), (1.1, mz), (0.7, 0.0), (1.2, z - 0.5), (1.2, z + 0.5), (0.6, z + 1.2), (-0.6, z + 1.2), (-1.2, z + 0.5), (-1.2, z - 0.5), (-0.7, 0.0), (-1.1, mz)])
        for s in (1, -1):
            bolt(k, (s * 1.2, (y0 + y1) / 2, z), (s, 0, 0), 0.24)
    # the struts that hang the clamps on both pipes
    for y in (9.6, -0.05):
        for z0, z1 in ((z + 0.9, rail), (-rail, z - 0.9 if y > 9 else mz - 0.9)):
            prism(k, "Hardware", -0.3, 0.3, [(y - 0.3, z0), (y + 0.3, z0), (y + 0.3, z1), (y - 0.3, z1)], 0.08)
            collar(k, "Detail", 0, z1 if z0 < 0 else z0 + 0.6, y - 0.42, y + 0.42, 0.45, 6, 0.06)
    # ---- the pump: a ribbed cobalt forearm that rides the tube
    prism(k, "Primary", -1.55, 1.55, [(2.9, -2.6), (3.6, -3.15), (7.0, -3.15), (7.7, -2.5), (7.7, -0.25), (2.9, -0.25)], 0.35)
    for s in (1, -1):
        for i in range(4):
            y = 3.6 + i * 0.95
            plate(k, "Hardware", s, 1.5, 0.22, rect(y, -2.55, y + 0.45, -0.75, 0.14), 0.04)
        plate(k, "Secondary", s, 1.5, 0.25, rect(3.3, -3.0 + 0.25, 7.3, -2.75 + 0.25, 0.08), 0.03)
        # the action bar back to the receiver
        pipe(k, "Accent", [(s * 1.25, 3.2, -1.7), (s * 1.3, 0.5, -1.9), (s * 1.3, -2.2, -1.9)], 0.3, 6, 2)
    for y in (2.75, 7.85):
        collar(k, "Accent", 0, mz, y - 0.25, y + 0.25, 1.3, 10, 0.08)

    for x in (-0.8, 0.45):
        deck(k, "Secondary", -1, -3.08, 0.25, rect(x, 3.75, x + 0.35, 6.85, 0.1), 0.03)

    # ---- the cheeks that carry the bearings
    for s in (1, -1):
        plate(k, "Primary", s, 1.2, 0.75, [(-2.4, -1.7), (0.8, -1.7), (2.1, -0.6), (2.1, 1.5), (1.1, 2.3), (-2.4, 2.3)], 0.18)
        bolt(k, (s * 1.95, -2.0, 1.9), (s, 0, 0), 0.22)
    bearings(k, 1.9, 0.0, 0.0, 2.15)
    look3(b)
    return b
