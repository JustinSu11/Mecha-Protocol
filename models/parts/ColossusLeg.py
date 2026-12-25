"""Titan Leg: a fortress of weathered bronze walls and slate keels that stands around a furnace of golden light.

The heavy walls over a narrow frame and the broad pad foot follow the legs of MechWarrior 5 (https://store.steampowered.com/app/784080),
MechWarrior Online (https://store.steampowered.com/app/342200) and Phantom Brigade (https://store.steampowered.com/app/553540).
y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1), ankle (0,-2.6,-18), sole z = -25."""

from kit.remake import *  # noqa: F403
from kit.remake import linear

GRADE = "Colossus"
PAINTS = dict(
    Primary="#7a5430",  # weathered bronze
    Secondary="#46535e",  # slate
    Accent="#b48434",  # dark brass
    Hardware="#17191c",
    Detail="#8b9096",
    Glow="#ffd650",
)
PLAIN = 10500
GLOW = "#ffd650"
V = Vector
Xv, Yv, Zv = V(X), V(Y), V(Z)
HIP, KNEE, ANKLE = V((0, -1.4, 19.6)), V((0, 2.6, 1.0)), V((0, -2.6, -18.0))


def meshes():
    out = {}
    for node, cap in (("thigh", "Thigh"), ("shin", "Shin"), ("foot", "Foot")):
        for channel, holds in (
            ("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Accent",)),
            ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",)),
        ):
            out[f"{channel}.{cap}"] = [(node, holds), (f"keep{node}", holds), (f"trim{node}", holds)] + (
                [("keepmount", holds)] if node == "thigh" else [])
    return out


MESHES = meshes()


def glowing(glow, hot, deep, size=0.5):
    """Soft patches in the light: from a deeper color up to the paint itself, so it stays bright."""
    paint = linear(glow)
    top, low = linear(hot), linear(deep)

    def shade(at, _normal):
        way = min(max(0.55 + 0.8 * noise.noise(V(at) * size) + 0.5 * noise.noise(V(at) * size * 2.6 + V((3.1, 1.7, 5.2))), 0), 1)
        return tuple(min(1, (a + (b - a) * way) / c) if c else 1 for a, b, c in zip(low, top, paint))

    return {f"Glow.{cap}": shade for cap in ("Thigh", "Shin", "Foot")}


SHADES = glowing("#ffd650", "#ffd650", "#f08c10")


# ---------------------------------------------------------------- small pieces (shared by the three legs)


def rivet_(p, at, way, r=0.3, ch="Detail"):
    at, way = V(at), V(way).normalized()
    spun(p.trim, ch, at - way * 0.25, at + way * r, [(0, r), (0.6, r), (0.8, r * 0.75), (1, r * 0.3)], 8)


def bar(p, a, b, r, ch="Hardware", ribs=True):
    """A closed six-sided rod. Close up it wears a collar with a nut at each end and a clamp every 3 studs."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    long = (b - a).length
    spun(p.far, ch, a, b, [(0, r), (1, r)], 6)
    if not ribs:
        return
    for e, s in ((a, 1), (b, -1)):
        spun(p.trim, "Detail", e - d * s * 0.1, e + d * s * r * 1.5, [(0, r * 1.35), (0.2, r * 1.6), (0.8, r * 1.6), (1, r * 1.2)], 10)
    n = int(long / 2.6)
    for i in range(1, n + 1):
        c = a + d * long * i / (n + 1)
        spun(p.trim, "Detail", c - d * 0.3, c + d * 0.3, [(0, r * 1.1), (0.25, r * 1.4), (0.75, r * 1.4), (1, r * 1.1)], 10)


def ram(p, a, b, r, rod=None):
    """A hydraulic ram: barrel with two bands, bright rod, and an eye on both ends."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    long = (b - a).length
    rod = rod or r * 0.62
    spun(p.far, "Hardware", a, a + d * long * 0.6, [(0, r * 0.8), (0.06, r), (0.9, r), (0.91, r * 1.22), (1, r * 1.22)], 8)
    spun(p.far, "Detail", a + d * long * 0.55, b, [(0, rod), (1, rod)], 6)
    for t in (0.14, 0.34):
        c = a + d * long * t
        spun(p.trim, "Accent", c, c + d * 0.6, [(0, r * 1.02), (0.2, r * 1.2), (0.8, r * 1.2), (1, r * 1.02)], 14)
    spun(p.trim, "Detail", a + d * long * 0.8, a + d * long * 0.86, [(0, rod * 1.05), (0.3, rod * 1.4), (0.7, rod * 1.4), (1, rod * 1.05)], 10)
    for e in (a, b):
        spun(p.far, "Hardware", e - Xv * r * 1.15, e + Xv * r * 1.15, [(0, r * 0.7), (0.2, r), (0.8, r), (1, r * 0.7)], 8)
        for s in (-1, 1):
            rivet_(p, e + Xv * s * r * 1.1, Xv * s, r * 0.5, "Accent")


