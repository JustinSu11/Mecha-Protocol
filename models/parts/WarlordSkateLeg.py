"""Warlord skate leg, "Blitz Skate" (Night Raid). A night hussar's leg: an indigo cuisse with gold frogging and a sabretache, a
tall black skating boot laced in gold with a crescent on the knee cop, and under the sole, for a skate blade, a whole cavalry
saber: hilt and knuckle bow behind the heel, the curved blade running forward, its edge glowing indigo.

The knee and the ankle turn around the drums at KNEE and ANKLE. No piece reaches across its drum, so the leg can bend."""

from kit.kit import inset
from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(Primary="#1b1c28", Secondary="#3b33b0", Accent="#e0a82e", Hardware="#101015", Detail="#d3d9e4")
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary", "Hardware"))],
    "Secondary.Thigh": [("thigh", ("Secondary",))],
    "Accent.Thigh": [("thigh", ("Accent", "Detail"))],
    "Primary.Shin": [("shin", ("Primary", "Hardware"))],
    "Secondary.Shin": [("shin", ("Secondary",))],
    "Accent.Shin": [("shin", ("Accent", "Detail"))],
    "Glow.Shin": [("shin", ("Glow",))],
    "Primary.Foot": [("foot", ("Primary", "Hardware", "Secondary"))],
    "Accent.Foot": [("foot", ("Accent",))],
    "Detail.Foot": [("foot", ("Detail",))],
    "Glow.Foot": [("foot", ("Glow",))],
}
GLOW = "#6a58ff"
PLAIN = 9000

KNEE, ANKLE = 2.5, -13.0
Y_ = Vector(Y)


def night(point, _facing):
    """Indigo that runs white-hot toward the point of the saber."""
    hot = max(0, (point.y + 2) / 10) * (0.6 + 0.4 * min(1, flicker(point, 0.7)))
    return (0.36 + 0.5 * hot, 0.28 + 0.55 * hot, 1)


SHADES = {"Glow": night}


def ringed(z, pts, k=1.0):
    return poly_at(z, [(x * k, y * k) for x, y in pts])


