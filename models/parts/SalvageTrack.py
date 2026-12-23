"""Salvage track. A tank running gear with skirt plates cut off three machines, hung on bare steel adapter plates and strapped down.
The toothed wheel is in front, at +y."""

from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
MESHES = {
    "Primary": [("main", ("Primary",))],
    "Secondary": [("main", ("Secondary",))],
    "Accent": [("main", ("Accent",))],
    "Hardware": [("main", ("Hardware", "Gold", "Detail", "Ivory"))],
    "Hardware.Belt": [("link*", None)],
    "Detail.Roller0": [("roller0", None)],
    "Detail.Roller1": [("roller1", None)],
    "Detail.Roller2": [("roller2", None)],
    "Detail.Roller3": [("roller3", None)],
}
PLAIN = 9000

XV = Vector((1, 0, 0))
PITCH, LINKS, R, Y0, ZC = 2.608, 39, 6.0, 16.0, -3.4
ROAD_R, ROAD_Y = 2.8, 4.4
ROAD_Z = ZC - R + 0.6 + ROAD_R


def face_(o, t, u, e):
    return frame(o, t, u) if Vector(t).cross(Vector(u)).dot(Vector(e)) > 0 else frame(o, -Vector(t), u)


def side(s, y, z, x):
    """A plane that looks out of the flank `s`: its x runs along the track, its y up."""
    return face_((s * x, y, z), (0, 1, 0), (0, 0, 1), XV * s)


def link(q):
    """A dark link with a bare steel pad, a guide tooth and a pin."""
    h = PITCH / 2
    slab(q, "Hardware", 5.0, [(-h + 0.3, -0.35), (h - 0.3, -0.35), (h - 0.1, 0.05), (h - 0.35, 0.35), (-h + 0.35, 0.35), (-h + 0.1, 0.05)])
    for x in (-2.75, 2.75):
        slab(q, "Detail", 2.0, [(-0.9, 0.3), (0.9, 0.3), (0.65, 0.6), (-0.65, 0.6)], x)
    slab(q, "Ivory", 0.4, [(-0.65, -0.3), (0.65, -0.3), (0.2, -0.6), (-0.2, -0.6)])
    spun(q, "Hardware", (-5.15, h, -0.05), (5.15, h, -0.05), [(0, 0.28), (1, 0.28)], 8)


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 5.0, [(-h + 0.1, -0.3), (h - 0.1, -0.3), (h - 0.2, 0.3), (-h + 0.2, 0.3)])
    for x in (-2.75, 2.75):
        slab(q, "Detail", 2.0, [(-0.9, 0.25), (0.9, 0.25), (0.65, 0.6), (-0.65, 0.6)], x)


def disc(q, ch, x0, x1, prof_r, sides=28, c=0.18):
    L = abs(x1 - x0)
    t = min(0.45, c / L)
    spun(q, ch, (x0, 0, 0), (x1, 0, 0), [(0, prof_r - c), (t, prof_r), (1 - t, prof_r), (1, prof_r - c)], sides)


def rim(q, ch, x0, x1, r0, r1, sides=30, c=0.14):
    L = abs(x1 - x0)
    spun(q, ch, (x0, 0, 0), (x1, 0, 0), ring(r0, r1, L, c), sides)


def big_wheel(q, teeth, paint):
    """An end wheel: a dark drum, a painted rim off another machine, spokes and a bolted hub on both sides."""
    r = R - 0.6
    rim(q, "Hardware", -3.2, 3.2, r - 1.3, r, 32)
    for s in (1, -1):
        rim(q, paint, s * 2.9, s * 3.7, r - 1.5, r - 0.45, 32)
        for i in range(5):
            a = TAU * i / 5 + 0.3
            d, t = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
            pts = [d * 0.8 - t * 0.85, d * (r - 1.3) - t * 0.55, d * (r - 1.3) + t * 0.55, d * 0.8 + t * 0.85]
            q.loft("Ivory", FLAT, [[tuple(v + XV * s * x) for v in pts] for x in (2.9, 3.4)])
            q.bolt(frame(d * (r - 0.95) + XV * s * 3.65, t, d * s), 0, 0, 0, 0.26, "Detail")
        disc(q, "Hardware", s * 2.8, s * 4.0, 1.7, 20)
        disc(q, "Secondary" if paint != "Secondary" else "Accent", s * 3.9, s * 4.5, 1.1, 16)
        disc(q, "Detail", s * 4.4, s * 4.85, 0.55, 6, 0.1)
    disc(q, "Hardware", -3.0, 3.0, 1.3, 14)
    if teeth:
        for i in range(14):
            a = TAU * i / 14
            d, t = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
            pts = [d * (r - 0.2) - t * 0.6, d * (R + 0.15) - t * 0.2, d * (R + 0.15) + t * 0.2, d * (r - 0.2) + t * 0.6]
            for s in (1, -1):
                q.loft("Detail", FLAT, [[tuple(v + XV * s * x) for v in pts] for x in (3.8, 4.4)])
            rim_ = [d * (r - 0.6) - t * 0.7, d * r - t * 0.55, d * r + t * 0.55, d * (r - 0.6) + t * 0.7]
            for s in (1, -1):
                q.loft("Ivory", FLAT, [[tuple(v + XV * s * x) for v in rim_] for x in (3.2, 4.0)])


