"""Two stacked barrels over a long blade like the bow of an ice breaker."""

from kit.kit import frame
from kit.scatter import case, ring
from kit.shotgun import bearings, bore, clamp, port, receiver, saddle, start, wear

GRADE = "Colossus"
MUZZLE = (0, 11.9, 1.6)
COLORS = ("#8fa3ad", "#2d4456", "#c8603a", "#17191c", "#4b5056")
GLOW = "#5fc8ff"


def build():
    p = start("ColossusScattergun3")
    top, low = 2.8, 0.3
    with p.group("Receiver"):
        receiver(p, 8, [(-11.8, 1.6, -0.6, 3.0), (-9.6, 2.3, -2.2, 4.2), (-3.4, 2.4, -2.4, 4.5), (-1.4, 2.2, -2.0, 4.2)], 0.25)
    wear(p, 8)
    with p.group("Barrels"):
        for z in (top, low):
            bore(p, "Hardware", -2.0, 11.6, 1.15, 0, z, 1.55)
            ring(p, "Accent", 10.8, 11.5, 1.68, 1.2, 0, z, less=0.1)
        clamp(p, 3.6, 1.7, low - 1.1, top + 1.35, "Primary", 1.4, 0.4)
    with p.group("Bow"):
        p.slab("Primary", frame((-0.45, 0, 0), (0, 1, 0), (0, 0, 1)), [(-2.0, -0.8), (9.0, -0.8), (11.3, -1.4), (9.6, -2.6), (4.0, -4.4), (0.0, -4.6), (-2.0, -3.0)], 0.9, 0.25)
        for s in (1, -1):
            p.slab("Secondary", frame((s * 0.75 - 0.2, 0, 0), (0, 1, 0), (0, 0, 1)), [(-1.8, -1.0), (5.6, -1.0), (3.0, -3.0), (-0.6, -3.4), (-1.8, -2.4)], 0.4, 0.12)
            p.slab("Glow", frame((s * 1.0 - 0.1, 0, 0), (0, 1, 0), (0, 0, 1)), [(-1.0, -1.5), (3.8, -1.5), (3.4, -1.8), (-1.0, -1.8)], 0.2, 0.02)
        case(p, "Primary", [(-1.8, 1.6, -1.4, 0.4), (8.0, 0.9, -1.1, 0.0)], corner=0.4)
    with p.group("Ejection port"):
        port(p, 2.3, -5.8, 2.9, 3.0, 1.1)
    with p.group("Bearings"):
        bearings(p, -2.8, 0.4, 2.1)
    with p.group("Shells"):
        saddle(p, 2.2, -10.0, 4, 0.1, 1.4, 8)
    return p
