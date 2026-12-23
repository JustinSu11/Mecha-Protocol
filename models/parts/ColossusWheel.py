"""Colossus wheel, "Millstone". A basalt millstone off a volcano that is still grinding: lava runs in the furrows dressed into its
faces and boils in its eye, and it treads on the stumps of basalt columns. The axle is x, +x is the outer side, the mech is on top"""

from kit.remake import *  # noqa: F403
from kit.remake import linear

GRADE = "Colossus"
PAINTS = dict(
    Primary="#372e32",
    Secondary="#564549",
    Accent="#b8421a",
    Copper="#d8853a",
    Hardware="#19161a",
    Detail="#55525c",
)
MESHES = {
    "Detail.Fork": [("main", None)],
    "Glow": [("*", ("Glow",))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper"))],
    "Detail": [("*", ("Detail", "Hardware"))],
}
# The points give the glow its color, so the mesh itself is white.
GLOW = "#ffffff"
PLAIN = 9000


def melt(point, _facing):
    """Lava: red where it cools, orange where it flows, yellow in the eye. The pattern winds towards the eye."""
    r = math.hypot(point.y, point.z)
    a = math.atan2(point.z, point.y) + 1.6 * math.log(r + 0.4)
    n = noise.noise(Vector((math.cos(a) * 2.6, math.sin(a) * 2.6, r * 0.7 + point.x * 0.4)))
    hot = min(1, max(0, 0.5 + 1.1 * n + 0.45 * max(0, (5 - r) / 2.5)))
    low, mid, high = linear("#6c120a"), linear("#e8481a"), linear("#ff8a36")
    if hot < 0.6:
        return tuple(c + (h - c) * hot / 0.6 for c, h in zip(low, mid))
    return tuple(c + (h - c) * (hot - 0.6) / 0.4 for c, h in zip(mid, high))


SHADES = {"Glow": melt}
# The dress of the stone: ten harps, the furrows touch a circle of this radius and run this far apart.
HARPS, DRAFT, APART = 10, 2.3, 1.55


def W(a, r, x=0):
    """A spot on the wheel: angle around the axle (a quarter turn is up), distance from it, place along it."""
    return Vector((x, math.cos(a) * r, math.sin(a) * r))


def lathe(q, ch, prof, n=72, a0=0.0, a1=None):
    """A ring around the axle from (x, r) points, or a piece of one."""
    if a1 is None:
        q.loft(ch, FLAT, [[tuple(W(TAU * i / n, r, x)) for i in range(n)] for x, r in prof + prof[:1]], False)
    else:
        q.loft(ch, FLAT, [[tuple(W(a0 + (a1 - a0) * i / n, r, x)) for x, r in prof] for i in range(n + 1)])


def on_side(a, r, x, s):
    """A plane on a face of the wheel, looking out along s: its second axis points away from the axle."""
    return face(W(a, r, x), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))


def lands(harp, inner=3.75, outer=8.35, groove=0.17):
    """The flat stone between the furrows of one harp, as outlines of (y, z). Every furrow lies along a line that passes the eye
    at a distance, the way millers cut them."""
    a = TAU * harp / HARPS
    b = a + TAU / HARPS

    def on(line, r, off):
        return line + math.acos(min(1, off / r))

    radii = [inner + (outer - inner) * i / 14 for i in range(15)]
    low = [(r, on(a, r, DRAFT) + groove / r) for r in radii]
    high = [(r, on(b, r, DRAFT) - groove / r) for r in radii]
    outline = [(math.cos(t) * r, math.sin(t) * r) for r, t in low]
    outline += [
        (
            math.cos(low[-1][1] + (high[-1][1] - low[-1][1]) * i / 6) * outer,
            math.sin(low[-1][1] + (high[-1][1] - low[-1][1]) * i / 6) * outer,
        )
        for i in range(1, 6)
    ]
    outline += [(math.cos(t) * r, math.sin(t) * r) for r, t in reversed(high)]
    outline += [
        (math.cos(high[0][1] + (low[0][1] - high[0][1]) * i / 4) * inner, math.sin(high[0][1] + (low[0][1] - high[0][1]) * i / 4) * inner)
        for i in range(1, 4)
    ]
    n = (math.cos(b), math.sin(b))
    pieces, rest = [], outline
    for k in (1, 2):  # the two short furrows beside the next long one
        off = DRAFT + k * APART
        pieces.append(clip(rest, n[0], n[1], -(off + groove)))
        rest = clip(rest, -n[0], -n[1], off - groove)
    pieces.append(rest)
    return [q for q in pieces if len(q) > 2]