def hose(p, pts, r):
    path = pipe(p.trim, "Hardware", pts, lambda t: r * (1 + 0.14 * (int(t * 60) % 2)), 8, 5)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        fitting(p.trim, e - (n - e).normalized() * 0.1, (n - e), r, "Accent")
    for i in (len(path) // 3, 2 * len(path) // 3):
        d = (path[i + 1] - path[i - 1]).normalized()
        spun(p.trim, "Detail", path[i] - d * 0.25, path[i] + d * 0.25, [(0, r * 1.2), (0.3, r * 1.6), (0.7, r * 1.6), (1, r * 1.2)], 10)
    pipe(p.far, "Hardware", pts, r, 5, 2)


def drum(p, at, r, half, ring="Accent", cap="Secondary", light=True, sides=12):
    """A joint across the leg: a clean dark drum with raised rings, a flange, a hub and a lit eye on both ends. Close up it has
    cooling ribs, clamp blocks and bolts."""
    at = V(at)
    low = [(0, r * 0.74), (0.06, r), (0.2, r), (0.21, r * 0.84), (0.42, r * 0.84), (0.43, r * 0.97), (0.57, r * 0.97), (0.58, r * 0.84),
           (0.79, r * 0.84), (0.8, r), (0.94, r), (1, r * 0.74)]
    spun(p.far, "Hardware", at - Xv * half, at + Xv * half, low, sides)
    for t in (0.25, 0.31, 0.37, 0.62, 0.68, 0.74):
        c = at - Xv * half + Xv * 2 * half * t
        spun(p.trim, "Detail", c - Xv * half * 0.018, c + Xv * half * 0.018, [(0, r * 0.86), (0.2, r * 0.94), (0.8, r * 0.94), (1, r * 0.86)], 24)
    for k in range(8):  # clamp blocks around the middle ring
        a = TAU * (k + 0.5) / 8
        way = V((0, math.cos(a), math.sin(a)))
        spun(p.trim, ring, at + way * r * 0.9, at + way * (r * 0.97 + 0.3), [(0, 0.45), (0.7, 0.45), (1, 0.3)], 6)
    for s in (-1, 1):
        e = at + Xv * s * half
        spun(p.far, ring, e - Xv * s * 0.2, e + Xv * s * 0.4, [(0, r * 0.85), (0.6, r * 0.85), (1, r * 0.7)], sides)
        boltring(p.trim, e + Xv * s * 0.38, Yv, Zv * s, r * 0.63, 10, r * 0.085, 0.2, "Detail")
        spun(p.far, cap, e + Xv * s * 0.3, e + Xv * s * 0.85, [(0, r * 0.47), (0.6, r * 0.47), (1, r * 0.38)], 8)
        if light:
            spun(p.far, "Glow", e + Xv * s * 0.55, e + Xv * s * 1.0, [(0, r * 0.24), (1, r * 0.17)], 8)
            pipe(p.trim, "Hardware", [e + Xv * s * 0.9 + V((0, math.cos(TAU * i / 16), math.sin(TAU * i / 16))) * r * 0.27 for i in range(17)], 0.13, 5, 1)


def core(p, stations, seed=1, sides=16, cuts=4):
    """The light inside: a rounded body through (y, z, half width x, half depth y) stations."""
    rings = []
    rnd = random.Random(seed)
    for a, b in zip(stations, stations[1:]):
        for s in range(cuts):
            y, z, rx, ry = [u + (w - u) * s / cuts for u, w in zip(a, b)]
            q = rnd.uniform(0.95, 1.04)
            rings.append([(math.cos(TAU * j / sides) * rx * q, y + math.sin(TAU * j / sides) * ry * q, z) for j in range(sides)])
    y, z, rx, ry = stations[-1]
    rings.append([(math.cos(TAU * j / sides) * rx, y + math.sin(TAU * j / sides) * ry, z) for j in range(sides)])
    p.loft("Glow", FLAT, rings)


def band(p, y, z, rx, ry, r, ch="Accent", studs=8, n=16, sides=4):
    """A clamp band around the core."""
    path = [V((math.cos(TAU * i / n) * rx, y + math.sin(TAU * i / n) * ry, z)) for i in range(n + 1)]
    pipe(p.far, ch, path, r, sides, 1)
    for i in range(studs):
        a = TAU * (i + 0.5) / studs
        way = V((math.cos(a), math.sin(a), 0))
        rivet_(p, V((way.x * rx, y + way.y * ry, z)) + way * r * 0.7, way, r * 1.1, "Detail")


def shield(p, ch, at, up, out, w, h, shape, bend=0.15, thick=0.9, q=None):
    """A thick curved armor plate with cut edges. `shape` gives its half width from bottom to top. Returns place(u, v, deep), with u
    and v from -1 to 1 and deep from its back."""
    at, up, out = V(at), V(up).normalized(), V(out).normalized()
    out = (out - up * out.dot(up)).normalized()
    side = up.cross(out)

    def half(v):
        x = (min(max(v, -1), 1) + 1) / 2 * (len(shape) - 1)
        i = min(int(x), len(shape) - 2)
        return (shape[i] + (shape[i + 1] - shape[i]) * (x - i)) * w / 2

    def place(u, v, deep=thick):
        return at + up * v * h / 2 + side * u * half(v) + out * (deep - bend * w * u * u * 0.5)

    cut = min(0.35, h * 0.08)
    lip = 1 - 2 * cut / h
    levels = [-1] + [-lip + 2 * lip * i / (len(shape) - 1) for i in range(len(shape))] + [1]
    rings = []
    for v in levels:
        end = abs(v) == 1
        deep = thick * (0.6 if end else 1)
        front = [tuple(place(u, v, d)) for u, d in ((-1, deep * 0.55), (-0.86, deep), (-0.4, deep), (0.4, deep), (0.86, deep), (1, deep * 0.55))]
        back = [tuple(place(u, v, 0)) for u in (1, 0.4, -0.4, -1)]
        rings.append(front + back)
    (q or p).loft(ch, FLAT, rings)
    return place


def trimmed(p, place, out, thick=0.9, rim="Accent", bolts=6, r=0.3, rimr=0.24):
    """A rim and bolts for a shield. The rim is only close up."""
    out = V(out)
    if rim:
        edge = [place(-0.94, -0.95 + 1.9 * i / 8, thick) for i in range(9)] + [place(0.94, 0.95 - 1.9 * i / 8, thick) for i in range(9)]
        pipe(p.trim, rim, edge + [edge[0]], rimr, 8, 2)
    for v in (-0.8, 0.8):
        for i in range(5):
            rivet_(p, place(-0.46 + 0.23 * i, v, thick), out, r * 0.55, "Hardware")
    rows = bolts // 2
    for u in (-0.73, 0.73):
        for i in range(rows):
            v = -0.74 + 1.48 * i / max(rows - 1, 1)
            rivet_(p, place(u, v, thick), out, r)


def vents(p, place, out, u, v, du, n=3, step=0.14, thick=0.9, ch="Hardware"):
    """Raised slats, as on a cooler."""
    out = V(out).normalized()
    for i in range(n):
        a, b = place(u - du, v - i * step, thick + 0.12), place(u + du, v - i * step, thick + 0.12)
        pipe(p.trim, ch, [a, a.lerp(b, 0.5) + out * 0.08, b], 0.21, 6, 1)


def hatch(p, place, out, u, v, w, h, ch="Secondary", thick=0.9):
    """A small raised door with a latch and four bolts."""
    out = V(out).normalized()
    c = place(u, v, thick - 0.15)
    across_ = (place(u + 0.1, v, thick) - place(u - 0.1, v, thick)).normalized()
    upw = out.cross(across_).normalized()
    if upw.z < 0:
        upw = -upw
    f = face(c, upw.cross(out), upw, out)
    p.far.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, min(w, h) * 0.2), 0.55, 0.1)
    for x in (-1, 1):
        for y in (-1, 1):
            p.trim.bolt(f, x * w * 0.32, y * h * 0.32, 0.55, 0.2)
    o = c + out * 0.6
    pipe(p.trim, "Detail", [o - across_ * w * 0.2, o - across_ * w * 0.2 + out * 0.22, o + across_ * w * 0.2 + out * 0.22, o + across_ * w * 0.2], 0.12, 6, 1)


