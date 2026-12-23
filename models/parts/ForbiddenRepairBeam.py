"""Forbidden repair beam, "Lazarus". A phoenix sleeps in a lit egg that has broken open. The pieces of the shell float around it, and its train is open behind it. The mech is at -x"""

from kit.remake import linear
from kit.specials import *  # noqa: F403
from mathutils.kdtree import KDTree

GRADE = "Forbidden"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = dict(Primary="#63183a", Secondary="#a2486e", Accent="#c08a3a", Hardware="#131217", Detail="#120a0e", Ivory="#f4ead8")
# The broken shell breathes along the gun, and the train sways while the lights of its eyes stay. The sleeper is on the dark iron, so
# that it shows from far away.
MESHES = {
    "Primary.HaloA": [("keepshell*", None)],
    "Secondary.HaloB": [("keeptrain*", None)],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#e08cae"


def _egg(at):
    ramp = [(0.2, 0.0, 0.06), (0.62, 0.02, 0.26), (1.0, 0.2, 0.46), (1.0, 0.56, 0.64), (1.0, 0.86, 0.84)]
    x, y, z = at
    if y > 7.4:  # the crystal heart at the tip
        side = round(math.atan2(z, x) / (TAU / 6)) % 2
        return ramp, (0.7 if side else 0.36) + 0.2 * (y - 8.6)
    u = y - 3.0
    # Deep red next to the dark shell, rose toward the edge of the front, pale in its middle.
    front = min(1.0, max(0.0, (u + 0.6) / 1.5))
    core = max(0.0, 1 - ((u - 1.3) / 1.7) ** 2) ** 2
    vein = max(0.0, 1 - abs(noise.noise(Vector((x * 1.2, y * 1.0, z * 1.2)))) * 9)
    return ramp, max(0.03, min(1.0, 0.36 * front + 0.5 * core - 0.16 * vein))


# Every point of the train has its own color: gold ribs and rims, ivory and black eyes, and barbs that fade from purple to pink.
_train: list = []
_near: list = []


def _feathers(at, _normal):
    if not _near:
        tree = KDTree(len(_train))
        for i, (co, _) in enumerate(_train):
            tree.insert(co, i)
        tree.balance()
        _near.append(tree)
    paint = linear(PAINTS["Ivory"])
    return tuple(min(1, a / b) for a, b in zip(_train[_near[0].find(at)[1]][1], paint))


SHADES = {"Glow": lit(GLOW, _egg), "Secondary.HaloB": _feathers}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9800


def build():

    b = Remake("ForbiddenRepairBeam", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    _train.clear()
    _near.clear()
    p.bevel = 0
    V_ = Vector
    rr = random.Random(5)
    YC = 3.0
    RX = 2.5
    RY = 3.6

    def yy(y):
        return V_((0, y, 0))

    def rad(a):
        return V_((math.cos(a), 0, math.sin(a)))

    def node(n, at=(0, 0, 0), **k):
        q = b.node(n, V_(at), None, **{"soft": 0, **k})
        q.bevel = 0
        return q

    def er(u):
        c = max(-1.0, min(1.0, u / RY))
        return RX * math.sqrt(1 - c * c) * (1 - 0.08 * c)

    # ---- the spine behind the egg: bearing, breech, gold collars
    spun(p, "Hardware", (-4, -2.2, 0), (-0.8, -2.2, 0), [(0, 2.0), (0.16, 2.0), (0.22, 1.55), (0.6, 1.2), (1, 1.0)], 24)
    spun(p, "Accent", (-3.6, -2.2, 0), (-3.1, -2.2, 0), ring(1.45, 1.85, 0.5, 0.1), 24)
    spun(p, "Hardware", yy(-8.6), yy(-0.2), [(0, 0.15), (0.08, 0.55), (0.45, 0.75), (0.55, 1.15), (0.75, 1.0), (0.9, 1.6), (1, 1.2)], 20)
    for y, r in ((-6.0, 0.95), (-3.6, 1.35), (-1.2, 1.55)):
        spun(p, "Accent", yy(y), yy(y + 0.4), ring(0.6, r, 0.4, 0.1), 24)
    # ---- the tip: a dark steel collar, a crown of curved claws and the crystal heart they hold
    spun(p, "Hardware", yy(6.1), yy(7.5), [(0, 1.0), (0.12, 1.4), (0.4, 1.4), (0.5, 1.05), (0.75, 1.15), (1, 0.7)], 24)
    spun(p, "Accent", yy(6.35), yy(6.6), ring(1.2, 1.52, 0.4, 0.07), 24)
    spun(p, "Accent", yy(7.3), yy(7.7), [(0, 0.8), (0.4, 0.85), (1, 0.35)], 16)
    for i in range(4):
        e = rad(math.pi / 4 + i * math.pi / 2)
        p.horn(
            "Accent",
            [yy(6.9) + e * 1.0, yy(7.7) + e * 1.45, yy(8.6) + e * 1.5, yy(9.4) + e * 1.12, yy(9.95) + e * 0.45],
            [0.27, 0.23, 0.18, 0.12, 0.02],
            7,
        )
    spun(p, "Glow", yy(7.6), yy(9.85), [(0, 0.15), (0.45, 0.82), (0.66, 0.78), (1, 0.03)], 6)
    # ---- the egg
    eg = node("keepegg", soft=0)
    eg.turned(
        "Glow",
        yy(YC - RY),
        yy(YC + RY),
        [((1 - math.cos(math.pi * k / 18)) / 2, max(0.02, er(-RY * math.cos(math.pi * k / 18)))) for k in range(19)],
        24,
    )

    # ---- the dark shell over the back half, broken off like an eggshell, with gold veins
    def edge_u(a):
        # Further back on the three faces where the bird lies, further forward between them.
        between = math.sin(2 * a) ** 2 if math.cos(a) > -0.3 else 1.0
        return -1.55 + 1.45 * between

    def cap_at(a, u, d):
        return yy(YC + u) + rad(a) * (er(u) + d)

    cap = node("keepcap")
    m = 28
    ends = [edge_u(-TAU * j / m) + (0.38 if j % 2 else -0.3) + rr.uniform(-0.18, 0.18) for j in range(m)]
    rows = []
    for f, d in ((0.0, 0.12), (0.16, 0.12), (0.4, 0.12), (0.72, 0.12), (1.0, 0.13), (1.0, -0.02)):
        rows.append([tuple(cap_at(-TAU * j / m, -RY * 0.985 + (ends[j] + RY * 0.985) * f, d)) for j in range(m)])
    cap.loft("Primary", Matrix.Identity(4), rows, caps=False)
    for k in range(7):
        a = TAU * k / 7 + rr.uniform(-0.2, 0.2)
        line = []
        for j in range(6):
            u = -3.1 + (edge_u(a) - 0.25 + 3.1) * j / 5
            line.append(cap_at(a + (0.22 if j % 2 else -0.12) + rr.uniform(-0.08, 0.08), u, 0.15))
        pipe(cap, "Accent", line, 0.045, 4, 1)
        fork = [line[2], cap_at(a + 0.5, -3.1 + (edge_u(a) + 2.85) * 0.55, 0.15), cap_at(a + 0.55, edge_u(a) - 0.35, 0.15)]
        pipe(cap, "Accent", fork, 0.035, 4, 1)

    # ---- the sleeper: a dark relief on the outer side, on top and below
    ch = node("keepchick", soft=0)

    def catmull(P, n=3):
        out = []
        for i in range(len(P) - 1):
            a, c = P[i], P[i + 1]
            z = P[max(0, i - 1)]
            d = P[min(len(P) - 1, i + 2)]
            for j in range(n):
                f = j / n
                out.append(
                    tuple(
                        0.5
                        * (
                            2 * a[k]
                            + (c[k] - z[k]) * f
                            + (2 * z[k] - 5 * a[k] + 4 * c[k] - d[k]) * f * f
                            + (3 * a[k] - z[k] - 3 * c[k] + d[k]) * f**3
                        )
                        for k in range(3)
                    )
                )
        out.append(P[-1])
        return out

    def relief(face, pts, lift=0.09):
        P = catmull(pts, 2)
        Q = []
        N = []
        for u, v, w in P:
            r = er(u)
            a = face + v / max(r, 0.8)
            n = rad(a)
            # Its tail lies on top of the dark shell.
            Q.append(yy(YC + u) + n * (r + lift + 0.14 * min(1.0, max(0.0, (edge_u(a) + 0.4 - u) * 2))))
            N.append(n)
        W = [N[i].cross(Q[min(i + 1, len(Q) - 1)] - Q[max(0, i - 1)]).normalized() for i in range(len(Q))]
        # A ridge with three sides: the fourth would lie on the egg, and the plain model keeps the whole bird.
        rings = [[tuple(c - w * h), tuple(c + n * 0.11), tuple(c + w * h)] for c, n, w, h in zip(Q, N, W, (max(0.04, q[2]) / 2 for q in P))]
        ch.loft("Detail", Matrix.Identity(4), rings)

    for face in (0, math.pi / 2, -math.pi / 2):
        relief(face, [(-1.0, -0.35, 0.35), (-0.3, -0.55, 1.2), (0.65, -0.4, 1.25), (1.2, 0.15, 0.65)])
        relief(face, [(1.1, 0.05, 0.6), (1.65, 0.75, 0.4), (1.4, 1.45, 0.36), (0.75, 1.55, 0.45)], 0.11)
        relief(face, [(0.85, 1.55, 0.35), (0.45, 1.5, 0.78), (0.12, 1.22, 0.34)], 0.14)
        relief(face, [(0.22, 1.26, 0.36), (-0.12, 1.05, 0.22), (-0.14, 0.78, 0.12), (0.08, 0.72, 0.02)], 0.15)
        relief(face, [(0.8, 1.65, 0.18), (1.25, 1.75, 0.13), (1.75, 1.35, 0.02)], 0.13)
        relief(face, [(0.75, 1.8, 0.2), (1.4, 2.1, 0.14), (2.15, 1.8, 0.02)])
        relief(face, [(0.5, 1.85, 0.16), (0.75, 2.3, 0.11), (1.45, 2.45, 0.02)])
        for mid, tip in (((-0.4, 0.65), (-1.45, 1.55)), ((-0.7, 0.25), (-2.1, 0.85)), ((-0.8, -0.15), (-2.35, 0.1))):
            relief(
                face,
                [(0.75, -0.1, 0.3), (mid[0] + 0.3, mid[1] - 0.1, 0.5), (mid[0] - 0.35, mid[1] + 0.05, 0.42), (tip[0], tip[1], 0.02)],
                0.17,
            )
        relief(face, [(-0.8, -0.45, 0.4), (-1.7, -0.75, 0.34), (-2.6, -0.4, 0.24), (-2.45, 0.4, 0.02)])
        relief(face, [(-0.7, -0.65, 0.36), (-1.3, -1.35, 0.3), (-2.1, -1.35, 0.02)])
        relief(face, [(-0.4, -0.9, 0.26), (0.5, -1.75, 0.3), (1.5, -1.6, 0.22), (2.15, -0.85, 0.03)])
        a = face + 1.48 / er(0.5)
        ch.ball("Glow", tuple(yy(YC + 0.5) + rad(a) * (er(0.5) + 0.2)), 0.14, 6)

    # ---- the broken shell: big curved pieces of a larger egg, jagged, edged and crackled with gold, open in front
    def on_shell(u, phi, d):
        u = max(-3.5, min(3.5, u))
        return yy(YC + u) + rad(phi) * (er(u) + d)

    d45 = math.pi / 4
    pieces = (
        (1.2, 1.12, 1.45, 0.9, 0.45),
        (0.7, 3 * d45, 1.35, 1.05, 0.55),
        (1.3, -1.05, 1.4, 0.95, 0.5),
        (0.6, -3 * d45, 1.3, 1.05, 0.6),
        (-1.5, 1.15, 1.25, 0.9, 0.55),
        (-1.3, -1.1, 1.25, 0.95, 0.7),
        (-1.5, 3 * d45, 1.15, 1.0, 0.5),
        (-1.4, -3 * d45, 1.15, 1.0, 0.5),
    )
    for k, (u0, a0, du, arc, off) in enumerate(pieces):
        m = 10
        jag = [rr.uniform(0.92, 1.12) * (1.0 if j % 2 else rr.uniform(0.74, 0.92)) for j in range(m)]

        def pt(j, f, d):
            t = math.tau * j / m
            u = u0 + du * math.cos(t) * jag[j] * f
            return on_shell(u, a0 + arc * math.sin(t) * jag[j] * f / max(1.2, er(u0)), off + d)

        q = node(f"keepshell{k}", yy(YC))
        q.loft(
            "Primary",
            Matrix.Identity(4),
            [[tuple(pt(j, f, d) - yy(YC)) for j in range(m)] for f, d in ((0.06, -0.08), (1, -0.08), (1, 0.1), (0.06, 0.1))],
        )
        edge = [pt(j % m, 1.0, 0.1) - yy(YC) for j in range(m + 1)]
        pipe(q, "Accent", edge, 0.07, 4, 1)
        for start, way in ((1, 7),) if u0 > 0 else ():
            line = [pt(start, 0.95, 0.13), pt(start + 2, 0.4, 0.13), pt(start, 0.1, 0.13), pt(way, 0.45, 0.13), pt(way - 1, 0.95, 0.13)]
            pipe(q, "Accent", [c - yy(YC) for c in line], 0.045, 4, 1)

    # ---- the train: an open fan of leaf feathers, each with a gold rib and an eye at its end
    spun(p, "Hardware", yy(-1.6), yy(-0.5), [(0, 0.9), (0.25, 1.6), (0.75, 1.6), (1, 1.1)], 20)
    spun(p, "Accent", yy(-1.25), yy(-0.9), ring(1.35, 1.75, 0.4, 0.08), 24)
    deg = math.radians
    gold, ivory, black = linear(PAINTS["Accent"]), linear(PAINTS["Ivory"]), linear(PAINTS["Detail"])
    root, middle, pink = linear("#2a0c3a"), linear("#741c62"), linear("#ff5aa6")

    def mark(q, channel, color, make):
        start = len(q.mesh[channel].verts)
        make()
        q.mesh[channel].verts.ensure_lookup_table()
        _train.extend((v.co.copy(), color) for v in q.mesh[channel].verts[start:])

    def fade(t):
        t = min(1.0, max(0.0, t))
        lo, hi, f = (root, middle, t * 2) if t < 0.5 else (middle, pink, t * 2 - 1)
        return [c + (d - c) * f for c, d in zip(lo, hi)]

    def barb(q, a, tip, across, lift, shade):
        bm = q.mesh["Secondary"]
        mid = a.lerp(tip, 0.45)
        pts = [a, mid + across, mid - across + lift, tip]
        if (pts[1] - a).cross(pts[2] - a).dot(tip - a) > 0:
            pts[1], pts[2] = pts[2], pts[1]
        vs = [bm.verts.new(c) for c in pts]
        for f in ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)):
            bm.faces.new([vs[i] for i in f])
        far = max(0.0, (-a.y - 1.6) / 7.2) ** 1.3
        # The end of each barb is further along the fade than its root.
        for c, more in zip(pts, (-0.12, 0.08, 0.08, 0.34)):
            _train.append((c.copy(), [x * shade for x in fade(far + more)]))

    def feather(i, a, v, wide, pairs, rib, shade=1.0):
        e = rad(deg(a))
        out_r = V_((v.x, 0, v.z)).length
        # Close to the spine first, then it opens like a flower.
        pts = [yy(-1.0) + e * 1.2, yy(-1.0 + (v.y + 1.0) * 0.36) + e * (1.2 + (out_r - 1.2) * 0.2)]
        pts += [yy(-1.0 + (v.y + 1.0) * 0.7) + e * (1.2 + (out_r - 1.2) * 0.55), v]
        P = [V_(c) for c in catmull([tuple(c) for c in pts], 6)]
        n = len(P) - 1

        def at(u):
            x = min(u * n, n - 1e-4)
            j = int(x)
            return P[j].lerp(P[j + 1], x - j), (P[j + 1] - P[j]).normalized()

        q = node(f"keeptrain{i}")
        spine = [c + e * 0.05 for c in P[:-1:4]] + [v]
        mark(q, "Accent", gold, lambda: pipe(q, "Accent", spine, lambda u: rib * (1 - 0.6 * u), 4, 1))
        for k in range(pairs):
            u = 0.1 + 0.88 * k / (pairs - 1)
            c, d = at(u)
            side = (d.cross(e).normalized() * 0.96 + e * 0.2).normalized()
            out = side.cross(d).normalized()
            long = wide * math.sin(math.pi * (u * 0.8 + 0.1)) ** 0.7
            for s in (1, -1):
                lean = side * s * 0.72 + d * 0.72
                tip = c + lean * long
                across = lean.cross(out).normalized() * min(0.28, 0.11 + 0.13 * long)
                barb(q, c, tip, across, out * 0.07, shade)
        return q, e

    def eye_of(q, e, v, size):
        # It lies flat on its feather, a little before the end, and looks away from the gun.
        face = (e + yy(0.32)).normalized()
        v = v + yy(size * 1.15) - e * 0.02

        def disc(channel, color, r, h, sides):
            mark(q, channel, color, lambda: q.turned(channel, v - face * h, v + face * h, [(0, r), (1, r)], sides))

        rim = [(0, size), (1, size)]
        mark(q, "Accent", gold, lambda: q.turned("Accent", v - face * 0.07, v + face * 0.07, rim, 12))
        disc("Ivory", ivory, size * 0.76, 0.11, 12)
        disc("Detail", black, size * 0.4, 0.15, 12)

    # angle, where the eye stands, its radius, how long the barbs are
    fan = [
        (a, (3.45 * x, y, 3.45 * z), 0.78, 1.6)
        for a, x, y, z in (
            (0, 1, -7.6, 0),
            (45, 0.72, -9.2, 0.72),
            (90, 0, -7.8, 1),
            (135, -0.72, -9.0, 0.72),
            (225, -0.72, -9.0, -0.72),
            (270, 0, -7.8, -1),
            (315, 0.72, -9.2, -0.72),
        )
    ]
    for a, y in ((20, -9.1), (70, -9.15), (115, -9.1), (290, -9.15), (340, -9.1)):
        e = rad(deg(a))
        fan.append((a, (e.x * 2.5, y, e.z * 2.5), 0.6, 1.3))
    for i, (a, eye, size, wide) in enumerate(fan):
        q, e = feather(i, a, V_(eye), wide, 9, 0.15)
        eye_of(q, e, V_(eye), size)
    # The inner row fills the gaps, without eyes.
    for i, a in enumerate((10, 33, 57, 80, 102, 258, 281, 304, 327, 350)):
        e = rad(deg(a))
        feather(len(fan) + i, a, yy(-7.6 if i % 2 else -6.6) + e * 1.7, 1.3, 7, 0.09, 0.5)
    b.shine = dict(Primary=(0.6, 0.32), Secondary=(0.6, 0.34), Accent=(0.92, 0.26), Detail=(0.1, 0.7), Hardware=(0.8, 0.36))
    return b
