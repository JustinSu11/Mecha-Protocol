"""Splinter Sun: a black barrel that broke into eight long splinters. Red fire holds them together, and they spread at the mouth like the rays of a sun.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.kit import inset
from kit.remake import *  # noqa: F403
from parts.ForbiddenLauncher import Rig, blend, hex_, tinted

GRADE = "Forbidden"
MUZZLE = (0, 13.9, -0.6)
PAINTS = {
    "Primary": "#231b1e",  # black obsidian
    "Secondary": "#93131f",  # crimson enamel
    "Accent": "#d6b06a",  # gold
    "Hardware": "#0f0c0d",
    "Detail": "#8a7b78",
    "Copper": "#94723e",  # old gold
    "Glow": "#ffe6c8",
}
GLOW = "#ffe6c8"
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
PLAIN = 10400
SHADES = {"Glow": tinted(GLOW)}
V = Vector
Z0 = -0.6

COAL, BLOOD, RED, FLAME, HOT = (hex_(c) for c in ("#3a0406", "#9c0a08", "#ff2408", "#ff7a1c", "#ffe6c8"))


def fire(at):
    """Red fire that runs along the barrel."""
    at = V(at)
    n = 0.5 + 0.9 * noise.noise(V((at.x * 0.5, at.y * 0.35, at.z * 0.5))) + 0.35 * noise.noise(at * 1.4)
    return blend([BLOOD, RED, RED, RED, FLAME], n)


# ---- the broken barrel

# Where the cracks change direction, and the outer and inner radius of the barrel there.
KNOTS = [(-6.2, 4.7, 3.85), (-3.6, 4.75, 3.85), (-0.6, 4.75, 3.85), (2.2, 4.75, 3.85), (4.9, 4.8, 3.85), (7.3, 4.95, 3.95), (9.4, 5.3, 4.3), (11.3, 5.85, 5.05), (13.0, 6.5, 6.0)]
GAP = [3.6, 4.2, 4.6, 5.2, 6.0, 7.2, 9.4, 13.6, 21.9]
# For each splinter: where its tip is, how far it bends out, and after which knot it snapped.
SPLINTS = [(13.95, 1.25, 3), (12.8, 1.6, 4), (13.9, 1.8, 3), (12.9, 1.15, 4), (13.7, 1.22, 3), (12.7, 0.8, 3), (13.9, 0.92, 4), (13.1, 1.15, 4)]
LIFT = [0.2, 0.42, 0.16, 0.36, 0.2, 0.3, 0.18, 0.34]


def cracks():
    dice = random.Random(11)
    out = []
    for i in range(8):
        side = 1 if i % 2 else -1
        out.append([45 * i + side * (-1) ** n * dice.uniform(2.6, 6.0) * (1 if n < 7 else 0.3) for n in range(len(KNOTS))])
    return out


CRACKS = cracks()


def splinter(i):
    """The two pieces of a splinter: lists of (y left, y right, angle left, angle right, inner radius, outer radius)."""
    tip, bend, snap = SPLINTS[i]
    left, right = CRACKS[i], [a + (360 if i == 7 else 0) for a in CRACKS[(i + 1) % 8]]
    rows = []
    for n, (y, ro, ri) in enumerate(KNOTS):
        u = max(0.0, (y - 7.3) / (13.0 - 7.3))
        y += u * (tip - 13.6)
        out = (bend - 1) * u * 1.5
        a, b = left[n] + GAP[n], right[n] - GAP[n]
        if b - a < 2.4:  # the point
            a, b = (a + b) / 2 - 1.2, (a + b) / 2 + 1.2
        rows.append([y, y, a, b, ri + out, ro + out])
    slant = 0.55 if i % 2 else -0.55
    a, b = [list(r) for r in rows[: snap + 1]], [list(r) for r in rows[snap:]]
    a[-1][0] += slant - 0.2
    a[-1][1] += -slant - 0.2
    b[0][0] += slant + 0.2
    b[0][1] += -slant + 0.2
    for r in b[:-1]:  # the front piece sits a little higher
        r[4] += LIFT[i]
        r[5] += LIFT[i]
    return a, b


def shard(g, q, ch, rows, ridge=0.0):
    made = []
    for yl, yr, dl, dr, ri, ro in rows:
        y, d = (yl + yr) / 2, (dl + dr) / 2
        half = math.cos(math.radians((dr - dl) / 2))
        up = ridge * min(1, max(0, (y - 5) / 5))
        made.append([tuple(p) for p in (g.at(dl, ro, yl), g.at(d, ro * half + up, y), g.at(dr, ro, yr), g.at(dr, ri, yr), g.at(d, ri * half, y), g.at(dl, ri, yl))])
    q.loft(ch, FLAT, made)


def edge(g, q, rows, s, ch="Accent"):
    """A thin gold line along one long edge of a splinter."""
    bm, strip = q.mesh[ch], []
    for yl, yr, dl, dr, ri, ro in rows:
        y, d, e = (yl, dl, 1) if s < 0 else (yr, dr, -1)
        wide = min(2.1, (dr - dl) * 0.42)
        strip.append([bm.verts.new(p) for p in (g.at(d - e * 0.6, ro - 0.2, y), g.at(d - e * 0.6, ro + 0.12, y), g.at(d + e * wide, ro - 0.06, y))])
    for a, b in zip(strip, strip[1:]):
        for n in range(2):
            bm.faces.new((a[n], a[n + 1], b[n + 1], b[n]))


def flat(g, a, b, u0=0.0, u1=1.0, lift=0.07):
    """The plane of the outer side of a splinter between two stations, with half its width and half its length."""
    spots = [(g.at(s[2], s[5] + lift, s[0]), g.at(s[3], s[5] + lift, s[1])) for s in (a, b)]
    lo = [p.lerp(q, u0) for p, q in zip(*spots)]
    hi = [p.lerp(q, u1) for p, q in zip(*spots)]
    mid = (lo[0] + lo[1] + hi[0] + hi[1]) / 4
    v = ((hi[0] + hi[1]) - (lo[0] + lo[1])).normalized()
    side = (lo[1] - lo[0]) + (hi[1] - hi[0])
    u = (side - v * side.dot(v)).normalized()
    e = g.out((a[2] + a[3] + b[2] + b[3]) / 4)
    n = u.cross(v)
    n = n if n.dot(e) > 0 else -n
    return face(mid, u, v, n), min((lo[1] - lo[0]).length, (hi[1] - hi[0]).length) / 2, ((hi[0] + hi[1]) - (lo[0] + lo[1])).length / 4


def sunmark(g, f, x, y, z, r):
    """A small gold sun with eight rays, inlaid in enamel."""
    at = f @ Matrix.Translation((x, y, 0))
    g.husk(g.o, "Accent", at @ V((0, 0, z - 0.03)), at @ V((0, 0, z + 0.14)), [(0, r * 0.45), (1, r * 0.36)], 10, end=True)
    for i in range(8):
        far = r if i % 2 else r * 0.8
        g.prism(g.o, "Accent", at @ Matrix.Rotation(TAU * i / 8, 4, "Z"), [(r * 0.55, -r * 0.13), (far, 0), (r * 0.55, r * 0.13)], 0.1, z - 0.02)


def dress(g, f, w, h, kind, seed):
    """What sits on one side of a splinter."""
    a, b = w - 0.5, h - 0.3
    if a < 0.35 or b < 0.4:
        return
    if kind == "window":
        cut = min(a, b) * 0.6
        g.window(f, [(-a + cut, -b), (a, -b), (a, b - cut), (a - cut, b), (-a, b), (-a, -b + cut)], 0.0, tone=fire, stars=5, seed=seed)
    elif kind == "vent":
        g.trimmed(f, box(-a, -b, a, b, 0.3), 0.26, 0.09, c=0.09, flat=True)
        g.vent(f @ Matrix.Translation((0, 0, 0.24)), a * 1.3, b * 1.3, 3)
        for s in (-1, 1):
            for v in (-1, 1):
                g.nut(f, s * a * 0.84, v * b * 0.84, 0.26, 0.13)
    elif kind == "enamel":
        g.trimmed(f, [(-a, -b), (a, -b * 0.7), (a, b * 0.75), (a * 0.1, b), (-a, b * 0.6)], 0.3, 0.1, ch="Secondary", c=0.1, flat=True)
        for x, y in ((-a * 0.7, -b * 0.72), (a * 0.7, -b * 0.45), (a * 0.7, b * 0.55), (-a * 0.7, b * 0.4)):
            g.nut(f, x, y, 0.3, 0.15)
        sunmark(g, f, 0, 0, 0.3, min(a, b) * 0.62)
    else:
        g.trimmed(f, [(-a, -b), (a * 0.6, -b), (a, -b * 0.6), (a, b), (-a * 0.6, b), (-a, b * 0.6)], 0.26, 0.09, c=0.09, flat=True)
        g.trace(f, [(-a * 0.55, -b * 0.6), (-a * 0.55, 0), (a * 0.5, b * 0.6)], 0.26)
        g.trace(f, [(a * 0.55, -b * 0.5), (a * 0.55, 0), (0, -b * 0.4)], 0.26)
        for s in (-1, 1):
            g.nut(f, s * a * 0.7, -s * b * 0.8, 0.26, 0.15)


KINDS = [
    ("", "", "", "enamel", "vent"),
    ("", "window", "plate", "vent", "enamel"),
    ("", "vent", "window", "plate", "window"),
    ("", "", "", "vent", "enamel"),
]


def barrel(g):
    k, o = g.k, g.o
    # the fire inside: a burning tube that shows in every crack, and a ridge of flame that climbs out of it
    with g.tint(fire):
        g.skin(k, "Glow", [[g.at(22.5 * i, 3.6, y) for i in range(16)] for y in (-5.4, -3, -0.5, 2, 4.5, 7, 8.9)])
    for i in range(8):
        with g.tint(lambda at: blend([RED, FLAME, HOT], (math.hypot(at.x, at.z - Z0) - 3.55) * 0.75 + 0.5 * noise.noise(at))):
            rows = []
            for n in range(7):
                d, r = CRACKS[i][n], KNOTS[n][2]
                w = GAP[n] - 0.2
                rows.append([g.at(d - w, r - 0.3, KNOTS[n][0]), g.at(d, r + 0.5, KNOTS[n][0]), g.at(d + w, r - 0.3, KNOTS[n][0])])
            g.skin(k, "Glow", rows)
    for i in range(8):
        a, b = splinter(i)
        flats = []
        for piece in (a, b):
            shard(g, k, "Primary", piece, 0.0 if piece is a else 0.35)
            for s in (-1, 1):
                edge(g, k, piece, s)
            flats += [(p, q) for p, q in zip(piece, piece[1:])]
        for n, (p, q) in enumerate(flats[:5]):
            if n == 0 or i in (0, 3, 4, 7) and n < 3:
                continue  # under the collar and the bearing plate
            dress(g, *flat(g, p, q), KINDS[i % 4][n], i * 10 + n)
        # rivets along its edges
        for p, q in flats:
            for t in (0.2, 0.5, 0.8) if q[0] - p[0] > 1.2 else (0.5,):
                if i in (0, 3, 4, 7) and -3 < p[0] < 2:
                    continue
                for c in (0, 1):
                    y, d, rad = (p[n] + (q[n] - p[n]) * t for n in (c, 2 + c, 5))
                    e = (1, -1)[c]
                    mid = (p[2] + p[3]) / 2
                    if abs(mid - d) > 7:
                        turn = math.radians(4.4)
                        g.bolt(g.at(d + e * 4.4, rad * math.cos(turn) - 0.06, y), g.out(mid), 0.09, "Detail")
        # old cracks that were filled with gold, and run in from both edges
        dice = random.Random(i + 40)
        for n, low, far in ((0, 0.45, 0.5), (5, 0.04, 0.92)):
            p, q = flats[n]
            for e in (0, 1):
                j = lambda: dice.uniform(-0.05, 0.05)
                way = [(0.09, low), (0.22 + j(), low + 0.3 * far), (0.21 + j(), low + 0.52 * far), (0.34 + j(), low + 0.74 * far), (0.36 + j(), low + far)]
                fork = [way[1], (0.33 + j(), low + 0.4 * far), (0.42 + j(), low + 0.5 * far)]
                for line in (way, fork):
                    pts = []
                    for u, t in line:
                        yl, yr, dl, dr, _, ro = (a + (b - a) * t for a, b in zip(p, q))
                        y = (yl + yr) / 2
                        crest = g.at((dl + dr) / 2, ro * math.cos(math.radians((dr - dl) / 2)) + 0.35 * min(1, max(0, (y - 5) / 5)) * (n > 0), y)
                        pts.append(g.at((dl, dr)[e], ro, y).lerp(crest, u * 2))
                    pipe(o, "Accent", pts, 0.07, 4, 1)
        # the inner side of the blade: ribs on both sides of a vein, and gold pins
        for p, q, t in ((b[-3], b[-2], 0.15), (b[-3], b[-2], 0.6), (b[-2], b[-1], 0.05), (b[-2], b[-1], 0.4)):
            y, dl, dr, ri = (p[n] + (q[n] - p[n]) * t for n in (0, 2, 3, 4))
            d, half = (dl + dr) / 2, (dr - dl) / 2
            for e in (-1, 1):
                at = g.at(d + e * half * 0.56, ri * math.cos(math.radians(half * 0.6)), y)
                f = face(at, V((-g.out(d).z, 0, g.out(d).x)), Y, -g.out(d))
                wide = math.radians(half) * ri * 0.2
                o.slab("Detail", f @ Matrix.Translation((0, 0, -0.12)), box(-wide, -0.14, wide, 0.14), 0.3, 0.05)
                g.bolt(f @ V((0, 0.42, 0)), -g.out(d), 0.11, "Accent", o)
        # a gold talon on its point
        yl, yr, dl, dr, ri, ro = b[-1]
        back = b[-2]
        t = 0.55 / (yl - back[0])
        rows = []
        for u, grow in ((1 - t, 0.18), (1, 0.16)):
            y, a0, a1, r0, r1 = (back[n] + (b[-1][n] - back[n]) * u for n in (0, 2, 3, 4, 5))
            g0 = math.degrees(grow / r1)
            top = r1 * math.cos(math.radians((a1 - a0) / 2)) + 0.35 + grow
            rows.append([g.at(a0 - g0, r1 + grow, y), g.at((a0 + a1) / 2, top, y), g.at(a1 + g0, r1 + grow, y), g.at(a1 + g0, r0 - grow, y), g.at(a0 - g0, r0 - grow, y)])
        point = g.at((dl + dr) / 2, (ri + ro) / 2 + 0.25, yl + 0.55)
        rows.append([point + (x - sum(rows[1], V((0, 0, 0))) / 5) * 0.12 for x in rows[1]])
        g.skin(k, "Accent", rows, True, True)
        # the blade at its tip: a gold spine, and a vein of fire on its inner side
        spine = [((p[2] + p[3]) / 2, p[5] * math.cos(math.radians((p[3] - p[2]) / 2)) + 0.35 * min(1, max(0, (p[0] - 5) / 5)), p[0]) for p in b[-3:]]
        pipe(k, "Accent", [g.at(d, r + 0.02, y) for d, r, y in spine], lambda t: 0.2 - 0.08 * t, 4, 1)
        with g.tint(lambda at: blend([HOT, FLAME, RED, BLOOD], (at.y - 9.2) / 3.6)):
            rows = []
            for p, wide in zip(b[-3:], (5.0, 3.6, 0.8)):
                d, r = (p[2] + p[3]) / 2, p[4] * math.cos(math.radians((p[3] - p[2]) / 2))
                y = p[0] - (0.5 if wide < 1 else 0)
                rows.append([tuple(x) for x in (g.at(d - wide, r + 0.1, y), g.at(d + wide, r + 0.1, y), g.at(d, r - 0.22, y))])
            k.loft("Glow", FLAT, rows)
        # gold lines beside the spine, and black chips that float in the fire of the crack
        for e in (-1, 1):
            way = []
            for p, u in ((b[-3], 0.55), (b[-2], 0.5), (b[-1], 0.2)):
                d, half = (p[2] + p[3]) / 2, (p[3] - p[2]) / 2
                way.append(g.at(d + e * half * u, (p[5] + 0.18) * math.cos(math.radians(half * 0.75)), p[0]))
            pipe(o, "Accent", [way[0], way[1], way[1].lerp(way[2], 0.5)], 0.07, 4, 1)
        dice = random.Random(i)
        for n, t in ((0, 0.6), (3, 0.75), (4, 0.4), (5, 0.3)):
            d = CRACKS[i][n] + (CRACKS[i][n + 1] - CRACKS[i][n]) * t
            y = KNOTS[n][0] + (KNOTS[n + 1][0] - KNOTS[n][0]) * t
            if n == 0 and i % 4 == 0:
                continue
            f = g.face(d + dice.uniform(-1.5, 1.5), KNOTS[n][2] + 0.25, y)
            spin = dice.uniform(0, TAU)
            pts = [(math.cos(TAU * q / 5 + spin) * w, math.sin(TAU * q / 5 + spin) * w * 1.5) for q, w in enumerate([dice.uniform(0.17, 0.3) for _ in range(5)])]
            o.slab("Primary", f, pts, 0.42, 0.07)
        # hot staples: fire that bridges the crack and holds the pieces, in gold sockets
        for n, y in ((1, -4.4), (3, 3.6)):
            lo, hi = KNOTS[n - 1 if n == 1 else n], KNOTS[n if n == 1 else n + 1]
            u = (y - lo[0]) / (hi[0] - lo[0])
            m = n - 1 if n == 1 else n
            d = CRACKS[i][m] + (CRACKS[i][m + 1] - CRACKS[i][m]) * u
            p, q = g.at(d - 8, 4.8, y), g.at(d + 8, 4.8, y + 0.25)
            with g.tint(lambda at: FLAME):
                spun(k, "Glow", p, q, [(0, 0.24), (0.5, 0.16), (1, 0.24)], 4)
            for c, t in ((p, -8), (q, 8)):
                g.husk(o, "Accent", c - g.out(d + t) * 0.3, c + g.out(d + t) * 0.3, [(0, 0.36), (0.6, 0.36), (1, 0.24)], 6, end=True)


def mouth(g):
    """The dark bore, its gold lip, and flames that stand up between the splinters."""
    k, o = g.k, g.o
    ring = lambda q, ch, prof, n=16: g.skin(q, ch, [[g.at(360 / n * i, r, y) for i in range(n)] for y, r in prof])
    ring(k, "Hardware", [(0.5, 3.15), (9.7, 3.15)])
    ring(k, "Accent", [(9.3, 3.75), (9.75, 3.7), (9.75, 3.2), (9.4, 3.08)])
    ring(k, "Primary", [(8.7, 4.0), (9.55, 3.95), (9.55, 3.6)])
    with g.tint(lambda at: blend([RED, FLAME], 0.5 + noise.noise(at))):
        ring(k, "Glow", [(8.9, 3.5), (9.0, 4.6)])
        ring(k, "Glow", [(8.6, 3.05), (9.05, 3.05)])
    for i in range(16):
        for s in (0, 1):
            g.seg(o, "Accent" if s else "Detail", 4.4 + s * 2.1, 6.2 + s * 2.1, 2.98, 3.15, 22.5 * i + s * 11.25, 1.6 if s else 3.4, 1)
        g.bolt(g.at(22.5 * i, 3.46, 9.72), Y, 0.13, "Hardware")
    # flames between the splinters: long and short in turn, and they twist
    for i in range(8):
        d0, long = CRACKS[i][6], 4.3 if i % 2 else 3.2
        turn = 9 if i % 3 else -9
        with g.tint(lambda at: blend([HOT, FLAME, RED, RED, BLOOD], (at.y - 8.8) / long + 0.25 * noise.noise(at))):
            rows = []
            for u, wide in ((0, 7.5), (0.3, 7.2), (0.55, 5.0), (0.8, 2.4), (1, 0.4)):
                r, y, d = 4.25 + 1.35 * u**1.4 + 0.2 * math.sin(u * 6), 8.7 + long * u, d0 + turn * math.sin(u * 4) * u
                rows.append([tuple(x) for x in (g.at(d - wide, r, y), g.at(d, r + 0.05 + 0.32 * (1 - u), y), g.at(d + wide, r, y), g.at(d, r - 0.05 - 0.32 * (1 - u), y))])
            k.loft("Glow", FLAT, rows)
    # the sun that burns deep in the bore, behind a black iris
    with g.tint(lambda at: blend([HOT, HOT, FLAME, RED, BLOOD], math.hypot(at.x, at.z - Z0) / 2.4)):
        g.skin(k, "Glow", [[g.at(30 * i, r, y) for i in range(12)] for y, r in ((0.6, 3.1), (1.4, 2.2), (2.3, 1.5), (2.8, 0.6))], end=True)
    for i in range(8):
        a = 45 * i + 22.5
        g.skin(k, "Hardware", [[g.at(a - w, r, y), g.at(a + w, r, y), g.at(a + w * 0.7, r, y + 0.5), g.at(a - w * 0.7, r, y + 0.5)] for r, w, y in ((3.2, 13, 2.3), (2.2, 11, 2.8), (1.25, 2.5, 3.3))], end=True)


def cheeks(g):
    """The plates that carry the bearings, clamped over the splinters, with rams to the breech."""
    k, o = g.k, g.o
    for s in (-1, 1):
        k.slab("Hardware", face((s * 3.5, 0, 0), Y, Z, (s, 0, 0)), box(-2.6, -2.5, 2.6, 2.2, 0.7), 1.15, 0.1)
        f = face((s * 4.6, 0, 0), Y, Z, (s, 0, 0))
        m = 1 if f.col[0].y > 0 else -1
        turn = lambda pts: [(y * m, z) for y, z in (pts if m > 0 else pts[::-1])]
        g.trimmed(f, turn([(-3.3, -1.1), (-2.2, -2.75), (2.0, -2.75), (3.0, -1.5), (4.3, 0), (3.0, 1.5), (2.0, 2.75), (-2.2, 2.75), (-3.3, 1.1)]), 0.55, 0.12, c=0.16)
        for y, z in ((-2.75, 0.95), (-2.75, -0.95), (-1.9, 2.35), (-1.9, -2.35), (1.75, 2.35), (1.75, -2.35), (2.75, 1.3), (2.75, -1.3), (3.6, 0)):
            g.nut(f, y * m, z, 0.55, 0.2)
        for z in (-1, 1):
            g.trace(f, turn([(-2.75 , z * 1.6), (-1.75, z * 2.45), (1.6, z * 2.45), (2.5, z * 1.55)]), 0.55, (), 0.1)
            for i in range(8):  # ribs on its upper and lower edge
                o.slab("Detail", face((s * 4.85, -1.95 + 0.52 * i, z * 2.78), Y, X, (0, 0, z)), box(-0.13, -0.2, 0.13, 0.2, 0.04), 0.2, 0.04)
            g.ram((s * 4.55, -6.5, z * 1.75 - 0.1), (s * 4.75, -2.3, z * 1.75), 0.42, 0.5)


# ---- the breech


def star(g, n, r0, r1, turn, wide):
    """A star of n rays with cut tips: (x, z) points."""
    out = []
    for i in range(n):
        d = turn + 360 * i / n
        for a, r in ((d - 180 / n, r0), (d - wide, r1), (d + wide, r1)):
            e = g.out(a) * r
            out.append((e.x, e.z))
    return out


def feed(g):
    """Eight fat grenades that point out of the breech like the rays of a sun, held between two black stars."""
    k, o = g.k, g.o
    mid = -8.65
    g.lathe(k, "Hardware", [(-11.0, 2.9), (-6.0, 2.9)], 8, 0)
    for i in range(8):
        a = 45 * i + 22.5
        g.grenade(g.at(a, 3.0, mid), g.at(a, 6.72, mid), 1.36, lambda at: blend([RED, FLAME], 0.6 + noise.noise(at)), 10, base=False, sunk=True)
        g.husk(k, "Hardware", g.at(a, 3.6, mid), g.at(a, 4.25, mid), [(0, 1.3), (0, 1.6), (1, 1.6), (1, 1.3)], 8)
        s_ = V((-g.out(a).z, 0, g.out(a).x))
        for n in range(8):
            t = TAU * n / 8 + 0.39
            way = s_ * math.cos(t) + V((0, 1, 0)) * math.sin(t)
            g.bolt(g.at(a, 3.93, mid) + way * 1.5, way, 0.14, "Detail")
        # a gold ray between two grenades, on a dark post
        b = 45 * i
        f = g.face(b, 4.05, mid)
        k.slab("Hardware", f @ Matrix.Translation((0, 0, -1.2)), box(-0.36, -1.75, 0.36, 1.75), 1.25, 0.06)
        rows = [[f @ V((x, y, z)) for x, y in ((-u, -v), (u, -v), (u, v), (-u, v))] for z, u, v in ((-0.05, 0.42, 0.75), (0.5, 0.28, 0.5), (1.75, 0.04, 0.06))]
        g.skin(k, "Accent", rows, end=True)
        for v in (-1.2, 1.2):
            g.nut(f, 0, v, 0.05, 0.17)
    for y, way in ((-6.95, 1), (-10.35, -1)):
        f = face((0, y, Z0), X, Z, (0, way, 0))
        m = 1 if f.col[0].x > 0 else -1
        pts = [(x * m, z) for x, z in star(g, 8, 4.1, 5.35, 0, 6)]
        g.trimmed(f, pts if m > 0 else pts[::-1], 0.6, 0.12, c=0.14)
        for i in range(8):
            e = g.out(45 * i)
            q = face(V((0, y, Z0)) + e * 4.35 + V((0, way * 0.6, 0)), (-e.z, 0, e.x), e, (0, way, 0))
            g.nut(q, 0, 0.45, 0, 0.2)
            with g.tint(fire):
                g.prism(k, "Glow", q, [(-0.36, -0.75), (0.36, -0.75), (0, 0.15)], 0.16, -0.05)
            g.trace(q, [(-0.62, -0.7), (0, 0.32), (0.62, -0.7)], 0, (), 0.1)
            for x, v in ((-0.95, -0.25), (0.95, -0.25), (-0.72, 0.35), (0.72, 0.35)):
                g.nut(q, x, v, 0, 0.12, "Detail")
            e = g.out(45 * i + 22.5)
            g.bolt(V((0, y, Z0)) + e * 3.75 + V((0, way * 0.6, 0)), (0, way, 0), 0.19, "Detail")
    # the collar that the splinters grow out of, with a gold claw on each
    g.skin(k, "Primary", [[g.at(45 * i, r, y) for i in range(8)] for y, r in ((-6.4, 5.0), (-5.6, 5.0), (-5.25, 4.75))])
    g.skin(k, "Accent", [[g.at(45 * i, r, y) for i in range(8)] for y, r in ((-6.05, 5.0), (-6.05, 5.12), (-5.8, 5.12), (-5.8, 5.0))])
    for i in range(8):
        f = g.face(45 * i + 22.5, 4.5, -5.3)
        rows = [[f @ V((x, y, z)) for x, y in ((-u, -0.5), (u, -0.5), (u * 0.55, y1), (-u * 0.55, y1))] for z, u, y1 in ((-0.1, 0.6, 1.0), (0.22, 0.6, 0.95), (0.4, 0.45, 0.55))]
        g.skin(k, "Accent", rows, end=True)
        g.nut(f, 0, -0.1, 0.38, 0.17, "Detail")
        for u in (-1.45, -1.15, 1.15, 1.45):
            o.slab("Detail", g.face(45 * i + 22.5, 4.55, -5.85) @ Matrix.Translation((u, 0, 0)), box(-0.1, -0.42, 0.1, 0.42), 0.22, 0.04)


def sun(g):
    """The back: a sun, under a crust that broke. Eight black splinters close around it."""
    k, o = g.k, g.o
    c = V((0, -11.1, Z0))
    burn = lambda at: blend([BLOOD, RED, RED, FLAME, HOT], 0.5 + 0.9 * noise.noise(at * 0.7) + 0.4 * noise.noise(at * 1.9))
    with g.tint(burn):
        g.skin(k, "Glow", [[g.at(360 * (i + n / 2) / 16, 2.65 * math.cos(t), c.y - 2.65 * math.sin(t)) for i in range(16)] for n, t in enumerate((0.0, 0.35, 0.7, 1.0, 1.3))], end=True)
    g.skin(k, "Accent", [[g.at(22.5 * i, r, y) for i in range(16)] for y, r in ((-10.8, 3.5), (-11.4, 3.4), (-11.4, 2.95), (-11.1, 2.6))])
    for i in range(24):
        g.bolt(g.at(15 * i, 3.18, -11.38), (0, -1, 0), 0.11, "Hardware")
    for i in range(8):
        a = 45 * i + (3 if i % 2 else -3)
        long = 2.85 if i % 2 else 2.3
        rows = [(3.3, 0.62, 0.0), (3.55, 0.6, 0.8), (3.35, 0.42, 1.7), (2.75 if i % 2 else 3.0, 0.06, long)]
        side = V((-g.out(a).z, 0, g.out(a).x))
        lay = lambda grow, lift: [[tuple(g.at(a, r + z * 0.32 + lift, -11.05 - y * (1 + grow * 0.25)) + side * (w + grow) * x) for x, z in ((-1, -1), (1, -1), (0.8, 1), (-0.8, 1))] for r, w, y in rows]
        k.loft("Accent", FLAT, lay(0.12, -0.16))
        k.loft("Primary", FLAT, lay(0, 0.05))
        g.bolt(g.at(a, 3.98, -11.75), g.out(a), 0.17, "Accent")
        for y, r, w in ((-11.35, 3.72, 0.34), (-12.15, 3.92, 0.28), (-12.85, 3.74, 0.15)):
            o.slab("Detail", g.face(a, r, y), box(-w, -0.09, w, 0.09), 0.18, 0.04)
        g.bolt(g.at(a, 3.78, -12.55), g.out(a), 0.12, "Accent")
    # pieces of the crust that still lie on the fire
    dice = random.Random(4)
    for i in range(6):
        t, d = (0.75, 60 * i + 14) if i else (1.5, 0)
        e = (g.out(d) * math.cos(t) - V((0, 1, 0)) * math.sin(t)).normalized()
        f = frame(c + e * 2.52, e.orthogonal().normalized(), e)
        pts = [(math.cos(TAU * n / 5 + i) * r, math.sin(TAU * n / 5 + i) * r) for n, r in enumerate([dice.uniform(0.42, 0.72) for _ in range(5)])]
        f = face(c + e * 2.52, e.orthogonal().normalized(), e.cross(e.orthogonal().normalized()), e)
        g.trimmed(f, pts, 0.28, 0.08, c=0.08, flat=True)


def build():
    g = Rig("ForbiddenLauncher3", PAINTS, MESHES, z0=Z0)
    barrel(g)
    mouth(g)
    cheeks(g)
    feed(g)
    sun(g)
    g.bearing(5.0, 2.5)
    g.anchor((0, -8.6, Z0))
    return g.b
