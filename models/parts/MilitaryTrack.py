"""Military track. A factory army track: bare steel pads on dark links, spoked road wheels, a toothed drive wheel in front,
three faceted olive skirt plates with stencils and latches on each side, and a finned engine deck under the mount plate."""

from kit.tier_military import *  # noqa: F403

GRADE = "Military"
PLAIN = 9000
MESHES = {c: [("main", (c,))] for c in ("Primary", "Secondary", "Accent")}
MESHES["Hardware"] = [("main", ("Hardware", "Detail"))]
MESHES["Hardware.Belt"] = [("link*", None)]
MESHES.update({f"Detail.Roller{i}": [(f"roller{i}", None)] for i in range(4)})

# The end wheels are Y0 in front of and behind the middle, at height ZC. The belt runs around them at radius R.
Y0, ZC, R, LINKS = 16.0, -2.9, 5.6, 38
PITCH = (4 * Y0 + TAU * R) / LINKS
ROAD_R = 2.6
ROAD_Z = ZC - R + 0.6 + ROAD_R


def side(q, ch, x, s, pts, depth, chamfer=0.14):
    """A plate in the (y, z) plane at x which grows towards `s`."""
    q.slab(ch, FR((x, 0, 0), (s, 0, 0), Z), [(y * s, z) for y, z in (pts if s > 0 else pts[::-1])], depth, chamfer)


def xs(q, ch, x0, x1, y, z, prof, sides=28):
    spun(q, ch, (x0, y, z), (x1, y, z), prof, sides)


def rim(q, ch, x0, x1, r0, r1, sides=32, c=0.15):
    w = abs(x1 - x0)
    xs(
        q,
        ch,
        x0,
        x1,
        0,
        0,
        [(0, r1 - c), (c / w, r1), (1 - c / w, r1), (1, r1 - c), (1, r0 + c), (1 - c / w, r0), (c / w, r0), (0, r0 + c), (0, r1 - c)],
        sides,
    )


def pad(q, wide, y0, y1, z0, z1, x=0.0, ch="Detail"):
    pts = [(y0, z0), (y1, z0), (y1 - 0.18, z1), (y0 + 0.18, z1)]
    q.loft(ch, FLAT, [[(x + e, y, z) for y, z in pts] for e in (-wide, wide)])


def link(q):
    """A dark link with two bare steel pads, a guide horn and a pin with end caps."""
    h = PITCH / 2
    pad(q, 4.4, -h + 0.12, h - 0.12, -0.15, 0.45, ch="Hardware")
    for x in (-2.55, 2.55):
        pad(q, 1.8, -h + 0.25, h - 0.25, 0.4, 1.05, x)
        pad(q, 0.35, -h + 0.5, h - 0.5, -0.6, -0.1, x * 0.8, "Hardware")
    pad(q, 0.3, -0.5, 0.5, 0.4, 0.95, 0, "Hardware")
    spun(q, "Detail", (-4.75, h, 0.1), (4.75, h, 0.1), [(0, 0.24), (0.04, 0.32), (0.96, 0.32), (1, 0.24)], 8)


def plain_link(q):
    h = PITCH / 2
    pad(q, 4.4, -h + 0.05, h - 0.05, -0.3, 0.45, ch="Hardware")
    for x in (-2.55, 2.55):
        pad(q, 1.8, -h + 0.25, h - 0.25, 0.4, 1.05, x)


def end_wheel(q, teeth):
    r = R - 0.6
    rim(q, "Secondary", -3.6, 3.6, r - 1.3, r - 0.1 if teeth else r, 36)
    xs(q, "Hardware", -2.6, 2.6, 0, 0, [(0, r - 1.0), (1, r - 1.0)], 24)
    for s in (-1, 1):
        rim(q, "Primary", s * 3.3, s * 4.0, r - 1.15, r - 0.25, 36)
        for i in range(6):
            a = TAU * i / 6
            d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
            pts = [d * 1.2 - t * 0.55, d * (r - 1.0) - t * 0.75, d * (r - 1.0) + t * 0.75, d * 1.2 + t * 0.55]
            q.loft("Primary", FLAT, [[tuple(p + Vector((s * x, 0, 0))) for p in pts] for x in (2.9, 3.75)])
        xs(q, "Secondary", s * 2.6, s * 4.15, 0, 0, [(0, 1.9), (0.75, 1.85), (1, 1.55)], 24)
        boltring(q, (s * 4.17, 0, 0), Y, Z, 1.2, 8, 0.24)
        xs(q, "Accent", s * 4.1, s * 4.4, 0, 0, [(0, 0.7), (1, 0.55)], 16)
        if teeth:
            for i in range(14):
                a = TAU * i / 14
                d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
                pts = [d * (r - 0.4) - t * 0.55, d * (r + 0.55) - t * 0.2, d * (r + 0.55) + t * 0.2, d * (r - 0.4) + t * 0.55]
                q.loft("Detail", FLAT, [[tuple(p + Vector((s * x, 0, 0))) for p in pts] for x in (4.45, 4.95)])
            rim(q, "Detail", s * 4.0, s * 4.95, r - 1.0, r - 0.3, 28, 0.1)


