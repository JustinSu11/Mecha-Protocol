"""Riot wheel, "Armored Wheel". A police run-flat: a honeycomb tyre that holds no air, so no bullet can flatten it, with three open
riot shield frames bolted over each face. Red and blue light sits in the cells, and the hub carries a
light bar that always stays level. The axle is x, +x is the outer side, the mech is on top"""

from kit.remake import *  # noqa: F403
from kit.remake import linear

GRADE = "Riot"
PAINTS = dict(
    Primary="#e8e9ee",
    Accent="#1f3f9e",
    Hardware="#17181f",
    Detail="#8f98a8",
    Gold="#f2c318",
    Red="#c8241c",
)
MESHES = {
    "Glow.Fork": [("bar*", ("Glow",))],
    "Glow": [("lamp", ("Glow",))],
    "Detail.Fork": [("main", None)],
    "Primary": [("*", ("Primary", "Accent"))],
    "Detail": [("*", ("Detail", "Hardware", "Gold", "Red"))],
}
# The points give the glow its color, so the mesh itself is white.
GLOW = "#ffffff"
PLAIN = 9000


def police(point, _facing):
    """Red and blue. Half of the cells are red and half blue, and the light bar is the other way round."""
    bar = point.x > 3
    red = (point.y > 0) == bar
    a = math.atan2(point.z, point.y)
    # The cells are dark but for a third of the ring, which is bright in its middle and rolls around with the wheel.
    third = math.cos((a - math.pi / 2) * 1.5) if abs(a - math.pi / 2) < math.pi / 3 else 0.0
    level = 1.0 if bar else 0.2 + 0.8 * third
    return tuple(c * level for c in linear("#ff2a20" if red else "#2450ff"))


SHADES = {"Glow": police}
# The honeycomb: so many cells around, and the radius of each row of cell middles.
CELLS, ROWS = 22, (6.0, 7.6, 9.2)


def W(a, r, x=0):
    """A spot on the wheel: angle around the axle (a quarter turn is up), distance from it, place along it."""
    return Vector((x, math.cos(a) * r, math.sin(a) * r))


def lathe(q, ch, prof, n=88):
    """A ring around the axle from (x, r) points."""
    q.loft(ch, FLAT, [[tuple(W(TAU * i / n, r, x)) for i in range(n)] for x, r in prof + prof[:1]], False)


def side(a, r, x, s):
    """A plane on a face of the wheel, looking out along s: its first axis runs around, its second away from the axle."""
    return face(W(a, r, x), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))


def sector(q, ch, r0, r1, a0, a1, x0, x1, n=8, cut=0.12):
    """A piece of a ring with chamfered faces."""
    rings = []
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        rings.append(
            [
                tuple(W(a, r, x))
                for r, x in (
                    (r0 + cut, x0),
                    (r1 - cut, x0),
                    (r1, x0 + cut),
                    (r1, x1 - cut),
                    (r1 - cut, x1),
                    (r0 + cut, x1),
                    (r0, x1 - cut),
                    (r0, x0 + cut),
                )
            ]
        )
    q.loft(ch, FLAT, rings)


def wall(q, ch, p, p2, thick, x0, x1):
    """One wall of a cell: a plate from p to p2 (points of the y z plane) that runs through the tyre."""
    d = (p2 - p).normalized()
    n = Vector((0, -d.z, d.y)) * thick / 2
    a, b = p - d * thick * 0.3, p2 + d * thick * 0.3
    q.loft(ch, FLAT, [[tuple(v + Vector((x, 0, 0))) for v in (a - n, b - n, b + n, a + n)] for x in (x0, x1)])


def honeycomb(w, trim):
    """Every wall once: hexagons that point towards the axle and away from it."""
    seen, dr = set(), ROWS[1] - ROWS[0]
    for k, r in enumerate(ROWS):
        for i in range(CELLS):
            u = i + 0.5 * (k % 2)
            corners = [
                (u, r + dr * 2 / 3),
                (u + 0.5, r + dr / 3),
                (u + 0.5, r - dr / 3),
                (u, r - dr * 2 / 3),
                (u - 0.5, r - dr / 3),
                (u - 0.5, r + dr / 3),
            ]
            for c0, c1 in zip(corners, corners[1:] + corners[:1]):
                key = frozenset((round((c[0] % CELLS) * 2), round(c[1], 1)) for c in (c0, c1))
                if key in seen:
                    continue
                seen.add(key)
                p0, p1 = (W(TAU * c[0] / CELLS, min(10.2, max(5.2, c[1]))) for c in (c0, c1))
                if (p1 - p0).length < 0.15:
                    continue
                wall(w, "Hardware", p0, p1, 0.3, -2.35, 2.35)
                for s in (1, -1):  # a worn edge that catches the light
                    wall(trim, "Detail", p0, p1, 0.12, s * 2.33, s * 2.5)


