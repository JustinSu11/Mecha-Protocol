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
    "Rock": "#7d7773",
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
    """A round bearing on each flank, out to the edge of the block: a thin black band, a metal plate, a silver ring and six bolts.
    All of it is clean and low, so that the far model keeps it."""
    for s in (1, -1):
        out = lambda x: (s * x, y, z)
        drum(p, "Hardware", out(x0), out(5.45), r - 0.45, 10)
        p.turned("Hardware", out(5.0), out(5.7), [(0, r - 0.2), (0.2, r), (0.7, r), (1, r - 0.2)], 12)
        p.turned(rim, out(4.75), out(5.15), [(0, r - 0.45), (0, r + 0.18), (1, r + 0.18), (1, r - 0.45), (0, r - 0.45)], 12)
        p.turned(rim, out(5.55), out(5.85), [(0, r - 0.34), (0.5, r - 0.34), (1, r - 0.46)], 12)
        p.turned("Detail", out(5.7), out(6.0), [(0, r * 0.38), (0, r * 0.54), (1, r * 0.5), (1, r * 0.38), (0, r * 0.38)], 12)
        p.turned("Hardware", out(5.65), out(6.0), [(0, r * 0.26), (1, r * 0.2)], 6)
        for i in range(6):
            a = TAU * i / 6 + 0.3
            at = V(0, y + math.cos(a) * r * 0.66, z + math.sin(a) * r * 0.66)
            p.turned("Detail", at + V(s * 5.78, 0, 0), at + V(s * 5.99, 0, 0), [(0, 0.21), (0.7, 0.21), (1, 0.15)], 5)


Z0 = 0.8
XS = (-3.95, -1.33, 1.33, 3.95)


def barrels(k, small):
    for x in XS:
        end = 11.9 if abs(x) < 2 else 10.9
        barrel(k, x, Z0, 0.98, 0.5, end)
        collar(k, "Detail", end - 1.9, end - 1.45, 0.9, 1.14, x, Z0, 8)
        collar(k, "Accent", 1.2, 1.9, 0.9, 1.24, x, Z0, 8)
        collar(k, "Primary", 5.3, 6.05, 0.9, 1.2, x, Z0, 8)
        collar(k, "Detail", 7.2, 7.55, 0.9, 1.14, x, Z0, 8)


def stone(p, ch, x0, x1, q, outline, chamfer=0.2):
    """A block of cut stone from x0 to x1, drawn from the side as (y, height away from the barrels' axis), counterclockwise for q = 1."""
    pts = [(y, Z0 + q * h) for y, h in outline]
    p.slab(ch, side(x0, 1), pts if q > 0 else pts[::-1], x1 - x0, chamfer)


# The two blocks of one jaw, and the three stones that the crack leaves on an outer flank.
NEAR = [(1.95, 0.35), (3.4, 0.65), (3.4, 3.1), (2.35, 3.1), (1.95, 2.65)]
FAR = [(3.6, 0.75), (5.1, 1.15), (5.1, 2.15), (4.5, 2.8), (3.6, 2.8)]
JAW = [(1.95, 0.35), (5.05, 1.12), (5.05, 2.15), (4.5, 2.75), (3.6, 2.75), (3.4, 3.05), (2.35, 3.05), (1.95, 2.65)]
CRACKED = (
    [(1.95, 0.35), (5.1, 1.15), (5.1, 1.55), (4.45, 1.82), (3.85, 1.55), (3.3, 1.78), (2.65, 1.3), (1.95, 1.38)],
    [(1.95, 1.62), (2.65, 1.55), (3.28, 2.02), (3.5, 2.55), (3.62, 3.1), (2.35, 3.1), (1.95, 2.65)],
    [(3.55, 1.95), (4.02, 1.72), (4.55, 2.02), (5.1, 1.72), (5.1, 2.15), (4.5, 2.8), (3.9, 2.8), (3.72, 2.48)],
)


def comb(k, p, small):
    """The big rock piece: five stone teeth between and beside the barrels, each a jaw of thick blocks above and below that opens a
    little toward the front. Iron straps hold the blocks, and the melt shows in a branching crack on the outer flanks."""
    for x, wide in ((0.0, 0.48), (2.64, 0.48), (-2.64, 0.48), (5.24, 0.58), (-5.24, 0.58)):
        outer = abs(x) > 4
        s = 1 if x > 0 else -1
        for q in (1, -1):
            if outer:
                stone(k, "Rock", *sorted((s * 4.66, s * 5.46)), q, JAW)
                stone(k, "Glow", *sorted((s * 5.4, s * 5.6)), q, [(2.05, 0.8), (4.95, 1.4), (4.95, 2.0), (4.4, 2.65), (3.5, 2.9), (2.05, 2.3)], 0.04)
                for shape in CRACKED:
                    stone(k, "Rock", *sorted((s * 5.43, s * 5.94)), q, shape, 0.13)
            else:
                stone(k, "Rock", x - wide, x + wide, q, NEAR)
                stone(k, "Rock", x - wide, x + wide, q, FAR)
            for y, top in ((2.75, 3.1), (4.05, 2.8)):
                z = Z0 + q * top
                x0, x1 = (min(s * 4.56, s * 5.99), max(s * 4.56, s * 5.99)) if outer else (x - wide - 0.14, x + wide + 0.14)
                if outer:
                    # On the flank the stone is the wider one: the strap stops at the crack's side.
                    x0, x1 = sorted((s * 4.52, s * 5.98))
                k.slab("Hardware", frame((x0, y - 0.3, z - 0.25), X, Y), box(0, 0, x1 - x0, 0.6, 0.12), 0.5, 0.1)
                mid = (x0 + x1) / 2
                drum(k, "Accent", (mid, y, z), (mid, y, z + q * 0.42), 0.32, 6, 0.07)
    # Light between the barrels.
    for x in (-2.64, 0, 2.64):
        for q in (1, -1):
            k.slab("Glow", frame((x - 0.18, 2.3, Z0 + q * 0.3 - 0.15), X, Y), box(0, 0, 0.36, 2.7, 0.1), 0.3, 0.05)
    # The spine of the comb: two heavy crossbars in green, with steel pins.
    for q in (1, -1):
        z = Z0 + q * 1.85
        drum(k, "Hardware", (-4.9, 1.1, z), (4.9, 1.1, z), 0.55, 8)
        for x, w in ((-4.0, 2.0), (-1.33, 1.9), (1.33, 1.9), (4.0, 2.0)):
            k.slab("Primary", frame((x - w / 2, 0.2, z + q * 0.45 - 0.35), X, Y), box(0, 0, w, 1.8, 0.35), 0.7, 0.16)
            for dx in (-0.45, 0.45):
                small.bolt(frame((x + dx, 1.1, z + q * 0.8), X, (0, q, 0)), 0, 0, 0, 0.18)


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
