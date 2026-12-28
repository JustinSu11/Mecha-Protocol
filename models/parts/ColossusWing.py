"""Colossus wing, "Mountain's Shoulder", set Living Mountain. One slab of a mountain cut to an airfoil: six thick beds of warm
and cool stone, folded, and broken off in big steps at the trailing edge and the tip, where an iron spar is left bare. A geode
splits it from the root to two thirds of the span, with teal crystals deep inside, and three forged iron clamps hold the
split shut. The lift fan sits at the root over the geode's deepest end. The mech is at -x, +y is forward."""

from kit.remake import *  # noqa: F403
from kit.specials import balance

GRADE = "Colossus"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = dict(
    Primary="#96401c",
    Ivory="#b08347",
    Red="#59212b",
    Secondary="#3a425c",
    Rock="#4f5d6a",
    Foam="#5f7f79",
    Hardware="#1b1a20",
    Detail="#7b838f",
    Accent="#05443b",
    Gold="#0a7d66",
)
GLOW = "#16caa0"
MESHES = {
    "Detail.Fan": [("fan", None), ("keepfan", None)],
    "Hardware.LawA": [("flap", None)],
    "Primary": [("*", ("Primary", "Ivory", "Red"))],
    "Secondary": [("*", ("Secondary", "Rock", "Foam", "Hardware", "Detail"))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Glow": [("*", ("Glow",))],
}
PLAIN = 9000
# the crystals' light: deep down at the foot of the split, full at the tips
SHADES = {"Glow": lambda point, _facing: 0.55 + 0.45 * max(0.0, min(1.0, (point.z + 1.0) / 2.6))}

ROOT, TIP = -27.0, 29.6
LEAD = ((-28.0, 12.6), (-14.0, 12.0), (0.0, 8.8), (14.0, 5.0), (24.0, 1.2), (29.6, -2.6))
BACK = ((-28.0, -11.0), (-14.0, -10.6), (2.0, -9.4), (16.0, -8.4), (29.6, -7.0))

# The beds from the bottom up: stone, how far back it reaches (0 leading edge, 1 trailing edge), how far out.
BEDS = (
    ("Secondary", 1.0, 25.5),
    ("Primary", 0.91, 23.0),
    ("Rock", 0.8, 26.5),
    ("Ivory", 0.68, 19.0),
    ("Red", 0.56, 13.0),
)
LEVELS = (0.0, 0.2, 0.39, 0.6, 0.8, 1.0)  # where the beds meet, from the underside (0) to the top (1)


def lerp_at(table, x):
    for a, b in zip(table, table[1:]):
        if x <= b[0]:
            return a[1] + (b[1] - a[1]) * max(0, x - a[0]) / (b[0] - a[0])
    return table[-1][1]


def smooth(a, b, x):
    q = max(0.0, min(1.0, (x - a) / (b - a)))
    return q * q * (3 - 2 * q)


def thick(x):
    return 1.0 - 0.52 * (x - ROOT) / (TIP - ROOT)


def yt(u):
    """An airfoil's half thickness, 1 at its thickest, with a blunt nose so that the beds show in front."""
    n = 10 * (0.2969 * math.sqrt(max(u, 0)) - 0.126 * u - 0.3516 * u * u + 0.2843 * u**3 - 0.1015 * u**4)
    return max(n, 0.5 * (1 - smooth(0.0, 0.2, u)) + 0.08, 0.62 * smooth(0.4, 0.75, u))


def fold(x, u=0.0):
    """How high the beds are bent here: the same bend in every bed, as in folded rock."""
    return (0.95 * math.sin(x * 0.21 + u * 2.2 + 0.4) + 0.12 * math.sin(x * 0.53 - u * 3.0)) * (0.4 + 0.6 * thick(x))


def height(x, u, level):
    """The height of the face between two beds."""
    top, low = 4.0 * yt(u) * thick(x) ** 0.8, -4.1 * yt(u) * thick(x) ** 0.8
    soft = 0.35 + 0.65 * math.sin(math.pi * level)  # the skin bends less than the beds inside
    return low + (top - low) * level + fold(x, u) * soft * 0.75


def along_(x, u, z=0.0):
    """A point of the wing: x out, u from the leading edge (0) to the trailing edge (1)."""
    lead, back = lerp_at(LEAD, x), lerp_at(BACK, x)
    return Vector((x, lead - (lead - back) * u, z))


# ---- the two openings: the geode's split and the well of the fan
FAN_X, FAN_R = -19.0, 4.5
FAN = Vector((FAN_X, along_(FAN_X, 0.42).y, 0))
SPLIT = (-17.0, 12.0)


def split_mid(x):
    return 0.375 + 0.05 * math.sin(x * 0.19 + 0.9)


def split_half(x, k):
    """Half the width of the split in bed k, in u. Lower beds stand further in, so the walls go down in steps."""
    a, b = SPLIT
    if not a - 3 < x < b:
        return 0.0
    w = 0.245 * (1 - smooth(a, b, x) * 0.6) * (1 - smooth(b - 6, b, x))
    jag = 0.02 * math.sin(x * 1.1 + k * 2.1) + 0.01 * math.sin(x * 2.3 + k)
    return max(0.0, w * (0.5 + 0.13 * k) + jag * (w > 0.02))


def gap(x, k):
    """What is cut out of bed k at x, as (from, to) in u, or nothing."""
    if k == 0:
        return None
    ends = []
    half = split_half(x, k)
    if half > 0.004:
        ends.append((split_mid(x) - half, split_mid(x) + half))
    d = abs(x - FAN_X)
    r = FAN_R + 0.5
    if d < r:
        lead, back = lerp_at(LEAD, x), lerp_at(BACK, x)
        chord = math.sqrt(r * r - d * d)
        ends.append(((lead - FAN.y - chord) / (lead - back), (lead - FAN.y + chord) / (lead - back)))
    if not ends:
        return None
    return min(e[0] for e in ends), max(e[1] for e in ends)


def rear_of(k):
    """Where bed k broke off behind: it follows the fold, and whole blocks of it are gone."""
    rnd_ = random.Random(71 + k)
    joints, x = [], ROOT
    while x < TIP + 6:
        step = rnd_.uniform(4.0, 8.5)
        joints.append((x, x + step, rnd_.uniform(-0.07, 0.03), rnd_.uniform(-0.03, 0.03)))
        x += step

    def cap(x):  # past the flaps whole slabs are gone, in two big steps down to the tip
        return 1.0 if x < 14.5 else 0.8 if x < 20.5 else 0.6

    def at(x):
        for x0, x1, off, slant in joints:
            if x < x1:
                q = (x - x0) / (x1 - x0)
                wave = 0.075 * math.sin(x * 0.21 + 0.4 + k * 0.12) if k else 0
                return min(cap(x), BEDS[k][1] + wave + (off + slant * (q - 0.5) * 2 if k else off * 0.2))
        return BEDS[k][1]

    return at, sorted([j[0] for j in joints] + [14.5, 20.5])


def bed(p, k):
    """One bed of stone, lofted along the span, in front of and behind the openings."""
    ch, _, reach = BEDS[k]
    rear, joints = rear_of(k)
    rnd_ = random.Random(31 + k)
    xs = {ROOT, reach}
    x = ROOT
    while x < reach:
        xs.add(round(x, 2))
        x += 1.9
    for j in joints:
        if ROOT < j < reach - 0.5:
            xs.update((round(j - 0.09, 2), round(j + 0.09, 2)))
    for e in (*SPLIT, FAN_X - FAN_R - 0.5, FAN_X + FAN_R + 0.5):
        if ROOT < e < reach:
            xs.update((round(e - 0.02, 2), round(e + 0.02, 2)))
    xs = sorted(xs)
    lo, hi = LEVELS[k], LEVELS[k + 1]
    jit = {x: (rnd_.uniform(-0.06, 0.06), rnd_.uniform(-0.01, 0.01), rnd_.uniform(-0.4, 0.4)) for x in xs}

    def ring_at(x, u0, u1, broken):
        dz, du, dx = jit[x]
        end = x >= reach - 0.01 or x <= ROOT + 0.01
        us = [u0 + (u1 - u0) * f for f in (0, 0.05, 0.16, 0.34, 0.56, 0.8, 0.95, 1)]
        ring = []
        for i, u in enumerate(us):  # the top, front to back
            px = x + (0 if end else dx * (0.3 < i < 6))
            if x >= reach - 0.01:  # the broken end of the bed is ragged
                px -= (0.0, 1.6, 0.4, 2.4, 0.9, 2.8, 1.1, 0.3)[(i + k) % 8]
            z = height(px, u, hi) + (dz if 0 < i < 7 else 0) * (0.5 + thick(x)) - (0.14 if i in (0, 7) else 0)
            ring.append(tuple(along_(px, u, z)))
        for i, u in enumerate(reversed(us)):  # the underside, back to front, a little inside the top: every ledge casts a shadow
            inset = (-0.022 if broken else 0) if i == 0 else 0.008 if i == 7 else 0
            px = x - ((0.0, 1.6, 0.4, 2.4, 0.9, 2.8, 1.1, 0.3)[(7 - i + k) % 8] if x >= reach - 0.01 else 0)
            lift = 0.4 if k and broken and i < 2 else -0.06 if k else 0
            ring.append(tuple(along_(px, u + inset, height(px, u, lo) + lift)))
        return ring

    for side in (0, 1):
        run = []
        for x in xs:
            u0 = rnd_.uniform(-0.004, 0.012) + 0.004 * (k % 2) + (0.01 if k in (1, 4) else 0)
            u1 = max(u0 + 0.03, rear(x))
            g = gap(x, k)
            if g is None:
                if side == 0:
                    mid = (u0 + u1) / 2
                    run.append(ring_at(x, u0, u1, True))
                    continue
                u0 = u1 = None
            elif side == 0:
                u1 = min(u1, g[0])
            else:
                u0 = max(u0, g[1])
            if u0 is not None and u1 - u0 > 0.012:
                run.append(ring_at(x, u0, u1, side == 1 or g is None))
            else:
                if len(run) > 1:
                    p.loft(ch, FLAT, run)
                run = []
        if len(run) > 1:
            p.loft(ch, FLAT, run)
    # joints: the cracks along which the blocks of this bed came away, each with a slab's corner still hanging on
    for n, j in enumerate(joints):
        if not ROOT + 2 < j < reach - 2:
            continue
        u1 = rear(j - 0.1)
        u0 = max(0.04, (BEDS[k + 1][1] if k + 1 < len(BEDS) else 0.1) - 0.02)
        g = gap(j, k)
        if g and k:
            u0 = max(u0, g[1] + 0.03)
        if u1 - u0 > 0.12:
            u1 -= 0.06
            lean = 0.9 * (-1) ** (n + k)
            pts = [along_(j + lean * f, u0 + (u1 - u0) * f, height(j + lean * f, u0 + (u1 - u0) * f, hi) - 0.06) for f in (0, 0.45, 1)]
            pipe(p, "Hardware", pts, lambda t: 0.04 + 0.05 * t, 4, 1)
    if k == 0:
        return
    # the dark parting of shale, set back under the bed's broken edge
    run = []
    for x in [*xs, None]:
        u1 = rear(x) if x is not None and x < reach - 1.5 else 0
        g = gap(x, k) if u1 else None
        if u1 and not (g and u1 - 0.07 < g[1]):
            run.append(
                [
                    tuple(along_(x, u, height(x, u, lo) + h))
                    for u, h in ((u1 - 0.07, -0.1), (u1 - 0.016, -0.1), (u1 - 0.016, 0.45), (u1 - 0.07, 0.45))
                ]
            )
        else:
            if len(run) > 1:
                p.loft("Hardware", FLAT, run)
            run = []


def crystal(p, base, lean, r, long):
    """A quartz prism with a six-sided point: dark where it grows, bright at the tip."""
    base, d = Vector(base), Vector(lean).normalized()
    a, b, c = base + d * long * 0.42, base + d * long * 0.72, base + d * long
    spun(p, "Accent", base - d * 0.5, a, [(0, r * 0.82), (0.3, r), (1, r * 0.97)], 6)
    spun(p, "Gold", a, b, [(0, r * 0.97), (1, r * 0.92)], 6)
    spun(p, "Glow", b, c, [(0, r * 0.92), (0.22, r * 0.86), (1, 0.04)], 6)


def geode(b, p):
    """The split: a pale banded rind along both lips, a glowing floor, and the prisms."""
    a, z_ = SPLIT
    rnd_ = random.Random(9)
    floor_z = lambda x, u: height(x, u, LEVELS[1])
    # the rind of agate: a pale band and a thin second one along both lips
    for s_ in (-1, 1):
        for inner, outer, lift, ch in ((-0.01, 0.028, 0.2, "Foam"),):
            run = []
            x = FAN_X + FAN_R + 1.2
            while x < z_ - 1.4:
                half = split_half(x, 4)
                edge = split_mid(x) + s_ * half
                level = max([LEVELS[k + 1] for k, (_, _, reach) in enumerate(BEDS) if x <= reach and edge + s_ * 0.03 <= rear_of(k)[0](x)])
                taper = min(1.0, (z_ - 1.4 - x) / 5)
                us = [edge + s_ * (inner + (outer - inner) * f * taper) for f in (0, 0, 1, 1)]
                run.append([tuple(along_(x, u, height(x, u, level) + h)) for u, h in zip(us, (-0.5, lift, lift, -0.3))])
                x += 1.1
            p.loft(ch, FLAT, run)
    # dark stone in the floor, so that the crystals stand out
    rings = []
    x = a
    while x < z_ - 0.5:
        half = split_half(x, 1) + 0.03
        rings.append(
            [
                tuple(along_(x, split_mid(x) + half * s, floor_z(x, split_mid(x) + half * s) + h))
                for s, h in ((-1, 0.0), (-0.6, 0.22), (0.6, 0.22), (1, 0.0))
            ]
        )
        x += 1.2
    p.loft("Hardware", FLAT, rings)
    # the light in the floor: a crooked vein
    for off, wide in ((0.0, 0.5), (0.07, 0.16), (-0.065, 0.2)):
        pts = []
        x = a
        i = 0
        while x < z_ - 1.5:
            u = split_mid(x) + off * (split_half(x, 1) * 8) + 0.018 * (-1) ** i
            pts.append(along_(x, u, floor_z(x, u) + 0.26))
            x += 1.7
            i += 1
        pipe(p, "Glow", pts, lambda t, wide=wide: wide * (1 - 0.75 * t) + 0.06, 5, 1)
    # the prisms: groups on the floor and out of the walls, big at the root
    spots = []
    x = -12.0
    while x < z_ - 3.0:
        big = 1.0 - 0.62 * (x + 14) / (z_ + 11)
        half = split_half(x, 1)
        mid = split_mid(x)
        chord = lerp_at(LEAD, x) - lerp_at(BACK, x)
        for j, (side, size) in enumerate(((0.0, 1.0), (-0.85, 0.75), (0.85, 0.7), (-0.4, 0.5), (0.45, 0.55), (-0.95, 0.4), (0.95, 0.4))):
            px = x + rnd_.uniform(-0.6, 0.6) + (j % 3) * 0.3
            u = mid + side * split_half(px, 1)
            base = along_(px, u, floor_z(px, u))
            rim = height(px, mid, 1.0) - 0.1
            lean = Vector(
                (rnd_.uniform(0.35, 1.0) * (1 if j < 3 else -0.6), -side * 0.7 + rnd_.uniform(-0.2, 0.2), rnd_.uniform(0.4, 0.75))
            ).normalized()
            long = min((rim - base.z) / lean.z, 8.0 * big * size + 1.2)
            if long > 0.9:
                crystal(p, base, lean, (0.3 + 0.85 * big * size) * min(1.0, half * 8 + 0.35), long)
                if j == 0:
                    tip = base + lean * long * 0.8
                    spots.append([tip.x, tip.y, tip.z, 0.45 + big * 0.75])
        x += 2.8 * big + 0.8
    b.spots["crystals"] = spots


def clamp_(p, x, u1, wide):
    """A forged iron clamp that bites the slab: over the top, round the nose and under, with big bolts."""

    def top(u):
        high = height(x, u, LEVELS[1])
        for k, (_, _, reach) in enumerate(BEDS):
            if x <= reach and u <= rear_of(k)[0](x):
                high = max(high, height(x, u, LEVELS[k + 1]))
        return high

    n = 14
    us = [0.015 + (u1 - 0.015) * i / n for i in range(n + 1)]
    hs = [max(top(u + du) for du in (-0.04, 0, 0.04)) for u in us]
    g = [u for u in us if abs(u - split_mid(x)) < split_half(x, 5) + 0.04]
    if g:  # it bridges the split, arched
        i0, i1 = max(0, us.index(g[0]) - 1), min(n, us.index(g[-1]) + 1)
        for i in range(i0, i1 + 1):
            q = (i - i0) / (i1 - i0)
            hs[i] = hs[i0] + (hs[i1] - hs[i0]) * q + 0.55 * math.sin(math.pi * q)
    path = [along_(x, u, min(4.0, h + 0.3)) for u, h in zip(us, hs)]
    front = along_(x, -0.03, height(x, 0.0, 0.5))
    under = [along_(x, u, height(x, u, 0.0) - 0.3) for u in (0.06, 0.2, 0.36)]
    path = list(reversed(under)) + [front] + path
    hw = wide / 2
    rings = []
    for i, v in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n_ = Vector((1, 0, 0)).cross(d).normalized()
        if i == 3 and n_.y < 0 or i > 4 and n_.z < 0 or i < 3 and n_.z > 0:
            n_ = -n_
        rings.append(
            [
                tuple(v + Vector((sx, 0, 0)) + n_ * h)
                for sx, h in (
                    (-hw, -0.45),
                    (-hw, 0.3),
                    (-hw + 0.35, 0.62),
                    (-0.35, 0.5),
                    (0.35, 0.5),
                    (hw - 0.35, 0.62),
                    (hw, 0.3),
                    (hw, -0.45),
                )
            ]
        )
    p.loft("Hardware", FLAT, rings)
    for s in (-1, 1):  # bright worn edges
        pipe(p, "Detail", [Vector(r[2 if s < 0 else 5]) for r in rings], 0.14, 4, 1)
    for u in (0.1, split_mid(x) - split_half(x, 5) - 0.09, split_mid(x) + split_half(x, 5) + 0.09, u1 - 0.04):
        i = min(range(n + 1), key=lambda i: abs(us[i] - u))
        v = path[i + 4] + Vector((0, 0, 0.45))
        p.slab("Hardware", frame(v, X, Y), poly(8, hw * 0.98, TAU / 16), 0.45, 0.14)
        spun(p, "Detail", v + Vector((0, 0, 0.3)), v + Vector((0, 0, 0.65)), [(0, hw * 0.66), (0.6, hw * 0.66), (1, hw * 0.56)], 12)
        spun(p, "Detail", v + Vector((0, 0, 0.6)), v + Vector((0, 0, 1.0)), [(0, hw * 0.4), (0.75, hw * 0.4), (1, hw * 0.3)], 6)
    end = path[-1]
    lug(p, end + Vector((-hw - 0.15, 0, -0.1)), end + Vector((hw + 0.15, 0, -0.1)), 0.8)


def build():
    b = Remake("ColossusWing", (60, 30, 10), PAINTS, MESHES)
    b.shine = dict(
        Primary=(0.0, 0.88),
        Ivory=(0.0, 0.88),
        Red=(0.0, 0.85),
        Secondary=(0.05, 0.75),
        Rock=(0.0, 0.85),
        Foam=(0.0, 0.75),
        Accent=(0.3, 0.12),
        Gold=(0.2, 0.12),
        Hardware=(0.8, 0.4),
        Detail=(0.7, 0.55),
    )
    p = b.main
    p.bevel = 0.05
    for k in range(len(BEDS)):
        bed(p, k)
    geode(b, p)
    clamp_(p, -12.4, 0.76, 2.8)
    clamp_(p, 2.6, 0.72, 2.6)
    clamp_(p, 14.6, 0.64, 2.3)

    # ---- the iron spar, bare where the beds have broken away, and the tip
    spar = lambda x, dz=0.0: along_(x, 0.3 + 0.1 * smooth(10, TIP, x), fold(x, 0.3) * 0.55 * (1 - smooth(20, TIP, x)) + dz)
    xs = [8.0, 12.0, 16.0, 20.0, 24.0, 28.6]
    h = lambda x: 1.35 - 0.75 * smooth(14, TIP, x)
    w = lambda x: 2.9 - 1.3 * smooth(14, TIP, x)
    for dz in (-1, 1):  # two flanges and a web with holes: an I beam
        p.bent("Hardware", [spar(x, dz * h(x)) for x in xs], [w(x) for x in xs], 0.42, (0, 0, 1))
        pipe(p, "Detail", [spar(x, dz * (h(x) + 0.2)) + Vector((0, w(x) / 2 - 0.15, 0)) for x in xs], 0.13, 4, 1)
    p.bent("Hardware", [spar(x) for x in xs], [h(x) * 2 for x in xs], 0.5, (0, 1, 0))
    for i in range(10):
        x = 16.5 + 1.25 * i
        p.bolt(frame(spar(x, h(x) + 0.2), X, Y), 0, 0.45 * (-1) ** i, 0, 0.34)
    for x in (17.5, 22.0):  # braces back to the lower bed
        a, c = spar(x, -0.4), along_(x + 1.4, 0.55, height(x + 1.4, 0.55, 0.15))
        pipe(p, "Hardware", [a, c], 0.42, 8, 1)
        for e in (a, c):
            spun(p, "Detail", e - Vector((0.5, 0, 0)), e + Vector((0.5, 0, 0)), [(0, 0.55), (0.3, 0.75), (0.7, 0.75), (1, 0.55)], 8)
    end = spar(28.4)
    spun(p, "Hardware", end - Vector((1.6, 0, 0)), end + Vector((1.2, 0, 0)), [(0, 0.8), (0.2, 1.25), (0.75, 1.0), (1, 0.45)], 8)
    spun(p, "Detail", end - Vector((0.8, 0, 0)), end - Vector((0.3, 0, 0)), [(0, 1.3), (0.5, 1.42), (1, 1.3)], 8)
    crystal(p, end + Vector((-0.4, 0, 0.7)), (0.5, 0, 1), 0.55, 2.0)

    # ---- the root: an iron yoke that bites the cube, with a great pin
    mid_y = 0.6
    face_ = frame((-30, mid_y, 0), (0, 1, 0), (0, 0, 1))
    p.slab("Hardware", face_, box(-11.4, -4.8, 11.4, 4.8, 2.4), 1.6, 0.35)
    p.slab("Detail", face_ @ Matrix.Translation((0, 0, 1.5)), box(-10.4, -3.9, 10.4, 3.9, 2.0), 0.35, 0.1)
    for y in (-9.4, -3.4, 3.4, 9.4):
        for z in (-2.9, 2.9):
            p.bolt(face_, y, z, 1.85, 0.66)
    jaw = [(-29.0, -9.4), (-26.2, -8.6), (-24.4, -4.0), (-24.4, 4.4), (-26.0, 10.0), (-29.0, 11.8)]
    for z in (3.0, -4.6):
        p.slab("Hardware", frame((0, 0, z), X, Y), jaw, 1.6, 0.4)
        pipe(p, "Detail", [(x, y, z + 1.65) for x, y in jaw[1:5]], 0.26, 6, 1)
        for x, y in ((-27.6, -7.0), (-27.6, 9.2), (-26.0, -2.6), (-26.0, 3.6)):
            p.bolt(frame((x, y, z + 1.6), X, Y), 0, 0, 0, 0.55)
    for y in (-6.5, 8.0):  # hinge knuckles between the jaws
        spun(p, "Detail", (-27.6, y, -3.6), (-27.6, y, 3.4), [(0, 1.0), (0.1, 1.25), (0.9, 1.25), (1, 1.0)], 12)

    # ---- the flap spar along the trailing edge and its hinges
    for x0, x1 in ((-23.0, -9.5), (-9.0, 3.5), (4.0, 14.0)):
        a, c = along_(x0, 1.01, height(x0, 1.0, 0.05)), along_(x1, 1.01, height(x1, 1.0, 0.05))
        pipe(p, "Hardware", [a, c], 0.62, 10, 1)
        for x in (x0 + 0.7, (x0 + x1) / 2, x1 - 0.7):
            e = a.lerp(c, (x - x0) / (x1 - x0))
            spun(p, "Detail", e - Vector((0.55, 0, 0)), e + Vector((0.55, 0, 0)), [(0, 0.65), (0.2, 0.95), (0.8, 0.95), (1, 0.65)], 10)

    # ---- the fan's well: light and crystals at its bottom, a collar of fitted stones and iron
    z0 = height(FAN_X, 0.42, LEVELS[1])
    zring_ = lambda ch, a, c, r0, r1: p.loft(
        ch,
        FLAT,
        [
            [tuple(FAN + Vector((math.cos(TAU * i / 40) * r, math.sin(TAU * i / 40) * r, z))) for i in range(40)]
            for z, r in ((a, r0), (a, r1), (c, r1), (c, r0), (a, r0))
        ],
        False,
    )
    zring_("Glow", z0 - 0.4, z0 + 0.25, 1.3, 3.6)
    for i in range(7):
        a = TAU * i / 7 + 0.2
        d = Vector((math.cos(a), math.sin(a), 0))
        crystal(p, FAN + d * 3.9 + Vector((0, 0, z0)), Vector((0, 0, 1)) - d * 0.45, 0.65, 3.0 + i % 3 * 0.5)
    for i in range(12):
        a0, a1 = TAU * i / 12 + 0.025, TAU * (i + 1) / 12 - 0.025
        top = 3.75 + 0.35 * (i % 3 == 0)
        ch = ("Rock", "Ivory", "Secondary")[i % 3]
        arc(p, ch, Matrix.Translation(FAN), FAN_R + 0.35, FAN_R + 1.55, a0, a1, z0, top, 0.3, 3)
    zring_("Hardware", z0, 4.05, FAN_R - 0.05, FAN_R + 0.45)
    zring_("Detail", 3.9, 4.35, FAN_R - 0.05, FAN_R + 0.85)
    for i in range(8):
        a = TAU * i / 8 + 0.2
        p.bolt(frame(FAN + Vector((math.cos(a) * (FAN_R + 0.4), math.sin(a) * (FAN_R + 0.4), 4.35)), X, Y), 0, 0, 0, 0.34)

    # the lift comes out below: an iron-shod stone mouth with lit crystal under it and vanes across it
    under = height(FAN_X, 0.42, 0.0)
    zring_("Glow", under - 0.15, under + 0.3, 1.0, 3.7)
    for i in range(10):
        a0, a1 = TAU * i / 10 + 0.04, TAU * (i + 1) / 10 - 0.04
        arc(p, ("Rock", "Ivory")[i % 2], Matrix.Translation(FAN), FAN_R - 0.3, FAN_R + 1.3, a0, a1, under - 0.95, under + 0.4, 0.3, 3)
    zring_("Hardware", under - 1.2, under - 0.6, 3.7, 4.6)
    for i in (-1, 0, 1):
        half = math.sqrt(16.0 - (i * 2.3) ** 2)
        p.bent("Hardware", [FAN + Vector((i * 2.3, s_ * half, under - 0.75)) for s_ in (-1, 1)], [0.55, 0.55], 0.45, (1, 0, 0))
    # and a row of iron ribs under the slab, out to the spar
    for x in (-6.5, 5.0, 16.0):
        last = min(0.92, rear_of(0)[0](x) - 0.06)
        pts = [along_(x, u, height(x, u, 0.0) - 0.15) for u in (0.04, 0.25, 0.5, last)]
        p.bent("Hardware", pts, [1.5] * len(pts), 0.45, (1, 0, 0))
        for v in pts[1:-1]:
            p.bolt(frame(v + Vector((0, 0, -0.25)), X, -Vector(Y)), 0, 0, 0, 0.45)
    lead_ = [along_(x, 0.2, height(x, 0.2, 0.0) - 0.35) for x in (-13.0, -6.0, 2.0, 10.0, 18.0)]
    pipe(p, "Detail", lead_, 0.45, 8, 2)

    # ======== the fan: forged iron blades with a crystal in the hub ========
    f = b.node("fan", at=(FAN.x, FAN.y, 3.0), soft=0)
    for i in range(5):
        a = TAU * i / 5
        polar = lambda da, r, z, a=a: (math.cos(a + da) * r, math.sin(a + da) * r, z)
        rings = []
        for r, w, z in ((1.0, 0.4, 0.0), (2.4, 0.5, 0.05), (FAN_R - 0.45, 0.42, 0.1)):
            rings.append([polar(-w, r, z - 0.35), polar(-w, r, z - 0.1), polar(w, r, z + 0.6), polar(w, r, z + 0.35)])
        f.loft("Detail", FLAT, rings)
    spun(f, "Hardware", (0, 0, -0.6), (0, 0, 1.1), [(0, 1.3), (0.7, 1.45), (1, 1.1)], 24)
    spun(f, "Gold", (0, 0, 0.9), (0, 0, 1.95), [(0, 0.85), (0.4, 0.8), (1, 0.05)], 6)
    balance(b, "fan")

    # ======== one row of iron flaps ========
    y0 = lerp_at(BACK, 0)
    flap = b.node("flap", at=(0, y0, height(0, 1.0, 0.05)), soft=0)
    for x0, x1 in ((-22.3, -10.2), (-8.3, 2.8), (4.7, 13.3)):

        def local(x, d, z):
            return (x, lerp_at(BACK, x) - d - y0, height(x, 1.0, 0.05) - flap_z + z)

        flap_z = height(0, 1.0, 0.05)
        xm = (x0 + x1) / 2
        outline = [(x0, 0.4), (xm, 0.4), (x1, 0.4), (x1 - 0.5, 3.4), (x1 - 1.6, 4.0), (xm, 4.2), (x0 + 1.6, 4.0), (x0 + 0.5, 3.4)]
        flap.loft(
            "Hardware",
            FLAT,
            [[local(x, d, -0.4 + 0.06 * d) for x, d in outline], [local(x, d, 0.45 - 0.07 * d) for x, d in outline]],
        )
        pipe(flap, "Detail", [local(x, d, 0.3 - 0.06 * d) for x, d in outline[2:]], 0.28, 6, 1)
        for i in range(4):
            x = x0 + 1.4 + (x1 - x0 - 2.8) * i / 3
            flap.bent("Hardware", [local(x, 0.6, 0.55), local(x, 3.6, 0.3)], [0.8, 0.45], 0.32, (1, 0, 0))
            flap.bolt(frame(local(x, 1.3, 0.75), X, Y), 0, 0, 0, 0.34)
    b.spots["fan"] = [FAN.x, FAN.y, -3.8, FAN_R]
    return b
