"""Last Warning: a riot shotgun with a box magazine that curves forward under a square body and a crown of teeth on its muzzle.

References on the sheet: World of Guns https://store.steampowered.com/app/262410 , shell saddle photo by Mesa Tactical (CC BY),
pierced heat shield photo by Laineema (CC BY). y is forward."""

from kit.remake import *  # noqa: F403
from kit.tier_riot import COL, LOOK, edge
from parts.RiotScattergun import ball, barrel, bearings, block, bolt, bore, guard, rear, shell, tbar

GRADE = "Riot"
MUZZLE = (0, 11.9, 1.9)
PAINTS = dict(COL)
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
MESHES = {c: [("*", (c,))] for c in CH}
PLAIN = 9000


def side(k, ch, pts, x0, x1, c=0.14):
    """A plate seen from the side: a convex (y, z) outline from x0 to x1, chamfered on the x1 face."""
    d = 1 if x1 > x0 else -1
    cy, cz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    t = []
    for y, z in pts:
        v = Vector((y - cy, z - cz))
        v *= max(0, v.length - c * 1.4) / v.length
        t.append((cy + v.x, cz + v.y))
    k.loft(ch, FLAT, [[(x0, y, z) for y, z in pts], [(x1 - d * c, y, z) for y, z in pts], [(x1, y, z) for y, z in t]])