def lit_cells(q):
    """A lit hexagon in each cell of the outer face. They are flat and few, so that the plain model keeps them all, and they
    still read as a honeycomb there, where the thin walls are left out."""
    dr = ROWS[1] - ROWS[0]
    for k, r in enumerate(ROWS):
        for i in range(CELLS):
            u = i + 0.5 * (k % 2)
            corners = [(0, 2 / 3), (-0.5, 1 / 3), (-0.5, -1 / 3), (0, -2 / 3), (0.5, -1 / 3), (0.5, 1 / 3)]
            points = [W(TAU * (u + c * 0.76) / CELLS, min(9.9, max(5.4, r + h * dr * 0.8)), 2.0) for c, h in corners]
            mesh = q.mesh["Glow"]
            face_ = mesh.faces.new([mesh.verts.new(v) for v in points])
            face_.normal_update()
            if face_.normal.x < 0:
                face_.normal_flip()


def shield(w, trim, a, s):
    """The curved frame of a riot shield over a third of a face: open, so the lit cells show. A black rubber edge with a thin pale
    lip inside it, steel clamps and a white strap."""
    half = math.radians(39)

    def bulge(r):
        return s * (3.55 + 0.55 * (1 - ((r - 7.6) / 2.5) ** 2))

    radii = [5.25 + (9.95 - 5.25) * i / 8 for i in range(9)]
    for q, grow, thick, ch, out in ((w, 0.0, 0.24, "Hardware", 0.0), (trim, 0.32, 0.08, "Detail", 0.12)):
        h, r0, r1 = half - grow / 7.6, 5.25 + grow, 9.95 - grow
        rs = [r0 + (r1 - r0) * i / 8 for i in range(9)]
        edge = [W(a - h + 2 * h * k / 12, r1, bulge(r1) + s * out) for k in range(13)]
        edge += [W(a + h, r, bulge(r) + s * out) for r in reversed(rs)]
        edge += [W(a + h - 2 * h * k / 12, r0, bulge(r0) + s * out) for k in range(13)]
        edge += [W(a - h, r, bulge(r) + s * out) for r in rs]
        pipe(q, ch, edge + edge[:2], thick, 8, 1)
    for b in (a - half, a + half):
        for r in (radii[1], radii[7]):
            f = side(b, r, bulge(r) - s * 0.1, s)
            w.slab("Detail", f, box(-0.42, -0.55, 0.42, 0.55, 0.16), 0.42, 0.09)
            w.bolt(f, 0, 0, 0.36, 0.2, "Gold")
    # a white name strap across the upper third, without a name on it, from one side of the frame to the other
    sector(w, "Primary", 8.55, 9.05, a - half, a + half, bulge(8.8) - s * 0.02, bulge(8.8) + s * 0.16, 12, 0.05)
    for k in (-0.6, 0.6):
        w.bolt(side(a + half * k, 8.8, bulge(8.8) + s * 0.12, s), 0, 0, 0, 0.22, "Detail")
    for j in range(7):  # the dashes of its lettering
        sector(
            trim,
            "Accent",
            8.65,
            8.95,
            a - 0.26 + j * 0.076,
            a - 0.26 + j * 0.076 + 0.045,
            bulge(8.8) + s * 0.14,
            bulge(8.8) + s * 0.21,
            1,
            0.02,
        )


