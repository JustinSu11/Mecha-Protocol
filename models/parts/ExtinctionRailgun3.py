"""A burning boulder breaks apart behind the hub, and the rails trail out of it like a comet."""

from kit.railgun import UP, Railgun, block, round_piece
from kit.scatter import around
from kit.shell import shell

GRADE = "Extinction"
MUZZLE = (0, 23.4, 0)
COLORS = ("#4c4540", "#8a7f72", "#b8622c", "#17191c", "#4b5056")
GLOW = "#ff8a2a"


def build():
    p = Railgun("ExtinctionRailgun3", 10, [(-5, 3.2), (6, 2.9), (22.6, 1.8)], [(3.2, 1.6), (2.9, 1.7), (2.0, 1.4), (0.9, 0.8)], [(-5, -3.2), (6, -2.9), (22.6, -1.8)], [(3.2, 1.6), (2.9, 1.7), (2.0, 1.4), (0.9, 0.8)])
    p.frame(-14, "round")
    p.shells()
    p.rails()
    with p.group("Burning core"):
        round_piece(p, "Glow", -20.6, -5.6, [(0, 0.6), (0.12, 2.1), (0.35, 3.2), (0.65, 3.2), (0.88, 2.2), (1, 1.4)], sides=24)
    with p.group("Broken boulder"):
        for ring_at, r, n, w in ((-19.0, 2.6, 5, 1.6), (-15.6, 3.5, 6, 1.85), (-11.6, 3.55, 6, 1.9), (-8.0, 2.9, 5, 1.7)):
            for i in range(n):
                with p.placed(around(360 * i / n + ring_at * 13)):
                    block(p, "Primary" if (i + int(-ring_at)) % 3 else "Secondary", [(ring_at - 1.5, w * 0.8, r - 0.5, r + 0.9), (ring_at, w, r - 0.6, r + 1.4), (ring_at + 1.6, w * 0.85, r - 0.5, r + 1.0)], 0.5)
    with p.group("Loose rocks"):
        for x, y, z, r in ((1.2, -22.6, 1.4, 0.9), (-1.6, -23.0, -0.8, 0.7), (0.4, -21.4, -2.4, 0.8)):
            p.turned("Secondary", (x, y - r, z), (x + 0.3, y + r, z + 0.4), [(0, r * 0.4), (0.3, r), (0.7, r * 0.9), (1, r * 0.4)], 7)
    with p.group("Orange fins"):
        for x in (1, -1):
            shell(p, "Accent", [(x * 2.6, 0, 2.6), (x * 3.5, 6, 2.6), (x * 2.0, 15.6, 2.4)], [(0.4, 0.5), (0.5, 1.2), (0.12, 0.2)], UP, side=(1, 0, 0))
    return p
