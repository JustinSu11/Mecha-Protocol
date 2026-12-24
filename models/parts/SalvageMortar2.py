"""Organ Grinder: a salvaged mortar of three ribbed pipes in one thick orange yoke, between sea green cheeks, a big gear on the side to crank them up.

References: coast gun with trunnion cheeks, photo by Will Bostwick, CC BY (flickr), old gun on its cradle, photo by aydogmus, CC BY
(flickr), garrison gun on its slide, photo by vxla, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_salvage import V, ratchet, strap
from parts.SalvageMortar import FLOOR, M, MESHES, PAINTS, PLAIN, Rig, S

GRADE = "Salvage"


def side(x):
    """A frame on a side plate at x that looks out: draw (to the front, up) with `yz`."""
    s = 1 if x > 0 else -1
    return face((x, 0, 0), (0, s, 0), (0, 0, 1), (s, 0, 0))


def yz(x, points):
    s = 1 if x > 0 else -1
    pts = [(y * s, z) for y, z in points]
    return pts if s > 0 else pts[::-1]


def gear(g, x, y, z, r, teeth, th, ch="Ivory", turn=0.0):
    """A toothed wheel that stands along the gun, growing from x away from the middle."""
    s = 1 if x > 0 else -1
    pts = []
    for i in range(teeth):
        for k, rr in ((0.0, r - 0.55), (0.18, r), (0.46, r), (0.64, r - 0.55)):
            a = TAU * (i + k) / teeth + turn
            pts.append((y + math.cos(a) * rr, z + math.sin(a) * rr))
    g.p.loft(ch, side(x), [[(u * s, v, d) for u, v in (pts if s > 0 else pts[::-1])] for d in (0, th)])


def build():
    g = Rig("SalvageMortar2")
    p = g.p

    # ---------------- the foot: a toothed slew ring off an excavator, two half decks and a steel seam
    up = Matrix.Rotation(math.pi / 2, 4, "X")
    g.ring("Hardware", -10.0, -9.2, 4.8, 7.0, c=0.2, sides=20, place=up)
    p.slab("Hardware", frame((0, 0, -9.75), (1, 0, 0), (0, 1, 0)), poly(14, 5.4), 0.55, 0.1)
    teeth = []
    for i in range(24):
        for k, rr in ((0.0, 7.0), (0.2, 7.6), (0.5, 7.6), (0.7, 7.0)):
            a = TAU * (i + k) / 24
            teeth.append((math.cos(a) * rr, math.sin(a) * rr))
    p.loft("Ivory", FLAT, [[(x, y, z) for x, y in teeth] for z in (-9.5, -9.05)])
    half = [(math.cos(math.radians(a)) * 6.7, math.sin(math.radians(a)) * 6.7) for a in range(-84, 85, 24)]
    p.slab("Primary", frame((0, 0, -9.15), (1, 0, 0), (0, 1, 0)), half, 0.65, 0.18)
    p.slab("Secondary", frame((0, 0, -9.15), (-1, 0, 0), (0, -1, 0)), half, 0.62, 0.18)
    for y in (-3.4, 3.4):
        g.adapter(frame((0, y, -8.62), (1, 0, 0), (0, 1, 0)), 3.0, 1.8, 0.3, False)
    for a in (20, 62, 118, 160, 200, 242, 298, 340):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        g.bolt((c * 6.0, s * 6.0, -8.52), (0, 0, 1), 0.38)

    # under the deck: the slew motor's gearbox on three spokes
    for a, ch in ((90, "Ivory"), (210, "Primary"), (330, "Accent")):
        u = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        p.bent(ch, [u * 1.0 + V(0, 0, -9.82), u * 5.2 + V(0, 0, -9.82)], [1.2, 0.9], 0.3, (-u.y, u.x, 0))
        g.bolt(u * 4.5 + V(0, 0, -9.77), (0, 0, -1), 0.34)
    g.rod("Secondary", (0, 0, -10.0), (0, 0, -9.6), [(0, 1.4), (1, 1.8)], 10)

    # ---------------- three ribbed pipes, their ribs off three machines
    with p.placed(M):
        for x, rib in ((-3.5, "Ivory"), (0.0, "Secondary"), (3.5, "Accent")):
            g.ring("Hardware", -5.6, -0.12, 1.22, 1.45, x, sides=10)
            g.rod("Hardware", (x, -15.0, 0), (x, -5.5, 0), [(0, 1.3), (1, 1.3)], 10)
            for y in (-5.0, -3.85, -2.7):
                g.ring(rib, y - 0.36, y + 0.36, 1.38, 1.72, x, c=0.18, sides=10)
            g.ring("Primary", -1.55, -0.2, 1.4, 1.74, x, c=0.3, sides=12)
            g.ring("Ivory", -0.35, 0.0, 1.25, 1.6, x, sides=12)
            # between the two yokes: a sleeve with a clamp, and the breech plug
            g.rod("Secondary" if x else "Primary", (x, -13.4, 0), (x, -9.8, 0), [(0, 1.55), (1, 1.55)], 10)
            g.rod("Ivory", (x, -12.0, 0), (x, -11.2, 0), [(0, 1.73), (1, 1.73)], 10)
            g.rod("Hardware", (x, -15.6, 0), (x, -14.8, 0), [(0, 1.2), (0.6, 1.65), (1, 1.65)], 10)
            g.rod("Primary", (x, -16.1, 0), (x, -15.5, 0), [(0, 0.55), (1, 0.8)], 6)

        # ---- the thick yoke: two orange slabs and two end walls off a loader, with the dark pipes between
        for z, n in ((2.05, 1), (-2.05, -1)):
            f = face((0, -7.9, z - 0.35 * n), (1, 0, 0), (0, 1, 0), (0, 0, n))
            g.block("Primary", f, 10.9, 3.6, 0.75, 0.6)
            for x in (-3.5, 3.5):
                g.adapter(f @ Matrix.Translation((x, 0, 0.7)), 2.2, 2.8, 0.3, False)
            if n > 0:
                g.block("Secondary", f @ Matrix.Translation((0, 0, 0.7)), 3.3, 2.7, 0.4, 0.4)
                g.stencil(f @ Matrix.Translation((0, 0, 1.1)), "63", 1.7, "Hardware")
            else:
                for y in (-0.8, 0.0, 0.8):
                    g.block("Hardware", f @ Matrix.Translation((0, y, 0.65)), 3.0, 0.4, 0.3)
        for x in (-4.9, -1.75, 1.75, 4.9):
            g.block("Hardware", frame((x, -7.9, -1.75), (1, 0, 0), (0, 1, 0)), 0.75, 2.7, 3.5, 0.2)

        # ---- the breech clamp: white, with a ratchet strap round all three
        for z, n in ((1.9, 1), (-1.9, -1)):
            f = face((0, -14.1, z - 0.35 * n), (1, 0, 0), (0, 1, 0), (0, 0, n))
            g.block("Secondary", f, 10.4, 1.9, 0.6, 0.4)
            for x in (-4.6, -1.75, 1.75, 4.6):
                g.bolt(f @ Vector((x, 0, 0.6)), (0, 0, n), 0.34)
        for x in (-5.2, -1.75, 1.75, 5.2):
            g.block("Hardware", frame((x, -14.1, -1.7), (1, 0, 0), (0, 1, 0)), 0.7, 1.4, 3.4, 0.2)
        loop = [(-5.3, -10.3, -0.9), (-4.6, -10.3, -1.86), (4.6, -10.3, -1.86), (5.3, -10.3, -0.9), (5.3, -10.3, 0.9), (4.6, -10.3, 1.86), (-4.6, -10.3, 1.86), (-5.3, -10.3, 0.9)]
        strap(p, loop, (0, 1, 0), 0.9, 0.22)
        ratchet(p, (-2.2, -10.3, 2.0), (1, 0, 0), (0, 0, 1), 0.95)

    # ---------------- the cheeks: each a frame of donor pieces with windows onto the machinery
    pivot = S(8.0)
    py, pz = pivot.y, pivot.z
    for s, panel, head in ((1, "Secondary", "Accent"), (-1, "Primary", "Accent")):
        x = s * 5.75
        f = side(x)
        p.slab("Accent", f, yz(x, [(-5.0, FLOOR - 0.1), (5.2, FLOOR - 0.1), (4.9, -6.7), (-3.9, -6.7)]), 0.75, 0.18)
        # the two legs of the frame
        for a, b, w in (((-4.0, -7.2), (py - 1.1, pz - 0.6), 1.5), ((4.3, -7.2), (py + 1.3, pz - 0.6), 1.3)):
            d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
            n = Vector((-d.y, d.x)) * w / 2
            pts = [(a[0] + n.x, a[1] + n.y), (a[0] - n.x, a[1] - n.y), (b[0] - n.x, b[1] - n.y), (b[0] + n.x, b[1] + n.y)]
            p.slab("Accent", f @ Matrix.Translation((0, 0, -0.04)), yz(x, pts), 0.7, 0.15)
            for t in (0.3, 0.62):
                c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                g.bolt((s * 6.42, c[0], c[1]), (s, 0, 0), 0.32)
        # a door panel off another machine in the lower window
        pane = [(-2.7, -6.45), (3.6, -6.45), (3.25, -2.7), (-0.9, -2.7)]
        p.slab(panel, side(s * 5.5), yz(x, pane), 0.55, 0.14)
        for y0, z0 in ((-1.7, -5.9), (2.9, -5.9), (2.7, -3.25), (-0.35, -3.25)):
            g.bolt((s * 6.05, y0, z0), (s, 0, 0), 0.27)
        if s > 0:
            g.stencil(face((6.05, 0.75, -4.55), (0, 1, 0), (0, 0, 1), (1, 0, 0)), "52", 1.9, "Hardware")
        else:
            for k in range(3):
                g.block("Hardware", face((-6.05, 0.8, -5.5 + k * 0.85), (0, -1, 0), (0, 0, 1), (-1, 0, 0)), 3.0, 0.42, 0.3)
        # the inside of the door: a bolted steel strip on two ribs
        for y in (-0.5, 2.1):
            g.block("Hardware", face((s * 5.55, y, -4.55), (0, -s, 0), (0, 0, 1), (-s, 0, 0)), 0.7, 3.8, 0.35, 0.2)
        g.block("Ivory" if s < 0 else "Accent", face((s * 5.3, 0.8, -4.3), (0, -s, 0), (0, 0, 1), (-s, 0, 0)), 4.6, 1.0, 0.3, 0.3)
        for y in (-0.5, 0.8, 2.1):
            g.bolt((s * 5.0, y, -4.3), (-s, 0, 0), 0.3)
        # the head plate that holds the pivot
        p.slab(head, side(s * 5.82), yz(x, [(py - 2.3, pz - 2.5), (py + 2.2, pz - 2.5), (py + 1.5, pz + 1.9), (py - 1.5, pz + 1.9)]), 0.7, 0.18)
        g.adapter(face((s * 6.45, py, pz - 1.9), (0, 1, 0), (0, 0, 1), (s, 0, 0)), 3.6, 0.95, 0.3, False)
        g.adapter(face((s * 6.45, 0.4, -7.75), (0, 1, 0), (0, 0, 1), (s, 0, 0)), 5.0, 1.3, 0.35, True)
        for y in (-3.6, 3.8):
            g.block("Ivory", frame((s * 6.1, y, FLOOR - 0.1), (1, 0, 0), (0, 1, 0)), 1.9, 1.9, 0.55, 0.45)
            g.bolt((s * 6.45, y, FLOOR + 0.45), (0, 0, 1), 0.34)
        g.rod("Hardware", (s * 4.9, py, pz), (s * 6.75, py, pz), [(0, 1.3), (1, 1.3)], 10)

    # ---------------- the big gear on the right, its pinion and the winch motor off a truck
    gear(g, 6.7, py, pz, 3.5, 14, 0.75, "Ivory")
    for i in range(6):
        t = TAU * i / 6 + 0.3
        g.rod("Hardware", (7.4, py + math.cos(t) * 2.05, pz + math.sin(t) * 2.05), (7.53, py + math.cos(t) * 2.05, pz + math.sin(t) * 2.05), [(0, 0.55), (1, 0.55)], 8)
    g.rod("Primary", (7.4, py, pz), (7.75, py, pz), [(0, 1.35), (1, 1.2)], 12)
    g.rod("Hardware", (7.7, py, pz), (8.0, py, pz), [(0, 0.7), (1, 0.55)], 6)
    my, mz = py - 2.9, pz - 3.95
    gear(g, 6.72, my, mz, 1.65, 7, 0.7, "Primary", 0.35)
    g.rod("Hardware", (4.6, my, mz), (7.75, my, mz), [(0, 0.55), (1, 0.55)], 8)
    g.rod("Ivory", (7.4, my, mz), (7.85, my, mz), [(0, 0.8), (1, 0.65)], 6)
    g.rod("Secondary", (3.0, my, mz), (5.75, my, mz), [(0, 1.0), (0.1, 1.3), (0.9, 1.3), (1, 1.0)], 12)
    for x in (3.5, 4.4, 5.3):
        g.rod("Hardware", (x - 0.2, my, mz), (x + 0.2, my, mz), [(0, 1.45), (1, 1.45)], 12)
    g.rod("Primary", (2.4, my, mz), (3.1, my, mz), [(0, 0.8), (1, 1.1)], 12)
    # on the left: the old brake drum and a doubled bracket
    g.rod("Hardware", (-6.45, py, pz), (-7.35, py, pz), [(0, 2.3), (0.7, 2.3), (1, 2.0)], 14)
    g.rod("Secondary", (-7.3, py, pz), (-7.65, py, pz), [(0, 1.5), (1, 1.35)], 14)
    g.rod("Primary", (-7.6, py, pz), (-7.98, py, pz), [(0, 0.75), (1, 0.55)], 6)
    for i in range(5):
        t = TAU * i / 5 + 0.4
        g.bolt((-7.32, py + math.cos(t) * 1.85, pz + math.sin(t) * 1.85), (-1, 0, 0), 0.26)
    g.brace((-6.9, py - 1.4, pz - 1.7), (-6.75, -3.4, -7.4), (1, 0, 0), 0.45, 0.65)

    # ---------------- between the cheeks: cross shafts with collars, a ram and the air bottles behind
    for y, z in ((3.9, -6.0), (-3.0, -6.0)):
        g.rod("Ivory", (-5.2, y, z), (5.2, y, z), [(0, 0.45), (1, 0.45)], 8)
        for x in (-3.6, -1.2, 1.2, 3.6):
            g.rod("Hardware", (x - 0.35, y, z), (x + 0.35, y, z), [(0, 0.75), (1, 0.75)], 8)
    g.ram((0, 3.0, FLOOR + 0.2), S(9.2, 0, -2.6), 0.85, 0.6, "Secondary")
    g.block("Accent", frame((0, 2.6, FLOOR - 0.1), (1, 0, 0), (0, 1, 0)), 4.2, 2.8, 0.7, 0.5)
    for x, ch in ((-2.0, "Primary"), (2.0, "Secondary")):
        y, z = -4.9, -6.9
        g.rod(ch, (x - 1.7, y, z), (x + 1.7, y, z), [(0, 0.8), (0.14, 1.35), (0.86, 1.35), (1, 0.8)], 10)
        for k in (-0.8, 0.8):
            g.rod("Hardware", (x + k - 0.2, y, z), (x + k + 0.2, y, z), [(0, 1.47), (1, 1.47)], 10)
        g.block("Ivory", frame((x, y, FLOOR - 0.1), (1, 0, 0), (0, 1, 0)), 2.8, 1.8, 0.5, 0.3)
        g.hose([(x, y, z + 1.2), (x * 1.15, y - 0.4, -4.4), (x * 1.5, -3.6, -3.6), S(13.6, x * 1.6, -2.1)], 0.34, 2.2)
        g.bolt((x, y - 1.3, z), (0, -1, 0), 0.4)

    # ---------------- three bombs in a tray in front
    p.slab("Hardware", frame((0, 6.6, FLOOR - 0.2), (1, 0, 0), (0, 1, 0)), [(-4.9, -1.0), (4.9, -1.0), (5.25, -0.55), (4.35, 1.05), (3.8, 1.4), (-3.8, 1.4), (-4.35, 1.05), (-5.25, -0.55)], 0.6, 0.15)
    lip = [(-5.0, 5.85), (-4.15, 7.55), (-3.65, 7.8), (3.65, 7.8), (4.15, 7.55), (5.0, 5.85)]
    p.bent("Accent", [(x, y, -7.9) for x, y in lip], [0.55] * len(lip), 0.45, (0, 0, 1))
    for x in (-3.4, 3.4):
        p.slab("Ivory", face((x - 0.3, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)), [(5.6, -9.75), (6.8, -9.75), (7.85, -8.55), (5.6, -8.55)], 0.6, 0.1)
        for s in (-1, 1):
            g.bolt((x + s * 0.3, 7.0, -9.0), (s, 0, 0), 0.25)
    for x, y, look, high in ((-3.3, 6.7, ("Primary", "Secondary", "Accent"), 5.0), (0.0, 7.0, ("Secondary", "Primary", "Hardware"), 5.4), (3.3, 6.7, ("Accent", "Secondary", "Primary"), 4.8)):
        g.bomb((x, y, FLOOR + 0.4), (x, y + 0.1, FLOOR + high), 1.22, *look)
        g.rod("Ivory", (x, y, FLOOR + 0.3), (x, y, FLOOR + 1.0), [(0, 0.95), (1, 0.85)], 8)
    p.bent("Ivory", [(-5.0, 6.2, -6.4), (-4.2, 5.3, -6.4), (4.2, 5.3, -6.4), (5.0, 6.2, -6.4)], [0.6] * 4, 0.3, (0, 0, 1))
    for x in (-4.6, -1.65, 1.65, 4.6):
        y = 5.3 if abs(x) < 4 else 5.75
        g.rod("Hardware", (x, y, FLOOR - 0.1), (x, y, -6.3), [(0, 0.32), (1, 0.32)], 6)
        g.bolt((x, y, -6.25), (0, 0, 1), 0.3)
    g.scratch(frame((3.6, 0.0, -8.5), (1, 0, 0), (0, 1, 0)), 4, 1.4, 2.4, 4, "Ivory")
    return g.b
