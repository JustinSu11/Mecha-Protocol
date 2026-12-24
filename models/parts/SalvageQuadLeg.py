"""Scaffold Leg: a four-legged mech's leg whose long blade is old scaffold pipe run through four sleeves cut from other machines.

References: scorpion, photo by Paisley Scotland (CC BY), and the walkers of Generation Zero
(https://store.steampowered.com/app/704270), both on the reference sheet, with the leg shapes Justin approved; the finish
follows rat rods (https://en.wikipedia.org/wiki/Rat_rod) and improvised fighting vehicles
(https://en.wikipedia.org/wiki/Improvised_fighting_vehicle). y is forward, z is up, x is sideways.
Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5).

The other two Salvage four-legged legs use the small pieces of this one."""

from kit.kit import inset
from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
PLAIN = 9000
COLS = {"Primary": ("Primary",), "Secondary": ("Secondary",), "Accent": ("Accent",), "Hardware": ("Hardware", "Gold"), "Detail": ("Detail", "Ivory")}
MESHES = {f"{m}.{p}": [("keep" + p.lower(), cs)] for p in ("Thigh", "Shin", "Foot") for m, cs in COLS.items()}

HIP, KNEE, ANKLE, TIP = V(-20, 0, 0), V(-2.14, 0, 7.88), V(13.1, 0, -13.2), V(14.9, 0, -21.5)
YY = V(0, 1, 0)


# ---------------------------------------------------------------- small pieces


class Axis:
    """A straight run in the leg's side view: t along it, h out of it (to the outer face), y across."""

    def __init__(self, a, b):
        self.a = Vector(a)
        self.u = (Vector(b) - self.a).normalized()
        self.n = V(-self.u.z, 0, self.u.x)

    def __call__(self, t, h=0.0, y=0.0):
        return self.a + self.u * t + self.n * h + YY * y

    def side(self, t, h, w, s):
        """A frame on the flank at y = s * w, to draw on."""
        return frame(self(t, h, s * w), -self.u * s, self.n)

    def top(self, t, h, y=0.0):
        """A frame on the outer face."""
        return frame(self(t, h, y), self.u, YY)

    def under(self, t, h, y=0.0):
        return frame(self(t, h, y), YY, self.u)


def hexb(q, at, way, r=0.36, ch="Detail"):
    """A new bolt: a five-sided head."""
    at, way = Vector(at), Vector(way).normalized()
    spun(q, ch, at - way * 0.1, at + way * 0.36, [(0, r), (1, r * 0.72)], 4)


def out_(f):
    return (f.to_3x3() @ V(0, 0, 1)).normalized()


def pane(q, ch, f, pts, th=0.35, c=0.14, z=0.0):
    """A plate drawn on a face, with cut edges."""
    e = [Vector(p) for p in pts]
    t = inset(pts, c)
    rings = [[(p.x, p.y, z - 0.05) for p in e], [(p.x, p.y, z + th - c) for p in e], [(p.x, p.y, z + th) for p in t]]
    q.loft(ch, f, rings if th > 0.34 else [rings[0], rings[2]])


def rect(w, h, cut=0.45, x=0.0, y=0.0):
    a, b, c, d = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    return [(a + cut, b), (c - cut, b), (c, b + cut), (c, d - cut), (c - cut, d), (a + cut, d), (a, d - cut), (a, b + cut)]


def steel(q, f, w, h, z=0.0, nx=2, ny=2, th=0.34, ch="Ivory", r=0.3):
    """SIGNATURE. A bare steel adapter plate with new bolts."""
    pane(q, ch, f, rect(w, h, min(w, h) * 0.18), th, 0.1, z)
    n = out_(f)
    ex, ey = w / 2 - 0.55, h / 2 - 0.55
    for i in range(nx):
        for j in range(ny):
            x = -ex + 2 * ex * i / max(nx - 1, 1)
            y = -ey + 2 * ey * j / max(ny - 1, 1)
            hexb(q, f @ V(x, y, z + th), n, r)


