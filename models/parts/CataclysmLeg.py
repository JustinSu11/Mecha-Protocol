"""Quake Leg: a mech leg of dusty concrete blocks, split by ocher light and held together by steel.

The bent two-legged shape follows the legs of Phantom Brigade (https://store.steampowered.com/app/553540), MechWarrior 5
(https://store.steampowered.com/app/784080) and MechWarrior Online (https://store.steampowered.com/app/342200).
y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1), ankle (0,-2.6,-18), sole z = -25.

The helpers at the top are shared with CataclysmLeg2 and CataclysmLeg3."""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#97907f",  # dusty concrete
    Secondary="#514a42",  # dark, broken concrete
    Accent="#c08a24",  # ocher steel
    Hardware="#17181c",
    Detail="#8b929a",
    Glow="#e08a0a",
)
GLOW = "#e08a0a"
PLAIN = 8800

V = Vector
Xv, Yv, Zv = V(X), V(Y), V(Z)
HIP, KNEE, ANKLE = V((0, -1.6, 19.4)), V((0, 2.6, 1.0)), V((0, -2.6, -18.0))


def veins(steps, size=0.42):
    """How a lit core looks by day: clouds of darker and brighter light."""
    def shade(point):
        q = Vector(point)
        return steps, 0.45 + 0.55 * noise.noise(q * size) + 0.45 * noise.noise(q * size * 2.6 + Vector((3.1, 1.7, 5.2)))

    return shade


OCHER = [(0.3, 0.12, 0.0), (0.6, 0.27, 0.0), (0.88, 0.5, 0.02), (1.0, 0.72, 0.1), (1.0, 0.88, 0.45)]
SHADES = {f"Glow.{cap}": lit(GLOW, veins(OCHER)) for cap in ("Thigh", "Shin", "Foot")}


# ---------------------------------------------------------------- shared helpers
# Every piece gets a node `p` with p.far (clean shapes that the far model keeps) and p.trim (only close up).


def panel(p, ch, pts, out, depth, chamfer=0.18):
    """A thick plate through points that lie on one plane, raised along `out`."""
    out = V(out).normalized()
    pts = [V(q) for q in pts]
    o = sum(pts, V()) / len(pts)
    u = out.orthogonal().normalized()
    w = out.cross(u)
    flat = [((q - o).dot(u), (q - o).dot(w)) for q in pts]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(flat, flat[1:] + flat[:1])) < 0:
        flat = flat[::-1]
    place = Matrix((( u.x, w.x, out.x, o.x), (u.y, w.y, out.y, o.y), (u.z, w.z, out.z, o.z), (0, 0, 0, 1)))
    p.slab(ch, place, flat, depth, chamfer)


