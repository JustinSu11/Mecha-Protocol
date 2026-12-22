"""Both rails crack into slabs that jump up and down, with fire in the breaks."""

from kit.railgun import UP, Railgun, block, rail, scope, side
from kit.shell import shell

GRADE = "Cataclysm"
MUZZLE = (0, 23.4, 0)
COLORS = ("#4a2f2a", "#26282c", "#d0722c", "#17191c", "#4b5056")
GLOW = "#ff5a28"


def build():
    p = Railgun("CataclysmRailgun2", 9)
    p.frame(-20, "hex")
    with p.group("Cracked rails"):
        for s in (1, -1):
            for i, (y0, y1, jump, w) in enumerate(((-19.0, -12.4, 0.2, 2.3), (-11.8, -5.4, 0.9, 2.9), (-4.6, 2.2, 0.3, 3.3), (2.8, 8.2, 1.0, 2.9), (8.8, 14.0, 0.2, 2.6), (14.6, 19.0, 0.8, 2.2), (19.4, 23.4, 0.0, 1.6))):
                if s < 0 and i == 0:
                    continue
                k = jump if s > 0 else 1.0 - jump
                lean = 0.7 if i % 2 else -0.7
                low, high = 1.6, 3.7 + k
                p.slab("Primary" if (i + (s < 0)) % 3 else "Secondary", side(1, -w, 0, 0), [(y0, s * low), (y1, s * low), (y1 + lean, s * high), (y0 + lean, s * high)][::s], w * 2, 0.5)
    with p.group("Fire in the breaks"):
        for s in (1, -1):
            block(p, "Glow", [(-18.0 if s > 0 else -11.0, 1.4, *sorted((s * 1.8, s * 3.2))), (20.6, 1.2, *sorted((s * 1.8, s * 3.1)))], 0.4)
            rail(p, s, 21.6, "Glow")
    with p.group("Sight"):
        scope(p, -12.0, 9.0, 3.3, 3.6, 2.4, 0.95)
    with p.group("Orange wedges"):
        for x in (1, -1):
            shell(p, "Accent", [(x * 2.0, -9, 0), (x * 3.4, -15, 0.3), (x * 2.6, -23.2, 1.4)], [(0.6, 0.8), (0.8, 1.5), (0.15, 0.3)], UP, side=(1, 0, 0))
    p.worn()
    return p
