"""Crown Splitter. Two fat barrels under a blood-red shield with a notch in the middle, like a broken crown."""

from kit.antiair import bearings, clip, pipe, receiver, shield, slots, start, wear

GRADE = "Warlord"
MUZZLE = (0, 14.9, 0)
COLORS = ("#4a1f2a", "#b7a68c", "#a5803f", "#17191c", "#4b5056")
GLOW = "#e0202e"


def build():
    p = start("WarlordFlak2")
    with p.group("Housing"):
        receiver(p, 7, [(-13.2, 2.0, -2.2, 1.8), (-10.6, 3.0, -3.0, 2.8), (-2.6, 3.2, -3.0, 3.0), (1.0, 3.0, -2.2, 2.2)], 0.45)
    with p.group("Fat barrels"):
        for x in (-1.8, 1.8):
            pipe(p, "Hardware", 0.0, 12.0, [(0, 1.4), (1, 1.4)], x, 0, sides=32)
            for y0, y1 in ((4.2, 6.8), (7.3, 9.9)):
                pipe(p, "Primary", y0, y1, [(0, 1.45), (0.1, 1.68), (0.9, 1.68), (1, 1.45)], x, 0, sides=8)
            pipe(p, "Glow", 6.7, 7.4, [(0, 1.5), (1, 1.5)], x, 0, sides=32)
            slots(p, x, 0, 11.0, 1.45, 7, 2)
    with p.group("Broken crown"):
        shield(p, "Primary", 2.4, [(0, -3.4), (2.6, -4.6), (4.6, -3.2), (5.4, 0.4), (5.8, 5.4), (4.2, 3.6), (3.0, 6.6), (1.6, 3.6), (0, 4.4)], 1.0, ((1.0, 3.4, 2.7, 3.0),), -6)
    with p.group("Rounds"):
        clip(p, -1.6, -7.2, 3.2, 2, 7, 0.75, 7.4, 1.5)
        clip(p, 1.6, -7.2, 3.2, 2, 7, 0.75, 7.4, 1.5)
    with p.group("Bearings"):
        bearings(p, -2.4)
    wear(p, 7)
    return p
