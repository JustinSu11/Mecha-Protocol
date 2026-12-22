"""One short howitzer behind a sloped gun shield, with a sliding breech block at the back."""

from kit.kit import box, frame
from kit.scatter import FLAT, case, pipe, ring, start

GRADE = "Siege"
MUZZLE = (0, 11.9, 0.2)
COLORS = ("#4d5a66", "#a7793a", "#7c2f28", "#17191c", "#4b5056")
GLOW = "#ffb45a"


def build():
    p = start("SiegeScattergun3", 6, [(-10.4, 3.0, -3.0, 3.0), (-8.6, 4.0, -4.0, 4.0), (-0.8, 4.2, -4.2, 4.2), (1.0, 3.6, -3.6, 3.6)], 0.6, clips=False, hold="round")
    z = 0.2
    with p.group("Barrel"):
        pipe(p, "Hardware", 0.8, 11.9, [(0, 3.1), (0.75, 2.9), (0.77, 3.5), (0.98, 3.5), (1, 3.3), (1, 2.3), (0.72, 2.2), (0.72, 0.03)], z=z, sides=32)
        ring(p, "Accent", 7.2, 8.4, 3.45, 2.7, 0, z, 32)
    with p.group("Gun shield"):
        for s in (1, -1):
            p.loft("Primary", FLAT, [[(s * x, y + d, up) for x, y, up in ((2.9, 6.2, -4.9), (5.9, 3.6, -3.4), (5.9, 3.6, 3.6), (2.9, 6.2, 4.9))[::s]] for d in (0, 0.9)])
        for s in (1, -1):
            p.loft("Primary", FLAT, [[(x, y + d, s * up) for x, y, up in ((-3.1, 6.2, 4.95), (3.1, 6.2, 4.95), (3.1, 5.6, 3.0), (-3.1, 5.6, 3.0))[::s]] for d in (0, 0.9)])
    with p.group("Shield bolts"):
        for s in (1, -1):
            for up in (-2.4, 0, 2.4):
                p.turned("Secondary", (s * 4.4, 5.2, up), (s * 4.6, 6.2, up), [(0, 0.5), (0.8, 0.5), (1, 0.35)], 8)
    with p.group("Shield struts"):
        for s in (1, -1):
            for up in (-2.6, 2.6):
                p.piston((s * 3.4, -3.0, up), (s * 4.6, 4.6, up), 0.6)
    with p.group("Breech block"):
        case(p, "Secondary", [(-11.9, 2.6, -4.7, 4.7), (-9.9, 2.8, -4.9, 4.9)], corner=0.3)
        case(p, "Hardware", [(-12.0, 1.3, -1.6, 1.6), (-11.0, 1.6, -1.9, 1.9)], corner=0.4)
    with p.group("Light"):
        p.slab("Glow", frame((0, -7.4, 3.95), (1, 0, 0), (0, 1, 0)), box(-1.6, -0.2, 1.6, 0.2), 0.3, 0.04)
    return p
