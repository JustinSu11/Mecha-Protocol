"""Two horns that spread left and right, from one fat round tank."""

from kit.scatter import band, case, pipe, start

GRADE = "Salvage"
MUZZLE = (0, 11.4, 0.3)
COLORS = ("#4c6a72", "#b0562c", "#c9b98c", "#17191c", "#4b5056")


def build():
    p = start("SalvageScattergun2", 2, [(-11.6, 3.2, -3.2, 3.2), (-10.0, 4.5, -4.5, 4.5), (-2.0, 4.5, -4.5, 4.5), (0.4, 3.8, -3.6, 3.6)], 0.62, clips=False, hold="fork")
    with p.group("Two horns"):
        for s in (1, -1):
            pipe(p, "Secondary", 0.6, 11.4, [(0, 1.5), (0.35, 1.6), (0.6, 1.95), (0.8, 2.5), (0.94, 3.0), (0.97, 3.1), (1, 3.0), (1, 2.7), (0.8, 2.0), (0.6, 1.45), (0.45, 1.3), (0.45, 0.03)], s * 1.7, 0.3, s * 2.85, 28)
    with p.group("Yoke"):
        case(p, "Hardware", [(3.4, 3.6, -1.5, 2.1), (4.8, 3.8, -1.6, 2.2)], corner=0.6)
    with p.group("Bands"):
        for y in (-9.4, -6.2):
            band(p, y, y + 1.1, 4.75, -4.75, 4.75, corner=0.62)
    with p.group("Shell chute"):
        case(p, "Hardware", [(-0.4, 1.4, 3.0, 4.2), (4.6, 1.2, 2.0, 3.4)], corner=0.2)
        for y, up in ((0.6, 4.1), (2.2, 3.8), (3.8, 3.5)):
            p.turned("Accent", (-1.7, y, up), (1.7, y, up), [(0, 0.65), (0.2, 0.8), (1, 0.7)], 14)
    with p.group("Hose"):
        p.hose([(3.0, -9.0, -3.6), (3.6, -5.5, -4.6), (2.4, 0.0, -3.9), (1.9, 3.8, -1.4)], 0.42, "Hardware")
    return p
