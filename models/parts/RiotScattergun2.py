"""Pan Breaker: a riot shotgun with a flat pan of shells on top of a slim finned barrel and tube ram bars beside it.

References on the sheet: World of Guns https://store.steampowered.com/app/262410 , shell saddle photo by Mesa Tactical (CC BY),
pierced heat shield photo by Laineema (CC BY). y is forward."""

from kit.remake import *  # noqa: F403
from kit.tier_riot import COL, LOOK, edge
from parts.RiotScattergun import ball, barrel, bearings, block, bolt, bore, guard, plate, rear, shell, tbar

GRADE = "Riot"
MUZZLE = (0, 11.9, 0.4)
PAINTS = dict(COL)
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
MESHES = {c: [("*", (c,))] for c in CH}
PLAIN = 9000


def build():
    b = Remake("RiotScattergun2", (12, 24, 10), PAINTS, MESHES)
    b.shine = dict(**LOOK)
    k = b.node("keep", soft=0)
    z = 0.4

    # ---- receiver: a white armored box in a black frame, with a dark vented plate on each flank
    block(k, "Secondary", 2.05, -11.2, -2.0, -1.9, 1.9, 0.6)
    for y in (-11.1, -6.7, -2.4):
        block(k, "Hardware", 2.28, y - 0.3, y + 0.35, -2.1, 2.1, 0.7)
    rear(k, 1.8, -1.7, 1.7)
    for s in (-1, 1):
        fr = face((s * 2.1, -8.9, -0.2), Y, Z, (s, 0, 0))
        plate(k, fr, 3.3, 2.9, "Primary", "Secondary", 0.4, False, True)
        # the ejection port and its flap, and the lever that turns the pan
        fr = face((s * 2.1, -4.55, -0.2), Y, Z, (s, 0, 0))
        k.slab("Primary", fr, box(-1.6, -1.45, 1.6, 1.45, 0.4), 0.3, 0.08)
        k.slab("Detail", fr @ Matrix.Translation((0, -0.15, 0.3)), box(-1.1, -0.65, 1.1, 0.65, 0.3), 0.2, 0.05)
        edge(k, fr @ Matrix.Translation((0, 0.9, 0.33)), 2.7, 0.55)
        for x in (-1.2, 1.2):
            k.bolt(fr, x, -1.05, 0.3, 0.24, "Detail")
        ball(k, "Accent", (s * 2.5, -3.6, -0.35), (s * 3.45, -3.6, -0.35), 0.38, 10)

    # ---- belly: a mesh guard over the feed gears
    under = face((0, -6.7, -2.05), Y, X, (0, 0, -1))
    k.slab("Primary", under, box(-3.9, -1.55, 3.9, 1.55, 0.5), 0.2, 0.06)
    for x in (-2.3, 0.0, 2.3):
        ball(k, "Detail", (-1.15, -6.7 + x, -2.4), (1.15, -6.7 + x, -2.4), 0.55, 10)
    guard(k, under, 6.6, 2.7, 1.05, 6)

    # ---- the joint block and the bearings
    block(k, "Hardware", 2.1, -2.0, 1.6, -2.0, 1.9, 0.8)
    for y in (-1.7, 1.3):
        block(k, "Detail", 2.25, y - 0.18, y + 0.18, -2.15, 2.05, 0.85)
    for y in (-0.9, 0.5):
        ball(k, "Accent", (-1.2, y, 1.9), (1.2, y, 1.9), 0.34, 8)
    bearings(k)

    # ---- barrel: black cooling fins with a white one in three, held between two clamps
    barrel(k, 1.0, 11.6, z, 0.95)
    for i in range(10):
        y = 1.9 + i * 0.6
        white = i in (0, 9)
        ball(k, "Accent" if white else ("Secondary" if i % 3 == 0 else "Primary"), (0, y, z), (0, y + 0.3, z), 1.85 if white else 1.65, 14, 0.07)
    for y in (1.55, 7.9):
        ball(k, "Hardware", (0, y - 0.25, z), (0, y + 0.3, z), 1.95, 14, 0.12)
    ball(k, "Hardware", (0, 9.9, z), (0, 11.6, z), 1.35, 14, 0.2)
    ball(k, "Accent", (0, 10.45, z), (0, 10.95, z), 1.48, 14, 0.06)
    bore(k, z, 1.28)

    # ---- tube magazine below, with bands, held to the barrel
    ball(k, "Hardware", (0, 1.4, -1.9), (0, 9.0, -1.9), 0.62, 10)
    for y in (2.6, 4.8, 7.0):
        ball(k, "Detail", (0, y, -1.9), (0, y + 0.45, -1.9), 0.82, 10, 0.08)
    ball(k, "Accent", (0, 8.6, -1.9), (0, 9.4, -1.9), 0.85, 10)
    block(k, "Detail", 0.5, 7.65, 8.38, -2.3, 0.0, 0.15)

    # ---- a tube ram bar along each side of the barrel
    for s in (-1, 1):
        tbar(k, [(s * 1.9, 1.3, z - 0.9), (s * 3.0, 2.4, z - 0.9), (s * 3.0, 8.9, z - 0.9), (s * 1.0, 10.3, z - 0.5)], 0.3, 1)
        for y in (3.0, 7.9):
            pipe(k, "Detail", [(s * 3.0, y, z - 0.9), (s * 1.4, y, z - 0.4)], 0.2, 6, 1)

    # ---- the pan: a black plate, twelve shells pointing inwards, a bolted lid and a winding key
    cy = -6.5

    def up(r, z0, z1, ch, sides=14, c=0.1):
        ball(k, ch, (0, cy, z0), (0, cy, z1), r, sides, c)

    up(1.7, 1.8, 2.45, "Hardware")
    up(3.55, 2.4, 2.9, "Primary", 24, 0.14)
    for i in range(12):
        a = TAU * i / 12 + TAU / 24
        d = Vector((math.cos(a), math.sin(a), 0))
        shell(k, Vector((0, cy, 3.4)) + d * 3.95, -d, 2.65, 0.5)
        m = TAU * i / 12
        e = Vector((math.cos(m), math.sin(m), 0))
        side = Vector((-e.y, e.x, 0))
        fr = face(Vector((0, cy, 2.88)) + e * 2.5, e, side, Z)
        k.slab("Detail", fr, box(-0.8, -0.13, 0.8, 0.13), 0.34, 0.03)
    up(1.75, 2.8, 4.2, "Primary", 14, 0.2)
    up(1.9, 3.3, 3.65, "Accent", 14, 0.06)
    up(1.25, 4.15, 4.45, "Secondary", 14, 0.08)
    up(0.55, 4.4, 4.75, "Accent", 6, 0.06)
    k.slab("Detail", face((0, cy, 4.72), X, Y, Z), box(-1.1, -0.22, 1.1, 0.22, 0.1), 0.24, 0.05)
    for i in range(6):
        a = TAU * i / 6 + 0.5
        bolt(k, (math.cos(a) * 1.0, cy + math.sin(a) * 1.0, 4.45), Z, 0.2, "Hardware")
    return b
