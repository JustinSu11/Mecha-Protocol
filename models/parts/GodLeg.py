"""Pilgrim of God: a walking shrine in ivory and rose gold, whose lantern tiers open on a soft mint light and a scallop shell guards the knee.

The knee guard is the pilgrim's scallop shell of the Way of Saint James (https://en.wikipedia.org/wiki/Scallop_shell), the shin is
a lantern of stacked bell tiers. The bent mech leg follows the two-legged mechs of Phantom Brigade
(https://store.steampowered.com/app/553540), MechWarrior 5 (https://store.steampowered.com/app/784080) and MechWarrior Online
(https://store.steampowered.com/app/342200). y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1), ankle (0,-2.6,-18),
sole z = -25."""

from kit.remake import *  # noqa: F403

GRADE = "God"
PAINTS = dict(
    Primary="#ece3d3",  # ivory
    Secondary="#a4553f",  # deep rose gold
    Accent="#e09a62",  # bright rose gold
    Hardware="#1a1c21",
    Detail="#77808a",
    Glow="#5af0c8",
)
GLOW = "#46eec0"
PLAIN = 10500


def meshes():
    out = {}
    for node, cap in (("thigh", "Thigh"), ("shin", "Shin"), ("foot", "Foot")):
        for channel, holds in (
            ("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Accent",)),
            ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",)),
        ):
            out[f"{channel}.{cap}"] = [(f"keep{node}", holds), (f"trim{node}", holds), (node, holds)]
    return out


MESHES = meshes()

V = Vector
Xv, Yv, Zv = V(X), V(Y), V(Z)
HIP, KNEE, ANKLE = V((0, -1.4, 19.6)), V((0, 2.6, 1.0)), V((0, -2.6, -18.4))


def soft_light(glow):
    """A calm light with brighter clouds in it."""
    steps = [(0.0, 0.2, 0.16), (0.03, 0.45, 0.34), (0.12, 0.72, 0.55), (0.35, 0.94, 0.78), (0.8, 1.0, 0.94)]

    def shown(at):
        q = V(at)
        return steps, 0.55 + 0.4 * noise.noise(q * 0.55) + 0.25 * noise.noise(q * 1.4 + V((2.0, 7.1, 3.3)))

    return lit(glow, shown)


SHADES = {f"Glow.{cap}": soft_light(GLOW) for cap in ("Thigh", "Shin", "Foot")}


# ---------------------------------------------------------------- pieces that the three designs share


class Piece:
    def __init__(self, b, name):
        self.far = b.node(f"keep{name}", soft=0)  # clean low shapes that every mech carries
        self.main = b.node(name, soft=0)  # big shapes, made lighter for the far model
        self.trim = b.node(f"trim{name}", soft=0, ornament=True)  # only close up


def turned(p, ch, a, b, prof, sides=6, fine=28, node=None):
    r = max(q for _, q in prof) * 0.95
    spun(node or p.far, ch, a, b, [(prof[0][0], r), (prof[-1][0], r)], sides)
    if fine:
        spun(p.trim, ch, a, b, [(t, r * 1.012 + 0.012) for t, r in prof], fine)


def stud(p, at, way, r=0.32, ch="Accent"):
    at, way = V(at), V(way).normalized()
    spun(p.trim, ch, at - way * 0.25, at + way * r, [(0, r), (0.55, r), (0.75, r * 0.82), (1, r * 0.35)], 10)


def gem(p, at, way, r, ch="Glow", ring="Accent"):
    """A light in a gold setting, which the far model has too."""
    at, way = V(at), V(way).normalized()
    spun(p.far, ring, at - way * 0.3, at + way * 0.3, [(0, r * 1.45), (1, r * 1.2)], 5)
    spun(p.far, ch, at + way * 0.15, at + way * (0.3 + r * 0.6), [(0, r), (1, r * 0.3)], 5)
    spun(p.trim, ring, at - way * 0.32, at + way * 0.32, [(0, r * 1.47), (0.7, r * 1.47), (1, r * 1.2)], 20)
    spun(p.trim, ch, at + way * 0.15, at + way * (0.32 + r * 0.6), [(0, r * 1.02), (0.55, r * 0.84), (1, r * 0.27)], 16)
    for i in range(6):
        u = way.orthogonal().normalized()
        d = u * math.cos(TAU * i / 6) + way.cross(u) * math.sin(TAU * i / 6)
        stud(p, at + d * r * 1.25 + way * 0.22, way, max(0.16, r * 0.2), "Primary")


def collar(p, c, d, r, half=0.45, ch="Accent"):
    c, d = V(c), V(d).normalized()
    spun(p.far, ch, c - d * half, c + d * half, [(0, r * 0.95), (1, r * 0.95)], 6)
    spun(p.trim, ch, c - d * half, c + d * half, [(0, r * 0.84), (0.22, r * 1.04), (0.78, r * 1.04), (1, r * 0.84)], 24)
    side = d.orthogonal().normalized()
    for s in (-1, 1):
        spun(p.trim, "Detail", c + side * s * r * 0.85, c + side * s * (r + 0.3), [(0, 0.24), (0.7, 0.24), (1, 0.14)], 8)


