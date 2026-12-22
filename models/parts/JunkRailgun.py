"""Rebar Rifle: two rails that never matched. The lower one is a long beam, and scrap braces hold them together."""

from kit.railgun import Railgun, block, round_piece

GRADE = "Junk"
MUZZLE = (0, 23.4, 0)
COLORS = ("#8f897c", "#8a4a2a", "#b8912f", "#17191c", "#3c2a20")


def build():
    p = Railgun("JunkRailgun", 1, [(-21, 3.2), (-12, 3.0), (2, 2.6), (17.5, 2.3)], [(1.6, 1.4), (2.9, 1.9), (3.4, 2.4), (2.3, 1.9), (2.0, 1.7)], [(-22.5, -2.7), (-6, -2.5), (8, -2.4), (22.4, -2.0)], [(1.5, 1.6), (2.0, 1.9), (2.3, 2.1), (1.9, 2.0), (1.6, 1.7)])
    p.frame(-20)
    p.shells()
    p.rails()
    with p.group("Scrap braces"):
        for s in (1, -1):
            for i in range(4):
                y = -19 + i * 3.6
                up = 1 if i % 2 else -1
                p.turned("Secondary", (s * 1.75, y, -2.2 * up), (s * 1.75, y + 3.6, 2.2 * up), [(0, 0.42), (1, 0.42)], 8)
    with p.group("Clamps"):
        block(p, "Accent", [(12.0, 2.75, 1.2, 4.6), (13.6, 2.75, 1.2, 4.6)])
        block(p, "Accent", [(7.6, 2.6, -4.7, -1.2), (8.8, 2.6, -4.7, -1.2)])
        block(p, "Accent", [(18.6, 2.2, -4.2, -1.2), (20.4, 2.2, -4.2, -1.2)])
    with p.group("Cable"):
        p.hose([(1.2, -20.5, 4.2), (2.9, -13, 4.4), (3.6, -6, 3.0), (2.5, 3, 3.9)], 0.4)
    p.worn()
    return p
