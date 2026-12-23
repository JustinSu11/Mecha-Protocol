"""Warlord thruster, "Warhorse". A war horse's barding round a blast furnace: the lames of its neck guard rise and fall as it
breathes, two flared nostrils snort sparks, and the bell behind wears an iron shoe. The mech is at +y, the fire goes to -y"""

from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(
    Primary="#b01a14",
    Secondary="#4b4f58",
    Accent="#6e0e10",
    Hardware="#1f1b1a",
    Detail="#c3c6cc",
    Gold="#e3a62c",
    Copper="#c56a34",
    Ivory="#efe6cf",
)
MESHES = {
    # The neck plates breathe as one piece, with everything that rides on them.
    "Primary.Slide": [("lame*", None)],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Detail"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Ivory"))],
    "Hardware": [("*", ("Hardware",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffaa50"
PLAIN = 9000

LAMES = 5
# The half of the circle each lame covers, top and bottom. The two flanks stay open for the medallions.
HALF = 1.08


# The fire by day, from the dark between the flames to their hottest.
DARK, RED, ORANGE, YELLOW = (0.26, 0.0, 0.0), (0.72, 0.06, 0.0), (1.0, 0.36, 0.0), (1.0, 0.9, 0.22)


def molten(point, _facing):
    """Fire with bright and dark flames. Inside the bell the lining is dark between the modeled tongues, and the tongues are
    yellow deep inside and red at their tips."""
    clot = min(1, max(0, 0.5 + 1.6 * noise.noise(point * 0.9)))
    out = Vector((point.x, point.z)).length
    if point.y < -5.8 and out > 1.5:
        deep = min(1, max(0, (point.y + 9.2) / 3.0))
        # The lining lies farther out than the tongues at the same depth.
        lining = 2.5 + 2.2 * (-6.0 - point.y) / 3.3
        if out > lining - 0.3:
            steps, way = (DARK, DARK, RED), deep * 0.6 + clot * 0.7 - 0.2
        else:
            steps, way = (RED, ORANGE, YELLOW), deep * 0.9 + clot * 0.3 - 0.05
    else:
        steps, way = (RED, ORANGE, YELLOW), clot * 1.1 - 0.05
    return lit(GLOW, lambda _: (steps, way))(point, _facing)


SHADES = {"Glow": molten}


def radial(a, r, y):
    """A point at an angle around the thrust axis."""
    return across(a)[0] * r + yv(y)


def lame(p, ch, a0, a1, y0, y1, r0, r1, n=20):
    """One plate of the neck guard: it swells to the back, ends in a rolled lip, and its back edge comes to a point."""
    rings, edge = [], []
    for k in range(n + 1):
        q = k / n
        a = a0 + (a1 - a0) * q
        e, _ = across(a)
        point = y1 - 0.75 * (1 - abs(2 * q - 1) ** 1.4)
        ridge = 0.22 * math.exp(-(((q - 0.5) / 0.09) ** 2))
        prof = [
            (y0, r0),
            (y0 - 0.15, r0 + 0.25 + ridge * 0.4),
            (y0 + (y1 - y0) * 0.55, (r0 + r1) / 2 + 0.3 + ridge),
            (point + 0.35, r1 + 0.18 + ridge),
            (point + 0.05, r1 + 0.42 + ridge),
            (point - 0.1, r1 + 0.2),
            (point + 0.3, r1 - 0.2),
            (y0 + (y1 - y0) * 0.5, (r0 + r1) / 2 - 0.25),
        ]
        rings.append([tuple(e * r + yv(y)) for y, r in prof])
        edge.append(e * (r1 + 0.42 + ridge) + yv(point + 0.05))
    p.loft(ch, FLAT, rings)
    return edge


def horse_head(p, f, s, mirrored):
    """A horse's head in gold relief, like a chess knight that looks to the front: the badge on each flank."""

    def shape(points):
        out = [(-x * s if mirrored else x * s, y * s) for x, y in points]
        return out[::-1] if mirrored else out

    def layer(ch, lift, depth, points, bevel=0.08):
        p.slab(ch, f @ Matrix.Translation((0, 0, lift)), shape(points), depth, bevel)

    # neck and head in one bold outline
    layer("Gold", 0.0, 0.5, [(-0.95, -2.05), (1.2, -2.05), (1.2, -1.15), (0.5, -0.3), (0.6, 0.05), (1.6, -0.45), (2.15, -0.2),
                             (2.15, 0.4), (1.15, 1.35), (0.7, 1.7), (0.6, 2.4), (0.2, 1.9), (-0.25, 2.35), (-0.45, 1.65),
                             (-0.9, 1.0), (-1.1, -0.2)], 0.14)  # fmt: skip
    # the round jaw, the bone of the nose and the arch of the neck stand higher
    layer("Gold", 0.45, 0.2, [(-0.5, 0.2), (0.0, -0.2), (0.6, 0.05), (0.75, 0.6), (0.3, 1.0), (-0.3, 0.8)])
    layer("Gold", 0.45, 0.2, [(0.75, 1.15), (1.05, 1.25), (1.95, 0.4), (1.75, 0.2)])
    layer("Gold", 0.45, 0.16, [(-0.5, -1.95), (0.1, -1.95), (-0.05, -0.7), (0.25, -0.1), (-0.55, -0.5)])
    # eye, nostril and mouth, dark
    layer("Hardware", 0.5, 0.24, [(0.2, 1.3), (0.55, 1.5), (0.9, 1.2), (0.5, 1.08)], 0.04)
    layer("Hardware", 0.45, 0.14, [(1.75, 0.05), (1.95, 0.2), (2.05, -0.02), (1.85, -0.08)], 0.02)
    layer("Hardware", 0.45, 0.1, [(1.2, -0.12), (2.05, -0.2), (2.0, -0.32), (1.25, -0.24)], 0.02)
    # the mane: four heavy locks that fly back, with the red field between them
    for k in range(4):
        x, y = -0.85 - 0.16 * k + (0.07 * k * k if k > 1 else 0), 1.35 - 0.8 * k
        layer(
            "Gold", 0.0, 0.34, [(x + 0.05, y + 0.1), (x - 0.55, y + 0.15), (x - 1.15, y - 0.5), (x - 0.45, y - 0.3), (x - 0.15, y - 0.45)]
        )


def build():
    b = Remake("WarlordThruster", (12, 20, 12), PAINTS, MESHES)
    p = b.main
    rr = random.Random(7)

    # The mount and the breast collar: a heavy plate, then a brass-bound peytral ring with round bosses
    spun(p, "Hardware", yv(10), yv(8.95), [(0, 3.6), (0.2, 4.1), (0.8, 4.1), (1, 3.8)], 8)
    boltring(p, yv(8.95), (1, 0, 0), (0, 0, -1), 3.4, 8, 0.3, TAU / 16)
    hoop(p, "Primary", 7.3, 8.85, 1.8, 3.0, 0.25, 48)
    for y in (7.35, 8.55):
        hoop(p, "Gold", y, y + 0.28, 2.7, 3.2, 0.08, 48)
    for i in range(12):
        a = TAU * i / 12 + TAU / 24
        spun(p, "Gold", radial(a, 2.85, 7.95), radial(a, 3.4, 7.95), [(0, 0.42), (0.45, 0.4), (0.75, 0.22), (1, 0.06)], 12)

    # The furnace: a black iron barrel with ribs, which shows in the open flanks
    spun(p, "Hardware", yv(7.4), yv(-5.0), [(0, 1.9), (0.12, 2.2), (0.8, 3.35), (1, 3.0)], 40)
    for i in range(9):
        y = 6.6 - i * 1.3
        r = 2.1 + 1.2 * min(1, (7.4 - y) / 10)
        hoop(p, "Secondary", y - 0.22, y + 0.22, r - 0.1, r + 0.2, 0.08, 48)
    # molten seams between the ribs, under the lames
    seam = b.node("seam")
    for i in range(8):
        y = 5.95 - i * 1.3
        r = 2.13 + 1.2 * min(1, (7.4 - y) / 10)
        hoop(seam, "Glow", y - 0.2, y + 0.2, r - 0.2, r + 0.04, 0.03, 24)

    # The neck guard: five lames on top and five below, each a node that breathes, with its own mane
    for i in range(LAMES):
        y0 = 7.45 - 2.2 * i
        y1 = y0 - 2.55
        r0, r1 = 2.45 + 0.24 * i, 2.95 + 0.5 * i
        n = b.node(f"lame{i}")
        for side in (1, -1):  # the post each lame rides on
            a, mid_y = math.pi / 2 * side, (y0 + y1) / 2
            rib = 2.0 + 1.2 * min(1, (7.4 - mid_y) / 10)
            spun(
                p,
                "Hardware",
                radial(a, rib, mid_y),
                radial(a, (r0 + r1) / 2 + 0.05, mid_y),
                [(0, 0.55), (0.3, 0.32), (0.7, 0.32), (1, 0.48)],
                12,
            )
        for side in (1, -1):
            mid = math.pi / 2 * side
            edge = lame(n, "Primary", mid - HALF, mid + HALF, y0, y1, r0, r1)
            bead(n, [q + yv(0.02) for q in edge], 0.17, "Gold", 1)
            for end in (-1, 1):  # a steel band along each open side, with its hinge pins
                a = mid + end * (HALF - 0.09)
                pts = [radial(a, r0 + 0.35, y0 - 0.25), radial(a, (r0 + r1) / 2 + 0.38, (y0 + y1) / 2), radial(a, r1 + 0.45, y1 + 0.25)]
                pipe(n, "Detail", pts, 0.2, 8, 3)
                for q in (pts[0], pts[2]):
                    spun(n, "Gold", q - across(a)[0] * 0.2, q + across(a)[0] * 0.3, [(0, 0.34), (0.6, 0.3), (1, 0.12)], 10)
            for k in (-2, -1, 1, 2):  # rows of steel studs
                a = mid + k * 0.3
                e, t = across(a)
                for j, (s, rr_) in enumerate(((0.3, r0), (0.62, r1))):
                    at = e * ((r0 + r1) / 2 * (1 - s) + rr_ * s + 0.28 + (s - 0.45) * 0.45) + yv(y0 + (y1 - y0) * s)
                    n.rivet(face(at, t, yv(1), e), 0, 0, 0, 0.17)
            # an inlaid gold lozenge on every other lame
            if i % 2 == 0:
                for k in (-0.62, 0.62):
                    a = mid + k
                    e, t = across(a)
                    f = face(e * ((r0 + r1) / 2 + 0.22) + yv(y0 - 1.35), t, yv(1), e)
                    n.slab("Gold", f, [(0, -0.8), (0.42, 0), (0, 0.8), (-0.42, 0)], 0.2, 0.05)
            # the mane: a row of swept blades along the ridge
            for j in range(2):
                y = y0 - 0.5 - j * 1.05
                r = r0 + (r1 - r0) * (0.25 + 0.4 * j) + 0.3
                tall = 1.35 - 0.05 * i + 0.1 * j
                pts = [radial(mid, r, y), radial(mid, min(5.75, r + tall * 0.85), y - 0.55), radial(mid, min(5.9, r + tall), y - 1.7)]
                n.horn("Hardware", pts, [0.55, 0.38, 0.05], 6, 0.4, (0, 1, 0))
                n.horn("Gold", [q + yv(-0.05) + across(mid)[0] * 0.1 for q in pts[1:]], [0.15, 0.03], 6)

    # The medallions on the flanks: a gold rimmed shield of red enamel with the horse's head on it, ringed with light
    for a in (0.0, math.pi):
        e, t = across(a)
        c = e * 3.0 + yv(1.4)
        spun(p, "Secondary", c, c + e * 1.0, [(0, 2.9), (0.7, 2.9), (1, 2.7)], 32)
        spun(p, "Primary", c + e * 0.9, c + e * 1.2, [(0, 2.45), (1, 2.45)], 40)
        spun(p, "Gold", c + e * 0.95, c + e * 1.45, [(0, 2.78), (0.5, 2.85), (1, 2.68), (0.99, 2.55), (0.2, 2.5)], 40)
        g = b.node(f"badge{0 if a == 0 else 1}")
        spun(g, "Glow", c + e * 1.15, c + e * 1.28, [(0, 2.52), (1, 2.5), (0.99, 2.3), (0.01, 2.3)], 40)
        f = face(c + e * 1.2, yv(1), (0, 0, 1), e)
        horse_head(p, f, 0.95, a != 0.0)
        for i in range(12):
            u = TAU * i / 12
            p.rivet(face(c + e * 1.4 + yv(math.cos(u) * 2.68) + Vector((0, 0, math.sin(u) * 2.68)), yv(1), (0, 0, 1), e), 0, 0, 0, 0.17)
        # reins: two straps from the medallion to the collar
        for z in (1.6, -1.6):
            p.bent(
                "Accent",
                [e * 3.9 + Vector((0, 3.2, z)), e * 3.4 + Vector((0, 5.5, z * 1.05)), e * 2.7 + Vector((0, 7.7, z * 0.9))],
                [0.8, 0.7, 0.7],
                0.2,
                (0, 0, 1),
            )
            p.rivet(face(e * 3.72 + Vector((0, 4.3, z * 1.02)), yv(1), (0, 0, 1), e), 0, 0, 0, 0.22)

    # The nostrils: a flared trumpet on each flank that comes out of the furnace and snorts
    for k, a in enumerate((0.0, math.pi)):
        e, _ = across(a)
        pts = [radial(a, 3.0, -1.4), radial(a, 3.95, -2.1), radial(a, 4.35, -3.1), radial(a, 4.65, -4.1)]
        pipe(p, "Copper", pts, 0.72, 14, 6)
        way = (pts[-1] - pts[-2]).normalized()
        spun(
            p,
            "Gold",
            pts[-1] - way * 0.3,
            pts[-1] + way * 0.95,
            [(0, 0.76), (0.3, 0.82), (0.75, 0.95), (1, 1.1), (0.99, 0.85), (0.6, 0.62)],
            24,
        )
        for s in (0.3, 0.7):
            q = pts[1].lerp(pts[2], s)
            spun(
                p,
                "Hardware",
                q - (pts[2] - pts[1]).normalized() * 0.18,
                q + (pts[2] - pts[1]).normalized() * 0.18,
                [(0, 0.82), (0.5, 0.95), (1, 0.82)],
                16,
            )
        g = b.node(f"nose{k}")
        spun(g, "Glow", pts[-1] + way * 0.25, pts[-1] + way * 0.45, [(0, 0.6), (1, 0.5)], 16)
        b.spots[f"nose{k}"] = list(pts[-1] + way * 1.1)
        b.spots[f"snort{k}"] = list(way)

    # The throat: two iron collars and a ring of short stacks that hold the bell
    hoop(p, "Gold", -5.2, -4.55, 2.5, 3.8, 0.18, 48)
    hoop(p, "Hardware", -6.1, -5.25, 2.5, 3.55, 0.15, 48)
    for i in range(10):
        a = TAU * i / 10 + TAU / 20
        spun(
            p,
            "Detail",
            radial(a, 3.45, -4.4),
            radial(a, 3.6, -6.55),
            [(0, 0.3), (0.1, 0.42), (0.2, 0.26), (0.8, 0.26), (0.9, 0.42), (1, 0.3)],
            10,
        )

    # The bell: thick black iron, red fluted panels between gold ribs
    outer = [(-5.9, 3.2), (-7.0, 3.65), (-8.2, 4.35), (-9.4, 5.1)]
    inner = [(y, r - 0.42) for y, r in reversed(outer)]
    tube(p, "Hardware", outer + [(-9.4, 4.75)] + inner[1:] + [(-5.9, 2.5)], 56)
    for i in range(10):
        a = TAU * i / 10
        e, t = across(a)
        p.bent("Primary", [e * (r + 0.1) + yv(y) for y, r in outer], [1.3, 1.55, 1.9, 2.25], 0.24, t, 0.09)
        rib = across(a + TAU / 20)[0]
        pipe(p, "Gold", [rib * (r + 0.12) + yv(y) for y, r in outer], [0.2, 0.2][0], 8, 5)
    # the shoe: a heavy iron band round the lip, nailed on
    hoop(p, "Secondary", -10.0, -9.15, 4.75, 5.65, 0.24, 64)
    hoop(p, "Gold", -9.3, -9.08, 5.1, 5.55, 0.06, 64)
    for i in range(14):
        a = TAU * i / 14 + 0.11
        e, t = across(a)
        f = face(e * 5.62 + yv(-9.6), t, yv(1), e)
        p.slab("Detail", f, box(-0.24, -0.2, 0.24, 0.2, 0.07), 0.26, 0.09)
        p.rivet(frame(radial(a + 0.2, 5.2, -10.0), e, t), 0, 0, 0, 0.2)

    # Inside: the lining, and the heart, a ball of fire held in three iron bands
    q = b.node("liner")
    # Well inside the iron of the bell, or the two cut through each other once the plain model has fewer triangles.
    down = [(-6.0 - 0.55 * k, 2.25 + 2.2 * k / 6) for k in range(7)]
    tube(q, "Glow", down[:1] + [(y, r + 0.12) for y, r in down] + down[:0:-1], 32)
    # Tongues of flame that lick from the bottom of the bell toward its lip, long and short ones in turn, all leaning one way
    lick = b.node("tongues", soft=0)
    for i in range(11):
        a = TAU * i / 11
        long = (1.0, 0.62, 0.84)[i % 3]
        pts, wide = [], (0.5, 0.62, 0.4, 0.04)
        for k, u in enumerate((0.0, 0.3, 0.65, 1.0)):
            y = -6.0 - 3.15 * long * u
            r = 2.25 + 2.2 * (-6.0 - y) / 3.3 - 0.42
            pts.append(radial(a + 0.34 * u + 0.12 * math.sin(u * 6 + i), r, y))
        lick.horn("Glow", pts, wide, 6, 0.4, tuple(across(a)[1]))
    hot = b.node("heart", (0, -6.3, 0))
    hot.ball("Glow", (0, 0, 0), 1.35, 24)
    for u, v in ((Vector(X), Vector(Z)), (Vector(X), yv(1)), (yv(1), Vector(Z))):
        pipe(p, "Hardware", [yv(-6.3) + (u * math.cos(TAU * i / 28) + v * math.sin(TAU * i / 28)) * 1.55 for i in range(29)], 0.2, 8, 1)
    for i in range(3):
        a = TAU * i / 3 + 0.5
        p.horn("Hardware", [radial(a, 1.5, -6.3), radial(a, 2.7, -6.1)], [0.25, 0.3], 8)

    b.shine = dict(
        Primary=(0.45, 0.34),
        Secondary=(0.8, 0.45),
        Accent=(0.4, 0.5),
        Detail=(0.9, 0.32),
        Gold=(0.95, 0.3),
        Copper=(0.95, 0.32),
        Hardware=(0.6, 0.45),
    )
    chips(p, 40, 3, "Primary", 0.8)
    chips(p, 40, 4, "Secondary", 0.9)
    return b
