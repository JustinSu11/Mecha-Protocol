"""Riot track, "Crowd Roller". The track of a police water truck: rubber pads on every link, a row of clear riot shields along each
flank with the wheels turning behind them, a water tank with a long window where lit water sloshes, a hose reel at the back, an
armored nose with spray nozzles, and light bars whose red and blue swell in turn. y is forward, z is up."""

from kit.remake import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(
    Primary="#e8ebee",
    Secondary="#2346b4",
    Accent="#d6e21a",
    Hardware="#1f2126",
    Detail="#b4bac4",
    Red="#d8241e",
    Ivory="#a8d4ea",
)
MESHES = {
    "Primary": [("main", ("Primary", "Accent", "Red"))],
    "Secondary": [("main", ("Secondary", "Ivory"))],
    "Hardware": [("main", ("Hardware", "Detail"))],
    "Glow.LampA": [("lampa", None)],
    "Glow.LampB": [("lampb", None)],
    "Glow": [("main", ("Glow",))],
    "Hardware.Belt": [("link*", None)],
    "Detail.Roller0": [("roller0", None)],
    "Detail.Roller1": [("roller1", None)],
}
GLOW = "#8c96a0"
# deep, so that the halos that swell over them in turn show
BLUE, RED_LIGHT = [(0.01, 0.04, 0.35), (0.02, 0.18, 0.8), (0.2, 0.5, 1.0)], [(0.3, 0.0, 0.0), (0.7, 0.03, 0.01), (1.0, 0.3, 0.2)]
WATER, WHITE = [(0.0, 0.14, 0.3), (0.02, 0.55, 0.72), (0.6, 0.95, 1.0)], [(0.7, 0.72, 0.8), (1.0, 1.0, 1.0)]


def glow_color(at):
    if at.z > 7.7:
        return (BLUE if at.y > -1.0 else RED_LIGHT), flicker(at, 1.2)
    if at.y > 20:
        return WHITE, flicker(at, 0.6)
    # the water with its bright, rolling top, and the dark air over it
    under = (WIN_Z0 + WIN_Z1) / 2 + 0.35 + 0.55 * math.sin(at.y * 0.7) + 0.28 * math.sin(at.y * 1.6) - at.z
    if under < 0:
        return WATER, 0.05
    return WATER, 1.0 if under < 0.55 else 0.25 + 0.5 * flicker(Vector((at.x, at.y * 0.7, at.z * 1.8)), 0.8)


SHADES = {"Glow": lit(GLOW, glow_color)}
PLAIN = 9000

PITCH, LINKS, R, Y0, ZC = 2.5, 41, 4.6, 18.4, -4.6
ROAD_R = 2.5
ROAD_Z = ZC - R + 0.5 + ROAD_R
ROAD_YS = (-10.4, -3.5, 3.5, 10.4)
SHIELDS = (-10.8, -5.4, 0.0, 5.4, 10.8)
# the tank window: from and to along y, and up and down
WIN_Y0, WIN_Y1, WIN_Z0, WIN_Z1 = -11.6, 5.6, 2.7, 6.1


def side(p, ch, x, out, pts, depth, chamfer=0.12):
    """A plate in the y, z plane whose back is at x and which grows towards `out` (1 or -1)."""
    flipped = [(y * out, z) for y, z in pts]
    if out < 0:
        flipped.reverse()
    p.slab(ch, frame((x, 0, 0), (0, out, 0), (0, 0, 1)), flipped, depth, chamfer)


def wall(s, x, y, z):
    return face((s * x, y, z), (0, s, 0), (0, 0, 1), (s, 0, 0))


def xs(p, ch, x0, x1, y, z, prof, sides=28):
    spun(p, ch, (x0, y, z), (x1, y, z), prof, sides)


def rim(p, ch, x0, x1, r0, r1, y=0, z=0, sides=36, c=0.15):
    L = abs(x1 - x0)
    prof = [(0, r1 - c), (c / L, r1), (1 - c / L, r1), (1, r1 - c), (1, r0 + c), (1 - c / L, r0), (c / L, r0), (0, r0 + c)]
    xs(p, ch, x0, x1, y, z, prof, sides)


