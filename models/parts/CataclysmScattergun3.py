"""Fallout Saucer: a shotgun with two flat saucers full of shells on its sides, behind a square barrel shroud with three windows.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.CataclysmScattergun import V, band, bearing, block, flank, hose, rod, shards, shell

GRADE = "Cataclysm"
MUZZLE = (0, 11.9, 1.2)
PAINTS = {
    "Primary": "#657a24",
    "Secondary": "#e2d8ae",
    "Red": "#cf3a1c",
    "Accent": "#f0c31c",
    "Gold": "#e0a81c",
    "Hardware": "#1a1d19",
    "Detail": "#aeb4aa",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Red"))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#74f01e"
PLAIN = 9000

AXIS = 1.2
DISC = -7.0  # where the saucers sit along the gun
WINDOWS = (1.3, 3.8, 6.3, 8.8)


def barrels(p, mouth, small):
    for z in (AXIS + 1.1, AXIS - 1.1):
        mouth.turned("Hardware", (0, 0.4, z), (0, 11.92, z), [(0, 0.95), (1, 0.95), (1, 0.68), (0.86, 0.66), (0.86, 0.05)], 10)
        band(mouth, "Accent", 10.55, 11.78, 0.85, 1.32, 0, z, 8, 0.2)
        band(mouth, "Gold", 9.75, 10.2, 0.85, 1.14, 0, z, 10)
        band(mouth, "Glow", 10.22, 10.56, 0.85, 1.08, 0, z, 8, 0.03)
    # A bridge holds the two muzzles.
    block(mouth, "Primary", -0.6, 0.6, 9.45, 10.05, AXIS - 0.45, AXIS + 0.45, 0.12)
    # The core of light between the barrels, seen through the windows, with collars over it.
    mouth.turned("Glow", (0, 0.8, AXIS), (0, 9.4, AXIS), [(0, 0.5), (1, 0.5)], 8)
    for y in (2.3, 4.8, 7.3):
        band(mouth, "Hardware", y, y + 0.5, 0.2, 0.72, 0, AXIS, 8)
    for x in (-1, 1):
        for y in (9.75,):
            small.bolt(frame((x * 0.62, y, AXIS), (0, x, 0), (0, 0, 1)), 0, 0, 0, 0.16)


def shroud(p, q, small):
    """A square shroud that is open: four rails on the corners and four frames, which leave three windows on every face."""
    w, h = 2.25, 2.55
    for x in (-1, 1):
        for u in (-1, 1):
            block(q, "Primary", *sorted((x * (w - 0.75), x * w)), WINDOWS[0], WINDOWS[3], *sorted((AXIS + u * (h - 0.7), AXIS + u * h)), 0.15)
    for k, y in enumerate(WINDOWS):
        y0, y1 = y - 0.42, y + 0.42
        for u in (-1, 1):
            block(q, "Primary", -w + 0.6, w - 0.6, y0, y1, *sorted((AXIS + u * (h - 0.6), AXIS + u * (h + 0.04))), 0.14)
            block(q, "Accent", -0.55, 0.55, y0 + 0.14, y1 - 0.14, *sorted((AXIS + u * h, AXIS + u * (h + 0.24))), 0.08)
            small.bolt(frame((0, y, AXIS + u * (h + 0.24)), X, (0, u, 0)), 0, 0, 0, 0.19)
        for s in (-1, 1):
            block(q, "Primary", *sorted((s * (w - 0.55), s * (w + 0.04))), y0, y1, AXIS - h + 0.55, AXIS + h - 0.55, 0.14)
            block(q, "Accent", *sorted((s * w, s * (w + 0.24))), y0 + 0.14, y1 - 0.14, AXIS - 0.6, AXIS + 0.6, 0.08)
            for u in (-1, 1):
                small.bolt(frame((s * (w + 0.02), y, AXIS + u * 1.6), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.2)
    for a, b in zip(WINDOWS, WINDOWS[1:]):
        for x in (-1, 1):
            for u in (-1, 1):
                p.slab("Secondary", frame((x * (w - 0.38), (a + b) / 2, AXIS + u * h - (0.04 if u > 0 else 0.2)), X, Y), box(-0.22, -0.6, 0.22, 0.6, 0.1), 0.24, 0.06)


def saucer(p, q, small, s):
    """A flat saucer full of shells: a dish at the back, a rim, ten shells that lie like spokes, and an open cover over them."""
    c = lambda x, a=0.0, r=0.0: V(s * x, DISC + math.cos(a) * r, math.sin(a) * r)
    q.turned("Primary", c(1.85), c(2.9), [(0, 3.3), (0.6, 4.3), (1, 4.3)], 16)
    q.turned("Hardware", c(2.85), c(3.02), [(0, 3.7), (1, 3.7)], 16)
    q.turned("Primary", c(2.85), c(4.2), [(0, 3.72), (0, 4.45), (0.7, 4.45), (1, 4.15), (1, 3.72), (0, 3.72)], 16)
    q.turned("Accent", c(3.3), c(3.75), [(0, 4.3), (0, 4.62), (1, 4.62), (1, 4.3), (0, 4.3)], 16)
    for i in range(10):
        a = TAU * i / 10 + math.pi / 2
        shell(q, c(3.55, a, 3.75), c(3.55, a, 1.45), 0.55, 7, "Red")
    q.turned("Glow", c(3.0), c(4.0), [(0, 1.4), (1, 1.4)], 12)
    q.turned("Hardware", c(3.9), c(4.6), [(0, 1.25), (0.6, 1.2), (1, 0.9)], 12)
    q.turned("Accent", c(4.55), c(4.85), [(0, 0.6), (0.6, 0.55), (1, 0.35)], 6)
    for i in range(3):
        a = TAU * i / 3 + math.pi / 2 + TAU / 20
        e = V(0, math.cos(a), math.sin(a))
        t = V(0, -math.sin(a), math.cos(a))
        q.slab("Primary", face(c(4.05) + e * 2.65, t, e, (s, 0, 0)), [(-0.3, -1.55), (0.3, -1.55), (0.5, 1.6), (-0.5, 1.6)], 0.4, 0.1)
        q.slab("Secondary", face(c(4.43) + e * 2.9, t, e, (s, 0, 0)), box(-0.22, -0.7, 0.22, 0.7, 0.1), 0.2, 0.06)
        for r in (1.7, 3.95):
            small.bolt(face(c(4.43) + e * r, t, e, (s, 0, 0)), 0, 0, 0, 0.2)
    for i in range(10):
        a = TAU * i / 10 + math.pi / 2 + TAU / 20
        e = V(0, math.cos(a), math.sin(a))
        t = V(0, -math.sin(a), math.cos(a))
        small.bolt(face(c(4.2) + e * 4.08, t, e, (s, 0, 0)), 0, 0, 0, 0.17)
    for i in range(6):
        a = TAU * i / 6
        small.bolt(frame(c(4.62, a, 0.85), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.13)


def receiver(p, body, plates, small):
    """The flat-sided breech between the saucers: black core, broken olive armor with light in the cracks."""
    core = [(-10.4, -2.8), (-9.4, -3.7), (-0.4, -3.7), (1.0, -2.4), (1.0, 3.7), (0.0, 4.35), (-9.4, 4.35), (-10.4, 3.3)]
    for s in (1, -1):
        flank(body, "Hardware", 0, s, core, 1.7, 0.2)
        # What shows ahead of the saucers: a plate around the bearing with a crack of light.
        flank(plates, "Glow", 1.65, s, [(-2.4, -2.0), (0.6, -2.0), (0.6, 2.6), (-2.4, 2.6)], 0.2, 0.03)
        upper = [(-2.55, 1.3), (-1.6, 0.6), (-0.8, 1.55), (0.0, 0.8), (0.9, 1.4), (0.9, 3.6), (-0.05, 4.2), (-2.55, 4.2)]
        lower = [(-2.55, -3.5), (-0.45, -3.5), (0.9, -2.3), (0.9, 0.5), (0.0, -0.1), (-0.8, 0.65), (-1.6, -0.3), (-2.55, 0.4)]
        flank(plates, "Primary", 1.7, s, upper, 0.6, 0.18)
        flank(plates, "Primary", 1.7, s, lower, 0.6, 0.18)
        flank(p, "Secondary", 2.22, s, [(-2.1, 2.75), (0.2, 2.75), (-0.2, 3.7), (-2.1, 3.7)], 0.24, 0.07)
        flank(p, "Accent", 2.22, s, [(-2.3, -3.2), (-0.5, -3.2), (0.3, -2.5), (-2.3, -2.5)], 0.24, 0.07)
        for y, z in ((-2.1, 2.2), (0.35, 3.2), (-2.1, -1.8), (0.35, -1.6)):
            small.bolt(frame((s * 2.32, y, z), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.19)
    # The roof and the floor: armor blocks with vents, a gap of light between them.
    for u in (1, -1):
        z = 4.3 if u > 0 else -3.65
        for i, (y0, y1) in enumerate(((-10.2, -7.7), (-7.1, -4.6), (-4.0, -1.5), (-0.9, 0.3))):
            block(plates, "Primary", -1.75, 1.75, y0, y1, *sorted((z, z + u * 0.55)), 0.2)
            top = z + u * 0.55
            where = frame((0, (y0 + y1) / 2, top), X, (0, u, 0))
            if i == 1:
                p.vent(where, 2.2, 1.6, 4, "Hardware")
            elif i < 3:
                p.slab("Accent" if i == 2 else "Secondary", where, box(-0.7, -0.8, 0.7, 0.8, 0.2), 0.2, 0.06)
                p.slab("Hardware", where @ Matrix.Translation((0, 0, 0.18)), box(-0.45, -0.15, 0.45, 0.15, 0.05), 0.17, 0.04)
            else:
                p.slab("Detail", where, box(-1.1, -0.3, 1.1, 0.3, 0.12), 0.25, 0.07)
            for x in (-1.4, 1.4):
                for y in (y0 + 0.35, y1 - 0.35):
                    small.bolt(frame((x, y, top), X, (0, u, 0)), 0, 0, 0, 0.17)
        for y in (-7.4, -4.3, -1.2):
            block(p, "Glow", -1.35, 1.35, y - 0.2, y + 0.2, *sorted((z, z + u * 0.3)), 0.05)


def rear(p, mech, small):
    """The back: the winder that turns both saucers, with a ring of light and two hoses."""
    block(mech, "Primary", -1.9, 1.9, -11.2, -10.3, -2.6, 3.2, 0.3)
    mech.turned("Hardware", (0, -11.7, 0.3), (0, -11.1, 0.3), [(0, 1.5), (1, 1.6)], 12)
    mech.turned("Glow", (0, -11.85, 0.3), (0, -11.65, 0.3), [(0, 1.0), (1, 1.15)], 12)
    mech.turned("Accent", (0, -12.0, 0.3), (0, -11.8, 0.3), [(0, 0.55), (1, 0.75)], 8)
    for i in range(6):
        e, t = across(TAU * i / 6 + 0.5)
        small.bolt(face(e * 1.3 + V(0, -11.7, 0.3), X, Z, (0, -1, 0)), 0, 0, 0, 0.17)
    for x in (-1, 1):
        for z in (-2.0, 2.6):
            small.bolt(face(V(x * 1.45, -11.2, z), X, Z, (0, -1, 0)), 0, 0, 0, 0.22)
        hose(p, "Hardware", [V(x * 1.0, -10.9, 3.0), V(x * 1.4, -11.8, 3.6), V(x * 1.2, -10.8, 4.75), V(x * 0.9, -9.6, 4.7)], 0.25, "Accent")
        hose(p, "Detail", [V(x * 1.0, -10.9, -2.4), V(x * 1.4, -11.8, -2.9), V(x * 1.2, -10.8, -4.25), V(x * 0.9, -9.6, -4.05)], 0.25, "Accent")


def under(p, mech, small):
    """A drive rod under the shroud, held by two lugs."""
    mech.turned("Hardware", (0, 0.6, -2.3), (0, 8.4, -2.3), [(0, 0.45), (1, 0.45)], 8)
    for y0, y1 in ((1.0, 1.7), (3.45, 4.15), (5.95, 6.65), (8.4, 9.1)):
        band(mech, "Accent", y0, y1, 0.05, 0.7, 0, -2.3, 8)
    for y in (1.35, 8.75):
        block(mech, "Hardware", -0.45, 0.45, y - 0.25, y + 0.25, -2.0, -1.2, 0.08)


def storm(q):
    spots = [
        (2.8, 2, 5.4, 0.95), (2.8, 178, 5.4, 0.95), (7.4, -34, 5.3, 1.05), (7.4, 214, 5.3, 1.05), (5.0, 36, 4.4, 0.8),
        (5.0, 144, 4.4, 0.8), (10.0, 8, 4.6, 0.7), (10.0, 172, 4.6, 0.7), (5.0, -90, 4.7, 0.9),
    ]
    shards(q, spots, AXIS, 11, ("Accent", "Secondary"))


def build():
    b = Remake("CataclysmScattergun3", (12, 24, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    small = b.node("small", soft=0, ornament=True)
    barrels(p, b.node("keepmouth", soft=0), small)
    shroud(p, b.node("keepshroud", soft=0), small)
    for s in (1, -1):
        saucer(p, b.node(f"keepsaucer{s + 1}", soft=0), small, s)
    receiver(p, b.node("keepbody", soft=0), b.node("keepplates", soft=0), small)
    hubs = b.node("keephubs", soft=0)
    for s in (1, -1):
        bearing(hubs, small, s, 2.0, rim="Secondary")
    rear(p, b.node("keeprear", soft=0), small)
    under(p, b.node("keeprod", soft=0), small)
    storm(b.node("keepstorm", soft=0))
    return b