def digits(q, f, text, h, ch="Secondary", worn=1):
    """SIGNATURE. A big stencil number from the donor machine; the foot of one stroke is scraped off."""
    w, t = h * 0.6, h * 0.18
    x = -(len(text) * (w + t * 1.5) - t * 1.5) / 2
    with q.readable(f):
        for i, c in enumerate(text):
            seg = dict(a=(0, h / 2 - t, w, h / 2), g=(0, -t / 2, w, t / 2), d=(0, -h / 2, w, -h / 2 + t), f=(0, t / 2, t, h / 2 - t), b=(w - t, t / 2, w, h / 2 - t), e=(0, -h / 2 + t, t, -t / 2), c=(w - t, -h / 2, w, -t / 2))
            if "g" not in SEG[c]:
                seg["b"] = (w - t, 0.08, w, h / 2 - t)
                seg["c"] = (w - t, -h / 2, w, -0.08)
            for k in SEG[c]:
                x0, y0, x1, y1 = seg[k]
                if i == worn and k == "c":
                    y0 += (y1 - y0) * 0.3
                if c == "4" and k in "bf":
                    y1 = h / 2
                box_ = [(x + x0, y0), (x + x1, y0), (x + x1, y1), (x + x0, y1)]
                q.loft(ch, f, [[(a, b, z) for a, b in box_] for z in (-0.05, 0.24)])
            x += w + t * 1.5


def vents(q, f, w, n=3, gap=0.75, z=0.0, ch="Hardware"):
    for i in range(n):
        y = (i - (n - 1) / 2) * gap
        pane(q, ch, f, rect(w, 0.36, 0.12, 0, y), 0.3, 0.08, z)


def beam(q, ch, a, b, w, d=None, up=YY):
    """A strut with cut corners from a to b: half width w across `up`, half depth d."""
    a, b = Vector(a), Vector(b)
    d = d or w
    f = along(a, b, up)
    L = (b - a).length
    c = min(w, d) * 0.3
    o = [(-d + c, -w), (d - c, -w), (d, -w + c), (d, w - c), (d - c, w), (-d + c, w), (-d, w - c), (-d, -w + c)]
    q.loft(ch, f, [[(x, y, z) for x, y in o] for z in (0, L)])


def tube(q, ch, a, b, r, n=6):
    spun(q, ch, a, b, [(0, r), (1, r)], n)


def clamp(q, at, way, r, ch="Accent", long=0.9, n=6):
    """A pipe coupler: a short collar with cut ends."""
    at, way = Vector(at), Vector(way).normalized()
    spun(q, ch, at - way * long / 2, at + way * long / 2, [(0, r), (1, r * 0.88)], n)


def ram(q, a, b, r, body="Accent", y=YY):
    """A hydraulic ram: eyes, a painted barrel with a gland and a port, a bright rod."""
    a, b, y = Vector(a), Vector(b), Vector(y)
    u = (b - a).normalized()
    m = a.lerp(b, 0.58)
    spun(q, body, a, m, [(0, r), (1, r)], 8)
    clamp(q, m, u, r * 1.35, "Hardware", 0.9)
    clamp(q, a.lerp(b, 0.17), u, r * 1.22, "Hardware", 0.7)
    spun(q, "Detail", m, b, [(0, r * 0.55), (1, r * 0.55)], 6)
    clamp(q, a.lerp(b, 0.8), u, r * 0.85, "Primary" if body != "Primary" else "Accent", 0.9)
    for e in (a, b):
        spun(q, "Ivory", e - y * r * 1.35, e + y * r * 1.35, [(0, r * 0.95), (1, r * 0.95)], 6)
        for s in (-1, 1):
            hexb(q, e + y * s * r * 1.3, y * s, r * 0.55)


def hose(q, pts, r=0.42, every=3.0, ch="Hardware"):
    path = pipe(q, ch, [Vector(p) for p in pts], r, 5, 2)
    for e, f in ((path[0], path[1]), (path[-1], path[-2])):
        d = (f - e).normalized()
        clamp(q, e + d * 0.4, d, r * 1.7, "Ivory", 1.0, 6)
    gone, n = 0.0, 0
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 1.6:
            gone, n = 0.0, n + 1
            clamp(q, b, b - a, r * 1.65, ("Accent", "Ivory", "Primary")[n % 3], 0.65, 6)


