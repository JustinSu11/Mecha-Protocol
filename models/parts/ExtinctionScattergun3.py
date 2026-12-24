"""Harvest Hook: a slim pump gun under one long hooked blade that comes down to the muzzle, its plates floating off a pale green core.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.ExtinctionScattergun import V, barrel, bearing, breech, close_wires, collar, core, deck, dots, flank, nodes, saddle, stud, trim

GRADE = "Extinction"
MUZZLE = (0, 11.9, 0.4)
PAINTS = {
    "Primary": "#2e5a43",  # deep moss green armor
    "Secondary": "#d9cda8",  # bone
    "Accent": "#b0773a",  # bronze
    "Gold": "#dfa848",
    "Hardware": "#17181c",
    "Detail": "#c3ccd2",  # bright steel
    "Red": "#a8261c",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Red"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#63d64a"
PLAIN = 9000
Z0, TUBE = 0.4, -1.55

# The blade from its root to its point: (y, back, edge).
BLADE = [(-10.4, 4.1, 3.7), (-8.0, 4.4, 3.65), (-4.5, 4.72, 3.62), (-0.5, 4.84, 3.5), (3.5, 4.84, 2.9), (6.8, 4.84, 2.2),
         (9.0, 4.65, 1.85), (10.6, 4.1, 1.8), (11.5, 3.2, 1.72), (11.98, 1.7, 1.66)]


def at_blade(y):
    for (a, t0, b0), (b, t1, b1) in zip(BLADE, BLADE[1:]):
        if a <= y <= b:
            q = (y - a) / (b - a)
            return t0 + (t1 - t0) * q, b0 + (b1 - b0) * q
    return BLADE[-1][1:]


def blade(p, small):
    """The hook: a thick back of dark green iron, a broad cutting edge of pale light, a bronze fuller and bronze bands."""
    back, edge, glow = [], [], []
    for y, t, e in BLADE:
        m = e + (t - e) * 0.4
        w = 0.06 if y > 11.9 else 0.5
        back.append([(-w, y, m), (w, y, m), (w, y, t - min(0.14, (t - m) * 0.4)), (w * 0.6, y, t), (-w * 0.6, y, t), (-w, y, t - min(0.14, (t - m) * 0.4))])
        edge.append([(-w * 0.78, y, m + min(0.12, (t - m) * 0.4)), (-w * 0.1, y, e), (w * 0.1, y, e), (w * 0.78, y, m + min(0.12, (t - m) * 0.4))])
        g = m + (t - m) * 0.45
        h = min(0.17, (t - m) * 0.3)
        glow.append([(-w - 0.07, y, g - h), (w + 0.07, y, g - h), (w + 0.07, y, g + h), (-w - 0.07, y, g + h)])
    p.loft("Primary", FLAT, back)
    p.loft("Glow", FLAT, edge)
    p.loft("Accent", FLAT, glow[1:-1])
    # Bands around the blade, each with a barb on its back and a bolt on each side.
    for y in (-6.6, -2.8, 1.2, 5.2, 8.4):
        t, e = at_blade(y)
        t2, e2 = at_blade(y + 0.7)
        m, m2 = e + (t - e) * 0.4, e2 + (t2 - e2) * 0.4
        ring = lambda yy, mm, tt: [(-0.66, yy, mm), (0.66, yy, mm), (0.66, yy, tt), (0.4, yy, tt + 0.14), (-0.4, yy, tt + 0.14), (-0.66, yy, tt)]
        p.loft("Accent", FLAT, [ring(y, m, t), ring(y + 0.7, m2, t2)])
        for s in (1, -1):
            stud(p, (s * 0.64, y + 0.35, (t + m) / 2), (s, 0, 0), 0.26, "Gold", 0.34)
        small.turned("Detail", (0, y + 0.5, t), (0, y - 0.3, t + 0.24), [(0, 0.2), (1, 0.03)], 4)
    # Bone teeth that hang from the edge near the root.
    for y in (1.4, 2.4, 5.2, 6.4):
        t, e = at_blade(y)
        p.turned("Secondary", (0, y, e + 0.3), (0, y + 0.45, e - 0.65), [(0, 0.34), (0.3, 0.26), (1, 0.03)], 4)


def mounts(p, small):
    """What holds the blade: two sockets on the receiver and a braced post on the barrel."""
    for y in (-8.3, -3.6):
        t, e = at_blade(y)
        p.slab("Hardware", frame((-0.34, y - 0.7, 2.9), X, Y), box(0, 0, 0.68, 1.4, 0.15), e + 0.35 - 2.9, 0.1)
        for s in (1, -1):
            flank(p, "Accent", 0.3, s, [(y - 1.15, 2.95), (y + 1.15, 2.95), (y + 0.55, e + 0.5), (y - 0.55, e + 0.5)], 0.42, 0.14)
            stud(p, (s * 0.72, y, 3.35), (s, 0, 0), 0.28, "Detail")
    # The front post: from the barrel up to the blade.
    t, e = at_blade(4.0)
    p.turned("Accent", (0, 4.0, Z0 + 0.9), (0, 3.7, e + 0.35), [(0, 0.55), (0.15, 0.36), (0.85, 0.36), (1, 0.55)], 8)
    p.turned("Detail", (0, 3.87, 2.0), (0, 3.83, 2.4), [(0, 0.52), (1, 0.52)], 8)
    collar(p, "Accent", 0, Z0, 3.45, 4.55, 1.2)


def barrel_and_pump(p, small):
    barrel(p, 0, Z0, 0.6, 0.94)
    for y in (2.0, 5.9, 8.4):
        collar(p, "Accent", 0, Z0, y, y + 0.5, 1.14)
        collar(p, "Glow", 0, Z0, y + 0.7, y + 1.0, 1.02)
    collar(p, "Primary", 0, Z0, 9.85, 10.75, 1.18)
    p.turned("Hardware", (0, 0.6, TUBE), (0, 10.0, TUBE), [(0, 0.72), (1, 0.72)], 10)
    collar(p, "Accent", 0, TUBE, 9.8, 10.6, 0.88)
    collar(p, "Gold", 0, TUBE, 10.55, 10.95, 0.48, 8)
    collar(p, "Detail", 0, TUBE, 8.1, 8.5, 0.88)
    p.slab("Accent", face((0, 8.75, -0.55), X, Z, (0, -1, 0)), box(-0.5, -0.9, 0.5, 0.55, 0.14), 0.6, 0.1)
    for s in (1, -1):
        stud(p, (s * 0.5, 8.45, -0.6), (s, 0, 0), 0.22, "Detail")
        flank(p, "Detail", 0.82, s, [(0.9, TUBE - 0.3), (3.3, TUBE - 0.3), (3.3, TUBE + 0.15), (0.9, TUBE + 0.15)], 0.3, 0.06)
    # The pump: a grip of green plates with bone ribs between two bronze ends.
    p.slab("Primary", frame((0, 0, TUBE - 1.05), X, Y), box(-1.45, 3.1, 1.45, 7.2, 0.45), 1.65, 0.34)
    for y in (2.85, 7.0):
        p.slab("Accent", frame((0, 0, TUBE - 1.2), X, Y), box(-1.6, y, 1.6, y + 0.55, 0.3), 1.95, 0.14)
    for y in (3.75, 4.8, 5.85):
        p.slab("Secondary", frame((0, 0, TUBE - 1.28), X, Y), box(-1.55, y, 1.55, y + 0.55, 0.12), 0.45, 0.1)
        for s in (1, -1):
            flank(p, "Secondary", 1.38, s, [(y - 0.05, TUBE - 0.8), (y + 0.55, TUBE - 0.8), (y + 0.85, TUBE + 0.45), (y + 0.25, TUBE + 0.45)], 0.3, 0.08)


def receiver(p, small):
    core(p, -9.4, 1.0, -2.15, 2.75)
    for s in (1, -1):
        upper = [(-9.6, 1.1), (-6.4, 1.1), (-5.6, 1.7), (-3.0, 1.1), (1.15, 1.1), (1.15, 2.2), (0.2, 3.1), (-8.8, 3.1), (-9.6, 2.4)]
        rear = [(-9.6, -1.8), (-8.7, -2.5), (-4.2, -2.5), (-3.0, -1.4), (-3.0, 0.7), (-6.2, 0.7), (-6.9, 0.2), (-9.6, 0.7)]
        front = [(-2.6, -2.5), (0.5, -2.5), (1.15, -1.9), (1.15, 0.7), (-2.6, 0.7), (-2.6, -0.6), (-3.55, -1.55)]
        for shape, ch in ((upper, "Primary"), (rear, "Primary"), (front, "Secondary")):
            flank(p, ch, 1.72, s, shape, 0.5, 0.16)
            trim(p if ch == "Primary" else small, "Accent", 2.2, s, shape, 0.28, 0.14)
        # Three slanted slits of light, like cuts of the blade, and a loading gate.
        for i in range(3):
            y = -8.6 + i * 0.95
            flank(p, "Hardware", 2.15, s, [(y, 1.55), (y + 0.55, 1.55), (y + 1.25, 2.65), (y + 0.7, 2.65)], 0.16, 0.04)
            flank(p, "Glow", 2.27, s, [(y + 0.25, 1.75), (y + 0.45, 1.75), (y + 1.0, 2.45), (y + 0.8, 2.45)], 0.1, 0.03)
        flank(p, "Detail", 2.15, s, [(-3.6, 1.55), (-1.1, 1.55), (-0.6, 2.1), (-1.1, 2.6), (-3.6, 2.6), (-4.0, 2.1)], 0.2, 0.06)
        flank(p, "Hardware", 2.3, s, [(-3.1, 1.85), (-1.5, 1.85), (-1.3, 2.1), (-1.5, 2.3), (-3.1, 2.3)], 0.12, 0.03)
        for y, z in ((-9.0, 2.5), (-5.0, 2.6), (0.2, 1.9), (0.45, -1.95)):
            stud(p, (s * 2.22, y, z), (s, 0, 0), 0.24, "Gold")
        for y in (-9.0, -7.6, -6.2, -4.8, -2.0, -0.4):
            small.bolt(frame((s * 2.22, y, 1.33), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.14)
            small.bolt(frame((s * 2.22, y, -2.2), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.14)
    for y0, y1 in ((-9.3, -6.4), (-5.9, -2.9), (-2.4, 0.7)):
        deck(p, "Primary", 2.95, 1, -1.55, 1.55, y0, y1, 0.42, 0.55)
        deck(p, "Primary", -2.35, -1, -1.55, 1.55, y0, y1, 0.42, 0.55)
        deck(p, "Accent", -2.7, -1, -0.9, 0.9, y0 + 0.5, y1 - 0.5, 0.3, 0.25)
        for x in (-1.1, 1.1):
            stud(p, (x, (y0 + y1) / 2, 3.36), (0, 0, 1), 0.22, "Gold")
            stud(p, (x, (y0 + y1) / 2, -2.77), (0, 0, -1), 0.22, "Gold")

def build():
    b, p, small = nodes("ExtinctionScattergun3")
    b.colors = PAINTS
    barrel_and_pump(p, small)
    receiver(p, small)
    blade(p, small)
    mounts(p, small)
    saddle(p, 2.95, -7.8, 4, -0.55, strap="Accent")
    bearing(p, small, hub="Primary")
    breech(p, small, 0.35, ch="Primary", teeth="Secondary")
    close_wires(small, [[(s * 1.75, -9.6, -0.2), (s * 2.0, -10.0, 0.9), (s * 1.6, -9.5, 2.3)] for s in (1, -1)])
    dots(b, (0, -5, 3.45))
    return b
