"""ForbiddenRamPlate, "ContinentSplitter". Forbidden ram plate, "ContinentSplitter": a black steel splitting wedge drives two small continents apart. Real height fields, cliffs cut down to the magma. The front is +y"""

from mathutils.kdtree import KDTree

from kit.remake import *  # noqa: F403

GRADE = "Forbidden"
PAINTS = dict(Primary="#1c1d23", Secondary="#0b2a44", Accent="#c9471a", Hardware="#141416", Detail="#aab2bd", Gold="#c2a06a", Foam="#36452a", Rock="#514540", Ivory="#eef4fa", Copper="#b0662c", Red="#701c12")
LAND = ("Primary", "Secondary", "Accent", "Gold", "Copper", "Red", "Hardware", "Detail", "Ivory", "Foam", "Rock", "Void")
# The two continents drift apart and back, each with its magma and city lights.
SIDES = ("land", "shal", "fir", "city", "car", "magma")

MESHES = {
    "Secondary.Slide": [(name + "L", LAND) for name in SIDES] + [("flyL*", LAND)],
    "Secondary.Fork": [(name + "R", LAND) for name in SIDES] + [("flyR*", LAND)],
    "Glow.Slide": [(name + "L", ("Glow",)) for name in SIDES] + [("flyL*", ("Glow",))],
    "Glow.Fork": [(name + "R", ("Glow",)) for name in SIDES] + [("flyR*", ("Glow",))],
    "Primary": [("*", LAND)],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"
ORANGE = (1.0, 0.323, 0.051)
# The corners of the cracks in the rift and their colour: white-hot down the middle of a crack, deep orange under the rock.
CRACKS = []
TREE = []


def magma(point, _facing):
    """City lights stay bright. The cliffs are magma: dark crust with yellow cracks. The rift has its own colours."""
    at = Vector((point.x / 0.956, point.y / 0.784, point.z / 0.971))
    if -2.45 < at.y < -2.05 and abs(at.x) < 4.5 and abs(at.z) < 6.5:
        if not TREE:
            tree = KDTree(len(CRACKS))
            for i, (co, _) in enumerate(CRACKS):
                tree.insert(co, i)
            tree.balance()
            TREE.append(tree)
        _, i, far = TREE[0].find(at)
        return CRACKS[i][1] if far < 0.3 else (0.11, 0.006, 0.001)
    for _, place, r in LOOSE:  # the loose blocks only smoulder underneath
        if (at - Vector(place)).length < r * 1.45:
            ember = max(0, noise.noise(point * 3.0))
            return (0.45 + 0.55 * ember, 0.03 + 0.2 * ember, 0.003)
    if point.y > 0.9:
        return ORANGE
    vein = 1 - abs(noise.noise(Vector((point.x * 0.9, point.z * 0.55, point.y * 1.4))) * 2.2)
    vein = max(0, min(1, vein)) ** 3
    patch = 0.5 + 0.5 * noise.noise(point * 0.5)
    k = max(0.04, min(1, vein * 0.85 + (patch - 0.45) * 0.9))
    shares = (0.3 + 0.7 * min(1, k * 2.2), 0.02 + 0.95 * k * k, 0.02 + 0.5 * k**4)
    return tuple(a * b for a, b in zip(shares, ORANGE))


SHADES = {"Glow": magma}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def rock(p, place, center, size, seed, ch="Rock", sub=3):
    """A scooped out piece of broken crust, not round."""
    r = random.Random(seed)
    dents = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(0.12, 0.34), r.uniform(0.35, 0.75)) for _ in range(13)]
    for v in bmesh.ops.create_icosphere(p.mesh[ch], subdivisions=sub, radius=1)["verts"]:
        d = v.co.normalized()
        k = 1.0
        for n, deep, wide in dents:
            x = (d - n).length / wide
            if x < 1:
                k -= deep * (1 - x * x)
        q = [max(-0.82, min(0.82, d[i] * min(k, 0.98) * 1.12)) for i in range(3)]
        v.co = place @ (Vector(center) + Vector([q[i] * size[i] for i in range(3)]))