def disc(q, at, half, r, cap, ring_="Ivory", bolts=6, sides=12):
    """A joint across the leg: a grooved dark drum, a bare steel flange, a painted cap and new bolts on both sides."""
    at = Vector(at)
    spun(q, "Hardware", at - YY * half, at + YY * half, [(0, r * 0.88), (0.08, r), (0.27, r), (0.3, r * 0.82), (0.7, r * 0.82), (0.73, r), (0.92, r), (1, r * 0.88)], sides)
    for s in (-1, 1):
        e = at + YY * s * half
        spun(q, ring_, e - YY * s * 0.1, e + YY * s * 0.35, [(0, r * 0.82), (1, r * 0.76)], sides)
        spun(q, cap, e + YY * s * 0.3, e + YY * s * 0.8, [(0, r * 0.46), (1, r * 0.4)], sides)
        hexb(q, e + YY * s * 0.75, YY * s, r * 0.2, "Ivory")
        for i in range(bolts):
            a = TAU * i / bolts + 0.3
            hexb(q, e + V(math.cos(a) * r * 0.62, s * 0.35, math.sin(a) * r * 0.62), YY * s, 0.32)


def mount(q, cap="Primary"):
    """The round black bearing on the mech, its bare steel flange, and the drum the thigh turns on."""
    X = V(1, 0, 0)
    spun(q, "Hardware", HIP + X * 0.3, HIP + X * 2.3, [(0, 3.4), (0.18, 3.9), (0.6, 3.9), (1, 3.0)], 14)
    spun(q, "Ivory", HIP + X * 1.0, HIP + X * 1.5, [(0, 4.3), (1, 4.3)], 14)
    for i in range(6):
        a = TAU * i / 6 + 0.4
        hexb(q, HIP + V(1.5, math.cos(a) * 3.7, math.sin(a) * 3.7), X, 0.36)
    spun(q, "Ivory", HIP + X * 0.1, HIP + X * 0.5, [(0, 2.1), (1, 2.4)], 14)  # behind the cap
    spun(q, cap, HIP - X * 0.02, HIP + X * 0.45, [(0, 1.2), (1, 1.45)], 12)
    pane(q, "Hardware", frame(HIP, V(0, -1, 0), V(0, 0, 1)), rect(1.9, 0.55, 0.15), 0.16, 0.06)
    for i in range(6):
        a = TAU * i / 6
        hexb(q, HIP + V(0.2, math.cos(a) * 2.8, math.sin(a) * 2.8), -X, 0.36)
    disc(q, HIP + X * 3.2, 3.1, 2.6, cap, bolts=5)


def sleeve(q, ch, ax, t0, t1, w0, w1, lo0, lo1, hi0, hi1, c=1.0, end=0.4):
    """An armor box round the run, with cut corners and cut ends. Half width w, from lo to hi, each at t0 and at t1."""
    rings = []
    for t, k in ((t0, 1), (t0 + end, 0), (t1 - end, 0), (t1, 1)):
        s = (t - t0) / (t1 - t0)
        w = w0 + (w1 - w0) * s - k * end * 0.8
        lo = lo0 + (lo1 - lo0) * s + k * end * 0.8
        hi = hi0 + (hi1 - hi0) * s - k * end * 0.8
        sec = [(-w + c, lo), (w - c, lo), (w, lo + c), (w, hi - c), (w - c, hi), (-w + c, hi), (-w, hi - c), (-w, lo + c)]
        rings.append([ax(t, h, y) for y, h in sec])
    q.loft(ch, FLAT, rings)