def mount(p, ring="Accent"):
    """The top: a dark turntable and a collar with bolts."""
    spun(p.far, "Hardware", (0, 0, 25), (0, 0, 23.5), [(0, 4.3), (0.15, 4.75), (0.8, 4.75), (1, 4.2)], 16)
    spun(p.far, ring, (0, 0, 23.6), (0, 0, 22.7), [(0, 4.45), (0.6, 4.45), (1, 3.8)], 14)
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        spun(p.trim, "Detail", (math.cos(a) * 4.55, math.sin(a) * 4.55, 24.2), (math.cos(a) * 5.0, math.sin(a) * 5.0, 24.2), [(0, 0.42), (0.7, 0.42), (1, 0.25)], 6)
    spun(p.trim, "Detail", (0, 0, 22.8), (0, 0, 22.1), [(0, 3.6), (0.5, 3.9), (1, 3.3)], 28)


def studs(p, spots):
    """One tiny stud of each color inside each joint, so that no mesh holds only kept and close-up faces."""
    for at in spots:
        for i, ch in enumerate(("Primary", "Secondary", "Accent", "Detail", "Glow")):
            spun(p, ch, V(at) + V((i * 0.2 - 0.4, 0, 0)), V(at) + V((i * 0.2 - 0.28, 0, 0)), [(0, 0.12), (1, 0.1)], 6)


