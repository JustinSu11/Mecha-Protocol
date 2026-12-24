"""Rockslide: four barrels in one wide row, joined by a comb of iron-strapped rock that opens toward the front.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403

GRADE = "Colossus"
MUZZLE = (0, 11.9, 0.8)
PAINTS = {
    "Primary": "#386b4e",
    "Secondary": "#55705f",
    "Accent": "#c8762f",
    "Gold": "#ebb445",
    "Hardware": "#17191c",
    "Detail": "#a7adb5",
    "Red": "#bd3326",
    "Rock": "#857160",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Rock"))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Red"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff6a1e"
PLAIN = 9600


def embers(point, _facing):
    """Dark crust and bright melt on the light."""
    heat = min(1, max(0, (flicker(point, 1.1) - 0.3) / 0.5))
    return 0.55 + 0.45 * heat, 0.3 + 0.7 * heat**1.6, 0.2 + 0.8 * heat**3


SHADES = {"Glow": embers}


def V(*a):
    return Vector(a)


def side(x, s):
    """A plane on a flank that looks outwards, with u along the gun (backward on the left) and v up."""
    return frame((x, 0, 0), (0, s, 0), (0, 0, 1))


def flank(p, ch, x, s, outline, deep, chamfer=0.1):
    """A plate on the flank at x * s from (y, z) points that run counterclockwise for the right side."""
    pts = outline if s > 0 else [(-y, z) for y, z in outline][::-1]
    p.slab(ch, side(x * s, s), pts, deep, chamfer)


def deck(p, ch, z, q, outline, deep, chamfer=0.1):
    """A flat plate that looks up (q = 1) or down (q = -1), from (x, y) points that run counterclockwise and mirror themselves."""
    p.slab(ch, frame((0, 0, z), (q, 0, 0), Y), outline, deep, chamfer)


def drum(p, ch, a, b, r, sides=12, cut=0.12):
    """A closed round piece with cut edges."""
    k = min(0.3, cut / (V(*b) - V(*a)).length)
    p.turned(ch, a, b, [(0, r - cut), (k, r), (1 - k, r), (1, r - cut)], sides)


def collar(p, ch, y0, y1, r0, r1, x, z, sides=10):
    """A ring around a barrel."""
    p.turned(ch, (x, y0, z), (x, y1, z), [(0, r0), (0, r1 - 0.08), (0.25, r1), (1, r1), (1, r0), (0, r0)], sides)


def barrel(p, x, z, r, y0, y1, lip="Accent", sides=10):
    """A shotgun barrel with a choke at the end and an open bore."""
    long = y1 - y0
    p.turned("Hardware", (x, y0, z), (x, y1, z), [(0, r), (1 - 1.0 / long, r), (1 - 0.7 / long, r + 0.2), (1, r + 0.2), (1, r - 0.3), (1 - 1.6 / long, r - 0.32), (1 - 1.6 / long, 0.05)], sides)
    collar(p, lip, y1 - 0.6, y1 - 0.12, r + 0.1, r + 0.34, x, z, sides)


def cartridge(p, at, d, r, long, sides=8):
    """A fat shell from its brass end at `at` in direction d: brass head with its rim, red case, rolled mouth."""
    at, d = V(*at), V(*d).normalized()
    p.turned("Gold", at, at + d * long * 0.34, [(0, r * 0.95), (0, r * 1.14), (0.22, r * 1.14), (0.24, r), (1, r)], sides)
    p.turned("Red", at + d * long * 0.32, at + d * long, [(0, r * 0.93), (0.88, r * 0.93), (1, r * 0.66)], sides)
    p.turned("Detail", at - d * 0.1, at + d * 0.05, [(0, r * 0.3), (1, r * 0.4)], 5)


def bearing(p, small, x0, y=0.0, z=0.0, r=2.3, rim="Accent"):
    """A round black bearing on each flank, out to the edge of the block."""
    for s in (1, -1):
        out = lambda x: (s * x, y, z)
        drum(p, "Hardware", out(x0), out(5.45), r - 0.45, 12)
        p.turned("Hardware", out(5.0), out(5.75), [(0, r - 0.2), (0.2, r), (0.7, r), (1, r - 0.25)], 14)
        p.turned(rim, out(4.75), out(5.15), [(0, r - 0.45), (0, r + 0.18), (1, r + 0.18), (1, r - 0.45), (0, r - 0.45)], 14)
        p.turned(rim, out(5.65), out(5.88), [(0, r * 0.52), (0.6, r * 0.52), (1, r * 0.44)], 14)
        p.turned("Detail", out(5.8), out(6.0), [(0, r * 0.26), (1, r * 0.19)], 6)
        for i in range(6):
            a = TAU * i / 6 + 0.3
            small.bolt(frame((s * 5.74, y + math.cos(a) * r * 0.74, z + math.sin(a) * r * 0.74), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.18)


def rock(p, stations, wide, seed, x=0.0):
    """A long broken block of stone: at each (y, bottom, top) a ragged ring, shaken a bit so that the facets show."""
    d = random.Random(seed)
    rings = []
    for y, lo, hi in stations:
        w = wide * d.uniform(0.82, 1.05)
        mid = (lo + hi) / 2 + d.uniform(-0.25, 0.25)
        pts = [(-w * 0.55, lo), (w * 0.55, lo + d.uniform(0, 0.25)), (w, lo + 0.45), (w * d.uniform(0.75, 1.1), mid), (w, hi - 0.45), (w * 0.45, hi), (-w * 0.55, hi - d.uniform(0, 0.3)), (-w, hi - 0.5), (-w * d.uniform(0.75, 1.1), mid), (-w, lo + 0.45)]
        rings.append([(x + a, y + d.uniform(-0.18, 0.18), b) for a, b in pts])
    p.loft("Rock", FLAT, rings)


Z0 = 0.8
XS = (-3.95, -1.33, 1.33, 3.95)


def barrels(k, small):
    for x in XS:
        end = 11.9 if abs(x) < 2 else 10.9
        barrel(k, x, Z0, 0.98, 0.5, end)
        collar(k, "Detail", end - 1.9, end - 1.45, 0.9, 1.14, x, Z0, 8)
        collar(k, "Accent", 1.2, 1.9, 0.9, 1.24, x, Z0, 8)
        collar(k, "Primary", 4.6, 5.35, 0.9, 1.2, x, Z0, 8)
        collar(k, "Detail", 7.2, 7.55, 0.9, 1.14, x, Z0, 8)


def comb(k, p, small):
    """The big rock piece: five stone teeth between and beside the barrels. Each splits into two jaws that open toward the front,
    with the barrels showing in the gap."""
    for i, (x, wide, far) in enumerate(((0.0, 0.42, 9.9), (2.64, 0.42, 9.0), (-2.64, 0.42, 9.0), (5.24, 0.58, 8.0), (-5.24, 0.58, 8.0))):
        for q in (1, -1):
            # (y, inner side, outer side), as a height away from the barrels' axis.
            run = [(1.5, 0.25, 1.75), (2.8, 0.45, 2.35), (4.1, 0.55, 2.05), (5.2, 0.9, 3.0), (6.4, 1.05, 2.65), (far - 1.1, 1.45, 3.4), (far, 1.9, 2.7)]
            rock(k, [(y, *sorted((Z0 + q * lo, Z0 + q * hi))) for y, lo, hi in run], wide, 7 + i * 5 + q, x)
            # Iron straps hold the stones, with a copper bolt on each.
            for y, lo, hi in ((3.2, 0.3, 2.4), (far - 1.9, 1.0, 3.1)):
                k.slab("Hardware", frame((x - wide - 0.14, y - 0.3, Z0 + q * hi - 0.3), X, Y), box(0, 0, 2 * wide + 0.28, 0.6, 0.12), 0.6, 0.1)
                if y > 4:
                    drum(k, "Accent", (x, y, Z0 + q * hi), (x, y, Z0 + q * (hi + 0.55)), 0.27, 6, 0.07)
                else:
                    small.bolt(frame((x, y, Z0 + q * (hi + 0.3)), X, (0, q, 0)), 0, 0, 0, 0.2)
    for s in (1, -1):
        # Fire in the cracks of the outer stones.
        for q in (1, -1):
            pts = [(s * 5.82, y, Z0 + q * h) for y, h in ((3.7, 1.0), (4.5, 1.7), (5.1, 1.35), (6.1, 2.25), (6.7, 1.75))]
            pipe(k, "Glow", pts, 0.17, 4, 1)
    # Light between the barrels.
    for x in (-2.64, 0, 2.64):
        for q in (1, -1):
            k.slab("Glow", frame((x - 0.18, 2.4, Z0 + q * 0.3 - 0.15), X, Y), box(0, 0, 0.36, 3.6, 0.1), 0.3, 0.05)
    # The spine of the comb: two heavy crossbars in green, with steel pins.
    for q in (1, -1):
        z = Z0 + q * 1.85
        drum(k, "Hardware", (-5.6, 1.5, z), (5.6, 1.5, z), 0.55, 8)
        for x, w in ((-4.0, 2.0), (-1.33, 1.9), (1.33, 1.9), (4.0, 2.0)):
            k.slab("Primary", frame((x - w / 2, 0.55, z + q * 0.45 - 0.35), X, Y), box(0, 0, w, 1.9, 0.35), 0.7, 0.16)
            for dx in (-0.45, 0.45):
                small.bolt(frame((x + dx, 1.1, z + q * 0.8), X, (0, q, 0)), 0, 0, 0, 0.18)
        for s in (1, -1):
            drum(k, "Accent", (s * 5.5, 1.5, z), (s * 5.95, 1.5, z), 0.72, 8)


def receiver(k, p, small):
    body = [(-8.6, -1.9), (-7.4, -2.5), (0.0, -2.5), (1.0, -1.6), (1.0, 3.2), (0.0, 3.8), (-7.0, 3.8), (-8.6, 2.8)]
    flank(k, "Hardware", -3.7, 1, body, 7.4, 0.3)
    for s in (1, -1):
        for y0, y1 in ((-8.4, -5.6), (-5.2, -2.5)):
            shape = [(y0, -1.5), (y0 + 0.6, -2.1), (y1, -2.1), (y1, 3.4), (y0 + 0.9, 3.4), (y0, 2.6)]
            flank(k, "Primary", 3.6, s, shape, 0.75, 0.22)
            for y, z in ((y0 + 0.55, 2.7), (y1 - 0.45, 2.85), (y0 + 0.7, -1.5), (y1 - 0.45, -1.5)):
                small.bolt(frame((s * 4.35, y, z), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.2)
        # A copper vent over the fire inside, and the lever that breaks the gun open.
        flank(k, "Accent", 4.2, s, box(-8.0, 0.55, -5.9, 2.35, 0.3), 0.35, 0.1)
        for i in range(3):
            flank(p, "Glow", 4.4, s, box(-7.7, 0.8 + i * 0.5, -6.2, 1.05 + i * 0.5, 0.05), 0.22, 0.03)
        flank(k, "Accent", 4.2, s, box(-4.9, 1.7, -2.7, 2.9, 0.3), 0.3, 0.1)
        for i in range(3):
            flank(p, "Hardware", 4.45, s, box(-4.6 + i * 0.62, 1.95, -4.25 + i * 0.62, 2.65, 0.05), 0.12, 0.03)
        p.horn("Detail", [(s * 4.5, -3.0, -0.6), (s * 4.95, -5.2, -0.9), (s * 4.95, -7.0, -0.2)], [0.34, 0.26, 0.3], 6)
        drum(k, "Hardware", (s * 4.2, -3.0, -0.6), (s * 4.95, -3.0, -0.6), 0.75)
        drum(p, "Accent", (s * 4.9, -3.0, -0.6), (s * 5.2, -3.0, -0.6), 0.4, 8)
        drum(k, "Red", (s * 4.45, -7.0, -0.2), (s * 5.45, -7.0, -0.2), 0.48, 10)
    # Shells lie in a saddle on top and one underneath, brass toward the back.
    for q, z in ((1, 4.3), (-1, -3.0)):
        base = 3.8 if q > 0 else -2.5
        for x in (-2.55, -0.85, 0.85, 2.55):
            cartridge(k, (x, -7.3, z), (0, 1, 0), 0.62, 4.6)
        for y in (-5.9, -3.7):
            deck(k, "Hardware", base - q * 0.1, q, box(-3.5, y - 0.35, 3.5, y + 0.35, 0.15), 0.7, 0.12)
            for x in (-3.4, -1.7, 0, 1.7, 3.4):
                drum(small, "Hardware", (x, y, base), (x, y, z + q * 0.55), 0.24, 6)
                small.bolt(frame((x, y, z + q * 0.55), X, (0, q, 0)), 0, 0, 0, 0.17)
        deck(k, "Primary", base - q * 0.1, q, box(-3.3, -1.9, 3.3, -0.3, 0.4), 0.85, 0.22)
        for x in (-2.2, 0, 2.2):
            deck(p, "Accent", base + q * 0.65 if q > 0 else base - 0.65, q, box(x - 0.6, -1.6, x + 0.6, -0.65, 0.2), 0.32, 0.08)
        deck(k, "Accent", base - q * 0.1, q, box(-3.6, -8.35, 3.6, -7.35, 0.3), 0.75, 0.2)


def heart(k, p, small):
    """The breech: a lump of molten rock held in four iron jaws."""
    c = V(0, -9.8, 0.65)
    k.ball("Glow", c, 1.85, 8)
    drum(k, "Primary", (0, -8.9, 0.65), (0, -8.2, 0.65), 3.1, 14, 0.2)
    drum(k, "Accent", (0, -9.15, 0.65), (0, -8.8, 0.65), 2.55, 14)
    for i in range(4):
        e, t = across(TAU * i / 4 + TAU / 8)
        k.bent("Hardware", [c + e * 2.45 + V(0, 1.0, 0), c + e * 2.5 + V(0, -0.5, 0), c + e * 1.55 + V(0, -1.75, 0)], [1.1, 1.0, 0.65], 0.5, t, 0.15)
        k.bent("Accent", [c + e * 2.82 + V(0, 0.7, 0), c + e * 2.86 + V(0, -0.45, 0)], [0.55, 0.55], 0.3, t, 0.1)
        # Broken stone crusted between the jaws.
        e2, _ = across(TAU * i / 4)
        k.boulder("Rock", c + e2 * 1.5 + V(0, 0.45, 0), (0.95, 0.8, 0.95))
    drum(k, "Hardware", (0, -12.0, 0.65), (0, -11.3, 0.65), 0.95, 10)
    drum(k, "Accent", (0, -11.45, 0.65), (0, -11.15, 0.65), 1.25, 10)


def build():
    b = Remake("ColossusScattergun", (12, 24, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    k = b.node("keep", soft=0)
    small = b.node("small", soft=0, ornament=True)
    barrels(k, small)
    comb(k, p, small)
    receiver(k, p, small)
    heart(k, p, small)
    bearing(k, small, 4.0)
    return b
