"""Tusk Drums: two round shell drums stand on both sides like tusked shields, and curved tusks guard two stacked barrels.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.WarlordRailgun import bar, block, bolt, drum, hose, plate, ribs, rod, vent
from parts.WarlordScattergun import barrel, bearing, ring_y, seeds, shell

GRADE = "Warlord"
MUZZLE = (0, 11.9, 1.1)
PAINTS = {
    "Primary": "#a2481f",
    "Red": "#c8261a",
    "Secondary": "#e4d5b2",
    "Accent": "#b8953f",
    "Gold": "#b8953f",
    "Hardware": "#18191e",
    "Detail": "#7d838f",
    "Glow": "#ff782d",
}
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff782d"
PLAIN = 10500
V = Vector
TOP, LOW, R = 2.3, -0.1, 1.05
DY = -7.0  # where the two drums sit along the gun


def disc(k, ch, s, x0, x1, r, y=DY, z=0.0, sides=16, c=0.15):
    """A drum on the flank s, from x0 out to x1."""
    drum(k, ch, (s * x0, y, z), (s * x1, y, z), r, sides, c)


def hoop_x(k, ch, s, x0, x1, r, hole, sides=16, c=0.14):
    """An open ring around the drum's axle."""
    t = min(c / (x1 - x0), 0.3)
    spun(k, ch, (s * x0, DY, 0), (s * x1, DY, 0), [(0, hole), (0, r - c), (t, r), (1 - t, r), (1, r - c), (1, hole), (0, hole)], sides)


def around(s, x, a, r, y=DY, z=0.0):
    """A point on the drum's face: angle a from the muzzle's way, upward."""
    return V((s * x, y + math.cos(a) * r, z + math.sin(a) * r))


def tusk(k, o, pts, r0, sides=7, bands=(0.16, 0.42)):
    """A curved ivory tusk with brass bands, from its root to its point."""
    path = pipe(k, "Secondary", pts, lambda t: max(0.05, r0 * (1 - t**1.7)), sides - 1, 2)
    n = len(path) - 1
    for i, t in enumerate(bands):
        j = int(n * t)
        d = (path[j + 1] - path[j - 1]).normalized()
        r = r0 * (1 - t**1.7)
        spun(k, "Accent", path[j] - d * 0.25, path[j] + d * 0.25, [(0, r * 1.2), (1, r * 1.16)], 8)
        for e in (-0.32, 0.32):
            spun(o, "Hardware", path[j] + d * (e - 0.07), path[j] + d * (e + 0.07), [(0, r * 1.14), (1, r * 1.14)], 14)
    for t in (0.55, 0.62, 0.69):
        j = int(n * t)
        d = (path[j + 1] - path[j - 1]).normalized()
        spun(o, "Secondary", path[j] - d * 0.08, path[j] + d * 0.08, [(0, r0 * (1 - t**1.7) * 1.09), (1, r0 * (1 - t**1.7) * 1.09)], 14)
    # the root sits in a brass socket with a black collar
    d = (path[1] - path[0]).normalized()
    spun(k, "Hardware", path[0] - d * 0.4, path[0] + d * 0.5, [(0, r0 * 1.15), (1, r0 * 1.3)], 8)
    spun(k, "Accent", path[0] + d * 0.45, path[0] + d * 0.85, [(0, r0 * 1.36), (1, r0 * 1.2)], 8)
    return path


