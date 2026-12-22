"""A slim pump gun with an open frame: two thin rails reach from the back to the tip, and air shows between them."""

from kit.kit import frame
from kit.scatter import case
from kit.shotgun import bar, bearings, choke, clamp, receiver, saddle, start, tubemag, wear

GRADE = "Street"
MUZZLE = (0, 11.9, 1.2)
COLORS = ("#2f6f78", "#c8552a", "#d1a53a", "#17191c", "#4b5056")


def build():
    p = start("StreetScattergun2")
    z, tube = 1.2, -1.2
    with p.group("Receiver"):
        receiver(p, 3, [(-10.8, 1.5, -2.2, 1.8), (-9.4, 1.8, -2.6, 2.4), (-4.0, 1.8, -2.6, 2.6), (-2.6, 1.6, -2.3, 2.3)], 0.2)
    wear(p, 3)
    with p.group("Barrel"):
        choke(p, "Hardware", -3.0, 11.95, 1.25, 0, z, "Primary")
    with p.group("Tube magazine"):
        tubemag(p, 8.0, tube, r=0.85, cap="Accent")
    with p.group("Open frame"):
        p.slab("Primary", frame((-0.3, 0, 0), (0, 1, 0), (0, 0, 1)), [(-11.8, 1.0), (-11.0, 1.0), (-9.6, 3.6), (7.4, 3.6), (7.4, 0.8), (8.3, 0.8), (8.3, 4.4), (-10.2, 4.4)], 0.6, 0.12)
        for y in (-7.0, -3.0, 1.0, 5.0):
            p.turned("Accent", (0, y, 2.2), (0, y, 3.8), [(0, 0.3), (1, 0.3)], 10)
        clamp(p, 6.0, 1.2, tube - 1.0, z + 1.3, corner=0.5)
    with p.group("Pump"):
        case(p, "Primary", [(-0.6, 1.4, tube - 1.3, tube + 0.9), (0.6, 1.75, tube - 1.65, tube + 0.9), (4.0, 1.75, tube - 1.65, tube + 0.9), (5.2, 1.3, tube - 1.2, tube + 0.8)], corner=0.4)
        for y in (0.9, 2.1, 3.3):
            bar(p, "Accent", 1.72, y, y + 0.6, tube - 0.4, 1.3, 0.25)
    with p.group("Bearings"):
        bearings(p, -3.4, 0.0, 1.6)
    with p.group("Shells"):
        saddle(p, 1.65, -9.9, 4, -0.4, 1.45, 3)
    return p