def cyl(p, ch, x0, x1, y, z, r, sides=20, c=0.12):
    t = min(0.45, c / abs(x1 - x0))
    xs(p, ch, x0, x1, y, z, [(0, r - c), (t, r), (1 - t, r), (1, r - c)], sides)


def hexes(p, x, out, y, z, r, n, size, turn=0.0, ch="Detail"):
    for i in range(n):
        a = TAU * i / n + turn
        c = (y + math.sin(a) * r, z + math.cos(a) * r)
        xs(p, ch, x, x + out * size * 1.2, c[0], c[1], [(0, size), (0.7, size), (1, size * 0.7)], 6)


def radial(p, ch, x0, x1, a, r0, r1, w0, w1):
    d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
    pts = [d * r0 + t * w0, d * r1 + t * w1, d * r1 - t * w1, d * r0 - t * w0]
    p.loft(ch, FLAT, [[tuple(v + Vector((x, 0, 0))) for v in pts] for x in (x0, x1)])


def prism(p, ch, x0, x1, pts):
    p.loft(ch, FLAT, [[(x, y, z) for y, z in pts] for x in (x0, x1)])


def rounded(y0, y1, z0, z1, c):
    return [(y0 + c, z0), (y1 - c, z0), (y1, z0 + c), (y1, z1 - c), (y1 - c, z1), (y0 + c, z1), (y0, z1 - c), (y0, z0 + c)]


def link(q):
    """A link with two fat rubber road pads on a steel body, a guide horn inside and end connectors."""
    h = PITCH / 2
    prism(
        q, "Hardware", -4.4, 4.4, [(-h + 0.3, -0.3), (h - 0.3, -0.3), (h - 0.12, 0.0), (h - 0.12, 0.2), (-h + 0.12, 0.2), (-h + 0.12, 0.0)]
    )
    for x0, x1 in ((-4.25, -0.5), (0.5, 4.25)):
        prism(
            q,
            "Hardware",
            x0,
            x1,
            [(-h + 0.18, 0.18), (h - 0.18, 0.18), (h - 0.2, 0.5), (h - 0.42, 0.78), (-h + 0.42, 0.78), (-h + 0.2, 0.5)],
        )
        for x in (x0 + 0.8, x1 - 0.8):
            prism(q, "Detail", x - 0.14, x + 0.14, [(-0.5, 0.74), (0.5, 0.74), (0.4, 0.82), (-0.4, 0.82)])
    for s in (-1, 1):
        prism(
            q,
            "Detail",
            s * 4.35,
            s * 5.15,
            [(h - 0.75, -0.4), (h + 0.55, -0.4), (h + 0.75, 0.0), (h + 0.55, 0.4), (h - 0.75, 0.4), (h - 0.95, 0.0)],
        )
        spun(q, "Primary", (s * 5.15, h - 0.1, 0.0), (s * 5.35, h - 0.1, 0.0), [(0, 0.26), (1, 0.18)], 6)
    q.loft(
        "Detail",
        FLAT,
        [[(x, y, z) for x, y in box(-0.28 * k, -0.6 * k, 0.28 * k, 0.6 * k, 0.1 * k)] for z, k in ((-0.25, 1.0), (-0.55, 0.55))],
    )


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 4.4, [(-h + 0.1, -0.3), (h - 0.1, -0.3), (h - 0.1, 0.2), (-h + 0.1, 0.2)])
    for s in (-1, 1):
        slab(q, "Hardware", 1.88, [(-h + 0.18, 0.18), (h - 0.18, 0.18), (h - 0.42, 0.8), (-h + 0.42, 0.8)], s * 2.37)
        slab(q, "Detail", 0.4, [(h - 0.85, -0.4), (h + 0.65, -0.4), (h + 0.65, 0.4), (h - 0.85, 0.4)], s * 4.75)


