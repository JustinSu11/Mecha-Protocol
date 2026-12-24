"""Muffler Rack: a salvaged mortar of three exhaust pipes under pierced white heat covers, leaning in an orange rack, with a crate of bombs behind.

References: coast gun with trunnion cheeks, photo by Will Bostwick, CC BY (flickr), old gun on its cradle, photo by aydogmus, CC BY
(flickr), garrison gun on its slide, photo by vxla, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_salvage import V, ratchet, strap
from parts.SalvageMortar import FLOOR, M, MESHES, PAINTS, PLAIN, Rig, S

GRADE = "Salvage"
XS = (-3.5, 0.0, 3.5)


def wall(g, s, x0, th, ch, points):
    """A flat piece of a side wall from |x| = x0 outward, its outline as (to the front, up)."""
    f = face((s * x0, 0, 0), (0, s, 0), (0, 0, 1), (s, 0, 0))
    pts = [(y * s, z) for y, z in points]
    g.p.slab(ch, f, pts if s > 0 else pts[::-1], th, 0.16)


def beam(g, s, x0, th, ch, a, b, w):
    d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
    n = Vector((-d.y, d.x)) * w / 2
    wall(g, s, x0, th, ch, [(a[0] - n.x, a[1] - n.y), (b[0] - n.x, b[1] - n.y), (b[0] + n.x, b[1] + n.y), (a[0] + n.x, a[1] + n.y)])


def build():
    g = Rig("SalvageMortar3")
    p = g.p

    # ---------------- the foot: a truck's wheel rim lying flat, a white disc with sea green lugs
    up = Matrix.Rotation(math.pi / 2, 4, "X")
    g.ring("Hardware", -10.0, -9.0, 5.8, 7.6, c=0.3, sides=20, place=up)
    g.ring("Ivory", -9.3, -8.75, 5.6, 7.0, c=0.15, sides=20, place=up)
    p.slab("Secondary", frame((0, 0, -9.6), (1, 0, 0), (0, 1, 0)), poly(16, 5.9), 1.1, 0.2)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        u = Vector((math.cos(a), math.sin(a), 0))
        if abs(u.x) < 0.9:
            g.block("Accent" if i % 2 else "Primary", frame(u * 6.4 + V(0, 0, -8.85), u, V(-u.y, u.x, 0)), 1.7, 2.0, 0.5, 0.45)
            g.bolt(u * 6.4 + V(0, 0, -8.35), (0, 0, 1), 0.42)
        # under it: the stud holes and the spokes of the rim
        g.rod("Ivory", u * 4.2 + V(0, 0, -9.95), u * 4.2 + V(0, 0, -9.55), [(0, 0.65), (1, 0.75)], 6)
    for turn, ch in ((0.0, "Accent"), (math.pi / 2, "Primary")):
        u = Vector((math.cos(turn), math.sin(turn), 0))
        p.bent(ch, [u * -3.3 + V(0, 0, -9.68), u * 3.3 + V(0, 0, -9.68)], [1.3, 1.3], 0.3 + 0.04 * (turn > 0), (-u.y, u.x, 0))
    g.rod("Hardware", (0, 0, -10.0), (0, 0, -9.6), [(0, 1.5), (1, 1.9)], 8)

    # ---------------- three exhaust pipes: muffler cans below, pierced heat covers above
    with p.placed(M):
        for x, can, cap in zip(XS, ("Accent", "Primary", "Accent"), ("Ivory", "Secondary", "Ivory")):
            g.ring("Hardware", -5.6, -0.12, 1.2, 1.42, x, sides=10)
            g.rod("Hardware", (x, -14.8, 0), (x, -5.5, 0), [(0, 1.25), (1, 1.25)], 10)
            g.ring("Ivory", -0.6, 0.0, 1.3, 1.72, x, c=0.2, sides=12)
            g.ring("Hardware", -1.35, -0.7, 1.2, 1.58, x, sides=10)
            # the heat cover: a bent sheet on the front, its holes punched in rows
            turns = [math.radians(155 + 230 * i / 7) for i in range(8)]
            rings = []
            for y in (-7.9, -1.8):
                rings.append([(x + math.cos(a) * 1.68, y, math.sin(a) * 1.68) for a in turns] + [(x + math.cos(a) * 1.4, y, math.sin(a) * 1.4) for a in reversed(turns)])
            p.loft("Secondary", FLAT, rings)
            for y in (-6.6, -4.85, -3.1):
                for a in (221, 270, 319):
                    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                    g.rod("Hardware", (x + c * 1.5, y, s * 1.5), (x + c * 1.76, y, s * 1.76), [(0, 0.5), (1, 0.5)], 6)
            for y in (-8.0, -1.85):
                g.ring("Ivory", y - 0.32, y + 0.32, 1.25, 1.74, x, sides=10)
            # the muffler can with its two seams and a clamp lug
            g.rod(can, (x, -13.3, 0), (x, -8.6, 0), [(0, 1.2), (0.12, 1.68), (0.88, 1.68), (1, 1.2)], 12)
            for y in (-12.1, -9.8):
                g.ring(cap, y - 0.3, y + 0.3, 1.5, 1.74, x, sides=12)
            g.block("Ivory", frame((x, -10.95, 1.55), (1, 0, 0), (0, 1, 0)), 1.3, 1.5, 0.35, 0.3)
            g.bolt((x, -10.95, 1.9), (0, 0, 1), 0.36)
            g.block("Ivory", frame((x, -10.95, -1.55), (1, 0, 0), (0, -1, 0)), 0.7, 1.8, 0.45, 0.2)
            g.rod("Hardware", (x, -14.6, 0), (x, -13.6, 0), [(0, 1.55), (1, 1.55)], 10)

        # ---- two rack bars behind the pipes, U-bolts and a ratchet strap
        for y, wide in ((-8.0, 11.6), (-1.9, 10.2)):
            g.block("Hardware", frame((0, y, 1.45), (1, 0, 0), (0, 1, 0)), wide, 1.1, 0.7, 0.2)
            for x in XS:
                g.block("Ivory", frame((x, y, 1.05), (1, 0, 0), (0, 1, 0)), 1.2, 1.4, 0.55, 0.25)
                g.block("Primary", frame((x, y, 2.1), (1, 0, 0), (0, 1, 0)), 1.8, 1.45, 0.35, 0.35)
                for d in (-0.55, 0.55):
                    g.bolt((x + d, y, 2.45), (0, 0, 1), 0.25)
        loop = [(-5.35, -4.9, -0.8), (-4.4, -4.9, -1.95), (4.4, -4.9, -1.95), (5.35, -4.9, -0.8), (5.35, -4.9, 1.0), (4.4, -4.9, 2.05), (-4.4, -4.9, 2.05), (-5.35, -4.9, 1.0)]
        strap(p, loop, (0, 1, 0), 0.9, 0.24)
        ratchet(p, (1.8, -4.9, 2.18), (1, 0, 0), (0, 0, 1), 0.95)

    # ---------------- the exhaust headers: elbows from the breeches down into a manifold on the deck
    for x, ch in zip(XS, ("Primary", "Secondary", "Primary")):
        a, mid, end = S(14.5, x), S(16.0, x * 0.95), Vector((x * 0.9, 0.9, -7.0))
        pipe(p, "Ivory", [a, mid, V(mid.x, mid.y + 0.7, mid.z - 1.2), end], 0.95, 8, 3)
        g.rod(ch, a.lerp(mid, 0.2), a.lerp(mid, 0.8), [(0, 1.2), (1, 1.2)], 8)
        g.rod("Hardware", end + V(0, 0, 0.5), end + V(0, 0, -0.2), [(0, 1.35), (1, 1.35)], 8)
    g.block("Accent", frame((0, 0.9, FLOOR - 0.2), (1, 0, 0), (0, 1, 0)), 10.2, 3.2, 1.8, 0.6)
    for x in (-4.3, -1.6, 1.6, 4.3):
        g.bolt((x, 2.0, -6.9), (0, 0, 1), 0.34)
    g.adapter(face((0, 2.5, -7.8), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 5.4, 1.4, 0.3, True)

    # ---------------- the rack: two side walls welded up from a truck bed, a door and a tailgate
    pivot = S(8.0)
    for s in (1, -1):
        wall(g, s, 5.75, 0.8, "Primary", [(-6.9, FLOOR - 0.1), (6.4, FLOOR - 0.1), (6.0, -6.6), (-6.9, -6.6)])
        beam(g, s, 5.72, 0.8, "Primary", (5.3, -6.9), (3.9, 3.0), 1.5)
        beam(g, s, 5.69, 0.8, "Primary", (4.4, 3.0), (-1.1, 2.8), 1.3)
        beam(g, s, 5.66, 0.8, "Primary", (-0.6, 3.0), (-1.7, -1.4), 1.3)
        beam(g, s, 5.63, 0.8, "Primary", (-1.4, -1.0), (-6.6, -4.4), 1.3)
        beam(g, s, 5.60, 0.8, "Primary", (-6.3, -4.0), (-6.4, -7.0), 1.2)
        # the panel in the lower half: a white door on the right, a ribbed sea green tailgate on the left
        ch = "Secondary" if s > 0 else "Accent"
        wall(g, s, 5.5, 0.62, ch, [(-5.9, -6.7), (4.9, -6.7), (4.3, -2.0), (-1.3, -2.0), (-5.9, -4.8)])
        if s > 0:
            g.stencil(face((6.14, 1.9, -4.3), (0, 1, 0), (0, 0, 1), (1, 0, 0)), "41", 2.3, "Hardware")
            for k in range(4):
                g.block("Hardware", face((6.05, -3.0, -5.9 + k * 0.75), (0, 1, 0), (0, 0, 1), (1, 0, 0)), 3.4, 0.4, 0.3)
            # two strap hinges and their leaves keep the door on the truck bed
            for y in (-2.2, 3.2):
                g.rod("Ivory", (6.62, y - 0.7, -6.6), (6.62, y + 0.7, -6.6), [(0, 0.34), (1, 0.34)], 6)
                g.block("Ivory", face((6.05, y, -5.95), (0, 1, 0), (0, 0, 1), (1, 0, 0)), 0.8, 1.3, 0.35, 0.2)
        else:
            for y in (-3.9, -1.8, 0.3, 2.4):
                g.block("Accent", face((-6.05, y, -4.4), (0, -1, 0), (0, 0, 1), (-1, 0, 0)), 1.0, 3.6, 0.5, 0.3)
        # the inside of the panel: a bolted stiffener and two ribs
        for y, high in ((-2.6, 2.4), (0.6, 4.0), (3.0, 4.0)):
            g.block("Ivory" if y == 0.6 else "Hardware", face((s * 5.55, y, -6.6 + high / 2), (0, -s, 0), (0, 0, 1), (-s, 0, 0)), 0.7, high, 0.3, 0.2)
        g.adapter(face((s * 6.48, 0.0, -7.6), (0, s, 0), (0, 0, 1), (s, 0, 0)), 4.6, 1.5, 0.35, True)
        for y, z in ((-6.4, -4.3), (-1.3, -1.3), (-0.7, 2.7), (3.9, 2.9), (5.2, -5.9), (-5.8, -7.6), (5.2, -7.6)):
            g.bolt((s * 6.45, y, z), (s, 0, 0), 0.36)
        # the pivot the rack tips on
        g.rod("Hardware", (s * 4.9, pivot.y, pivot.z), (s * 6.95, pivot.y, pivot.z), [(0, 1.8), (1, 1.8)], 14)
        g.rod("Ivory", (s * 6.85, pivot.y, pivot.z), (s * 7.3, pivot.y, pivot.z), [(0, 1.35), (1, 1.2)], 14)
        g.rod("Secondary" if s > 0 else "Accent", (s * 7.2, pivot.y, pivot.z), (s * 7.75, pivot.y, pivot.z), [(0, 0.8), (1, 0.6)], 6)
        for i in range(5):
            t = TAU * i / 5 + 0.3
            g.bolt((s * 6.93, pivot.y + math.cos(t) * 1.55, pivot.z + math.sin(t) * 1.55), (s, 0, 0), 0.22)
        for k, ch in ((-0.34, "Ivory"), (0.34, "Accent")):
            beam(g, s, 6.4, 0.45, ch, (5.25 + k, -6.8), (4.4 + k, -0.8), 0.5)
            for y, z in ((5.19 + k, -6.4), (4.47 + k, -1.3)):
                g.bolt((s * 6.85, y, z), (s, 0, 0), 0.27)
        g.block("Hardware", face((s * 6.4, 5.25, -6.95), (0, s, 0), (0, 0, 1), (s, 0, 0)), 1.6, 0.8, 0.65, 0.2)
    for y, z in ((5.4, -5.6), (-5.9, -4.6)):
        g.rod("Ivory", (-5.8, y, z), (5.8, y, z), [(0, 0.42), (1, 0.42)], 8)
        for x in (-3.5, -1.2, 1.2, 3.5):
            g.rod("Hardware", (x - 0.35, y, z), (x + 0.35, y, z), [(0, 0.7), (1, 0.7)], 8)

    # ---------------- the crate of bombs behind: a floor, corner irons and slats off old pallets
    y0, y1 = -7.7, -3.8
    g.block("Hardware", frame((0, (y0 + y1) / 2, FLOOR - 0.2), (1, 0, 0), (0, 1, 0)), 11.0, y1 - y0, 0.7, 0.4)
    for z, chs in ((FLOOR + 1.1, ("Accent", "Secondary")), (FLOOR + 2.8, ("Secondary", "Accent"))):
        g.block(chs[0], face((0, y0 + 0.2, z), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 10.6, 1.15, 0.4, 0.2)
        g.block(chs[1], face((0, y1 - 0.2, z), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 10.6, 1.15, 0.4, 0.2)
        for x in (-5.2, 5.2):
            g.block(chs[1], face((x, (y0 + y1) / 2, z), (0, 1, 0), (0, 0, 1), (1 if x > 0 else -1, 0, 0)), y1 - y0 + 0.1, 1.15, 0.4, 0.2)
    for x in (-5.3, 0.0, 5.3):
        for y, n in ((y0 + 0.02, -1), (y1 - 0.02, 1)):
            # the rear corner irons are deep enough to reach the side walls
            deep = 0.65 if x and n < 0 else 0.0
            g.block("Ivory", face((x, y - n * deep, FLOOR + 1.9), (1, 0, 0), (0, 0, 1), (0, n, 0)), 0.8, 3.7, 0.35 + deep, 0.2)
            for z in (FLOOR + 1.1, FLOOR + 2.8):
                g.bolt((x, y + n * 0.35, z), (0, n, 0), 0.25)
    looks = (("Secondary", "Primary", "Accent"), ("Primary", "Secondary", "Hardware"), ("Secondary", "Accent", "Primary"), ("Accent", "Primary", "Secondary"))
    for x, high, look in zip((-3.7, -1.25, 1.25, 3.7), (6.7, 7.2, 6.5, 7.0), looks):
        g.bomb((x, -5.75, FLOOR + 0.5), (x, -5.9, FLOOR + high), 1.12, *look)
    with p.placed(M):
        for x in (-3.5, 3.5):
            g.scratch(frame((x, -10.9, 1.7), (1, 0, 0), (0, 1, 0)), 3, 0.8, 3.4, 11 + int(x), "Ivory", 0.05)
    return g.b