def drum_side(k, o, s):
    """One drum: a shield with eight shells that lie around a burning boss, inside a heavy rim with teeth."""
    disc(k, "Hardware", s, 1.7, 2.7, 3.85)
    hoop_x(k, "Primary", s, 2.35, 3.9, 4.15, 3.5)
    hoop_x(k, "Accent", s, 3.8, 4.15, 3.92, 3.48, c=0.08)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        shell(k, o, around(s, 3.15, a, 1.3), around(s, 3.15, a, 3.52), 0.54, "Red", 7)
        # a bone spoke between two shells, and a tooth on the rim in line with it
        b = TAU * i / 8
        pipe(k, "Secondary", [around(s, 3.95, b, 3.75), around(s, 4.05, b, 3.0), around(s, 3.95, b, 2.05)], lambda t: 0.34 - 0.3 * t, 5, 1)
        spun(k, "Accent", around(s, 4.0, b, 3.85), around(s, 4.03, b, 3.3), [(0, 0.45), (1, 0.38)], 8)
        spun(k, "Secondary", around(s, 3.1, b, 4.0), around(s, 3.1, b, 4.75), [(0, 0.45), (0.45, 0.3), (1, 0.04)], 6)
        spun(k, "Accent", around(s, 3.1, b, 3.95), around(s, 3.1, b, 4.28), [(0, 0.6), (1, 0.52)], 8)
        for c in (b - 0.24, b + 0.24, b + TAU / 16):
            bolt(o, around(s, 4.14, c, 3.7), (s, 0, 0), 0.14, "Detail")
        # ribs across the rim, seen from above
        e = V((0, math.cos(b + TAU / 16), math.sin(b + TAU / 16)))
        rod(o, "Hardware", V((s * 2.45, DY, 0)) + e * 4.16, V((s * 3.8, DY, 0)) + e * 4.16, 0.17)
        rod(o, "Accent", V((s * 2.75, DY, 0)) + e * 4.2, V((s * 3.0, DY, 0)) + e * 4.2, 0.24)
    for r in (3.62, 3.82):
        o.loop("Hardware", [around(s, 4.14, TAU * i / 48, r) for i in range(48)], 0.045, 6)
    # the boss: the burning heart, half covered by four claws
    disc(k, "Hardware", s, 2.5, 4.05, 1.35, sides=14)
    hoop_x(k, "Accent", s, 3.9, 4.3, 1.45, 0.95, sides=14, c=0.1)
    spun(k, "Glow", (s * 4.0, DY, 0), (s * 4.55, DY, 0), [(0, 0.95), (0.55, 0.75), (1, 0.3)], 12)
    for i in range(4):
        a = TAU * i / 4 + TAU / 8
        fang = [around(s, 4.25, a, 1.3), around(s, 4.65, a, 0.95), around(s, 4.75, a, 0.55), around(s, 4.6, a, 0.12)]
        pipe(k, "Secondary", fang, lambda t: 0.27 - 0.22 * t, 5, 1)
        drum(k, "Accent", around(s, 4.15, a, 1.33), around(s, 4.45, a, 1.2), 0.34, 8, 0.07)
    for i in range(12):
        bolt(o, around(s, 4.3, TAU * i / 12, 1.22), (s, 0, 0), 0.1, "Detail")
    o.loop("Detail", [around(s, 4.04, TAU * i / 40, 1.62) for i in range(40)], 0.08, 8)


