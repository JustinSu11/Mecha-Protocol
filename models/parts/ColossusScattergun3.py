"""Icebreaker: two stacked barrels over a long red blade like the bow of an ice breaker, with a cold light inside it.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.ColossusScattergun import V, barrel, bearing, cartridge, collar, deck, drum, flank, side

GRADE = "Colossus"
MUZZLE = (0, 11.9, 1.6)
PAINTS = {
    "Primary": "#b8352b",
    "Secondary": "#c9d8de",
    "Accent": "#24506e",
    "Gold": "#e3a53c",
    "Red": "#c73a2c",
    "Hardware": "#15191e",
    "Detail": "#b9c6d1",
    "Void": "#414d59",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Gold", "Red", "Void"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#52c4ff"
PLAIN = 9600

TOP, LOW = 2.85, 0.35
# The bow, from the back to its point: (y, half width at the deck, deck, keel).
HULL = [(-7.0, 2.3, -0.9, -2.5), (-3.5, 2.8, -0.9, -3.8), (1.0, 2.85, -0.9, -4.25), (5.5, 2.4, -0.9, -4.2), (8.4, 1.4, -0.9, -3.0), (10.0, 0.55, -0.9, -2.1)]


def frost(point, _facing):
    cold = min(1, max(0, (flicker(point, 1.0) - 0.25) / 0.5))
    return 0.35 + 0.65 * cold**2, 0.6 + 0.4 * cold, 0.85 + 0.15 * cold


SHADES = {"Glow": frost}


def at(y):
    """Half width, deck and keel of the bow at y."""
    for a, b in zip(HULL, HULL[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return [p + (q - p) * t for p, q in zip(a[1:], b[1:])]
    return list(HULL[-1][1:])


def skin(y, t, s, lift=0.0):
    """A point on a flank of the bow: t goes from the deck (0) to the keel (1)."""
    w, top, keel = at(y)
    kw = w * 0.14
    # The flank bulges a little and turns in toward the keel.
    out = w + (w * 0.92 - w) * t / 0.55 if t < 0.55 else w * 0.92 + (kw - w * 0.92) * (t - 0.55) / 0.45
    return V(s * (out + lift), y, top + (keel - top) * t)


def strip(p, ch, s, t0, t1, y0, y1, lift=0.12, thick=0.24, steps=None):
    """A plate that lies on a flank, between two heights and from y0 to y1."""
    ys = [y0] + [h[0] for h in HULL if y0 < h[0] < y1] + [y1]
    rings = []
    for y in ys:
        ts = [t0] + ([0.55] if t0 < 0.55 < t1 else []) + [t1]
        inner = [skin(y, t, s, lift - thick) for t in ts]
        outer = [skin(y, t, s, lift) for t in reversed(ts)]
        rings.append([tuple(q) for q in inner + outer])
    p.loft(ch, FLAT, rings)


def bow(k, p, small):
    rings = []
    for y, *_ in HULL:
        ring_ = [skin(y, t, 1) for t in (0, 0.55, 1)] + [skin(y, t, -1) for t in (1, 0.55, 0)]
        rings.append([tuple(q) for q in ring_])
    k.loft("Primary", FLAT, rings)
    for s in (1, -1):
        # A heavy deck rail, a pale strake under it and a black waterline.
        strip(k, "Accent", s, -0.03, 0.16, -7.1, 10.0, 0.3, 0.4)
        strip(k, "Secondary", s, 0.19, 0.3, -6.6, 9.6, 0.16)
        strip(k, "Hardware", s, 0.66, 0.77, -6.0, 9.4, 0.16)
        # The cold heart shows through a long crack in the hull, half covered by slanted frames.
        strip(k, "Hardware", s, 0.33, 0.64, -1.6, 6.9, 0.12)
        strip(k, "Glow", s, 0.38, 0.59, -1.2, 6.5, 0.2, 0.14)
        for y in (-1.9, 0.2, 2.3, 4.4, 6.5):
            pts = [skin(y + 0.9 * (0.66 - t) / 0.36 - 0.2, t, s, 0.34) for t in (0.3, 0.42, 0.55, 0.66)]
            k.bent("Accent", pts, [0.8] * 4, 0.3, (0, 1, 0), 0.1)
            small.bolt(frame(skin(y + 0.55, 0.35, s, 0.48), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.17)
        # Ice that clings to the bow.
        for y, t, long, back, r in ((7.6, 0.45, 2.3, 1.3, 0.55), (8.6, 0.3, 1.8, 1.0, 0.42), (6.9, 0.7, 1.7, 0.9, 0.45), (8.7, 0.62, 1.3, 0.7, 0.34)):
            root = skin(y, t, s, -0.2)
            way = V(s * 0.8, -back * 0.6, -0.35).normalized()
            k.turned("Secondary", root, root + way * long, [(0, r * 0.7), (0.3, r), (1, 0.04)], 6)
        # Riveted patches fore and aft.
        for y0, y1 in ((-5.7, -3.7), (-3.4, -1.7), (7.3, 9.1)):
            strip(k, "Primary", s, 0.34, 0.63, y0, y1, 0.3, 0.35)
            for y in (y0 + 0.28, y1 - 0.28):
                for t in (0.39, 0.58):
                    small.bolt(frame(skin(y, t, s, 0.3), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.16)
        for y in (-5.0, -2.6, -0.2, 2.2, 4.6, 7.0):
            small.bolt(frame(skin(y, 0.07, s, 0.3), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.2)
    # The blade: one long plate of dark steel under the keel with a bright cutting edge. It ends behind the lower muzzle's ring.
    plate = [(-5.6, -2.6), (-1.3, -4.45), (6.0, -4.45), (10.65, -1.22), (10.65, -1.15), (10.2, -1.1), (8.0, -2.4), (5.2, -3.8), (-1.0, -3.8), (-4.0, -2.9)]
    k.slab("Void", side(-0.6, 1), plate, 1.2, 0.2)
    edge = [(-5.6, -2.6), (-1.6, -5.0), (6.2, -5.0), (10.8, -1.7), (10.8, -1.15), (6.0, -4.4), (-1.3, -4.4)]
    k.slab("Detail", side(-0.42, 1), edge, 0.84, 0.16)
    for y, z in ((-1.2, -4.12), (1.2, -4.12), (3.6, -4.12), (5.8, -4.05), (7.9, -2.9), (9.4, -2.0)):
        for s in (1, -1):
            drum(k, "Hardware", (s * 0.5, y, z), (s * 0.8, y, z), 0.3, 6, 0.06)
    # A dark deck with cleats across it and bollards along both rails.
    ys = (-1.0, 1.0, 5.5, 8.4, 9.8)
    plan = [(at(y)[0] - 0.55, y) for y in ys]
    k.slab("Hardware", frame((0, 0, -1.0), X, Y), plan + [(-x, y) for x, y in reversed(plan)], 0.3, 0.06)
    for y in (2.2, 3.9, 5.6, 8.6):
        w = at(y)[0] - 0.75
        deck(k, "Accent", -0.75, 1, box(-w, y - 0.3, w, y + 0.3, 0.12), 0.24, 0.07)
    for y in (1.3, 3.0, 4.8, 6.4):
        for s in (1, -1):
            x = s * (at(y)[0] - 0.85)
            drum(k, "Gold", (x, y, -0.75), (x, y, 0.0), 0.28, 8, 0.06)
            drum(k, "Gold", (x, y, -0.15), (x, y, 0.15), 0.42, 8, 0.08)


def barrels(k, p, small):
    for s in (1, -1):
        drum(p, "Detail", (s * 0.9, 1.0, 1.6), (s * 0.9, 1.9, 1.6), 0.34, 8)
    for z, end in ((TOP, 11.9), (LOW, 11.9)):
        barrel(k, 0, z, 1.05, 0.4, end, "Gold", 12)
        collar(k, "Accent", 6.0, 6.5, 0.95, 1.3, 0, z, 10)
        collar(k, "Detail", 9.3, 9.65, 0.95, 1.2, 0, z, 10)
    # Two yokes hold the barrels together and stand on the deck of the bow.
    for y0 in (7.2, 10.0):
        for s in (1, -1):
            flank(k, "Secondary", 0.6 if s > 0 else 0.6, s, [(y0, -1.0), (y0 + 0.9, -1.0), (y0 + 0.75, 1.0), (y0 + 0.9, 2.2), (y0 + 0.9, 3.5), (y0, 3.5), (y0, 2.2), (y0 + 0.15, 1.0)], 0.75, 0.18)
            drum(k, "Gold", (s * 1.3, y0 + 0.45, 1.6), (s * 1.62, y0 + 0.45, 1.6), 0.36, 8)
        deck(k, "Accent", TOP + 1.0, 1, box(-0.7, y0 - 0.1, 0.7, y0 + 1.0, 0.2), 0.45, 0.12)
    # The pump on the upper barrel, and the two rods that run back from it.
    collar(k, "Hardware", 2.0, 5.0, 0.95, 1.4, 0, TOP, 12)
    for i in range(4):
        collar(k, "Secondary", 2.15 + i * 0.75, 2.55 + i * 0.75, 1.2, 1.66, 0, TOP, 12)
    for s in (1, -1):
        drum(k, "Detail", (s * 1.45, 0.6, 2.0), (s * 1.45, 4.6, 2.0), 0.26, 6, 0.06)
        k.slab("Hardware", frame((s * 1.45 - 0.35, 4.3, 1.65), X, Y), box(0, 0, 0.7, 0.7, 0.12), 0.7, 0.12)
    # A clamp low on both barrels, down to the deck.
    for s in (1, -1):
        flank(k, "Accent", 0.7, s, [(2.0, -1.0), (3.0, -1.0), (2.8, 1.0), (2.2, 1.0)], 0.65, 0.15)


def receiver(k, p, small):
    body = [(-9.0, -0.6), (-7.8, -1.3), (0.2, -1.3), (1.1, -0.4), (1.1, 3.6), (0.2, 4.4), (-7.6, 4.4), (-9.0, 3.2)]
    flank(k, "Hardware", -3.1, 1, body, 6.2, 0.3)
    for s in (1, -1):
        flank(k, "Secondary", 2.95, s, [(-8.8, -0.5), (-7.7, -1.1), (0.1, -1.1), (0.9, -0.3), (0.9, 3.4), (0.1, 4.2), (-7.5, 4.2), (-8.8, 3.1)], 0.55, 0.2)
        # A rack with six fat shells, two in each of three rows.
        for z in (2.95, 1.25, -0.45):
            for y in (-7.95, -4.9):
                cartridge(k, (s * 4.15, y, z), (0, 1, 0), 0.7, 2.85)
        for y in (-6.0, -2.95):
            flank(k, "Hardware", 3.45, s, box(y - 0.3, -1.3, y + 0.3, 3.8, 0.12), 0.45, 0.1)
            for z in (3.0 + 0.85, 2.1, 0.4):
                flank(k, "Hardware", 3.8, s, box(y - 0.3, z - 0.22, y + 0.3, z + 0.22, 0.08), 1.2, 0.08)
                small.bolt(frame((s * 5.0, y, z), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.16)
        flank(k, "Accent", 3.45, s, box(-9.0, -0.6, -8.1, 3.4, 0.2), 1.3, 0.18)
        flank(k, "Accent", 3.45, s, box(-2.2, 2.5, 0.5, 4.0, 0.35), 0.4, 0.12)
        for i in range(3):
            flank(p, "Glow", 3.75, s, box(-1.85 + i * 0.75, 2.85, -1.45 + i * 0.75, 3.65, 0.08), 0.18, 0.03)
    # On top: a hatch with a wheel, a vent and pipes.
    for y0, y1 in ((-8.0, -5.6), (-2.0, 0.6)):
        deck(k, "Secondary", 4.35, 1, box(-2.6, y0, 2.6, y1, 0.5), 0.45, 0.18)
        for x in (-2.0, 2.0):
            for y in (y0 + 0.45, y1 - 0.45):
                small.bolt(frame((x, y, 4.8), X, Y), 0, 0, 0, 0.2)
    drum(k, "Accent", (0, -0.7, 4.7), (0, -0.7, 4.95), 1.05, 12, 0.08)
    drum(k, "Gold", (0, -0.7, 4.9), (0, -0.7, 5.0), 0.4, 8, 0.03)
    for i in range(3):
        deck(p, "Accent", 4.7, 1, box(-1.7, -7.6 + i * 0.65, 1.7, -7.2 + i * 0.65, 0.1), 0.25, 0.05)
    for s in (1, -1):
        k.horn("Gold", [V(s * 1.5, -5.8, 4.5), V(s * 1.5, -5.0, 4.75), V(s * 1.5, -2.8, 4.75), V(s * 1.5, -1.8, 4.5)], [0.34, 0.34, 0.34], 6)
        # A foot under the middle of the handle.
        k.slab("Hardware", frame((s * 1.5 - 0.4, -4.3, 4.2), X, Y), box(0, 0, 0.8, 0.7, 0.12), 0.3, 0.08)
    # The stern: a lantern of blue ice in a cage.
    z = 1.5
    drum(k, "Accent", (0, -9.5, z), (0, -8.8, z), 2.5, 14, 0.2)
    k.turned("Glow", (0, -11.3, z), (0, -9.4, z), [(0, 0.8), (0.45, 1.55), (1, 1.4)], 8)
    drum(k, "Accent", (0, -12.0, z), (0, -11.2, z), 1.2, 10, 0.2)
    for i in range(4):
        e, t = across(TAU * i / 4 + TAU / 8)
        k.bent("Hardware", [e * 1.95 + V(0, -9.3, z), e * 1.85 + V(0, -10.4, z), e * 1.0 + V(0, -11.5, z)], [0.55, 0.55, 0.4], 0.36, t, 0.1)


def build():
    b = Remake("ColossusScattergun3", (12, 24, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    k = b.node("keep", soft=0)
    small = b.node("small", soft=0, ornament=True)
    bow(k, p, small)
    barrels(k, p, small)
    receiver(k, p, small)
    bearing(k, small, 3.2, rim="Gold")
    return b
