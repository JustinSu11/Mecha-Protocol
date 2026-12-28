"""Quake Screw: a railgun with a thick broken auger winding around its stacked capacitor discs and two flat rails like a fork.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.CataclysmRailgun import bearing, block, on_side, prism
from parts.CataclysmRailgun2 import plate, rod

GRADE = "Cataclysm"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#c9962b",
    "Secondary": "#6a625a",
    "Accent": "#23806a",
    "Gold": "#23806a",
    "Red": "#e0431c",
    "Hardware": "#18191d",
    "Detail": "#c6c8cc",
    "Copper": "#d8854a",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold", "Red"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Copper"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffd23a"
PLAIN = 10200

HALF = 0.85  # half of the air between the rails
START, PITCH, TURNS = -21.6, 6.0, 2.75  # the screw: where it starts, how far one turn goes, how many turns
DISCS = (-19.6, -16.8, -14.0, -11.2, -8.4)


def point(a, r, dy=0.0):
    """A spot on the screw: the angle from its start, the distance from the axis and the way along from the middle of the flight."""
    e = across(a)[0]
    return e * r + yv(START + PITCH * a / TAU + dy)


def helix(q, ch, a0, a1, r0, r1, t0, t1, dy=0.0, steps=None):
    """A piece of a flight of the screw, from radius r0 (t0 thick) to r1 (t1 thick)."""
    n = steps or max(3, int((a1 - a0) / 0.26))
    rings = []
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        rings.append([tuple(point(a, r, dy + h)) for r, h in ((r0, -t0 / 2), (r1, -t1 / 2), (r1, t1 / 2), (r0, t0 / 2))])
    q.loft(ch, FLAT, rings)


def screw(low, body, small):
    """The auger: gold blades with a gap of fire between each two, a dark cutting edge, ribs on both faces and spokes to the core."""
    pieces = 9
    span = TAU * TURNS / pieces
    for i in range(pieces):
        a0, a1 = span * i + 0.07, span * (i + 1) - 0.07
        helix(low, "Primary", a0 - 0.03, a1 + 0.03, 2.55, 4.5, 2.0, 1.4, steps=6)
        helix(low, "Secondary", a0 + 0.1, a1 - 0.1, 4.3, 4.85, 0.95, 0.7, steps=6)
        # Fire in the break to the next piece.
        if i < pieces - 1:
            helix(body, "Glow", a1 - 0.04, a1 + 0.18, 2.6, 4.2, 1.0, 0.8, steps=2)
        for s in (1, -1):
            helix(body, "Hardware", a0 + 0.3, a1 - 0.3, 3.05, 3.95, 0.34, 0.34, s * 0.9, 4)
            helix(low, "Accent", a0 + 0.5, a1 - 0.5, 3.3, 3.7, 0.24, 0.24, s * 1.12, 3)
            for a in (a0 + 0.14, (a0 + a1) / 2, a1 - 0.14):
                e, t = across(a)
                c = point(a, 4.1, s * 0.77)
                spun(small, "Detail", c - yv(s * 0.1), c + yv(s * 0.22), [(0, 0.24), (0.6, 0.24), (1, 0.15)], 6)
            a = a0 + (a1 - a0) * 0.7
            spun(small, "Detail", point(a, 3.5, s * 0.85), point(a, 3.5, s * 1.3), [(0, 0.3), (0.6, 0.3), (1, 0.2)], 6)
        a = (a0 + a1) / 2
        rod(body, "Hardware", point(a, 1.8), point(a, 3.0), 0.5)
        spun(small, "Accent", point(a, 2.3), point(a, 2.65), [(0, 0.62), (0.5, 0.7), (1, 0.62)], 8)


def stack(low, body, small):
    """The capacitor cells: a stack of broad discs on a burning core, held by four tie rods."""
    spun(low, "Glow", yv(-21.4), yv(-6.0), [(0, 1.7), (1, 1.7)], 12)
    for y in DISCS:
        spun(low, "Secondary", yv(y - 0.8), yv(y + 0.8), [(0, 1.9), (0.2, 2.45), (0.8, 2.45), (1, 1.9)], 12)
        spun(body, "Detail", yv(y - 0.18), yv(y + 0.18), [(0, 2.5), (0.5, 2.68), (1, 2.5)], 12)
        for i in range(8):
            e, t = across(TAU * i / 8)
            small.bolt(face(e * 2.45 + yv(y + 0.42), t, Y, e), 0, 0, 0, 0.17)
    for i in range(4):
        e, t = across(TAU * i / 4 + math.pi / 4)
        rod(body, "Detail", e * 2.6 + yv(-21.6), e * 2.6 + yv(-5.4), 0.24, 6)
        coil(small, "Hardware", e * 2.6 + yv(-21.2), e * 2.6 + yv(-18.8), 0.34, 5, 0.1, 6, 10)
        for y in (-18.2, -15.4, -12.6, -9.8, -7.0):
            spun(low, "Accent", e * 2.6 + yv(y - 0.3), e * 2.6 + yv(y + 0.3), [(0, 0.34), (0.3, 0.46), (0.7, 0.46), (1, 0.34)], 6)


def tail(low, body, small):
    """The end of the screw: its thrust bearing, a toothed wheel and a cap with fire in it."""
    spun(low, "Hardware", yv(-23.3), yv(-21.2), [(0, 2.4), (0.15, 2.8), (0.85, 2.8), (1, 2.2)], 12)
    spun(low, "Accent", yv(-22.7), yv(-21.9), [(0, 3.05), (0.3, 3.25), (0.7, 3.25), (1, 3.05)], 12)
    spun(low, "Primary", yv(-23.8), yv(-23.1), [(0, 1.5), (0.6, 2.1), (1, 2.1)], 8)
    spun(low, "Glow", yv(-24.0), yv(-23.6), [(0, 0.85), (1, 0.85)], 10)
    for i in range(8):
        e, t = across(TAU * i / 8 + 0.2)
        body.slab("Primary", face(e * 3.1 + yv(-22.3), t, Y, e), box(-0.55, -0.65, 0.55, 0.65, 0.2), 0.55, 0.14)
        small.bolt(face(e * 3.66 + yv(-22.3), t, Y, e), 0, 0, 0, 0.22)
        small.bolt(face(e * 1.6 + yv(-23.75), t, -Vector(e), (0, -1, 0)), 0, 0, 0, 0.18)


def drive(low, ring_, body, small):
    """The gearbox that turns the screw and holds both bearings."""
    spun(low, "Hardware", yv(-6.4), yv(-4.4), [(0, 2.2), (0.3, 2.7), (1, 2.7)], 12)
    spun(low, "Accent", yv(-5.6), yv(-5.0), [(0, 3.0), (0.3, 3.2), (0.7, 3.2), (1, 3.0)], 12)
    for i in range(12):
        e, t = across(TAU * i / 12)
        body.slab("Accent", face(e * 3.1 + yv(-5.3), t, Y, e), box(-0.34, -0.4, 0.34, 0.4, 0.08), 0.5, 0.1)
    block(low, "Secondary", -2.45, 2.45, -4.6, 3.0, -2.4, 2.4, 0.5)
    for s in (1, -1):
        side = [(-3.1, -1.9), (-2.3, -2.9), (1.2, -2.9), (2.1, -1.7), (2.1, 1.7), (1.2, 2.9), (-2.3, 2.9), (-3.1, 1.9)]
        plate(low, "Primary", *sorted((s * 2.3, s * 3.05)), side, 0.22)
        for y, z in side:
            small.bolt(on_side(s * 3.05, y * 0.82, z * 0.8, s), 0, 0, 0, 0.22)
        bearing(ring_, small, s)
    for s in (1, -1):
        flip = s < 0
        # Behind the rails only a short lid is left, with a lamp slot.
        cover = [(-4.3, s * 2.2), (-1.5, s * 2.2), (-1.9, s * 3.9), (-3.6, s * 4.25), (-4.3, s * 3.7)]
        plate(low, "Primary", -1.9, 1.9, cover, 0.22, flip)
        block(low, "Hardware", -1.1, 1.1, -3.5, -2.4, *sorted((s * 3.6, s * 4.42)), 0.08)
        block(low, "Glow", -0.75, 0.75, -3.15, -2.75, *sorted((s * 4.3, s * 4.58)), 0.03)
        for x in (-1, 1):
            for y in (-3.5, -2.3):
                small.bolt(on_side(x * 1.9, y, s * 3.0, x), 0, 0, 0, 0.22)
    spun(low, "Glow", yv(2.9), yv(5.2), [(0, 0.75), (0.5, 0.62), (1, 0.1)], 10)
    spun(low, "Hardware", yv(2.5), yv(3.6), [(0, 1.5), (0.7, 1.35), (1, 0.95)], 12)


def outer(y):
    """How far out a rail reaches along the gun: it gets flatter in two steps."""
    return 3.5 if y < 10.0 else 2.9 if y < 17.0 else 2.35


def tine(low, body, small, s):
    """One flat rail: a dark bed, gold armor in broken slabs with fire between them, a steel conductor and green edges."""
    flip = s < 0
    bed = [(-1.2, s * 1.15), (21.5, s * 1.15), (21.5, s * 1.75), (16.6, s * 2.0), (16.6, s * 2.4), (9.6, s * 2.5), (9.6, s * 2.85), (-1.2, s * 2.95)]
    plate(low, "Hardware", -1.65, 1.65, bed, 0.16, flip)
    block(low, "Detail", -1.0, 1.0, 3.6, 21.6, *sorted((s * HALF, s * 1.3)), 0.1)
    y = 4.2
    while y < 21.0:
        block(low, "Copper", -1.3, 1.3, y, y + 0.45, *sorted((s * (HALF + 0.1), s * 1.45)), 0)
        y += 1.25
    for i, (y0, y1) in enumerate(((-1.1, 9.6), (10.5, 16.6), (17.5, 23.9))):
        z = outer(y0 + 0.5)
        w = 2.15 - i * 0.22
        if i < 2:
            top = [(y0, s * (z - 0.9)), (y1 - 0.3, s * (z - 0.9)), (y1 + 0.35, s * (z - 0.35)), (y1 - 0.4, s * z), (y0 + 0.7, s * z), (y0 - 0.3, s * (z - 0.4))]
        else:
            top = [(y0, s * 1.3), (22.6, s * HALF), (23.9, s * 1.05), (21.8, s * z), (y0 + 0.7, s * z), (y0 - 0.3, s * (z - 0.4))]
        plate(low, "Primary", -w, w, top, 0.2, flip)
        ym = (y0 + y1) / 2 - (0.6 if i == 2 else 0)
        # A raised spine with cooling slots.
        ridge = [(y0 + 0.9, s * (z - 0.12)), (ym + 1.9, s * (z - 0.12)), (ym + 1.2, s * (z + 0.5)), (y0 + 1.5, s * (z + 0.5))]
        plate(body, "Secondary", -w * 0.55, w * 0.55, ridge, 0.14, flip)
        # Three black slots, on the far model too. The long first slab has two sets.
        for start in ((y0 + 1.75, y0 + 4.45) if i == 0 else (y0 + 1.75,)):
            for k in range(3):
                y = start + k * 0.85
                block(low, "Hardware", -w * 0.42, w * 0.42, y, y + 0.42, *sorted((s * (z + 0.4), s * (z + 0.68))), 0)
        if i == 0:
            # The long first slab: a slate hatch with a lamp slot and four rivets in front of its grilles.
            hatch = [(6.4, s * (z - 0.1)), (9.15, s * (z - 0.1)), (8.85, s * (z + 0.32)), (6.7, s * (z + 0.32))]
            plate(low, "Secondary", -1.45, 1.45, hatch, 0.1, flip)
            block(low, "Glow", -0.24, 0.24, 7.05, 8.5, *sorted((s * (z + 0.2), s * (z + 0.5))), 0.03)
            for x in (-0.9, 0.9):
                for y in (7.1, 8.45):
                    block(low, "Detail", x - 0.2, x + 0.2, y - 0.2, y + 0.2, *sorted((s * (z + 0.2), s * (z + 0.5))), 0.05)
        for x in (-1, 1):
            # Green edge bars and a bolted cheek with a slit of light.
            plate(body, "Accent", *sorted((x * (w - 0.2), x * (w + 0.22))), [(y0 + 0.6, s * (z - 0.82)), (ym + 1.6, s * (z - 0.82)), (ym + 2.0, s * (z - 0.25)), (y0 + 0.6, s * (z - 0.25))], 0.08, flip)
            for y in (y0 + 1.1, ym, ym + 1.3):
                small.bolt(on_side(x * (w + 0.22), y, s * (z - 0.54), x), 0, 0, 0, 0.19)
            plate(body, "Glow", *sorted((x * 1.5, x * 1.82)), [(y0 + 1.2, s * 1.5), (ym + 0.6, s * 1.55), (ym + 1.4, s * 1.9), (ym - 0.3, s * 1.78)], 0.05, flip)
            for y in (y0 + 0.7, ym + 2.0):
                block(small, "Secondary", *sorted((x * 1.55, x * 1.95)), y - 0.25, y + 0.25, *sorted((s * 1.25, s * (z - 0.85))), 0.08)
        if i < 2:
            plate(body, "Glow", -1.2, 1.2, [(y1 - 0.4, s * 1.5), (y1 + 1.3, s * 1.45), (y1 + 1.0, s * (outer(y1 + 1) - 0.5)), (y1 - 0.1, s * (z - 0.65))], 0.08, flip)


def clamp(low, small, y):
    """A clamp on both flanks that joins the rails across the air: a post, two jaws on the rails and a round lock in the middle."""
    z = outer(y)
    for x in (-1, 1):
        block(low, "Secondary", *sorted((x * 2.0, x * 2.6)), y - 0.5, y + 0.5, -z + 0.35, z - 0.35, 0.14)
        for s in (1, -1):
            block(low, "Accent", *sorted((x * 1.5, x * 2.85)), y - 0.75, y + 0.75, *sorted((s * 1.2, s * (z - 0.45))), 0.2)
            small.bolt(on_side(x * 2.85, y, s * (1.2 + z - 0.45) / 2, x), 0, 0, 0, 0.26)
        for s in (1, -1):
            rod(low, "Detail", (x * 2.3, y, s * 0.4), (x * 2.3, y, s * 1.4), 0.3, 6)
            for h in (0.62, 0.93):
                spun(low, "Detail", (x * 2.3, y, s * (h - 0.1)), (x * 2.3, y, s * (h + 0.1)), [(0, 0.5), (0.5, 0.63), (1, 0.5)], 8)
        spun(low, "Hardware", (x * 2.45, y, 0), (x * 3.05, y, 0), [(0, 0.82), (0.7, 0.8), (1, 0.62)], 10)
        spun(low, "Detail", (x * 3.0, y, 0), (x * 3.3, y, 0), [(0, 0.38), (0.7, 0.38), (1, 0.24)], 6)


def rubble(body):
    """Broken rock that circles the gun, hot on the side where it broke off."""
    spots = [(-18.0, 20, 0.75), (-12.6, 200, 0.75), (-8.0, 320, 0.7), (-15.0, 140, 0.65), (5.5, 20, 0.95), (8.6, 165, 1.1), (12.8, 335, 1.2), (13.6, 130, 0.95), (19.0, 30, 1.0), (19.8, 205, 1.1), (21.6, 320, 0.7), (6.8, 240, 0.8)]
    dice = random.Random(12)
    for y, a, size in spots:
        e, t = across(math.radians(a))
        f = face(e * (3.95 if y > 0 else 4.55) + yv(y), Y, t, e)
        shape = [(-1.35, -0.2), (-0.2, -0.9), (0.45, -0.3), (1.35, -0.05), (0.15, 0.8), (-0.55, 0.3)]
        shape = [(x * size + dice.uniform(-0.18, 0.18), z * size + dice.uniform(-0.12, 0.12)) for x, z in shape]
        if Vector((0, 1, 0)).cross(t).dot(e) < 0:
            shape = [(-x, z) for x, z in shape][::-1]
        deep = 0.35 if y < 0 else 0.9
        prism(body, "Glow", f, [(x * 0.82, z * 0.82) for x, z in shape], -0.25, 0.06)
        body.slab("Secondary", f, shape, deep, deep * 0.35)
        prism(body, "Primary", f @ Matrix.Rotation(0.3, 4, "X"), [(x * 0.45, z * 0.45) for x, z in shape], deep * 0.6, deep + 0.15)


def build():
    b = Remake("CataclysmRailgun3", (10, 48, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    small = b.node("small", soft=0, ornament=True)
    body = b.node("body", soft=0)
    screw(b.node("keepscrew", soft=0), body, small)
    stack(b.node("keepstack", soft=0), body, small)
    tail(b.node("keeptail", soft=0), body, small)
    drive(b.node("keepdrive", soft=0), b.node("keepbearing", soft=0), body, small)
    rails = b.node("keeprails", soft=0)
    for s in (1, -1):
        tine(rails, body, small, s)
    for s in (1, -1):
        for x in (-1, 1):
            path = pipe(body, "Hardware", [(x * 2.0, 2.6, s * 1.9), (x * 2.35, 6.8, s * 2.25), (x * 2.1, 9.9, s * 1.9), (x * 2.25, 13.6, s * 2.05), (x * 1.9, 16.9, s * 1.7), (x * 1.6, 19.6, s * 1.55)], 0.2, 6, 4)
            for k in (3, 6, 10, 14, 18):
                c, d = path[k], (path[k + 1] - path[k - 1]).normalized()
                spun(small, "Accent", c - d * 0.2, c + d * 0.2, [(0, 0.28), (0.3, 0.36), (0.7, 0.36), (1, 0.28)], 8)
    clamps = b.node("keepclamps", soft=0)
    for y in (9.9, 16.9, 4.4):
        clamp(clamps, small, y)
    rubble(body)
    return b