def receiver(k, o):
    block(k, "Hardware", -1.7, 1.7, -11.0, -2.6, -2.0, 3.3)
    block(k, "Primary", -1.55, 1.55, -2.9, -1.3, -1.6, 3.7, 0.45)
    block(k, "Hardware", -1.2, 1.2, -1.6, 0.9, -0.9, 3.2, 0.3)
    for s in (1, -1):
        # armor on the flank, behind and in front of the drum
        rear = [(-11.5, -1.3), (-10.9, -2.2), (-9.9, -2.2), (-9.9, 3.5), (-10.9, 3.5), (-11.5, 2.6)]
        plate(k, "Primary", rear, s * 1.55, s * 2.0, 0.14)
        for z in (-1.2, 0.3, 1.8):
            rod(k, "Accent", (s * 2.02, -11.0, z + 0.3), (s * 2.02, -10.2, z + 0.3), 0.17)
            bolt(o, (s * 2.0, -10.3, z - 0.3), (s, 0, 0), 0.16)
        for y, z in ((-2.45, -0.9), (-2.45, 0.6), (-2.45, 2.1), (-1.75, 3.0)):
            bolt(o, (s * 1.55, y, z), (s, 0, 0), 0.22, "Accent")
        hose(o, o, [(s * 1.5, -3.0, 3.4), (s * 2.0, -2.2, 2.9), (s * 1.9, -1.2, 2.9), (s * 1.0, -0.4, 3.1)], 0.18, every=1.1)
        hose(o, o, [(s * 1.6, -2.9, -1.4), (s * 1.9, -1.8, -2.3), (s * 1.0, -0.6, -1.4)], 0.2, every=1.0)
    # the roof and the floor: the same on both, so the gun has no wrong side
    for q, z in ((1, 3.3), (-1, -2.0)):
        def lay(x0, x1, y0, y1, h0, h1, ch, c=0.0, node=k):
            block(node, ch, x0, x1, y0, y1, z + q * h0, z + q * h1, c)

        lay(-1.45, 1.45, -10.8, -9.3, -0.1, 0.55, "Primary", 0.35)
        lay(-1.45, 1.45, -4.6, -3.0, -0.1, 0.55, "Primary", 0.35)
        lay(-0.6, 0.6, -9.3, -4.6, -0.1, 0.2, "Glow")
        for i in range(6):
            y = -9.05 + i * 0.77
            lay(-1.1, 1.1, y, y + 0.32, 0.0, 0.5, "Hardware", 0.08)
            for x in (-0.9, 0.9):
                bolt(o, (x, y + 0.16, z + q * 0.5), (0, 0, q), 0.1)
        for x in (-1.3, 1.3):
            bar(k, "Accent", [(-9.6, x, z + q * 0.35, 0.18, 0.22), (-4.4, x, z + q * 0.35, 0.18, 0.22)])
            for y in (-10.4, -9.7, -4.15, -3.45):
                bolt(o, (x * 0.75, y, z + q * 0.55), (0, 0, q), 0.18, "Accent")
        for y in (-10.05, -3.8):
            drum(k, "Hardware", (0, y, z + q * 0.45), (0, y, z + q * 0.8), 0.55, 8, 0.08)
    # the breech: a round cap with a burning eye, two recoil springs and two pipes
    drum(k, "Primary", (0, -11.5, 0.65), (0, -10.8, 0.65), 1.75, 14, 0.2)
    drum(k, "Accent", (0, -11.75, 0.65), (0, -11.35, 0.65), 1.2, 12, 0.1)
    drum(k, "Hardware", (0, -11.9, 0.65), (0, -11.6, 0.65), 0.75, 10, 0.08)
    spun(k, "Glow", (0, -11.98, 0.65), (0, -11.85, 0.65), [(0, 0.3), (1, 0.45)], 10)
    for i in range(8):
        a = TAU * i / 8 + 0.39
        bolt(o, (math.cos(a) * 1.45, -11.5, 0.65 + math.sin(a) * 1.45), (0, -1, 0), 0.17, "Detail")
    o.loop("Accent", [(math.cos(TAU * i / 40) * 1.65, -11.45, 0.65 + math.sin(TAU * i / 40) * 1.65) for i in range(40)], 0.09, 8)
    for z in (-1.55, 2.85):
        ribs(o, o, (-1.3, -11.45, z), (1.3, -11.45, z), 0.34, 4, "Detail")
        for x in (-1.4, 1.4):
            block(k, "Hardware", x - 0.25, x + 0.25, -11.7, -10.9, z - 0.4, z + 0.4, 0.1)