def end_wheel(q, teeth):
    """The two end wheels: a white dish with a blue ring of five openings. The rear one has teeth."""
    w = R - 0.5
    for s in (-1, 1):
        rim(q, "Primary", s * 2.4, s * 3.5, 2.5, w - 0.4, sides=40)
        rim(q, "Detail", s * 2.8, s * 3.6, w - 0.6, w, sides=40, c=0.12)
        if teeth:
            n = round(TAU * R / PITCH)
            for i in range(n):
                radial(q, "Detail", s * 3.0, s * 3.5, TAU * i / n, w - 0.2, R - 0.1, 0.45, 0.16)
        for i in range(5):
            a = TAU * i / 5
            radial(q, "Secondary", s * 2.8, s * 3.8, a, 1.2, 3.0, 0.5, 0.8)
        hexes(q, s * 3.55, s, 0, 0, 3.3, 10, 0.2, TAU / 20)
        xs(q, "Primary", s * 3.0, s * 4.3, 0, 0, [(0, 1.8), (0.55, 1.75), (0.8, 1.2), (1, 0.5)], 24)
        xs(q, "Accent", s * 4.2, s * 4.75, 0, 0, [(0, 0.7), (0.6, 0.65), (1, 0.3)], 6)
        radial(q, "Red", s * 4.3, s * 4.55, 0.3, 0.8, 1.55, 0.16, 0.16)
    cyl(q, "Hardware", -2.6, 2.6, 0, 0, 1.6)


def sprocket(q):
    end_wheel(q, True)


def idler(q):
    end_wheel(q, False)


def road(q):
    """A road wheel: a rubber tyre on a white disc with a yellow hub."""
    for s in (-1, 1):
        xs(q, "Hardware", s * 0.9, s * 3.6, 0, 0, [(0, ROAD_R - 0.3), (0.12, ROAD_R), (0.88, ROAD_R), (1, ROAD_R - 0.3)], 32)
        rim(q, "Primary", s * 3.4, s * 3.85, 1.2, 1.85, sides=28, c=0.1)
        xs(q, "Secondary", s * 3.45, s * 3.65, 0, 0, [(0, 1.4), (1, 1.35)], 28)
        hexes(q, s * 3.65, s, 0, 0, 1.0, 6, 0.18)
        xs(q, "Accent", s * 3.6, s * 4.3, 0, 0, [(0, 0.6), (0.7, 0.55), (1, 0.25)], 12)
    cyl(q, "Detail", -1.0, 1.0, 0, 0, 0.9)


def chassis(p):
    prism(p, "Hardware", -0.7, 0.7, [(-17.0, -4.2), (-13.5, -2.0), (14.5, -2.0), (17.5, -4.2), (13.0, -5.0), (-13.0, -5.0)])
    for y in ROAD_YS:
        cyl(p, "Detail", -4.6, 4.6, y, ROAD_Z, 0.4, 10)
        for s in (-1, 1):
            side(p, "Secondary", s * 4.4, s, [(y - 0.6, ROAD_Z), (y + 0.6, ROAD_Z), (y + 1.6, -2.0), (y + 0.4, -2.0)], 0.4, 0.1)
    for y in (-Y0, Y0):
        cyl(p, "Detail", -4.2, 4.2, y, ZC, 0.5, 10)
        back = -1 if y < 0 else 1
        for s in (-1, 1):
            arm = [(y - back * 5.5, -2.6), (y, ZC - 0.7), (y + back * 0.7, ZC), (y, ZC + 0.7), (y - back * 5.5, -0.8)]
            if back < 0:
                arm.reverse()
            side(p, "Hardware", s * 0.7, s, arm, 0.6, 0.12)
    # the deck over the belt, with a yellow edge
    for s in (-1, 1):
        side(p, "Secondary", s * 5.0, s, [(-19.5, 0.95), (21.0, 0.95), (21.0, 1.9), (-19.5, 1.9)], 0.75, 0.2)
        side(p, "Accent", s * 5.72, s, [(-19.0, 1.2), (20.6, 1.2), (20.6, 1.55), (-19.0, 1.55)], 0.14, 0.04)
    prism(p, "Hardware", -5.1, 5.1, [(-19.5, 0.95), (21.0, 0.95), (21.0, 1.5), (-19.5, 1.5)])


