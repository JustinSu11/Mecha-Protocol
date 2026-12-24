"""Comet Trail: a burning boulder that breaks apart behind the hub, and rails that stream out of it like a comet.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.ExtinctionRailgun import A, bar, block, bolt, cell, conductor, drum, fang, hose, hub, made, plate, rod, studs

GRADE = "Extinction"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#433a36",  # burnt rock
    "Secondary": "#91806e",  # broken rock
    "Accent": "#d2591c",  # flame iron
    "Hardware": "#151418",
    "Detail": "#a6a09a",
}
MESHES = {c: [("*", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Glow")}
GLOW = "#ff7412"
PLAIN = 9000
V = Vector
MID = V((0, -15.0, 0))  # the middle of the boulder
ROCK = [(-1, -0.45), (-0.7, -1), (0.6, -0.9), (1, -0.3), (0.85, 0.65), (0.15, 1), (-0.8, 0.7)]


def inside(p):
    """Keeps a point in the block, so that the whole gun isn't squeezed and the bearings reach its sides."""
    return (min(4.97, max(-4.97, p[0])), max(-23.98, p[1]), min(4.97, max(-4.97, p[2])))


def rock(k, ch, stations):
    """A lump of broken rock along y: (y, x, z, half width, half height) with seven uneven sides."""
    bar(k, ch, stations, ROCK)


def cell_outline(i, seeds):
    """The broken edge of slab i: its share of the ball, drawn flat on a plane that touches the ball at its own seed.
    The two slabs on an edge jag it the same way, so the crack between them keeps its width."""
    n = seeds[i]
    u = n.orthogonal().normalized()
    v = n.cross(u)
    poly = [((-1.3, -1.3), None), ((1.3, -1.3), None), ((1.3, 1.3), None), ((-1.3, 1.3), None)]
    for j, m in enumerate(seeds):
        if j == i:
            continue
        g = n - m
        side = lambda p: (n + u * p[0] + v * p[1]).dot(g)
        cut = []
        for (p, tag), (q, _) in zip(poly, poly[1:] + poly[:1]):
            sp, sq = side(p), side(q)
            if sp >= 0:
                cut.append((p, tag))
            if (sp >= 0) != (sq >= 0):
                t = sp / (sp - sq)
                x = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
                cut.append((x, j if sp >= 0 else tag))
        poly = cut
    out = []
    for (p, tag), (q, _) in zip(poly, poly[1:] + poly[:1]):
        out.append(p)
        long = math.hypot(q[0] - p[0], q[1] - p[1])
        if tag is None or long < 0.3:
            continue
        nx, ny = -(q[1] - p[1]) / long, (q[0] - p[0]) / long
        sign = 1 if i < tag else -1
        dice = random.Random(100 * min(i, tag) + max(i, tag))
        jag = [(0.33, dice.uniform(0.06, 0.14)), (0.68, -dice.uniform(0.05, 0.12))]
        for t, h in (jag if sign > 0 else [(1 - t, h) for t, h in jag[::-1]]):
            out.append((p[0] + (q[0] - p[0]) * t + nx * h * sign, p[1] + (q[1] - p[1]) * t + ny * h * sign))
    return u, v, out


def crack(k, at, pts, wide):
    """A branching seam of fire on a flat face. `at(x, y, high)` places a point of the face."""
    rings = []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        long = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / long, (b[0] - a[0]) / long
        w = wide * (1 - 0.75 * abs(2 * i / (len(pts) - 1) - 1))
        rings.append([at(x - nx * w, y - ny * w, -0.1), at(x + nx * w, y + ny * w, -0.1), at(x + nx * w, y + ny * w, 0.17), at(x - nx * w, y - ny * w, 0.17)])
    k.loft("Glow", FLAT, rings)