def rod(p, a, b, r, ch="Hardware", every=2.7, sides=4, node=None):
    """A strut with a fitting on both ends and bands along it."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    spun(node or p.far, ch, a, b, [(0, r), (1, r)], sides)
    spun(p.trim, ch, a, b, [(0, r * 1.05), (1, r * 1.05)], 14)
    for e, s in ((a, 1), (b, -1)):
        spun(p.trim, "Detail", e - d * s * 0.15, e + d * s * r * 2.4, [(0, r * 1.35), (0.2, r * 1.7), (0.8, r * 1.7), (1, r * 1.2)], 18)
    n = int((b - a).length / every)
    for i in range(1, n + 1):
        c = a.lerp(b, i / (n + 1))
        spun(p.trim, "Accent" if i % 2 else "Detail", c - d * 0.3, c + d * 0.3, [(0, r * 1.1), (0.2, r * 1.5), (0.8, r * 1.5), (1, r * 1.1)], 16)


def ram(p, a, b, r):
    a, b = V(a), V(b)
    d = b - a
    way = d.normalized()
    spun(p.far, "Hardware", a, a + d * 0.6, [(0, r), (1, r)], 8)
    spun(p.trim, "Hardware", a + d * 0.03, a + d * 0.52, [(0, r * 1.05), (0.1, r * 1.18), (0.2, r * 1.05), (0.45, r * 1.05), (0.55, r * 1.18), (0.65, r * 1.05), (0.9, r * 1.05), (1, r * 1.15)], 22)
    turned(p, "Accent", a + d * 0.5, a + d * 0.62, [(0, r * 1.05), (0.2, r * 1.3), (0.8, r * 1.3), (1, r * 1.05)], 8, 22)
    spun(p.far, "Detail", a + d * 0.57, b, [(0, r * 0.58), (1, r * 0.58)], 6)
    spun(p.trim, "Detail", a + d * 0.57, b, [(0, r * 0.6), (1, r * 0.6)], 16)
    turned(p, "Detail", a + d * 0.8, a + d * 0.86, [(0, r * 0.7), (0.3, r * 0.82), (0.7, r * 0.82), (1, r * 0.7)], 8, 18)
    side = way.orthogonal().normalized() if abs(way.x) > 0.9 else (Xv - way * way.x).normalized()
    for e in (a, b):
        turned(p, "Detail", e - side * r * 1.15, e + side * r * 1.15, [(0, r), (0.2, r * 1.25), (0.8, r * 1.25), (1, r)], 6, 20)


def lug(p, a, b, r, ch="Hardware"):
    """A short thick pin across the leg that something hangs on."""
    a, b = V(a), V(b)
    turned(p, ch, a, b, [(0, r * 0.8), (0.1, r), (0.9, r), (1, r * 0.8)], 8, 22)
    d = (b - a).normalized()
    for e, s in ((a, -1), (b, 1)):
        stud(p, e, d * s, r * 0.7, "Accent")


def hose(p, pts, r=0.34):
    path = pipe(p.far, "Hardware", pts, r, 4, 2)
    pipe(p.trim, "Hardware", pts, lambda t: r * (1.08 + 0.14 * (int(t * 48) % 2)), 10, 6)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        d = (n - e).normalized()
        fitting(p.trim, e - d * 0.12, d, r, "Accent", "Detail")
    long = len(path)
    for i in (long // 3, 2 * long // 3):
        d = (path[i + 1] - path[i - 1]).normalized()
        spun(p.trim, "Accent", path[i] - d * 0.3, path[i] + d * 0.3, [(0, r * 1.45), (0.5, r * 1.65), (1, r * 1.45)], 14)


class Blade:
    """A curved plate along a line, such as a petal, a feather or a splint. `out` is where its face looks. u runs across it from -1
    to 1, t along it from the lower end to the upper one."""

    def __init__(self, line, wide, out, deep, thick=0.7, curl=0.9, steps=8):
        pts = [V(q) for q in line]
        if pts[0].z > pts[-1].z:
            pts, wide, deep = pts[::-1], wide[::-1], deep[::-1]
        self.path = curve(pts, 12) if len(pts) > 2 else [pts[0].lerp(pts[1], i / 12) for i in range(13)]
        self.wide, self.deep, self.out, self.thick, self.curl, self.steps = wide, deep, V(out).normalized(), thick, curl, steps

    def _of(self, values, t):
        x = min(max(t, 0), 1) * (len(values) - 1)
        i = min(int(x), len(values) - 2)
        return values[i] + (values[i + 1] - values[i]) * (x - i)

    def frame(self, t):
        x = min(max(t, 0), 1) * (len(self.path) - 1)
        i = min(int(x), len(self.path) - 2)
        c = self.path[i].lerp(self.path[i + 1], x - i)
        up = (self.path[min(i + 2, len(self.path) - 1)] - self.path[max(i - 1, 0)]).normalized()
        o = (self.out - up * self.out.dot(up)).normalized()
        return c, up, up.cross(o), o

    def at(self, t, u, lift=0.0):
        c, _, side, o = self.frame(t)
        return c + side * u * self._of(self.wide, t) + o * (self._of(self.deep, t) * (1 - self.curl * u * u) + lift)

    def normal(self, t, u):
        a = self.at(t, u)
        du = self.at(t, u + 0.05) - self.at(t, u - 0.05)
        dt = self.at(t + 0.03, u) - self.at(t - 0.03, u)
        n = du.cross(dt).normalized()
        return n if n.dot(self.frame(t)[3]) > 0 else -n

    def sheet(self, q, ch, t0=0.0, t1=1.0, u0=-1.0, u1=1.0, lift=0.0, thick=None, keel=0.0, across=4, steps=None):
        """A skin of the plate, or of a part of it, `lift` above its face."""
        thick = self.thick if thick is None else thick
        n = steps or self.steps
        rings = []
        for k in range(n + 1):
            t = t0 + (t1 - t0) * k / n
            us = [u0 + (u1 - u0) * i / across for i in range(across + 1)]
            front = [tuple(self.at(t, u, lift + keel * max(0, 1 - abs(2 * (u - u0) / (u1 - u0) - 1) / 0.5))) for u in us]
            back = [tuple(self.at(t, u, lift - thick)) for u in us[::-2]]
            rings.append(front + back)
        q.loft(ch, FLAT, rings)

    def rim(self, p, ch="Accent", r=None, t0=0.0, t1=1.0, ends=True, far=True):
        """A bead of bright metal all around the edge. Under it, for the far model too, a clean band with square edges that
        follows the plate at the same steps, so that the plate never shows through it in jagged bits."""
        r = r or self.thick * 0.5 + 0.1
        mid = -self.thick * 0.5
        n = self.steps
        ts = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
        for s in (-1, 1):
            if far:
                p.far.loft(ch, FLAT, [self._edge(t, s) for t in ts])
            pipe(p.trim, ch, [self.at(t, s, mid) for t in ts], r * 1.04 + 0.01, 8, 2)
        for t, way in ((t0, 1), (t1, -1)) if ends else ():
            if self._of(self.wide, t) < 0.6:  # a point needs no band across it
                continue
            _, up, _, _ = self.frame(t)
            inner = t + way * min(0.08, 0.45 / max(0.1, (self.path[-1] - self.path[0]).length))
            if far:
                rings = []
                for u in (-1, 0, 1):
                    out = -up * way * 0.18
                    rings.append([tuple(q) for q in (self.at(t, u, 0.14) + out, self.at(inner, u, 0.14), self._back(t, u) + out)])
                p.far.loft(ch, FLAT, rings)
            pipe(p.trim, ch, [self.at(t, u, mid) for u in (-1, -0.5, 0, 0.5, 1)], r * 1.04 + 0.01, 8, 2)

    def _back(self, t, u):
        """Just under the back of the plate, which is flat from the middle to each edge."""
        mid = -self.thick
        return self.at(t, 0, mid).lerp(self.at(t, 1 if u > 0 else -1, mid), abs(u)) - self.frame(t)[3] * 0.14

    def _edge(self, t, s):
        _, _, side, _ = self.frame(t)
        u = s * (1 - min(0.5, 0.36 / max(0.05, self._of(self.wide, t))))
        out = side * s * 0.2
        return [tuple(q) for q in (self.at(t, s, 0.14) + out, self.at(t, u, 0.14), self._back(t, s) + out)]

    def studs(self, p, ts, us, r=0.28, ch="Accent", lift=-0.05):
        for t in ts:
            for u in us:
                stud(p, self.at(t, u, lift), self.normal(t, u), r, ch)

    def vent(self, p, t, u, n=4, w=0.28, gap=0.07, lift=0.1):
        """Dark slots in a bright frame."""
        for i in range(n):
            a = t + (i - (n - 1) / 2) * gap
            self.sheet(p.far, "Hardware", a - gap * 0.27, a + gap * 0.27, u - w, u + w, lift + 0.08, 0.43, across=2, steps=1)

    def hatch(self, p, t, u, dt, du, ch="Secondary", lift=0.28):
        """A small raised cover with four bolts and a latch."""
        self.sheet(p.far, ch, t - dt, t + dt, u - du, u + du, lift, lift + 0.3, across=2, steps=2)
        for a in (-0.72, 0.72):
            for b in (-0.72, 0.72):
                stud(p, self.at(t + dt * a, u + du * b, lift - 0.05), self.normal(t, u), 0.2, "Accent")
        pipe(p.trim, "Detail", [self.at(t, u - du * 0.4, lift + 0.12), self.at(t, u + du * 0.4, lift + 0.12)], 0.18, 8, 1)

    def backing(self, p, ribs=(0.2, 0.45, 0.7), spine=True, ch="Secondary"):
        """What shows of the back of a plate: cross ribs with bolts and a spine."""
        for t in ribs:
            self.sheet(p.far, "Hardware", t - 0.03, t + 0.03, -0.86, 0.86, -self.thick - 0.2, 0.55, across=2, steps=1)
            for u in (-0.7, 0.7):
                stud(p, self.at(t, u, -self.thick - 0.2), -self.normal(t, u), 0.3, "Detail")
        if spine:
            self.sheet(p.main, ch, 0.08, 0.9, -0.2, 0.2, -self.thick - 0.45, 0.65, across=2, steps=4)


def mount(p, ch="Accent"):
    """The top: a dark turntable on a gold collar with bolts and lights."""
    turned(p, "Hardware", (0, 0, 25), (0, 0, 23.5), [(0, 4.3), (0.15, 4.75), (0.8, 4.75), (1, 4.2)], 14, 36)
    turned(p, ch, (0, 0, 23.6), (0, 0, 22.7), [(0, 4.5), (0.6, 4.5), (1, 3.7)], 14, 36)
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        stud(p, (math.cos(a) * 4.7, math.sin(a) * 4.7, 24.25), (math.cos(a), math.sin(a), 0), 0.34, "Detail")
    for s in (-1, 1):  # yoke cheeks from the mount down to the hip
        f = face((s * 2.9, -0.8, 21.4), (0, -s, 0), Z, (s, 0, 0))
        p.far.slab("Hardware", f, box(-2.0, -2.2, 2.0, 1.7, 0.8), 0.9, 0.2)
        for u in (-1.25, 1.25):
            stud(p, f @ V((u, 0.9, 0.9)), (s, 0, 0), 0.34, "Accent")


def drum(p, at, half, r, style="Accent", eye=True):
    """A joint: a dark ribbed barrel, a gold flange with bolts on each end, an ivory boss and a light in it."""
    at = V(at)
    low = [(0, r * 0.72), (0.06, r), (0.2, r), (0.24, r * 0.82), (0.76, r * 0.82), (0.8, r), (0.94, r), (1, r * 0.72)]
    spun(p.far, "Hardware", at - Xv * half, at + Xv * half, low, 10)
    ribs = [(0, r * 0.73), (0.06, r * 1.015), (0.2, r * 1.015), (0.23, r * 0.84)]
    for i in range(5):
        t = 0.29 + 0.09 * i
        ribs += [(t, r * 0.84), (t + 0.012, r * 0.96), (t + 0.05, r * 0.96), (t + 0.062, r * 0.84)]
    ribs += [(0.77, r * 0.84), (0.8, r * 1.015), (0.94, r * 1.015), (1, r * 0.73)]
    spun(p.trim, "Hardware", at - Xv * half, at + Xv * half, ribs, 32)
    turned(p, style, at - Xv * half * 0.13, at + Xv * half * 0.13, [(0, r * 0.86), (0.2, r * 1.05), (0.8, r * 1.05), (1, r * 0.86)], 12, 32, p.main)
    for s in (-1, 1):
        e = at + Xv * s * half
        turned(p, style, e - Xv * s * 0.2, e + Xv * s * 0.4, [(0, r * 0.85), (0.6, r * 0.85), (1, r * 0.72)], 12, 32)
        boltring(p.trim, e + Xv * s * 0.38, Yv, Zv * s, r * 0.63, 8, r * 0.085, 0.2, "Detail")
        turned(p, "Primary", e + Xv * s * 0.3, e + Xv * s * 0.82, [(0, r * 0.46), (0.6, r * 0.48), (1, r * 0.36)], 10, 24)
        if eye:
            turned(p, "Glow", e + Xv * s * 0.6, e + Xv * s * 1.0, [(0, r * 0.26), (0.6, r * 0.22), (1, r * 0.08)], 8, 16)
        for i in range(8):  # rays around the boss
            a = TAU * i / 8 + 0.2
            d = V((0, math.cos(a), math.sin(a)))
            spun(p.trim, "Primary", e + Xv * s * 0.5 + d * r * 0.45, e + Xv * s * 0.5 + d * r * 0.8, [(0, 0.22), (1, 0.08)], 6)


def bones(p, a, b, x, every=2.6):
    """Two dark beams of the frame, with gold collars."""
    for s in (-1, 1):
        rod(p, a + Xv * s * x, b + Xv * s * x, 0.55, "Hardware", every, 6, p.main)


def core(p, a, b, radii, sides=8, cage=True, seed=2):
    """A faceted column of light inside the leg, half covered by dark bars and rings."""
    a, b = V(a), V(b)
    d = b - a
    long = d.length
    way = d.normalized()
    u = way.orthogonal().normalized()
    w = way.cross(u)
    n = len(radii) - 1
    prof = [(i / n, r) for i, r in enumerate(radii)]
    spun(p.main, "Glow", a, b, prof, sides)
    if not cage:
        return
    for i in range(1, n):
        c, r = a + d * (i / n), radii[i]
        spun(p.far, "Hardware", c - way * 0.22, c + way * 0.22, [(0, r + 0.25), (1, r + 0.25)], sides)
        spun(p.trim, "Hardware", c - way * 0.3, c + way * 0.3, [(0, r + 0.1), (0.2, r + 0.34), (0.8, r + 0.34), (1, r + 0.1)], 24)
    for k in range(4):
        angle = TAU * k / 4 + TAU / 8
        o = u * math.cos(angle) + w * math.sin(angle)
        pipe(p.far, "Hardware", [a + d * (i / n) + o * (radii[i] + 0.1) for i in range(n + 1)], 0.24, 3, 1)


def halo(p, c, normal, rx, ry, pieces=3, high=1.15, turn=0.3, inner=1.8, ch="Primary", edge="Accent", light="Glow"):
    """A floating halo: a broad band in pieces with gold edges and a light in each. Lines of light hold it to the leg."""
    c, n = V(c), V(normal).normalized()
    u = (Xv - n * n.x).normalized()
    w = n.cross(u)

    def at(a, grow=0.0, lift=0.0):
        return c + u * math.cos(a) * (rx + grow) + w * math.sin(a) * (ry + grow) + n * lift

    for i in range(pieces):
        a0 = turn + TAU * i / pieces + 0.09
        a1 = turn + TAU * (i + 1) / pieces - 0.09
        angles = [a0 + (a1 - a0) * k / 4 for k in range(5)]
        rings = [[tuple(at(a, g, z * (0.6 if k in (0, 4) else 1))) for g, z in ((-0.55, -high / 2), (0, -high / 2), (0, high / 2), (-0.55, high / 2))] for k, a in enumerate(angles)]
        p.main.loft(ch, FLAT, rings)
        for z in (-high / 2, high / 2):
            line = [at(a, -0.1, z) for a in angles]
            pipe(p.far, edge, line, 0.3, 4, 1)
            pipe(p.trim, edge, line, 0.33, 8, 1)
        for e, f in ((angles[0], angles[1]), (angles[-1], angles[-2])):
            d = (at(f) - at(e)).normalized()
            turned(p, edge, at(e, -0.28) - d * 0.3, at(e, -0.28) + d * 0.55, [(0, 0.55), (0.3, 0.85), (1, 0.7)], 6, 14)
        for q in (0.2, 0.8):
            a = a0 + (a1 - a0) * q
            stud(p, at(a, -0.05), at(a) - c, 0.34, "Secondary")
        mid = (a0 + a1) / 2
        out = (at(mid) - c).normalized()
        gem(p, at(mid, -0.05), out, 0.5, light, edge)
        end = c + out * inner
        pipe(p.far, light, [end, at(mid, -0.4)], 0.22, 4, 1)
        knot = end.lerp(at(mid, -0.4), 0.55)
        turned(p, "Detail", knot - out * 0.3, knot + out * 0.3, [(0, 0.45), (1, 0.45)], 6, 12)


def toe(p, root, knuckle, tip, r, ch="Primary", claw="Accent"):
    """A broad toe: a dark core, an ivory shell with a gold edge, a knuckle pin and a gold nail on the ground."""
    a, b, c = V(root), V(knuckle), V(tip)
    way = V((c.x - a.x, c.y - a.y, 0)).normalized()
    side = way.cross(Zv)
    pipe(p.far, "Hardware", [a, b - Zv * 0.3, c - Zv * 0.2], lambda t: r * (0.95 - 0.35 * t), 5, 1)
    rings = []
    for q, w, h in ((a, 0.7, 0.5), (a.lerp(b, 0.6), 1.08, 1.0), (b.lerp(c, 0.3), 1.0, 0.9), (b.lerp(c, 0.82), 0.7, 0.55)):
        q = q + Zv * r * 0.22
        rings.append([tuple(q + side * r * w * s + Zv * r * h * v) for s, v in ((-1, -0.1), (-0.85, 0.6), (-0.3, 1), (0.3, 1), (0.85, 0.6), (1, -0.1))])
    p.main.loft(ch, FLAT, rings)
    for k in (1, 4):
        pipe(p.far, "Accent", [V(g[k]) + Zv * 0.05 for g in rings], 0.26, 3, 1)
    pipe(p.far, "Secondary", [V(g[2]).lerp(V(g[3]), 0.5) + Zv * 0.06 for g in rings[1:]], r * 0.22, 4, 1)
    turned(p, "Accent", b - side * r * 1.22 + Zv * 0.2, b + side * r * 1.22 + Zv * 0.2, [(0, r * 0.25), (0.12, r * 0.46), (0.88, r * 0.46), (1, r * 0.25)], 8, 20)
    for s in (-1, 1):
        stud(p, b + side * s * r * 1.22 + Zv * 0.2, side * s, r * 0.25, "Detail")
    nail = [b.lerp(c, 0.66) + Zv * 0.15, c + Zv * 0.1, c + way * 0.95 - Zv * r * 0.45]
    pipe(p.far, claw, nail, lambda t: r * (0.62 - 0.5 * t), 5, 1)
    spun(p.far, "Accent", b.lerp(c, 0.55), b.lerp(c, 0.72), [(0, r * 0.82), (1, r * 0.74)], 6)


def sole(p, pts, wide, z=-24.55):
    """Flat dark pads under the foot."""
    for y, w in pts:
        f = face((0, y, z - 0.45), X, Y, Z)
        p.main.slab("Hardware", f, box(-w, -1.1, w, 1.1, 0.5), 0.8, 0.15)
        for s in (-1, 1):
            stud(p, (s * w, y, z), (s, 0, 0), 0.3, "Detail")


# ---------------------------------------------------------------- Pilgrim of God: thigh


def petal(p, blade, inlay="Secondary", back=True, ribs=(0.22, 0.5, 0.76)):
    """An ivory petal with a gold edge, a rose gold inlay, a light set in it, vents and bolts."""
    blade.sheet(p.main, "Primary", keel=0.25)
    blade.rim(p)
    blade.sheet(p.far, inlay, 0.14, 0.86, -0.46, 0.46, 0.45, 0.75, across=2, steps=4)
    for s in (-1, 1):
        pipe(p.far, "Accent", [blade.at(0.14 + 0.72 * i / 4, s * 0.47, 0.5) for i in range(5)], 0.2, 3, 1)
    if back:
        blade.backing(p, ribs)


def thigh(p):
    mount(p)
    drum(p, HIP, 4.3, 2.9)
    bones(p, HIP, KNEE, 1.75)
    core(p, (0, 0.0, 17.0), (0, 2.1, 5.4), [1.0, 2.0, 2.25, 1.85, 1.0])

    # The great front petal.
    front = Blade([(0, 1.4, 22.9), (0, 3.4, 18.0), (0, 4.4, 11.0), (0, 4.6, 2.8)], [0.5, 3.0, 4.0, 2.4], Yv, [1.0, 2.6, 2.7, 1.2], 0.75, 0.85)
    petal(p, front)
    gem(p, front.at(0.62, 0, 0.5), front.normal(0.62, 0), 1.05)
    for t in (0.42, 0.27):
        gem(p, front.at(t, 0, 0.5), front.normal(t, 0), 0.5)
    for u in (-0.73, 0.73):
        front.vent(p, 0.5, u, 4, 0.14, 0.055)
        front.studs(p, (0.2, 0.34, 0.68, 0.82), (u,), 0.3)
    front.hatch(p, 0.79, 0, 0.055, 0.3, "Primary", 0.75)
    for s in (-1, 1):
        rod(p, (s * 1.6, 1.4, 14.5), front.at(0.6, s * 0.4, -0.5), 0.4)
        rod(p, (s * 1.6, 2.2, 7.5), front.at(0.24, s * 0.35, -0.5), 0.4)

    # A petal on each flank, longest at the back.
    for s in (-1, 1):
        flank = Blade([(s * 3.0, -1.5, 22.8), (s * 3.7, -1.5, 17.5), (s * 4.0, -0.7, 11.0), (s * 3.3, 0.0, 5.0)], [0.6, 3.0, 2.6, 0.35] if False else [0.35, 2.6, 3.0, 1.2], Xv * s, [0.6, 1.1, 1.1, 0.5], 0.65, 0.7)
        petal(p, flank, ribs=(0.3, 0.62))
        gem(p, flank.at(0.68, 0, 0.5), flank.normal(0.68, 0), 0.75)
        flank.studs(p, (0.3, 0.45, 0.82), (-0.72, 0.72), 0.3)
        flank.vent(p, 0.42, 0.0, 3, 0.25, 0.06, 0.55)
        lug(p, (s * 1.7, -1.2, 15.0), (s * 4.0, -1.5, 15.0), 0.75)
        lug(p, (s * 1.7, 0.6, 7.6), (s * 3.8, -0.4, 7.6), 0.65)

    # The back: a short folded petal over the ram.
    tail = Blade([(0, -3.0, 22.4), (0, -4.1, 19.0), (0, -3.3, 14.6)], [1.6, 2.7, 0.5], -Yv, [0.7, 1.3, 0.5], 0.65, 0.8)
    petal(p, tail, back=False)
    gem(p, tail.at(0.6, 0, 0.5), tail.normal(0.6, 0), 0.7)
    rod(p, (0, -1.6, 19.8), tail.at(0.7, 0, -0.6), 0.55)

    # The ram behind the thigh.
    lug(p, (-2.3, -3.6, 13.6), (2.3, -3.6, 13.6), 0.8)
    for s in (-1, 1):
        ram(p, (s * 1.25, -3.6, 13.6), (s * 1.25, -0.9, 3.8), 0.75)
        hose(p, [(s * 2.3, -2.6, 20.2), (s * 2.7, -3.7, 14.8), (s * 2.5, -2.9, 9.0), (s * 2.2, -0.6, 4.6)], 0.32)
    lug(p, (-2.6, -0.9, 3.8), (2.6, -0.9, 3.8), 0.75)
    rod(p, (0, -3.6, 13.6), (0, 0.4, 14.4), 0.6)
    halo(p, (0, 0.4, 16.6), (0, -0.16, 1), 5.75, 7.1, 4, 1.15, 0.0, 2.2)


# ---------------------------------------------------------------- the knee's shell and the shin


def shell_guard(p):
    """The pilgrim's scallop: ribs fanning out from a hinge, hanging over the knee."""
    hinge = V((0, 4.6, 4.9))
    n = 9
    rim = []
    for i in range(n):
        a = -1.08 + 2.16 * i / (n - 1)
        long = 6.5 - 0.45 * abs(a)
        dirx = V((math.sin(a), 0, -math.cos(a)))
        side = V((math.cos(a), 0, math.sin(a)))
        rings = []
        for t, w, fwd in ((0.1, 0.18, 0.5), (0.45, 0.54, 1.65), (0.75, 0.84, 1.88), (1.04, 0.74, 1.15)):
            c = hinge + dirx * long * t + Yv * fwd * (1 - 0.3 * (a / 1.08) ** 2) + Yv * 0.14 * (i % 2)
            rings.append([tuple(c + side * w * x + Yv * y) for x, y in ((-1, 0), (-0.55, 0.42), (0, 0.62), (0.55, 0.42), (1, 0), (0, -0.45))])
        ch = "Primary" if i % 2 == 0 else "Secondary"
        p.main.loft(ch, FLAT, rings)
        crest = [V(g[2]) + Yv * 0.02 for g in rings]
        pipe(p.far, "Accent", crest, 0.21, 3, 1)
        tip = V(rings[-1][2])
        rim.append(tip - Yv * 0.45)
        stud(p, V(rings[2][2]) - Yv * 0.05, Yv, 0.26, "Accent")
    pipe(p.far, "Accent", rim, 0.36, 4, 1)
    pipe(p.trim, "Accent", rim, 0.39, 10, 3)
    for s in (-1, 1):  # the two ears at the hinge
        f = face((s * 1.5, 4.9, 4.9), X, Z, Y)
        p.far.slab("Accent", f, [(-1.3, -0.9), (1.3, -0.9), (1.0 if s > 0 else 0.6, 0.7), (-0.6 if s > 0 else -1.0, 0.7)], 0.6, 0.14)
        stud(p, (s * 2.1, 5.5, 4.9), Yv, 0.34, "Detail")
    turned(p, "Hardware", (-3.0, 4.8, 4.8), (3.0, 4.8, 4.8), [(0, 0.55), (0.05, 0.75), (0.95, 0.75), (1, 0.55)], 8, 24)
    gem(p, (0, 5.9, 4.5), (0, 1, 0.2), 1.0)
    for s in (-1, 1):
        rod(p, KNEE + V((s * 2.6, 0.6, 1.4)), (s * 2.2, 4.8, 4.8), 0.5)
        rod(p, KNEE + V((s * 2.4, 0.4, -1.6)), (s * 1.7, 6.0, -0.4), 0.42)


