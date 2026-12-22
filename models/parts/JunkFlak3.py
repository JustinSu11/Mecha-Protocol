"""Tin Woodpecker. A stubby gun with two huge truck springs over the whole barrel and a loop of rounds that hangs over its back."""

from kit.antiair import barrel, bearings, belt, case, receiver, spring, start, wear

GRADE = "Junk"
MUZZLE = (0, 14.9, 0)
COLORS = ("#7c7a45", "#a84a2a", "#b9b3a2", "#17191c", "#6d6a66")


def build():
    p = start("JunkFlak3")
    with p.group("Housing"):
        receiver(p, 1, [(-9.6, 2.8, -2.6, 2.4), (-8.0, 3.3, -3.0, 2.8), (-1.6, 3.3, -3.0, 2.8), (0.2, 3.0, -2.4, 2.2)], 0.3)
    with p.group("Barrels"):
        for x in (-1.75, 1.75):
            barrel(p, x, 0, -0.5, 14.9, 0.8, 1.9, 2.4)
    with p.group("Springs"):
        for x in (-1.75, 1.75):
            spring(p, x, 0, 0.8, 11.4, 1.2, 9, 0.3)
    with p.group("Loop of rounds"):
        belt(p, [(-3.6, 3.3), (-5.6, 4.6), (-7.8, 5.0), (-9.8, 4.4), (-11.4, 3.0), (-12.2, 1.1), (-12.2, -0.9), (-11.4, -2.5), (-9.8, -3.0)], 1, 0.8, 6.0)
    with p.group("Strap"):
        case(p, "Secondary", [(-6.4, 3.45, -3.2, 3.0), (-5.6, 3.45, -3.2, 3.0)], corner=0.3)
    with p.group("Bearings"):
        bearings(p, -2.0)
    wear(p, 1)
    return p