def area(q):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))) / 2


def column(q, ch, a, x, r0, r1, wide, turn, tip=0.82):
    """One basalt column that stands out from the stone: six sides, a broken and chamfered head."""
    e, t = W(a, 1), W(a + math.pi / 2, 1)
    rings = []
    for r, k in ((r0, 0.92), (r1 - 0.3, 1.0), (r1 - 0.05, 0.95), (r1, tip)):
        rings.append(
            [
                tuple(
                    e * r
                    + Vector((x, 0, 0))
                    + Vector((math.cos(turn + TAU * i / 6) * wide * k, 0, 0))
                    + t * (math.sin(turn + TAU * i / 6) * wide * k)
                )
                for i in range(6)
            ]
        )
    q.loft(ch, FLAT, rings)


def stump(q, ch, at, s, size, high, turn, slant):
    """A short basalt column that grows sideways out of the stone, its head broken off at a slant."""
    rings = []
    for up, k in ((0.0, 1.0), (0.8, 1.0), (1.0, 0.76)):
        ring_ = []
        for i in range(6):
            y, z = math.cos(turn + TAU * i / 6) * size * k, math.sin(turn + TAU * i / 6) * size * k
            x = up * (high + (slant[0] * y + slant[1] * z) * (up > 0))
            ring_.append(tuple(at + Vector((s * x, y, z))))
        rings.append(ring_)
    q.loft(ch, FLAT, rings)


