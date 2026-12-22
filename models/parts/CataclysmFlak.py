"""Meteor Shower. Four barrels of different length break out of cracked armor with fire in every gap."""

from kit.antiair import barrel, bearings, box, case, flank, frame, receiver, start, wear, wheel

GRADE = "Cataclysm"
MUZZLE = (0, 14.9, 0)
COLORS = ("#4d5230", "#a33a2a", "#c7b23a", "#17191c", "#4b5056")
GLOW = "#ff4678"


def build():
    p = start("CataclysmFlak")
    with p.group("Housing"):
        receiver(p, 9, [(-13.0, 2.0, -2.6, 2.6), (-10.6, 3.0, -3.4, 3.4), (-2.4, 3.2, -3.6, 3.6), (1.0, 3.0, -3.1, 3.1)], 0.45)
    with p.group("Four barrels"):
        for (x, z), end in zip(((-1.65, 1.5), (1.65, 1.5), (-1.65, -1.5), (1.65, -1.5)), (14.95, 13.6, 13.9, 14.95)):
            barrel(p, x, z, 0.0, end, 0.8, 1.6, 2.0)
        case(p, "Glow", [(1.0, 2.2, -2.0, 2.0), (8.6, 2.1, -1.9, 1.9)], corner=0.4)
    with p.group("Cracked armor"):
        for s in (1, -1):
            for y, z0, z1, long in ((1.4, 0.3, 2.9, 3.6), (1.6, -2.9, -0.2, 2.6), (5.4, -0.4, 2.8, 3.4), (4.6, -2.8, -0.9, 4.4)):
                p.slab("Primary", flank(s, 2.1, y + long / 2, (z0 + z1) / 2), [(-long / 2, -(z1 - z0) / 2), (long / 2 - 0.5, -(z1 - z0) / 2), (long / 2, 0.2), (long / 2 - 0.3, (z1 - z0) / 2), (-long / 2 + 0.3, (z1 - z0) / 2)], 1.0, 0.2)
        for x0, y, long in ((-1.2, 1.6, 4.4), (1.2, 1.4, 3.2), (-1.1, 6.4, 2.4), (1.2, 5.0, 3.8)):
            for up in (1, -1):
                p.slab("Primary", frame((x0, 0, up * 2.0), (1, 0, 0), (0, 1, 0)), box(-1.0, y, 1.0, y + long, 0.35), up * 1.0, 0.18 if up > 0 else 0.0)
    with p.group("Wheel of rounds"):
        wheel(p, -7.2, 3.2, 3.7, 9, 9, 0.8, 0, "Secondary")
    with p.group("Bearings"):
        bearings(p, -1.8)
    wear(p, 9)
    return p