def webbing(q, ax, t, w, lo, hi, c=1.0):
    """SIGNATURE. A ratchet strap pulled round a sleeve, with its buckle on the outer face."""
    g = 0.14
    sec = [(-w + c, lo - g), (w - c, lo - g), (w + g, lo + c), (w + g, hi - c), (w - c, hi + g), (-w + c, hi + g), (-w - g, hi - c), (-w - g, lo + c)]
    pts = [ax(t, h, y) for y, h in sec]
    q.bent("Gold", pts + pts[:2], [0.9] * 10, 0.22, ax.u, 0.04)
    at = ax(t, hi + 0.35, w * 0.25)
    for s in (-1, 1):
        beam(q, "Ivory", at + ax.u * s * 0.62 - YY * 0.9, at + ax.u * s * 0.62 + YY * 0.9, 0.22, 0.22, ax.n)
    tube(q, "Hardware", at - ax.u * 0.95 + ax.n * 0.15, at + ax.u * 0.95 + ax.n * 0.15, 0.36, 6)
    q.bent("Primary", [at + ax.n * 0.45, at + ax.n * 0.8 - YY * 1.1, at + ax.n * 0.75 - YY * 2.2], [0.8, 0.7, 0.6], 0.2, ax.u, 0.04)


def spike(q, k_cap="Primary", side="Accent", tip_ch="Secondary"):
    """The foot: the ankle drum, one sharp point under a stepped collar, orange armor over it and a teal plate on each flank."""
    disc(q, ANKLE, 2.8, 2.4, k_cap, bolts=5)
    ax = Axis(ANKLE, TIP)
    L = (TIP - ANKLE).length
    spun(q, "Hardware", ax(0.6), ax(L), [(0, 1.7), (0.22, 1.7), (0.25, 2.15), (0.34, 2.15), (0.37, 1.6), (0.6, 1.45), (1, 0.12)], 10)
    clamp(q, ax(2.6), ax.u, 2.35, "Ivory", 0.5, 10)
    # ax.n points out, away from the mech
    for ch, pts in (
        (k_cap, [(0.7, 1.4, 2.5, 1.7), (3.0, 1.9, 3.1, 2.1), (5.6, 1.5, 2.3, 1.55), (7.3, 0.5, 0.9, 0.6)]),
        (tip_ch, [(2.3, 2.9, 3.4, 1.0), (4.0, 2.8, 3.4, 1.2), (5.8, 1.8, 2.4, 0.7)]),
    ):
        rings = []
        for t, lo, hi, w in pts:
            rings.append([ax(t, h, y) for y, h in ((-w, lo - 0.3), (w, lo - 0.3), (w, hi - 0.45), (w * 0.55, hi), (-w * 0.55, hi), (-w, hi - 0.45))])
        q.loft(ch, FLAT, rings)
    hexb(q, ax(3.6, 3.4), ax.n, 0.42)
    hexb(q, ax(4.8, 3.0), ax.n, 0.42)
    for s in (-1, 1):
        f = ax.side(3.2, 0.2, 1.75, s)
        u = 1 if s < 0 else -1
        pts = [(u * x, y) for x, y in ((-2.2, -1.5), (0.2, -2.0), (2.9, -0.5), (1.2, 1.6), (-2.2, 1.5))]
        pane(q, side, f, pts if u > 0 else pts[::-1], 0.6, 0.2)
        for x, y in ((-1.5, -0.8), (-1.5, 0.8), (1.3, -0.3)):
            hexb(q, f @ V(u * x, y, 0.6), YY * s, 0.34)
        pane(q, "Ivory", f, rect(1.4, 0.5, 0.15, u * -0.2, 0.2), 0.2, 0.07, 0.6)
        tube(q, "Ivory", ax(5.0, -0.9, s * 1.3), ax(7.3, -0.3, s * 0.4), 0.36, 6)


# ---------------------------------------------------------------- the leg


THIGH = Axis(HIP, KNEE)
BOOM = Axis(V(-3.86, 0, 15.05), V(11.91, 0, -10.03))


