"""Two stacked barrels in a tall narrow beak, with green light burning in the slit between them."""

from kit.kit import box, frame
from kit.shotgun import bearings, choke, receiver, saddle, start

GRADE = "Forbidden"
MUZZLE = (0, 11.9, 0.4)
COLORS = ("#23282a", "#5f8f4a", "#3c4a44", "#17191c", "#4b5056")
GLOW = "#a0f06e"


def build():
    p = start("ForbiddenScattergun2")
    top, low = 1.75, -0.95
    with p.group("Receiver"):
        receiver(p, 12, [(-11.8, 1.1, -2.0, 2.6), (-9.6, 1.7, -3.6, 4.0), (-3.6, 1.8, -3.8, 4.4), (-1.8, 1.7, -3.2, 3.9)], 0.35)
    with p.group("Barrels"):
        for z in (top, low):
            choke(p, "Hardware", -2.4, 11.95, 1.2, 0, z, "Hardware")
    with p.group("Slit"):
        p.slab("Glow", frame((-0.35, 0, 0), (0, 1, 0), (0, 0, 1)), box(-2.0, 0.1, 10.6, 0.7, 0.2), 0.7, 0.05)
    with p.group("Beak"):
        for s, m in ((1, top), (-1, low)):
            outline = [(-2.4, 0.9), (1.0, 2.7), (5.0, 2.5), (9.0, 1.5), (11.6, 0.5), (8.0, 0.9), (3.0, 1.1), (-1.0, 0.7)]
            p.slab("Primary", frame((-0.6 * s, 0, m), (0, 1, 0), (0, 0, s)), outline, 1.2, 0.25)
            for x in (1, -1):
                p.slab("Primary", frame((x * 1.3 - 0.2 * s, 0, m), (0, 1, 0), (0, 0, s)), [(-2.2, -0.6), (4.2, -0.4), (6.6, 0.5), (3.6, 1.5), (-1.6, 1.4)], 0.4, 0.12)
    with p.group("Bearings"):
        bearings(p, -3.4, 0.4, 1.6)
    with p.group("Shells"):
        saddle(p, 1.65, -10.2, 4, 0.0, 1.4, 12)
    return p