def tier(p, at, up, wx, wy, high, inlay="Secondary"):
    """One tier of the lantern: a flared ivory bell around the light, open at the back, with a gold hem."""
    at, up = V(at), V(up).normalized()
    fwd = (Yv - up * up.y).normalized()

    def pt(a, t, grow=0.0):
        k = 0.8 + 0.2 * max(0.0, 1 - t) ** 0.7
        return at + up * (t - 0.5) * high + Xv * math.sin(a) * (wx * k + grow) + fwd * math.cos(a) * (wy * k + grow)

    span = 2.15
    n = 10
    angles = [-span + 2 * span * i / n for i in range(n + 1)]
    rings = []
    for a in angles:
        rings.append([tuple(pt(a, 0, 0)), tuple(pt(a, 0.55, 0.05)), tuple(pt(a, 1, 0)), tuple(pt(a, 1, -0.65)), tuple(pt(a, 0, -0.65))])
    p.main.loft("Primary", FLAT, rings)
    for t0, t1, g in ((-0.08, 0.13, 0.32), (0.9, 1.06, 0.25)):  # the hems, on the same points as the bell
        p.far.loft("Accent", FLAT, [[tuple(pt(a, t0, -0.05)), tuple(pt(a, t0 + 0.04, g)), tuple(pt(a, t1 - 0.04, g)), tuple(pt(a, t1, -0.05))] for a in angles])
    # A raised cartouche in front, and a window of light in a gold frame on each side of it.
    pane = [[tuple(pt(a, t, 0.28)) for t in (0.18, 0.8)] + [tuple(pt(a, t, -0.2)) for t in (0.8, 0.18)] for a in (-0.34, 0, 0.34)]
    p.far.loft(inlay, FLAT, pane)
    for a in (-0.36, 0.36):
        pipe(p.far, "Accent", [pt(a, 0.12, 0.26), pt(a, 0.86, 0.26)], 0.21, 3, 1)
    gem(p, pt(0, 0.5, 0.3), fwd, 0.42)
    for s in (-1, 1):
        a = s * 0.95
        out = (Xv * math.sin(a) * wy + fwd * math.cos(a) * wx).normalized()
        frame_ = [pt(a - 0.2, 0.25, 0.05), pt(a + 0.2, 0.25, 0.05), pt(a + 0.2, 0.62, 0.05), pt(a, 0.82, 0.05), pt(a - 0.2, 0.62, 0.05)]
        p.far.loft("Glow", FLAT, [[tuple(q + out * 0.14) for q in frame_], [tuple(q - out * 0.3) for q in frame_]])
        pipe(p.far, "Accent", [q + out * 0.16 for q in frame_] + [frame_[0] + out * 0.16], 0.19, 3, 1)
        for b in (0.55, 1.45, 1.95):
            stud(p, pt(s * b, 0.5, -0.02), (Xv * math.sin(s * b) + fwd * math.cos(b)), 0.3, "Accent")
        # A clasp at each open end of the bell.
        e = pt(s * span, 0.5, -0.3)
        turned(p, "Accent", e - up * high * 0.36, e + up * high * 0.36, [(0, 0.42), (0.15, 0.55), (0.85, 0.55), (1, 0.42)], 6, 16)
        rod(p, at - fwd * 0.6 + Xv * s * 1.6, e, 0.34)


