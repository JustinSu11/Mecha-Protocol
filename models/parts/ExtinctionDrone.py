"""Extinction drone, "Last Witness". (Night Raid set): an owl with a body of night sky. Its armor feathers have let go and float around it. y forward, floats upright"""

from kit.specials import *  # noqa: F403
from mathutils import noise

GRADE = "Extinction"
# Where the shots leave: between the tips of the two guns.
MUZZLE = (0, 4.9, -2.2)
# "Rock" is the blue-grey of the feathers for the sleeves of the pistons, as far as the paint of the gold mesh can show it.
PAINTS = dict(Primary="#1a1d28", Secondary="#565d74", Accent="#b9a268", Hardware="#101116", Detail="#3a3e4a", Rock="#565d68")
# The floating armor breathes: the breast feathers and the loose ring as one piece, the wing blades as the other. Their lines of
# light are part of the glow and stay put, so both only slide along the feathers, up and down.
MESHES = {
    "Secondary.HaloA": [("featA", None)],
    "Secondary.HaloB": [("featB", None)],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Detail", "Rock"))],
    "Hardware": [("*", ("Hardware",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#9296ff"
# Where the darker feathers lie inside the two moving meshes, which have one paint.
DARK = []
# How much narrower than drawn the bird is.
SLIM = 0.84
# How far the shell on its back stands open on each side of the spine, as a share of its half width.
GAP = 0.36


def _feathers(at, _normal):
    """The darker of the two feathers, painted into the one slate paint of a moving mesh."""
    for line in DARK:
        for a, c in zip(line, line[1:]):
            along = c - a
            way = min(max((at - a).dot(along) / along.length_squared, 0), 1)
            if (at - a - along * way).length < 0.62:
                return (0.13, 0.14, 0.2)
    return (0.62, 0.62, 0.72)


def _night(at):
    """The body is a night sky: deep blue with drifting patches and a few stars. The eyes are nearly white, the lines of light blue."""
    deep, blue, pale = (0.01, 0.01, 0.28), (0.07, 0.08, 0.85), (0.3, 0.34, 1.0)
    # the eyes: lamps, pale in the middle and saturated blue at the rim
    v = Vector((abs(at.x) / SLIM - 0.98, at.y - 1.25, at.z - 3.35))
    axis = Vector((0.22, 1, 0)).normalized()
    out = (v - axis * v.dot(axis)).length
    if out < 0.9 and 0 < v.dot(axis) < 0.85:
        return [(0.8, 0.82, 1.0), (0.3, 0.36, 1.0), (0.1, 0.12, 0.8)], min(1, out / 0.78)
    if math.hypot(at.x / SLIM, at.y + 0.1) < 1.95 and -2.6 < at.z < 3.4:
        cloud = 0.5 + 0.9 * noise.noise(at * 1.1) + 0.35 * noise.noise(at * 2.9)
        star = noise.noise(at * 4.7 + Vector((3.1, 0.4, 1.7))) > 0.43
        return [deep, blue, pale], 1.0 if star else (cloud - 0.3) * 0.9
    return [deep, blue, pale], 0.93


SHADES = {"Glow": lit(GLOW, _night), "Secondary.HaloA": _feathers, "Secondary.HaloB": _feathers}


def over_shell(points, sizes, out, side):
    """A spot on a shell of `kit.shell` with the KEEL cut: t runs along it and u across it, from -1 to 1. It returns the spot and
    the way it faces."""
    path = curve([Vector(q) for q in points], 6)
    side, out = Vector(side), Vector(out)

    def at(t, u, under=False):
        def line(t):
            x = min(max(t, 0), 1) * (len(path) - 1)
            i = min(int(x), len(path) - 2)
            return path[i].lerp(path[i + 1], x - i)

        x = min(max(t, 0), 1) * (len(sizes) - 1)
        i = min(int(x), len(sizes) - 2)
        f = (x - i) ** 2 * (3 - 2 * (x - i))
        a, b = (lo + (hi - lo) * f for lo, hi in zip(sizes[i], sizes[i + 1]))
        ahead = (line(t + 0.02) - line(t - 0.02)).normalized()
        ridge = ahead.cross(side).normalized()
        ridge = ridge if ridge.dot(out) > 0 else -ridge
        w = abs(u)
        v = 0.98 if w <= 0.12 else 0.98 * (0.96 - w) / 0.84 if w <= 0.96 else -0.35 * (w - 0.96) / 0.04
        return line(t) + side * (u * a) + ridge * ((-0.5 if under else v) * b)

    def spot(t, u, under=False):
        along_ = at(t + 0.03, u, under) - at(t - 0.03, u, under)
        across_ = at(t, u + 0.03, under) - at(t, u - 0.03, under)
        normal = along_.cross(across_).normalized()
        middle = at(t, 0, under) - at(t, 0) * 0.5 - at(t, 0, True) * 0.5
        return at(t, u, under), normal if normal.dot(middle) > 0 else -normal

    return spot


def cap(q, ch, low, high):
    """A plate that lies on something: its top and its rim, without the face against what carries it."""
    bm = q.mesh[ch]
    a, b = [bm.verts.new(v) for v in low], [bm.verts.new(v) for v in high]
    for i in range(len(a)):
        j = (i + 1) % len(a)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(b)


def sheet(q, ch, on, rows, drop):
    """A plate that follows a curved surface. `rows` go along it, and each one lists (t, u, height) across it. The rim goes down by
    `drop`, and the side against the surface stays open."""
    bm = q.mesh[ch]
    top = [[bm.verts.new(on(*spot)) for spot in row] for row in rows]
    for a, b in zip(top, top[1:]):
        for i in range(len(a) - 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    n, m = len(rows), len(rows[0])
    rim = [(0, i) for i in range(m)] + [(k, m - 1) for k in range(1, n)] + [(n - 1, i) for i in range(m - 2, -1, -1)] + [(k, 0) for k in range(n - 2, 0, -1)]
    low = [bm.verts.new(on(rows[k][i][0], rows[k][i][1], drop(rows[k][i][2]))) for k, i in rim]
    for j, (k, i) in enumerate(rim):
        after = (j + 1) % len(rim)
        k2, i2 = rim[after]
        bm.faces.new((top[k][i], top[k2][i2], low[after], low[j]))


def tile(q, trim, spot, t0, t1, u, w, lift=(0.05, 0.3), under=False, far=False):
    """One long feather plate that lies on a shell from t0 to its point at t1. It follows the shell in steps, so its whole face lies
    above it, and it gets thicker toward the point, so that each row ends in a step over the next one."""

    def on(t, u, high):
        point, normal = spot(t, max(-0.99, min(0.99, u)), under)
        return point + normal * high

    def at(s, x, more=0.0):
        """A place on the feather: s along it, x across it from -1 to 1 of its width there."""
        wide = 0.86 + 0.14 * s / 0.64 if s < 0.64 else 1 - 0.92 * ((s - 0.64) / 0.36) ** 1.3
        high = lift[0] + (lift[1] - lift[0]) * s + 0.05 * (1 - abs(x))
        return t0 + (t1 - t0) * s, u + x * w * wide, high + more

    steps = (0, 0.64, 1) if far else (0, 0.32, 0.64, 0.84, 1)
    sheet(q, "Primary", on, [[at(s, x) for x in (-1, 0, 1)] for s in steps], lambda _: -0.06)
    if trim:
        sheet(trim, "Detail", on, [[at(s, x, 0.06) for x in (-0.1, 0.1)] for s in (0.3, 0.5, 0.78)], lambda high: high - 0.12)
        for side in (-1, 1):
            # The worn edge runs along the rim of the plate and nowhere else.
            edge = [[at(s, side * 0.99, 0.04), at(s, side * x, 0.04)] for s, x in ((0.5, 0.84), (0.66, 0.78), (0.84, 0.64), (0.98, 0.0))]
            sheet(trim, "Detail", on, edge, lambda high: high - 0.12)


def plume(q, trim, spot, t0, t1, u, w, under=False, lift=0.2):
    """One small feather plate from t0 to its point at t1: the plate, its quill and the worn edge around the point."""
    mid = t0 + (t1 - t0) * 0.62

    def on(t, u, high):
        point, normal = spot(t, max(-0.99, min(0.99, u)), under)
        return point + normal * high

    ring = [(t0, u - w * 0.8, 0.05), (t0, u + w * 0.8, 0.05), (mid, u + w, 0.14), (t1, u, lift), (mid, u - w, 0.14)]
    cap(q, "Primary", [on(a, b, -0.1) for a, b, _ in ring], [on(a, b, h) for a, b, h in ring])
    if not trim:
        return
    # the quill
    quill = [(t0 + (t1 - t0) * 0.08, u - w * 0.11, 0.1), (t0 + (t1 - t0) * 0.08, u + w * 0.11, 0.1), (t0 + (t1 - t0) * 0.82, u, lift + 0.03)]
    cap(trim, "Detail", [on(a, b, h - 0.1) for a, b, h in quill], [on(a, b, h + 0.06) for a, b, h in quill])
    # the worn edge
    for side in (-1, 1):
        edge = [(mid, u + side * w, 0.14), (t1, u, lift), (t1 - (t1 - t0) * 0.13, u, lift - 0.02), (mid - (t1 - t0) * 0.02, u + side * w * 0.77, 0.135)]
        cap(trim, "Detail", [on(a, b, h - 0.04) for a, b, h in edge], [on(a, b, h + 0.045) for a, b, h in edge])


def half_shell(q, ch, spot, way, gap, steps=10):
    """One side of the shell on the back, with the gap down its middle."""
    rings = []
    for k in range(steps + 1):
        t = k / steps
        end = 0.93 if k in (0, steps) else 1
        ring = [spot(t, way * u * end)[0] for u in (gap, 0.62, 0.96, 1.0)]
        low = [spot(t, way * u * end, True)[0] for u in (0.7, gap)]
        rings.append([tuple(v) for v in ring + low])
    q.loft(ch, FLAT, rings)


class Shapes:
    """The shapes of the bird, close up or for the far model. The far ones are the same shapes with fewer corners, drawn that way
    from the start: taking corners out of the whole model twisted its guns and tore its feathers."""

    def __init__(self, far):
        self.far = far

    def sides(self, near, far):
        return far if self.far else near

    def horn(self, q, ch, points, radii, sides=12, flat=1.0, wide=None, low=5, steps=2):
        if not self.far:
            return q.horn(ch, points, radii, sides, flat, wide)
        path = curve([Vector(v) for v in points], steps)
        rings, last = [], None
        for i, at in enumerate(path):
            way = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            u = last or Vector(wide or (Z if abs(way.z) < 0.9 else X))
            u = (u - way * u.dot(way)).normalized()
            last, v = u, way.cross(u)
            x = i / (len(path) - 1) * (len(radii) - 1)
            k = min(int(x), len(radii) - 2)
            r = radii[k] + (radii[k + 1] - radii[k]) * (x - k)
            rings.append([tuple(at + (u * a + v * b * flat) * r) for a, b in poly(low, 1)])
        q.loft(ch, FLAT, rings)
        return path

    def slab(self, q, ch, place, outline, thick, chamfer, both=False):
        if not self.far:
            return q.slab(ch, place, outline, thick, chamfer, both=both)
        q.loft(ch, place, [[(x, y, z) for x, y in outline] for z in (0, thick)])

    def ring(self, q, ch, a, b, r0, r1, near, low, cut=0.05):
        """A ring around the way from a to b."""
        long = (Vector(b) - Vector(a)).length
        profile = [(0, r0), (0, r1), (1, r1), (1, r0), (0, r0)] if self.far else ring(r0, r1, long, cut)
        q.turned(ch, a, b, profile, self.sides(near, low))

    def shell(self, q, ch, points, sizes, out, side):
        if not self.far:
            return shell(q, ch, points, sizes, out, 0, 1, side, KEEL)
        spot = over_shell(points, sizes, out, side)
        rings = []
        for t in (0, 0.12, 0.38, 0.65, 0.88, 1):
            small = 0.72 if t in (0, 1) else 1
            top = [spot(t, u * small)[0] for u in (1, 0.96, 0.12, -0.12, -0.96, -1)]
            rings.append([tuple(v) for v in top + [spot(t, u * small, True)[0] for u in (-0.7, 0.7)]])
        q.loft(ch, FLAT, rings)


def perch(b, make):
    """What lies on the perch: a stepped rim, vents, bolts, a grille around the light, a hub and ribs below."""
    q, fine, far = b.node("perch", soft=0), b.node("perchbolts", soft=0), make.far
    tube_ = [(0, 2.78), (0, 3.0), (0.6, 3.0), (1, 2.9), (1, 2.78), (0, 2.78)]
    q.turned("Primary", (0, 0, -5.1), (0, 0, -4.82), tube_, make.sides(32, 24))
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        out, way = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        # a vent in the rim
        make.slab(q, "Hardware", frame(out * 3.38 + Vector((0, 0, -5.28)), way, Z), box(-0.62, -0.22, 0.62, 0.22, 0 if far else 0.07), 0.16, 0.04)
        for k in (-1, 0, 1):
            place = frame(out * 3.54 + way * (k * 0.3) + Vector((0, 0, -5.28)), way, Z)
            make.slab(fine, "Detail", place, box(-0.08, -0.16, 0.08, 0.16, 0 if far else 0.03), 0.06, 0.015)
        # a clamp between two vents
        b_ = TAU * i / 8
        o2, w2 = Vector((math.cos(b_), math.sin(b_), 0)), Vector((-math.sin(b_), math.cos(b_), 0))
        if i % 2 == 0:
            make.slab(q, "Accent", frame(o2 * 3.4 + Vector((0, 0, -5.28)), w2, Z), box(-0.2, -0.36, 0.2, 0.36, 0 if far else 0.08), 0.18, 0.05)
    # the grille around the light
    bars = make.sides(24, 16)
    for i in range(bars):
        a = TAU * i / bars
        out, way = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        make.slab(fine, "Hardware", frame(out * 2.47 + Vector((0, 0, -4.86)), out, way), box(-0.27, -0.08, 0.27, 0.08), 0.24, 0.04)
    q.turned("Accent", (0, 0, -4.8), (0, 0, -4.6), [(0, 1.6), (0, 1.72), (1, 1.72), (1, 1.6), (0, 1.6)], make.sides(28, 20))
    # the hub inside it, and a port for each claw of light
    q.turned("Primary", (0, 0, -4.8), (0, 0, -4.52), [(0, 1.35), (0.5, 1.35), (1, 1.2)], make.sides(24, 16))
    q.turned("Hardware", (0, 0, -4.55), (0, 0, -4.36), [(0, 0.62), (0.6, 0.62), (1, 0.45)], make.sides(16, 12))
    # below: spokes in the hollow of the foot, and a bolted cover
    for i in range(8):
        a = TAU * i / 8
        out, way = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        make.slab(q, "Hardware", frame(out * 1.95 + Vector((0, 0, -5.98)), out, way), box(-0.95, -0.2, 0.95, 0.2), 0.3, 0.06)
    q.turned("Primary", (0, 0, -5.7), (0, 0, -6.0), [(0, 1.15), (0.6, 1.15), (1, 1.0)], make.sides(20, 12))
    if far:
        return
    for i in range(16):
        a = TAU * (i + 0.5) / 16
        at = Vector((math.cos(a) * 2.89, math.sin(a) * 2.89, -4.84))
        fine.turned("Accent", at, at + Vector((0, 0, 0.16)), [(0, 0.1), (0.6, 0.1), (1, 0.06)], 6)
    for i in range(6):
        a = TAU * i / 6
        out, way = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        fine.slab("Hardware", frame(out * 0.95 + Vector((0, 0, -4.54)), out, way), box(-0.26, -0.14, 0.26, 0.14, 0.05), 0.1, 0.03)
        at = Vector((math.cos(a + TAU / 12) * 1.02, math.sin(a + TAU / 12) * 1.02, -4.54))
        fine.turned("Accent", at, at + Vector((0, 0, 0.16)), [(0, 0.12), (0.6, 0.12), (1, 0.07)], 6)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        at = Vector((math.cos(a) * 0.72, math.sin(a) * 0.72, -5.9))
        fine.turned("Accent", at, at + Vector((0, 0, -0.1)), [(0, 0.13), (0.7, 0.13), (1, 0.08)], 6)


class Owl(Remake):
    """Says which meshes throw the shadow, which the kit only does by itself for a model that it makes lighter."""

    def finish(self):
        from kit.build import shadows

        objects, removed = super().finish()
        shadows(objects)
        return objects, removed


def owl(far):
    make = Shapes(far)
    b = Owl("ExtinctionDrone", (12, 12, 12), PAINTS, MESHES)
    p = b.main
    V_ = Vector

    OW = V_((0, -0.3, 0.8))
    HD = V_((0, 0.1, 3.1))
    Zs = V_((0, 0, 0.7))

    def feather(q, ch, a, d, up, L, w, th=0.12):  # a blade of a feather: from a, along d, facing up
        a, d, up = V_(a), V_(d).normalized(), V_(up)
        s = d.cross(up).normalized()
        up = s.cross(d)
        fr = Matrix((d, s, up)).transposed().to_4x4()
        fr.translation = a
        outline = [(0, -0.25 * w), (0.3 * L, -0.5 * w), (0.78 * L, -0.42 * w), (L, 0), (0.78 * L, 0.5 * w), (0.3 * L, 0.5 * w), (0, 0.25 * w)]
        make.slab(q, ch, fr, outline, th, 0.05, both=True)
        return up

    tiles = b.node("feathers", (0, 0, 0), None, 0)
    trim = b.node("quills", (0, 0, 0), None, 0) if not far else None
    works = b.node("works", (0, 0, 0), None, 0)
    fine = b.node("bolts", (0, 0, 0), None, 0) if not far else None
    lashes = b.node("lashes", (0, 0, 0), None, 0)
    featA = b.node("featA", (0, 0, 0), None, 0)
    featB = b.node("featB", (0, 0, 0), None, 0)
    if far:
        # A soft edge on shapes this low would double their triangles.
        p.bevel = 0
    # The claws of the perch lost a face that shows through a narrow gap.
    claws = b.node("claws", (0, 0, 0), None, 0 if far else 0.07)
    claws.keeps = 0
    DARK.clear()

    def loose(
        q, ch, a, d, up, L, w, spine=True
    ):  # a feather that floats: it goes into a moving mesh, its line of light stays behind in the glow
        n = feather(q, "Secondary", a, d, up, L, w, 0.18)
        if ch == "Primary":
            DARK.append([V_(a) + V_(d).normalized() * L * u for u in (0.05, 0.3, 0.55, 0.8, 0.97)])
        if spine:
            line = [V_(a) + V_(d).normalized() * L * u + n * 0.16 for u in (0.16, 0.5, 0.84)]
            if far:
                side = V_(d).cross(n).normalized()
                kite = [line[0] - side * 0.06, line[1] - side * 0.13, line[2], line[1] + side * 0.13, line[0] + side * 0.06]
                cap(p, "Glow", [v - n * 0.1 for v in kite], [v + n * 0.09 for v in kite])
            else:
                p.horn("Glow", line, [0.08, 0.13, 0.04], 5)

    # the perch: a dark disc with a ring of light, and three claws of armor around it
    foot = [(0.2, 2.75), (0, 2.95), (0, 3.4), (0.3, 3.4), (0.5, 2.9), (1, 2.5)]
    spun(p, "Hardware", (0, 0, -6), (0, 0, -4.7), foot, make.sides(32, 24))
    make.ring(p, "Primary", (0, 0, -5.55), (0, 0, -5.0), 3.0, 3.45, 32, 24, 0.12)
    make.ring(p, "Accent", (0, 0, -5.04), (0, 0, -4.96), 3.14, 3.24, 32, 24, 0.02)
    for i in range(4):
        a = TAU * i / 4 + TAU / 8
        e = V_((math.cos(a), math.sin(a), 0))
        t = V_((-math.sin(a), math.cos(a), 0))
        line = [e * 3.0 + V_((0, 0, -5.4)), e * 3.75 + V_((0, 0, -4.8)), e * 3.55 + V_((0, 0, -3.95))]
        make.shell(claws, "Hardware", line, [(0.8, 0.45), (0.8, 0.5), (0.15, 0.12)], e + Zs, t)
    make.ring(p, "Glow", (0, 0, -4.75), (0, 0, -4.6), 1.75, 2.2, 32, 24, 0.03)
    # the body: an egg of night sky
    egg = [(0, 0.1), (0.06, 0.75), (0.18, 1.35), (0.45, 1.82), (0.75, 1.6), (0.92, 0.9), (1, 0.5)]
    p.turned("Glow", OW + V_((0, 0.1, -3.2)), OW + V_((0, -0.3, 2.4)), egg, make.sides(32, 16))
    # its own breast feathers, lifted off it
    for k in range(4):
        z = 1.5 - k * 1.05
        m = 7 if k % 2 else 6
        for i in range(m):
            a = math.pi * (-0.15 + 1.3 * i / (m - 1))
            e = V_((math.cos(a), math.sin(a), 0))
            r = [1.75, 2.0, 1.95, 1.55][k] + 0.24
            loose(
                featA,
                "Secondary" if (i + k) % 3 else "Primary",
                OW + e * r + V_((0, 0, z + 0.3)),
                V_((e.x * 0.25, e.y * 0.25, -1)),
                e,
                1.7,
                0.92,
                spine=(i + k) % 2 == 0,
            )
    for i in range(5):
        feather(
            p, "Primary", OW + V_(((i - 2) * 0.55, -1.6, -1.6)), ((i - 2) * 0.22, -0.75, -1.0), (0, -1, 0.7), 3.5 - 0.3 * abs(i - 2), 1.0
        )  # tail
    back_line = [OW + V_((0, -1.4, 2.6)), OW + V_((0, -2.35, 0.6)), OW + V_((0, -1.9, -1.8))]
    back = over_shell(back_line, [(1.3, 0.6), (1.9, 0.9), (1.0, 0.5)], (0, -1, 0), X)
    for s in (1, -1):
        half_shell(p, "Primary", back, s, GAP, make.sides(10, 4))
        # rows of long feathers down the back, each one over the start of the next row and half a feather aside
        for row, (t0, t1) in enumerate(((0.0, 0.35), (0.17, 0.56), (0.38, 0.79), (0.6, 1.02))):
            for u, w in ((0.53, 0.185), (0.86, 0.18)) if row % 2 else ((0.42, 0.085), (0.7, 0.19), (0.95, 0.09)):
                tile(tiles, trim, back, t0, t1, s * u, w, far=far)

    # the machinery in the gap: a spine, two small pistons and a cable to each wing
    def deep(t, u, out_):
        point, normal = back(t, u)
        return point + normal * out_

    for k in range(9):
        t = 0.07 + 0.108 * k
        a, c = deep(t - 0.035, 0, -0.5), deep(t + 0.035, 0, -0.5)
        works.turned("Hardware", a, c, [(0, 0.17), (0.2, 0.26), (0.8, 0.26), (1, 0.17)] if not far else [(0, 0.24), (1, 0.24)], 6)
        if fine:
            fine.turned("Accent", deep(t, 0, -0.3), deep(t, 0, -0.14), [(0, 0.1), (0.6, 0.1), (1, 0.06)], 6)
    make.horn(works, "Hardware", [deep(t, 0, -0.6) for t in (0.0, 0.35, 0.65, 1.0)], [0.2, 0.24, 0.22, 0.16], 6, low=5, steps=1)
    for s in (1, -1):
        a, c = deep(0.27, s * 0.24, 0.1), deep(0.9, s * 0.27, 0.04)
        m = a.lerp(c, 0.52)
        # a blue-grey sleeve with a dark collar, and a bare rod with an eye at its end
        works.turned("Rock", a, m, [(0, 0.12), (0.06, 0.21), (1, 0.21)] if not far else [(0, 0.21), (1, 0.21)], make.sides(12, 10))
        works.turned("Hardware", a.lerp(m, 0.84), a.lerp(m, 1.1), [(0, 0.2), (0.15, 0.27), (0.85, 0.27), (1, 0.15)][make.sides(0, 1) : make.sides(4, 3)], make.sides(12, 10))
        works.turned("Accent", m, c, [(0, 0.12), (1, 0.12)], make.sides(10, 6))
        for at, way in ((a, a - c), (c, c - a)):
            way = way.normalized()
            eye = [(0, 0.14), (0.25, 0.25), (0.75, 0.25), (1, 0.12)] if not far else [(0, 0.24), (1, 0.24)]
            works.turned("Hardware", at - way * 0.16, at + way * 0.2, eye, make.sides(8, 6))
            # the lug that holds it on the spine
            if not far:
                works.turned("Hardware", at, V_((0, at.y + 0.45, at.z)), [(0, 0.14), (1, 0.14)], 4)
        # ribs from the spine to the edges of the shell
        for t in (0.2, 0.36, 0.52, 0.68, 0.84) if not far else ():
            rib = [deep(t, 0, -0.55), deep(t + 0.02, s * GAP * 0.6, -0.6), deep(t + 0.03, s * (GAP + 0.03), -0.3)]
            works.horn("Detail", rib, [0.1, 0.1, 0.08], 6)
        # a cable comes out from under the head, lies over the first feathers in a saddle and ends in the shoulder's drum
        line = [deep(0.06, s * 0.3, 0.1), deep(0.12, s * 0.55, 0.42), deep(0.15, s * 0.85, 0.42), OW + V_((s * 2.2, -1.3, 1.85))]
        pipe(works, "Accent", line, 0.11, make.sides(8, 5), make.sides(6, 3))
        works.turned("Hardware", deep(0.135, s * 0.7, 0.05), deep(0.135, s * 0.7, 0.62), [(0, 0.24), (0.8, 0.24), (1, 0.15)], 6)
    # the head: two round dishes that meet in the middle
    dish = [(0, 0.9), (0.3, 1.6), (0.7, 1.6), (1, 0.9)]
    p.turned("Hardware", HD + V_((0, 0, -1.2)), HD + V_((0, 0, 1.3)), dish, make.sides(24, 16))
    crest = [HD + V_((0, 1.0, 1.5)), HD + V_((0, -0.6, 1.9)), HD + V_((0, -1.9, 0.4))], [(1.0, 0.4), (1.7, 0.7), (1.2, 0.5)], (0, -0.3, 1), X
    make.shell(p, "Primary", *crest)
    crown = over_shell(*crest)
    for row in range(5):
        t0 = 0.02 + 0.19 * row
        spots = (-0.76, -0.38, 0, 0.38, 0.76) if row % 2 == 0 else (-0.57, -0.19, 0.19, 0.57)
        for u in spots:
            plume(tiles, trim, crown, t0 + 0.03 * abs(u), t0 + 0.25 + 0.03 * abs(u), u, 0.19, lift=0.17)
        for s in (1, -1):
            plume(tiles, trim, crown, t0 + 0.08, t0 + 0.3, s * 0.94, 0.09, lift=0.14)
    b.spots["eyes"] = []
    for s in (1, -1):
        d = V_((s * 0.22, 1, 0)).normalized()
        c = HD + V_((s * 0.98, 1.15, 0.25))
        p.turned("Primary", c - d * 0.4, c + d * 0.5, [(0, 1.0), (0.5, 1.42), (1, 1.42), (1, 1.25), (0.6, 0.8)], make.sides(28, 18))
        f = along(c, c + d)
        # slim dark feathers that radiate around the lamp
        for i in range(18):
            a = TAU * i / 18
            long = 1.5 if i % 2 else 1.32
            line = [f @ V_((math.cos(a) * r, math.sin(a) * r, z)) for r, z in ((0.86, 0.6), (1.1, 0.68), (long, 0.55))]
            if far:
                make.horn(lashes, "Primary", [line[0].lerp(line[1], 0.3), line[2]], [0.13, 0.03], low=3, steps=1)
            else:
                lashes.horn("Primary", line, [0.07, 0.11, 0.02], 5)
        make.ring(p, "Accent", c + d * 0.3, c + d * 0.68, 0.79, 0.89, 28, 18, 0.04)
        dome = [(0, 0.8), (0.3, 0.77), (0.55, 0.67), (0.76, 0.52), (0.9, 0.35), (0.98, 0.18), (1, 0.02)]
        p.turned("Glow", c + d * 0.35, c + d * 0.82, dome[::2] if far else dome, make.sides(28, 18))
        # a stern brow over the top of the lamp, slanting down to the beak
        brow = [HD + V_((s * x, y, z)) for x, y, z in ((2.05, 1.5, 1.35), (1.25, 2.0, 0.95), (0.18, 2.12, 0.5))]
        make.horn(p, "Hardware", brow, [0.08, 0.27, 0.16], 8, low=6, steps=2)
        b.spots["eyes"].append(list(c + d * 0.9))
        feather(p, "Primary", HD + V_((s * 0.75, 0.6, 1.5)), (s * 0.55, -0.15, 1.0), (0, 1, 0.2), 1.55, 0.75, 0.16)
        feather(p, "Primary", HD + V_((s * 0.5, 0.4, 1.6)), (s * 0.3, -0.2, 1.0), (0, 1, 0.2), 1.3, 0.6, 0.16)
        for i in range(3):
            feather(
                p,
                "Accent",
                HD + V_((s * (0.35 + 0.5 * i), 1.75 - 0.1 * i, 1.5 - 0.1 * i)),
                (s * 0.8, -0.1, 0.75 - 0.1 * i),
                (0, 1, 0.3),
                1.45 + 0.15 * i,
                0.36,
                0.12,
            )
    beak = [HD + V_(v) for v in ((0, 1.5, 0.35), (0, 2.25, 0.0), (0, 2.0, -0.8))]
    make.horn(p, "Accent", beak, [0.42, 0.32, 0.03], 7, 0.8, X, low=7, steps=4)
    # six loose feathers that follow the body's rows, points down
    for k, angle in enumerate((-8, 188, 30, 150, 235, 305)):
        a = math.radians(angle)
        e = V_((math.cos(a), math.sin(a), 0))
        r = 2.62 if k < 2 else 2.4
        loose(
            featA,
            "Primary" if k % 2 else "Secondary",
            OW + e * r + V_((0, 0, -1.0 - 0.45 * (k % 3))),
            (e.x * 0.2, e.y * 0.2, -1),
            e,
            1.5,
            0.66,
            spine=False,
        )
    # the bird is drawn in, so that the blades of its wings get the room to each side that the block has
    for q in (p, featA, tiles, trim, works, fine, lashes):
        for bm in q.mesh.values() if q else ():
            for v in bm.verts:
                if v.co.z > -3.3:
                    v.co.x *= SLIM
    for line in DARK:
        for at in line:
            at.x *= SLIM
    # two slim guns held in gold talons
    barrel = [(0, 0.3), (0.04, 0.52), (0.36, 0.52), (0.38, 0.3), (0.62, 0.27), (0.63, 0.38), (0.68, 0.38), (0.69, 0.24)]
    barrel += [(0.9, 0.23), (0.91, 0.4), (0.99, 0.4), (1, 0.32), (1, 0.17), (0.93, 0.17)]
    for s in (1, -1):
        a = OW + V_((s * 1.0, -1.2, -3.0))
        c = OW + V_((s * 1.0, 5.2, -3.0))
        p.turned("Hardware", a, c, barrel, make.sides(16, 12))
        for u in (0.4, 0.8):
            make.ring(p, "Accent", a.lerp(c, u), a.lerp(c, u + 0.035), 0.2, 0.4, 14, 12)
        for y in (-0.2, 0.55, 1.3):
            talon = [OW + V_(v) for v in ((s * 1.0, y, -2.0), (s * 1.62, y + 0.15, -2.6), (s * 1.6, y + 0.25, -3.3), (s * 1.1, y + 0.3, -3.7))]
            make.horn(p, "Accent", talon, [0.26, 0.24, 0.18, 0.03], 6, low=5, steps=2)
        make.horn(p, "Hardware", [OW + V_((s * 0.5, 0.2, -1.6)), OW + V_((s * 1.0, 0.4, -2.4))], [0.5, 0.34], 8, low=8)
    # wings: a dark arm with its armor, and nine long blades that hang free of it
    for s in (1, -1):
        W = OW + V_((s * 1.55, -0.3, 1.35))
        p.turned("Hardware", W + V_((0, -0.6, 0)), W + V_((0, 0.6, 0)), [(0, 0.45), (0.2, 0.62), (0.8, 0.62), (1, 0.45)], make.sides(16, 12))
        make.horn(p, "Hardware", [W, W + V_((s * 1.6, 0.2, 0.55)), W + V_((s * 2.9, 0.3, 0.3))], [0.5, 0.4, 0.2], 8, low=6)
        # x and z of the root, how far below level it points, and its length: a fan with the longest tips at the block's sides
        fan = [
            (2.5, 3.0, -2, 3.45),
            (2.3, 2.65, -15, 3.75),
            (2.1, 2.3, -28, 3.85),
            (1.9, 2.0, -41, 3.7),
            (1.7, 1.7, -54, 3.35),
            (1.45, 1.5, -68, 2.9),
        ]
        for i, (x, z, angle, L) in enumerate(fan):
            d = V_((s * math.cos(math.radians(angle)), -0.04, math.sin(math.radians(angle))))
            a = V_((s * x, W.y + 0.15 - 0.13 * (i % 2), z))
            L = min(L, (5.95 - x) / max(0.05, abs(d.x)))
            loose(featB, "Secondary", a, d, (0, 1, 0.1), L, 0.82)
        arm = [W + V_((s * 0.1, 0.35, 0.6)), W + V_((s * 1.7, 0.55, 1.2)), W + V_((s * 3.2, 0.5, 0.65))], [(0.55, 0.3), (0.8, 0.45), (0.35, 0.2)], (0, 0.6, 1), Y
        make.shell(p, "Primary", *arm)
        cover = over_shell(*arm)
        for under in (False,) if far else (False, True):
            # two rows of two and one that ends the wing, all in line with its tip
            for t0, t1, us, wide in ((0.0, 0.46, (-0.5, 0.5), 0.45), (0.33, 0.79, (-0.48, 0.48), 0.44), (0.66, 1.0, (0.0,), 0.8))[: 2 if under else 3]:
                for u in us:
                    tile(tiles, trim, cover, t0, t1, u, wide, (0.03, 0.09) if under else (0.04, 0.2), under, far)
        # the shoulder: a drum with a gold cap on the back of the wing's root, held to the body by a bolted yoke
        at = V_((s * 2.02, -1.3, 2.15))
        drum = [(0, 0.5), (0.15, 0.66), (0.75, 0.66), (0.85, 0.56), (1, 0.56)] if not far else [(0, 0.66), (0.8, 0.66), (1, 0.56)]
        works.turned("Hardware", at + V_((0, 0.55, 0)), at + V_((0, -0.45, 0)), drum, 12)
        works.turned("Accent", at + V_((0, -0.4, 0)), at + V_((0, -0.66, 0)), [(0, 0.42), (0.55, 0.42), (1, 0.28)], 12)
        for k in range(6 if fine else 0):
            a = TAU * k / 6
            c = at + V_((math.cos(a) * 0.51, -0.42, math.sin(a) * 0.51))
            fine.turned("Accent", c, c + V_((0, -0.14, 0)), [(0, 0.09), (0.7, 0.09), (1, 0.05)], 6)
        for up in (0.5, -0.5):
            inner = V_((s * 1.0, -1.25, 2.15 + up * 0.7))
            outer = at + V_((s * -0.1, 0.05, up))
            make.horn(works, "Hardware", [inner, inner.lerp(outer, 0.5) + V_((0, -0.2, 0)), outer], [0.17, 0.17, 0.2], 6, low=6, steps=1)
            if fine:
                fine.turned("Accent", inner + V_((0, -0.05, 0)), inner + V_((0, -0.36, 0)), [(0, 0.17), (0.7, 0.17), (1, 0.1)], 6)
    # the ears: a bolted cover on each side of the head's drum
    for s in (1, -1):
        c = HD + V_((s * 1.45, -0.1, -0.05))
        works.turned("Hardware", c, c + V_((s * 0.32, 0, 0)), [(0, 0.9), (0.6, 0.9), (1, 0.74)][make.sides(0, 1) :], 12)
        gold = b.node(f"ear{s}", soft=0)
        gold.turned("Accent", c + V_((s * 0.26, 0, 0)), c + V_((s * 0.42, 0, 0)), [(0, 0.54), (0, 0.66), (1, 0.62), (1, 0.54), (0, 0.54)], make.sides(16, 12))
        if far:
            continue
        fine.turned("Hardware", c + V_((s * 0.28, 0, 0)), c + V_((s * 0.46, 0, 0)), [(0, 0.3), (0.7, 0.3), (1, 0.18)], 8)
        for k in range(6):
            a = TAU * k / 6
            at = c + V_((s * 0.3, math.cos(a) * 0.74, math.sin(a) * 0.74))
            fine.turned("Accent", at, at + V_((s * 0.12, 0, 0)), [(0, 0.09), (0.7, 0.09), (1, 0.05)], 6)
    perch(b, make)
    return b


def build():
    return owl(False)


def light(objects):
    """What every mech carries: the same owl, drawn again with fewer corners. The meshes keep their names, paints and marks."""
    looks = {o.name: (list(o.data.materials), dict(o.items())) for o in objects}
    for o in objects:
        bpy.data.meshes.remove(o.data)
    made = owl(True).finish()[0]
    for o in made:
        for material in looks[o.name][0]:
            o.data.materials.append(material)
        for key, value in looks[o.name][1].items():
            if key != "shadow":
                o[key] = value
        shade = SHADES.get(o.name) or SHADES.get(o.name.split(".")[0])
        if shade:
            layer = o.data.color_attributes["Color"]
            for corner in o.data.loops:
                v = o.data.vertices[corner.vertex_index]
                layer.data[corner.index].color = (*shade(v.co, v.normal), 1)
    return made