def thigh(p):
    hexa = [(-3.2, -3.4), (3.2, -3.4), (4.6, -0.6), (3.4, 3.4), (-3.4, 3.4), (-4.6, -0.6)]
    p.slab("Primary", frame((0, 0, 23.8), X, Y), box(-4.4, -4.0, 4.4, 4.0, 1.4), 1.2, 0.3)
    p.slab("Accent", frame((0, 0, 23.3), X, Y), box(-4.7, -4.3, 4.7, 4.3, 1.5), 0.45, 0.14)
    spun(p, "Hardware", (0, 0, 23.4), (0, 0, 21.4), [(0, 2.6), (1, 3.0)], 28)
    # The cuisse: three lames that swell at the top, each with a gold edge.
    p.loft("Secondary", FLAT, [ringed(z, hexa, k) for z, k in ((15.4, 1.05), (18.0, 1.28), (20.6, 1.18), (22.0, 0.8))])
    p.loft("Secondary", FLAT, [ringed(z, hexa, k) for z, k in ((10.6, 0.86), (12.6, 1.0), (15.2, 0.94))])
    p.loft("Primary", FLAT, [ringed(z, hexa, k) for z, k in ((5.6, 0.62), (8.0, 0.8), (10.4, 0.82))])
    for z, k in ((15.4, 1.02), (10.6, 0.9), (21.2, 0.98)):
        p.loft("Accent", FLAT, [ringed(z - 0.25, hexa, k), ringed(z + 0.25, hexa, k * 1.02)])
    # Hussar frogging: gold cords across the front, each ending in a button.
    for i, z in enumerate((19.6, 17.6, 13.8, 11.8)):
        half = 3.1 - 0.25 * i
        y = 4.15 if z > 15 else 3.55
        pipe(
            p,
            "Accent",
            [
                (-half, y - 0.3, z + 0.5),
                (-half * 0.5, y, z - 0.15),
                (0, y + 0.15, z + 0.2),
                (half * 0.5, y, z - 0.15),
                (half, y - 0.3, z + 0.5),
            ],
            0.24,
            8,
            4,
        )
        for x in (-half, 0, half):
            spun(p, "Detail", (x, y - 0.45, z + 0.45), (x, y + 0.45, z + 0.45), [(0, 0.5), (0.6, 0.45), (1, 0.15)], 10)
    # The sabretache, a hussar's flat satchel, hung on each side by two straps.
    for s in (-1, 1):
        side = frame((s * 4.5, 0, 0), Y_ * s, Z)
        shape = [(-2.6, 14.6), (-3.0, 9.4), (-1.6, 8.6), (0, 6.6), (1.6, 8.6), (3.0, 9.4), (2.6, 14.6)]
        p.slab("Accent", side, shape, 0.6, 0.18)
        p.slab("Secondary", side @ Matrix.Translation((0, 0, 0.5)), inset_pts(shape, 0.55), 0.45, 0.14)
        for k in range(8):  # a gold star on it
            a = TAU * k / 8
            r = 1.6 if k % 2 == 0 else 0.55
            pipe(
                p, "Accent", [(s * 5.65, 0, 11.4), (s * 5.55, math.cos(a) * r, 11.4 + math.sin(a) * r)], lambda t: 0.3 * (1 - 0.7 * t), 8, 1
            )
        for y in (-1.8, 1.8):
            pipe(p, "Primary", [(s * 5.0, y, 14.4), (s * 5.2, y * 1.1, 17.4), (s * 4.4, y * 0.9, 19.6)], 0.28, 8, 3)
            p.bolt(side, y * s, 14.0, 1.0, 0.34, "Detail")
    for s in (-1, 1):  # frame down to the knee
        side = frame((s * 3.6, 0, 0), Y_ * s, Z)
        p.slab("Primary", side, [(s * y, z) for y, z in ((-1.7, 1.2), (1.7, 1.2), (2.6, 6.6), (-2.6, 6.6))][::s], 1.0, 0.28)
        p.bolt(side, 0, 5.0, 1.05, 0.45, "Detail")
    spun(p, "Hardware", (0, 0, 6.2), (0, 0, 3.8), [(0, 2.2), (0.5, 1.6), (1, 1.6)], 20)
    lug(p, (-4.8, 0, KNEE), (4.8, 0, KNEE), 2.2)


