"""Antenna Row. Two slim barrels between two long rails, with a narrow spine and one curved magazine on top."""

from kit.antiair import barrel, bearings, boxes, bridge, fin, receiver, ringsight, start, wear

GRADE = "Street"
MUZZLE = (0, 14.9, 0)
COLORS = ("#d0a02c", "#5d4a72", "#a8372a", "#17191c", "#b6b9bd")


def build():
    p = start("StreetFlak3")
    with p.group("Housing"):
        receiver(p, 3, [(-14.0, 1.0, -1.2, 1.4), (-10.0, 2.3, -2.2, 2.4), (-2.0, 2.7, -2.4, 2.4), (0.8, 2.5, -1.8, 1.8)], 0.55)
    with p.group("Slim barrels"):
        for x in (-1.5, 1.5):
            barrel(p, x, 0, 0.0, 14.95, 0.7, 2.1, 1.8, tip="Accent")
    with p.group("Rails"):
        fin(p, "Secondary", 2.75, [(-1.0, -0.7), (11.0, -0.45), (12.0, 0.0), (11.0, 0.45), (-1.0, 0.7)], 0.6, 0.12)
        for y in (3.0, 6.6, 10.2):
            bridge(p, "Hardware", y, 0.8, 3.1, 0, 0.8, 0.25)
    with p.group("Magazine"):
        boxes(p, "Secondary", (0,), -8.6, 2.0, 3.4, 4.2, 2.4, 2.2, 1, 3)
    with p.group("Ring sight"):
        ringsight(p, 0.4, 4.3, 1.8, channel="Hardware")
        p.turned("Hardware", (0, 0.4, 1.2), (0, 0.4, 2.6), [(0, 0.5), (1, 0.35)], 12)
    with p.group("Bearings"):
        bearings(p, -1.8, 0, 2.5)
    wear(p, 3)
    return p