def build():
    b = Remake("RiotWheel", (10, 24, 24), PAINTS, MESHES)
    p = b.main
    w = b.node("wheel", (0, 0, 0), None, 0.05)
    # the fine trims only show close up, so that the plain model keeps its cells
    trim = b.node("trim", (0, 0, 0), None, 0.03, ornament=True)
    honeycomb(trim, trim)
    lit_cells(b.node("lamp", (0, 0, 0), None, 0))
    # the steel rim inside the honeycomb, bolted
    lathe(w, "Detail", [(-2.7, 4.55), (-2.7, 5.15), (-2.45, 5.35), (2.45, 5.35), (2.7, 5.15), (2.7, 4.55)])
    for s in (1, -1):
        lathe(w, "Accent", [(s * 2.68, 4.45), (s * 2.95, 4.5), (s * 2.95, 5.0), (s * 2.68, 5.1)])
        for i in range(16):
            w.bolt(side(TAU * i / 16, 4.75, s * 2.92, s), 0, 0, 0, 0.2, "Detail")
    # the rubber carcass around the honeycomb, and two staggered rows of chevron blocks on it
    lathe(w, "Hardware", [(-3.3, 10.2), (-3.75, 10.55), (-3.75, 11.0), (-3.2, 11.3), (3.2, 11.3), (3.75, 11.0), (3.75, 10.55), (3.3, 10.2)])
    for i in range(26):
        for s in (1, -1):
            a = TAU * (i + (0.25 if s > 0 else -0.25)) / 26
            w.loft(
                "Hardware",
                FLAT,
                [
                    [tuple(W(a + twist - half, r, x)), tuple(W(a + twist + half, r, x))]
                    + [tuple(W(a + twist + half * 0.75, r + high, x)), tuple(W(a + twist - half * 0.75, r + high, x))]
                    for x, twist, half, r, high in (
                        (s * 0.12, 0.0, 0.075, 11.15, 0.8),
                        (s * 1.7, 0.05, 0.085, 11.15, 0.82),
                        (s * 3.35, 0.14, 0.085, 11.0, 0.65),
                    )
                ],
            )
        w.bolt(
            face(W(TAU * (i + 0.5) / 26, 11.3), X, W(TAU * (i + 0.5) / 26 + math.pi / 2, 1), W(TAU * (i + 0.5) / 26, 1)),
            0,
            0,
            0,
            0.3,
            "Detail",
        )
    # the police checker around both shoulders, in a steel channel
    for s in (1, -1):
        lathe(w, "Detail", [(s * 3.5, 9.9), (s * 3.98, 9.95), (s * 3.98, 10.12), (s * 3.6, 10.2)])
        lathe(w, "Detail", [(s * 3.6, 11.12), (s * 3.98, 11.2), (s * 3.98, 11.36), (s * 3.5, 11.45)])
        for i in range(40):
            for row, (r0, r1) in enumerate(((10.12, 10.64), (10.66, 11.18))):
                a = TAU * i / 40
                wall(
                    w,
                    "Accent" if (i + row) % 2 else "Primary",
                    W(a + 0.019, (r0 + r1) / 2),
                    W(a + TAU / 40 - 0.019, (r0 + r1) / 2),
                    r1 - r0,
                    s * 3.5,
                    s * 3.92,
                )
        for k in range(3):
            shield(w, trim, TAU * k / 3 + (0.35 if s > 0 else 0.35 + math.pi / 3), s)
    hub(b, p)
    fork(p)
    b.shine = dict(
        Primary=(0.15, 0.3),
        Accent=(0.5, 0.28),
        Hardware=(0.25, 0.55),
        Detail=(0.9, 0.3),
        Gold=(0.9, 0.3),
        Red=(0.3, 0.2),
    )
    return b


def hub(b, p):
    """The still hub on the outer side: a white and navy cover, and a light bar across it that never turns."""
    spun(p, "Hardware", (-2.6, 0, 0), (3.2, 0, 0), [(0, 2.0), (1, 2.0)], 24)
    spun(p, "Primary", (2.9, 0, 0), (4.0, 0, 0), [(0, 4.15), (0.55, 4.25), (0.8, 4.0), (1, 3.55)], 48)
    lathe(p, "Accent", [(3.85, 2.85), (4.12, 2.95), (4.12, 3.55), (3.85, 3.65)], 56)
    lathe(p, "Detail", [(3.3, 4.05), (3.75, 4.2), (3.75, 4.42), (3.2, 4.45)], 56)
    boltring(p, Vector((4.08, 0, 0)), Y, Z, 3.25, 12, 0.2, TAU / 24)
    # a hazard plate under the bar and a vented plate over it
    stripes(p, face((4.02, 0, -2.0), Y, Z, X), 3.6, 0.9, 6)
    p.slab("Hardware", face((3.98, 0, 2.05), Y, Z, X), box(-2.1, -0.75, 2.1, 0.75, 0.4), 0.22, 0.06)
    for i in range(7):
        p.slab("Detail", face((4.18, -1.5 + 0.5 * i, 2.05), Y, Z, X), box(-0.12, -0.55, 0.12, 0.55, 0.08), 0.12, 0.03)
    # the light bar: a black base, three lenses to each side, a white takedown lamp in the middle
    p.slab("Hardware", face((3.9, 0, 0), Y, Z, X), box(-5.0, -1.15, 5.0, 1.15, 0.4), 0.45, 0.1)
    for s, name in ((1, "barRed"), (-1, "barBlue")):
        lens = b.node(name, (0, 0, 0), None, 0)
        for k in range(3):
            y = s * (1.45 + 1.22 * k)
            lens.slab("Glow", face((4.3, y, 0), Y, Z, X), box(-0.52, -0.82, 0.52, 0.82, 0.3), 0.66, 0.26)
            p.slab("Detail", face((4.3, y + s * 0.61, 0), Y, Z, X), box(-0.09, -1.0, 0.09, 1.0, 0.05), 0.55, 0.04)
        p.slab("Detail", face((4.25, s * 5.0, 0), Y, Z, X), box(-0.22, -1.05, 0.22, 1.05, 0.18), 0.68, 0.14)
        for z in (-1, 1):
            p.slab("Detail", face((4.3, s * 2.9, z * 0.99), Y, Z, X), box(-2.1, -0.1, 2.1, 0.1, 0.05), 0.5, 0.04)
    spun(p, "Detail", (4.2, 0, 0), (4.85, 0, 0), [(0, 0.82), (0.6, 0.82), (0.8, 0.7), (1, 0.62)], 20)
    spun(p, "Primary", (4.75, 0, 0), (4.98, 0, 0), [(0, 0.55), (0.6, 0.48), (1, 0.2)], 20)


