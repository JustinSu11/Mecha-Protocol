"""Arrow Storm. Four thick iron barrels held by bolted clamps, with long rounds in racks like arrows in a quiver."""

from kit.antiair import barrel, bearings, cartridge, case, receiver, start, wear

GRADE = "Siege"
MUZZLE = (0, 14.9, 0)
COLORS = ("#6a5646", "#56636f", "#b8793a", "#17191c", "#4b5056")
GLOW = "#ffa436"


def build():
    p = start("SiegeFlak")
    with p.group("Housing"):
        receiver(p, 6, [(-10.0, 2.8, -3.2, 3.2), (-8.0, 3.2, -3.7, 3.7), (-2.0, 3.2, -3.7, 3.7), (1.2, 3.1, -3.2, 3.2)], 0.25)
    with p.group("Four barrels"):
        for x, z in ((-1.65, 1.5), (1.65, 1.5), (-1.65, -1.5), (1.65, -1.5)):
            barrel(p, x, z, 0.0, 14.95, 0.95, 1.35, 1.6)
        for y in (2.6, 6.2, 9.8):
            case(p, "Secondary", [(y, 3.0, -2.8, 2.8), (y + 1.1, 3.0, -2.8, 2.8)], corner=0.25)
            for s in (1, -1):
                for z in (1.5, -1.5):
                    p.turned("Accent", (s * 2.9, y + 0.55, z), (s * 3.4, y + 0.55, z), [(0, 0.45), (0.6, 0.45), (1, 0.3)], 6)
    with p.group("Quiver"):
        case(p, "Secondary", [(-13.8, 3.0, -3.0, 3.0), (-9.6, 3.3, -3.4, 3.4)], corner=0.3)
        for x in (-2.0, 0, 2.0):
            for z in (4.3, 5.8):
                cartridge(p, (x, -13.0, z), (x, -4.4, z), 0.76, 6)
        for y in (-11.0, -7.8):
            case(p, "Hardware", [(y, 3.1, 3.2, 5.9), (y + 0.8, 3.1, 3.2, 5.9)], corner=0.2)
    with p.group("Bearings"):
        bearings(p, -1.8)
    wear(p, 6)
    return p