def slab(k, o, i, seeds, far, dice):
    """One broken slab of the boulder: a tilted flat face with a jagged edge, chipped steps and branching cracks."""
    n = seeds[i]
    u, v, outline = cell_outline(i, seeds)
    tilt = (n + u * dice.uniform(-0.22, 0.22) + v * dice.uniform(-0.22, 0.22)).normalized()
    cu = sum(p[0] for p in outline) / len(outline)
    cv = sum(p[1] for p in outline) / len(outline)

    def on(p, high, share=1.0):
        x, y = cu + (p[0] - cu) * share, cv + (p[1] - cv) * share
        d = (n + u * x + v * y).normalized()
        return MID + d * min(high / d.dot(tilt), high + 1.1)

    def lift(p, high, share):
        return inside(on(p, high, share))

    k.loft("Primary" if i % 4 else "Secondary", FLAT, [[lift(p, h, sh) for p in outline] for h, sh in ((3.1, 0.86), (far - 0.55, 0.93), (far, 0.8))])

    # The face, seen as a flat map in studs around its middle.
    heart = on((cu, cv), far)
    e1 = (u - tilt * u.dot(tilt)).normalized()
    e2 = tilt.cross(e1)
    flat = [((on(p, far, 0.8) - heart).dot(e1), (on(p, far, 0.8) - heart).dot(e2)) for p in outline]
    size = max(math.hypot(*p) for p in flat)

    def at(x, y, high):
        return inside(heart + e1 * x + e2 * y + tilt * high)

    turn = dice.uniform(0, TAU)
    c, sn = math.cos(turn), math.sin(turn)

    def reach(angle, share):
        """A point from the middle toward the edge."""
        dx, dy = math.cos(angle), math.sin(angle)
        best = size
        for p, q in zip(flat, flat[1:] + flat[:1]):
            ex, ey = q[0] - p[0], q[1] - p[1]
            den = dx * ey - dy * ex
            if abs(den) < 1e-6:
                continue
            t = (p[0] * ey - p[1] * ex) / den
            s_ = (p[0] * dy - p[1] * dx) / den
            if t > 0 and 0 <= s_ <= 1:
                best = min(best, t)
        return (dx * best * share, dy * best * share)

    def hold(p):
        """Pulls a point of a crack back onto the face, so no seam sticks out over the edge."""
        far_out = math.hypot(*p)
        edge = math.hypot(*reach(math.atan2(p[1], p[0]), 0.9))
        return p if far_out <= edge else (p[0] * edge / far_out, p[1] * edge / far_out)

    # A crack from edge to edge through the middle, with two branches.
    jog = lambda p, q, t, h: (p[0] + (q[0] - p[0]) * t - (q[1] - p[1]) * h, p[1] + (q[1] - p[1]) * t + (q[0] - p[0]) * h)
    a, b, m = reach(turn, 0.93), reach(turn + 2.85, 0.93), reach(turn + 1.4, 0.12)
    main = [hold(p) for p in (a, jog(a, m, 0.55, 0.22), m, jog(m, b, 0.45, -0.2), b)]
    crack(k, at, main, 0.27)
    crack(k, at, [main[1], hold(jog(main[1], reach(turn + 1.1, 0.85), 0.5, 0.2)), reach(turn + 1.1, 0.88)], 0.17)
    crack(k, at, [main[3], hold(jog(main[3], reach(turn - 1.9, 0.85), 0.5, -0.22)), reach(turn - 1.9, 0.88)], 0.17)
    # A chipped step on the side the crack leaves free.
    base = [reach(turn + d, sh) for d, sh in ((-1.35, 0.3), (-1.3, 0.82), (-0.75, 0.88), (-0.35, 0.55), (-0.7, 0.22))]
    mx = sum(p[0] for p in base) / 5
    my = sum(p[1] for p in base) / 5
    step = "Secondary" if i % 4 else "Primary"
    k.loft(step, FLAT, [[at(mx + (x - mx) * sh, my + (y - my) * sh, h) for x, y in base] for h, sh in ((-0.15, 1.0), (0.3, 0.92), (0.45, 0.68))])
    for x, y in (reach(turn + 2.0, 0.66), reach(turn + 4.0, 0.66)):
        if abs(at(x, y, 0.05)[0]) < 4.5:  # a bolt past the side of the block would push the bearings in
            bolt(o, at(x, y, 0.05), tilt, 0.24, "Accent")


