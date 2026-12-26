"""Fire Cage: a shotgun with three thin barrels in an open cage that spins, fed from a drum of shells underneath.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.CataclysmScattergun import V, band, bearing, block, flank, hose, rod, shards, shell

GRADE = "Cataclysm"
MUZZLE = (0, 11.9, 1.6)
PAINTS = {
    "Primary": "#a3214f",
    "Secondary": "#eadfc4",
    "Red": "#e2461f",
    "Accent": "#e79420",
    "Gold": "#f0bc42",
    "Hardware": "#1b1a23",
    "Detail": "#b4bac6",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Red"))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff8a1e"
PLAIN = 9000

AXIS = 1.6
HOOPS = (1.8, 5.4, 9.0)


def at(a, r, y):
    """A point around the axis of the barrels."""
    return V(math.cos(a) * r, y, AXIS + math.sin(a) * r)


def barrels(p, mouth, small):
    for i in range(3):
        a = TAU * i / 3 + math.pi / 2
        c = at(a, 1.6, 0)
        o = lambda y: V(c.x, y, c.z)
        mouth.turned("Hardware", o(-0.5), o(11.92), [(0, 0.92), (1, 0.92), (1, 0.66), (0.86, 0.64), (0.86, 0.05)], 10)
        band(mouth, "Gold", 10.95, 11.78, 0.85, 1.22, c.x, c.z, 8)
        band(mouth, "Glow", 10.6, 10.96, 0.85, 1.05, c.x, c.z, 8, 0.03)
        band(mouth, "Detail", 7.2, 7.9, 0.85, 1.12, c.x, c.z, 8)
        band(p, "Accent", 3.0, 3.7, 0.85, 1.12, c.x, c.z, 10)
    # The spindle: a core of light between the three barrels, half covered by gold collars.
    mouth.turned("Glow", (0, 1.0, AXIS), (0, 10.6, AXIS), [(0, 0.55), (1, 0.55)], 8)
    for y in (3.0, 4.9, 7.3, 8.9):
        band(mouth, "Gold", y, y + 0.55, 0.3, 0.92, 0, AXIS, 8)


def cage(p, body, small):
    """Three hoops with teeth, and six twisted bars from one to the next. It is open, so the barrels show."""
    for k, y in enumerate(HOOPS):
        band(body, "Primary", y - 0.4, y + 0.4, 2.75, 3.25, 0, AXIS, 12, 0.14)
        band(body, "Gold", y - 0.15, y + 0.15, 3.18, 3.42, 0, AXIS, 12, 0.05)
        for i in range(3):
            a = TAU * i / 3 + math.pi / 2
            # A spoke from the hoop to each barrel.
            body.slab("Hardware", face(at(a, 2.35, y - 0.24), across(a)[1], across(a)[0], (0, -1, 0)), box(-0.38, -0.55, 0.38, 0.6, 0.1), 0.48, 0.08)
        for i in range(6):
            a = TAU * i / 6 + 0.25 * k
            e, t = across(a)
            small.bolt(face(at(a, 3.42, y), t, Y, e), 0, 0, 0, 0.17)
    for i in range(6):
        a0 = TAU * i / 6 + TAU / 12
        for y0, y1 in ((HOOPS[0], HOOPS[1]), (HOOPS[1], HOOPS[2])):
            turn = 0.75 * (y0 - HOOPS[0]) / 7.2
            rings = []
            for n in range(4):
                q = n / 3
                a = a0 + turn + 0.75 * q * (y1 - y0) / 7.2
                y = y0 + (y1 - y0) * q
                rings.append([tuple(at(a + da, r, y)) for da, r in ((-0.075, 2.82), (0.075, 2.82), (0.075, 3.18), (-0.075, 3.18))])
            body.loft("Gold" if i % 2 else "Secondary", FLAT, rings)
            if i % 2:
                continue
            q = 0.5
            a = a0 + turn + 0.75 * q * (y1 - y0) / 7.2
            e, t = across(a)
            p.slab("Primary", face(at(a, 3.12, (y0 + y1) / 2), t, Y, e), box(-0.42, -0.55, 0.42, 0.55, 0.16), 0.34, 0.1)
            small.bolt(face(at(a, 3.47, (y0 + y1) / 2), t, Y, e), 0, 0, 0, 0.15)


def receiver(p, body, plates, small):
    """The flat-sided breech: broken crimson armor over a black core with light in the cracks."""
    core = [(-10.6, -0.9), (-9.4, -1.6), (0.2, -1.6), (1.1, -0.4), (1.1, 3.9), (0.2, 4.5), (-9.0, 4.5), (-10.6, 3.2)]
    for s in (1, -1):
        flank(body, "Hardware", 0, s, core, 1.75, 0.2)
        flank(plates, "Glow", 1.7, s, [(-8.4, 0.3), (-1.2, 1.0), (-1.2, 3.0), (-8.4, 2.5)], 0.2, 0.03)
        upper = [(-10.45, 2.3), (-7.6, 1.9), (-6.6, 2.9), (-5.2, 1.7), (-3.8, 2.8), (-2.4, 2.0), (0.95, 2.6), (0.95, 3.8), (0.15, 4.35), (-8.9, 4.35), (-10.45, 3.15)]
        lower = [(-10.45, -0.75), (-9.3, -1.45), (0.15, -1.45), (0.95, -0.4), (0.95, 1.9), (-2.0, 1.25), (-3.4, 2.1), (-5.0, 1.1), (-6.4, 1.9), (-7.8, 1.25), (-10.45, 1.5)]
        flank(plates, "Primary", 1.75, s, upper, 0.6, 0.18)
        flank(plates, "Primary", 1.75, s, lower, 0.6, 0.18)
        # The ejection port with a shell, and a hatch.
        flank(plates, "Hardware", 2.28, s, [(-9.8, -0.75), (-6.6, -0.75), (-6.6, 0.45), (-9.8, 0.45)], 0.2, 0.06)
        shell(plates, V(s * 2.55, -9.6, -0.15), V(s * 2.55, -6.8, -0.15), 0.42, 8, "Red")
        flank(p, "Secondary", 2.28, s, [(-9.9, 2.7), (-7.4, 2.7), (-7.9, 3.85), (-9.2, 3.85), (-9.9, 3.3)], 0.26, 0.08)
        flank(p, "Gold", 2.28, s, [(-5.4, -1.15), (-2.3, -1.15), (-2.7, -0.2), (-5.0, -0.2)], 0.26, 0.08)
        flank(p, "Secondary", 2.28, s, [(-6.4, 3.3), (-2.8, 3.3), (-2.8, 3.95), (-6.4, 3.95)], 0.26, 0.08)
        for k in range(3):
            flank(p, "Hardware", 2.5, s, [(-6.1 + k * 1.15, 3.42), (-5.4 + k * 1.15, 3.42), (-5.4 + k * 1.15, 3.83), (-6.1 + k * 1.15, 3.83)], 0.12, 0.02)
        for y, z in ((-10.0, 3.5), (-8.6, 4.0), (-1.9, 3.8), (0.4, 3.3), (0.4, -0.3), (-10.0, 1.7), (-6.2, -1.0), (-1.6, -1.0)):
            small.bolt(frame((s * 2.36, y, z), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.19)
    # The roof: three armor blocks with vents and light between them.
    for i, (y0, y1) in enumerate(((-8.8, -6.4), (-5.8, -3.4), (-2.8, -0.1))):
        block(plates, "Primary", -1.55, 1.55, y0, y1, 4.4, 4.98, 0.2)
        p.vent(frame((0, (y0 + y1) / 2, 4.98), X, Y), 2.0, 1.4, 3, "Hardware")
        for x in (-1.25, 1.25):
            for y in (y0 + 0.4, y1 - 0.4):
                small.bolt(frame((x, y, 4.98), X, Y), 0, 0, 0, 0.16)
    for y in (-6.1, -3.1):
        block(p, "Glow", -1.2, 1.2, y - 0.2, y + 0.2, 4.4, 4.75, 0.05)
    # The floor in front of the drum and behind it.
    for y0, y1 in ((-10.0, -9.0), (-2.9, -0.4)):
        block(plates, "Primary", -1.5, 1.5, y0, y1, -2.1, -1.5, 0.2)
        for x in (-1.0, 1.0):
            small.bolt(frame((x, (y0 + y1) / 2, -2.1), X, (0, -1, 0)), 0, 0, 0, 0.18)


def drum(p, body, small):
    """The drum of shells underneath: eleven shells that stand between two plates, around a core of light."""
    c = V(0, -5.9, 0)
    z = lambda h: V(c.x, c.y, h)
    body.turned("Glow", z(-4.6), z(-1.9), [(0, 1.35), (1, 1.35)], 12)
    for h0, h1 in ((-4.9, -4.35), (-2.05, -1.4)):
        body.turned("Hardware", z(h0), z(h1), [(0, 2.75), (0.25, 2.95), (0.75, 2.95), (1, 2.75)], 14)
        body.turned("Gold", z(h0 + 0.18), z(h1 - 0.18), [(0, 2.9), (0, 3.12), (1, 3.12), (1, 2.9), (0, 2.9)], 14)
    for i in range(10):
        a = TAU * i / 10
        e = V(math.cos(a), math.sin(a), 0)
        shell(body, z(-1.95) + e * 2.28, z(-4.45) + e * 2.28, 0.6, 8, "Red")
    for i in range(3):
        a = TAU * i / 3 + 0.4
        e = V(math.cos(a), math.sin(a), 0)
        rod(p, "Detail", z(-4.5) + e * 2.98, z(-1.9) + e * 2.98, 0.2, 6)
    body.turned("Detail", z(-5.0), z(-4.8), [(0, 1.1), (1, 1.4)], 10)
    for i in range(6):
        a = TAU * i / 6
        small.bolt(frame((c.x + math.cos(a) * 2.1, c.y + math.sin(a) * 2.1, -5.0), X, (0, -1, 0)), 0, 0, 0, 0.17)
    # The throat that lifts the shells into the breech.
    block(body, "Hardware", -1.2, 1.2, -7.4, -4.4, -1.6, -1.2, 0.1)


def motor(p, mech, small):
    """The back: the motor that spins the cage, with cooling ribs and a ring of light."""
    band(mech, "Hardware", -11.3, -10.4, 0.05, 2.1, 0, AXIS)
    band(mech, "Glow", -10.95, -10.75, 1.9, 2.22, 0, AXIS, 12, 0.03)
    band(mech, "Primary", -11.75, -11.2, 0.05, 2.35, 0, AXIS)
    band(mech, "Gold", -11.99, -11.7, 0.05, 1.25, 0, AXIS)
    for i in range(8):
        e, t = across(TAU * i / 8)
        mech.slab("Primary", face(e * 2.35 + V(0, -11.0, AXIS), t, Y, e), box(-0.3, -0.75, 0.3, 0.75, 0.12), 0.38, 0.1)
        small.bolt(face(e * 1.75 + V(0, -11.75, AXIS), X, Z, (0, -1, 0)), 0, 0, 0, 0.18)
    for x in (-1, 1):
        hose(p, "Hardware", [V(x * 1.2, -10.9, -0.4), V(x * 1.9, -11.5, -1.9), V(x * 1.7, -9.9, -2.8), V(x * 1.0, -8.3, -2.0)], 0.26)


def under(p, mech, small):
    """The drive shaft under the cage, from the breech to the first two hoops."""
    mech.turned("Hardware", (0, 0.6, -2.3), (0, 6.4, -2.3), [(0, 0.45), (1, 0.45)], 8)
    for y0, y1, r in ((0.8, 1.6, 0.75), (3.6, 4.3, 0.68), (5.7, 6.5, 0.75)):
        band(mech, "Gold", y0, y1, 0.05, r, 0, -2.3, 10)
    for y in (1.9, 6.1):
        block(mech, "Primary", -0.45, 0.45, y - 0.3, y + 0.3, -2.3, -1.6, 0.1)
    block(mech, "Hardware", -0.7, 0.7, -0.6, 1.1, -2.6, -1.4, 0.15)
    for s in (1, -1):
        hose(p, "Detail", [V(s * 0.6, 0.5, -2.45), V(s * 1.55, -0.6, -3.2), V(s * 2.2, -2.3, -3.1), V(s * 2.4, -4.3, -1.6)], 0.2)


def storm(q):
    spots = [
        (3.6, 4, 5.3, 1.0), (3.6, 176, 5.3, 1.0), (7.4, -32, 5.1, 1.05), (7.4, 212, 5.1, 1.05), (3.4, -58, 5.3, 0.9), (3.4, 238, 5.3, 0.9), (7.2, 36, 4.7, 0.75), (7.2, 144, 4.7, 0.75), 
    ]
    shards(q, spots, AXIS, 4, ("Gold", "Secondary"))


def build():
    b = Remake("CataclysmScattergun2", (12, 24, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    small = b.node("small", soft=0, ornament=True)
    barrels(p, b.node("keepmouth", soft=0), small)
    cage(p, b.node("keepcage", soft=0), small)
    receiver(p, b.node("keepbody", soft=0), b.node("keepplates", soft=0), small)
    drum(p, b.node("keepdrum", soft=0), small)
    hubs = b.node("keephubs", soft=0)
    for s in (1, -1):
        bearing(hubs, small, s, 2.2, rim="Secondary")
    motor(p, b.node("keepmotor", soft=0), small)
    under(p, b.node("keepshaft", soft=0), small)
    storm(b.node("keepstorm", soft=0))
    return b
