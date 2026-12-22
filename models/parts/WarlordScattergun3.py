"""The whole back is one big drum, and a short barrel with slits sticks out of the middle."""

from kit.scatter import around, barrel, case, drum, ring, start

GRADE = "Warlord"
MUZZLE = (0, 11.8, 0)
COLORS = ("#2b2f45", "#8f8a7a", "#c98f2e", "#17191c", "#4b5056")
GLOW = "#5a5cff"


def build():
    p = start("WarlordScattergun3", 7, [(-1.8, 3.4, -3.4, 3.4), (-0.8, 3.9, -3.9, 3.9), (1.4, 3.8, -3.8, 3.8), (3.0, 3.0, -3.0, 3.0)], 0.6, clips=False, hold="round")
    with p.group("Drum"):
        drum(p, "Primary", (0, -11.3, 0), (0, -1.0, 0), 4.9, "Accent", 3, 36)
        for i in range(3):
            y = -11.3 + 10.3 * (0.08 + 0.84 * (i + 1) / 4)
            ring(p, "Glow", y - 0.22, y + 0.22, 4.6, 4.0, 0, 0, 36, 0.05)
    with p.group("Barrel"):
        barrel(p, 11.8, 2.1, z=0)
    with p.group("Slit jacket"):
        for i in range(6):
            with p.placed(around(60 * i + 30)):
                case(p, "Primary" if i % 2 else "Secondary", [(3.0, 1.45, 2.0, 3.1), (9.0, 1.3, 2.0, 2.8)], corner=0.35)
        ring(p, "Glow", 3.2, 8.8, 2.3, 2.0, 0, 0, less=0.05)
    with p.group("Muzzle"):
        ring(p, "Accent", 9.2, 11.2, 3.1, 2.0, 0, 0, 12, 0.35)
    with p.group("Carry frame"):
        for s in (1, -1):
            p.turned("Hardware", (s * 3.6, -9.6, -3.2), (s * 3.6, 0.6, -3.2), [(0, 0.5), (0.05, 0.65), (0.95, 0.65), (1, 0.5)], 12)
    return p