def shin(p):
    d = (ANKLE - KNEE).normalized()
    drum(p, KNEE, 3.75, 2.55)
    bones(p, KNEE, ANKLE + V((0, 0, 0.4)), 1.55)
    shell_guard(p)
    core(p, (0, 2.3, -2.6), (0, -0.3, -16.8), [1.2, 1.9, 2.2, 2.6, 2.8, 2.3], cage=False)
    # The lantern tiers, wider toward the ground, with light between them.
    for y, z, wx, wy in ((2.5, -4.7, 3.3, 2.9), (1.7, -8.3, 3.8, 3.3), (0.7, -11.9, 4.7, 3.9), (0.0, -15.6, 5.55, 4.6)):
        tier(p, (0, y, z), (0, 0.2, 1), wx, wy, 2.9)
        for s in (-1, 1):
            turned(p, "Detail", (s * 1.2, y - 0.4, z - 2.1), (s * 1.2, y + 0.1, z - 1.3), [(0, 0.75), (1, 0.75)], 6, 14)

    # The calf: two long leaves, with the ram between them.
    for s in (-1, 1):
        leaf = Blade([(s * 1.9, -2.6, -2.4), (s * 2.6, -3.7, -7.0), (s * 3.3, -4.6, -13.0), (s * 3.6, -4.9, -19.2)], [0.45, 1.3, 1.9, 2.1], -Yv, [0.4, 1.0, 1.4, 1.5], 0.65, 0.8)
        petal(p, leaf, ribs=(0.3, 0.6, 0.84))
        gem(p, leaf.at(0.3, 0, 0.5), leaf.normal(0.3, 0), 0.65)
        leaf.studs(p, (0.16, 0.45, 0.62, 0.8), (-0.72, 0.72), 0.28)
        leaf.vent(p, 0.55, 0.0, 3, 0.22, 0.055, 0.55)
        for t in (0.4, 0.78):
            rod(p, KNEE.lerp(ANKLE, 1 - t * 0.9) + Xv * s * 1.6, leaf.at(t, -0.1 * s, -0.6), 0.42)
    lug(p, (-2.2, -3.4, -5.0), (2.2, -3.4, -5.0), 0.75)
    ram(p, (0, -3.7, -5.0), (0, -5.0, -16.4), 0.95)
    lug(p, (-2.2, -5.0, -16.4), (2.2, -5.0, -16.4), 0.75)
    rod(p, (0, -5.0, -16.4), ANKLE + V((0, -0.4, 0.4)), 0.7)
    for s in (-1, 1):
        hose(p, [KNEE + V((s * 2.4, -2.2, -1.6)), V((s * 2.5, -2.6, -8.0)), V((s * 2.2, -4.0, -13.0)), ANKLE + V((s * 1.8, -1.9, 0.8))], 0.3)


