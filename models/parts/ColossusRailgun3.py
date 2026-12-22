"""Four square towers of capacitors around the hub, and one thick beam on each side of the gap."""

from kit.railgun import Railgun, block, rail, side

GRADE = "Colossus"
MUZZLE = (0, 23.4, 0)
COLORS = ("#6a5a3c", "#3a3630", "#d8b24a", "#17191c", "#4b5056")
GLOW = "#f0b93c"


def build():
    p = Railgun("ColossusRailgun3", 8)
    p.frame(-22, "hex")
    with p.group("Towers"):
        for y in (-20.4, -12.0):
            for x in (1, -1):
                for z0, z1, w in ((-4.9, -1.9, 1.9), (-1.6, 1.6, 2.1), (1.9, 4.9, 1.9)):
                    block(p, "Primary" if abs(z0) > 1.7 or z0 > 0 else "Secondary", [(y - 3.0, w - 0.3, z0 + 0.3, z1 - 0.3), (y - 2.6, w, z0, z1), (y + 2.6, w, z0, z1), (y + 3.0, w - 0.3, z0 + 0.3, z1 - 0.3)], 0.25, x * 2.6)
                block(p, "Glow", [(y - 2.5, 1.7, -4.4, 4.4), (y + 2.5, 1.7, -4.4, 4.4)], 0.2, x * 2.6)
    with p.group("Beams"):
        for s in (1, -1):
            for y0, y1 in ((-4.0, 5.2), (5.7, 13.4), (13.9, 20.4)):
                z = sorted((s * 1.7, s * 4.7))
                block(p, "Primary", [(y0, 2.8, *z), (y1, 2.8, *z)], 0.6)
            block(p, "Glow", [(-3.6, 2.2, *sorted((s * 2.0, s * 4.3))), (20.0, 2.2, *sorted((s * 2.0, s * 4.3)))], 0.6)
    with p.group("Conductors"):
        for s in (1, -1):
            rail(p, s, 21.4, "Glow")
    with p.group("Gold jaws"):
        for s in (1, -1):
            p.slab("Accent", side(1, -2.2, 0, 0), [(18.6, 1.2 * s), (23.8, 1.2 * s), (22.4, 3.6 * s), (18.6, 4.95 * s)][::s], 4.4, 0.35)
    p.worn()
    return p