def make(name, paints, parts, ring="Accent"):
    b = Remake(name, (12, 16, 50), paints, MESHES)
    b.shine = dict(Primary=(0.75, 0.38), Secondary=(0.6, 0.4), Accent=(0.85, 0.3), Hardware=(0.5, 0.4), Detail=(0.85, 0.35))
    nodes = {}
    for node in ("thigh", "shin", "foot"):
        p = b.node(node, soft=0)
        p.far = b.node(f"keep{node}", soft=0)
        p.trim = b.node(f"trim{node}", soft=0, ornament=True)
        nodes[node] = p
    m = b.node("keepmount", soft=0)
    m.far, m.trim = m, nodes["thigh"].trim
    mount(m, ring)
    for node, build_ in zip(("thigh", "shin", "foot"), parts):
        build_(nodes[node])
    for node, at in (("thigh", HIP), ("shin", KNEE), ("foot", ANKLE + V((0, 0, -0.9)))):
        studs(nodes[node], [at])
    return b


# ---------------------------------------------------------------- the Titan Leg
# The far model is what every mech carries, so the gold edges and the dark slots are clean low shapes that it keeps.


def ridge(p, pts, out, w, h, ch="Accent", closed=False):
    """A raised strip with three sides along the points, its flat side on the plate."""
    pts, out = [V(a) for a in pts], V(out).normalized()
    rings = []
    for i, c in enumerate(pts):
        last, next_ = (i - 1) % len(pts) if closed else max(i - 1, 0), (i + 1) % len(pts) if closed else min(i + 1, len(pts) - 1)
        side = (pts[next_] - pts[last]).cross(out).normalized()
        rings.append([tuple(c + side * w - out * 0.1), tuple(c + out * h), tuple(c - side * w - out * 0.1)])
    p.far.loft(ch, FLAT, rings, not closed)


def edged(p, place, out, thick=0.9, rim="Accent", bolts=6, r=0.3, rimr=0.24):
    """`trimmed`, with a gold edge that stays on the far model."""
    trimmed(p, place, out, thick, rim, bolts, r, rimr)
    if rim:
        vs, us = (-0.95, -0.4, 0.4, 0.95), (0.0,)
        uv = [(-0.93, v) for v in vs] + [(u, 0.95) for u in us] + [(0.93, v) for v in reversed(vs)] + [(u, -0.95) for u in reversed(us)]
        ridge(p, [place(u, v, thick) for u, v in uv], out, rimr * 1.15, rimr * 1.05, rim, True)


def slots(p, place, out, u, v, du, n=3, step=0.14, thick=0.9, ch="Hardware"):
    """`vents`, with slats that stay on the far model."""
    vents(p, place, out, u, v, du, n, step, thick, ch)
    for i in range(n):
        ridge(p, [place(u - du, v - i * step, thick), place(u + du, v - i * step, thick)], out, 0.22, 0.3, ch)


