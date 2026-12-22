"""Skylight. Two slim barrels, one above the other, under a long pierced roof. Rounds slide in from the side."""

from kit.antiair import barrel, bearings, cartridge, case, receiver, ringsight, spring, start, wear

GRADE = "Street"
MUZZLE = (0, 14.9, 0)
COLORS = ("#2f6350", "#d8d2c2", "#d0802a", "#17191c", "#b6b9bd")


def build():
    p = start("StreetFlak2")
    with p.group("Housing"):
        receiver(p, 3, [(-13.4, 1.6, -2.4, 2.4), (-10.6, 2.4, -3.4, 3.2), (-2.4, 2.5, -3.4, 3.2), (0.8, 2.2, -2.8, 2.6)], 0.35)
    with p.group("Slim barrels"):
        for x in (-1.5, 1.5):
            barrel(p, x, 0, 0.0, 14.95, 0.7, 2.0, 2.4)
            spring(p, x, 0, 6.6, 11.4, 0.98, 6, 0.24, "Accent")
    with p.group("Pierced roof"):
        case(p, "Secondary", [(0.4, 2.5, 1.0, 2.6), (6.0, 2.4, 0.9, 1.8)], corner=0.3)
        for y in (1.6, 3.2, 4.8):
            for s in (1, -1):
                p.turned("Hardware", (s * 2.2, y, 1.7), (s * 2.55, y, 1.7), [(0, 0.45), (1, 0.45)], 12)
    with p.group("Side feed"):
        for z in (-1.9, -0.3, 1.3):
            cartridge(p, (3.4, -13.0, z), (3.4, -5.4, z), 0.76, 3)
            cartridge(p, (-3.4, -13.0, z), (-3.4, -5.4, z), 0.76, 3)
        for y in (-11.4, -8.4):
            case(p, "Hardware", [(y, 4.4, -2.9, 2.3), (y + 0.8, 4.4, -2.9, 2.3)], corner=0.15)
    with p.group("Ring sight"):
        ringsight(p, -1.4, 5.0, 1.7, channel="Accent")
        p.turned("Hardware", (0, -1.4, 2.8), (0, -1.4, 3.5), [(0, 0.6), (1, 0.4)], 12)
    with p.group("Bearings"):
        bearings(p, -1.8, 0, 2.4)
    wear(p, 3)
    return p
