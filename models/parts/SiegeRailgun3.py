"""A bridge of steel: open trusses run the whole length to one heavy weight at the far end."""

from kit.railgun import Railgun, block, round_piece, scope

GRADE = "Siege"
MUZZLE = (0, 23.4, 0)
COLORS = ("#5a6a70", "#2f3336", "#b03a2e", "#17191c", "#4b5056")
GLOW = "#ffb45a"


def build():
    p = Railgun("SiegeRailgun3", 6, [(-8, 4.0), (8, 4.0), (22.6, 3.0)], [(1.7, 0.9), (1.7, 0.95), (1.4, 1.4)], [(-8, -4.0), (8, -4.0), (22.6, -3.0)], [(1.7, 0.9), (1.7, 0.95), (1.4, 1.4)])
    p.frame(-20, "plate")
    p.shells()
    with p.group("Conductors"):
        for s in (1, -1):
            block(p, "Hardware", [(3, 1.1, *sorted((s * 1.2, s * 2.0))), (23.4, 1.1, *sorted((s * 1.2, s * 2.0)))], 0.2)
            block(p, "Glow", [(6, 0.35, *sorted((s * 1.1, s * 1.4))), (22.6, 0.35, *sorted((s * 1.1, s * 1.4)))], 0.1)
    with p.group("Trusses"):
        for x in (1, -1):
            for s in (1, -1):
                for i in range(5):
                    y = 3.4 + i * 3.5
                    a, b = (1.7, 4.0) if i % 2 else (4.0, 1.7)
                    p.turned("Primary", (x * 1.15, y, s * a), (x * 1.15, y + 3.5, s * b), [(0, 0.42), (1, 0.42)], 6)
    with p.group("Back trusses"):
        for x in (1, -1):
            for s in (1, -1):
                p.turned("Primary", (x * 3.4, -19.0, s * 4.0), (x * 1.8, -4.0, s * 4.0), [(0, 0.55), (1, 0.55)], 8)
                for i in range(4):
                    y = -18.8 + i * 3.6
                    w = 3.4 - i * 0.4
                    p.turned("Primary", (x * w, y, s * 4.0 * (-1) ** i), (x * (w - 0.4), y + 3.6, s * -4.0 * (-1) ** i), [(0, 0.45), (1, 0.45)], 8)
    with p.group("Weight"):
        block(p, "Secondary", [(-23.8, 4.0, -4.2, 4.2), (-23.2, 4.9, -4.9, 4.9), (-19.2, 4.9, -4.9, 4.9), (-18.4, 4.2, -4.4, 4.4)], 0.8)
        for x in (2.4, -2.4):
            round_piece(p, "Accent", -24.0, -23.0, [(0, 0.9), (0.3, 1.2), (1, 1.2)], x, 0, 6)
    with p.group("Red gates"):
        for s in (1, -1):
            z = sorted((s * 1.3, s * 4.95))
            for y in (12.6, 21.4):
                block(p, "Accent", [(y, 2.1, *z), (y + 1.4, 2.1, *z)], 0.3)
    with p.group("Sight"):
        scope(p, -8.0, 10.0, 2.7, 3.5, 3.0, 0.9)
        for y in (-3.0, 4.0):
            p.turned("Hardware", (1.0, y, 3.5), (2.7, y, 3.5), [(0, 0.5), (1, 0.5)], 8)
    p.worn()
    return p
