"""Fireworks Stand. Two fat painted pipes strapped on a flat bed, with a crate full of rounds on the back."""

from kit.antiair import bearings, box, cartridge, collars, frame, pipe, receiver, slots, start, wear

GRADE = "Salvage"
MUZZLE = (0, 14.9, 0)
COLORS = ("#b03a2e", "#d8c9a0", "#c9943a", "#17191c", "#6d6a66")


def build():
    p = start("SalvageFlak")
    with p.group("Housing"):
        receiver(p, 2, [(-13.0, 2.8, -2.8, 0.2), (-11.8, 3.2, -3.1, 0.6), (-4.6, 3.2, -3.1, 0.8), (-4.0, 3.2, -3.1, 2.0), (1.0, 3.2, -2.6, 2.0)], 0.25)
    with p.group("Fat barrels"):
        for x, c in ((-1.8, "Secondary"), (1.8, "Primary")):
            pipe(p, c, 0.0, 12.4, [(0, 1.55), (1, 1.55)], x, 0, sides=32)
            collars(p, "Accent", x, 0, 2.6, 9.6, 3, 1.72, 0.8)
            slots(p, x, 0, 11.6, 1.45, 2, 2)
    with p.group("Crate"):
        for x in (-3.0, 3.0):
            p.slab("Secondary", frame((x - 0.25, 0, 0), (0, 1, 0), (0, 0, 1)), box(-12.4, 0.2, -5.0, 3.4, 0.2), 0.5, 0.08)
        for y in (-12.2, -5.4):
            p.slab("Secondary", frame((0, y, 0), (1, 0, 0), (0, 0, 1)), box(-3.1, 0.2, 3.1, 2.8, 0.1), -0.5, 0.05)
        for x in (-1.9, 0, 1.9):
            for y in (-10.7, -8.7, -6.7):
                cartridge(p, (x, y, 0.2), (x, y, 5.6), 0.8, 2)
    with p.group("Bearings"):
        bearings(p, -1.6)
    wear(p, 2)
    return p