def boulder(k, o):
    """Eleven broken slabs of unequal size around a core of fire, with light in every crack between them."""
    spun(k, "Glow", MID - yv(3.75), MID + yv(3.75), [(0, 1.3), (0.14, 2.6), (0.3, 3.4), (0.5, 3.65), (0.7, 3.4), (0.86, 2.6), (1, 1.3)], 12)
    ways = [V(p).normalized() for p in (
        (1, 0.15, 0.35), (0.55, -0.75, 0.5), (0.3, 0.6, 0.85), (-0.45, -0.1, 1), (-1, -0.55, 0.3), (-0.8, 0.65, 0.1),
        (-0.55, 0.15, -0.9), (0.45, -0.35, -0.85), (0.5, 0.8, -0.4), (-0.15, -1, -0.25), (-0.2, 1, 0.1),
    )]
    dice = random.Random(7)
    for i, way in enumerate(ways):
        slab(k, o, i, ways, 4.5 + dice.uniform(-0.5, 0.55), dice)


def debris(k, o):
    """What breaks off behind: the burnt stem of the comet with rocks that hang on iron rods from it."""
    drum(k, "Hardware", (0, -22.3, 0), (0, -18.6, 0), 1.0, 8, 0.2)
    drum(k, "Accent", (0, -20.8, 0), (0, -20.0, 0), 1.35, 8, 0.2)
    drum(k, "Glow", (0, -22.7, 0), (0, -22.2, 0), 0.75, 8, 0.1)
    for y, x, z, r in ((-21.6, 2.5, 1.9, 1.15), (-22.6, -2.2, -1.2, 0.95), (-21.0, -1.5, 2.9, 0.8), (-21.4, 1.3, -2.8, 0.9), (-23.0, 0.5, 1.8, 0.65), (-19.6, -3.3, 1.0, 0.7)):
        rod(k, "Hardware", (0, -20.4, 0), (x, y, z), 0.3, 4)
        rock(k, "Primary" if r > 0.85 else "Secondary", [(y - r, x, z, r * 0.3, r * 0.3), (y - r * 0.3, x + 0.2, z, r, r * 0.9), (y + r * 0.4, x, z + 0.2, r * 0.85, r), (y + r, x - 0.1, z, r * 0.25, r * 0.3)])
        fang(k, "Accent", [(x, y - r * 0.5, z), (x * 1.04, y - r - 0.5, z * 1.04), (x * 1.02, max(-23.7, y - r - 1.3), z * 1.02)], [r * 0.5, r * 0.3, 0.03], 4)


def flame(k, pts, wide, thick, ch="Accent"):
    """A streamer of the trail: a flat tongue that waves out from the boulder and ends in a point."""
    rings = []
    for i, p in enumerate(pts):
        w = wide * (1 - i / (len(pts) - 0.82))
        t = thick * (1 - 0.7 * i / (len(pts) - 1))
        p = V(p)
        out = V((p.x, 0, p.z)).normalized()
        side = V((-out.z, 0, out.x))
        rings.append([tuple(p - side * w), tuple(p + out * t), tuple(p + side * w), tuple(p - out * t)])
    k.loft(ch, FLAT, rings)


