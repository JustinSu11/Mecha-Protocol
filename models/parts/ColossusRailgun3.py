"""Four Towers: a railgun fed by four square towers of capacitors behind the hub, with one thick beam on each side of the gap.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.ColossusRailgun import made
from parts.WarlordRailgun import MESHES, bar, bearing, block, bolt, drum, hose, plate, ribs, rod, vent

GRADE = "Colossus"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#806634",  # old bronze
    "Secondary": "#ddd2b4",  # ivory ceramic
    "Accent": "#e3ae2e",  # gold
    "Gold": "#f0c553",
    "Hardware": "#191816",
    "Detail": "#8d877a",
}
GLOW = "#ff7a1a"
PLAIN = 9000
V = Vector

# The middle of each tower along the gun, and half of how long it is.
TOWERS, HALF = (-20.3, -10.9), 2.8


def tower(k, o, x, y):
    """One square tower: three cells stacked between two layers of light, in a cage of four posts, with terminals on both ends."""
    cx = x * 2.75
    for z0, z1, ch in ((-4.1, -2.25, "Primary"), (-1.3, 1.3, "Hardware"), (2.25, 4.1, "Primary")):
        block(k, ch, cx - 1.75, cx + 1.75, y - HALF, y + HALF, z0, z1, 0.55)
    # The light between the cells sits back from their faces.
    block(k, "Glow", cx - 1.4, cx + 1.4, y - HALF + 0.35, y + HALF - 0.35, -2.4, 2.4, 0.3)
    for dx in (-1, 1):
        for dy in (-1, 1):
            px, py = cx + dx * 1.45, y + dy * (HALF - 0.3)
            block(k, "Detail", px - 0.28, px + 0.28, py - 0.28, py + 0.28, -4.2, 4.2, 0.12)
    for s in (-1, 1):
        Z_ = lambda v: s * v
        # The lid, and two big ribbed insulators that stand on it.
        block(k, "Accent", cx - 1.6, cx + 1.6, y - HALF + 0.25, y + HALF - 0.25, Z_(4.0), Z_(4.3), 0.4)
        for dy in (-1.4, 1.4):
            for r, z0, z1 in ((1.05, 4.25, 4.5), (0.82, 4.55, 4.75)):
                rod(k, "Secondary", (cx, y + dy, Z_(z0)), (cx, y + dy, Z_(z1)), r, 8)
            rod(k, "Hardware", (cx, y + dy, Z_(4.4)), (cx, y + dy, Z_(5.0)), 0.4, 5)
        # Three upright canisters on the outer face of each cell.
        for dy in (-1.4, 0, 1.4):
            drum(k, "Secondary", (x * 4.4, y + dy, Z_(2.35)), (x * 4.4, y + dy, Z_(3.95)), 0.56, 8, 0.12)
            rod(k, "Hardware", (x * 4.4, y + dy, Z_(2.95)), (x * 4.4, y + dy, Z_(3.35)), 0.62, 7)
        # Slats on the two ends.
        for e in (-1, 1):
            for z in (2.7, 3.25, 3.8):
                block(k, "Hardware", cx - 0.95, cx + 0.95, y + e * (HALF - 0.1), y + e * (HALF + 0.14), Z_(z - 0.17), Z_(z + 0.17))
    # The middle cell: a gold band with a round meter on the outer face.
    block(k, "Accent", x * 4.35, x * 4.68, y - 2.1, y + 2.1, -0.95, 0.95, 0.12)
    drum(k, "Hardware", (x * 4.5, y, 0), (x * 4.86, y, 0), 0.8, 10, 0.1)
    drum(k, "Glow", (x * 4.75, y, 0), (x * 4.94, y, 0), 0.42, 8, 0.05)
    for dy in (-1.6, 1.6):
        bolt(o, (x * 4.66, y + dy, 0), (x, 0, 0), 0.24)


def end_cap(k, o):
    """Between the back towers: a gold framed plate with a lit core in a black ring, and a bus bar to each tower."""
    block(k, "Primary", -2.3, 2.3, -23.45, -22.9, -2.3, 2.3, 0.5)
    for s in (-1, 1):
        block(k, "Accent", -2.0, 2.0, -23.65, -23.3, s * 1.95, s * 2.55)
        block(k, "Accent", s * 1.95, s * 2.55, -23.65, -23.3, -1.95, 1.95)
    hoop(k, "Hardware", -23.85, -23.35, 0.95, 1.75, 0, 10)
    rod(k, "Glow", (0, -23.97, 0), (0, -23.4, 0), 0.9, 10)
    for x in (-1, 1):
        for z in (-1, 1):
            a, b = V((x * 0.95, -23.45, z * 0.95)), V((x * 2.6, -23.4, z * 3.0))
            rod(k, "Hardware", a, b, 0.36, 6)
            rod(k, "Accent", a.lerp(b, 0.35), a.lerp(b, 0.55), 0.52, 6)
            block(k, "Accent", x * 2.1, x * 3.1, -23.75, -22.85, z * 2.55, z * 3.45)
            bolt(o, (x * 2.6, -23.7, z * 3.0), (0, -1, 0), 0.24)
            bolt(o, (x * 2.25, -23.7, z * 0.9), (0, -1, 0), 0.2, "Accent")


def breech(k, o):
    bar(k, "Hardware", [(y, 0, 0, 1.25, 2.0) for y in (-23.4, -4.4)])
    for y in TOWERS:
        for x in (-1, 1):
            tower(k, o, x, y)
    # Gold bus bars that tie tower to tower over the gap between them, on every side.
    y0, y1 = TOWERS[0] + HALF - 0.2, TOWERS[1] - HALF + 0.2
    for s in (-1, 1):
        block(k, "Hardware", -1.6, 1.6, (y0 + y1) / 2 - 0.55, (y0 + y1) / 2 + 0.55, s * 1.9, s * 2.9, 0.25)
        for x in (-1, 1):
            block(k, "Accent", x * 3.9, x * 4.4, y0, y1, s * 0.6, s * 1.2, 0.1)
    for x in (-1, 1):
        block(k, "Primary", x * 1.0, x * 2.6, (y0 + y1) / 2 - 0.6, (y0 + y1) / 2 + 0.6, -1.7, 1.7, 0.2)
        for z in (-1.0, 1.0):
            bolt(o, (x * 2.6, (y0 + y1) / 2, z), (x, 0, 0), 0.3, "Accent")
    end_cap(k, o)
    # Between the last towers and the hub: springs that take the kick.
    for x in (-1, 1):
        for z in (-1.5, 1.5):
            ribs(k, o, (x * 2.2, -8.2, z), (x * 2.2, -5.0, z), 0.82, 3, "Accent")


def yoke(k, o):
    block(k, "Hardware", -2.0, 2.0, -5.4, 1.5, -2.6, 2.6, 0.4)
    for s in (-1, 1):
        Z_ = lambda v: s * v
        block(k, "Primary", -2.9, 2.9, -4.2, 0.9, Z_(2.4), Z_(4.3), 0.8)
        block(k, "Secondary", -1.6, 1.6, -2.8, 0.3, Z_(4.15), Z_(4.65), 0.3)
        for y in (-2.2, -1.25, -0.3):
            block(k, "Hardware", -1.15, 1.15, y - 0.3, y + 0.3, Z_(4.55), Z_(4.8))
        # A strap over the top and down both sides.
        block(k, "Hardware", -3.15, 3.15, -3.85, -3.15, Z_(4.15), Z_(4.62))
        for x in (-1, 1):
            block(k, "Hardware", x * 2.75, x * 3.15, -3.85, -3.15, Z_(2.5), Z_(4.3))
            bolt(o, (x * 3.15, -3.5, Z_(3.3)), (x, 0, 0), 0.24, "Accent")
            bolt(o, (x * 2.3, -3.5, Z_(4.62)), (0, 0, s), 0.24, "Accent")
            # Stepped plates above the bearing: a gold rim, a bronze plate on it and a black hatch on that.
            block(k, "Accent", x * 2.8, x * 3.12, -2.95, 0.45, Z_(2.65), Z_(4.05))
            block(k, "Primary", x * 3.0, x * 3.34, -2.65, 0.15, Z_(2.9), Z_(3.8))
            block(k, "Hardware", x * 3.2, x * 3.52, -1.95, -0.55, Z_(3.1), Z_(3.6))
            for y in (-2.35, -0.15):
                bolt(o, (x * 3.34, y, Z_(3.35)), (x, 0, 0), 0.2, "Accent")
            # A black inset with three ribs on the slope before it.
            slope = [(0.45, 2.45), (1.8, 1.55), (2.02, 1.88), (0.67, 2.78)]
            plate(k, "Hardware", [(y, Z_(z)) for y, z in slope], x * 1.5, x * 2.65, 0)
            for t in (0.18, 0.5, 0.82):
                y, z = 0.6 + 1.35 * t, 2.68 - 0.9 * t
                rib = [(y - 0.17, z - 0.02), (y + 0.09, z - 0.2), (y + 0.26, z + 0.06), (y, z + 0.24)]
                plate(k, "Accent", [(u, Z_(v)) for u, v in rib], x * 1.7, x * 2.8, 0)
    for x in (-1, 1):
        plate(k, "Primary", [(-5.4, -1.8), (-4.4, -2.7), (0.2, -2.7), (2.0, -1.5), (2.0, 1.5), (0.2, 2.7), (-4.4, 2.7), (-5.4, 1.8)], x * 1.9, x * 2.8)
        for y, z in ((-4.6, 1.7), (-4.6, -1.7), (1.4, 1.5), (1.4, -1.5)):
            bolt(o, (x * 2.8, y, z), (x, 0, 0), 0.24, "Accent")
        block(k, "Glow", x * 2.7, x * 3.0, -4.3, -3.2, -0.9, 0.9)
        bearing(k, o, x, 2.4, rim="Accent", cap="Secondary")


def beam(k, o, s):
    """One thick square beam on its side of the gap, in three armored lengths, with the conductor and its light below."""
    Z_ = lambda v: s * v
    bar(k, "Hardware", [(y, 0, Z_(1.15), 1.2, 0.35) for y in (0.9, 19.6)])
    bar(k, "Glow", [(y, 0, Z_(1.55), 0.85, 0.16) for y in (1.8, 19.0)])
    bar(k, "Hardware", [(y, 0, Z_(2.65), 1.5, 1.2) for y in (0.9, 19.6)])
    for i in range(7):
        y = 3.6 + i * 2.3
        for x in (-1, 1):
            block(k, "Accent", x * 1.0, x * 1.48, y, y + 0.7, Z_(0.9), Z_(1.45))
    for y0, y1 in ((1.9, 6.4), (8.6, 12.4), (14.6, 18.0)):
        # Armor over the top and down both flanks, with a gap that shows the light.
        block(k, "Primary", -2.2, 2.2, y0, y1, Z_(3.45), Z_(4.5), 0.5)
        block(k, "Secondary", -1.1, 1.1, y0 + 0.6, y1 - 0.6, Z_(4.4), Z_(4.8), 0.25)
        for x in (-1, 1):
            pts = [(y0, 1.95), (y0 + 0.5, 1.7), (y1 - 0.5, 1.7), (y1, 1.95), (y1, 3.6), (y0, 3.6)]
            plate(k, "Primary", [(y, Z_(z)) for y, z in pts], x * 1.4, x * 2.35)
            block(k, "Hardware", x * 2.25, x * 2.55, y0 + 0.6, y1 - 0.6, Z_(2.2), Z_(3.15), 0.1)
            block(k, "Glow", x * 2.45, x * 2.66, y0 + 1.0, y1 - 1.0, Z_(2.45), Z_(2.9))
            for y in (y0 + 0.35, y1 - 0.35):
                bolt(o, (x * 2.35, y, Z_(2.7)), (x, 0, 0), 0.24, "Accent")
            for y in (y0 + 0.8, y1 - 0.8):
                bolt(o, (x * 1.6, y, Z_(4.5)), (0, 0, s), 0.22)
        for y in (y0 + 1.2, y1 - 1.2):
            bolt(o, (0, y, Z_(4.72)), (0, 0, s), 0.2, "Accent")
    jaw(k, o, s)


def jaw(k, o, s):
    """The gold jaw: a thick wedge that comes to a point at the gap, on a black collar."""
    Z_ = lambda v: s * v
    block(k, "Hardware", -2.5, 2.5, 18.2, 19.4, Z_(0.8), Z_(4.75), 0.4)
    # Three plates that lap over each other like a beak's scales, on a black core that shows in the seams.
    shape = ((19.3, 2.3, 4.95), (20.6, 2.3, 4.65), (22.5, 1.7, 3.4), (23.97, 0.6, 1.45))

    def at(y):
        for (y0, w0, h0), (y1, w1, h1) in zip(shape, shape[1:]):
            if y <= y1:
                t = (y - y0) / (y1 - y0)
                return w0 + (w1 - w0) * t, h0 + (h1 - h0) * t
        return shape[-1][1:]

    def ring(y, z0, less):
        w, z1 = at(y)
        w, z1 = w - less, z1 - less
        c = w * 0.32
        h = min(c, (z1 - z0) * 0.3)
        return [(x, y, Z_(z)) for x, z in ((-w + c, z0), (w - c, z0), (w, z0 + h), (w, z1 - h), (w - c, z1), (-w + c, z1), (-w, z1 - h), (-w, z0 + h))]

    k.loft("Hardware", FLAT, [ring(y, 1.1, 0.35) for y in (19.3, 20.6, 22.5, 23.5)])
    for y0, y1 in ((19.3, 20.85), (21.1, 22.45), (22.7, 23.97)):
        mid = [y for y, _, _ in shape if y0 < y < y1]
        k.loft("Accent", FLAT, [ring(y0, 0.85, 0.16)] + [ring(y, 0.85, 0.08) for y in mid] + [ring(y1, 0.85, 0.0)])
    # An ivory ridge along the top, one length on each plate.
    for y0, y1 in ((19.45, 20.7), (21.2, 22.35), (22.75, 23.5)):
        bar(k, "Secondary", [(y, 0, Z_(min(at(y)[1] + 0.08, 4.76)), 0.6, 0.22) for y in (y0, y1)], [(-1, -1), (1, -1), (0.6, 1), (-0.6, 1)])
    for x in (-1, 1):
        # The cheek: a black pointed vent with three lit slats and a bolt in each corner.
        vent_ = [(19.5, 1.25), (20.9, 1.25), (21.8, 2.3), (20.9, 3.55), (19.5, 3.55)]
        plate(k, "Hardware", [(y, Z_(z)) for y, z in vent_], x * 1.9, x * 2.48, 0)
        for z, long in ((1.8, 20.95), (2.4, 21.3), (3.0, 20.95)):
            block(k, "Glow", x * 2.35, x * 2.65, 19.95, long, Z_(z - 0.15), Z_(z + 0.15))
        for y, z in ((19.7, 1.55), (19.7, 3.25)):
            bolt(o, (x * 2.48, y, Z_(z)), (x, 0, 0), 0.24, "Accent")
    block(k, "Glow", -0.8, 0.8, 20.2, 23.0, Z_(0.66), Z_(1.0))


def clamp(k, o, y):
    for x in (-1, 1):
        block(k, "Hardware", x * 2.1, x * 2.75, y - 0.55, y + 0.55, -4.0, 4.0, 0.16)
        block(k, "Accent", x * 2.55, x * 3.05, y - 0.72, y + 0.72, -1.5, 1.5, 0.18)
        for z in (-2.8, 2.8):
            rod(k, "Secondary", (x * 2.6, y, z), (x * 3.05, y, z), 0.55, 6)
        for z in (-0.8, 0.8):
            bolt(o, (x * 3.05, y, z), (x, 0, 0), 0.3)
    for s in (-1, 1):
        block(k, "Hardware", -2.7, 2.7, y - 0.55, y + 0.55, s * 3.9, s * 4.65, 0.16)
        for x in (-1.7, 1.7):
            bolt(o, (x, y, s * 4.65), (0, 0, s), 0.24, "Accent")


def build():
    b, k, o = made("ColossusRailgun3", PAINTS)
    breech(k, o)
    yoke(k, o)
    for s in (1, -1):
        beam(k, o, s)
    for y in (7.5, 13.5, 18.75):
        clamp(k, o, y)
    return b