def shields(p):
    """A wall of riot shields along each flank: frames round clear panes, a hand bar, rivets and the hooks they hang on."""
    for s in (-1, 1):
        for i, y in enumerate(SHIELDS):
            z0, z1 = -6.1, 0.85
            x = 6.35
            way = [(s * x, a, b) for a, b in rounded(y - 2.5, y + 2.5, z0, z1, 1.0)]
            pipe(p, "Detail", way + way[:1], 0.24, 8, 1)
            # a band across the lower part, hi-vis, and the slot to look through
            side(
                p,
                "Accent" if i % 2 == 0 else "Primary",
                s * (x - 0.1),
                s,
                [(y - 2.4, -4.6), (y + 2.4, -4.6), (y + 2.4, -3.5), (y - 2.4, -3.5)],
                0.25,
                0.08,
            )
            for k in range(3):
                side(
                    p,
                    "Hardware",
                    s * (x + 0.12),
                    s,
                    [(y - 1.9 + k * 1.4, -4.55), (y - 1.3 + k * 1.4, -4.55), (y - 0.7 + k * 1.4, -3.55), (y - 1.3 + k * 1.4, -3.55)],
                    0.08,
                    0.02,
                )
            slot = [(s * (x + 0.05), a, b) for a, b in rounded(y - 1.5, y + 1.5, -1.4, -0.4, 0.3)]
            pipe(p, "Hardware", slot + slot[:1], 0.13, 6, 1)
            for yy in (y - 2.1, y + 2.1):
                for z in (-5.3, -2.6, -0.1):
                    hexes(p, s * (x + 0.1), s, yy, z, 0.01, 1, 0.2)
            # the clear pane itself only shows where it is thick: its two side edges and a broad gleam in the top corner
            for yy in (y - 2.25, y + 2.25):
                side(p, "Ivory", s * (x - 0.05), s, [(yy - 0.22, -5.2), (yy + 0.22, -5.2), (yy + 0.22, -0.05), (yy - 0.22, -0.05)], 0.2, 0.08)
            side(p, "Ivory", s * (x - 0.05), s, [(y - 2.1, -2.9), (y - 2.1, -2.0), (y - 0.9, -0.05), (y + 0.1, -0.05)], 0.12, 0.04)
            # the hooks over the deck edge
            for yy in (y - 1.4, y + 1.4):
                pipe(p, "Hardware", [(s * x, yy, 0.7), (s * x, yy, 1.8), (s * 5.7, yy, 2.15), (s * 5.3, yy, 1.9)], 0.22, 6, 2)


def water(p, s, wide=18, high=7):
    """The window: a fine grid, so that its points can draw the water line."""
    bm = p.mesh["Glow"]
    made = []
    for i in range(wide + 1):
        y = WIN_Y0 + (WIN_Y1 - WIN_Y0) * i / wide
        cut = max(0, 0.8 - min(y - WIN_Y0, WIN_Y1 - y))
        low, top = WIN_Z0 + cut, WIN_Z1 - cut
        made.append([bm.verts.new((s * 5.16, y, low + (top - low) * j / high)) for j in range(high + 1)])
    for one, two in zip(made, made[1:]):
        for j in range(high):
            quad = (one[j], two[j], two[j + 1], one[j + 1])
            bm.faces.new(quad if s > 0 else quad[::-1])