def trail(k, o):
    """The tongues of fire that stream forward from the front of the boulder: each lies down on the hub or a rail and ends there."""
    # Over and under: broad tongues that press on the hub and lick along the first rock of each rail.
    for s in (-1, 1):
        flame(k, [(0, -11.6, s * 4.55), (0.45, -8.4, s * 4.4), (-0.2, -4.6, s * 4.3), (0.15, -1.0, s * 3.75), (-0.1, 2.6, s * 4.0), (0, 6.0, s * 4.45)], 1.45, 0.42)
        # Iron straps with bolts that hold the tongue down, and a slit of light between each two.
        for x, y, z, w in ((0.45, -8.4, 4.4, 1.28), (-0.2, -4.6, 4.3, 0.98), (0.15, -1.0, 3.75, 0.72), (-0.1, 2.6, 4.0, 0.45)):
            block(k, "Hardware", x - w, x + w, y - 0.32, y + 0.32, s * (z - 0.5), s * (z + 0.46), 0.12)
            bolt(o, (x, y, s * (z + 0.42)), (0, 0, s), 0.12, "Accent")
        for x, y, z in ((0.12, -6.5, 4.52), (-0.02, -2.8, 4.18)):
            bar(k, "Glow", [(y - 1.0, x, s * z, 0.06, 0.12), (y, x, s * (z + 0.03), 0.3, 0.2), (y + 1.0, x, s * (z - 0.05), 0.06, 0.12)], [(-1, -1), (1, -1), (1, 1), (-1, 1)])
    for x in (-1, 1):
        for s in (-1, 1):
            flame(k, [(x * 3.3, -12.0, s * 3.3), (x * 3.55, -9.0, s * 3.75), (x * 2.9, -5.8, s * 3.45), (x * 2.4, -2.8, s * 3.3), (x * 2.0, 0.2, s * 3.35)], 0.9, 0.36)


def rail(k, o, s):
    Z_ = lambda v: s * v
    conductor(k, o, s, -5.2, 23.5, "Accent", far=k)
    bar(k, "Hardware", [(y, 0, Z_(z), w, h) for y, z, w, h in ((-10.5, 2.3, 0.9, 0.6), (8.0, 2.1, 0.85, 0.45), (18.0, 1.85, 0.6, 0.3), (22.4, 1.45, 0.35, 0.18))])
    # Rocks torn out of the boulder that trail along the back of the rail, smaller and smaller toward the muzzle.
    dice = random.Random(3 if s > 0 else 11)
    for i, (y0, y1, w, z, h) in enumerate(((2.6, 6.2, 1.75, 3.15, 0.8), (7.9, 10.8, 1.55, 2.95, 0.72), (12.5, 15.2, 1.3, 2.65, 0.6), (15.9, 18.1, 1.05, 2.4, 0.5), (19.8, 21.6, 0.8, 2.05, 0.4))):
        x = dice.uniform(-0.2, 0.2)
        ch = "Secondary" if i % 2 else "Primary"
        rock(k, ch, [(y0, x, Z_(z), w * 0.7, h * 0.65), (y0 + 1.0, -x, Z_(z + 0.25), w, h), (y1 - 0.8, x, Z_(z + 0.1), w * 0.82, h * 0.8), (y1, 0, Z_(z - 0.2), w * 0.3, h * 0.3)])
        # A broad tongue of fire that lies along the back of each rock, forward.
        flame(k, [(x * 0.3, y0 + 0.35, Z_(z + h * 0.6)), (-x, y0 + 1.15, Z_(z + h + 0.22)), (x, y1 - 0.8, Z_(z + h * 0.8 + 0.14)), (0, y1 + 0.15, Z_(z + h * 0.3 - 0.1))], max(0.75, w * 0.68), 0.24)
        # Light in the crack under the rock.
        block(k, "Glow", -w * 0.62, w * 0.62, y0 + 0.9, y1 - 0.8, Z_(z - h * 0.75), Z_(z - h * 0.75 - 0.35))
        # Side stones end above the orange clips of the conductor. The last rock is too small to carry any.
        for x_ in (-1, 1) if i < 4 else ():
            plate(k, "Primary" if i % 2 else "Secondary", [(y0 + 0.4, Z_(z - 0.55)), (y0 + 1.3, Z_(max(z - 1.5, 1.62))), (y1 - 0.9, Z_(max(z - 1.3, 1.62))), (y1 - 0.2, Z_(z - 0.7)), (y1 - 1.2, Z_(z - 0.15))], x_ * (w * 0.68), x_ * (w * 0.68 + 0.42), 0.12)
            bolt(o, (x_ * (w * 0.68 + 0.42), (y0 + y1) / 2, Z_(max(z - 0.85, 1.97))), (x_, 0, 0), 0.2, "Accent")
    # The point of the rail glows like a hot iron.
    k.loft("Accent", FLAT, [[(-w, y, Z_(z0)), (w, y, Z_(z0)), (w, y, Z_(z1)), (0, y, Z_(z1 + 0.25)), (-w, y, Z_(z1))] for y, w, z0, z1 in ((21.8, 0.75, 0.98, 1.95), (24.0, 0.1, 0.62, 0.8))])


