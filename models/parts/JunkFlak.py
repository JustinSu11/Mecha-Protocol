"""Bottle Rocket: two old barrels with big rusty springs on a patched box. The rounds stand in two clips on the roof."""

from kit.antiair import barrel, bearings, case, clip, receiver, spring, start, wear

GRADE = "Junk"
MUZZLE = (0, 14.9, 0)
COLORS = ("#a4532a", "#5f7d8c", "#c9a13b", "#1c1d1f", "#9a9a97")


def build():
    p = start("JunkFlak")
    with p.group("Housing"):
        receiver(p, 1, [(-13.6, 2.4, -2.0, 1.8), (-11.4, 3.2, -2.7, 2.5), (-1.6, 3.4, -2.7, 2.5), (0.6, 3.1, -2.3, 2.1)], 0.3)
    wear(p, 1)
    with p.group("Barrels"):
        for x in (-1.75, 1.75):
            barrel(p, x, 0, -0.5, 14.9, 0.92, 1.75, 2.8)
    with p.group("Springs"):
        for x in (-1.75, 1.75):
            spring(p, x, 0, 1.4, 8.0, 1.22, 7, 0.27)
    with p.group("Clips"):
        for x in (-1.6, 1.6):
            clip(p, x, -5.4, 2.9, 3, 1, 0.68, 7.4, 1.35)
    with p.group("Strap"):
        case(p, "Secondary", [(-10.2, 3.5, -3.0, 2.8), (-9.2, 3.5, -3.0, 2.8)], corner=0.3)
        case(p, "Hardware", [(9.0, 2.9, -0.55, 0.55), (10.0, 2.9, -0.55, 0.55)], corner=0.4)
    with p.group("Bearings"):
        bearings(p)
    return p