def thigh(q):
    T = THIGH
    mount(q)
    beam(q, "Hardware", T(3.0, 0.2), T(19.0, 0.2), 1.3, 1.2)
    # two scaffold pipes on top
    for y in (-2.5, 2.5):
        tube(q, "Ivory", T(3.0, 2.0, y), T(18.0, 2.0, y), 0.75)
        for t in (4.0, 9.4, 17.0):
            clamp(q, T(t, 2.0, y), T.u, 1.1, "Hardware", 0.8)
    # two sleeves from two machines, and a flange at the knee
    sleeve(q, "Primary", T, 5.0, 8.6, 3.7, 3.7, -1.3, -1.3, 3.8, 3.8)
    sleeve(q, "Secondary", T, 10.4, 14.8, 3.9, 4.2, -1.3, -1.4, 4.0, 4.4)
    sleeve(q, "Ivory", T, 15.6, 16.6, 3.5, 3.5, -1.1, -1.1, 3.6, 3.6, 0.9, 0.2)
    for s in (-1, 1):
        for h in (-0.1, 2.4):
            hexb(q, T(16.1, h, s * 3.5), YY * s, 0.3)
        f = T.side(6.8, 1.3, 3.7, s)
        steel(q, f, 2.4, 3.0, 0.0, 2, 2, 0.28)
        vents(q, f, 1.1, 2, 0.8, 0.28)
        f = T.side(12.6, 1.4, 4.02, s)
        pane(q, "Accent", f, rect(3.3, 3.8, 0.7), 0.3, 0.12, 0.05)
        digits(q, f @ Matrix.Translation((0, 0.2, 0.36)), "29", 2.2)
        for x in (-1.2, 1.2):
            hexb(q, f @ V(x, -1.45, 0.35), YY * s, 0.3)
    for t, h in ((6.8, 3.8), (12.6, 4.2)):
        f = T.top(t, h)
        steel(q, f, 2.6, 3.8, 0.0, 2, 2)
        vents(q, f @ Matrix.Rotation(math.pi / 2, 4, "Z"), 2.2, 2, 0.75, 0.32)
    # braces in the gap between the sleeves
    for s in (-1, 1):
        beam(q, "Ivory", T(8.4, -0.8, s * 3.0), T(10.6, 2.6, s * 3.0), 0.28, 0.4)
        beam(q, "Accent", T(8.4, 2.6, s * 2.9), T(10.6, -0.8, s * 2.9), 0.28, 0.4)
        hexb(q, T(9.5, 0.9, s * 3.25), YY * s, 0.42)
    # under the bone: two rams on brackets and a hose
    for s in (-1, 1):
        ram(q, T(3.6, -3.0, s * 1.5), T(16.0, -3.3, s * 1.5), 0.85, "Accent")
    for t in (3.6, 16.0):
        beam(q, "Ivory", T(t, -0.5), T(t, -3.3), 1.0, 0.7)
    beam(q, "Hardware", T(6.5, -1.2), T(14.0, -1.2), 2.4, 0.5)
    for t in (8.0, 12.4):
        steel(q, T.under(t, -1.7), 3.6, 2.0, 0.0, 2, 1, 0.34)
    hose(q, [T(3.4, 0.0, 3.4), T(7.5, -1.9, 3.5), T(12.5, -1.9, 3.6), T(17.6, -0.4, 3.0)], 0.38)


