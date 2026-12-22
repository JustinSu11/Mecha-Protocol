"""Curb Jumper. A pipe between two tall shock absorbers in bright colors. The kick pushes them down."""

from mathutils import Vector

from kit.siege import FLOOR, barrel, coil, flare, frame, hoop, leaning, shell, spot, start, turntable, wear

GRADE = "Street"
STYLE = "Quick fuse"
COLORS = ("#d0a02c", "#5d4a72", "#a8372a", "#17191c", "#b6b9bd")


def build():
    p = start("StreetMortar3")
    with p.group("Turntable"):
        turntable(p, "Secondary", 7.4, 8)
    with p.group("Pipe"), p.placed(leaning(STYLE)):
        barrel(p, "Primary", 14.4, 2.9, 2.15, sides=32, steps=((-14.4, 3.3), (-11.0, 2.9)), y1=-1.4)
        hoop(p, "Secondary", -10.4, -6.4, 3.3, 2.6, sides=32, edge=0.25)
        hoop(p, "Hardware", -5.2, -3.4, 3.7, 2.6, sides=8, edge=0.3)
        flare(p, "Accent", -1.6, 0.06, 2.9, 3.6, 2.12, 2.7, sides=32)
    with p.group("Shock absorbers"):
        for s in (1, -1):
            low = Vector((s * 5.6, -0.2, FLOOR + 0.6))
            high = spot(STYLE, 4.3, 0, s * 5.0)
            coil(p, low.lerp(high, 0.12), low.lerp(high, 0.78), 1.25, 0.32, 6, "Accent")
            p.turned("Hardware", low, high, [(0, 0.62), (1, 0.62)], 14)
            p.turned("Hardware", Vector((s * 3.0, high.y, high.z)), Vector((s * 6.4, high.y, high.z)), [(0, 1.1), (0.8, 1.1), (1, 0.8)], 16)
            p.turned("Hardware", low - Vector((1.3, 0, 0)), low + Vector((1.3, 0, 0)), [(0, 1.0), (0.2, 1.2), (0.8, 1.2), (1, 1.0)], 16)
    with p.group("Foot"):
        p.slab("Primary", frame((-3.2, 0, 0), (0, 1, 0), (0, 0, 1)), [(-6.6, FLOOR - 0.1), (2.0, FLOOR - 0.1), (0.6, -6.2), (-3.0, -4.6), (-5.6, -6.0)], 6.4, 0.3)
    with p.group("Shells"):
        for x in (-3.6, -1.2, 1.2, 3.6):
            shell(p, (x, 6.4, FLOOR - 0.1), (x, 6.4, FLOOR + 5.2), 1.05, 3)
    wear(p, 3)
    return p
