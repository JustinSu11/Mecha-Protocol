"""SalvageFist

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_salvage import MAT, SEG, V, adapter, donor, flange, number, ratchet, strap

GRADE = "Salvage"
PAINTS = {"Primary": "#cf6a22", "Secondary": "#d6d2c4", "Accent": "#2f7f78", "Hardware": "#17181a", "Ivory": "#868c90", "Detail": "#d9dde0", "Gold": "#3b3d44"}
MESHES = {
    "Primary.Upper": [("upper", ("Hardware", "Ivory", "Secondary", "Accent", "Primary", "Gold"))],
    "Hardware.Upper": [("upper", ("Detail",))],
    "Primary.Fore": [("fore", ("Ivory", "Primary", "Accent")), ("keepF", ("Ivory", "Primary", "Accent"))],
    "Accent.Fore": [("fore", ("Hardware", "Gold", "Secondary")), ("keepF", ("Hardware", "Gold", "Secondary"))],
    "Hardware.Fore": [("fore", ("Detail",)), ("keepF", ("Detail",))],
    "Primary.Hand": [("hand", ("Detail", "Primary", "Secondary"))],
    "Hardware.Hand": [("hand", ("Hardware", "Ivory", "Accent"))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (12.334, 13.942, 38.551)


def tuck(b, over):
    """Presses what stands past the block into its outer part. What hides in the mech behind the mount is cut flat."""
    for _name, part, at, turn in b.nodes:
        place = Matrix.Translation(at)
        if turn:
            place = place @ Euler(turn).to_matrix().to_4x4()
        back = place.inverted()
        for made in part.mesh.values():
            for v in made.verts:
                p = place @ v.co
                for i in range(3):
                    half = b.size[i] / 2
                    start = half * 0.62
                    if i == 0 and p.x < 0:
                        p.x = max(p.x, -half)
                    elif over[i] > half and abs(p[i]) > start:
                        p[i] = math.copysign(start + (abs(p[i]) - start) * (half - start) / (over[i] - start), p[i])
                v.co = back @ p


def build():
    F = FLAT
    b = Remake("SalvageFist", (24, 30, 76), PAINTS, MESHES)
    UP = b.node("upper", soft=0)
    FO = b.node("fore", soft=0)
    HA = b.node("hand", soft=0)
    S, E, T = V(0, -3, 28), V(0, -8.44, 7.72), V(0, 0.35, -17.81)

    def face_(o, t, u, e):
        return frame(o, t, u) if Vector(t).cross(Vector(u)).dot(Vector(e)) > 0 else frame(o, -Vector(t), u)

    def solid_digits(q, f, text, h, ch):
        """A number from plain unbroken bars, for a keep node: it stays whole in the plain model."""
        w = h * 0.6
        t = h * 0.16
        x = -(len(text) * (w + t * 1.6) - t * 1.6) / 2
        P = dict(
            a=(0, h / 2 - t, w, h / 2),
            g=(0, -t / 2, w, t / 2),
            d=(0, -h / 2, w, -h / 2 + t),
            b=(w - t, 0, w, h / 2),
            c=(w - t, -h / 2, w, 0),
            e=(0, -h / 2, t, 0),
            f=(0, 0, t, h / 2),
        )
        for c in text:
            s = SEG[c]
            bars = [P[k] for k in "agd" if k in s]
            for up, low, x0 in (("b", "c", w - t), ("f", "e", 0)):
                if up in s and low in s:
                    bars.append((x0, -h / 2, x0 + t, h / 2))
                else:
                    bars += [P[k] for k in (up, low) if k in s]
            for i, (x0, y0, x1, y1) in enumerate(bars):
                q.slab(ch, f @ Matrix.Translation((0, 0, -0.08)), box(x + x0, y0, x + x1, y1), 0.36 if i < 3 else 0.33, 0.04)
            x += w + t * 1.6

    def nut(q, at, out, r=0.3, ch="Detail"):
        o = Vector(at)
        n = Vector(out).normalized()
        spun(q, ch, o - n * 0.1, o + n * r * 1.1, [(0, r * 1.2), (0.4, r * 1.2), (1, r * 0.65)], 6)

    def prism(q, ch, secs):
        """A solid lofted through cross-sections (lists of 3D points of equal length)."""
        q.loft(ch, F, [[tuple(v) for v in s] for s in secs], True)

    def oct_(c, u, v, a, b_, k=0.3):
        """An eight-cornered cross-section: half sizes a along u, b_ along v."""
        c, u, v = Vector(c), Vector(u), Vector(v)
        m = min(a, b_) * k * 2
        return [c + u * x + v * y for x, y in ((a - m, -b_), (a, -b_ + m), (a, b_ - m), (a - m, b_), (-a + m, b_), (-a, b_ - m), (-a, -b_ + m), (-a + m, -b_))]

    def hingex(q, c, x0, x1, r, ch="Hardware", sides=28):
        c = Vector(c)
        spun(q, ch, V(x0, c.y, c.z), V(x1, c.y, c.z), [(0, r * 0.85), (0.06, r), (0.94, r), (1, r * 0.85)], sides)

    def capx(q, c, x, s, r, n=8, ch="Ivory"):
        """A bolted end cap on a drum, facing s along x."""
        c = V(x, c[1], c[2])
        d = V(s, 0, 0)
        spun(q, ch, c, c + d * 0.6, [(0, r), (0.6, r), (1, r - 0.4)], 36)
        spun(q, "Hardware", c + d * 0.55, c + d * 0.9, [(0, r * 0.42), (1, r * 0.36)], 20)
        nut(q, c + d * 0.9, d, r * 0.2)
        for i in range(n):
            a = TAU * i / n
            nut(q, c + V(0, math.cos(a), math.sin(a)) * r * 0.7 + d * 0.55, d, 0.3)

    # =============== UPPER: shoulder drum, pauldron, slim upper arm, two pistons, elbow drum
    q = UP
    hingex(q, S, -10.6, 5.6, 4.7)
    for x in (-8.6, -6.9, -5.2):
        hingex(q, S, x, x + 1.0, 5.3, "Hardware", 32)
    capx(q, S, -10.6, -1, 5.6, 10)
    flange(q, (-9.6, S.y, S.z), X, 3.0, 5.9, 0.8, 6)
    flange(q, (5.0, S.y, S.z), X, 3.0, 6.0, 1.0, 7)
    capx(q, S, 5.4, 1, 5.0)

    def AR(a, r, x):
        return V(x, S.y + math.cos(a) * r, S.z + math.sin(a) * r)

    def arch(q, ch, a0, a1, x0, x1, r0, r1, n=10, c=0.3):
        secs = []
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            secs.append(
                [AR(a, r, x) for x, r in ((x0 + c, r0), (x1 - c, r0), (x1, r0 + c), (x1, r1 - c), (x1 - c, r1), (x0 + c, r1), (x0, r1 - c), (x0, r0 + c))]
            )
        prism(q, ch, secs)

    def archbolt(q, a, x, r, s=0.3):
        a = math.radians(a)
        nut(q, AR(a, r, x), V(0, math.cos(a), math.sin(a)), s)

    # three donor shells with gaps
    for a0, a1, ch, r in ((-24, 50, "Primary", 9.1), (53.5, 122, "Secondary", 9.5), (125.5, 204, "Accent", 9.0)):
        arch(q, ch, a0, a1, -6.8, 9.2, r - 1.2, r)
        arch(q, ch, a0 + 5, a1 - 5, -4.8, 7.4, r - 0.1, r + 0.38, 8, 0.2)  # pressed panel
        for a in (a0 + 2.6, a1 - 2.6):
            for x in (-5.6, 1.2, 8.0):
                archbolt(q, a, x, r - 0.05)
        arch(q, "Ivory", a0 + 1, a1 - 1, 9.2, 9.8, r - 1.9, r + 0.25, 10, 0.14)  # outer rim strip
        for i in range(4):
            a = math.radians(a0 + (a1 - a0) * (i + 0.5) / 4)
            nut(q, AR(a, r - 0.8, 9.8), X, 0.28)
        arch(q, "Hardware", a0 + 3, a1 - 3, -7.4, -6.8, r - 1.5, r + 0.1, 8, 0.12)
    for a in (51.8, 123.8):  # adapter straps bridging the seams
        arch(q, "Ivory", a - 4.5, a + 4.5, -5.6, 8.0, 9.45, 9.82, 3, 0.14)
        for x in (-4.8, 1.0, 7.1):
            for d in (-2.6, 2.6):
                archbolt(q, a + d, x, 9.82, 0.27)

    # vents and an adapter on the orange front shell
    def onarch(a, x, r):
        a = math.radians(a)
        o = V(0, math.cos(a), math.sin(a))
        return face_(AR(math.degrees(a), r, x), X, V(0, -math.sin(a), math.cos(a)), o)

    g = onarch(17, -1.4, 9.42)
    adapter(q, g, 5.4, 4.4, 0.4, 0.6, 0.28, (3, 2))
    for i in range(3):
        q.slab("Hardware", g @ Matrix.Translation((0, -1.1 + i * 1.1, 0.34)), box(-1.6, -0.3, 1.6, 0.3, 0.25), 0.25, 0.06)
    number(q, onarch(14, 4.6, 9.5), "24", 2.3, "Secondary", 7, 0.03)
    # number on the white shell (front top)
    number(
        q,
        face_(
            AR(math.radians(72), 9.92, 1.4),
            X,
            V(0, -math.sin(math.radians(72)), math.cos(math.radians(72))),
            V(0, math.cos(math.radians(72)), math.sin(math.radians(72))),
        ),
        "47",
        2.6,
        "Hardware",
        12,
        0.04,
    )
    # outer side disc plate: an orange hatch, a second smaller adapter, on spacer struts
    f = frame((8.2, S.y, S.z), Y, Z)
    donor(
        q,
        "Primary",
        f,
        [(-6.6, -1.6), (-4.0, -4.6), (4.0, -4.6), (6.6, -1.6), (6.6, 2.6), (3.6, 6.2), (-3.6, 6.2), (-6.6, 2.6)],
        1.3,
        holes=((-5.4, 1.6), (5.4, 1.6), (0, 5.0)),
    )
    flange(q, (10.0, S.y, S.z - 0.6), X, 1.4, 3.6, 0.8, 10)
    capx(q, S + V(0, 0, -0.6), 10.1, 1, 2.2, 6, "Accent")
    adapter(q, frame((9.45, S.y, S.z + 4.3), Y, Z), 5.4, 1.9, 0.45, 0.45, 0.28, (4, 2))
    for y in (-3.4, 3.4):
        q.bent("Hardware", [AR(math.radians(90), 7.4, y * 0.5), AR(math.radians(90), 7.4, y * 0.5) + V(0, 0, 0.2)], [1.0, 1.0], 0.8, X)
    # inner supports from drum to the shells
    for a in (20, 88, 160):
        for x in (-3.2, 6.6):
            a_ = math.radians(a)
            q.bent("Ivory", [AR(a_, 4.3, x), AR(a_, 8.0, x)], [1.5, 1.2], 0.7, X)
    for a in (15, 165):  # straps from pauldron to drum
        a_ = math.radians(a)
        spun(q, "Hardware", AR(a_, 7.0, -4.0), AR(a_, 7.0, 8.0), [(0, 0.5), (1, 0.5)], 12)

    # ---- slim upper arm
    du = (E - S).normalized()
    fu = V(0, -du.z, du.y)
    if fu.y < 0:
        fu = -fu
    U = lambda d, x=0.0, n=0.0: S + du * d + fu * n + V(x, 0, 0)
    prism(q, "Hardware", [oct_(U(d), X, fu, a, c) for d, a, c in ((2, 2.6, 2.4), (6, 2.3, 2.1), (16, 2.2, 2.0), (19.5, 2.0, 1.8))])
    for d in (7.4, 9.0, 10.6, 12.2, 13.8, 15.4):
        prism(q, "Hardware", [oct_(U(d + o), X, fu, 2.75, 2.45) for o in (0, 0.7)])
    # dark cross frames that carry the armor, seen in the slots and corners
    for d in (8.2, 11.4, 14.2):
        prism(q, "Hardware", [oct_(U(d + o, 0, -1.0), X, fu, 6.2, 2.8, 0.2) for o in (0, 1.0)])

    def upanel(q, ch, x0, x1, prof, s, th=1.2, c=0.4):
        """An armor plate on the front (s=1) or back (s=-1) of the upper arm. prof: (distance down the arm, depth) pairs."""
        secs = []
        for i, (d, n) in enumerate(prof):
            k = c if i in (0, len(prof) - 1) else 0
            secs.append(
                [
                    U(d, x, s * m)
                    for x, m in (
                        (x0 + k, n - th),
                        (x1 - k, n - th),
                        (x1 - k, n - 0.35 - k * 0.5),
                        (x1 - k - 0.35, n - k * 0.5),
                        (x0 + k + 0.35, n - k * 0.5),
                        (x0 + k, n - 0.35 - k * 0.5),
                    )
                ]
            )
        prism(q, ch, secs)

    def uf(d, x, n, s):
        return face_(U(d, x, s * n), X, -du, fu * s)

    FRONT = ((6.0, 4.9), (6.5, 5.4), (8.8, 5.35), (14.0, 2.3), (14.4, 1.9))
    BACK = ((6.6, 5.9), (7.1, 6.4), (16.8, 6.4), (17.3, 5.9))
    for x0, x1, ch in ((-6.8, -1.5, "Primary"), (1.5, 7.4, "Secondary")):
        upanel(q, ch, x0, x1, FRONT, 1)
        for x in (x0 + 0.8, x1 - 0.8):
            for d, n in ((7.0, 5.35), (13.2, 2.7)):
                nut(q, U(d, x, n), fu, 0.34)
    for x0, x1, ch in ((-6.8, -1.5, "Accent"), (1.5, 7.4, "Primary")):
        upanel(q, ch, x0, x1, BACK, -1)
        for x in (x0 + 0.8, x1 - 0.8):
            for d in (7.8, 16.1):
                nut(q, U(d, x, -6.35), -fu, 0.34)
    adapter(q, uf(8.4, 0, 5.05, 1), 4.4, 2.2, 0.45, 0.45, 0.28, (3, 2))  # bridges over the piston slots
    adapter(q, uf(15.2, 0, 6.35, -1), 4.4, 2.2, 0.45, 0.45, 0.28, (3, 2))
    number(q, uf(8.4, 4.6, 5.3, 1), "31", 2.2, "Hardware", 9, 0.04)
    adapter(q, uf(8.5, -4.2, 5.25, 1), 3.2, 2.6, 0.35, 0.4, 0.24, (2, 2))
    adapter(q, uf(11.4, 4.45, 6.35, -1), 3.8, 3.6, 0.4, 0.5, 0.26, (3, 2))
    number(q, uf(11.2, -4.1, 6.4, -1), "63", 2.4, "Secondary", 8, 0.04)
    # outer side: a crane boom plate; inner side: a plain smaller one
    f = face_(U(11.8, 7.0), fu, -du, X)
    donor(
        q,
        "Accent",
        f,
        [(-3.9, -4.9), (-1.2, -4.9), (3.9, 1.8), (3.9, 3.8), (2.8, 4.9), (-2.8, 4.9), (-3.9, 3.8)],
        0.85,
        holes=((-2.9, 3.8), (2.9, 3.8), (-2.9, -3.8)),
    )
    adapter(q, f @ Matrix.Translation((0, 1.7, 0.8)), 4.6, 3.0, 0.35, 0.5, 0.26, (3, 2))
    number(q, f @ Matrix.Translation((-1.2, -2.0, 0.8)), "8", 2.2, "Secondary", 4, 0.03)
    f = face_(U(11.8, -5.7), fu, -du, V(-1, 0, 0))
    donor(q, "Secondary", f, [(0.4, -4.2), (3.4, -4.2), (3.4, 4.2), (-2.4, 4.2), (-3.4, 3.2), (-3.4, 1.0)], 0.7, holes=((-2.4, 3.2), (2.4, -3.2)))
    # ratchet strap round all the plates
    loop = [U(12.0, x, n) for x, n in ((-7.15, -5.6), (-7.15, 2.6), (-6.2, 3.55), (6.6, 3.55), (8.15, 2.6), (8.15, -5.4), (6.8, -6.65), (-6.2, -6.65))]
    strap(q, loop, du, 1.1, 0.25)
    ratchet(q, U(12.0, 8.2, 0.6), fu, X, 0.9)
    # two pistons in the slots: back and front
    for n, d1 in ((-4.9, 18.8), (3.0, 11.0)):
        a, c = U(3.6, 0, n), U(d1, 0, n)
        q.piston(a, c, 1.15, 0.7)
        for e, dd in ((a, 3.6), (c, d1)):
            hingex(q, e, -1.4, 1.4, 0.85, "Ivory", 12)
            for s in (1, -1):
                nut(q, e + V(s * 1.4, 0, 0), V(s, 0, 0), 0.45)
                q.bent("Hardware", [U(dd, s * 1.05, n * 0.4), e + V(s * 1.05, 0, 0)], [1.4, 1.2], 0.5, X)
    # elbow: centre drum and yoke
    hingex(q, E, -3.6, 3.6, 3.5)
    for x in (-2.7, -0.6, 1.5):
        hingex(q, E, x, x + 1.2, 3.85, "Hardware", 32)
    for s in (1, -1):
        q.bent("Accent", [U(17.6, s * 2.6), E + V(s * 3.0, 0, 0.6)], [3.4, 3.0], 0.9, X)
        nut(q, U(19.3, s * 3.4), V(s, 0, 0), 0.4)

    # =============== FORE: fork cheeks, core, four donor plates that widen to the wrist
    q = FO
    df = (T - E).normalized()
    ff = V(0, -df.z, df.y)
    if ff.y < 0:
        ff = -ff
    L = lambda d, x=0.0, n=0.0: E + df * d + ff * n + V(x, 0, 0)

    def lerp(t, x):
        for (a, va), (c, vc) in zip(t, t[1:]):
            if x <= c:
                return va + (vc - va) * max(0, x - a) / (c - a)
        return t[-1][1]

    WX = lambda d: lerp(((3, 4.2), (8, 5.0), (14, 6.9), (24, 9.9)), d)  # half width
    HF = lambda d: lerp(((8, 3.4), (14, 5.4), (23, 7.8)), d)  # front
    HB = lambda d: lerp(((5, 3.4), (12, 5.4), (23, 7.4)), d)  # back
    for s in (1, -1):  # fork cheeks round the elbow
        hingex(q, E, s * 3.95 if s > 0 else -5.2, 5.2 if s > 0 else -3.95, 3.3, "Ivory", 32)
        capx(q, E, s * 5.2, s, 2.6, 6, "Primary")
        if s > 0:  # the clear side cap of the elbow: steel flange ring, orange lid, hub
            spun(q, "Ivory", V(5.5, E.y, E.z), V(6.4, E.y, E.z), [(0, 4.1), (0.7, 4.1), (1, 3.7)], 28)
            spun(q, "Primary", V(6.3, E.y, E.z), V(7.3, E.y, E.z), [(0, 2.9), (0.6, 2.8), (1, 2.2)], 24)
            spun(q, "Hardware", V(7.2, E.y, E.z), V(7.9, E.y, E.z), [(0, 1.2), (1, 0.9)], 14)
            for i in range(8):
                a = TAU * i / 8
                nut(q, V(6.4, E.y + math.cos(a) * 3.45, E.z + math.sin(a) * 3.45), X, 0.38)
            nut(q, V(7.9, E.y, E.z), X, 0.5)
        q.bent("Primary", [L(0.8, s * 4.55), L(5.0, s * 4.55), L(9.5, s * 5.0)], [4.2, 3.8, 4.4], 1.1, X)
        for d in (5.0, 7.6):
            nut(q, L(d, s * 5.55), V(s, 0, 0), 0.4)
    prism(q, "Hardware", [oct_(L(d), X, ff, a, c) for d, a, c in ((3.6, 3.2, 2.0), (8, 3.8, 2.7), (15, 5.2, 4.2), (25, 7.6, 5.6))])
    for d in (9.0, 11.4, 13.8, 16.2, 18.6, 21.0, 23.4):
        prism(q, "Hardware", [oct_(L(d + o), X, ff, WX(d) - 1.45, HF(d) - 1.25 if d > 12 else 3.0) for o in (0, 1.1)])

    def slabside(q, ch, s, d0, d1, th=1.1, n0=-1.0, n1=1.0, off=0.0, inset=0.45):
        """A plate on the side s of the forearm, following the widening."""
        secs = []
        for d, k in ((d0, inset), (d0 + inset, 0), ((d0 + d1) / 2, 0), (d1 - inset, 0), (d1, inset)):
            x = WX(d) + off
            lo = -HB(d) * 0.78 * -n0 + k
            hi = HF(d) * 0.78 * n1 - k
            secs.append(
                [L(d, s * (x - th), lo), L(d, s * (x - 0.3), lo), L(d, s * x, lo + 0.3), L(d, s * x, hi - 0.3), L(d, s * (x - 0.3), hi), L(d, s * (x - th), hi)]
            )
        prism(q, ch, secs)

    def slabfb(q, ch, s, d0, d1, th=1.1, k0=0.74, off=0.0, inset=0.45):
        """A plate on the front (s=1) or back (s=-1)."""
        H = HF if s > 0 else HB
        secs = []
        for d, k in ((d0, inset), (d0 + inset, 0), ((d0 + d1) / 2, 0), (d1 - inset, 0), (d1, inset)):
            n = H(d) + off
            w = WX(d) * k0 - k
            secs.append(
                [L(d, -w, s * (n - th)), L(d, w, s * (n - th)), L(d, w, s * (n - 0.3)), L(d, w - 0.3, s * n), L(d, -w + 0.3, s * n), L(d, -w, s * (n - 0.3))]
            )
        prism(q, ch, secs)

    # outer: orange excavator guard. inner: orange, two pieces
    slabside(q, "Primary", 1, 8.0, 24.4)
    slabside(q, "Primary", 1, 15.6, 23.0, 0.7, -0.72, 0.72, 0.42)
    slabside(q, "Accent", -1, 8.0, 15.6)
    slabside(q, "Secondary", -1, 16.2, 24.4)
    slabfb(q, "Secondary", 1, 9.6, 24.0)
    slabfb(q, "Accent", -1, 6.8, 15.2)
    slabfb(q, "Accent", -1, 15.8, 24.2)
    for d in (9.4, 23.0):
        for s in (1, -1):
            for n in (-0.55, 0, 0.55):
                nut(q, L(d, s * WX(d), n * (HF(d) if n > 0 else HB(d))), V(s, 0, 0), 0.34)
    for d in (11.0, 22.6):
        for k in (-0.55, 0, 0.55):
            nut(q, L(d, k * WX(d), HF(d) - 0.03), ff, 0.34)
    for d in (8.2, 13.8, 17.2, 22.8):
        for k in (-0.55, 0.55):
            nut(q, L(d, k * WX(d), -HB(d) + 0.03), -ff, 0.34)

    def Ff(d, x, n, out):
        """A frame on a slanted forearm face: y runs up the arm."""
        slope = df
        return face_(L(d, x, n), V(1, 0, 0), -slope, out)

    ang = lambda H, d: (L(d + 1, 0, H(d + 1)) - L(d - 1, 0, H(d - 1))).normalized()

    def onfb(d, s, off=0.0, x=0.0):
        H = HF if s > 0 else HB
        t = ang(lambda k: s * H(k), d)
        n = X.cross(t) if False else V(1, 0, 0).cross(t)
        if n.dot(ff * s) < 0:
            n = -n
        u = -t
        return face_(L(d, x, s * (H(d) + off)), V(1, 0, 0), u, n)

    def onside(d, s, off=0.0, n=0.0):
        t = (L(d + 1, s * WX(d + 1), n) - L(d - 1, s * WX(d - 1), n)).normalized()
        o = t.cross(ff)
        if o.x * s < 0:
            o = -o
        return face_(L(d, s * (WX(d) + off), n), ff, -t, o)

    # front: old number and a vent grille off a truck
    solid_digits(b.node("keepF", soft=0), onfb(20.4, 1, 0.05), "80", 3.4, "Hardware")
    g = onfb(13.6, 1, -0.02)
    adapter(q, g, 6.2, 4.0, 0.4, 0.6, 0.27, (4, 2))
    for i in range(4):
        q.slab("Hardware", g @ Matrix.Translation((-1.65 + i * 1.1, 0, 0.33)), box(-0.3, -1.05, 0.3, 1.05, 0.25), 0.22, 0.06)
    # outer side: hatch with its own brackets
    g = onside(19.3, 1, 0.45)
    adapter(q, g, 6.4, 4.4, 0.45, 0.8, 0.3, (4, 3))
    number(q, g @ Matrix.Translation((0, 0, 0.42)), "52", 2.3, "Primary", 9, 0.03)
    g = onside(11.6, 1, -0.02)
    for i in range(3):
        q.slab("Hardware", g @ Matrix.Translation((0, -1.4 + i * 1.3, 0)), box(-2.3, -0.34, 2.3, 0.34, 0.3), 0.28, 0.08)
    g = onside(12.0, -1, -0.02)
    number(q, g, "08", 2.0, "Hardware", 5, 0.05)
    adapter(q, onside(20.4, -1, -0.02), 5.4, 3.4, 0.4, 0.6, 0.28, (3, 2))
    for d in (12.0, 20.4):  # back: ribs and hatches
        g = onfb(d, -1, -0.02)
        for i in (-1, 1):
            q.slab("Accent", g @ Matrix.Translation((i * WX(d) * 0.42, 0, 0)), box(-0.55, -2.6, 0.55, 2.6, 0.45), 0.65, 0.18)
        adapter(q, g, WX(d) * 0.5, 3.4, 0.35, 0.4, 0.24, (2, 3))
    # corner: dark seams filled with rods and hoses
    for s in (1, -1):
        q.piston(L(6.4, s * 4.6, -3.4), L(24.0, s * 8.6, -6.4), 0.9, 0.55)
        for d, x, n in ((6.4, 4.6, -3.4), (24.0, 8.6, -6.4)):
            hingex(q, L(d, s * x, n), s * x - 1.0, s * x + 1.0, 0.95, "Ivory", 14)
            nut(q, L(d, s * (x + 1.0), n), V(s, 0, 0), 0.45)
            q.bent("Hardware", [L(d, s * (x - 1.6), n * 0.55), L(d, s * x, n)], [1.6, 1.3], 0.7, X)
        braid(q, [L(4.4, s * 2.8, 1.8), L(9, s * 5.0, 3.6), L(16, s * 6.2, 5.0), L(24.0, s * 7.4, 6.0)], 0.48, "Ivory", "Hardware")
    # ratchet strap round the forearm
    for d in (15.5,):
        w, fw, bw = WX(d) + 0.25, HF(d) + 0.25, HB(d) + 0.25
        loop = [
            L(d, -w, -bw * 0.75),
            L(d, -w, fw * 0.75),
            L(d, -w * 0.73, fw),
            L(d, w * 0.73, fw),
            L(d, w, fw * 0.75),
            L(d, w, -bw * 0.75),
            L(d, w * 0.73, -bw),
            L(d, -w * 0.73, -bw),
        ]
        strap(q, loop, df, 1.0, 0.25)
        ratchet(q, L(d, w + 0.1, 0), ff, V(1, 0, 0), 0.95)

    # wrist collar, bolted
    def collar(q, ch, d0, d1, a, c):
        prism(q, ch, [oct_(L(d), X, ff, a + e, c + e, 0.28) for d, e in ((d0, -0.4), (d0 + 0.3, 0), (d1 - 0.3, 0), (d1, -0.4))])

    collar(q, "Ivory", 23.9, 25.3, 10.1, 7.9)
    collar(q, "Hardware", 25.2, 25.9, 8.4, 6.6)
    for s in (1, -1):
        for k in (-0.65, -0.22, 0.22, 0.65):
            nut(q, L(24.6, s * 10.05, k * 6.6), V(s, 0, 0), 0.42)
            nut(q, L(24.6, k * 8.6, s * 7.85), ff * s, 0.42)

    # =============== HAND: wrist drum, cuff, palm, four fingers, thumb
    q = HA
    hingex(q, T, -6.6, 6.6, 3.0)
    for x in (-6.0, -2.9, 0.2, 3.3):
        hingex(q, T, x, x + 2.4, 3.35, "Hardware", 32)
    for s in (1, -1):
        capx(q, T, s * 6.6, s, 2.8, 6, "Ivory")
    CX = -2.3  # middle of the palm and the finger row

    def block(q, ch, c, hx, hy, hz, k=0.2):
        c = Vector(c)
        prism(q, ch, [oct_(c + V(0, 0, z), X, Y, hx + e, hy + e, k) for z, e in ((-hz, -0.45), (-hz + 0.45, 0), (hz - 0.45, 0), (hz, -0.45))])

    block(q, "Accent", (CX + 0.6, 0.8, -20.9), 9.2, 6.2, 0.7)  # adapter plate under the wrist
    for y, sy, ch in ((5.0, 1, "Secondary"), (-3.6, -1, "Primary")):  # wrist guards, hand only
        for x, hw in ((-5.6, 3.3), (1.8, 3.3)):
            f = face_((x, y, -18.9), X, Z, (0, sy, 0))
            donor(q, ch if x < 0 else "Accent", f, [(-hw, -1.7), (hw, -1.7), (hw, 0.6), (hw - 1.1, 1.9), (-hw + 1.1, 1.9), (-hw, 0.6)], 0.9, holes=((0, 0.7),))
            for dx in (-hw + 0.8, hw - 0.8):
                nut(q, (x + dx, y + sy * 0.9, -19.6), (0, sy, 0), 0.36)
    for x in (-7.8, -2.6, 2.6, 7.8):
        for s in (1, -1):
            nut(q, (CX + 0.6 + x, 0.8 + s * 6.15, -20.9), (0, s, 0), 0.34)
    for x in (-4.6, 4.6):
        q.bent("Hardware", [V(x, 0.35, -18.0), V(x, 0.8, -20.8)], [2.4, 3.4], 1.4, X)
    block(q, "Hardware", (CX, 1.4, -26.0), 9.0, 5.6, 4.6)  # palm machinery
    # back of the hand: three donor plates facing front
    for x, hw, ch in ((-6.9, 2.7, "Accent"), (-1.2, 2.8, "Primary"), (4.5, 2.7, "Secondary")):
        f = face_((x, 6.7, -25.0), X, Z, Y)
        donor(q, ch, f, [(-hw, -3.3), (hw, -3.3), (hw, 2.0), (hw - 1.0, 3.4), (-hw + 1.0, 3.4), (-hw, 2.0)], 1.5, holes=((-hw + 0.7, 1.9), (hw - 0.7, 1.9)))
        for dx in (-hw + 0.75, hw - 0.75):
            nut(q, (x + dx, 8.2, -27.6), Y, 0.42)
    adapter(q, face_((-4.05, 8.1, -24.4), X, Z, Y), 2.6, 4.2, 0.5, 0.4, 0.28, (2, 3))
    adapter(q, face_((1.65, 8.1, -24.4), X, Z, Y), 2.6, 4.2, 0.5, 0.4, 0.28, (2, 3))
    number(q, face_((-1.2, 8.25, -24.6), X, Z, Y), "7", 2.6, "Secondary", 3, 0.05)
    # palm back and sides
    for x, ch in ((-6.6, "Primary"), (2.0, "Accent")):
        donor(q, ch, face_((x, -4.0, -24.8), X, Z, (0, -1, 0)), box(-4.0, -2.9, 4.0, 2.9, 0.9), 1.0, 3, 6.0, 1.5, ((-3.0, 2.0), (3.0, 2.0)))
    adapter(q, face_((-2.3, -4.9, -25.0), X, Z, (0, -1, 0)), 3.0, 4.6, 0.5, 0.5, 0.3, (2, 3))
    f = face_((-11.0, 1.2, -25.4), Y, Z, (-1, 0, 0))
    donor(q, "Primary", f, box(-4.8, -3.4, 4.8, 3.4, 1.2), 0.85, holes=((-3.8, 2.3), (3.8, 2.3)))
    flange(q, (-11.6, 1.2, -25.4), X, 0.9, 2.5, 0.5, 5)
    donor(q, "Secondary", face_((6.7, 0.2, -25.0), Y, Z, X), box(-4.0, -3.0, 4.0, 3.0, 1.0), 0.8, holes=((-3.1, 2.0), (3.1, 2.0)))

    def seg(q, ch, p0, p1, w, t, out, plate=True):
        """One finger bone: eight-cornered beam, dark at the ends, an armor plate with two new bolts on the outer face."""
        p0, p1 = Vector(p0), Vector(p1)
        d = (p1 - p0).normalized()
        side = V(1, 0, 0)
        side = (side - d * side.dot(d)).normalized()
        n = d.cross(side)
        if n.dot(Vector(out)) < 0:
            n = -n
        ln = (p1 - p0).length
        P = lambda s: p0 + d * s
        prism(q, ch, [oct_(P(s), side, n, w / 2 + e, t / 2 + e) for s, e in ((0.25, -0.55), (0.8, 0), (ln - 0.8, 0), (ln - 0.25, -0.55))])
        if plate:
            prism(
                q,
                ch,
                [
                    oct_(P(s) + n * (t / 2 + 0.05), side, n, w / 2 - 0.55 + e, 0.42 + e * 0.3, 0.25)
                    for s, e in ((1.0, -0.3), (1.4, 0), (ln - 1.4, 0), (ln - 1.0, -0.3))
                ],
            )
            for s in (1.85, ln - 1.85):
                nut(q, P(s) + n * (t / 2 + 0.45), n, 0.46)
        for k in (1, -1):
            prism(q, "Ivory", [oct_(P(s) + side * k * (w / 2 + 0.02), side, n, 0.14, t * 0.22, 0.2) for s in (1.4, ln - 1.4)])

    def knuckle(q, p, w, r):
        p = Vector(p)
        hingex(q, p, p.x - w / 2 - 0.12, p.x + w / 2 + 0.12, r, "Hardware", 20)
        for s in (1, -1):
            nut(q, p + V(s * (w / 2 + 0.1), 0, 0), V(s, 0, 0), 0.55)

    W = 4.0
    for i, (ch, ch2, drop) in enumerate((("Secondary", "Secondary", 0.5), ("Primary", "Primary", 0), ("Accent", "Accent", 0), ("Primary", "Secondary", 0.25))):
        x = -9.8 + i * 4.85
        K = V(x, 9.0, -27.4 + drop * 0.4)
        M_ = V(x, 11.6, -35.2 + drop)
        N = V(x, 1.4, -35.9 + drop)
        Tip = V(x, -5.3, -28.6 + drop)
        seg(q, ch, K, M_, W, 4.0, (0, 1, 0.2))
        seg(q, ch2, M_, N, W - 0.1, 3.5, (0, 0, -1))
        seg(q, ch, N, Tip, W - 0.4, 3.1, (0, -1, -0.8))
        knuckle(q, K, W - 0.5, 2.0)
        knuckle(q, M_, W - 0.7, 1.75)
        knuckle(q, N, W - 1.0, 1.55)
        # knuckle guard: a bare steel shoe with two bolts
        prism(
            q, "Ivory", [oct_(K + V(0, y, z), X, V(0, -z2, y2), 1.75, 0.4) for y, z, y2, z2 in ((-0.9, 2.25, 1, 0), (1.3, 1.7, 0.8, -0.6), (2.4, 0.1, 0.3, -1))]
        )
        for dx in (-0.9, 0.9):
            nut(q, K + V(dx, 1.45, 1.95), (0, 0.55, 0.83), 0.4)
        q.bent("Hardware", [V(x, 4.0, -28.5), K], [3.0, 2.8], 2.0, X)
        q.bent("Hardware", [V(x, -2.2, -29.0), Tip + V(0, 0.3, 0.2)], [2.0, 1.6], 1.0, X)
    # thumb on the outer side, lying over the first finger
    TB = V(8.0, -0.4, -23.6)
    TM = V(9.55, 6.8, -27.8)
    TT = V(9.4, 9.4, -34.4)
    seg(q, "Primary", TB, TM, 3.7, 4.0, (1, 0, 0.3))
    seg(q, "Secondary", TM, TT, 3.5, 3.6, (1, 0.4, 0))
    for p_, r in ((TB, 2.4), (TM, 2.0)):
        spun(q, "Hardware", p_ - V(2.0, 0, 0), p_ + V(1.9, 0, 0), [(0, r * 0.85), (0.1, r), (0.9, r), (1, r * 0.85)], 24)
        nut(q, p_ + V(1.9, 0, 0), X, 0.8)
    flange(q, (7.7, -0.4, -23.6), X, 1.4, 3.0, 0.6, 8)
    for x, y in ((-8.5, -4.6), (4.6, -4.6)):
        braid(q, [V(x * 0.6, -2.4, -19.6), V(x * 0.8, -6.0, -21.0), V(x, -6.2, -24.0), V(x, -4.4, -27.4)], 0.42, "Ivory", "Hardware")
    for node, seed in ((UP, 3), (FO, 7), (HA, 11)):
        for ch, n, s in (("Primary", 8, 0), ("Secondary", 5, 2), ("Accent", 5, 5)):
            chips(node, n, seed + s, ch, 0.8)
    b.shine = dict(**MAT)

    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # Blender numbers a name that is still taken (Detail.001), and the game would take that mesh for a wheel.
    whole = b.finish

    def finish():
        objects, removed = whole()
        names = [re.sub(r"\.\d+$", "", o.name) for o in objects]
        for o in objects:
            o.name = o.data.name = "free"
        for o, name in zip(objects, names, strict=True):
            o.name = o.data.name = name
        return objects, removed

    b.finish = finish
    return b