def window(p, x, y, z, s, r):
    """A six-sided port of golden light: a slate frame, two bars and bolts."""
    def ring_(dx, k):
        return [(x + s * dx, y + math.cos(TAU * i / 6) * r * k, z + math.sin(TAU * i / 6) * r * k * 1.12) for i in range(6)]
    p.far.loft("Secondary", FLAT, [ring_(-0.2, 1.3), ring_(0.55, 1.3), ring_(0.75, 1.14), ring_(0.75, 0.86), ring_(0.3, 0.8)], False)
    p.far.loft("Glow", FLAT, [ring_(-0.1, 0.9), ring_(0.4, 0.82), ring_(0.55, 0.4)])
    for dz in (-0.62, 0.62):
        p.far.slab("Hardware", face((x + s * 0.55, y, z + dz), (0, -s, 0), Z, (s, 0, 0)), box(-r * 0.95, -0.2, r * 0.95, 0.2, 0.08), 0.35, 0.05)
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        rivet_(p, (x + s * 0.7, y + math.cos(a) * r * 1.0, z + math.sin(a) * r * 1.12), (s, 0, 0), 0.22, "Accent")


def thigh(p):
    drum(p, HIP, 3.0, 4.5, sides=10)
    bar(p, (0, -0.4, 23.0), HIP, 2.0, ribs=False)
    core(p, [(0.0, 18.8, 2.2, 2.4), (0.9, 15.5, 3.45, 3.1), (1.3, 11.0, 3.4, 3.1), (1.9, 6.6, 2.9, 2.7), (2.3, 4.2, 1.8, 1.8)], 3, 12, 2)

    # The walls: three bronze plates on each flank, with the light in the joints between them.
    for s in (-1, 1):
        out = Xv * s
        for k, (z, y, w, h, x, shape) in enumerate((
            (20.0, 0.2, 9.2, 5.6, 3.9, [0.95, 1.0, 0.82, 0.62]),
            (13.9, 0.9, 10.6, 5.9, 4.0, [0.95, 1.0, 1.0, 0.96]),
            (7.5, 1.6, 8.8, 5.9, 3.75, [0.56, 0.84, 1.0, 1.04]),
        )):
            place = shield(p, "Primary", (s * x, y, z), Zv, out, w, h, shape, 0.13, 1.05)
            edged(p, place, out, 1.05, "Accent", 6, 0.34)
            for v in (-0.5, 0.0, 0.5):  # ribs inside the front of the wall
                ridge(p, [place(s * u, v, 0) for u in (0.2, 0.9)], -out, 0.42, 0.45, "Secondary")
            ridge(p, [place(s * 0.88, v, 0) for v in (-0.85, 0.0, 0.85)], -out, 0.36, 0.5)
            if k == 1:  # a window into the furnace, in a slate frame with bars
                window(p, s * (x + 0.75), y, z, s, 2.35)
            else:
                hatch(p, place, out, -0.22 * s if k == 0 else 0.2 * s, 0.08, 3.2, 2.7, "Secondary", 1.05)
                slots(p, place, out, 0.45 * s if k == 0 else -0.45 * s, 0.35, 0.26, 4, 0.22, 1.05)
        # Hinges that hold one plate to the next, over the light.
        for z, y, x in ((16.9, 0.6, 4.5), (10.6, 1.3, 4.45)):
            for dy in (-2.6, 2.6):
                p.far.slab("Hardware", face((s * (x - 0.15), y + dy, z), (0, -s, 0), Z, (s, 0, 0)), box(-0.6, -0.95, 0.6, 0.95, 0.25), 0.75, 0.14)
                for dz in (-0.55, 0.55):
                    rivet_(p, (s * (x + 0.6), y + dy, z + dz), out, 0.24, "Accent")
        bar(p, (s * 1.5, -0.5, 14.0), (s * 4.3, 0.4, 14.0), 0.6, ribs=False)

    # The slate keel in front, and brass bands over the light on both sides of it.
    for k, (z, y, w, h, up) in enumerate(((19.6, 3.75, 4.4, 4.3, (0, -0.22, 1)), (13.8, 4.75, 4.9, 4.7, (0, -0.06, 1)), (8.0, 4.85, 4.0, 4.5, (0, 0.14, 1)))):
        out = V((0, V(up).z, -V(up).y))
        place = shield(p, "Secondary", (0, y - 0.3, z), up, out, w, h, [[0.6, 0.95, 1.0, 0.8], [0.9, 1.0, 1.0, 0.9], [0.55, 0.85, 1.0, 1.0]][k], 0.28, 0.95)
        edged(p, place, out, 0.95, "Accent", 4, 0.28, 0.18)
        spine = shield(p, "Primary", V((0, y + 0.55, z)), up, out, w * 0.36, h * 0.74, [0.6, 1.0, 1.0, 0.6], 0.2, 0.5, p.far)
        slots(p, spine, out, 0, 0.45, 0.6, 3, 0.45, 0.5)
    for z, y, rx, ry in ((16.7, 1.0, 3.55, 3.25), (10.9, 1.35, 3.55, 3.25), (5.6, 2.0, 2.9, 2.9)):
        band(p, y, z, rx, ry, 0.34, n=10, sides=3)

    # The back: a slate haunch plate high up, and two rams under it.
    out = V((0, -1, 0.14))
    place = shield(p, "Secondary", (0, -2.7, 16.3), (0, 0.14, 1), out, 5.4, 6.6, [0.6, 0.95, 1.0, 0.75], 0.25, 0.9)
    edged(p, place, out, 0.9, "Accent", 4, 0.3, 0.2)
    hatch(p, place, out, 0, 0.3, 2.6, 2.2, "Primary")
    slots(p, place, out, 0, -0.15, 0.6, 3, 0.22)
    bar(p, (0, -2.8, 16.0), (0, 0.5, 16.0), 0.9, ribs=False)
    p.far.slab("Hardware", face((0, -3.0, 12.5), X, Z, (0, -1, 0)), box(-2.6, -0.8, 2.6, 0.8, 0.3), 1.0, 0.15)
    bar(p, (0, -2.6, 12.5), (0, 0.5, 12.5), 0.8, ribs=False)
    for s in (-1, 1):
        ram(p, (s * 1.55, -3.55, 12.4), (s * 1.55, -1.7, 3.8), 0.78)
        hose(p, [(s * 2.4, -2.9, 19.8), (s * 3.0, -3.7, 15.0), (s * 3.2, -2.8, 10.0), (s * 2.6, -0.4, 6.0)], 0.34)
    p.far.slab("Hardware", face((0, -1.5, 3.8), X, Y, Z), box(-2.6, -0.9, 2.6, 0.9, 0.3), 0.8, 0.15)
    bar(p, (0, -1.0, 4.2), (0, 2.0, 4.6), 0.9, ribs=False)