# ---------------------------------------------------------------- foot


def foot(p):
    drum(p, ANKLE + V((0, 0, -0.7)), 2.62, 1.9)
    core(p, (0, -2.4, -21.0), (0, 1.8, -22.6), [1.2, 1.8, 1.0], cage=False)
    for s in (-1, 1):
        f = face((s * 2.9, -1.6, -21.4), (0, -s, 0), Z, (s, 0, 0))
        p.main.slab("Secondary", f, [(-2.4, -1.4), (-0.6, -2.0), (1.9, -1.2), (1.2, 1.4), (-0.9, 1.7)], 0.65, 0.18)
        gem(p, (s * 3.55, -1.6, -21.5), (s, 0, 0), 0.6)
        toe(p, (s * 1.8, -0.6, -21.9), (s * 3.55, 2.9, -22.4), (s * 4.3, 5.6, -23.7), 1.55)
    toe(p, (0, -2.4, -22.1), (0, -5.0, -22.5), (0, -6.4, -23.8), 1.6)
    # The instep: a small shell of gold between the toes, over the ankle.
    instep = Blade([(0, -0.6, -19.0), (0, 1.8, -20.4), (0, 3.6, -22.4)], [2.4, 2.1, 1.0], (0, 0.7, 0.75), [0.5, 0.6, 0.3], 0.55, 0.8, 6)
    instep.sheet(p.main, "Primary", keel=0.25)
    instep.rim(p, r=0.3)
    gem(p, instep.at(0.55, 0, 0.3), instep.normal(0.55, 0), 0.65)
    sole(p, ((1.0, 2.4), (-2.0, 2.2)), 2.4, -24.1)
    for s in (-1, 1):
        for y, x in ((4.6, 4.0), (1.8, 3.0)):
            f = face((s * x, y, -24.9), X, Y, Z)
            p.far.slab("Hardware", f, box(-1.0, -0.9, 1.0, 0.9, 0.4), 0.9, 0.15)
        rod(p, ANKLE + V((s * 1.6, 0, -0.8)), (s * 2.6, 1.8, -22.2), 0.45)


def make(name, paints, mesh_map, thigh_, shin_, foot_):
    b = Remake(name, (12, 16, 50), paints, mesh_map)
    b.shine = dict(Primary=(0.1, 0.45), Secondary=(0.8, 0.35), Accent=(0.9, 0.28), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    for node, build_ in (("thigh", thigh_), ("shin", shin_), ("foot", foot_)):
        build_(Piece(b, node))
    return b


def build():
    return make("GodLeg", PAINTS, MESHES, thigh, shin, foot)