def build():
    b = Remake("ColossusWheel", (10, 24, 24), PAINTS, MESHES)
    p = b.main
    d = random.Random(11)
    w = b.node("wheel", (0, 0, 0), None, 0.05)
    lava = b.node("lava", (0, 0, 0), None, 0)
    # the body of the stone, and the melt that fills it and shows in every gap
    lathe(w, "Hardware", [(-2.3, 3.2), (-2.3, 9.2), (-1.9, 9.45), (1.9, 9.45), (2.3, 9.2), (2.3, 3.2)], 60)
    lathe(lava, "Glow", [(-2.45, 9.3), (-2.45, 9.62), (2.45, 9.62), (2.45, 9.3)], 72)
    for s in (1, -1):
        lathe(lava, "Glow", [(s * 2.28, 3.4), *((s * 2.55, r) for r in (3.45, 4.5, 5.6, 6.7, 7.8, 8.75)), (s * 2.28, 8.8)], 60)
        # the dressed face: ten harps of stone with lava running between them
        for h in range(HARPS):
            for k, outline in enumerate(lands(h)):
                if area(outline) < 0.45:
                    continue
                cy, cz = (sum(c[i] for c in outline) / len(outline) for i in (0, 1))
                thick = 3.22 + 0.16 * ((h + k) % 3) / 2
                ring_at = lambda x, sh, s=s: [(s * x, (cy + (y - cy) * sh) * s, cz + (z - cz) * sh) for y, z in outline]
                w.loft(
                    "Secondary" if (h + k) % 3 == 1 else "Primary",
                    FLAT,
                    [ring_at(2.45, 1.0), ring_at(thick - 0.18, 0.985), ring_at(thick, 0.9)],
                )
                for _ in range(5):  # the pores of basalt
                    u, v = d.uniform(0.15, 0.85), d.randrange(len(outline))
                    y, z = cy + (outline[v][0] - cy) * u * 0.8, cz + (outline[v][1] - cz) * u * 0.8
                    r = d.uniform(0.09, 0.2)
                    spun(w, "Hardware", (s * (thick - 0.05), y * s, z), (s * (thick + 0.035), y * s, z), [(0, r), (1, r * 0.85)], 7)
        # the iron hoop round the face, bolted, with a clamp where its ends meet
        lathe(w, "Detail", [(s * 2.5, 8.55), (s * 3.45, 8.65), (s * 3.62, 8.95), (s * 3.62, 9.6), (s * 3.3, 9.85), (s * 2.5, 9.8)], 80)
        for i in range(20):
            a = TAU * i / 20 + 0.08
            w.bolt(on_side(a, 9.22, s * 3.6, s), 0, 0, 0, 0.27 if s > 0 else 0.18, "Copper")
        for i in range(4):
            a = TAU * i / 4 + 0.6
            lathe(
                w,
                "Accent",
                [(s * 2.6, 8.35), (s * 3.75, 8.45), (s * 3.92, 8.8), (s * 3.92, 9.85), (s * 3.45, 10.1), (s * 2.6, 10.0)],
                5,
                a - 0.12,
                a + 0.12,
            )
            for k in (-0.06, 0.06):
                if s > 0:
                    w.bolt(on_side(a + k, 9.2, s * 3.9, s), 0, 0, 0, 0.3, "Detail")
        # lava that welled over the hoop and set: a crust of black lumps with a hot tongue under each
        for a0, n in ((1.75, 12), (4.35, 9), (5.75, 5)):
            for i in range(n):
                # two staggered rows of columns that broke off slanted, tallest in the middle of each patch, like a causeway
                a = a0 + (i - n / 2) * 0.064
                swell = 1 - 1.2 * abs(i - (n - 1) / 2) / n
                rr = 9.45 + (i % 2 - 0.5) * 1.15 + d.uniform(-0.15, 0.15)
                size = d.uniform(0.55, 0.72) * (0.6 + 0.5 * swell)
                high = (0.35 + 1.4 * swell * d.uniform(0.35, 1.0)) if s > 0 else 0.22
                stump(
                    w,
                    ("Primary", "Secondary", "Primary")[d.randrange(3)],
                    W(a, rr, s * 3.35),
                    s,
                    size,
                    high,
                    d.uniform(0, 1),
                    (d.uniform(-0.5, 0.5), d.uniform(-0.5, 0.5)) if s > 0 else (0, 0),
                )
            pipe(lava, "Glow", [W(a0 + (i - n / 2) * 0.064, 8.55 + 0.1 * math.sin(i * 1.3), s * 3.66) for i in range(n)], 0.11, 6, 3)
        # the collar of the eye: keyed stones round the throat
        for i in range(12):
            a = TAU * i / 12
            lathe(
                w,
                "Secondary" if i % 2 else "Primary",
                [(s * 2.4, 3.05), (s * 3.5, 3.15), (s * 3.72, 3.4), (s * 3.6, 3.95), (s * 2.4, 4.1)],
                3,
                a + 0.025,
                a + TAU / 12 - 0.025,
            )
        lathe(w, "Copper", [(s * 3.3, 2.85), (s * 3.75, 2.92), (s * 3.75, 3.15), (s * 3.3, 3.2)], 48)
        # the rynd: the iron cross that bridges the eye and takes the spindle
        for i in range(4):
            a = TAU * i / 4 + 0.35
            f = face(W(a, 0, s * 3.45), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))
            w.slab(
                "Detail",
                f,
                [(-0.55, 0.6), (0.55, 0.6), (0.36, 2.3), (0.85, 3.05), (0.6, 3.65), (-0.6, 3.65), (-0.85, 3.05), (-0.36, 2.3)],
                0.55,
                0.14,
            )
            w.bolt(on_side(a, 3.25, s * 3.98, s), 0, 0, 0, 0.27 if s > 0 else 0.18, "Copper")
        spun(w, "Detail", (s * 3.3, 0, 0), (s * 4.3, 0, 0), [(0, 1.45), (0.55, 1.4), (0.6, 1.1), (1, 0.95)], 8)
        spun(w, "Copper", (s * 4.2, 0, 0), (s * 4.75, 0, 0), [(0, 0.7), (0.6, 0.65), (1, 0.4)], 12)
    # the throat of the eye, where the melt boils
    eye = b.node("eye", (0, 0, 0), None, 0)
    for s in (1, -1):
        spun(eye, "Glow", (s * 1.6, 0, 0), (s * 2.75, 0, 0), [(0, 3.15), (0.7, 3.15), (0.85, 2.4), (0.93, 1.6), (1, 0.6)], 48)
    # the tread: three rows of basalt column stumps, no two as high as each other
    for row, x in enumerate((-2.05, 0.0, 2.05)):
        for i in range(22):
            a = TAU * (i + 0.5 * (row % 2)) / 22
            column(
                w,
                "Secondary" if (i * 5 + row * 3) % 7 < 2 else "Primary",
                a,
                x + d.uniform(-0.1, 0.1),
                9.15,
                10.75 + d.uniform(0, 0.68) - (0.22 if row != 1 else 0),
                1.2 + d.uniform(-0.05, 0.08),
                math.pi / 6 + d.uniform(-0.12, 0.12),
                d.uniform(0.68, 0.84),
            )
        for i in range(22):  # small stumps in the corners between them
            a = TAU * (i + 0.5 * (row % 2) + 0.5) / 22
            column(
                w,
                "Hardware",
                a,
                x + (1.05 if row < 2 else -1.05) * d.uniform(0.8, 1),
                9.2,
                d.uniform(10.0, 10.5),
                0.42,
                d.uniform(0, 1),
                0.6,
            )
    fork(p, d)
    b.spots["eye"] = [2.8, 0, 0]
    b.shine = dict(
        Primary=(0.1, 0.62),
        Secondary=(0.1, 0.55),
        Accent=(0.6, 0.42),
        Copper=(0.95, 0.28),
        Hardware=(0.2, 0.7),
        Detail=(0.8, 0.38),
    )
    return b