def thigh_frame(p):
    pass


def shin(p):
    drum(p, KNEE, 2.85, 3.85, sides=10)
    # The brass knee guard: two blocks with light in the slot between them, on two arms.
    for z, h, y in ((3.2, 2.9, 5.05), (-0.25, 2.9, 5.15)):
        place = shield(p, "Primary", (0, y, z), Zv, Yv, 7.4 if z > 1 else 7.8, h, [0.9, 1.0, 0.9] if z > 1 else [0.8, 1.0, 0.94], 0.2, 1.25)
        edged(p, place, Yv, 1.25, "Accent", 4, 0.34)
        slots(p, place, Yv, 0, 0.25 if z > 1 else 0.1, 0.34, 2, 0.45, 1.25, "Hardware")
    p.far.slab("Glow", face((0, 5.4, 1.45), X, Z, Y), box(-2.8, -0.55, 2.8, 0.55), 0.35, 0.05)
    for s in (-1, 1):
        bar(p, KNEE + V((s * 2.0, 0.5, 0.8)), (s * 2.2, 5.3, 3.0), 0.7, ribs=False)
        bar(p, KNEE + V((s * 2.0, 0.5, -1.4)), (s * 2.2, 5.3, -0.6), 0.7, ribs=False)
        # Round brass cheeks outside the drum.
        place = shield(p, "Primary", (s * 4.35, 2.7, 0.6), (0, 0.25, 1), Xv * s, 3.6, 7.6, [0.25, 0.85, 1.0, 0.45], 0.1, 0.65)
        edged(p, place, Xv * s, 0.65, "Accent", 4, 0.26, 0.17)

    # The furnace of the shin.
    core(p, [(1.6, -2.2, 2.4, 2.2), (0.9, -5.0, 3.8, 4.0), (0.9, -10.0, 4.0, 3.9), (0.1, -14.5, 3.6, 3.5), (-0.9, -17.0, 2.0, 1.9)], 7, 12, 2)
    for z, y, rx, ry in ((-3.9, 1.0, 3.85, 4.05), (-9.3, 1.0, 4.15, 4.1), (-14.6, 0.1, 3.85, 3.7)):
        band(p, y, z, rx, ry, 0.42, "Accent", 10, 10, 3)

    # The front: four heavy bronze slats that step back toward the ankle.
    DEEP = 2.1
    for i, (z, y, w) in enumerate(((-4.3, 4.6, 9.6), (-8.1, 4.8, 10.6), (-12.0, 4.4, 10.4), (-15.9, 3.4, 9.4))):
        up = V((0, 0.22, 1)).normalized()
        out = V((0, up.z, -up.y))
        place = shield(p, "Primary", (0, y, z), up, out, w, 2.7, [0.9, 1.0, 0.96], 0.3, DEEP)
        edged(p, place, out, DEEP, None, 4, 0.36)
        pipe(p.trim, "Accent", [place(u, -0.82, DEEP) for u in (-0.93, -0.66, -0.33, 0, 0.33, 0.66, 0.93)], 0.2, 8, 2)
        ridge(p, [place(u, -0.82, DEEP) for u in (-0.93, -0.33, 0.33, 0.93)], out, 0.26, 0.24)
        if i % 2:
            slots(p, place, out, 0, 0.36, 0.3, 3, 0.36, DEEP)
        else:
            hatch(p, place, out, 0, 0.0, 3.6, 1.45, "Secondary", DEEP)
        for u in (-0.55, 0.55):
            a = place(u, -0.8, 0.3)
            p.far.slab("Hardware", face(a - Zv * 0.45 - Yv * 1.6, X, Z, (0, 1, 0)), box(-0.4, -0.7, 0.4, 0.7, 0.15), 2.0, 0.1)
    # Slate posts on the flanks, between the slats and the calf.
    for s in (-1, 1):
        place = shield(p, "Secondary", (s * 4.15, -0.2, -9.6), (0, 0.22, 1), Xv * s, 2.6, 15.4, [0.75, 1.0, 1.0, 0.85], 0.1, 0.85)
        edged(p, place, Xv * s, 0.85, None, 8, 0.28)
        for v in (-0.45, 0.05, 0.52):
            a, b = place(-0.8, v, 0.95), place(0.8, v, 0.95)
            pipe(p.trim, "Accent", [a, b], 0.26, 8, 1)
        for v in (-0.62, 0.3):
            hatch(p, place, Xv * s, 0, v, 1.4, 2.0, "Primary", 0.85)
        for z in (-4.4, -14.0):
            bar(p, (s * 2.5, -0.2 + (z + 9.6) * 0.22, z), (s * 4.3, -0.2 + (z + 9.6) * 0.22, z), 0.55, ribs=False)

    # The calf: a slate shell, high at the back, with two bronze coolers.
    out = V((0, -1, 0.05))
    place = shield(p, "Secondary", (0, -3.55, -7.0), (0, 0.06, 1), out, 9.0, 10.4, [0.62, 0.9, 1.0, 0.86], 0.2, 1.3)
    edged(p, place, out, 1.3, "Accent", 6, 0.34)
    hatch(p, place, out, 0, 0.45, 3.4, 2.4, "Primary", 1.3)
    for s in (-1, 1):
        p.far.slab("Primary", face(place(s * 0.42, -0.3, 1.15), X, Z, (0, -1, 0)), box(-1.15, -2.2, 1.15, 2.2, 0.4), 0.7, 0.14)
        for i in range(5):
            a = place(s * 0.42, -0.3, 1.9) + Zv * (1.5 - i * 0.75)
            pipe(p.trim, "Hardware", [a - Xv * 0.95, a + Xv * 0.95], 0.22, 6, 1)

    # The ram behind the lower shin.
    p.far.slab("Hardware", face((0, -4.5, -11.9), X, Z, (0, -1, 0)), box(-2.6, -0.8, 2.6, 0.8, 0.3), 1.0, 0.15)
    for s in (-1, 1):
        ram(p, (s * 1.45, -5.2, -11.9), (s * 1.45, -4.6, -18.4), 0.7)
        hose(p, [(s * 2.5, 0.7, -0.1), (s * 3.0, -1.2, -1.0), (s * 3.3, -3.4, -2.4), (s * 3.4, -4.6, -7.0), (s * 2.7, -4.2, -13.4), (s * 1.8, -3.0, -16.0)], 0.32)
    bar(p, (0, -4.6, -18.4), ANKLE + V((0, 0, -0.6)), 0.7, ribs=False)


