"""Five cells spread out behind the hub like an open hand, held by two flat bars."""

from kit.railgun import Railgun, block, cell

GRADE = "Street"
MUZZLE = (0, 23.4, 0)
COLORS = ("#d0a22e", "#2c3440", "#e4e0d4", "#17191c", "#4b5056")


def build():
    p = Railgun("StreetRailgun2", 3, [(-7, 2.0), (4, 2.4), (22.6, 1.8)], [(3.8, 1.4), (4.2, 1.9), (2.6, 1.6), (0.9, 0.8)], [(-7, -2.0), (4, -2.4), (22.6, -1.8)], [(3.8, 1.4), (4.2, 1.9), (2.6, 1.6), (0.9, 0.8)])
    p.frame(-19, "plate")
    p.shells()
    p.rails()
    with p.group("Open hand of cells"):
        for i in range(-2, 3):
            long = 23.2 - abs(i) * 1.6
            cell(p, (i * 0.95, -5.0, 0), (i * 1.85, -long, 0), 1.3 - abs(i) * 0.05)
    with p.group("Flat bars"):
        for y, w in ((-19.4, 4.9), (-10.6, 4.0)):
            for s in (1, -1):
                block(p, "Secondary", [(y, w, *sorted((s * 1.05, s * 2.1))), (y + 2.2, w - 0.35, *sorted((s * 1.05, s * 2.1)))], 0.35)
    with p.group("Stripe"):
        block(p, "Accent", [(13.0, 2.0, 1.2, 3.55), (14.0, 1.9, 1.2, 3.45)], 0.5)
        block(p, "Accent", [(15.0, 1.85, 1.2, 3.35), (16.0, 1.75, 1.2, 3.25)], 0.5)
    p.worn()
    return p