def shin(p):
    for s in (-1, 1):
        side = frame((s * 4.9, 0, 0), Y_ * s, Z)
        p.slab("Accent", side, [(s * y, z) for y, z in ((-1.2, -2.2), (1.2, -2.2), (1.6, 2.0), (0, 3.7), (-1.6, 2.0))][::s], 0.6, 0.18)
        spun(p, "Detail", (s * 5.4, 0, KNEE), (s * 5.95, 0, KNEE), [(0, 0.8), (1, 0.5)], 8)
        spun(p, "Primary", (s * 3.6, 0, ANKLE), (s * 4.9, 0, ANKLE), [(0, 1.5), (0.75, 1.5), (1, 1.0)], 18)
        p.bolt(frame((s * 4.9, 0, ANKLE), Y_ * s, Z), 0, 0, 0, 0.55, "Detail")
    boot = [(-2.6, -2.8), (2.6, -2.8), (3.7, -0.4), (2.5, 2.6), (-2.5, 2.6), (-3.7, -0.4)]
    p.loft("Primary", FLAT, [ringed(z, boot, k) for z, k in ((-11.6, 0.75), (-9.0, 0.86), (-4.4, 1.34), (-1.2, 1.25), (-0.4, 0.9))])
    # The turned-down cuff of the boot, indigo with gold rims.
    p.loft("Secondary", FLAT, [ringed(z, boot, k) for z, k in ((-3.6, 1.2), (-0.8, 1.38))])
    for z, k in ((-3.6, 1.24), (-0.8, 1.42)):
        p.loft("Accent", FLAT, [ringed(z - 0.25, boot, k), ringed(z + 0.25, boot, k)])
    # Laces in gold, crossing between steel hooks up the front.
    rows = [(-10.8, 1.95), (-9.0, 2.1), (-7.2, 2.5), (-5.4, 2.85)]
    for (z0, y0), (z1, y1) in zip(rows, rows[1:]):
        for s in (-1, 1):
            pipe(p, "Accent", [(s * 1.5, y0 + 0.25, z0), (-s * 1.5, y1 + 0.25, z1)], 0.22, 6, 1)
    for z, y in rows:
        for x in (-1.6, 1.6):
            spun(p, "Detail", (x, y - 0.4, z), (x, y + 0.5, z), [(0, 0.45), (0.7, 0.55), (1, 0.25)], 10)
    # The knee cop: a pointed plate with a gold rim, and a crescent moon with an indigo stone.
    cop = face((0, 4.0, 0.2), X, Z, (0, 1, 0))
    shape = [(-3.6, 0.0), (-2.0, -2.6), (0, -3.6), (2.0, -2.6), (3.6, 0.0), (2.4, 2.2), (0, 3.6), (-2.4, 2.2)]
    p.slab("Accent", cop, shape, 0.7, 0.2)
    p.slab("Primary", cop @ Matrix.Translation((0, 0, 0.55)), inset_pts(shape, 0.55), 0.55, 0.2)
    moon = [(math.cos(a) * 2.0, 5.35, 0.2 + math.sin(a) * 2.0) for a in [math.radians(40 + 28 * k) for k in range(11)]]
    pipe(p, "Accent", moon, lambda t: 0.08 + 0.55 * math.sin(math.pi * t), 10, 2)
    spun(p, "Glow", (0.2, 5.1, 0.2), (0.2, 5.75, 0.2), [(0, 0.95), (0.5, 0.8), (1, 0.3)], 8)
    # The night raider's cloak: long swept plates that flare out behind and beside the calf.
    for s in (-1, 1):
        for k, (top, far) in enumerate(((-1.6, -7.8), (-4.4, -6.9), (-7.2, -5.6))):
            lean = Vector((s * 0.33, -0.94, 0.0)).normalized()
            fin = frame((s * (3.3 - 0.25 * k), -0.6, top), lean, Z)
            reach = -far - 2.0 + 1.2
            p.slab("Secondary" if k != 1 else "Accent", fin, [(0, 0.2), (reach, 2.0), (reach - 2.0, -0.6), (0, -2.6)], 0.5, 0.15)
            pipe(
                p,
                "Accent" if k != 1 else "Secondary",
                [Vector((s * (3.3 - 0.25 * k), -0.6, top + 0.2)), Vector((s * (3.3 - 0.25 * k), -0.6, top + 2.0)) + lean * reach],
                0.22,
                6,
                1,
            )
    lug(p, (-3.6, 0, ANKLE), (3.6, 0, ANKLE), 1.7)


def inset_pts(shape, d):
    return [(v.x, v.y) for v in inset(shape, d)]


# The saber's blade: (y, height of its back, height of its edge). It curves up to the point, as a sabre and a skate both do.
BLADE = [
    (-4.6, -21.0, -24.2),
    (-2.0, -21.3, -24.7),
    (1.0, -21.4, -24.9),
    (3.6, -20.9, -24.6),
    (5.6, -19.8, -23.5),
    (7.0, -18.3, -21.6),
    (8.0, -16.2, -17.4),
]