def build():
    b = Remake("RiotScattergun3", (12, 24, 10), PAINTS, MESHES)
    b.shine = dict(**LOOK)
    k = b.node("keep", soft=0)
    z = 1.9

    # ---- receiver: a square black body with a shell saddle on each flank
    block(k, "Primary", 1.9, -11.2, -2.0, -0.6, 3.9, 0.55)
    for y in (-11.1, -2.4):
        block(k, "Hardware", 2.12, y - 0.3, y + 0.35, -0.8, 4.1, 0.65)
    rear(k, 1.7, -0.4, 3.7)
    for s in (-1, 1):
        fr = face((s * 1.92, -6.75, 1.7), Y, Z, (s, 0, 0))
        k.slab("Secondary", fr, box(-3.9, -1.85, 3.9, 1.85, 0.6), 0.3, 0.08)
        edge(k, fr @ Matrix.Translation((0, -1.38, 0.32)), 6.4, 0.6)
        # four shells stand in loops on the saddle
        for i in range(4):
            shell(k, (s * 2.75, -8.9 + i * 1.3, 3.4), (0, 0, -1), 2.9, 0.54, "Primary")
        for h in (0.45, 1.7):
            k.slab("Hardware", fr @ Matrix.Translation((-0.2, h - 1.7, 1.2)), box(-2.8, -0.24, 2.8, 0.24, 0.1), 0.3, 0.06)
        for x in (-3.3, -2.9, 2.7, 3.3):
            k.bolt(fr, x, 1.35 if abs(x) > 3 else -0.45, 0.3, 0.26, "Detail")
        k.slab("Primary", fr @ Matrix.Translation((2.95, 0.4, 0.3)), box(-0.5, -0.8, 0.5, 0.8, 0.2), 0.25, 0.06)
        ball(k, "Accent", (s * 2.2, -3.7, 2.1), (s * 3.3, -3.7, 2.1), 0.4, 10)

    # ---- the top rail: a black spine on posts, with teeth, and vents under it
    block(k, "Hardware", 0.6, -9.6, 6.6, 4.4, 4.95, 0.15)
    for y in (-9.0, -5.9, -2.8, 0.0, 2.8, 6.0):
        block(k, "Detail", 0.4, y - 0.25, y + 0.25, 3.2, 4.45, 0.1)
    for i in range(13):
        y = -8.4 + i * 1.18
        block(k, "Hardware", 0.82, y, y + 0.5, 4.6, 5.0, 0.12)

    for s in (-1, 1):
        for i in range(2):
            x = s * 1.25
            k.slab("Secondary", face((x, -9.9 + i * 6.5, 3.85), Y, X, Z), box(-0.75, -0.55, 0.75, 0.55, 0.2), 0.25, 0.06)
            bolt(k, (x, -9.9 + i * 6.5, 4.1), Z, 0.24)
    for y in (-0.9, 0.5):
        ball(k, "Accent", (-1.2, y, 3.65), (1.2, y, 3.65), 0.34, 8)

    # ---- the joint block and the bearings
    block(k, "Hardware", 2.1, -2.0, 1.6, -1.35, 3.7, 0.8)
    for y in (-1.7, 1.25):
        block(k, "Detail", 2.25, y - 0.18, y + 0.18, -1.5, 3.85, 0.85)
    for s in (-1, 1):
        for i in range(3):
            y = -1.0 + i * 0.75
            k.slab("Primary", face((s * 2.05, y, 2.9), Y, Z, (s, 0, 0)), box(-0.22, -0.55, 0.22, 0.55, 0.08), 0.3, 0.05)
    bearings(k)

    # ---- barrel and the square hand guard: three white ribs over a black core, with a warning edge
    barrel(k, -2.0, 11.4, z, 1.1)
    block(k, "Primary", 1.45, 1.5, 6.5, -0.4, 3.1, 0.6)
    for y0 in (1.8, 3.6, 5.4):
        block(k, "Secondary", 1.95, y0, y0 + 1.15, -0.9, 3.55, 0.65)
        for s in (-1, 1):
            bolt(k, (s * 1.95, y0 + 0.57, 2.4), (s, 0, 0), 0.28)
            bolt(k, (s * 0.75, y0 + 0.57, 3.55), Z, 0.28)
            bolt(k, (s * 0.75, y0 + 0.57, -0.9), (0, 0, -1), 0.28)
    for s in (-1, 1):
        edge(k, face((s * 2.0, 4.15, 0.55), Y, Z, (s, 0, 0)), 4.9, 0.75)
        tbar(k, [(s * 1.8, 1.0, -0.8), (s * 2.5, 2.0, -0.9), (s * 2.5, 6.6, -0.9), (s * 0.9, 8.3, 1.0)], 0.26)
    ball(k, "Hardware", (0, 6.5, z), (0, 7.4, z), 1.65, 14, 0.15)
    ball(k, "Accent", (0, 6.75, z), (0, 7.1, z), 1.78, 14, 0.05)

    ball(k, "Hardware", (0, 6.9, 0.05), (0, 9.6, 0.05), 0.5, 10)
    for y in (7.3, 8.3):
        ball(k, "Detail", (0, y, 0.05), (0, y + 0.4, 0.05), 0.7, 10, 0.06)
    ball(k, "Accent", (0, 9.3, 0.05), (0, 9.9, 0.05), 0.72, 10)
    # ---- muzzle: a clamp head and a crown of six teeth round the bore
    ball(k, "Hardware", (0, 8.9, z), (0, 10.5, z), 1.75, 14, 0.2)
    ball(k, "Accent", (0, 9.35, z), (0, 9.95, z), 1.9, 14, 0.06)
    for i in range(6):
        a = TAU * i / 6
        out = Vector((math.cos(a), 0, math.sin(a)))
        across_ = Vector((-math.sin(a), 0, math.cos(a)))
        fr = face(out * 1.2 + Vector((0, 10.9, z)), Y, across_, out)
        k.slab("Detail", fr, [(-0.6, -0.58), (0.4, -0.55), (1.1, -0.14), (1.1, 0.14), (0.4, 0.55), (-0.6, 0.58)], 0.55, 0.1)
        bolt(k, out * 1.72 + Vector((0, 10.75, z)), out, 0.24, "Hardware")
    bore(k, z, 1.15, 11.7)

    # ---- the box magazine: it curves forward, with shells in an open slot on both sides
    mid = [(-7.0, -0.3), (-6.65, -1.5), (-6.0, -2.65), (-5.05, -3.6)]
    half = [1.75, 1.7, 1.65, 1.55]
    edges = []
    for i, (y, zz) in enumerate(mid):
        d = Vector((mid[min(i + 1, 3)][0] - mid[max(i - 1, 0)][0], mid[min(i + 1, 3)][1] - mid[max(i - 1, 0)][1])).normalized()
        n = Vector((-d.y, d.x)) * half[i]
        edges.append(((y + n.x, zz + n.y), (y - n.x, zz - n.y)))
    for (f0, r0), (f1, r1) in zip(edges, edges[1:]):
        o = [f0, f1, r1, r0]
        k.loft("Hardware", FLAT, [[(x, y, zz) for y, zz in o] for x in (-0.95, 0.95)])
        for s in (-1, 1):
            for a, c, e, g in ((f0, f1, r0, r1), (r0, r1, f0, f1)):
                a, c, e, g = Vector(a), Vector(c), Vector(e), Vector(g)
                strip = [tuple(a), tuple(c), tuple(c.lerp(g, 0.24)), tuple(a.lerp(e, 0.24))]
                side(k, "Secondary", strip, s * 0.9, s * 1.5)
    for i in range(3):
        (f, r) = edges[i + 1]
        bolt(k, (1.5, f[0] * 0.88 + r[0] * 0.12, f[1] * 0.88 + r[1] * 0.12), X, 0.22)
        bolt(k, (-1.5, f[0] * 0.88 + r[0] * 0.12, f[1] * 0.88 + r[1] * 0.12), (-1, 0, 0), 0.22)
    # four shells cross the magazine, brass at both ends of the stack in turn
    for i, (y, zz) in enumerate(((-6.9, -0.9), (-6.6, -1.75), (-6.1, -2.55), (-5.45, -3.25))):
        for s in (-1, 1):
            shell(k, (s * 1.45, y, zz), (-s, 0, 0), 1.4, 0.46, "Detail")
    # the floor plate and the collar where it enters the body
    end, tip = Vector((-5.05, -3.6)), Vector((0.71, -0.71))
    n = Vector((0.71, 0.71))
    foot = [end + n * 1.72 - tip * 0.1, end + n * 1.72 + tip * 0.45, end - n * 1.72 + tip * 0.45, end - n * 1.72 - tip * 0.1]
    k.loft("Hardware", FLAT, [[(x, p.x, p.y) for p in foot] for x in (-1.6, 1.6)])
    for s in (-1, 1):
        rim = [end + n * 1.88 - tip * 0.27, end + n * 1.88 + tip * 0.29, end - n * 1.88 + tip * 0.29, end - n * 1.88 - tip * 0.27]
        k.loft("Accent", FLAT, [[(x, p.x, p.y) for p in rim] for x in (s * 1.45, s * 1.95)])
        for e in (-1.2, 1.2):
            bolt(k, (s * 1.93, end.x + n.x * e, end.y + n.y * e), (s, 0, 0), 0.3)
    for x in (-1.0, 0.0, 1.0):
        bolt(k, (x, end.x + tip.x * 0.45, end.y + tip.y * 0.45), (0, tip.x, tip.y), 0.26)
    block(k, "Detail", 1.75, -9.2, -4.7, -1.05, -0.5, 0.2)
    # a mesh guard under the front of the receiver
    under = face((0, -3.25, -0.65), Y, X, (0, 0, -1))
    k.slab("Primary", under, box(-1.2, -1.4, 1.2, 1.4, 0.3), 0.2, 0.05)
    guard(k, under, 2.0, 2.4, 0.7, 3)
    for s in (-1, 1):
        for y in (-10.2, -3.4):
            bolt(k, (s * 1.1, y, -0.6), (0, 0, -1), 0.3)
    return b
