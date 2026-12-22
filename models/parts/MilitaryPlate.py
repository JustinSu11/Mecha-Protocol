"""Field Plate: the Military plate. The nose of a wartime jeep: nine slots in a pressed sheet, two round lamps and a rope."""

from kit.armor import at, backing, lamp, rod, tube
from kit.blend import scars
from kit.block import FRONT, on
from kit.kit import Part, box

GRADE = "Military"
GLOW = "#ffd98a"
#         olive drab, canvas, hemp rope, black rubber, scraped steel
COLORS = ("#5f6444", "#4a4b38", "#b79f72", "#1b1d1b", "#9a9c90")


def build():
    p = Part("MilitaryPlate", (20, 4, 20), seed=74)
    backing(p, 9.0, 2.0)
    with p.group("Pressed sheet with nine slots"):
        z = on(FRONT, -0.2)
        # The slots go right through to the black, so the sheet is made of what is left between them.
        p.slab("Primary", z, [(-9.8, 5.2), (9.8, 5.2), (9.8, 6.6), (8.2, 7.6), (-8.2, 7.6), (-9.8, 6.6)], 1.4, 0.35, both=True)
        p.slab("Primary", z, box(-9.8, -6.4, 9.8, -4.4, 0.5), 1.4, 0.35, both=True)
        for s in (1, -1):
            p.slab("Primary", z, box(*sorted((s * 5.4, s * 9.8))[:1], -4.7, max(s * 5.4, s * 9.8), 5.5, 0.3), 1.4, 0.35, both=True)
        for i in range(10):
            x = -5.4 + i * 1.2
            p.slab("Primary", on(FRONT, 0.0), box(x - 0.29, -4.7, x + 0.29, 5.5), 1.05, 0.16)
        for s in (1, -1):
            scars(p, on(FRONT, 1.2, 0, s * 7.6, -3.4), 1.4, 0.7, 5, "Detail")
    with p.group("Two lamps in deep rims"):
        for s in (1, -1):
            lamp(p, s * 7.5, 2.0, 1.1, 1.75, "Accent" if s < 0 else "Secondary", 0.85)
    with p.group("Two small lamps"):
        for s in (1, -1):
            lamp(p, s * 7.5, -1.6, 1.1, 0.7, "Secondary", 0.6)
    with p.group("Edge of the hood with two latches"):
        p.slab("Primary", on(FRONT, -0.4), [(-9.0, 7.9), (9.0, 7.9), (9.6, 8.6), (8.4, 9.8), (-8.4, 9.8), (-9.6, 8.6)], 2.2, 0.45, both=True)
        for s in (1, -1):
            p.slab("Secondary", on(FRONT, 1.1), box(s * 6.6 - 0.55, 6.2, s * 6.6 + 0.55, 8.9, 0.25), 0.85, 0.15)
    with p.group("Bumper with a light strip"):
        p.slab("Secondary", on(FRONT, -0.4), box(-9.9, -9.7, 9.9, -6.9, 0.5), 1.9, 0.35, both=True)
        p.slab("Glow", on(FRONT, 1.45), box(-4.8, -7.75, 4.8, -7.35, 0.1), 0.12, 0.04)
        for s in (1, -1):
            p.bolt(on(FRONT, 1.45), s * 9.0, -7.6, 0, 0.36)
    with p.group("Tow rope"):
        rope = [(-7.6, -7.7, 1.5), (-6.4, -8.5, 1.6), (-3.4, -9.2, 1.6), (0, -9.4, 1.6), (3.4, -9.2, 1.6), (6.4, -8.5, 1.6), (7.6, -7.7, 1.5)]
        tube(p, "Accent", rope, [0.36], 10)
        for s in (1, -1):
            for k in range(3):
                p.turned("Accent", at(s * (7.0 + k * 0.62), -8.6, 1.35), at(s * (7.0 + k * 0.62) + 0.5, -8.6, 1.35), [(0, 0.45), (0.1, 0.6), (0.9, 0.6), (1, 0.45)], 12)
    with p.group("Bridge weight disc"):
        p.turned("Accent", at(-2.2, -2.9, 0.9), at(-2.2, -2.9, 1.5), [(0, 2.0), (0.7, 2.0), (1, 1.85)], 28)
        rod(p, "Hardware", (-3.4, -2.9, 1.5), (-1.0, -2.9, 1.5), 0.14, 8, 1.0)
        for y, w in ((-2.1, 0.55), (-3.7, 0.55)):
            p.slab("Hardware", on(FRONT, 1.48), box(-2.2 - w, y - 0.3, -2.2 + w, y + 0.3, 0.1), 0.1, 0.02)
    return p