def tank(p, b):
    """The water tank with its long window on each side, filler hatches, straps and a checker band."""
    section = lambda y, k: [
        (x * k, y, 4.4 + z * k)
        for x, z in ((-3.9, -3.0), (3.9, -3.0), (5.0, -2.0), (5.0, 2.0), (3.9, 3.1), (-3.9, 3.1), (-5.0, 2.0), (-5.0, -2.0))
    ]
    p.loft("Primary", FLAT, [section(-14.2, 0.8), section(-13.4, 1.0), section(7.8, 1.0), section(8.6, 0.8)])
    for y in (-13.0, 7.1):
        p.loft("Secondary", FLAT, [section(y - 0.45, 1.01), section(y - 0.35, 1.06), section(y + 0.35, 1.06), section(y + 0.45, 1.01)])
    mid = (WIN_Y0 + WIN_Y1) / 2
    for s in (-1, 1):
        water(p, s)
        way = [(s * 5.25, a, c) for a, c in rounded(WIN_Y0 - 0.15, WIN_Y1 + 0.15, WIN_Z0 - 0.15, WIN_Z1 + 0.15, 0.9)]
        pipe(p, "Secondary", way + way[:1], 0.42, 8, 1)
        for k in range(12):
            y = WIN_Y0 + 0.6 + k * (WIN_Y1 - WIN_Y0 - 1.2) / 11
            for z in (WIN_Z0 - 0.15, WIN_Z1 + 0.15):
                hexes(p, s * 5.6, s, y, z, 0.01, 1, 0.18)
        for y in (-7.3, -3.0, 1.3):  # window posts with level marks
            side(p, "Detail", s * 5.2, s, [(y - 0.16, WIN_Z0), (y + 0.16, WIN_Z0), (y + 0.16, WIN_Z1), (y - 0.16, WIN_Z1)], 0.4, 0.08)
            for k in range(4):
                side(
                    p,
                    "Hardware",
                    s * 5.6,
                    s,
                    [(y - 0.45, 3.1 + k * 0.8), (y + 0.45, 3.1 + k * 0.8), (y + 0.45, 3.25 + k * 0.8), (y - 0.45, 3.25 + k * 0.8)],
                    0.08,
                    0.02,
                )
        # two rows of blue and white squares under the window
        for k in range(30):
            y = -12.4 + k * 0.66
            side(
                p,
                "Secondary",
                s * 5.0,
                s,
                [
                    (y, 1.95 if k % 2 else 1.6),
                    (y + 0.66, 1.95 if k % 2 else 1.6),
                    (y + 0.66, 2.3 if k % 2 else 1.95),
                    (y, 2.3 if k % 2 else 1.95),
                ],
                0.12,
                0.02,
            )
        # the pipe from the tank down to the pump
        pipe(p, "Detail", [(s * 4.6, 6.6, 6.4), (s * 5.55, 6.6, 5.6), (s * 5.6, 6.7, 2.5), (s * 5.2, 8.0, 1.9)], 0.34, 10, 4)
        rim(p, "Red", s * 5.75, s * 6.15, 0.55, 0.85, 6.66, 4.2, 16, 0.08)
        for a in (0.0, math.pi / 2):
            radial_at = Vector((s * 5.95, 6.66, 4.2))
            d = Vector((0, math.cos(a), math.sin(a))) * 0.62
            pipe(p, "Red", [radial_at - d, radial_at + d], 0.1, 5, 1)
    for y in (-9.0, 2.0):
        spun(p, "Secondary", (0, y, 7.3), (0, y, 8.0), [(0, 1.7), (0.6, 1.65), (1, 1.4)], 24)
    b.spots["window"] = [WIN_Y0, WIN_Y1, WIN_Z0, WIN_Z1]