def tile(p, ch, pts, out, depth, bevel=0.2):
    """A raised step with sloped edges, from very few triangles, so that the far model has it too."""
    out = V(out).normalized()
    pts = [V(q) for q in pts]
    o = sum(pts, V()) / len(pts)
    if sum((a - o).cross(b - o).dot(out) for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
        pts = pts[::-1]
    top = [q + (o - q).normalized() * bevel + out * depth for q in pts]
    p.far.loft(ch, FLAT, [[tuple(q) for q in pts], [tuple(q) for q in top]])


def stud(p, at, way, r=0.3, ch="Detail"):
    """A bolt head on a washer, only close up."""
    at, way = V(at), V(way).normalized()
    spun(p.trim, ch, at - way * 0.15, at + way * r * 0.35, [(0, r * 1.4), (1, r * 1.3)], 12)
    spun(p.trim, ch, at + way * r * 0.2, at + way * r * 1.15, [(0, r), (0.7, r), (1, r * 0.6)], 6)


def rod(p, a, b, r, ch="Detail", every=2.6):
    """A rod with a nut at each end and collars along it."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    long = (b - a).length
    spun(p.far, ch, a, b, [(0, r), (1, r)], 5)
    for e, s in ((a, 1), (b, -1)):
        if r > 0.45:
            spun(p.far, "Hardware", e - d * s * 0.15, e + d * s * r * 1.8, [(0, r * 1.7), (1, r * 1.5)], 6)
        spun(p.trim, "Hardware", e - d * s * 0.2, e + d * s * r * 2.4, [(0, r * 1.5), (0.2, r * 1.9), (0.8, r * 1.9), (1, r * 1.3)], 12)
    n = int(long / every)
    for i in range(n):
        c = a + d * long * (i + 1) / (n + 1)
        spun(p.trim, "Hardware", c - d * 0.3, c + d * 0.3, [(0, r * 1.15), (0.2, r * 1.5), (0.8, r * 1.5), (1, r * 1.15)], 12)


def ring_at(p, c, d, r, half=0.45, ch="Accent", bolts=0):
    """A clamp ring around something that runs along d."""
    c, d = V(c), V(d).normalized()
    spun(p.far, ch, c - d * half, c + d * half, [(0, r * 0.9), (0.2, r), (0.8, r), (1, r * 0.9)], 8)
    u = d.orthogonal().normalized()
    w = d.cross(u)
    for i in range(bolts):
        a = TAU * (i + 0.5) / bolts
        e = u * math.cos(a) + w * math.sin(a)
        stud(p, c + e * r * 0.93, e, 0.22)


def ram(p, a, b, r, ch="Accent"):
    """A hydraulic ram: a black barrel with a painted gland, a steel rod, and an eye with a pin at both ends."""
    a, b = V(a), V(b)
    d = b - a
    spun(p.far, "Hardware", a, a + d * 0.58, [(0, r * 0.8), (0.06, r), (0.94, r), (1, r * 0.8)], 7)
    spun(p.far, ch, a + d * 0.5, a + d * 0.62, [(0, r * 1.15), (0.2, r * 1.28), (0.8, r * 1.28), (1, r * 1.1)], 8)
    spun(p.far, "Detail", a + d * 0.58, b, [(0, r * 0.62), (1, r * 0.62)], 6)
    for t in (0.1, 0.3):
        spun(p.trim, "Detail", a + d * (t - 0.02), a + d * (t + 0.02), [(0, r), (0.5, r * 1.18), (1, r)], 14)
    spun(p.trim, "Detail", a + d * 0.82, a + d * 0.88, [(0, r * 0.6), (0.2, r * 0.9), (0.8, r * 0.9), (1, r * 0.6)], 14)
    for e in (a, b):
        spun(p.far, "Hardware", e - Xv * r * 1.2, e + Xv * r * 1.2, [(0, r), (1, r)], 6)
        for s in (-1, 1):
            spun(p.trim, "Detail", e + Xv * s * r * 1.1, e + Xv * s * r * 1.45, [(0, r * 0.5), (1, r * 0.35)], 6)


def pin(p, z, y, half, r, ch="Hardware"):
    """A cross pin with a cap on both ends."""
    spun(p.far, ch, (-half, y, z), (half, y, z), [(0, r * 0.75), (0.06, r), (0.94, r), (1, r * 0.75)], 8)
    for s in (-1, 1):
        spun(p.trim, "Accent", (s * (half - 0.2), y, z), (s * (half + 0.2), y, z), [(0, r * 0.7), (0.6, r * 0.7), (1, r * 0.45)], 16)
        stud(p, (s * (half + 0.15), y, z), (s, 0, 0), r * 0.3)


def hose(p, pts, r, ch="Hardware", every=3.0):
    path = pipe(p.far, ch, pts, r, 4, 2)
    far = 0.0
    last = 0.0
    for a, b in zip(path, path[1:]):
        far += (b - a).length
        if far - last > 0.55:
            last = far
            d = (b - a).normalized()
            spun(p.trim, ch, b - d * 0.16, b + d * 0.16, [(0, r * 1.02), (0.5, r * 1.32), (1, r * 1.02)], 10)
    far, last = 0.0, 0.0
    for a, b in zip(path, path[1:]):
        far += (b - a).length
        if far - last > every:
            last = far
            d = (b - a).normalized()
            spun(p.far, "Detail", b - d * 0.3, b + d * 0.3, [(0, r * 1.5), (1, r * 1.5)], 5)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        d = (n - e).normalized()
        fitting(p.trim, e - d * 0.1, d, r, "Accent")


def drum(p, at, r, half, eye=True):
    """A joint: a dark ribbed barrel with painted flanges, bolts and a lit eye on each end."""
    at = V(at)
    low = [(0, r * 0.7), (0.06, r * 0.96), (0.2, r * 0.96), (0.24, r * 0.8), (0.76, r * 0.8), (0.8, r * 0.96), (0.94, r * 0.96), (1, r * 0.7)]
    spun(p.far, "Hardware", at - Xv * half, at + Xv * half, low, 12)
    for t in (0.13, 0.31, 0.64, 0.69, 0.87):
        spun(p.trim, "Hardware", at + Xv * half * (2 * t - 1.04), at + Xv * half * (2 * t - 0.96), [(0, r * 0.8), (0.3, r * 1.0), (0.7, r * 1.0), (1, r * 0.8)], 32)
    for t in (0.375, 0.625):
        spun(p.trim, "Accent", at + Xv * half * (2 * t - 1.05), at + Xv * half * (2 * t - 0.95), [(0, r * 0.85), (0.2, r * 0.98), (0.8, r * 0.98), (1, r * 0.85)], 32)
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        e = V((0, math.cos(a), math.sin(a)))
        for x in (-0.74, 0.74):
            stud(p, at + Xv * half * x + e * r * 0.93, e, 0.22)
    for s in (-1, 1):
        e = at + Xv * s * half
        spun(p.far, "Accent", e - Xv * s * 0.2, e + Xv * s * 0.4, [(0, r * 0.84), (0.6, r * 0.84), (1, r * 0.7)], 12)
        boltring(p.trim, e + Xv * s * 0.38, Yv, Zv * s, r * 0.66, 8, r * 0.085, 0.2, "Detail")
        spun(p.far, "Hardware", e + Xv * s * 0.3, e + Xv * s * 0.7, [(0, r * 0.47), (1, r * 0.42)], 8)
        if eye:
            spun(p.far, "Glow", e + Xv * s * 0.6, e + Xv * s * 0.95, [(0, r * 0.26), (1, r * 0.14)], 8)
            for i in range(3):
                a = TAU * i / 3 + 0.5
                c = e + Xv * s * 0.85
                f = V((0, math.cos(a), math.sin(a)))
                pipe(p.trim, "Detail", [c + f * r * 0.42 - Xv * s * 0.2, c + f * r * 0.34 + Xv * s * 0.2, c + f * r * 0.1 + Xv * s * 0.22], 0.14, 6, 3)


def core(p, pts, radii, seed, sides=9):
    """The light inside: a faceted crystal along a path."""
    pts = [V(q) for q in pts]
    rnd = random.Random(seed)
    rings = []
    for i, c in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        w = d.cross(Xv).normalized()
        u = w.cross(d)
        rx, ry = radii[i]
        row = []
        for j in range(sides):
            a = TAU * (j + 0.5 * (i % 2)) / sides
            q = rnd.uniform(0.85, 1.12)
            row.append(tuple(c + u * math.cos(a) * rx * q + w * math.sin(a) * ry * q))
        rings.append(row)
    p.far.loft("Glow", FLAT, rings)


def rock(p, at, size, seed, ch="Primary", lit_side=None):
    """A loose broken piece that circles the leg, with light on its broken side."""
    at = V(at)
    rnd = random.Random(seed)
    spin = Matrix.Rotation(rnd.uniform(-0.6, 0.6), 4, "X") @ Matrix.Rotation(rnd.uniform(-0.6, 0.6), 4, "Y") @ Matrix.Rotation(rnd.uniform(0, 6), 4, "Z")
    sx, sy, sz = size
    rings = []
    for z, k in ((-1, 0.3), (-0.2, 1.1), (1, 0.55)):
        row = []
        for j in range(5):
            a = TAU * j / 5 + z * 0.3
            q = k * rnd.uniform(0.65, 1.3)
            row.append(tuple(at + spin @ V((math.cos(a) * sx * q, math.sin(a) * sy * q, z * sz * rnd.uniform(0.85, 1.1)))))
        rings.append(row)
    p.far.loft(ch, FLAT, rings)
    inward = V((-at.x, -at.y * 0.6, 0)).normalized() if lit_side is None else V(lit_side).normalized()
    u = inward.orthogonal().normalized()
    w = inward.cross(u)
    c = at + inward * min(sx, sy) * 0.62
    s = min(size) * 0.8
    shape = [(-s, -0.25 * s), (-0.1 * s, -0.7 * s), (0.9 * s, -0.1 * s), (0.25 * s, 0.75 * s), (-0.55 * s, 0.5 * s)]
    panel(p.far, "Glow", [c + u * a + w * b for a, b in shape], inward, min(sx, sy) * 0.45, 0.08)


def claw(p, ch, pts, radii, sides=5, smooth=2):
    """A tapering horn: lean far away, round close up."""
    def thick(k):
        def at(t):
            x = t * (len(radii) - 1)
            i = min(int(x), len(radii) - 2)
            return (radii[i] + (radii[i + 1] - radii[i]) * (x - i)) * k
        return at

    pipe(p.far, ch, pts, thick(0.96), sides, smooth)
    pipe(p.trim, ch, pts, thick(1.02), 10, 5)


def studs_of_all(p, at, way):
    """One tiny bolt of each color, hidden in a joint: a mesh with only kept and close-up faces would keep torn close-up ones."""
    for i, ch in enumerate(("Primary", "Secondary", "Accent", "Detail", "Glow")):
        a = TAU * i / 5
        p.bolt(face(V(at) + V((0, math.cos(a) * 0.4, math.sin(a) * 0.4)), Y, Z, way), 0, 0, 0, 0.12, ch)


def turntable(p):
    """The mount on top: a dark ring and a painted collar with bolts."""
    spun(p.far, "Hardware", (0, 0, 24.7), (0, 0, 23.4), [(0, 4.3), (0.15, 4.75), (0.8, 4.75), (1, 4.2)], 14)
    spun(p.far, "Accent", (0, 0, 24.6), (0, 0, 25), [(0, 1.5), (1, 1.2)], 8)
    pipe(p.trim, "Detail", [(math.cos(TAU * i / 24) * 3.5, math.sin(TAU * i / 24) * 3.5, 24.72) for i in range(25)], 0.24, 8, 1)
    for i in range(6):
        e = V((math.cos(TAU * i / 6), math.sin(TAU * i / 6), 0))
        p.trim.slab("Detail", face(e * 2.35 + Zv * 24.66, e, Zv.cross(e), Zv), box(-1.0, -0.36, 1.0, 0.36, 0.15), 0.3, 0.08)
        stud(p, e * 3.5 + Zv * 24.85, Zv, 0.14)
        stud(p, V((-e.y, e.x, 0)) * 2.4 + e * 0.6 + Zv * 24.7, Zv, 0.22)
    spun(p.far, "Accent", (0, 0, 23.5), (0, 0, 22.6), [(0, 4.45), (0.6, 4.45), (1, 3.7)], 14)
    for i in range(14):
        a = TAU * (i + 0.5) / 14
        e = V((math.cos(a), math.sin(a), 0))
        stud(p, e * 4.7 + Zv * 24.2, e, 0.36)
    for i in range(10):
        a = TAU * i / 10
        e = V((math.cos(a), math.sin(a), 0))
        p.trim.slab("Detail", face(e * 4.25 + Zv * 23.0, (-e.y, e.x, 0), Z, e), box(-0.45, -0.28, 0.45, 0.28, 0.1), 0.3, 0.08)


def assemble(name, paints, thigh, shin, foot):
    meshes = {}
    for node, cap in (("thigh", "Thigh"), ("shin", "Shin"), ("foot", "Foot")):
        for channel, holds in (("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Accent",)),
                               ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",))):
            meshes[f"{channel}.{cap}"] = [(node, holds), (f"keep{node}", holds), (f"trim{node}", holds)]
    b = Remake(name, (12, 16, 50), paints, meshes)
    b.shine = dict(Primary=(0.1, 0.6), Secondary=(0.2, 0.55), Accent=(0.8, 0.32), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    for node, make, spot in (("thigh", thigh, (4.95, -1.6, 19.4)), ("shin", shin, (4.0, 2.6, 1.0)), ("foot", foot, (3.0, -2.6, -18.9))):
        p = b.node(node, soft=0.07)
        p.far = b.node(f"keep{node}", soft=0)
        p.trim = b.node(f"trim{node}", soft=0, ornament=True)
        make(p)
        studs_of_all(p, spot, (1, 0, 0))
    return b


# ---------------------------------------------------------------- Quake Leg


def crack(z0, z1, x0, x1, n, seed, jag=0.7):
    """A jagged line from (x0, z0) up to (x1, z1), as (x, z) points."""
    rnd = random.Random(seed)
    out = []
    for i in range(n + 1):
        t = i / n
        k = 0 if i in (0, n) else (1 if i % 2 else -1) * jag * rnd.uniform(0.6, 1.2)
        out.append((x0 + (x1 - x0) * t + k, z0 + (z1 - z0) * t))
    return out


def block(p, z0, z1, w0, w1, yb, yf, seed, lean=0.0):
    """One concrete block: a lit heart, and thick broken slabs on every side that leave jagged gaps to it.

    w0 and w1 are the half widths at the bottom and top, `lean` moves the top forward."""
    h = z1 - z0

    def w(z):
        return w0 + (w1 - w0) * (z - z0) / h

    def dy(z):
        return lean * ((z - z0) / h - 0.5)

    # The heart: light inside, set well back behind the slabs.
    rings = []
    for z in (z0 + 0.45, z1 - 0.45):
        a, f, c = w(z) - 1.0, yf - 1.05 + dy(z), yb + 1.05 + dy(z)
        rings.append([(-a, c, z), (a, c, z), (a, f, z), (-a, f, z)])
    p.far.loft("Glow", FLAT, rings)
    # Front: two halves of one slab.
    line = crack(z0, z1, -w(z0) * 0.12, w(z1) * 0.22, 5, seed, 0.75)
    p.far.loft("Glow", FLAT, [[(x - 0.68, yf - 1.3 + dy(z), z), (x + 0.68, yf - 1.3 + dy(z), z), (x + 0.68, yf - 0.34 + dy(z), z),
                                (x - 0.68, yf - 0.34 + dy(z), z)] for x, z in line])

    def front(x0, x1, z0_, z1_, lift=-0.2):
        return [(x, yf + lift + dy(z), z) for x, z in ((x0, z0_), (x1, z0_), (x1, z1_), (x0, z1_))]

    for s in (-1, 1):
        edge = [(x + s * 0.62, z) for x, z in line]
        if h > 6:  # a dark rib across the half, and a second step of concrete in the bare quarter
            zr = z0 + h * (0.47 if s < 0 else 0.53)
            tile(p, "Hardware", front(s * 0.9, s * (w(zr) - 0.3), zr - 0.28, zr + 0.28), (0, 1, 0), 0.5, 0.1)
            zq, xq = z0 + h * (0.23 if s < 0 else 0.77), s * w(z0) * 0.57
            tile(p, "Primary", front(xq - w(zq) * 0.29, xq + w(zq) * 0.29, zq - h * 0.14, zq + h * 0.14), (0, 1, 0), 0.68, 0.3)
            tile(p, "Secondary", front(xq - w(zq) * 0.17, xq + w(zq) * 0.17, zq - h * 0.055, zq + h * 0.055, 0.34), (0, 1, 0), 0.4, 0.12)
        else:
            zq, xq = z0 + h * (0.66 if s < 0 else 0.34), s * w(z0) * 0.55
            tile(p, "Secondary", front(xq - 1.0, xq + 1.0, zq - 0.75, zq + 0.75), (0, 1, 0), 0.55, 0.2)
        pts = edge + [(s * (w(z1) - 0.5), z1), (s * w(z1), z1 - 0.6), (s * w(z0), z0 + 0.7), (s * (w(z0) - 0.6), z0)]
        panel(p, "Primary", [(x, yf - 1.2 + dy(z), z) for x, z in pts], (0, h, -lean), 1.2 if s < 0 else 1.05, 0.22)
        # A second, smaller layer of broken skin with bolts.
        zm = z0 + h * (0.68 if s < 0 else 0.3)
        xm = s * w(zm) * 0.6
        if h > 6:
            patch = [(xm - 1.4, zm - 1.1), (xm + 0.8, zm - 1.35), (xm + 1.4, zm + 0.2), (xm + 0.3, zm + 1.3), (xm - 1.3, zm + 0.9)]
            patch = [(x, zm + (z - zm) * min(1, h / 7)) for x, z in patch]
            panel(p.far, "Secondary", [(x, yf - 0.15 + dy(z), z) for x, z in patch], (0, h, -lean), 0.42 if s < 0 else 0.55, 0.14)
            for x, z in ((xm - 0.6, zm - 0.4), (xm + 0.55, zm + 0.4)):
                stud(p, (x, yf + 0.38 + dy(z), z), (0, 1, 0), 0.26)
        for x, z in ((s * (w(z1) - 1.0), z1 - 0.8), (s * (w(z0) - 1.0), z0 + 0.8)):
            stud(p, (x, yf + dy(z) - 0.02, z), (0, 1, 0), 0.34)
        # Fine cracks.
        pipe(p.trim, "Hardware", [(s * w(zm) * 0.95, yf + dy(zm) - 0.05, zm - 0.2), (s * w(zm) * 0.7, yf + dy(zm) - 0.04, zm - 1.5), (s * w(zm) * 0.75, yf + dy(zm) - 0.04, zm - 2.2)], 0.13, 5, 1)
    # Rebar across the crack.
    for k, t in enumerate((0.3, 0.72)):
        z = z0 + h * t
        x = line[int(t * 5)][0] * 0.5 + line[int(t * 5) + 1][0] * 0.5
        rod(p, (x - 1.3, yf - 0.25 + dy(z), z + 0.3 - 0.6 * k), (x + 1.3, yf - 0.25 + dy(z), z - 0.3 + 0.6 * k), 0.24, "Hardware")
    # Flanks: an upper and a lower piece with a slanted break between them.
    for s in (-1, 1):
        za = z0 + h * (0.34 if s < 0 else 0.6)
        zb = z0 + h * (0.62 if s < 0 else 0.36)
        mid = [(yb, za), (yb + (yf - yb) * 0.33, za + (zb - za) * 0.33 + 0.55), (yb + (yf - yb) * 0.62, za + (zb - za) * 0.62 - 0.55), (yf - 1.2, zb)]
        for up in (True, False):
            d = 0.36 if up else -0.36
            z_end = z1 if up else z0
            pts = [(y, z + d) for y, z in mid] + [(yf - 1.2, z_end - (0.3 if up else -0.3)), (yf - 1.9, z_end), (yb + 0.8, z_end), (yb, z_end - (0.8 if up else -0.8))]
            panel(p, "Primary", [(s * (w(z) - 1.05), y + dy(z), z) for y, z in pts], (s * h, 0, -s * (w1 - w0)), 1.05, 0.2)
        # A dark hatch with bolts, and an ocher staple over the break.
        for zc, yc in ((z0 + h * 0.82, yb + (yf - yb) * 0.4),):
            panel(p.far, "Secondary", [(s * (w(zc) - 0.1), yc + a + dy(zc), zc + b) for a, b in ((-1.4, -0.55), (1.0, -0.7), (1.45, 0.3), (0.5, 0.65), (-1.2, 0.5))], (s, 0, 0), 0.34, 0.12)
            for a in (-0.8, 0.7):
                stud(p, (s * (w(zc) + 0.22), yc + a + dy(zc), zc), (s, 0, 0), 0.26)
        if h > 6:  # an inspection port and a bolted strip fill the big flank

            def side(y0, y1, za_, zb_, lift=-0.12):
                return [(s * (w(z) + lift), y + dy(z), z) for y, z in ((y0, za_), (y1, za_), (y1, zb_), (y0, zb_))]

            y1 = yb + (yf - yb) * 0.6
            tile(p, "Primary", side(y1, y1 + 2.7, z0 + h * 0.66, z0 + h * 0.94), (s, 0, 0), 0.6, 0.28)
            tile(p, "Secondary", side(y1 + 0.55, y1 + 2.15, z0 + h * 0.74, z0 + h * 0.86, 0.34), (s, 0, 0), 0.36, 0.12)
            tile(p, "Secondary", side(yf - 2.3, yf - 1.45, z0 + h * 0.08, z0 + h * 0.34), (s, 0, 0), 0.45, 0.14)
            tile(p, "Primary", side(yb + 0.6, yb + 2.4, z0 + h * 0.52, z0 + h * 0.7), (s, 0, 0), 0.55, 0.25)
            if s > 0:
                tile(p, "Secondary", side(y1 + 0.2, y1 + 2.4, z0 + h * 0.47, z0 + h * 0.6), (s, 0, 0), 0.45, 0.16)
            zc, yc = z0 + h * (0.17 if s > 0 else 0.2), yb + (yf - yb) * 0.66
            spun(p.far, "Hardware", (s * (w(zc) - 0.3), yc + dy(zc), zc), (s * (w(zc) + 0.3), yc + dy(zc), zc), [(0, 1.0), (1, 0.95)], 8)
            boltring(p.trim, (s * (w(zc) + 0.3), yc + dy(zc), zc), Yv, Zv * s, 0.68, 6, 0.09, 0.0, "Detail")
            zc, yc = z0 + h * 0.3, yb + (yf - yb) * 0.2
            panel(p.far, "Secondary", [(s * (w(zc) - 0.1), yc + a + dy(zc), zc + b) for a, b in ((-0.9, -1.7), (0.7, -1.5), (0.9, 1.2), (-0.7, 1.7))], (s, 0, 0), 0.34, 0.12)
            p.trim.vent(face((s * (w(zc) + 0.24), yc + dy(zc), zc), Y, Z, (s, 0, 0)), 1.0, 2.0, 4, "Hardware")
        zc = (za + zb) / 2
        yc = yb + (yf - yb) * 0.46
        panel(p.far, "Accent", [(s * (w(zc) - 0.15), yc + a + dy(zc), zc + b) for a, b in ((-0.45, -1.3), (0.45, -1.3), (0.45, 1.3), (-0.45, 1.3))], (s, 0, 0), 0.42, 0.12)
        for b_ in (-0.9, 0.9):
            stud(p, (s * (w(zc) + 0.25), yc + dy(zc), zc + b_), (s, 0, 0), 0.3)
    # Back: two plates with a lit break between them, a vent and a clamp.
    line = crack(-1, 1, 0, 0, 5, seed + 3, 1.0)
    zm = z0 + h * 0.5
    for up in (True, False):
        d = 0.36 if up else -0.36
        z_end = z1 if up else z0
        aw = w(z_end) - 0.5
        pts = [(x / 1.0 * (w(zm) - 0.2), zm + (k * 0 + (x and 0)) + d) for k, (x, _) in enumerate(())]
        pts = [(-(w(zm) - 0.2) + 2 * (w(zm) - 0.2) * i / 5, zm + d + (0 if i in (0, 5) else (0.45 if i % 2 else -0.45))) for i in range(6)]
        pts += [(aw, z_end - (0.6 if up else -0.6)), (aw - 0.6, z_end), (-aw + 0.6, z_end), (-aw, z_end - (0.6 if up else -0.6))]
        panel(p, "Primary", [(x, yb + 1.05 + dy(z), z) for x, z in pts], (0, -h, lean), 1.05, 0.2)
        zc = z0 + h * (0.78 if up else 0.2)
        for s in (-1, 1):
            stud(p, (s * (w(zc) - 1.2), yb + dy(zc) - 0.02, zc), (0, -1, 0), 0.34)
        panel(p.far, "Secondary", [(x, yb + 0.1 + dy(zc), zc + b) for x, b in ((-1.7, -0.6), (1.5, -0.75), (1.9, 0.45), (-1.4, 0.7))], (0, -1, 0), 0.42, 0.12)
        p.trim.vent(face((0, yb - 0.3 + dy(zc), zc), X, Z, (0, -1, 0)), 1.9, 0.9, 3, "Hardware")
    for s in (-1, 1):
        rod(p, (s * w(zm) * 0.45, yb + 0.35 + dy(zm), zm - 1.2), (s * w(zm) * 0.55, yb + 0.35 + dy(zm), zm + 1.2), 0.22)


def thigh(p):
    turntable(p)
    for s in (-1, 1):
        panel(p.far, "Hardware", [(s * 2.4, y, z) for y, z in ((-2.6, 23.0), (1.4, 23.0), (0.2, 18.2), (-2.6, 18.2))], (s, 0, 0), 1.0, 0.2)
        stud(p, (s * 3.4, -0.6, 21.8), (s, 0, 0), 0.34)
    drum(p, HIP, 3.05, 4.85)
    # The collar block in front of the hip.
    block(p, 14.9, 21.6, 3.8, 3.4, 0.0, 5.0, 11)
    pin(p, 14.7, 2.2, 3.4, 0.7)
    core(p, [(0, 0.6, 16.0), (0, 1.4, 13.0), (0, 2.0, 5.0), (0, 2.4, 2.6)], [(1.0, 1.0), (2.0, 1.8), (1.8, 1.6), (0.9, 0.9)], 4)
    # The great block that hangs over the knee.
    block(p, 5.2, 14.3, 4.9, 5.4, -3.0, 7.2, 23, -0.8)
    for x in (-3.0, 3.0):
        ring_at(p, (x, 2.0, 14.6), (0, 0, 1), 0.9, 0.5, "Accent", 6)
    # Femur beams and hoses down to the knee.
    for s in (-1, 1):
        rod(p, (s * 2.7, 0.6, 16.4), (s * 2.7, 2.2, 1.6), 0.62, "Hardware", 2.2)
        hose(p, [(s * 2.0, -3.2, 17.4), (s * 3.6, -4.6, 11.0), (s * 3.4, -3.6, 5.0), (s * 2.2, 0.2, 2.2)], 0.36)
    for y, z in ((1.9, 4.2),):
        pin(p, z, y, 3.4, 0.6)
    # The ram behind the thigh, between a bracket on the hip and a lug above the knee.
    panel(p.far, "Accent", [(x, -3.1, z) for x, z in ((-2.3, 17.6), (2.3, 17.6), (2.3, 20.0), (-2.3, 20.0))], (0, -1, 0), 1.6, 0.4)
    panel(p.far, "Hardware", [(x, -2.6, z) for x, z in ((-2.2, 5.6), (2.2, 5.6), (2.2, 8.0), (-2.2, 8.0))], (0, -1, 0), 2.0, 0.4)
    for s in (-1, 1):
        ram(p, (s * 1.35, -5.3, 18.6), (s * 1.35, -5.0, 6.8), 0.95)
        stud(p, (s * 1.3, -4.75, 19.5), (0, -1, 0), 0.34)
    # Broken pieces that circle the thigh.
    rock(p, (-4.0, 6.7, 19.6), (1.2, 1.0, 1.9), 1)
    rock(p, (4.2, -6.0, 13.6), (1.2, 1.4, 2.1), 2, "Secondary")
    rock(p, (-4.2, -6.2, 8.2), (1.15, 1.3, 1.6), 3)
    rock(p, (1.6, -6.5, 2.6), (1.4, 0.9, 1.0), 4)
    rock(p, (4.4, 4.8, 2.4), (1.0, 1.2, 1.1), 5, "Secondary")


def shin(p):
    drum(p, KNEE, 2.9, 4.3)
    core(p, [(0, 2.4, -1.0), (0, 1.4, -5.6), (0, 0.4, -10.4), (0, -1.0, -15.6), (0, -2.2, -17.2)], [(1.2, 1.2), (2.6, 2.4), (3.0, 2.8), (3.2, 3.0), (1.4, 1.4)], 8)
    # The knee guard: a broken wedge of concrete that hangs to a point.
    for s in (-1, 1):
        pts = [(s * 0.35, 4.6), (s * 0.95, 2.0), (s * 0.15, 0.4), (s * 0.75, -1.6), (s * 0.2, -4.6), (s * 1.5, -3.6), (s * 3.3, 0.6), (s * 2.9, 3.6), (s * 1.9, 4.8)]
        panel(p, "Primary", [(x, 5.55 - (z - 1) ** 2 * 0.03, z) if False else (x, 5.4, z) for x, z in pts], (0, 1, 0), 1.15 if s < 0 else 0.95, 0.24)
        stud(p, (s * 2.2, 6.55 if s < 0 else 6.35, 2.9), (0, 1, 0), 0.36)
        stud(p, (s * 2.1, 6.55 if s < 0 else 6.35, -0.4), (0, 1, 0), 0.36)
        rod(p, (s * 2.6, 2.8, 2.6), (s * 2.0, 5.6, 2.2), 0.5, "Hardware")
    core(p, [(0, 5.2, 3.8), (0, 5.5, 0.6), (0, 5.3, -3.2)], [(0.7, 0.35), (1.5, 0.5), (0.45, 0.3)], 3, 6)
    rod(p, (-1.6, 5.9, 1.4), (1.6, 5.9, 0.8), 0.24)
    # Three blocks, each wider than the one above, with light in the joints between.
    for i, (top, w, yf, yb) in enumerate(((-3.6, 3.8, 5.5, -3.0), (-8.3, 4.5, 4.7, -3.8), (-13.0, 5.15, 3.9, -4.4))):
        block(p, top - 4.1, top, w + 0.3, w - 0.2, yb, yf, 40 + i * 7, -0.7)
    # Tie beams that carry the blocks past each other.
    for s in (-1, 1):
        rod(p, (s * 3.0, 1.6, -1.0), (s * 3.3, 0.2, -16.6), 0.6, "Hardware", 2.2)
    # The ram behind the shin.
    panel(p.far, "Accent", [(x, -2.6, z) for x, z in ((-2.0, -5.8), (2.0, -5.8), (2.0, -2.6), (-2.0, -2.6))], (0, -1, 0), 2.0, 0.4)
    panel(p.far, "Hardware", [(x, -3.8, z) for x, z in ((-2.0, -17.0), (2.0, -17.0), (2.0, -15.0), (-2.0, -15.0))], (0, -1, 0), 2.4, 0.4)
    for s in (-1, 1):
        ram(p, (s * 1.25, -5.2, -3.6), (s * 1.25, -6.3, -16.0), 0.85)
        hose(p, [(s * 3.0, -1.4, -0.6), (s * 3.9, -4.8, -4.8), (s * 3.6, -5.4, -11.0), (s * 2.0, -4.6, -16.2)], 0.34)
    rock(p, (-4.4, -5.8, 0.0), (0.9, 1.2, 1.3), 6)
    rock(p, (4.2, -6.6, -9.0), (1.15, 1.1, 2.0), 7)
    rock(p, (-2.6, 6.9, -8.6), (1.3, 0.9, 1.3), 8, "Secondary")
    rock(p, (3.4, 6.4, -14.2), (1.2, 1.0, 1.2), 9)
    rock(p, (-4.3, -6.2, -13.4), (1.1, 1.1, 1.0), 10, "Secondary")


def foot(p):
    drum(p, ANKLE + V((0, 0, -0.9)), 2.1, 3.5)
    # A short neck under the ankle.
    spun(p.far, "Hardware", (0, -1.9, -19.6), (0, -0.8, -23.4), [(0, 2.6), (0.5, 3.0), (1, 3.6)], 12)
    core(p, [(0, -0.6, -23.2), (0, 2.6, -22.0), (0, 5.6, -22.9)], [(2.4, 1.0), (1.4, 1.9), (0.6, 0.9)], 12, 8)
    # A heavy hoof, split in front: two broken halves of concrete over a steel sole.
    for s in (-1, 1):
        rings = []
        for y, x0, x1, top in ((-1.4, 0.9, 4.6, -20.6), (1.2, 0.8, 5.0, -19.9), (4.4, 0.75, 5.5, -21.4), (6.9, 0.9, 4.8, -23.0)):
            ring_ = [(s * x0, y, -24.1), (s * x1, y, -24.1), (s * x1, y, top - 1.0), (s * (x1 - 0.9), y, top), (s * (x0 + 0.3), y, top + 0.2), (s * x0, y, top - 0.6)]
            rings.append(ring_ if s > 0 else ring_[::-1])
        p.loft("Primary", FLAT, rings)
        panel(p.far, "Secondary", [(s * x, y, z) for x, y, z in ((2.0, 1.8, -20.1), (4.2, 1.8, -20.1), (4.3, 4.0, -21.15), (3.0, 4.6, -21.45), (1.8, 3.6, -20.9))], (0, 0.45, 1), 0.34, 0.1)
        for x, y, z in ((2.7, 2.4, -19.95), (3.6, 3.8, -20.7)):
            stud(p, (s * x, y, z), (0, 0.45, 1), 0.28)
        rod(p, (s * 5.05, -0.4, -22.6), (s * 5.35, 4.0, -23.2), 0.3)
        # The steel shoe under each half.
        rings = []
        for y, x1 in ((-1.8, 4.9), (4.4, 5.85), (7.4, 4.9)):
            ring_ = [(s * 0.7, y, -25), (s * x1, y, -25), (s * x1, y, -23.95), (s * 0.7, y, -23.95)]
            rings.append(ring_ if s > 0 else ring_[::-1])
        p.far.loft("Hardware", FLAT, rings)
        for y, x in ((-0.4, 5.1), (2.2, 5.45), (4.8, 5.7)):
            stud(p, (s * x, y, -24.45), (s, 0, 0), 0.3)
        panel(p.far, "Accent", [(s * x, y, z) for x, y, z in ((1.1, 7.0, -23.95), (4.5, 7.0, -23.95), (4.0, 7.0, -23.2), (1.3, 7.0, -23.1))], (0, 1, 0), 0.55, 0.12)
    # The heel.
    rings = []
    for y, w, top in ((-7.4, 2.4, -23.0), (-5.6, 3.6, -21.4), (-2.4, 3.4, -20.8)):
        rings.append([(-w, y, -24.1), (w, y, -24.1), (w, y, top - 0.8), (w - 0.8, y, top), (-w + 0.8, y, top), (-w, y, top - 0.8)])
    p.loft("Primary", FLAT, rings)
    p.far.loft("Hardware", FLAT, [[(-w, y, -25), (w, y, -25), (w, y, -23.95), (-w, y, -23.95)] for y, w in ((-7.8, 2.6), (-5.6, 4.0), (-2.0, 3.8))])
    panel(p.far, "Secondary", [(x, y, z) for x, y, z in ((-2.0, -5.5, -21.35), (1.6, -5.5, -21.35), (2.2, -3.2, -20.9), (-1.4, -2.9, -20.85))], (0, -0.2, 1), 0.35, 0.1)
    for s in (-1, 1):
        stud(p, (s * 2.6, -4.6, -21.2), (0, -0.2, 1), 0.3)
        rod(p, (s * 3.0, -1.4, -20.6), (s * 2.6, -2.6, -18.9), 0.4)
        ram(p, (s * 2.2, 3.0, -20.4), (s * 2.2, -1.0, -17.9), 0.5)


def build():
    return assemble("CataclysmLeg", PAINTS, thigh, shin, foot)