def clamp(k, o, y, top, knobs=True):
    """An iron clamp with a knob of rock at each end."""
    for x in (-1, 1):
        block(k, "Hardware", x * 1.28, x * 1.88, y - 0.45, y + 0.45, -top, top, 0.14)
        block(k, "Accent", x * 1.7, x * 2.2, y - 0.56, y + 0.56, -1.2, 1.2, 0.18)
        for z in (-0.65, 0.65):
            bolt(o, (x * 2.2, y, z), (x, 0, 0), 0.22)
        for s in (-1, 1) if knobs else ():
            rock(k, "Secondary", [(y - 0.7, x * 1.6, s * top, 0.25, 0.25), (y, x * 1.7, s * top, 0.62, 0.55), (y + 0.65, x * 1.6, s * top, 0.3, 0.25)])
    for s in (-1, 1):
        block(k, "Hardware", -1.88, 1.88, y - 0.48, y + 0.48, s * (top - 0.32), s * (top + 0.25), 0.12)


def feed(k, o):
    """The capacitor cells between the boulder and the hub, fed by the fire through thick cables."""
    bar(k, "Hardware", [(y, 0, 0, 1.6, 1.9) for y in (-11.6, -4.6)])
    for x in (-1, 1):
        for s in (-1, 1):
            cell(k, o, x * 2.35, s * 1.95, -11.2, -4.6, "Secondary", "Hardware")
        hose(k, o, [(x * 3.0, -11.6, -0.3), (x * 3.95, -9.4, -0.5), (x * 3.95, -6.6, -0.5), (x * 2.5, -4.6, -0.7)], 0.32, "Hardware", band="Accent")
        block(k, "Primary", x * 1.6, x * 3.5, -8.3, -7.5, -0.35, 0.35, 0.1)
    for s in (-1, 1):
        for y0, y1 in ((-10.9, -8.2), (-7.6, -4.9)):
            rock(k, "Primary", [(y0, 0, s * 3.2, 0.9, 0.45), (y0 + 0.8, 0.15, s * 3.45, 1.55, 0.75), (y1, -0.1, s * 3.2, 1.0, 0.5)])
            bolt(o, (0, (y0 + y1) / 2, s * 4.1), (0, 0, s), 0.28, "Accent")
        rod(k, "Detail", (0, -11.4, s * 2.2), (0, -4.6, s * 2.2), 0.55, 6)


def build():
    b, k, o = made("ExtinctionRailgun3", PAINTS, dict(Primary=(0.15, 0.8), Secondary=(0.1, 0.75), Accent=(0.5, 0.4), Hardware=(0.5, 0.4), Detail=(0.85, 0.35)))
    for s in (1, -1):
        rail(k, o, s)
    for y, top in ((7.05, 2.5), (11.65, 2.35), (18.95, 1.95)):
        clamp(k, o, y, top, y < 18)
    hub(k, o, "Primary", "Hardware", "Accent")
    feed(k, o)
    boulder(k, o)
    debris(k, o)
    trail(k, o)
    # The far model needs one piece of each color in the main mesh: specks on the hub, too small to see.
    studs(b.main, [(0.95 + 0.11 * i, -0.8, -3.55) for i in range(6)], (0, 0, -1), 0.05)
    return b