def fork(p, d):
    """The still arm on the inner side is a millstone crane: a forged iron bail on the spindle, its great screw, a cog, and basalt
    that has started to grow over all of it."""
    spun(p, "Detail", (-4.8, 0, 0), (-2.0, 0, 0), [(0, 0.9), (0.1, 1.2), (0.3, 1.2), (0.32, 0.9), (1, 0.9)], 16)
    spun(p, "Hardware", (-4.75, 0, 0), (-3.75, 0, 0), [(0, 1.8), (0.25, 2.25), (0.8, 2.25), (1, 1.9)], 8)
    spun(p, "Copper", (-4.7, 0, 0), (-4.99, 0, 0), [(0, 1.0), (0.6, 1.0), (1, 0.7)], 6)
    boltring(p, Vector((-4.8, 0, 0)), (0, -1, 0), (0, 0, 1), 1.65, 8, 0.2, 0, "Copper")
    # the two legs of the bail, forged, joined under the plate
    for y in (-1.0, 1.0):
        pipe(
            p,
            "Detail",
            [(-4.5, y * 0.8, 0.6), (-4.5, y * 2.5, 3.2), (-4.5, y * 3.0, 6.4), (-4.45, y * 2.2, 9.2), (-3.9, y * 1.2, 11.4)],
            0.45,
            8,
            5,
        )
        for z, at in ((3.2, 2.5), (6.4, 3.0)):
            spun(p, "Copper", (-4.5, y * at, z - 0.35), (-4.5, y * at, z + 0.35), [(0, 0.5), (0.25, 0.62), (0.75, 0.62), (1, 0.5)], 10)
    p.slab("Hardware", face((-4.55, 0, 9.1), (0, -1, 0), (0, 0, 1), (-1, 0, 0)), box(-2.4, -0.45, 2.4, 0.45, 0.2), 0.35, 0.09)
    for y in (-1.9, 0, 1.9):
        p.bolt(face((-4.9, y, 9.1), (0, -1, 0), (0, 0, 1), (-1, 0, 0)), 0, 0, 0, 0.2, "Copper")
    # the screw that lifts the stone, with its thread and its capstan bars
    spun(p, "Detail", (-4.55, 0, 3.3), (-4.55, 0, 11.3), [(0, 0.35), (0.02, 0.42), (1, 0.42)], 14)
    coil(p, "Copper", (-4.55, 0, 4.4), (-4.55, 0, 10.6), 0.45, 8, 0.11, 6, 14)
    spun(p, "Accent", (-4.55, 0, 2.7), (-4.55, 0, 4.2), [(0, 0.3), (0.2, 0.45), (0.8, 0.45), (1, 0.38)], 8)
    for y in (-1, 1):
        pipe(p, "Detail", [(-4.3, 0, 3.45), (-4.55, y * 1.5, 3.35)], 0.2, 8, 1)
        spun(p, "Copper", (-4.55, y * 1.45, 3.35), (-4.6, y * 1.9, 3.32), [(0, 0.28), (0.5, 0.36), (1, 0.22)], 8)
    # the stone nut: a small cog that the screw's foot turns
    spun(p, "Hardware", (-4.0, 0, 1.6), (-4.75, 0, 1.6), [(0, 1.0), (1, 1.0)], 24)
    for i in range(12):
        a = TAU * i / 12
        p.slab(
            "Copper",
            face(
                Vector((-4.45, math.cos(a) * 1.05, 1.6 + math.sin(a) * 1.05)),
                (0, -math.sin(a), math.cos(a)),
                (0, math.cos(a), math.sin(a)),
                (-1, 0, 0),
            ),
            [(-0.22, -0.1), (0.22, -0.1), (0.14, 0.38), (-0.14, 0.38)],
            0.4,
            0.06,
        )
    spun(p, "Detail", (-4.75, 0, 1.6), (-4.98, 0, 1.6), [(0, 0.5), (1, 0.3)], 6)
    # the mounting plate
    p.slab("Hardware", frame((0, 0, 11.4), X, Y), box(-4.95, -3.8, 2.2, 3.8, 1.0), 0.6, 0.12)
    for x in (-3.9, 1.3):
        for y in (-2.9, 2.9):
            p.bolt(frame((x, y, 11.45), Y, X), 0, 0, 0, 0.32, "Copper")
    for y in (-2.0, 0, 2.0):
        p.slab("Detail", frame((-1.0, y, 11.28), X, Y), box(-2.6, -0.4, 2.6, 0.4, 0.2), 0.16, 0.04)
    # cooled lava that has crept over the plate and down the bail, with columns growing out of it
    for x0, y0, z0, n, size in (
        (-4.1, -2.6, 10.5, 7, 0.55),
        (-4.1, 2.7, 10.3, 6, 0.5),
        (-4.25, -2.75, 6.0, 4, 0.45),
        (-4.25, 2.6, 3.6, 4, 0.4),
    ):
        for i in range(n):
            y, z = y0 + d.uniform(-0.75, 0.75), z0 + d.uniform(-0.7, 0.7)
            r = size * d.uniform(0.6, 1.0)
            x = d.uniform(-4.55, -4.0)
            top = z + d.uniform(0.5, 1.5)
            spun(
                p,
                "Primary" if i % 3 else "Secondary",
                (x, y, z - 0.6),
                (max(-4.6, x - 0.2), y + d.uniform(-0.3, 0.3), min(11.6, top)),
                [(0, r), (0.85, r * 0.95), (1, r * 0.6)],
                6,
            )