def plate_flat(p, ch, z0, z1, pts, q=None, bevel=0.3):
    """A flat piece of a foot, from z0 to z1, with a cut top edge. The points are (x, y)."""
    cx = sum(x for x, _ in pts) / len(pts)
    cy = sum(y for _, y in pts) / len(pts)
    def ring_(z, k):
        return [(x + (cx - x) * k / max(abs(x - cx), 1), y + (cy - y) * k / max(abs(y - cy), 1), z) for x, y in pts]
    (q or p.far).loft(ch, FLAT, [ring_(z0, bevel * 0.5), ring_(z0 + bevel * 0.5, 0), ring_(z1 - bevel, 0), ring_(z1, bevel)])


def foot(p):
    drum(p, ANKLE + V((0, 0, -0.9)), 2.15, 3.55, sides=10)
    spun(p.far, "Hardware", (0, -2.2, -19.8), (0, -1.0, -23.0), [(0, 2.2), (0.4, 2.7), (0.7, 3.1), (1, 3.3)], 12)
    spun(p.far, "Glow", (0, -1.1, -22.0), (0, -1.0, -22.6), [(0, 3.45), (1, 3.55)], 12)
    # The pad: a dark tread and four bronze corner blocks with deep joints, a slate spine over the middle.
    plate_flat(p, "Hardware", -25.0, -23.8, [(-4.4, -7.4), (4.4, -7.4), (5.95, -4.6), (5.95, 4.4), (4.4, 7.2), (-4.4, 7.2), (-5.95, 4.4), (-5.95, -4.6)])
    for s in (-1, 1):
        for front_ in (True, False):
            pts = [(1.75, 0.3), (5.8, 0.3), (5.8, 4.2), (4.2, 6.9), (1.75, 6.9)] if front_ else [(1.75, -0.6), (5.8, -0.6), (5.8, -4.5), (4.2, -7.1), (1.75, -7.1)]
            pts = [(s * x, y) for x, y in pts]
            if (s < 0) == front_:
                pts.reverse()
            plate_flat(p, "Primary", -23.95, -22.3, pts)
            y = 3.6 if front_ else -3.9
            plate_flat(p, "Accent", -22.5, -21.75, [(s * 3.0 - 1.1, y - 1.3), (s * 3.0 + 1.1, y - 1.3), (s * 3.0 + 1.1, y + 1.3), (s * 3.0 - 1.1, y + 1.3)], bevel=0.25)
            for dx in (-0.6, 0.6):
                for dy in (-0.75, 0.75):
                    rivet_(p, (s * 3.0 + dx, y + dy, -21.8), Zv, 0.24)
            for dy in (1.0, 2.6, 4.2, 5.6):
                rivet_(p, (s * 5.7, dy if front_ else -dy - 0.4, -23.1), Xv * s, 0.3)
        ram(p, (s * 3.3, -1.0, -19.2), (s * 4.4, 0.0, -22.5), 0.55)
    plate_flat(p, "Secondary", -23.95, -21.6, [(-1.55, 1.2), (1.55, 1.2), (1.55, 7.35), (-1.55, 7.35)])
    plate_flat(p, "Secondary", -23.95, -21.9, [(-1.55, -7.5), (1.55, -7.5), (1.55, -3.6), (-1.55, -3.6)])
    for y in (2.6, 3.9, 5.2):
        pipe(p.trim, "Hardware", [(-1.2, y, -21.55), (1.2, y, -21.55)], 0.22, 6, 1)
    p.far.slab("Glow", face((0, 7.3, -22.6), X, Z, Y), box(-1.0, -0.35, 1.0, 0.35), 0.2, 0.04)
    for s in (-1, 1):
        rivet_(p, (s * 0.9, 6.6, -21.65), Zv, 0.3, "Accent")
        rivet_(p, (s * 0.9, -6.6, -21.95), Zv, 0.3, "Accent")


def build():
    return make("ColossusLeg", PAINTS, (thigh, shin, foot))