# Loose rock that hangs round the pair: side, place, size. Each drifts with its continent.
LOOSE = [(s, at, r) for s, at, r in (
    ("L", (-3.4, 3.2, 6.9), .62), ("L", (-2.7, 4.2, 4.9), .3), ("L", (-3.0, 3.6, -6.5), .55), ("L", (-2.5, 4.4, -4.6), .26), ("L", (-11.0, 1.6, 4.4), .5),
    ("L", (-11.3, 1.0, 1.4), .3), ("L", (-9.6, 2.2, -6.4), .42), ("L", (-7.0, 1.4, -7.4), .28), ("L", (-3.0, 2.2, .9), .24), ("L", (-10.6, 4.0, -3.8), .48), ("L", (-3.3, 4.4, 2.4), .24), ("L", (-10.8, 3.0, 6.6), .4),
    ("R", (3.1, 3.6, 6.4), .5), ("R", (2.6, 4.4, 7.3), .24), ("R", (3.5, 3.0, -6.9), .66), ("R", (2.7, 4.2, -5.2), .3), ("R", (11.0, 1.2, 3.9), .55),
    ("R", (11.2, 1.8, -2.4), .34), ("R", (10.6, 4.0, -5.8), .5), ("R", (3.2, 4.4, -2.9), .26), ("R", (10.9, 2.6, .8), .36), ("R", (9.4, 2.0, 6.7), .4), ("R", (7.4, 1.2, 7.4), .24), ("R", (3.0, 2.4, -1.6), .24))]


def flying(b, side, at, r):
    """A broken block of crust, dark on top and still glowing underneath."""
    i = int(abs(at[0] * 31 + at[2] * 17))
    q = b.node(f"fly{side}{i}", at, None, 0)
    r = r * 1.35
    rs = random.Random(i)
    rock(q, FLAT, Vector((0, 0, 0)), (r, r * .8, r * rs.uniform(.8, 1.2)), i, "Rock" if i % 3 else "Copper", 1)
    rock(q, FLAT, Vector((r * .12, -r * .28, -r * .42)), (r * .62,) * 3, i + 1, "Glow", 1)


def crack_rift(q):
    """Plates of dark rock over the melt. The gaps between them are the cracks: each one's own strip of glow, hot in the middle."""
    rs = random.Random(31)
    seeds = []
    for _ in range(900):  # big slabs and small shards, never a regular pattern
        v = Vector((rs.uniform(-4.3, 4.3), rs.uniform(-6.3, 6.3)))
        room = .62 + 1.1 * max(0, noise.noise(Vector((v.x * .7, v.y * .7, 5.0))) + .35)
        if all((v - o).length > room for o in seeds):
            seeds.append(v)
    bend = lambda v: v + Vector((noise.noise(Vector((v.x * 1.5, v.y * 1.5, 11.0))), noise.noise(Vector((v.x * 1.5, v.y * 1.5, 17.0))))) * .42
    bound = [Vector(v) for v in ((-3.4, -6.2), (3.4, -6.2), (4.2, -3.0), (4.2, 3.0), (3.4, 6.2), (-3.4, 6.2), (-4.2, 3.0), (-4.2, -3.0))]
    bm = q.mesh["Glow"]
    for n, a in enumerate(seeds):
        cell = bound
        for c in seeds:
            if c is a or (c - a).length > 4.6:
                continue
            mid, way = (a + c) / 2, c - a
            cut = []
            for k, v in enumerate(cell):
                w = cell[(k + 1) % len(cell)]
                dv, dw = (v - mid).dot(way), (w - mid).dot(way)
                if dv <= 0:
                    cut.append(v)
                if (dv < 0 < dw) or (dw < 0 < dv):
                    cut.append(v.lerp(w, dv / (dv - dw)))
            cell = cut
            if not cell:
                break
        if len(cell) < 3:
            continue
        heart = sum(cell, Vector((0, 0))) / len(cell)
        edge = []
        for k, v in enumerate(cell):
            w = cell[(k + 1) % len(cell)]
            steps = max(1, int((w - v).length / .3))
            edge += [v.lerp(w, t / steps) for t in range(steps)]
        lip, rim, hot = [], [], []
        for v in edge:
            wide = max(.012, .085 + .42 * noise.noise(Vector((v.x * .65, v.y * .65, 3.0))) + .08 * noise.noise(Vector((v.x * 3.1, v.y * 3.1, 1.0))))
            inn = (heart - v).normalized()
            far = (heart - v).length
            lip.append(v + inn * min(wide, far * .7))
            rim.append(v + inn * min(wide + .13, far * .85))
            heat = max(0, min(1, .58 + 1.6 * noise.noise(Vector((v.x * .55, v.y * .55, 9.0))) - .35 * max(0, abs(v.y) - 3.5) / 2.5))
            hot.append((1.0, .09 + .8 * heat**3, .004 + .6 * heat**6))
        P = lambda v, y=-2.19: (bend(v).x, y, bend(v).y)
        rows = [(edge, hot), (lip, [(.95, .05 + .16 * h[1], .006) for h in hot]), (rim, [(.2, .01, .001)] * len(edge))]
        verts = []
        for points, colors in rows:
            verts.append([bm.verts.new(P(v)) for v in points])
            CRACKS.extend((Vector(P(v)), c) for v, c in zip(points, colors))
        m = len(edge)
        for row in (0, 1):
            for k in range(m):
                j = (k + 1) % m
                f = [verts[row][k], verts[row][j], verts[row + 1][j], verts[row + 1][k]]
                a_, b_, c_ = (v.co for v in f[:3])
                if (b_ - a_).cross(c_ - a_).y < 0:
                    f.reverse()
                try:
                    bm.faces.new(f)
                except ValueError:
                    pass
        # the plate itself: a tilted, broken block that stands over the lips of its cracks
        high = -2.04 + rs.uniform(0, .45)
        tilt = Vector((rs.uniform(-.18, .18), rs.uniform(-.14, .14)))
        low = [P(v, -2.17) for v in lip]
        top = [P(v.lerp(heart, .3), high + (v - heart).dot(tilt) + rs.uniform(-.07, .07)) for v in lip]
        q.loft("Hardware" if rs.random() < .6 else "Rock", FLAT, [low, top])


