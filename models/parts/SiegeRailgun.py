"""Horizon Breach: long flat beams locked together by four heavy clamps, with a scope as long as the breech."""

from kit.railgun import SCOPE, Railgun, block, round_piece

GRADE = "Siege"
MUZZLE = (0, 23.4, 0)
COLORS = ("#56636f", "#6a5646", "#9a3328", "#17191c", "#55524d")
GLOW = "#ffb445"


def build():
    p = Railgun("SiegeRailgun", 6, [(-19, 2.1), (0, 2.1), (22.6, 2.1)], [(2.3, 1.7), (2.5, 1.7), (2.1, 1.5)], [(-19, -2.4), (0, -2.4), (22.6, -2.1)], [(2.3, 2.1), (2.5, 2.2), (2.1, 1.5)])
    p.frame(-19)
    p.shells()
    p.rails(black=False)
    with p.group("Clamps"):
        for y in (6.6, 12.2, 17.8):
            for s in (1, -1):
                block(p, "Secondary", [(y + 0.08, 0.5, -3.4, 3.4), (y + 1.82, 0.5, -3.4, 3.4)], x=s * 2.65)
                z = sorted((s * 2.6, s * 4.1))
                block(p, "Secondary", [(y, 3.3, *z), (y + 1.9, 3.3, *z)])
                for up in (2.4, -2.4):
                    p.turned("Accent", (s * 3.2, y + 0.95, up), (s * 3.65, y + 0.95, up), [(0, 0.5), (0.6, 0.5), (1, 0.35)], 6)
    with p.group("Muzzle blocks"):
        for s in (1, -1):
            z = sorted((s * 1.2, s * 4.3))
            block(p, "Hardware", [(21.8, 2.5, *z), (23.2, 2.5, *z), (23.8, 2.1, z[0] + 0.3, z[1] - 0.3)])
    with p.group("Butt plate"):
        block(p, "Hardware", [(-23.8, 2.6, -3.6, 2.8), (-22.9, 3.2, -4.4, 3.6), (-21.6, 3.2, -4.4, 3.6), (-21, 2.6, -3.8, 3.0)])
        for x in (-1.6, 1.6):
            p.turned("Hardware", (x, -21.5, -0.4), (x, -16, -0.4), [(0, 0.8), (0.5, 0.8), (0.52, 0.55), (1, 0.55)], 14)
    with p.group("Scope"):
        round_piece(p, "Hardware", -18.5, 3, SCOPE, z=4.2)
        round_piece(p, p.strip, 2.3, 2.6, [(0, 0.48), (1, 0.48)], z=4.2, sides=16)
        for y in (-15, -6.5, -0.5):
            block(p, "Hardware", [(y, 0.35, 2.6, 4.0), (y + 2, 0.35, 2.6, 4.0)])
    p.worn()
    return p
