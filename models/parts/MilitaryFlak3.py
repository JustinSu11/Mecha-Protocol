"""Cloud Counter. Two long barrels on a frame with recoil cylinders, and tall clips of rounds as on the classic naval guns."""

from kit.antiair import barrel, bearings, case, clip, pipe, receiver, ringsight, start, wear

GRADE = "Military"
MUZZLE = (0, 14.9, 0)
COLORS = ("#4e5b62", "#7a7050", "#b8793a", "#17191c", "#4b5056")
GLOW = "#ffd25a"


def build():
    p = start("MilitaryFlak3")
    with p.group("Housing"):
        receiver(p, 5, [(-12.6, 2.4, -2.8, 1.2), (-10.4, 3.0, -3.2, 1.8), (-2.4, 3.0, -3.0, 2.0), (0.8, 2.6, -2.2, 1.6)], 0.3)
    with p.group("Slim barrels"):
        for x in (-1.6, 1.6):
            barrel(p, x, 0, 0.0, 14.95, 0.76, 2.1, 3.0)
            pipe(p, "Secondary", 1.0, 5.4, [(0, 1.15), (0.06, 1.35), (0.94, 1.35), (1, 1.1)], x, 0, sides=8)
    with p.group("Recoil cylinders"):
        for x in (-1.6, 1.6):
            pipe(p, "Hardware", -0.6, 6.4, [(0, 0.6), (0.05, 0.8), (0.95, 0.8), (1, 0.6)], x, -2.0, sides=16)
            pipe(p, "Detail", 6.2, 9.0, [(0, 0.45), (1, 0.45)], x, -2.0, sides=12)
        case(p, "Hardware", [(8.6, 2.7, -2.8, 0.6), (9.6, 2.7, -2.8, 0.6)], corner=0.3)
    with p.group("Clips"):
        for x in (-1.5, 1.5):
            clip(p, x, -6.2, 2.2, 3, 5, 0.7, 7.6, 1.4)
    with p.group("Ring sight"):
        ringsight(p, 0.4, 4.0, 1.9, channel="Accent")
        p.turned("Hardware", (0, 0.4, 0.8), (0, 0.4, 2.4), [(0, 0.5), (1, 0.4)], 12)
    with p.group("Bearings"):
        bearings(p, -1.6)
    wear(p, 5)
    return p