def nose(p, b):
    """The armored nose: sloped plates, caged windows, a bumper bar, headlights and two spray nozzles that wet the road."""
    prism(p, "Primary", -4.9, 4.9, [(9.0, 1.9), (20.6, 1.9), (21.3, 2.9), (21.3, 3.7), (17.0, 7.6), (9.4, 7.6), (9.0, 7.0)])
    for s in (-1, 1):
        side(p, "Secondary", s * 4.9, s, [(9.8, 2.2), (20.2, 2.2), (20.6, 3.4), (19.4, 4.2), (9.8, 4.2)], 0.3, 0.1)
        window = [(10.2, 4.6), (18.6, 4.6), (16.6, 6.9), (10.2, 6.9)]
        side(p, "Hardware", s * 4.9, s, window, 0.28, 0.1)
        for k in range(8):
            y = 10.8 + k * 0.95
            top = min(6.9, 6.9 - (y - 16.6) * 1.15)
            pipe(p, "Detail", [(s * 5.3, y, 4.6), (s * 5.3, y, top)], 0.1, 5, 1)
        for z in (5.35, 6.15):
            pipe(p, "Detail", [(s * 5.36, 10.3, z), (s * 5.36, 17.9 if z < 6 else 17.2, z)], 0.1, 5, 1)
        for y in (10.0, 12.5, 15.0, 17.5, 19.8):
            hexes(p, s * 5.2, s, y, 2.6, 0.01, 1, 0.22)
        # headlights on the lower nose
        spun(p, "Hardware", (s * 3.5, 20.7, 2.9), (s * 3.5, 21.7, 2.9), [(0, 0.8), (0.3, 1.0), (1, 1.05)], 18)
        spun(p, "Glow", (s * 3.5, 21.65, 2.9), (s * 3.5, 21.95, 2.9), [(0, 0.82), (1, 0.6)], 18)
        for k in (-0.35, 0.35):
            pipe(p, "Detail", [(s * 3.5 - 1.0, 22.05, 2.9 + k), (s * 3.5 + 1.0, 22.05, 2.9 + k)], 0.09, 5, 1)
        # spray nozzles under the nose, on their pipe
        pipe(p, "Detail", [(s * 4.6, 19.5, 1.2), (s * 4.7, 21.8, 0.9), (s * 4.5, 22.7, 0.2)], 0.3, 8, 3)
        spun(p, "Accent", (s * 4.5, 22.6, 0.35), (s * 4.4, 23.2, -0.5), [(0, 0.4), (0.5, 0.45), (1, 0.75)], 14)
    pipe(p, "Accent", [(-5.2, 21.0, 0.6), (-4.0, 22.6, 0.6), (4.0, 22.6, 0.6), (5.2, 21.0, 0.6)], 0.5, 10, 1)
    for x in (-3.0, 0.0, 3.0):
        pipe(p, "Hardware", [(x, 22.6, 0.6), (x, 21.2, 2.2)], 0.3, 8, 1)
        spun(p, "Hardware", (x - 0.35, 22.6, 0.6), (x + 0.35, 22.6, 0.6), [(0, 0.62), (1, 0.62)], 12)
    # the windscreen with its grille
    across_ = face((0, 19.15, 5.65), (1, 0, 0), (0, -4.3, 3.9), (0, 3.9, 4.3))
    p.slab("Hardware", across_, box(-4.0, -1.8, 4.0, 1.8, 0.5), 0.25, 0.08)
    for k in range(9):
        p.slab("Detail", across_ @ Matrix.Translation((-3.6 + k * 0.9, 0, 0.3)), box(-0.09, -1.75, 0.09, 1.75), 0.18, 0.04)
    b.spots["nozzles"] = [[s * 4.4, 23.2, -0.55] for s in (-1, 1)]
    b.spots["lamps"] = [[s * 3.5, 22.3, 2.9] for s in (-1, 1)]


