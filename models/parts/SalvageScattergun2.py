"""Twin Horns: a break-open double gun, two flared barrels side by side over a row of springs, behind a hinge as thick as a truck axle.

References: pump and semi-auto shotguns in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
shell saddle, photo by Mesa Tactical, CC BY, pierced heat shield, photo by Laineema, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_salvage import V, number, ratchet, strap
from parts.SalvageScattergun import MESHES, PAINTS, adapter, barrel, bearings, bolt, collar, cross, lathe, plate, prism, rect, shell, side, yoke

GRADE = "Salvage"
PLAIN = 9000
MUZZLE = (0, 11.9, 1.2)
Z, XB = 1.2, 1.65


def pair(w, lo, hi, waist=0.45):
    """A clamp outline round both barrels."""
    return [(-w, Z - lo + 0.55), (-w + 0.6, Z - lo), (-0.6, Z - lo), (0, Z - lo + waist), (0.6, Z - lo), (w - 0.6, Z - lo), (w, Z - lo + 0.55),
            (w, Z + hi - 0.55), (w - 0.6, Z + hi), (0.6, Z + hi), (0, Z + hi - waist), (-0.6, Z + hi), (-w + 0.6, Z + hi), (-w, Z + hi - 0.55)]


def build():
    b = Remake("SalvageScattergun2", (12, 24, 10), PAINTS, MESHES)
    b.main.bevel = 0
    k = b.node("keep", soft=0)

    # ---- two flared barrels, each with a lip from its own donor
    for s, lip in ((-1, "Primary"), (1, "Secondary")):
        x = s * XB
        barrel(k, x, Z, -2.4, 8.6, 11.95, 1.08, 1.66, lip, 12)
        collar(k, "Ivory", x, Z, 9.3, 9.95, 1.52, 12)
    for y0, y1, w, h, ch in ((2.5, 3.9, 3.05, 1.45, "Secondary"), (6.5, 7.3, 2.95, 1.35, "Primary"), (-0.4, 0.4, 2.9, 1.35, "Ivory")):
        cross(k, ch, y0, y1, pair(w, h, h))
        for x in (-w + 0.65, w - 0.65):
            for zz, n in ((Z + h, 1), (Z - h, -1)):
                bolt(k, (x, (y0 + y1) / 2, zz), (0, 0, n), 0.28)
        if y0 > 0:
            for s in (1, -1):
                bolt(k, (s * w, (y0 + y1) / 2, Z), (s, 0, 0), 0.34, "Copper")
    # a rib between the barrels on posts, with a bead
    prism(k, "Hardware", -0.3, 0.3, [(-2.4, Z + 1.3), (9.6, Z + 1.3), (9.6, Z + 1.7), (-2.4, Z + 1.7)], 0.08)
    for y in (-1.6, 1.4, 5.2, 9.2):
        prism(k, "Ivory", -0.45, 0.45, [(y - 0.3, Z + 0.3), (y + 0.3, Z + 0.3), (y + 0.3, Z + 1.55), (y - 0.3, Z + 1.55)], 0.08)
    bolt(k, (0, 9.3, Z + 1.7), (0, 0, 1), 0.3, "Copper")

    # ---- the row of springs under the pair, on two guide rods
    for x in (-1.15, 1.15):
        zs = -1.25
        lathe(k, "Hardware", x, zs, [(-2.2, 0.48), (8.4, 0.48)], 8)
        for i in range(8):
            y = -0.85 + i * 0.82
            lathe(k, "Ivory", x, zs, [(y, 0.55), (y + 0.12, 0.92), (y + 0.34, 0.92), (y + 0.46, 0.55)], 8, False)
        collar(k, "Primary", x, zs, 5.7, 7.5, 1.05, 10)
        collar(k, "Accent", x, zs, 7.9, 8.5, 0.75, 6)
        collar(k, "Secondary", x, zs, -1.7, -0.9, 1.0, 10)
    # the shoe that holds the spring ends, hung on the front clamp
    cross(k, "Accent", 6.6, 7.2, box(-2.35, -2.35, 2.35, 0.0, 0.5))
    for x in (-1.9, 1.9):
        bolt(k, (x, 7.2, -0.5), (0, 1, 0), 0.26)
    cross(k, "Hardware", 2.9, 3.5, box(-2.0, -2.1, 2.0, -0.1, 0.4))

    # ---- the hinge: a truck axle with bolted hubs
    ax = lambda x: (x, -3.0, -2.2)
    spun(k, "Ivory", ax(-3.9), ax(3.9), [(0, 0.75), (0.02, 0.9), (0.98, 0.9), (1, 0.75)], 12)
    for x in (-1.2, 1.2):
        spun(k, "Accent", ax(x - 0.3), ax(x + 0.3), [(0, 1.0), (0.2, 1.14), (0.8, 1.14), (1, 1.0)], 12)
    for s in (1, -1):
        spun(k, "Primary", ax(s * 2.75), ax(s * 4.1), [(0, 1.15), (0.1, 1.35), (0.9, 1.35), (1, 1.15)], 14)
        spun(k, "Hardware", ax(s * 4.05), ax(s * 4.4), [(0, 0.85), (1, 0.7)], 12)
        spun(k, "Ivory", ax(s * 4.35), ax(s * 4.6), [(0, 0.45), (1, 0.38)], 6)
        for i in range(4):
            t = TAU * i / 4 + 0.3
            bolt(k, (s * 4.12, -3.0 + math.cos(t) * 0.98, -2.2 + math.sin(t) * 0.98), (s, 0, 0), 0.2)

    # ---- receiver: a dark breech, flat cheeks from two machines
    prism(k, "Hardware", -2.0, 2.0, [(-11.4, -1.5), (-10.4, -2.2), (-4.0, -2.5), (-2.2, -1.9), (-2.2, 2.6), (-4.0, 3.0), (-9.8, 2.8), (-11.6, 1.5)], 0.35)
    for s, num in ((1, "62"), (-1, "35")):
        plate(k, "Accent", s, 1.9, 0.6, [(-11.8, -1.0), (-10.5, -2.3), (-6.0, -2.4), (-5.4, 2.6), (-10.0, 2.6), (-11.8, 1.3)], 0.18)
        plate(k, "Secondary", s, 1.9, 0.6, [(-4.9, -2.45), (-2.9, -2.45), (-2.1, -1.7), (-2.1, 2.6), (-4.6, 2.6)], 0.18)
        adapter(k, s, 2.3, -5.9, -1.5, -3.6, 1.9, 0.35, 0.25)
        number(k, side(s, 2.62, -4.75, 0.2), num, 1.35, "Hardware", 4 if s > 0 else 9)
        for y, zz in ((-2.6, -1.9), (-4.5, -1.95)):
            bolt(k, (s * 2.5, y, zz), (s, 0, 0), 0.25)
        for y, zz in ((-11.3, 0.9), (-6.0, 2.2), (-9.0, 1.9)):
            bolt(k, (s * 2.5, y, zz), (s, 0, 0), 0.25)
        # shells stand in a carrier, their brass heads up
        plate(k, "Hardware", s, 2.45, 0.3, rect(-10.95, -1.7, -6.5, 0.5, 0.3), 0.08)
        for i in range(3):
            shell(k, (s * 3.3, -10.2 + i * 1.5, -2.0), (0, 0, 1), "Primary" if i != 1 else "Secondary", 3.8, 0.66)
        for zz, ch in ((-1.35, "Ivory"), (0.0, "Gold")):
            plate(k, ch, s, 3.8, 0.3, rect(-11.05, zz - 0.3, -6.4, zz + 0.3, 0.12), 0.07)
            for y in (-10.95, -6.5):
                prism(k, ch, *sorted((s * 2.5, s * 4.0)), [(y - 0.18, zz - 0.3), (y + 0.18, zz - 0.3), (y + 0.18, zz + 0.3), (y - 0.18, zz + 0.3)], 0.05)
                bolt(k, (s * 4.1, y, zz), (s, 0, 0), 0.22)
    # ---- top: a donor cover, the break latch and two hammers like horns
    prism(k, "Accent", -1.6, 1.6, [(-9.6, 2.7), (-4.2, 2.9), (-4.7, 3.5), (-9.2, 3.35)], 0.18)
    for x in (-1.15, 1.15):
        for y in (-8.7, -5.3):
            bolt(k, (x, y, 3.42), (0, 0, 1), 0.24)
    spun(k, "Ivory", (0, -7.0, 3.2), (0, -7.0, 3.9), [(0, 0.7), (0.7, 0.7), (1, 0.5)], 12)
    k.bent("Primary", [(0, -7.0, 3.8), (0, -5.4, 3.95), (0.0, -4.0, 3.75)], [0.8, 0.65, 0.5], 0.3, (1, 0, 0))
    for x0, x1 in ((-1.5, -0.7), (0.5, 1.3)):
        prism(k, "Ivory", x0, x1, [(-11.3, 1.7), (-9.7, 2.5), (-9.75, 3.0), (-10.5, 3.0), (-11.35, 2.35)], 0.14)
    spun(k, "Ivory", (-1.85, -10.35, 2.95), (1.75, -10.35, 2.95), [(0, 0.3), (0.06, 0.4), (0.94, 0.4), (1, 0.3)], 8)
    spun(k, "Copper", (1.7, -10.35, 2.95), (2.15, -10.35, 2.95), [(0, 0.55), (0.7, 0.55), (1, 0.4)], 8)
    # ---- back and belly: one steel adapter plate with a single latch off to one side
    cross(k, "Ivory", -11.8, -11.45, box(-2.1, -1.1, 2.1, 1.5, 0.55))
    cross(k, "Primary", -12.0, -11.75, box(0.55, -0.35, 1.75, 0.45, 0.12))  # the hasp
    cross(k, "Hardware", -12.03, -11.9, box(-1.2, -0.13, 0.85, 0.23, 0.08))  # its bar
    for x, z in ((-1.55, 0.95), (1.5, -0.65), (-1.2, -0.7)):
        bolt(k, (x, -11.8, z), (0, -1, 0), 0.22)
    prism(k, "Secondary", -1.45, 1.45, [(-9.6, -2.75), (-4.8, -2.9), (-4.3, -2.2), (-10.1, -2.1)], 0.16)
    loop = [(-1.55, -2.0), (1.55, -2.0), (1.55, -2.8), (1.1, -3.05), (-1.1, -3.05), (-1.55, -2.8)]
    strap(k, [(x, -7.2, z) for x, z in loop], (0, 1, 0), 0.8, 0.18, "Gold")
    ratchet(k, (0, -7.2, -3.1), (1, 0, 0), (0, 0, -1), 0.65)
    for x in (-0.95, 0.95):
        for y in (-8.8, -5.5):
            bolt(k, (x, y, -2.82), (0, 0, -1), 0.24)

    yoke(k, -1.7, 2.5, 3.2, ("Accent", "Accent"))
    bearings(k, 3.2, ("Primary", "Primary"), 2.05)
    return b