def fork(p):
    """The still fork on the inner side, from a police motorcycle: two fat tubes with sliders, a brace, a caliper and a searchlight."""
    spun(p, "Hardware", (-4.9, 0, 0), (-2.5, 0, 0), [(0, 1.5), (0.1, 1.9), (0.6, 1.9), (0.65, 1.4), (1, 1.4)], 24)
    boltring(p, Vector((-4.9, 0, 0)), (0, -1, 0), (0, 0, 1), 1.35, 8, 0.2)
    spun(p, "Gold", (-4.95, 0, 0), (-5.0, 0, 0), [(0, 0.7), (1, 0.55)], 6)
    for y in (-1.7, 1.7):
        spun(p, "Primary", (-4.15, y * 0.55, -0.9), (-4.15, y, 5.2), [(0, 0.55), (0.06, 0.78), (0.94, 0.78), (1, 0.62)], 16)
        spun(p, "Detail", (-4.15, y, 5.0), (-4.15, y * 1.12, 10.0), [(0, 0.5), (1, 0.5)], 16)
        for t in (0.24, 0.34, 0.44, 0.54, 0.64):  # the gaiter's ribs
            at = Vector((-4.15, y * (1 + 0.12 * t), 5.0 + 5.0 * t))
            spun(p, "Hardware", at, at + Vector((0, y * 0.012, 0.36)), [(0, 0.55), (0.5, 0.78), (1, 0.55)], 16)
        spun(p, "Accent", (-4.15, y * 0.85, 3.4), (-4.15, y * 0.94, 4.5), [(0, 0.8), (0.15, 0.95), (0.85, 0.95), (1, 0.8)], 16)
        spun(p, "Gold", (-4.15, y * 1.11, 9.6), (-4.15, y * 1.13, 10.4), [(0, 0.66), (0.5, 0.74), (1, 0.62)], 8)
    # the clamps that hold both tubes, and the neck into the mounting plate
    for z, h in ((5.6, 0.55), (10.4, 0.75)):
        p.slab("Hardware", face((-4.55, 0, z), (0, -1, 0), Z, (-1, 0, 0)), box(-2.55, -h, 2.55, h, 0.3), 0.3, 0.08)
        for y in (-1.9, 0, 1.9):
            p.bolt(face((-4.84, y, z), (0, -1, 0), Z, (-1, 0, 0)), 0, 0, 0, 0.22, "Detail")
    pipe(p, "Hardware", [(-4.1, 0, 10.4), (-3.5, 0, 11.2), (-2.2, 0, 11.7)], 0.95, 10, 4)
    p.slab("Hardware", frame((0, 0, 11.45), X, Y), box(-4.8, -3.4, 2.4, 3.4, 0.9), 0.55, 0.12)
    for x in (-3.8, 1.4):
        for y in (-2.5, 2.5):
            p.bolt(frame((x, y, 11.45), Y, X), 0, 0, 0, 0.3, "Gold")
    stripes(p, face((-4.82, 0, 11.7), (0, -1, 0), Z, (-1, 0, 0)), 4.2, 0.45, 8)
    # the brake caliper and its hose
    p.slab("Red", face((-3.9, 2.9, 2.2), (0, -1, 0), Z, (-1, 0, 0)), box(-0.75, -1.4, 0.75, 1.4, 0.45), 0.85, 0.2)
    for z in (1.4, 3.0):
        p.bolt(face((-4.75, 2.9, z), (0, -1, 0), Z, (-1, 0, 0)), 0, 0, 0, 0.24, "Detail")
    braid(p, [(-4.45, 3.3, 3.4), (-4.5, 3.8, 5.5), (-4.3, 3.0, 8.0), (-3.6, 2.2, 10.9)], 0.19, "Gold", "Hardware")
    # a searchlight that looks forward off the lower clamp
    spun(p, "Primary", (-4.2, 2.8, 5.6), (-4.2, 4.7, 5.6), [(0, 0.3), (0.2, 0.7), (0.75, 0.95), (1, 0.95)], 20)
    spun(p, "Detail", (-4.2, 4.65, 5.6), (-4.2, 4.95, 5.6), [(0, 1.0), (0.5, 1.02), (1, 0.82)], 20)
    spun(p, "Detail", (-4.2, 4.7, 5.6), (-4.2, 5.05, 5.6), [(0, 0.78), (0.6, 0.6), (1, 0.2)], 20)
