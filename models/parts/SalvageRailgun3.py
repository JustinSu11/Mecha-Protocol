"""One finned drum of a capacitor with a heavy lid, behind two slim lattice rails."""

from kit.railgun import Railgun, block, round_piece

GRADE = "Salvage"
MUZZLE = (0, 23.4, 0)
COLORS = ("#3f5a7a", "#b9b19c", "#b84a30", "#17191c", "#4b5056")


def build():
    p = Railgun("SalvageRailgun3", 2, [(-4, 2.4), (4, 2.5), (22.6, 2.1)], [(1.5, 1.1), (1.7, 1.2), (1.4, 1.0)], [(-4, -2.4), (4, -2.5), (22.6, -2.1)], [(1.5, 1.1), (1.7, 1.2), (1.4, 1.0)])
    p.frame(-12, "hex")
    p.shells()
    p.rails()
    with p.group("Drum"):
        round_piece(p, "Primary", -20.4, -4.2, [(0, 3.4), (0.02, 3.9), (0.8, 3.9), (0.95, 3.0), (1, 2.6)], sides=8)
    with p.group("Cooling plates"):
        for i in range(6):
            y = -18.2 + i * 1.75
            round_piece(p, "Hardware", y, y + 0.7, [(0, 4.5), (0.2, 4.8), (0.8, 4.8), (1, 4.5)], sides=8)
    with p.group("Heavy lid"):
        round_piece(p, "Secondary", -23.8, -19.6, [(0, 2.9), (0.12, 3.8), (0.2, 4.95), (0.85, 4.95), (1, 4.5)], sides=8)
        round_piece(p, "Hardware", -23.9, -23.2, [(0, 1.5), (1, 1.5)], sides=8)
    with p.group("Tie rods"):
        for s in (1, -1):
            for x in (1, -1):
                round_piece(p, "Accent", -20.0, -6.0, [(0, 0.5), (0.95, 0.5), (0.96, 0.8), (1, 0.8)], x * 3.0, s * 3.0, 8)
    with p.group("Lattice"):
        for s in (1, -1):
            z = s * 4.3
            round_piece(p, "Accent", 3.4, 21.6, [(0, 0.45), (1, 0.45)], 0, z, 8)
            for i in range(6):
                y = 3.6 + i * 3.0
                p.turned("Accent", (0, y, z if i % 2 else s * 2.7), (0, y + 3.0, s * 2.7 if i % 2 else z), [(0, 0.38), (1, 0.38)], 8)
    with p.group("Muzzle feet"):
        for s in (1, -1):
            z = sorted((s * 1.2, s * 4.85))
            block(p, "Primary", [(20.4, 1.7, *z), (22.6, 1.5, *z)], 0.35)
    p.worn()
    return p