def shin(q):
    A = BOOM
    disc(q, KNEE, 4.5, 3.3, "Primary", "Secondary", 5, 12)
    # the dark core of the blade, and the pipes of the scaffold
    beam(q, "Hardware", A(1.0, 0.8), A(29.0, 0.8), 1.4, 1.3)
    for t in (4.6, 16.4, 20.6):
        beam(q, "Hardware", A(t - 0.55, 0.8), A(t + 0.55, 0.8), 1.9, 1.8)
        for s in (-1, 1):
            hexb(q, A(t, 0.8, s * 1.9), YY * s, 0.4)
    for y in (-2.9, 2.9):
        for h in (-1.0, 3.3):
            tube(q, "Ivory", A(0.6, h, y), A(29.0, h, y), 0.82)
            for t, ch in ((3.8, "Hardware"), (16.2, "Accent"), (21.2, "Primary")):
                clamp(q, A(t, h, y), A.u, 1.2, ch, 1.1)
    # cross braces in the open bays
    for t0, t1 in ((15.0, 18.0), (19.0, 22.2), (3.4, 10.2)):
        for s in (-1, 1):
            a, b = A(t0, -0.8, s * 2.9), A(t1, 3.1, s * 2.9)
            c, d = A(t0, 3.1, s * 3.25), A(t1, -0.8, s * 3.25)
            beam(q, "Ivory", a, b, 0.22, 0.42)
            beam(q, "Ivory", c, d, 0.22, 0.42)
            hexb(q, c.lerp(d, 0.5) + YY * s * 0.2, YY * s, 0.46, "Hardware")
        for t in (t0 + 0.2, t1 - 0.2):
            tube(q, "Ivory", A(t, 3.3, -2.9), A(t, 3.3, 2.9), 0.45, 6)
    # sleeve 1: teal, the head of the boom
    sleeve(q, "Accent", A, 0.0, 3.6, 3.9, 4.1, -2.2, -2.4, 4.0, 4.3)
    steel(q, A.top(1.9, 4.15), 2.4, 4.6, 0.0, 2, 3)
    vents(q, A.top(1.9, 4.15) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 2.8, 2, 0.8, 0.32)
    steel(q, frame(A(0.0, 0.9), A.n, YY), 3.6, 4.6, 0.0, 2, 2)
    vents(q, frame(A(0.0, 0.9), A.n, YY) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 2.6, 3, 0.8, 0.34)
    for s in (-1, 1):
        f = A.side(1.9, 0.9, 4.0, s)
        steel(q, f, 2.3, 3.6, 0.0, 1, 3)
    # the face that looks back at the mech: louvres between two straps
    f = A.under(1.8, -2.32)
    steel(q, f, 4.0, 3.2, 0.0, 2, 2)
    vents(q, f, 2.2, 3, 0.75, 0.34)
    for x in (-2.7, 2.7):
        pane(q, "Hardware", f, rect(0.8, 3.5, 0.2, x), 0.42, 0.1)
        for y in (-1.2, 1.2):
            hexb(q, f @ V(x, y, 0.42), out_(f), 0.3)
    # sleeve 2: orange, with the donor's number
    sleeve(q, "Primary", A, 10.3, 15.3, 4.4, 4.6, -2.6, -2.8, 4.4, 4.7)
    for s in (-1, 1):
        f = A.side(12.8, 1.3, 4.5, s)
        digits(q, f @ Matrix.Translation((0, 0.75, 0.05)), "47", 2.9)
        steel(q, f @ Matrix.Translation((0, -2.3, 0)), 3.9, 1.5, 0.05, 3, 1, 0.3)
    f = A.top(12.8, 4.55)
    pane(q, "Secondary", f, rect(3.8, 5.8, 0.9), 0.35, 0.12)
    steel(q, f, 2.6, 2.6, 0.35, 2, 2)
    vents(q, f @ Matrix.Translation((0, 0, 0)), 1.5, 2, 0.8, 0.67)
    # sleeve 3: a bare steel band that joins two lengths of pipe
    sleeve(q, "Ivory", A, 17.6, 18.8, 4.0, 4.0, -2.2, -2.2, 4.4, 4.4, 1.0, 0.2)
    for s in (-1, 1):
        for h in (-0.4, 2.4):
            hexb(q, A(18.2, h, s * 4.0), YY * s, 0.38)
    # sleeve 4: a white truck panel, the heaviest, flaring to the ankle
    sleeve(q, "Secondary", A, 21.8, 28.6, 4.5, 5.6, -2.9, -3.3, 4.5, 5.4, 1.3)
    f = A.top(25.0, 4.9)
    slope = math.atan2(0.9, 6.8)
    f = f @ Matrix.Rotation(-slope, 4, "Y")
    pane(q, "Accent", f, rect(5.6, 6.4, 1.2), 0.4, 0.15, 0.05)
    for y in (-1.7, 1.7):
        pane(q, "Accent", f, rect(4.4, 0.7, 0.25, -0.1, y), 0.3, 0.12, 0.45)
    steel(q, f @ Matrix.Translation((-2.0, 0, 0)), 1.2, 3.0, 0.45, 1, 2, 0.3)
    pane(q, "Hardware", f, rect(1.7, 2.0, 0.4, 0.8, 0), 0.35, 0.1, 0.45)
    hexb(q, f @ V(0.8, 0, 0.8), out_(f), 0.55, "Ivory")
    for x in (-1.9, 1.9):
        for y in (-2.6, 2.6):
            hexb(q, f @ V(x, y, 0.45), out_(f), 0.36)
    for s in (-1, 1):
        f = A.side(24.0, 1.4, 4.82, s) @ Matrix.Rotation(0.0, 4, "Z")
        steel(q, f @ Matrix.Translation((0, 0.3, 0.12)), 3.0, 4.6, 0.0, 2, 3, 0.35)
        vents(q, f @ Matrix.Translation((0, 0.3, 0.12)), 1.6, 3, 0.85, 0.35)
        g = A.side(27.0, 0.8, 5.28, s)
        pane(q, "Primary", g, rect(1.9, 5.6, 0.55), 0.35, 0.12, 0.05)
        for y in (-2.1, 0, 2.1):
            hexb(q, g @ V(0, y, 0.4), YY * s, 0.34)
        hexb(q, A(27.9, -1.9, s * 5.4), YY * s, 0.34)
    webbing(q, A, 23.0, 4.7, -3.0, 4.75, 1.3)
    # the back of the blade: a hatch on each big sleeve
    for t, h, w in ((12.8, -2.7, 4.4), (25.2, -3.1, 5.2)):
        steel(q, A.under(t, h), w * 1.1, 3.4, 0.0, 2, 2)
        vents(q, A.under(t, h), 2.6, 2, 0.9, 0.32)
    # the collar over the ankle
    sleeve(q, "Hardware", A, 28.6, 31.4, 3.9, 3.1, -2.8, -2.4, 4.0, 2.8, 1.2)
    sleeve(q, "Ivory", A, 29.3, 30.1, 4.3, 4.1, -3.0, -2.9, 4.3, 3.9, 1.3, 0.15)
    for s in (-1, 1):
        hexb(q, A(29.7, 0.5, s * 4.2), YY * s, 0.42)
    # the bone on the inside of the bend, with its bands, and two rams
    knee_ankle = Axis(KNEE, ANKLE)
    beam(q, "Hardware", KNEE, ANKLE, 1.35, 1.1)
    for t, ch in ((5.6, "Accent"), (10.0, "Ivory"), (14.4, "Primary"), (18.8, "Ivory"), (23.0, "Accent")):
        beam(q, ch, knee_ankle(t - 0.45), knee_ankle(t + 0.45), 1.75, 1.45)
        for s in (-1, 1):
            hexb(q, knee_ankle(t, 0, s * 1.75), YY * s, 0.36)
    for s in (-1, 1):
        ram(q, A(9.4, -4.9, s * 2.2), A(26.0, -4.7, s * 2.2), 0.95, "Primary")
    for t in (9.4, 26.0):
        beam(q, "Ivory", A(t, -2.4), A(t, -4.9), 1.5, 0.75)
        for s in (-1, 1):
            hexb(q, A(t, -3.3, s * 1.5), YY * s, 0.4)
    hose(q, [A(5.0, -2.6, 4.2), A(12.0, -4.0, 4.0), A(20.0, -3.2, 3.9), A(26.5, -3.2, 4.3)], 0.42)
    hose(q, [A(5.0, -2.6, -4.2), A(14.0, -3.8, -4.1), A(23.0, -3.6, -3.9), A(29.5, -2.0, -3.6)], 0.42)


def foot(q):
    spike(q)


def build():
    b = Remake("SalvageQuadLeg", (40, 18, 43), PAINT, MESHES)
    look(b, **MAT)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        q = b.node("keep" + name, soft=0)
        make(q)
        if name == "shin":
            chips(q, 4, 5, "Primary", 0.8)  # scratches down to bare steel
            chips(q, 3, 6, "Accent", 0.8)
    return b
