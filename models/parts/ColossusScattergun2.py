"""A round trumpet held up by eight thick ribs, with a flywheel on each side of the breech."""

from kit.scatter import around, flank, pipe, ring, start

GRADE = "Colossus"
MUZZLE = (0, 11.9, 0)
COLORS = ("#4a4034", "#7b6a4c", "#d0a03c", "#17191c", "#4b5056")
GLOW = "#f0b93c"


def build():
    p = start("ColossusScattergun2", 8, [(-11.9, 2.6, -3.0, 3.0), (-9.4, 3.6, -4.6, 4.6), (-1.6, 3.8, -4.8, 4.8), (0.8, 3.6, -3.8, 3.8)], 0.5, clips=False, hold="round")
    with p.group("Trumpet"):
        pipe(p, "Primary", 0.6, 11.9, [(0, 2.2), (0.4, 2.3), (0.65, 2.8), (0.85, 3.7), (0.95, 4.5), (0.97, 4.7), (1, 4.6), (1, 4.2), (0.85, 3.2), (0.65, 2.2), (0.5, 1.9), (0.5, 0.03)], z=0, sides=32)
    with p.group("Eight ribs"):
        for i in range(8):
            with p.placed(around(45 * i + 22.5)):
                p.slab("Accent" if i % 2 else "Secondary", flank(1, -0.42, 0, 0), [(1.4, 1.9), (7.4, 2.1), (10.9, 3.9), (10.4, 4.85), (6.0, 3.9), (1.4, 4.1)], 0.84, 0.14)
    with p.group("Light"):
        ring(p, "Glow", 3.4, 4.6, 2.9, 2.1, 0, 0, less=0.1)
    with p.group("Flywheels"):
        for s in (1, -1):
            p.turned("Hardware", (s * 3.2, -7.9, 0), (s * 5.2, -7.9, 0), [(0, 2.9), (0.4, 3.0), (0.9, 3.0), (1, 2.8), (1, 2.2), (0.75, 2.1), (0.75, 0.03)], 28)
            p.turned("Accent", (s * 4.6, -7.9, 0), (s * 5.5, -7.9, 0), [(0, 1.0), (0.8, 1.0), (1, 0.8)], 6)
    return p