def foot(p):
    spun(p, "Primary", (0, 0, -14.4), (0, 0, -16.2), [(0, 1.6), (1, 2.6)], 24)
    # The foot of the boot: heel counter, instep and a rounded toe, on a layered sole.
    cut = lambda w, z, y: [(-w, y, -17.6), (w, y, -17.6), (w, y, z - 0.7), (w * 0.6, y, z), (-w * 0.6, y, z), (-w, y, z - 0.7)]
    p.loft(
        "Primary",
        FLAT,
        [
            cut(2.6, -15.6, -5.4),
            cut(3.4, -14.8, -3.8),
            cut(3.6, -14.8, 0.6),
            cut(3.5, -16.0, 3.4),
            cut(2.9, -16.4, 5.6),
            cut(1.4, -16.9, 6.9),
        ],
    )
    sole = [(-2.8, -5.8), (2.8, -5.8), (4.0, -3.6), (4.0, 3.6), (2.6, 6.4), (0, 7.4), (-2.6, 6.4), (-4.0, 3.6), (-4.0, -3.6)]
    p.slab("Accent", frame((0, 0, -18.0), X, Y), sole, 0.5, 0.15)
    for s in (-1, 1):
        pipe(p, "Accent", [(s * 3.5, -4.2, -16.0), (s * 3.75, 0.4, -15.8), (s * 3.5, 4.0, -16.8), (s * 2.0, 6.4, -17.3)], 0.22, 8, 4)
        for y in (-2.6, 0.2, 3.0):
            spun(p, "Detail", (s * 3.3, y, -16.8), (s * 4.0, y, -16.8), [(0, 0.45), (1, 0.25)], 8)
    # Two stanchions that clamp the back of the saber, as the plates of a skate hold its runner.
    for y in (-3.0, 3.0):
        p.slab("Detail", frame((-1.0, 0, 0), Y, Z), [(y - 0.7, -21.6), (y + 0.7, -21.6), (y + 1.7, -18.0), (y - 1.7, -18.0)], 2.0, 0.3)
        for s in (-1, 1):
            p.bolt(frame((s * 1.0, 0, 0), Y_ * s, Z), y * s, -19.4, 0, 0.55, "Accent")
    # The blade, broad enough to show from the front, with a fuller, a bright ridge and a glowing edge.
    p.loft(
        "Detail",
        FLAT,
        [
            [(-0.45, y, top), (0.45, y, top), (0.95, y, top - 0.55), (0.3, y, low), (-0.3, y, low), (-0.95, y, top - 0.55)]
            for y, top, low in BLADE
        ],
    )
    for s in (-1, 1):
        pipe(p, "Primary", [(s * 0.82, y, top - 0.95) for y, top, _low in BLADE[:-2]], 0.22, 8, 4)
        pipe(p, "Glow", [(s * 0.7, y, low + (top - low) * 0.2) for y, top, low in BLADE], lambda t: 0.3 * (1 - 0.6 * t), 8, 4)
    pipe(p, "Glow", [(0, y, low) for y, _top, low in BLADE], lambda t: 0.28 * (1 - 0.5 * t), 8, 4)
    # The hilt behind the heel: guard, wrapped grip, pommel, knuckle bow and sword knot.
    p.slab(
        "Accent",
        face((0, -5.0, -22.9), X, Z, (0, 1, 0)),
        [(-1.5, -2.0), (1.5, -2.0), (2.4, 0), (1.5, 2.0), (-1.5, 2.0), (-2.4, 0)],
        0.7,
        0.22,
    )
    spun(p, "Primary", (0, -5.1, -22.8), (0, -7.2, -21.6), [(0, 0.95), (0.5, 0.85), (1, 0.8)], 14)
    for k in range(4):
        t = 0.14 + 0.24 * k
        a = Vector((0, -5.1 - 2.1 * t, -22.8 + 1.2 * t))
        spun(p, "Accent", a, a + Vector((0, -0.22, 0.125)), [(0, 0.9), (0.5, 1.08), (1, 0.9)], 14)
    spun(p, "Accent", (0, -7.1, -21.65), (0, -7.95, -21.15), [(0, 0.9), (0.4, 1.15), (1, 0.45)], 14)
    pipe(p, "Accent", [(0, -5.0, -24.6), (0, -6.6, -24.6), (0, -7.8, -23.0), (0, -7.6, -21.4)], 0.34, 10, 5)
    for x in (-0.6, 0, 0.6):
        pipe(p, "Secondary", [(0, -7.5, -21.6), (x * 1.6, -7.8, -22.8), (x * 2.2, -7.7, -24.4)], lambda t: 0.16 + 0.22 * t, 6, 4)


def build():
    b = Remake("WarlordSkateLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.45, 0.3), Secondary=(0.5, 0.35), Accent=(0.9, 0.28), Hardware=(0.3, 0.6), Detail=(0.95, 0.2))
    thigh(b.node("thigh"))
    shin(b.node("shin"))
    foot(b.node("foot"))
    return b