def road(q, paint):
    """A road wheel with a rubber tyre, a painted dish and four steel spokes."""
    for s in (1, -1):
        rim(q, "Gold", s * 1.6, s * 3.4, 1.9, ROAD_R, 28, 0.3)
        disc(q, "Hardware", s * 1.8, s * 2.7, 2.0, 20)
        rim(q, paint, s * 2.8, s * 3.55, 1.45, 2.15, 28)
        for i in range(4):
            a = TAU * i / 4 + 0.4
            d, t = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
            pts = [d * 0.4 - t * 0.35, d * 1.6 - t * 0.3, d * 1.6 + t * 0.3, d * 0.4 + t * 0.35]
            q.loft("Ivory", FLAT, [[tuple(v + XV * s * x) for v in pts] for x in (2.65, 3.25)])
        disc(q, "Ivory", s * 2.7, s * 3.9, 0.85, 14)
        disc(q, "Detail", s * 3.8, s * 4.25, 0.45, 6, 0.1)
    disc(q, "Hardware", -1.8, 1.8, 1.1, 12)


def running_gear(p):
    """The dark beams that carry the axles, with a swing arm and spring to each road wheel."""
    for s in (1, -1):
        p.slab(
            "Hardware",
            side(s, 0, 0, 3.75),
            box(-Y0, ZC - 0.55, Y0, ZC + 0.75, 0.3),
            0.65,
            0.14,
        )
        for y in (-ROAD_Y, ROAD_Y):
            p.bent("Ivory", [(s * 4.55, y - 2.3, ZC + 0.2), (s * 4.55, y, ROAD_Z)], [1.0, 0.8], 0.4, XV)
            spun(p, "Hardware", (s * 4.3, y - 2.3, ZC + 0.2), (s * 4.95, y - 2.3, ZC + 0.2), [(0, 0.75), (0.7, 0.75), (1, 0.55)], 12)
        for y in (-11.0, 10.6):
            spring(p, (s * 4.8, y - 1.6, ZC + 0.1), (s * 4.8, y + 1.6, ZC + 0.1), 0.55, 5, 0.14, "Detail")
    for y in (-10.2, -3.3, 3.3, 10.2):
        spun(p, "Hardware", (-4.0, y, ZC + 0.2), (4.0, y, ZC + 0.2), [(0, 0.6), (1, 0.6)], 10)


def deck(p, marks):
    # the machinery box over the belt
    p.slab("Hardware", frame((0, 0, 3.45), (1, 0, 0), (0, 1, 0)), box(-4.9, -17.5, 4.9, 17.5, 1.2), 2.1, 0.25)
    # front: an orange cover with louvres. back: a green ribbed lid
    top = frame((0, 0, 5.45), (1, 0, 0), (0, 1, 0))
    donor(p, "Primary", top, [(-4.6, 6.0), (4.6, 6.0), (4.6, 14.5), (2.8, 17.2), (-2.8, 17.2), (-4.6, 14.5)], 0.6)
    for i in range(5):
        p.slab("Hardware", top @ Matrix.Translation((0, 8.0 + i * 1.5, 0.55)), box(-3.0, -0.4, 3.0, 0.4, 0.3), 0.2, 0.06)
    donor(p, "Accent", top @ Matrix.Translation((0, -11.6, 0)), box(-4.6, -5.6, 4.6, 5.6, 1.0), 0.65, 4, 6.8, 2.4)
    adapter(p, top @ Matrix.Translation((0, -0.2, 0)), 9.4, 11.6, 0.55, 1.0, 0.33, (4, 4))
    # the mount: an orange pedestal between two flanges, a new steel plate on top
    spun(p, "Hardware", (0, -0.2, 5.8), (0, -0.2, 9.2), [(0, 2.6), (1, 2.6)], 20)
    flange(p, (0, -0.2, 6.4), (0, 0, 1), 2.4, 3.9, 0.55, 10)
    flange(p, (0, -0.2, 8.7), (0, 0, 1), 2.4, 3.7, 0.55, 10)
    spun(p, "Primary", (0, -0.2, 6.8), (0, -0.2, 8.3), [(0, 2.75), (0.15, 3.0), (0.85, 3.0), (1, 2.75)], 24)
    adapter(p, frame((0, -0.2, 9.0), (1, 0, 0), (0, 1, 0)), 10.0, 10.4, 0.65, 1.5, 0.4, (4, 4))
    for s in (1, -1):
        for y, ch in ((-4.6, "Accent"), (4.2, "Primary")):
            twin_bracket(p, (s * 4.2, y, 8.9), (s * 4.2, y * 1.65, 5.9), 0.7, XV, 0.3, "Ivory", ch)
        # an exhaust and a hose along each shoulder
        pipe(
            p,
            "Ivory",
            [(s * 3.6, 6.4, 6.0), (s * 3.9, 4.0, 7.0), (s * 3.9, -5.0, 7.0), (s * 3.3, -9.0, 6.9), (s * 3.3, -16.6, 7.0)],
            0.55,
            10,
            3,
        )
        spun(p, "Secondary", (s * 3.3, -14.8, 7.0), (s * 3.3, -9.8, 7.0), [(0, 0.8), (0.08, 1.15), (0.92, 1.15), (1, 0.8)], 16)
        for y in (-13.8, -10.8):
            spun(p, "Hardware", (s * 3.3, y - 0.25, 7.0), (s * 3.3, y + 0.25, 7.0), [(0, 1.15), (0.5, 1.3), (1, 1.15)], 16)
        braid(p, [(s * 4.6, 16.4, 5.0), (s * 4.4, 15.0, 6.6), (s * 3.0, 11.0, 7.0), (s * 2.6, 6.8, 6.1)], 0.3, "Ivory", "Hardware")


