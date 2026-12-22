"""Wall Hopper. An old iron siege pipe with thick hoops in a cradle of heavy beams, with a toothed arc to tilt it."""

from kit.siege import FLOOR, barrel, hoop, hub, leaning, plate, ring, sector, spot, start, turntable, wear

GRADE = "Siege"
STYLE = "Quick fuse"
COLORS = ("#6a5646", "#56636f", "#b8793a", "#17191c", "#4b5056")
GLOW = "#ffa436"


def build():
    p = start("SiegeMortar")
    with p.group("Turntable"):
        turntable(p, "Secondary", 7.6, 12)
    with p.group("Hooped pipe"), p.placed(leaning(STYLE)):
        barrel(p, "Secondary", 15.6, 2.9, 2.15, sides=32, steps=((-15.6, 3.9), (-9.6, 3.3), (-5.0, 2.9)))
        for y, r in ((-14.6, 4.4), (-12.2, 4.3), (-9.9, 4.1), (-7.6, 3.8), (-5.3, 3.6)):
            hoop(p, "Hardware", y - 0.55, y + 0.55, r, 2.7, sides=32, edge=0.3)
        hoop(p, "Accent", -2.4, 0.06, 3.8, 2.17, sides=32, edge=0.5)
        ring(p, "Hardware", -17.0, -15.4, [(0, 0.8), (0.3, 1.5), (0.6, 0.9), (0.7, 2.6), (1, 3.4)], sides=24)
    with p.group("Beams"):
        for s in (1, -1):
            plate(p, "Primary", s * 4.7, [(-7.2, FLOOR - 0.1), (6.8, FLOOR - 0.1), (6.8, -6.4), (3.4, -5.6), (1.6, -1.2), (-1.8, -1.2), (-3.2, -4.8), (-7.2, -5.4)], 1.6, 0.25)
            for y in (-5.8, 5.4):
                p.turned("Accent", (s * 6.2, y, -7.2), (s * 6.7, y, -7.2), [(0, 0.8), (0.6, 0.8), (1, 0.55)], 6)
        hub(p, STYLE, 11.6, 3.6, 7.9, 2.1)
    with p.group("Toothed arc"):
        at = spot(STYLE, 11.6)
        sector(p, 0, at.y, at.z, 5.2, 200, 330, 10, "Accent", 1.2, 1.5)
    wear(p, 6)
    return p