def build():
    b = Remake("ForbiddenRamPlate", (24, 8, 16), PAINTS, MESHES); p = b.main
    rr = random.Random(12)
    N = lambda x, z, f, o=0.0: noise.noise(Vector((x * f + o, z * f - o, o * .37)))
    def ridged(x, z, o):
        s, a, f, w = 0.0, 1.0, .40, 1.0
        x, z = x + .5 * noise.noise(Vector((x * .5, z * .5, o))), z + .5 * noise.noise(Vector((z * .5, x * .5, o + 3)))
        for _ in range(4):
            n = (1 - abs(noise.noise(Vector((x * f + o, z * f + o * 1.7, .5))))) ** 2; s += n * a * w; w = min(1, max(0, n * 1.6)); a *= .45; f *= 2.05
        return s / 1.5
    SEA = 1.45
    curv = lambda x, z: -1.75 * max(0, abs(x) - 2.5) ** 2 / 90 - 1.25 * (z / 8.0) ** 2
    def sm(a, b_, x): x = max(0, min(1, (x - a) / (b_ - a))); return x * x * (3 - 2 * x)
    def quadface(q, cache, ch, keys, pts):
        bm = q.mesh[ch]; vs = []
        for k, c in zip(keys, pts):
            v = cache.get((ch, k))
            if v is None: v = cache[(ch, k)] = bm.verts.new(c)
            vs.append(v)
        try: bm.faces.new(vs)
        except ValueError: pass
    NU, NV = 62, 108
    b.spots["falls"] = {}; b.spots["peaks"] = {}; b.spots["rim"] = {}
    for s, side, seed in ((-1, "L", 3.1), (1, "R", 11.7)):
        xi = lambda z, s=s, seed=seed: 3.65 + .75 * N(z, s, .34, seed) + .34 * N(z, s, 1.15, seed) + .14 * N(z, s, 3.0, seed) + 1.7 * max(0, abs(z) - 3.0) ** 2 / 24
        xo = lambda z, s=s, seed=seed: 11.4 - 2.7 * (abs(z) / 7.9) ** 4 - .45 * abs(N(z, s, .5, seed + 2)) - .28 * abs(N(z, s, 1.7, seed + 3))
        edge = lambda x, t, seed=seed: t * (7.55 - 1.1 * abs(N(x, t, .42, seed + 5)) - .5 * abs(N(x, t, 1.5, seed + 6)) - .25 * abs(N(x, t, 4, seed + 6)) - 1.9 * sm(8.4, 11.8, x) - 1.1 * sm(6.0, 3.8, x))
        def pos(i, j):
            u, v = i / NU, j / NV; z0 = -7.9 + 15.8 * v; x = xi(z0) + (xo(z0) - xi(z0)) * u
            zb, zt = edge(x, -1), edge(x, 1); return x, zb + (zt - zb) * v
        H = {}; XZ = {}
        rg = random.Random(int(seed * 7)); spine = []; segs = []
        for k in range(9): z = -5.6 + 1.4 * k + rg.uniform(-.3, .3); spine.append((5.9 + .9 * math.sin(k * .85 + seed) + rg.uniform(-.35, .35), z, (2.0 + rg.uniform(.1, 1.5) * (1 if k % 2 == 0 else .35)) * (.55 if k in (0, 8) else 1)))
        for a, c in zip(spine, spine[1:]): segs.append((a, c, 1.35))
        for k, a in enumerate(spine[1:-1]):
            for side_ in (1, -1):
                m = (a[0] + side_ * rg.uniform(.9, 1.5), a[1] + rg.uniform(-.9, .9), a[2] * rg.uniform(.42, .62)); e = (m[0] + side_ * rg.uniform(.7, 1.3), m[1] + rg.uniform(-.8, .8), .12)
                segs.append((a, m, .85)); segs.append((m, e, .65))
        segs += [((9.6, -2.6 * s - 1.4, .5), (9.2, -2.6 * s, 1.7), 1.0), ((9.2, -2.6 * s, 1.7), (9.7, -2.6 * s + 1.5, .4), .9)]
        def relief(x, z):
            x += .34 * N(x, z, 1.3, seed + 50) + .13 * N(x, z, 3.4, seed + 51); z += .34 * N(x, z, 1.3, seed + 52) + .13 * N(x, z, 3.4, seed + 53); best = 0.0
            for (ax, az, ah), (cx, cz, ch_), w in segs:
                dx, dz = cx - ax, cz - az; t_ = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz))); d = math.hypot(x - ax - dx * t_, z - az - dz * t_)
                if d < w: best = max(best, (ah + (ch_ - ah) * t_) * (1 - d / w) ** 1.2)
            return best
        for i in range(NU + 1):
            for j in range(NV + 1):
                x, z = pos(i, j); u, v = i / NU, j / NV; XZ[i, j] = (x, z)
                coast = min(u * 2.0 + .06, (1 - u) * 1.35, v * 2.1, (1 - v) * 2.1)  # how far inland
                land = coast + .26 * N(x * s, z, .5, seed + 7) + .14 * N(x * s, z, 1.3, seed + 8) + .06 * N(x * s, z, 3.3, seed + 9) - .17
                for zz, wid, deep in ((-4.3 * s, 1.0, .8), (2.6 * s, .75, .6)): land -= deep * max(0, 1 - ((z - zz - .9 * N(x, z, .6, seed)) / wid) ** 2) * sm(.62, .05, u)  # two bays that open into the rift
                if land <= 0: H[i, j] = 0.0; continue
                h = sm(0, .12, land) * (.10 + .24 * sm(.05, .6, land) + .1 * N(x, z, 1.4, seed) + sm(.02, .22, land) * relief(x, z) * (.82 + .36 * ridged(x * 1.4, z * 1.4, seed)))
                H[i, j] = max(.045, min(3.5, h))
        shal = b.node("shal" + side, (0, 0, 0), None, 0); c2 = {}
        near_land = {(i, j) for (i, j), h in H.items() if h <= 0 and any(H.get((i + a, j + c), 0) > 0 for a in range(-3, 4) for c in range(-3, 4) if a * a + c * c <= 10)}
        cache = {}; land_ = b.node("land" + side, (0, 0, 0), None, 0)
        P3 = lambda i, j: (s * XZ[i, j][0], SEA + curv(*XZ[i, j]) + H[i, j] + (0 if H[i, j] > 0 else .025 * N(XZ[i, j][0], XZ[i, j][1], 2.6, seed)), XZ[i, j][1])
        for i in range(NU):
            for j in range(NV):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                    hs = [H[k] for k in tri]; hm = sum(hs) / 3; x, z = XZ[tri[0]]
                    c = [Vector(P3(*k)) for k in tri]; nr = (c[1] - c[0]).cross(c[2] - c[0]).normalized(); steep = 1 - abs(nr.y)
                    line = 1.75 + .42 * N(x, z, 1.1, seed) + .2 * N(x, z, 3.6, seed)
                    ch = "Secondary" if max(hs) <= 0 else "Gold" if hm < .14 else ("Ivory" if hm > line - (.3 if steep < .2 else 0) and steep < .62 + .2 * N(x, z, 4, seed) or hm > line + .6 else "Rock" if hm > .8 + .4 * N(x, z, .9, seed) or steep > .3 else "Foam")
                    if ch == "Secondary" and all(k in near_land or H[k] > 0 for k in tri): quadface(shal, c2, ch, tri, c)
                    else: quadface(land_, cache, ch, tri, c)
        peaks = []
        for k in sorted(H, key=lambda k: -H[k]):
            x, z = XZ[k]
            if all((x - a) ** 2 + (z - c) ** 2 > 7 for a, _, c in peaks) and H[k] > 1.5: peaks.append((x, SEA + H[k], z))
            if len(peaks) == 4: break
        b.spots["peaks"][side] = [[s * x, y + curv(x, z), z] for x, y, z in peaks]
        # forests: small dark firs on the low ground; city lights along the coast
        keys = [k for k in H if .14 < H[k] < .8 and 0 < k[0] < NU and 0 < k[1] < NV]; rr.shuffle(keys)
        fir = b.node("fir" + side, (0, 0, 0), None, 0)
        for k in keys[:420]:
            x, z = XZ[k]
            if N(x, z, .8, seed + 20) < -.05: continue
            h = rr.uniform(.16, .34); o = Vector((s * (x + rr.uniform(-.06, .06)), SEA + curv(x, z) + H[k] - .04, z + rr.uniform(-.06, .06))); w = h * .34
            ring_ = [(o.x + w * math.cos(a), o.y, o.z + w * math.sin(a)) for a in (0, 2.1, 4.2)]; fir.loft("Hardware" if rr.random() < .25 else "Foam", FLAT, [ring_, [(o.x + .012 * math.cos(a), o.y + h, o.z + .012 * math.sin(a)) for a in (0, 2.1, 4.2)]])
        city = b.node("city" + side, (0, 0, 0), None, 0)
        near = [k for k in keys if H[k] < .3 and any(H.get((k[0] + a, k[1] + c), 1) <= 0 for a in (-4, 0, 4) for c in (-4, 0, 4))]
        centers = []
        for k in near:
            x, z = XZ[k]
            if all((x - a) ** 2 + (z - c) ** 2 > 6 for a, c in centers): centers.append((x, z))
            if len(centers) == 7: break
        for ci, (cx, cz) in enumerate(centers):
            close = sorted(keys, key=lambda k: (XZ[k][0] - cx) ** 2 + (XZ[k][1] - cz) ** 2)[:26]
            for n_, k in enumerate(close):
                x, z = XZ[k]; x += rr.uniform(-.07, .07); z += rr.uniform(-.07, .07); w = .075 if n_ < 5 else .042; y = SEA + curv(x, z) + H[k] - .03
                city.slab("Glow", frame((s * x, y, z), X, Z), box(-w, -w, w, w), .12 + (.18 if n_ < 3 else 0), .01)
                if n_ % 5 == 0: fir.slab("Detail", frame((s * x + .12, y - .05, z), X, Z), box(-.06, -.06, .06, .06), .3 + rr.random() * .2, .01)
        # ---- the cliffs: the edge of the land, cut down through its layers to the magma
        per = [(0, j) for j in range(NV)] + [(i, NV) for i in range(NU)] + [(NU, j) for j in range(NV, 0, -1)] + [(i, 0) for i in range(NU, 0, -1)]; M = len(per)
        pts = [Vector((XZ[k][0], 0, XZ[k][1])) for k in per]
        inward = []
        for n_ in range(M):
            t = pts[(n_ + 2) % M] - pts[n_ - 2]; v = Vector((-t.z, 0, t.x)).normalized(); c = Vector((7.4, 0, pts[n_].z * .6)) - pts[n_]; inward.append(v if v.dot(c) > 0 else -v)
        rough = [.16 * N(pts[n_].x, pts[n_].z, 2.4, seed + 30) + .09 * N(pts[n_].x, pts[n_].z, 6.0, seed + 31) for n_ in range(M)]
        def level(n_, k):
            x, z = pts[n_].x, pts[n_].z; top = P3(*per[n_])[1]
            if k == 0: return top
            v = (0, .72, .02, -.78, -1.52, -2.12, -2.55)[k] + .2 * N(x, z, .55, seed + k * 4) + .07 * N(x, z, 2.2, seed + k)
            v += curv(x, z) * (1, 1, .9, .7, .5, .25, 0)[k]
            return min(v, top - .12 * k)
        ringat = lambda k, off: [(s * (pts[n_] + inward[n_] * (off + rough[n_] * (.7 if k % 2 else -.4))).x, level(n_, k), max(-8.1, min(8.1, (pts[n_] + inward[n_] * (off + rough[n_] * (.7 if k % 2 else -.4))).z))) for n_ in range(M)]
        glow = b.node("magma" + side, (0, 0, 0), None, 0)
        def strip(q, ch, a, c):
            cc = {}
            for n_ in range(M):
                m = (n_ + 1) % M; quadface(q, cc, ch, [(0, n_), (0, m), (1, m), (1, n_)], [a[n_], a[m], c[m], c[n_]])
        off = [0, -.24, -.46, -.68, -.86, -.62, -.2]
        for k, ch in enumerate(("Rock", "Copper", "Red", "Hardware", "Glow", "Hardware")):
            q = glow if ch == "Glow" else land_; o0 = off[k]; o1 = off[k] - .05
            strip(q, ch, ringat(k, o0), ringat(k + 1, o1))
            if k < 5: strip(land_, ch, ringat(k + 1, o1), ringat(k + 1, off[k + 1]))  # the ledge
            if k in (1, 2, 3): pipe(land_, "Hardware" if k < 3 else "Red", ringat(k, off[k] + .03)[::3] + ringat(k, off[k] + .03)[:1], .055, 4, 1)
        # seams of magma that climb the cliff on the rift side, and blocks that are breaking off
        for t_ in range(9):
            j = int(NV * (t_ + rr.uniform(.15, .85)) / 9); n_ = j; path = []
            for k in (5, 4, 3, 2, 1):
                v = Vector(ringat(k, off[min(k, 6)] - .02)[(n_ + rr.randint(-3, 3)) % M]); v.x -= s * .06; path.append(v)
            pipe(glow, "Glow", path[:4 + (t_ % 2)], lambda t: .13 - .1 * t, 5, 1)
        for t_ in range(26):
            n_ = rr.randrange(NV); k = rr.choice((1, 2, 3, 3)); v = Vector(ringat(k, off[k] - .05)[n_]); v.y -= rr.uniform(.1, .5)
            rock(land_, FLAT, v, (lambda r_: (r_, r_, r_))(rr.uniform(.18, .42)), t_ + int(seed), ("", "Copper", "Red", "Hardware")[k], 1)
        # the underside: the glow of the mantle behind plates of dark crust
        bm = land_.mesh["Hardware"]
        for i in range(0, NU - 8, 15):
            for j in range(0, NV - 8, 18):
                a_, c_ = min(NU - 1, i + 14), min(NV - 1, j + 17)
                o = [XZ[i + 1, j + 1], XZ[(i + a_) // 2, j + 1 + rr.randint(0, 3)], XZ[a_, j + 1], XZ[a_ - rr.randint(0, 3), (j + c_) // 2], XZ[a_, c_], XZ[(i + a_) // 2, c_ - rr.randint(0, 3)], XZ[i + 1, c_], XZ[i + 1 + rr.randint(0, 3), (j + c_) // 2]]
                o = [(s * x, z) for x, z in o]; o = o if s > 0 else o[::-1]
                land_.slab("Hardware", frame((0, -2.5, 0), X, Z), o, .45, .16)
        cc = {}
        for i in range(0, NU, 2):
            for j in range(0, NV, 4):
                a, c = min(NU, i + 2), min(NV, j + 4); q = [(i, j), (a, j), (a, c), (i, c)]
                quadface(glow, cc, "Glow", q, [(s * XZ[k][0], -2.35, XZ[k][1]) for k in q])
        # where the sea reaches the rift edge it pours over
        falls = [j for j in range(3, NV - 2) if H[0, j] <= 0 and H[0, j - 2] <= 0 and H[0, j + 2] <= 0]
        pick = []
        for j in falls:
            if all(abs(j - o) >= 7 for o in pick): pick.append(j)
        b.spots["falls"][side] = [[s * XZ[0, j][0], SEA + curv(*XZ[0, j]), XZ[0, j][1]] for j in pick[:9]]
        b.spots["rim"][side] = [[s * pts[n_].x, SEA + curv(pts[n_].x, pts[n_].z) + .05, pts[n_].z] for n_ in range(0, M, 6)]
        # the carriage behind: what the hydraulics push on
        car = b.node("car" + side, (0, 0, 0), None, .05)
        car.slab("Primary", frame((0, -2.95, 0), X, Z), [(s * 5.0, -5.6), (s * 8.6, -5.6), (s * 9.6, -3.4), (s * 9.6, 3.4), (s * 8.6, 5.6), (s * 5.0, 5.6)][::s], .55, .15)
        for z in (-4.6, 4.6):
            car.slab("Hardware", frame((0, -3.5, 0), X, Z), box(min(s * 5.4, s * 8.4), z - .9, max(s * 5.4, s * 8.4), z + .9, .3), .55, .12)
            for x in (5.9, 7.9):
                for dz in (-.55, .55): car.bolt(frame((s * x, -3.5, z + dz), X, Z), 0, 0, 0, .2, "Detail")
        for z in (-2.2, 0, 2.2):
            spun(car, "Detail", (s * 5.0, -3.3, z), (s * 5.9, -3.3, z), [(0, .5), (.8, .5), (1, .36)], 12); spun(car, "Accent", (s * 5.2, -3.3, z), (s * 5.5, -3.3, z), ring(.45, .66, .3, .05), 16)
        stripes(car, frame((s * 9.0, -3.55, 0), (0, 0, 1), (1, 0, 0)) if False else frame((s * 7.3, -3.52, 0), Z, X), 5.6, 1.1, 9, "Accent", "Hardware")
    # ---- the frame on the mech: a spine, two rails that the continents ride on, and the rams that drive them apart
    p.slab("Hardware", frame((0, -3.2, 0), X, Z), [(-2.0, -8.2), (2.0, -8.2), (3.0, -6.8), (3.0, 6.8), (2.0, 8.2), (-2.0, 8.2), (-3.0, 6.8), (-3.0, -6.8)], .8, .2)
    for z in (-4.6, 4.6):
        for dz in (-.62, .62): spun(p, "Detail", (-10.4, -3.62, z + dz), (10.4, -3.62, z + dz), [(0, .22), (1, .22)], 10)
        for x in (-10.4, 0, 10.4): p.slab("Primary", frame((0, -3.2, 0), X, Z), box(x - .55, z - 1.1, x + .55, z + 1.1, .25), .8, .14); p.bolt(frame((x, -4.0, z), X, Z), 0, 0, 0, .3, "Detail")
    for z in (-2.2, 0, 2.2):
        spun(p, "Primary", (-3.4, -3.3, z), (3.4, -3.3, z), [(0, .5), (.03, .68), (.97, .68), (1, .5)], 16)
        for x in (-3.3, -1.4, 1.4, 3.3): spun(p, "Accent", (x - .16, -3.3, z), (x + .16, -3.3, z), ring(.55, .8, .32, .05), 16)
        for s in (1, -1): spun(p, "Detail", (s * 3.3, -3.3, z), (s * 5.6, -3.3, z), [(0, .36), (1, .36)], 12)
    for s in (1, -1): braid(p, [(s * 1.6, -3.3, 6.6), (s * 2.9, -3.8, 4.4), (s * 2.6, -3.9, 1.2), (s * 1.4, -3.65, .9)], .24, "Accent", "Hardware")
    label(p, frame((0, -3.95, -6.6), X, Z), 2.6, 1.2, "Detail", 4, 3)
    rf = b.node("rift", (0, 0, 0), None, 0)
    rf.slab("Glow", frame((0, -2.3, 0), X, Z), [(-3.4, -6.2), (3.4, -6.2), (4.2, -3.0), (4.2, 3.0), (3.4, 6.2), (-3.4, 6.2), (-4.2, 3.0), (-4.2, -3.0)], .1, .02)
    crack_rift(rf)
    for ch in LOOSE:
        flying(b, *ch)
    # ---- the wedge: forged black steel, a bowed hardened edge, pointed ends, bolted cheeks, clamping collars
    ZS = (-8.05, -4.2, 0, 4.2, 8.05)
    WW = lambda z: 1.0 - .86 * max(0, abs(z) - 4.2) / 4.25                 # width along the blade
    TIP = lambda z: 5.0 - 2.4 * max(0, abs(z) - 4.2) / 4.25                     # how far forward the edge reaches
    def ringw(z, g=0.0):
        k, t = WW(z), TIP(z); d = t - (-2.4)
        pr = [(0, t), (.2, t - .28), (.7, t - d * .22), (1.3, t - d * .5), (1.85, t - d * .76), (1.25, t - d * .84), (1.2, -2.2), (.6, -2.5)]
        r = [(x * k + g, y + (g * .5 if y > -1 else -g * .3), z) for x, y in pr]; return r + [(-x, y, zz) for x, y, zz in r[::-1][:-1]]
    p.loft("Primary", FLAT, [ringw(z) for z in ZS])
    def face_at(z, s, f, out=0.0):
        """A point on the cheek of the blade: f from 0 (edge) to 1 (shoulder)."""
        k, t = WW(z), TIP(z); d = t + 2.4; pts = [(.2, t - .28), (.7, t - d * .22), (1.3, t - d * .5), (1.85, t - d * .76)]
        q = f * 3; i = min(2, int(q)); q -= i; (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        return Vector((s * ((x0 + (x1 - x0) * q) * k + out), y0 + (y1 - y0) * q + out * .5, z))
    Zf = [-7.8 + .4333 * i for i in range(37)]
    heat = b.node("heat", (0, 0, 0), None, 0)
    for s in (1, -1):
        # the ground edge in bright steel and the line of heat behind it
        p.loft("Detail", FLAT, [[tuple(Vector((0, TIP(z) + .06, z))), tuple(face_at(z, s, 0, .1)), tuple(face_at(z, s, .13, .08)), tuple(face_at(z, s, .13, -.06)), (0, TIP(z) - .35, z)] for z in Zf])
        pipe(heat, "Glow", [face_at(z, s, .19, .07) for z in Zf[1:-1]], lambda t: .03 + .08 * math.sin(math.pi * t), 6, 1)
        pipe(p, "Accent", [face_at(z, s, .29, .06) for z in Zf[1:-1]], .065, 5, 1); pipe(p, "Detail", [face_at(z, s, .97, .05) for z in Zf], .11, 6, 1)
        # armor cheeks with a slot of heat in each
        for zc in (-4.5, -1.5, 1.5, 4.5):
            for q, ch, lift, m in ((0, "Hardware", .06, 0), (1, "Primary", .2, .22)):
                zz = [zc - 1.15 + m, zc, zc + 1.15 - m]
                p.loft(ch, FLAT, [[tuple(face_at(z, s, .38 + m * .3, -.05)), tuple(face_at(z, s, .38 + m * .3, lift)), tuple(face_at(z, s, .66, lift + .02)), tuple(face_at(z, s, .9 - m * .3, lift)), tuple(face_at(z, s, .9 - m * .3, -.05))] for z in zz])
            for dz in (-.62, .62):
                for f in (.5, .8):
                    o = face_at(zc + dz, s, f, .2); spun(p, "Detail", o, o + Vector((s * .2, .12, 0)), [(0, .17), (.7, .17), (1, .1)], 6)
            pipe(heat, "Glow", [face_at(zc + dz, s, .65, .25) for dz in (-.36, 0, .36)], .085, 5, 1)
    # clamping collars, each with a stud on the edge
    for z in (-6.1, -3.0, 0.0, 3.0, 6.1):
        p.loft("Hardware", FLAT, [ringw(z - .33, .04), ringw(z - .22, .2), ringw(z + .22, .2), ringw(z + .33, .04)])
        for dz in (-.23, .23):
            for s in (1, -1): pipe(p, "Detail", [face_at(z + dz, s, f, .21) for f in (0, .33, .66, 1)], .05, 5, 1)
        for s in (1, -1):
            for f in (.45, .85): o = face_at(z, s, f, .18); spun(p, "Accent", o, o + Vector((s * .24, .15, 0)), [(0, .2), (.7, .2), (1, .12)], 6)
        spun(p, "Detail", (0, TIP(z) - .3, z), (0, min(4.95, TIP(z) + .1), z), [(0, .2), (1, .1)], 8)
    for t in (1, -1): # the pointed ends, capped
        c = Vector((0, .2, t * 7.87)); spun(p, "Hardware", c, c + Vector((0, 0, t * .2)), [(0, .34), (1, .16)], 16); p.bolt(frame(c + Vector((0, 0, t * .2)), (1, 0, 0), (0, t, 0)), 0, 0, 0, .16, "Detail")
    # ---- crust that has broken off and floats along the edges
    for i, (x, y, z, r) in enumerate(((-11.4, -.4, 6.4, .7), (-11.8, -.8, -2.0, .55), (-10.6, -1.0, -6.6, .75), (-6.0, .2, 7.3, .4), (6.6, -.4, -7.5, .5), (11.0, -.6, -6.0, .72), (11.8, -.8, 1.6, .6), (10.8, -.2, 6.6, .66), (3.0, 1.6, -7.3, .32), (-3.1, 1.4, 7.3, .3), (3.4, 3.4, 5.4, .28), (-3.2, 3.8, -3.6, .3))):
        q = b.node(f"rock{i}", (x, y, z), None, 0); rs = random.Random(i + 4)
        for ch, yy, rad, th in (("Foam" if i % 3 else "Ivory", .34, 1.0, .18), ("Copper", .12, .86, .24), ("Red", -.14, .66, .26), ("Hardware", -.42, .44, .3)):
            o = [(rad * r * math.cos(a) * rs.uniform(.45, 1.3), rad * r * math.sin(a) * rs.uniform(.45, 1.3)) for a in [TAU * k / 11 + rs.uniform(-.2, .2) for k in range(11)]]
            q.loft(ch, FLAT, [[(x * k_, (yy + dy) * r * 1.5 + rs.uniform(-.1, .1) * r, z * k_) for x, z in o] for dy, k_ in ((-th / 2, .8), (0, 1.0), (th / 2 + .03, .86))])
        rock(q, FLAT, Vector((0, -.8 * r, 0)), (r * .34,) * 3, i, "Glow", 1)
    moon = b.node("moon", (0, 0, 0), None, 0)
    for v in bmesh.ops.create_icosphere(moon.mesh["Rock"], subdivisions=4, radius=1)["verts"]:
        d = v.co.normalized(); k = .78 + .05 * noise.noise(d * 2.2) + .02 * noise.noise(d * 6)
        for c in ((.5, .8, .2), (-.7, .2, .6), (.1, -.6, -.8), (.9, -.2, -.3), (-.3, .9, -.4)):
            a = (d - Vector(c).normalized()).length
            if a < .45: k -= .09 * (1 - (a / .45) ** 2) - (.035 if a > .34 else 0)
        v.co = d * k + Vector((-10.6, 1.6, 6.0))
    b.shine = dict(Primary=(.8, .36), Secondary=(.35, .16), Accent=(.45, .4), Hardware=(.65, .48), Detail=(.93, .24), Gold=(.05, .85), Foam=(.0, .9), Rock=(.08, .82), Ivory=(.05, .55), Copper=(.15, .75), Red=(.15, .7))


    return b