def skirt(p, marks, s):
    """Three skirt plates, each off another machine, hung from steel straps off the deck."""
    f = side(s, 0, 0, 5.6)
    k = 1 if f.col[0][1] > 0 else -1
    paints = ("Secondary", "Primary", "Accent") if s > 0 else ("Accent", "Secondary", "Primary")
    plates = (
        [(-19.0, -0.6), (-17.4, -2.0), (-7.0, -2.0), (-7.0, 5.3), (-16.0, 5.3), (-19.0, 3.0)],
        [(-5.9, -1.7), (5.9, -1.7), (5.9, 4.4), (4.6, 5.5), (-4.6, 5.5), (-5.9, 4.4)],
        [(7.0, -2.0), (17.4, -2.0), (19.0, -0.6), (19.0, 2.6), (15.6, 5.3), (7.0, 5.3)],
    )
    for i, (pts, ch) in enumerate(zip(plates, paints)):
        donor(p, ch, f, [(y * k, z) for y, z in pts][::k], 0.55)
        mid = (-12.4, 0.0, 12.4)[i]
        for dy in (-3.6, 3.6):
            g = side(s, mid + dy, 4.7, 6.1)
            adapter(p, g, 1.9, 2.6, 0.3, 0.4, 0.23, (2, 2))
            p.bent("Ivory", [(s * 6.3, mid + dy, 5.6), (s * 5.9, mid + dy, 6.1), (s * 4.6, mid + dy, 5.4)], [1.1, 1.1, 1.1], 0.3, (0, 1, 0))
        for dy in (-4.2, 0.0, 4.2):
            p.bolt(side(s, mid + dy, -1.0, 6.1), 0, 0, 0, 0.3, "Detail")
    white = paints.index("Secondary")
    mid = (-12.4, 0.0, 12.4)[white]
    number(marks, side(s, mid, 1.3, 6.16), "47" if s > 0 else "18", 3.2, "Hardware", 3 + s, 0.05)
    # pressed ribs and a hatch on the other two plates
    others = [m for i, m in enumerate((-12.4, 0.0, 12.4)) if i != white]
    for z in (0.3, 2.1):
        p.slab(paints[(white + 1) % 3], side(s, (-12.4, 0.0, 12.4)[(white + 1) % 3], z, 6.08), box(-4.0, -0.45, 4.0, 0.45, 0.4), 0.3, 0.1)
    mid = (-12.4, 0.0, 12.4)[(white + 2) % 3]
    adapter(p, side(s, mid, 1.2, 6.1), 6.4, 3.4, 0.3, 0.6, 0.25, (3, 2))
    # one ratchet strap across the middle plate
    strap(p, [(s * 6.45, -3.3, -1.9), (s * 6.45, -3.3, 5.7), (s * 4.8, -3.3, 5.7), (s * 4.8, -3.3, -1.9)], (0, 1, 0), 0.8, 0.16)
    ratchet(p, (s * 6.5, -3.3, 3.2), (0, 0, 1), XV * s, 0.65)


def build():
    b = Remake("SalvageTrack", (14, 48, 20), PAINT, MESHES)
    b.round = (1, 2)
    look(b, **MAT)
    p = b.main
    marks = b.node("keep", soft=0)
    running_gear(p)
    deck(p, marks)
    for s in (1, -1):
        skirt(p, marks, s)
    belt(b, LINKS, link, plain_link)
    wheels = [
        ("roller0", lambda q: big_wheel(q, True, "Primary"), (0, Y0, ZC), R),
        ("roller1", lambda q: big_wheel(q, False, "Secondary"), (0, -Y0, ZC), R),
        ("roller2", lambda q: road(q, "Accent"), (0, -ROAD_Y, ROAD_Z), ROAD_R),
        ("roller3", lambda q: road(q, "Secondary"), (0, ROAD_Y, ROAD_Z), ROAD_R),
    ]
    for name, make, at, _ in wheels:
        make(b.node(name, at, soft=0))
    for ch, n, s in (("Primary", 34, 3), ("Secondary", 28, 5), ("Accent", 30, 8)):
        chips(p, n, s, ch, 0.8)
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [[name, r] for name, _, _, r in wheels]
    return b
