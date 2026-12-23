"""Riot track. Steel pads on dark links, white hinged shield skirts with yellow and black edges over a black hull, mesh over the
engine deck and striped ram bars at both ends. y is forward."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
PLAIN = 9000
MESHES = {
    "Primary": [("main", ("Primary",))],
    "Secondary": [("main", ("Secondary",))],
    "Accent": [("main", ("Accent",))],
    "Hardware": [("main", ("Hardware", "Detail"))],
    "Hardware.Belt": [("link*", None)],
    **{f"Detail.Roller{i}": [(f"roller{i}", None)] for i in range(4)},
}

X_, Y_, Z_ = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
LINKS, Y0, ZC, R = 39, 16.0, -3.1, 6.0
ROAD_R = 2.6
ROAD_Z = ZC - R + 0.55 + ROAD_R
PITCH = (4 * Y0 + TAU * R) / LINKS


def link(q):
    h = PITCH / 2
    slab(q, "Hardware", 5.2, [(-h + 0.3, -0.5), (h - 0.3, -0.5), (h - 0.06, 0.1), (-h + 0.06, 0.1)])
    for x in (-2.75, 2.75):  # two steel pads
        slab(q, "Detail", 2.2, [(-h + 0.45, 0.05), (h - 0.45, 0.05), (h - 0.75, 0.85), (-h + 0.75, 0.85)], x)
    slab(q, "Hardware", 0.35, [(-0.5, 0.05), (0.5, 0.05), (0.2, 0.6), (-0.2, 0.6)])
    for x in (-5.35, 5.35):
        spun(q, "Detail", (x - 0.25, h, -0.2), (x + 0.25, h, -0.2), [(0, 0.3), (0.2, 0.42), (0.8, 0.42), (1, 0.3)], 8)


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 5.2, [(-h + 0.1, -0.5), (h - 0.1, -0.5), (h - 0.1, 0.1), (-h + 0.1, 0.1)])
    for x in (-2.75, 2.75):
        slab(q, "Detail", 2.2, [(-h + 0.45, 0.05), (h - 0.45, 0.05), (h - 0.75, 0.85), (-h + 0.75, 0.85)], x)


def xs(q, ch, x0, x1, prof, sides=28):
    spun(q, ch, (x0, 0, 0), (x1, 0, 0), prof, sides)


def roller(q, r, teeth):
    """A wheel around x with a thick rim, spokes and a bolted hub."""
    for s in (-1, 1):
        L = 1.1
        ri, ro = r - 1.0, r - 0.05 if not teeth else r - 0.55
        tube_prof = [(0, ri), (0, ro - 0.2), (0.2, ro), (0.8, ro), (1, ro - 0.2), (1, ri), (0, ri)]
        xs(q, "Hardware", s * 3.0, s * (3.0 + L), tube_prof, 28)
        xs(q, "Primary", s * 2.4, s * 3.2, [(0, ri + 0.1), (1, ri + 0.1)], 28)
        n = 6
        for i in range(n):
            a = TAU * i / n
            d, t = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
            pts = [d * 0.6 - t * 0.4, d * (ri + 0.15) - t * 0.32, d * (ri + 0.15) + t * 0.32, d * 0.6 + t * 0.4]
            q.loft("Secondary", F, [[tuple(v + X_ * s * x) for v in pts] for x in (3.1, 3.9)], True)
        xs(q, "Detail", s * 3.0, s * 4.4, [(0, r * 0.34), (0.8, r * 0.34), (1, r * 0.26)], 20)
        xs(q, "Accent", s * 4.35, s * 4.7, [(0, r * 0.17), (0.7, r * 0.17), (1, r * 0.11)], 14)
        fr = face(X_ * s * 4.35, Y_, Z_, (s, 0, 0))
        for i in range(8 if teeth else 6):
            a = TAU * i / (8 if teeth else 6) + 0.3
            q.bolt(fr, math.cos(a) * r * 0.25, math.sin(a) * r * 0.25, 0.02, 0.2 if r < 4 else 0.3, "Detail")
        if teeth:
            for i in range(14):
                a = TAU * i / 14
                d, t = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
                pts = [d * (r - 0.8) - t * 0.6, d * (r - 0.05) - t * 0.2, d * (r - 0.05) + t * 0.2, d * (r - 0.8) + t * 0.6]
                q.loft("Detail", F, [[tuple(v + X_ * s * x) for v in pts] for x in (3.3, 3.9)], True)
    xs(q, "Hardware", -2.6, 2.6, [(0, 1.2), (1, 1.2)], 14)


def hull(p):
    # black hull between the belts with axle mounts
    slab(p, "Primary", 2.3, [(-17.5, -3.0), (-14.0, -6.0), (14.0, -6.0), (17.5, -3.0), (16.0, 1.0), (-16.0, 1.0)])
    slab(p, "Hardware", 2.0, [(-15.0, 0.8), (15.0, 0.8), (15.0, 4.4), (-15.0, 4.4)])
    for y, z in [(-Y0, ZC), (Y0, ZC), (-4.4, ROAD_Z), (4.4, ROAD_Z)]:
        spun(p, "Detail", (-3.0, y, z), (3.0, y, z), [(0, 0.8), (0.1, 1.1), (0.9, 1.1), (1, 0.8)], 14)
    # deck above the belt
    slab(p, "Primary", 6.0, [(-19.5, 4.2), (19.5, 4.2), (18.8, 5.3), (-18.8, 5.3)])


def skirts(p):
    for s in (-1, 1):
        for i, y in enumerate((-13.8, 0.0, 13.8)):
            f = face(Vector((s * 5.9, y, 1.05)), Y_ * s, Z_, (s, 0, 0))
            shield(p, f, 12.6, 7.4, "Secondary", "Primary", 0.45, True, True)
            if i == 1:
                cage(p, f @ Matrix.Translation((0, 0.75, 0.6)), 7.6, 2.8, 0.3, 0.9, 0.09, 0.17)
            else:
                for k in (-3.0, -1.5, 0.0, 1.5, 3.0):  # vent slats
                    p.slab("Hardware", f @ Matrix.Translation((k, 0.75, 0.6)), box(-0.45, -1.1, 0.45, 1.1, 0.25), 0.25, 0.07)
        for y in (-6.9, 6.9):  # brackets in the gaps
            p.slab("Hardware", face(Vector((s * 5.6, y, 3.0)), Y_ * s, Z_, (s, 0, 0)), box(-0.9, -2.2, 0.9, 2.2, 0.3), 0.5, 0.1)
            for z in (1.6, 4.3):
                spun(p, "Detail", (s * 6.0, y, z), (s * 6.55, y, z), [(0, 0.5), (0.6, 0.5), (1, 0.3)], 8)
        pipe(p, "Detail", [(s * 5.7, -19.0, 5.6), (s * 5.7, 19.0, 5.6)], 0.34, 8, 1)
        for y in (-18, -9, 0, 9, 18):
            clampblock(p, (s * 5.7, y, 5.6), Y_, 0.34)


def top(p):
    # pillar and square mount plate
    spun(p, "Hardware", (0, 0, 5.2), (0, 0, 9.0), [(0, 3.4), (0.15, 2.7), (0.8, 2.7), (1, 3.3)], 16)
    spun(p, "Detail", (0, 0, 7.0), (0, 0, 7.6), [(0, 2.9), (0.5, 3.1), (1, 2.9)], 16)
    p.slab("Primary", face(Vector((0, 0, 8.9)), X_, Y_, Z_), box(-5.5, -5.5, 5.5, 5.5, 1.2), 1.1, 0.2)
    for s in (-1, 1):
        edge(p, face(Vector((s * 5.52, 0, 9.45)), Y_ * s, Z_, (s, 0, 0)), 8.4, 0.9)
        edge(p, face(Vector((0, s * 5.52, 9.45)), X_ * -s, Z_, (0, s, 0)), 8.4, 0.9)
        hexrow(p, face(Vector((0, 0, 8.9)), X_, Y_, Z_), (s * 4.4, -4.2), (s * 4.4, 4.2), 5, 1.05, 0.3)
    # front: slanted white glacis with mesh; rear: engine box with a cage
    for s, y in ((1, 11.5), (-1, -11.5)):
        slab(p, "Hardware", 4.4, [(y - 5.0, 5.2), (y + 5.0, 5.2), (y + 3.6, 7.3), (y - 3.6, 7.3)])
        f = face(Vector((0, y, 7.28)), X_, Y_, Z_)
        p.slab("Secondary", f, box(-4.0, -3.4, 4.0, 3.4, 0.8), 0.4, 0.12)
        for x in (-3.4, 3.4):
            hexrow(p, f, (x, -2.4), (x, 2.4), 4, 0.4, 0.27)
        cage(p, f @ Matrix.Translation((0, 0, 0.4)), 4.8, 4.6, 0.7, 1.0, 0.1, 0.22)
        edge(p, face(Vector((0, y + s * 4.3, 6.4)), X_ * -s, Vector((0, -s * 1.4, 2.1)), Vector((0, s * 2.1, 1.4))), 7.0, 1.0, 0.05)
        # striped ram bar at each end
        rambar(p, [(-5.2, s * 17.5, 4.8), (-5.2, s * 23.2, 4.8), (5.2, s * 23.2, 4.8), (5.2, s * 17.5, 4.8)], 0.6, (1,))
        for x in (-3.0, 3.0):
            pipe(p, "Hardware", [(x, s * 18.5, 4.8), (x, s * 23.2, 4.8)], 0.42, 8, 1)
            clampblock(p, (x, s * 20.5, 4.8), Y_, 0.42)
    # hydraulic lines from the pillar to the engine boxes
    for s in (-1, 1):
        for x in (-4.9, 4.9):
            pipe(p, "Hardware", [(x * 0.45, s * 2.4, 6.6), (x, s * 4.6, 6.4), (x, s * 7.0, 6.0), (x * 0.85, s * 8.0, 6.0)], 0.42, 8, 3)
            spun(p, "Detail", (x, s * 5.4, 6.3), (x, s * 6.2, 6.15), [(0, 0.5), (0.2, 0.65), (0.8, 0.65), (1, 0.5)], 8)


def build():
    b = Remake("RiotTrack", (14, 48, 20), COL, MESHES)
    b.round = (1, 2)
    look(b, **LOOK)
    p = b.main
    hull(p)
    skirts(p)
    top(p)
    belt(b, LINKS, link, plain_link)
    wheels = [("roller0", Y0, ZC, R, True), ("roller1", -Y0, ZC, R, False)]
    wheels += [(f"roller{i + 2}", y, ROAD_Z, ROAD_R, False) for i, y in enumerate((-4.4, 4.4))]
    for name, y, z, r, teeth in wheels:
        roller(b.node(name, (0, y, z), soft=0), r, teeth)
    chips(p, 14, 4, "Secondary", 0.6)
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [[name, r] for name, _, _, r, _ in wheels]
    return b