def road(q):
    for s in (-1, 1):
        rim(q, "Hardware", s * 1.6, s * 3.6, ROAD_R - 0.65, ROAD_R, 28, 0.2)
        rim(q, "Primary", s * 2.4, s * 3.8, ROAD_R - 1.05, ROAD_R - 0.55, 28, 0.1)
        for i in range(4):
            a = TAU * i / 5
            d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
            pts = [d * 0.5 - t * 0.3, d * 1.7 - t * 0.38, d * 1.7 + t * 0.38, d * 0.5 + t * 0.3]
            q.loft("Primary", FLAT, [[tuple(p + Vector((s * x, 0, 0))) for p in pts] for x in (2.8, 3.55)])
        xs(q, "Accent", s * 2.6, s * 4.0, 0, 0, [(0, 0.95), (0.7, 0.9), (1, 0.65)], 16)
        xs(q, "Detail", s * 3.9, s * 4.3, 0, 0, [(0, 0.45), (1, 0.35)], 6)
    xs(q, "Secondary", -2.6, 2.6, 0, 0, [(0, 1.3), (1, 1.3)], 14)


def chassis(p, marks):
    # The dark frame between the wheels, with a beam and axle caps on each side.
    for s in (-1, 1):
        side(p, "Hardware", s * 0.6, s, [(-16, -3.6), (-13, -1.4), (13, -1.4), (16, -3.6), (13, -5.0), (-13, -5.0)], 0.9)
        for y in (-4.4, 4.4):
            spun(p, "Hardware", (0, y, ROAD_Z), (s * 2.0, y, ROAD_Z), [(0, 0.8), (1, 0.8)], 10)
            p.piston(Vector((s * 1.9, y - 3.6, 0.6)), Vector((s * 1.9, y, ROAD_Z + 0.5)), 0.6, 0.4)
        for y in (-Y0, Y0):
            spun(p, "Detail", (0, y, ZC), (s * 2.8, y, ZC), [(0, 0.9), (1, 0.9)], 10)
    # The deck over the upper run of the belt.
    p.slab("Secondary", frame((0, 0, 3.9), X, Y), box(-5.2, -17.0, 5.2, 17.0, 1.6), 1.1, 0.25)
    for s in (-1, 1):
        # A sloped fender at each end.
        for ch, z0, w in (("Primary", 4.6, 4.8),):
            pts = [(s * 14.0, 5.5), (s * 16.6, 5.0), (s * 21.4, 1.8), (s * 21.0, 1.2), (s * 16.2, 4.3), (s * 14.0, 4.7)]
            p.loft(ch, FLAT, [[(e * w, y, z) for y, z in pts] for e in (-1, 1)], True)
        n = Vector((0, s * 3.2, 4.8)).normalized()
        g = FR((0, s * 19.0, 3.45), n, (0, s, 0))
        ribbed(p, g, 6.0, 3.2, "Secondary", 0.25, 5)
        for x in (-3.9, 3.9):
            latch(p, g @ Matrix.Translation((x, 0, 0)), 0.9)
    # The armor skirt: three faceted plates on each side with exact gaps.
    for s in (-1, 1):
        for i, y in enumerate((-11.6, 0.0, 11.6)):
            f = FR((s * 5.35, y, 1.9), (s, 0, 0), Z)
            p.slab("Secondary", f, box(-5.6, -3.0, 5.6, 3.4, 1.2), 0.7, 0.15)
            p.slab(
                "Primary",
                f @ Matrix.Translation((0, 0, 0.65)),
                [(-4.3, -3.6), (4.3, -3.6), (5.4, -2.4), (5.4, 2.4), (4.4, 3.2), (-4.4, 3.2), (-5.4, 2.4), (-5.4, -2.4)],
                0.55,
                0.18,
            )
            row(p, f, (-4.3, 2.55), (4.3, 2.55), 1.2, 5, 0.24)
            row(p, f, (-3.8, -2.9), (3.8, -2.9), 1.2, 4, 0.24)
            if i == 1:
                stencil(marks, f @ Matrix.Translation((0, -0.1, 0)), "05", 2.6, 1.22)
                for u in (-3.9, 3.9):
                    latch(p, f @ Matrix.Translation((u, -0.2, 1.2)), 1.0)
            else:
                ribbed(p, f @ Matrix.Translation((-1.0 if i else 1.0, -0.2, 1.2)), 5.4, 3.2, "Secondary", 0.25, 4)
                chevrons(marks, f @ Matrix.Translation((3.4 if i else -3.4, -0.2, 0)), 2, 1.8, 1.22)
        for y in (-5.8, 5.8):  # the hinge clamps in the gaps
            side(p, "Hardware", s * 5.3, s, [(y - 0.7, 2.6), (y + 0.7, 2.6), (y + 0.7, 5.2), (y - 0.7, 5.2)], 0.9)
            for z in (3.2, 4.5):
                flush(p, FR((s * 6.2, y, z), (s, 0, 0), Z), 0, 0, 0, 0.3)
    # The finned engine box on the deck, the pedestal and the square mount plate.
    p.slab("Hardware", frame((0, 0, 4.9), X, Y), box(-3.6, -8.0, 3.6, 8.0, 1.0), 4.2, 0.2)
    for i in range(7):
        p.slab("Detail", frame((0, 0, 5.4 + i * 0.5), X, Y), box(-4.3, -7.4, 4.3, 7.4, 1.0), 0.2, 0.05)
    p.slab("Primary", frame((0, 0, 8.9), X, Y), box(-6.0, -8.6, 6.0, 8.6, 1.8), 1.1, 0.3)
    for s in (-1, 1):
        for y in (-7.6, 7.6):
            p.slab("Secondary", FR((s * 4.0, y, 7.0), (0, 1 if y > 0 else -1, 0), Z), box(-0.9, -2.2, 0.9, 2.2, 0.4), 0.9, 0.2)
        row(p, FR((s * 6.0, 0, 9.45), (s, 0, 0), Z), (-6.4, 0), (6.4, 0), 0, 5, 0.27)
        row(p, frame((0, 0, 10.0), X, Y), (s * 5.0, -6.6), (s * 5.0, 6.6), 0, 5, 0.28)
        for y in (-13.0, 13.0):
            eye(p, (s * 3.8, y, 5.0), Z, 1.0, Y)
        # Ribbed covers on the deck and a pair of hoses into the engine box.
        for y in (-12.6, 12.6):
            ribbed(p, frame((s * 1.7, y, 5.0), Y, (-1, 0, 0)), 5.0, 2.6, "Primary", 0.45, 4)
        braid(
            p,
            [Vector((s * 3.4, 8.0, 6.6)), Vector((s * 4.4, 9.6, 6.8)), Vector((s * 4.4, 10.8, 5.8)), Vector((s * 4.0, 11.0, 4.8))],
            0.4,
            "Accent",
        )


def build():
    b = Remake("MilitaryTrack", (14, 48, 20), COL, MESHES)
    b.round = (1, 2)
    look(b, **LOOK)
    b.main.bevel = 0  # the plates have chamfers of their own
    chassis(b.main, b.node("keep", soft=0))
    belt(b, LINKS, link, plain_link)
    wheels = [
        ("roller0", lambda q: end_wheel(q, True), (0, Y0, ZC), R),
        ("roller1", lambda q: end_wheel(q, False), (0, -Y0, ZC), R),
        ("roller2", road, (0, -4.4, ROAD_Z), ROAD_R),
        ("roller3", road, (0, 4.4, ROAD_Z), ROAD_R),
    ]
    for name, make, at, _ in wheels:
        make(b.node(name, at, soft=0))
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [[name, r] for name, _, _, r in wheels]
    return b