def reel(p):
    """The back: a pump block with its flywheel cover and a hose reel on each side."""
    prism(p, "Secondary", -3.6, 3.6, [(-19.8, 1.6), (-14.6, 1.6), (-14.6, 5.4), (-18.4, 5.4), (-19.8, 4.2)])
    for k in range(5):
        p.slab("Hardware", frame((0, -19.82, 2.2 + k * 0.45), X, Z), box(-2.8, -0.12, 2.8, 0.12), 0.15, 0.03)
    for s in (-1, 1):
        for x in (s * 3.8, s * 5.7):
            rim(p, "Red", x, x + s * 0.35, 1.7, 2.45, -17.2, 4.3, 30, 0.08)
            for k in range(4):
                radial_from = Vector((x + s * 0.17, -17.2, 4.3))
                d = Vector((0, math.cos(k * math.pi / 4), math.sin(k * math.pi / 4))) * 2.0
                pipe(p, "Red", [radial_from - d, radial_from + d], 0.16, 5, 1)
        cyl(p, "Detail", s * 3.6, s * 6.4, -17.2, 4.3, 0.45, 10)
        for k in range(6):
            x = s * (4.35 + 0.27 * k)
            way = [
                (x, -17.2 + math.cos(a) * (1.55 + 0.04 * (k % 2)), 4.3 + math.sin(a) * (1.55 + 0.04 * (k % 2)))
                for a in (TAU * i / 24 for i in range(25))
            ]
            pipe(p, "Accent", way, 0.2, 6, 1)
        hexes(p, s * 6.4, s, -17.2, 4.3, 0.01, 1, 0.5)
        pipe(p, "Accent", [(s * 5.0, -15.8, 3.6), (s * 5.4, -14.6, 1.9), (s * 5.7, -13.2, 2.3)], 0.2, 8, 3)
        spun(p, "Detail", (s * 5.7, -13.3, 2.3), (s * 5.75, -12.2, 2.35), [(0, 0.3), (0.5, 0.22), (0.6, 0.42), (1, 0.34)], 10)
        side(p, "Hardware", s * 3.4, s, [(-18.2, 1.6), (-16.2, 1.6), (-17.0, 3.6), (-17.6, 3.6)], 0.45, 0.1)
        spun(p, "Red", (s * 3.0, -19.6, 4.75), (s * 3.0, -20.2, 4.75), [(0, 0.7), (0.5, 0.65), (1, 0.3)], 14)


def topside(p, lamp_a, lamp_b):
    """The mounting plate, and a light bar down each side of it: red and blue blocks in clear housings."""
    p.slab("Hardware", frame((0, -1.0, 9.0), X, Y), box(-4.6, -9.0, 4.6, 9.0, 1.2), 1.0, 0.18)
    for y in (-9.0, 2.0):
        for x in (-3.6, 3.6):
            pipe(p, "Secondary", [(x, y, 7.2), (x, y, 9.2)], 0.55, 10, 1)
    for s in (-1, 1):
        side(p, "Hardware", s * 4.5, s, [(-12.0, 7.55), (10.6, 7.55), (10.6, 8.15), (-12.0, 8.15)], 1.8, 0.16)
        for i in range(8):
            y = -10.6 + i * 2.85
            q = lamp_a if (i // 2) % 2 == 0 else lamp_b
            q.slab("Glow", frame((s * 5.4, y, 8.1), X, Y), box(-0.8, -1.1, 0.8, 1.1, 0.45), 1.15, 0.35)
            p.slab("Detail", frame((s * 5.4, y + 1.42, 8.1), X, Y), box(-0.9, -0.2, 0.9, 0.2, 0.08), 1.35, 0.08)
        for y in (-12.0, 10.6):
            p.slab("Primary", frame((s * 5.4, y, 8.1), X, Y), box(-0.95, -0.45, 0.95, 0.45, 0.2), 1.4, 0.18)


def build():
    b = Remake("RiotTrack", (14, 48, 20), PAINTS, MESHES)
    b.round = (1, 2)
    p = b.main
    chassis(p)
    shields(p)
    tank(p, b)
    nose(p, b)
    reel(p)
    topside(p, b.node("lampa", (0, 0, 0), None, 0.05), b.node("lampb", (0, 0, 0), None, 0.05))
    belt(b, LINKS, link, plain_link)
    wheels = [("roller0", sprocket, (0, -Y0, ZC), R), ("roller1", idler, (0, Y0, ZC), R)]
    wheels += [(f"roller{2 + i}", road, (0, y, ROAD_Z), ROAD_R) for i, y in enumerate(ROAD_YS)]
    for name, make, at, _ in wheels:
        make(b.node(name, at, soft=0))
    chips(p, 40, 3, "Primary", 0.7)
    chips(p, 30, 4, "Secondary", 0.7)
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [[name, r] for name, _, _, r in wheels]
    b.spots["shields"] = list(SHIELDS)
    b.shine = dict(
        Primary=(0.25, 0.38),
        Secondary=(0.35, 0.36),
        Accent=(0.2, 0.45),
        Hardware=(0.3, 0.6),
        Detail=(0.85, 0.3),
        Red=(0.3, 0.4),
    )
    return b