def front(k, o):
    """Two stacked barrels in two heavy clamps, with a cooling spine of fire between them."""
    for z in (TOP, LOW):
        barrel(k, o, z, -1.0, 12.0, R)
        for y in (0.7, 4.3, 8.3):
            ring_y(k, "Detail", y, y + 0.35, R + 0.16, R - 0.1, z, 0.0, 8, 0.06)
            for i in range(8):
                e = V((math.cos(TAU * i / 8), 0, math.sin(TAU * i / 8)))
                bolt(o, V((0, y + 0.17, z)) + e * (R + 0.16), e, 0.09, "Hardware")
    mid = (TOP + LOW) / 2
    for x in (-0.72, 0.72):
        rod(k, "Glow", (x, 1.0, mid), (x, 9.4, mid), 0.22, 6)
    for i in range(9):
        y = 1.2 + i * 0.93
        block(k, "Hardware", -1.0, 1.0, y, y + 0.3, mid - 0.3, mid + 0.3, 0.1)
    for y, long in ((2.2, 1.35), (6.2, 1.25)):
        rings = []
        for yy, less in ((y, 0.18), (y + 0.16, 0), (y + long - 0.16, 0), (y + long, 0.18)):
            w, lo, hi = 1.55 - less, LOW - 1.45 + less, TOP + 1.45 - less
            rings.append([(a, yy, b) for a, b in ((-w + 0.65, lo), (w - 0.65, lo), (w, lo + 0.65), (w, hi - 0.65), (w - 0.65, hi), (-w + 0.65, hi), (-w, hi - 0.65), (-w, lo + 0.65))])
        k.loft("Primary", FLAT, rings)
        m = y + long / 2
        for s in (1, -1):
            block(k, "Accent", s * 1.45, s * 1.72, m - 0.42, m + 0.42, mid - 0.9, mid + 0.9, 0.12)
            drum(k, "Hardware", (s * 1.65, m, mid), (s * 1.95, m, mid), 0.48, 8, 0.06)
            for z in (LOW - 0.3, TOP + 0.3):
                bolt(o, (s * 1.55, m, z), (s, 0, 0), 0.2, "Accent")
            z = TOP + 1.45 if s > 0 else LOW - 1.45
            block(k, "Secondary", -0.55, 0.55, y + 0.15, y + long - 0.15, z - 0.12, z + 0.3, 0.2)
            for x in (-0.3, 0.3):
                bolt(o, (x, m, z + 0.3 * (1 if s > 0 else -0.4)), (0, 0, s), 0.14, "Hardware")
    # the front sight clamp that joins the muzzles
    block(k, "Hardware", -0.6, 0.6, 9.8, 10.4, mid - 0.55, mid + 0.55, 0.15)
    for z in (TOP, LOW):
        ring_y(k, "Secondary", 9.65, 10.35, R + 0.24, R - 0.1, z, 0.0, 8, 0.12)


def tusks(k, o):
    for s in (1, -1):
        # the long guards under the barrels, and shorter horns above the drums
        low = tusk(k, o, [(s * 3.1, -5.0, -3.2), (s * 3.05, -2.0, -3.75), (s * 2.85, 1.6, -3.65), (s * 2.5, 5.4, -3.05), (s * 2.1, 8.4, -2.15), (s * 1.9, 10.6, -0.75)], 0.82)
        tusk(k, o, [(s * 3.05, -5.3, 3.15), (s * 2.95, -3.2, 4.1), (s * 2.65, -0.8, 4.3), (s * 2.25, 1.5, 3.85)], 0.62, 6, (0.2, 0.45))
        # braces that clamp the guards to the barrel blocks: a closed brass ring round the tusk, along its way
        n = len(low) - 1
        for y, a in ((2.8, (s * 1.2, 2.8, -0.9)), (6.85, (s * 1.2, 6.85, -0.9))):
            j = min(range(1, n), key=lambda i: abs(low[i].y - y))
            d = (low[j + 1] - low[j - 1]).normalized()
            r = 0.82 * (1 - (j / n) ** 1.7) + 0.26
            spun(k, "Accent", low[j] - d * 0.36, low[j] + d * 0.36, [(0, r - 0.1), (0.2, r), (0.8, r), (1, r - 0.1)], 9)
            u = (low[j] - V(a)).normalized()
            rod(k, "Hardware", a, low[j] - u * (r - 0.3), 0.3, 5)
            drum(k, "Detail", V(a) + u * 0.3, V(a) + u * 0.75, 0.46, 6, 0.07)
            out = d.cross(u).normalized() * s
            out = out if out.x * s > 0 else -out
            bolt(o, low[j] + out * r, out, 0.18, "Hardware")


def build():
    b = Remake("WarlordScattergun2", (12, 24, 10), PAINTS, MESHES)
    m = b.main
    m.bevel = 0
    k = b.node("keep", soft=0)
    o = b.node("orn", soft=0, ornament=True)
    receiver(k, o)
    front(k, o)
    for s in (1, -1):
        drum_side(k, o, s)
    tusks(k, o)
    bearing(k, o)
    seeds(m, (0.0, -6.0, 0.6))
    return b
