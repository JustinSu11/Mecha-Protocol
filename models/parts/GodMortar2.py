"""Sun Bell. A golden bell with a white rim. Twelve shells stand around it like the rays of a sun."""

import math

from kit.siege import flare, hoop, leaning, ring, shell, spot, start

GRADE = "God"
STYLE = "Siege mortar"
COLORS = ("#efe6d6", "#b06a4a", "#c9a13a", "#22252c", "#8d8a80")
GLOW = "#fff050"


def build():
    p = start("GodMortar2")
    with p.group("Floating disc"):
        p.turned("Hardware", (0, 0, -10), (0, 0, -9.0), [(0, 6.0), (0.3, 6.5), (1, 6.5)], 48)
        p.turned("Glow", (0, 0, -9.05), (0, 0, -8.6), [(0, 6.7), (1, 6.7)], 48)
        p.turned("Primary", (0, 0, -8.7), (0, 0, -7.6), [(0, 7.4), (0.3, 7.9), (0.7, 7.9), (1, 7.4)], 48)
    with p.group("Bell"), p.placed(leaning(STYLE)):
        flare(p, "Accent", -9.6, 0.06, 3.3, 5.5, 2.2, 4.4, sides=48)
        ring(p, "Accent", -11.6, -9.4, [(0, 1.8), (0.4, 3.0), (1, 3.3)], sides=48)
        ring(p, "Glow", -8.4, -8.0, [(0, 2.35), (1, 2.35), (1, 0.03)], sides=36)
        hoop(p, "Primary", -1.7, 0.05, 6.1, 4.4, sides=48, edge=0.55)
        hoop(p, "Primary", -7.4, -5.6, 4.4, 3.4, sides=48, edge=0.4)
        hoop(p, "Glow", -2.4, -1.9, 5.3, 4.6, sides=48, edge=0.08)
    with p.group("Rays"), p.placed(leaning(STYLE)):
        for i in range(12):
            a = math.tau * (i + 0.5) / 12
            c, s = math.cos(a), math.sin(a)
            if s < 0.9:
                shell(p, (c * 3.9, -11.2, s * 3.9), (c * 6.6, -4.4, s * 6.6), 0.95, 11, 16)
        hoop(p, "Accent", -9.4, -8.8, 5.2, 4.7, sides=48, edge=0.1)
    with p.group("Stand"):
        for sx in (1, -1):
            p.horn("Primary", [(sx * 6.0, 0, -8.2), (sx * 7.0, -1.2, -4.6), spot(STYLE, 9.6, 0, sx * 4.6)], [1.6, 1.3, 0.9], 6, 0.75)
        p.horn("Primary", [(0, -6.6, -8.2), (0, -6.6, -5.4), spot(STYLE, 11.0, 1.4)], [1.6, 1.3, 0.9], 6, 0.75)
    return p
