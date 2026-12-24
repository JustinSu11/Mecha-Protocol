"""Junk wing. A wing of torn sheets over an open truss, braced with wire, with a salvaged lift fan sunk into it. The mech is at -x.

The wing's shape (`Foil`) and what lies on it are used by the other wing scripts too."""

from kit.tier_junk import *  # noqa: F403
from mathutils import Euler

GRADE = "Junk"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
MESHES = meshes({"Detail.Fan": [("fan", None)]})
MESHES.pop("Glow")
PLAIN = 9000
# The colors of the grade, browner and more faded: mostly rust, about a quarter old blue paint, and only a few scraps of yellow.
PAINTS = dict(JUNK, Primary="#70391f", Secondary="#56666d", Accent="#a5833a", Red="#492313", Detail="#6f665c")


def darker(color, k):
    """A color with `k` times the light, as the preview's three.js darkens its paint."""
    out = []
    for i in (1, 3, 5):
        c = int(color[i : i + 2], 16) / 255
        c = k * (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
        out.append(c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055)
    return "#" + "".join(f"{round(255 * min(1, max(0, c))):02x}" for c in out)


def dome(q, at, out, r, ch="Detail"):
    """A rivet of twenty triangles, cheap enough for a `keep` node, so that the plain model has it too."""
    at, n = Vector(at), Vector(out).normalized()
    q.turned(ch, at - n * 0.08, at + n * r * 0.75, [(0, r), (1, r * 0.55)], 6)


def drop_specks(bm, size=0.6):
    """Takes out loose bits under `size` studs. Under 0.6 the plain model drops them anyway."""
    left, specks = set(bm.verts), []
    while left:
        bit, new = set(), [left.pop()]
        while new:
            point = new.pop()
            bit.add(point)
            near = {e.other_vert(point) for e in point.link_edges} & left
            left -= near
            new += near
        if max(max(v.co[i] for v in bit) - min(v.co[i] for v in bit) for i in range(3)) < size:
            specks += bit
    bmesh.ops.delete(bm, geom=specks, context="VERTS")


def thinned(part, ratio):
    """Lets a node be made coarser on its own, as it leaves `finish`."""
    finish = part.finish

    def made():
        objects, gone = finish()
        for o in objects:
            if len(o.data.polygons) > 40:
                bpy.context.view_layer.objects.active = o
                less = o.modifiers.new("less", "DECIMATE")
                less.ratio = ratio
                bpy.ops.object.modifier_apply(modifier=less.name)
                o.data.set_sharp_from_angle(angle=math.radians(35))
        return objects, gone

    part.finish = made


def game(b, light=None, keep=(), poses=None, spin=None, specks=0.6):
    """What only the game model gets, so that the preview stays as it was approved.

    light: how much of each color's light is left, "*" for the rest. The preview's effect darkens its paint, the game can't.
    keep: nodes that the plain model keeps exactly, such as rivets. poses: where the preview's effect holds a node, as an angle.
    specks: loose bits under this size go first, so that bigger pieces stay whole when there is more than the plain model holds.
    spin: where the mast of the fan stands. The game spins a fan about the middle of its bounding box, so that middle goes there."""
    finish = b.finish

    def place(at, turn):
        made = Matrix.Translation(at)
        return made @ Euler(turn).to_matrix().to_4x4() if turn else made

    def made():
        b.colors = {k: darker(v, (light or {}).get(k, (light or {}).get("*", 1))) for k, v in b.colors.items()}
        # Bevels only cost triangles here: thinned out, a beveled plate melts, and a sharp one stays a plate.
        for _, part, _, _ in b.nodes:
            part.bevel = 0
        for mesh, holds in list(b.meshes.items()):
            b.meshes[mesh] = holds + [("keep" + name, colors) for name, colors in holds if name in keep]
        b.nodes = [("keep" + name if name in keep else name, part, at, turn) for name, part, at, turn in b.nodes]
        if specks > 0.6:
            for name, part, _, _ in b.nodes:
                for bm in () if name.startswith("keep") else part.mesh.values():
                    drop_specks(bm, specks)
        for name, angle in (poses or {}).items():
            b.poses["keep" + name if name in keep else name] = ((0, 0, 0), angle)
        if spin:
            fan = next(mesh for mesh in b.meshes if mesh.endswith(".Fan"))
            b.meshes[fan] = b.meshes[fan] + [("keepfanbalance", None)]
            points, color = [], None
            for name, part, at, turn in b.nodes:
                for channel, mesh in part.mesh.items():
                    if len(mesh.verts) and b._mesh_of(name, channel) == fan:
                        color = color or channel
                        points += [place(at, turn) @ v.co for v in mesh.verts]
            low = [min(p[i] for p in points) for i in range(3)]
            high = [max(p[i] for p in points) for i in range(3)]
            weights = b.node("keepfanbalance", soft=0)
            weights.bevel = 0
            # a speck too small to see on the far side of whatever reaches further
            for i in (0, 1):
                reach = max(high[i] - spin[i], spin[i] - low[i])
                for side, there in ((-1, spin[i] - low[i]), (1, high[i] - spin[i])):
                    if there < reach - 0.02:
                        at = Vector((spin[0], spin[1], (low[2] + high[2]) / 2))
                        at[i] += side * reach
                        inward = Vector((0, 0, 0))
                        inward[i] = -side * 0.04
                        corners = (at, at + inward + Vector((0, 0, 0.04)), at + inward - Vector((0, 0, 0.04)))
                        bm = weights.mesh[color]
                        bm.faces.new([bm.verts.new(c) for c in corners])
        # A mesh over 18,000 triangles gets thinned as a whole, and that tears up numbers and stripes. So the fan's other
        # pieces are made coarse enough here, and what is in a `keep` node stays as it is.
        kept, rest = 0, []
        for name, part, _, _ in b.nodes:
            fan = [bm for channel, bm in part.mesh.items() if len(bm.verts) and b._mesh_of(name, channel).endswith(".Fan")]
            if fan and not name.startswith("keep"):
                for bm in fan:
                    drop_specks(bm, specks)
                rest.append((part, sum(len(f.verts) - 2 for bm in fan for f in bm.faces)))
            else:
                kept += sum(len(f.verts) - 2 for bm in fan for f in bm.faces)
        whole = sum(count for _, count in rest)
        if whole and kept + whole > 17500:
            for part, _ in rest:
                thinned(part, max(0.05, (17500 - kept) / whole))
        return finish()

    b.finish = made
    return b


class Foil:
    """A wing seen from above with a real airfoil section. `stations` lists (x, leading edge y, trailing edge y, middle z, thickness)."""

    def __init__(self, stations):
        self.stations = stations

    def at(self, x):
        s = self.stations
        i = 0
        while i < len(s) - 2 and x > s[i + 1][0]:
            i += 1
        t = (x - s[i][0]) / (s[i + 1][0] - s[i][0])
        return [a + (b - a) * t for a, b in zip(s[i][1:], s[i + 1][1:])]

    def y(self, x, u):
        le, te = self.at(x)[:2]
        return le + (te - le) * u

    def u(self, x, y):
        le, te = self.at(x)[:2]
        return (y - le) / (te - le)

    def half(self, x, u):
        u = min(max(u, 0), 1)
        yt = 5 * (0.2969 * u**0.5 - 0.126 * u - 0.3516 * u**2 + 0.2843 * u**3 - 0.1036 * u**4)
        return max(yt * self.at(x)[3], 0.07)

    def pt(self, x, u, side=1, off=0.0):
        """A point on the upper (side 1) or lower (side -1) skin, `off` studs outside of it."""
        mid = self.at(x)[2] + 0.35 * math.sin(math.pi * min(max(u, 0), 1))
        return Vector((x, self.y(x, u), mid + side * (self.half(x, u) + off)))

    def mid(self, x, u):
        return (self.pt(x, u, 1) + self.pt(x, u, -1)) / 2

    def frame(self, x, u, side=1, off=0.0):
        """A plane lying on the skin, which grows out of it. Its first axis runs out along the span on top."""
        span = self.pt(x + 0.3, u, side) - self.pt(x - 0.3, u, side)
        fore = self.pt(x, u - 0.02, side) - self.pt(x, u + 0.02, side)
        at = self.pt(x, u, side, off)
        return frame(at, span, fore) if side > 0 else frame(at, fore, span)


def span(x0, x1, n):
    return [x0 + (x1 - x0) * i / n for i in range(n + 1)]


def section(q, ch, wing, x0, x1, u0, u1, nx=6, nu=12, shrink=0.0):
    """A solid piece of the wing from x0 to x1 and from u0 to u1 of its chord."""
    rings = []
    for x in span(x0, x1, nx):
        us = [u0 + (u1 - u0) * (i / nu) ** (1.7 if u0 < 0.01 else 1) for i in range(nu + 1)]
        top = [wing.pt(x, u, 1, -shrink) for u in us]
        low = [wing.pt(x, u, -1, -shrink) for u in reversed(us)]
        if u0 < 0.001:
            low = low[:-1]
        rings.append([tuple(p) for p in top + low])
    q.loft(ch, FLAT, rings)


def panel(q, ch, wing, x0, x1, u0, u1, side=1, th=0.28, off=0.0, nx=5, nu=6, hole=None, bend=None):
    """A skin sheet on the wing. `hole` (x, y, radius) cuts a round opening, and `bend(x, u)` moves it off the skin."""
    xs, us = span(x0, x1, nx), span(u0, u1, nu)
    grid, inside = {}, {}
    for i, x in enumerate(xs):
        for j, u in enumerate(us):
            p = wing.pt(x, u, side, off + (bend(i / nx, j / nu) if bend else 0))
            inside[i, j] = False
            if hole:
                d = math.hypot(p.x - hole[0], p.y - hole[1])
                if d < hole[2]:
                    inside[i, j] = True
                    k = hole[2] / max(d, 1e-3)
                    px, py = hole[0] + (p.x - hole[0]) * k, hole[1] + (p.y - hole[1]) * k
                    p = wing.pt(px, wing.u(px, py), side, off)
            grid[i, j] = p
    bm = q.mesh[ch]
    top, low, edges = {}, {}, {}

    def v(k):
        if k not in top:
            top[k] = bm.verts.new(grid[k])
            low[k] = bm.verts.new(grid[k] - Vector((0, 0, side * th)))
        return top[k]

    for i in range(nx):
        for j in range(nu):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if all(inside[k] for k in c):
                continue
            bm.faces.new([v(k) for k in c])
            bm.faces.new([low[k] for k in reversed(c)])
            for a, e in zip(c, c[1:] + c[:1]):
                if (e, a) in edges:
                    del edges[e, a]
                else:
                    edges[a, e] = 1
    for a, e in edges:
        bm.faces.new([top[e], top[a], low[a], low[e]])


def along_skin(wing, x0, u0, x1, u1, side=1, off=0.05, n=8):
    return [wing.pt(x0 + (x1 - x0) * i / n, u0 + (u1 - u0) * i / n, side, off) for i in range(n + 1)]


def bolts(q, wing, x0, u0, x1, u1, n, side=1, r=0.24, off=0.0, ch="Detail"):
    for i in range(n):
        t = i / max(1, n - 1)
        q.bolt(wing.frame(x0 + (x1 - x0) * t, u0 + (u1 - u0) * t, side, off), 0, 0, 0, r, ch)


def beam(q, ch, a, b, w, h):
    """A square tube from a to b with cut corners, w wide and h high."""
    a, b = Vector(a), Vector(b)
    f = along(a, b)
    ring_ = box(-w / 2, -h / 2, w / 2, h / 2, min(w, h) * 0.22)
    q.loft(ch, f, [[(x, y, z) for x, y in ring_] for z in (0, (b - a).length)])


def hinge(wing, x0, x1, u):
    """Where a flap turns: the middle of its hinge line, and the turn that makes x run along that line."""
    a, b = wing.mid(x0, u), wing.mid(x1, u)
    d = b - a
    yaw = math.atan2(d.y, d.x)
    pitch = -math.atan2(d.z, math.hypot(d.x, d.y))
    return (a + b) / 2, (0, pitch, yaw)


def in_node(at, turn):
    return (
        Matrix.Translation(at) @ Matrix.Rotation(turn[2], 4, "Z") @ Matrix.Rotation(turn[1], 4, "Y") @ Matrix.Rotation(turn[0], 4, "X")
    ).inverted()


WING = Foil(
    [
        (-22, 14.6, -13.4, 0.0, 5.8),
        (-2, 8.0, -13.2, 0.4, 4.3),
        (21, 0.0, -12.8, 1.4, 2.7),
        (26, -2.2, -12.4, 1.6, 2.2),
        (29, -5.8, -10.8, 1.7, 1.6),
    ]
)
FAN = (-8.0, -0.2)  # x and y of the lift fan
R = 5.4


def build():
    b = Remake("JunkWing", (60, 30, 10), PAINTS, MESHES)
    junk_look(b)
    p, w = b.main, WING

    # ---- the mount: a slab of scrap plate on the cube, and a fork made of two thick straps that holds the wing's lug on a fat pin
    face_ = frame((-30, 1.0, 0), (0, 1, 0), (0, 0, 1))
    p.slab("Hardware", face_, box(-9.0, -5.0, 9.0, 5.0, 2.0), 1.3, 0.3)
    torn(p, "Red", flat_(face_ @ Matrix.Translation((-4.3, 0, 1.45)), 7.6, 8.6), 6, 7, 0.35, jag=0.35, seed=3)
    torn(p, "Primary", flat_(face_ @ Matrix.Translation((4.6, -0.2, 1.45)), 7.4, 9.0), 6, 7, 0.35, jag=0.4, seed=4)
    for y in (-7.4, -3.0, 1.4, 5.8, 8.2):
        for z in (-3.9, 3.9):
            p.bolt(face_, y - 0.4, z, 1.6, 0.55, "Detail")
    weld(p, [face_ @ Vector((0.2, z, 1.7)) for z in (-4.4, -1.4, 1.6, 4.4)], 0.28)
    for z, ch in ((3.4, "Primary"), (-4.6, "Red")):
        f = frame((0, 0, z), (1, 0, 0), (0, 1, 0))
        outline = [(-28.8, -6.0), (-24.0, -4.2), (-19.0, -0.8), (-18.0, 2.0), (-19.0, 4.8), (-24.0, 8.2), (-28.8, 10.0)]
        p.slab(ch, f, outline, 1.2, 0.3)
        top = z + 1.2 if z > 0 else z
        out = 1 if z > 0 else -1
        for x, y in ((-27.6, -4.6), (-27.6, 8.6), (-24.6, -3.2), (-24.6, 7.0), (-25.5, 2.0)):
            p.bolt(frame((x, y, top), (1, 0, 0), (0, out, 0)), 0, 0, 0, 0.42, "Detail")
        weld(p, [(-28.5, -5.8, top), (-28.5, 0, top + 0.05 * out), (-28.5, 9.8, top)], 0.3)
    # the big pin, with a washer at each end and a split pin of wire
    spun(
        p,
        "Detail",
        (-20.6, 2.0, -4.95),
        (-20.6, 2.0, 4.95),
        [(0, 1.1), (0.04, 1.5), (0.1, 1.5), (0.11, 1.15), (0.89, 1.15), (0.9, 1.5), (0.96, 1.5), (1, 1.1)],
        24,
    )
    spun(p, "Hardware", (-20.6, 2.0, -3.4), (-20.6, 2.0, 3.4), [(0, 2.3), (0.06, 2.6), (0.94, 2.6), (1, 2.3)], 28)
    wire(p, (-20.6, 2.0, 1.2), (-20.6, 2.0, 2.8), 2.7, 4, 0.16)
    for y in (-3.6, 7.6):
        spun(p, "Detail", (-26.0, y, -4.9), (-26.0, y, 4.9), [(0, 0.55), (0.05, 0.8), (0.95, 0.8), (1, 0.55)], 12)

    # ---- the truss: two spars with cap strips and crooked diagonals, and ribs across them
    xs = [-22.0, -15.2, -1.5, 3.6, 8.8, 13.8, 18.8, 23.8, 27.8]
    for u, ch in ((0.13, "Hardware"), (0.70, "Hardware")):
        for side in (1, -1):
            for a, c in zip(xs, xs[1:]):
                beam(p, ch, w.pt(a, u, side, -0.5), w.pt(c, u, side, -0.5), 0.9, 0.62)
        for i, (a, c) in enumerate(zip(xs, xs[1:])):
            pipe(p, "Detail", [w.pt(a, u, 1 if i % 2 else -1, -0.6), w.pt(c, u, -1 if i % 2 else 1, -0.6)], 0.26, 8, 1)
            beam(p, "Hardware", w.pt(c, u, -1, -0.5), w.pt(c, u, 1, -0.5), 0.55, 0.55)
    for x in xs:
        for side in (1, -1):
            strip = [w.pt(x, u, side, -0.36) for u in (0.02, 0.08, 0.16, 0.28, 0.42, 0.56, 0.7)]
            p.bent("Red" if x in (3.6, 8.8, 13.8) else "Hardware", strip, [0.6] * len(strip), 0.34, (1, 0, 0))
        us = (0.13, 0.27, 0.41, 0.55, 0.70)
        for i, (u0, u1) in enumerate(zip(us, us[1:])):
            pipe(p, "Detail", [w.pt(x, u0, 1 if i % 2 else -1, -0.45), w.pt(x, u1, -1 if i % 2 else 1, -0.45)], 0.17, 6, 1)
    # the bare bay: drag wires crossed, each with a turnbuckle
    for a, c in ((-1.5, 3.6), (3.6, 8.8)):
        for u0, u1 in ((0.14, 0.69), (0.69, 0.14)):
            s, e = w.mid(a, u0), w.mid(c, u1)
            pipe(p, "Detail", [s, e], 0.13, 6, 1)
            m, d = s.lerp(e, 0.5), (e - s).normalized()
            spun(p, "Red", m - d * 0.8, m + d * 0.8, [(0, 0.16), (0.2, 0.36), (0.8, 0.36), (1, 0.16)], 8)

    # ---- the leading edge: bent nose sheets of three colours, ragged where they wrap over, one gone so the rib noses show
    for i, (x0, x1, ch, u1, seed) in enumerate(
        (
            (-22, -13.8, "Red", 0.17, 61),
            (-14.3, -2.4, "Secondary", 0.155, 62),
            (-2.7, 3.8, "Primary", 0.19, 63),
            (8.8, 18.4, "Red", 0.16, 65),
            (18.7, 25.8, "Primary", 0.2, 66),
        )
    ):

        def wrap(a, c, x0=x0, x1=x1, u1=u1):
            x, k = x0 + (x1 - x0) * a, 2 * c - 1
            return tuple(w.pt(x, u1 * (abs(k) ** 1.8), 1 if k > 0 else -1, 0.14 - 0.1 * a + 0.12 * math.sin(a * 9 + c * 4) * (i % 2)))

        torn(p, ch, wrap, 8, 14, 0.24, holes=[(0.7, 0.62, 0.09)] if i == 1 else (), jag=0.3, seed=seed)
        for x in (x0 + 1.3,):
            pts = [wrap((x - x0) / (x1 - x0), c) for c in (0.9, 0.8, 0.68, 0.5, 0.32, 0.2, 0.1)]
            pts = [Vector(q) + (Vector(q) - w.mid(x, 0.1)).normalized() * 0.08 for q in pts]
            p.bent("Hardware", pts, [0.55] * len(pts), 0.16, (1, 0, 0))
            bolts(p, w, x, u1 - 0.01, x, u1 - 0.01, 1, 1, 0.24, 0.3)
    section(p, "Hardware", w, 25.9, 29.0, 0.0, 0.12, 4, 8, -0.05)
    for x in (4.0, 6.2, 8.4):
        section(p, "Hardware", w, x - 0.2, x + 0.2, 0.0, 0.13, 1, 8, 0.1)
    pipe(p, "Detail", along_skin(w, 3.5, 0.035, 9.2, 0.035, 1, -0.35), 0.3, 8, 1)
    for x, u, side, wide, high, ch, seed, turn in (
        (-17.0, 0.04, 1, 2.8, 2.0, "Accent", 71, 0.3),
        (-6.0, 0.035, 1, 2.8, 2.2, "Red", 72, -0.4),
        (14.0, 0.05, 1, 3.2, 2.0, "Secondary", 73, 0.25),
    ):
        patch(p, ch, w.frame(x, u, side, 0.42), wide, high, seed, turn)
    for x, u, k in ((-19.5, 0.05, 1), (-10.0, 0.02, 2), (0.5, 0.06, 3), (11.0, 0.015, 4), (22.0, 0.04, 5)):
        rust(p, lambda a, c, x=x: tuple(w.pt(x - 3 + 6 * a, min(max(c, 0.0), 0.3), 1, 0.2)), 0.5, u + 0.03, 0.22, 0.035, k + 80, lift=0.2)

    # ---- the skin: mismatched torn sheets, with the fan's hole in one and another hole that shows the ribs
    hole = (FAN[0], FAN[1], R + 0.25)
    panel(p, "Primary", w, -22.3, -14.4, 0.105, 0.715, 1, 0.3, 0.02, 6, 10, hole)
    panel(p, "Secondary", w, -14.6, -1.0, 0.10, 0.71, 1, 0.3, 0.12, 14, 20, hole)

    def skin(x0, x1, u0, u1, side):
        return lambda u, v: tuple(w.pt(x0 + (x1 - x0) * u, u1 + (u0 - u1) * v if side > 0 else u0 + (u1 - u0) * v, side, 0.06))

    torn(p, "Primary", skin(8.6, 19.0, 0.11, 0.715, 1), 14, 14, 0.26, holes=[(0.55, 0.45, 0.24), (0.66, 0.62, 0.12)], jag=0.45, seed=5)
    torn(p, "Red", skin(18.6, 27.6, 0.11, 0.71, 1), 9, 10, 0.26, holes=[(0.3, 0.1, 0.1)], jag=0.35, seed=8)
    torn(p, "Red", skin(2.6, 6.4, 0.11, 0.33, 1), 5, 5, 0.26, jag=0.7, seed=12)  # what is left of the lost sheet
    torn(p, "Primary", skin(-1.4, 3.2, 0.5, 0.71, 1), 5, 4, 0.26, jag=0.7, seed=13)
    # the underside
    panel(p, "Primary", w, -22.3, -14.4, 0.105, 0.715, -1, 0.3, 0.0, 6, 10, hole)
    panel(p, "Secondary", w, -14.6, -1.0, 0.10, 0.71, -1, 0.3, 0.1, 14, 20, hole)
    torn(p, "Red", skin(8.6, 19.0, 0.11, 0.715, -1), 8, 10, 0.26, jag=0.4, seed=15)
    torn(p, "Primary", skin(18.6, 27.6, 0.11, 0.71, -1), 8, 10, 0.26, holes=[(0.6, 0.5, 0.14)], jag=0.4, seed=16)
    # seams: welds and rows of bolts, some missing
    for x0, x1 in ((-21.2, -15.2), (9.6, 18.0), (19.6, 27.8)):
        bolts(p, w, x0, 0.66, x1, 0.66, 5, 1, 0.26, 0.08)
        bolts(p, w, x0, 0.18, x1, 0.18, 4, 1, 0.26, 0.08)
        bolts(p, w, x0, 0.66, x1, 0.66, 5, -1, 0.26, 0.06)
    for x in (-14.5, 8.9, 18.8):
        pipe(p, "Hardware", along_skin(w, x, 0.12, x, 0.7, 1, 0.16), 0.38, 6, 1)
        weld(p, along_skin(w, x, 0.13, x, 0.68, 1, 0.34), 0.2)
    for x0, x1, uu in (
        (-21.6, -14.8, 0.715),
        (-13.8, -2.0, 0.71),
        (9.4, 18.2, 0.713),
        (19.4, 27.2, 0.71),
        (-21.0, -15.0, 0.125),
        (9.8, 17.6, 0.12),
    ):
        pipe(p, "Hardware", along_skin(w, x0, uu, x1, uu, 1, 0.14), lambda t: 0.26 + 0.14 * math.sin(t * 19), 6, 1)
    # rust that ran back from the seams and bolts: bright on the old blue paint, dark on the rust
    streaks = random.Random(5)

    def streak(q, x, u0, long, wide, ch, lift):
        left = [w.pt(x - wide * (1 - i / 5), u0 + long * i / 5, 1, lift) for i in range(6)]
        right = [w.pt(x + wide * (1 - i / 5) + 0.03, u0 + long * i / 5, 1, lift) for i in range(6)]
        p.loft(
            ch, FLAT, [[tuple(a), tuple(c), tuple(c - Vector((0, 0, 0.1))), tuple(a - Vector((0, 0, 0.1)))] for a, c in zip(left, right)]
        )

    for x0, x1, blue in ((-21.5, -15.0, False), (-14.2, -1.4, True), (9.4, 18.2, False), (19.6, 27.0, False)):
        for k in range(int((x1 - x0) / 1.1)):
            x = x0 + 1.1 * k + streaks.uniform(0.0, 0.7)
            u0 = 0.13 if k % 3 else 0.46
            if blue and math.hypot(x - FAN[0], w.y(x, u0 + 0.1) - FAN[1]) < R + 1.0:
                continue
            long, wide = streaks.uniform(0.09, 0.24), streaks.uniform(0.16, 0.45)
            streak(p, x, u0, long, wide, "Primary" if blue else "Red", 0.27 if blue else 0.2)
            streak(p, x, u0, long * 0.45, wide * 0.6, "Red" if blue else "Hardware", 0.31 if blue else 0.24)
    # patches over the holes and seams
    for x, u, wide, high, ch, seed, turn in (
        (-18.4, 0.34, 5.0, 4.6, "Red", 21, 0.25),
        (-17.6, 0.62, 3.8, 3.0, "Secondary", 22, -0.3),
        (11.6, 0.54, 3.6, 3.2, "Secondary", 23, 0.35),
        (22.4, 0.44, 4.6, 3.4, "Primary", 24, -0.2),
        (25.6, 0.24, 2.4, 2.2, "Red", 25, 0.3),
        (-4.4, 0.66, 2.6, 2.0, "Accent", 26, 0.2),
    ):
        patch(p, ch, w.frame(x, u, 1, 0.32), wide, high, seed, turn)
    for x, u, ru, rv, k in (
        (-19.5, 0.52, 0.12, 0.09, 1),
        (-2.6, 0.24, 0.06, 0.09, 2),
        (16.8, 0.24, 0.1, 0.1, 3),
        (26.0, 0.55, 0.08, 0.11, 4),
        (21.0, 0.6, 0.1, 0.08, 5),
        (-13.0, 0.6, 0.08, 0.1, 6),
        (-20.5, 0.14, 0.09, 0.07, 7),
        (-5.0, 0.15, 0.1, 0.06, 8),
        (12.0, 0.3, 0.08, 0.12, 9),
        (15.5, 0.64, 0.11, 0.07, 10),
        (24.0, 0.2, 0.07, 0.08, 11),
        (-11.0, 0.68, 0.11, 0.05, 12),
    ):
        rust(
            p,
            lambda a, c: tuple(w.pt(min(max(-22 + 51 * a, -22), 29), min(max(c, 0.02), 0.98), 1, 0.12)),
            (x + 22) / 51,
            u,
            ru * 0.6,
            rv,
            k + 30,
            lift=0.2,
        )

    # ---- the lift fan: a drum cut out of a tank, sunk through the wing
    cx, cy = FAN
    lo, hi = w.pt(cx, w.u(cx, cy), -1).z - 0.3, w.pt(cx, w.u(cx, cy), 1).z + 0.35
    zz = lambda ch, prof, n=48: p.loft(
        ch,
        FLAT,
        [[(cx + math.cos(TAU * i / n) * r, cy + math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof + prof[:1]],
        False,
    )
    zz("Hardware", [(lo, R - 0.35), (lo, R + 0.15), (hi, R + 0.15), (hi, R - 0.35)])
    zz("Accent", [(hi - 0.2, R - 0.35), (hi - 0.2, R + 0.85), (hi + 0.35, R + 0.75), (hi + 0.55, R + 0.2), (hi + 0.35, R - 0.3)])
    zz("Primary", [(lo - 0.45, R - 0.4), (lo - 0.3, R + 0.7), (lo + 0.2, R + 0.7), (lo + 0.2, R - 0.4)])
    for a0, a1, ch, k in (
        (0.15, 0.85, "Detail", 1),
        (1.5, 1.9, "Red", 2),
        (2.4, 3.3, "Detail", 3),
        (4.0, 4.9, "Red", 4),
        (5.3, 5.75, "Detail", 5),
    ):
        rings = []
        for i in range(9):
            a = a0 + (a1 - a0) * i / 8
            fat = math.sin(math.pi * (i + 0.5) / 9) * (0.75 + 0.35 * math.sin(i * 2.3 + k))
            prof = (
                (R + 0.2 + 0.55 * fat, hi + 0.5 - 0.1 * fat),
                (R + 0.2, hi + 0.62),
                (R + 0.2 - 0.45 * fat, hi + 0.47),
                (R + 0.2, hi + 0.4),
            )
            rings.append([(cx + math.cos(a) * r, cy + math.sin(a) * r, z) for r, z in prof])
        p.loft(ch, FLAT, rings)
    for i in range(14):
        a = TAU * i / 14 + 0.2
        if i not in (4, 11):
            p.bolt(
                frame((cx + math.cos(a) * (R + 0.45), cy + math.sin(a) * (R + 0.45), hi + 0.35), (1, 0, 0), (0, 1, 0)),
                0,
                0,
                0,
                0.27,
                "Detail",
            )
    for a in (0.5, 3.4):  # two bent straps as a guard
        e = Vector((math.cos(a), math.sin(a), 0))
        c = Vector((cx, cy, 0))
        strap(
            p,
            [
                c - e * (R + 0.9) + Vector((0, 0, hi + 0.3)),
                c - e * 2.4 + Vector((0, 0, hi + 0.75)),
                c + e * 2.6 + Vector((0, 0, hi + 0.62)),
                c + e * (R + 0.9) + Vector((0, 0, hi + 0.3)),
            ],
            0.55,
            (-e.y, e.x, 0),
        )
    for y in (-3.3, -1.1, 1.1, 3.3):  # louvres under the fan steer its air
        half = math.sqrt((R - 0.3) ** 2 - y * y)
        p.bent("Detail", [(cx - half, cy + y, lo), (cx + half, cy + y, lo)], [1.1, 1.1], 0.16, (0, 0.75, -0.66))
    for a in (90, 210, 330):
        e = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        beam(p, "Hardware", (cx, cy, lo + 0.9), (cx + e.x * R, cy + e.y * R, lo + 0.9), 0.55, 0.45)
    spun(p, "Secondary", (cx, cy, lo - 0.2), (cx, cy, lo + 1.5), [(0, 0.8), (0.2, 1.5), (0.9, 1.5), (1, 1.2)], 20)
    mid = hi - 0.75
    f = b.node("fan", (cx, cy, mid))
    for i in range(7):
        a = TAU * i / 7
        e, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        pts = [e * 1.3, e * 2.9 + t * 0.15, e * (R - 0.55) + t * 0.45]
        pitch = t + Vector((0, 0, 0.42))
        f.bent("Red" if i == 3 else "Detail", pts, [1.6, 2.4, 2.9 if i != 5 else 1.8], 0.22, pitch)
    spun(f, "Hardware", (0, 0, -0.55), (0, 0, 0.55), [(0, 1.3), (0.15, 1.6), (0.85, 1.6), (1, 1.3)], 24)
    spun(f, "Red", (0, 0, 0.5), (0, 0, 1.45), [(0, 1.15), (0.3, 1.1), (0.7, 0.75), (1, 0.2)], 24)
    for i in range(5):
        a = TAU * i / 5
        f.bolt(frame((0, 0, 0.55), (1, 0, 0), (0, 1, 0)), math.cos(a) * 1.32, math.sin(a) * 1.32, 0, 0.2, "Detail")

    # ---- the flap: its own truss and sheets, hanging a little crooked from one good hinge and one wired one
    x0, x1, uh = -19.5, 4.6, 0.735
    at, turn = hinge(w, x0, x1, uh)
    turn = (0.10, turn[1] + 0.045, turn[2])
    flap = b.node("flap", at, turn)
    with flap.placed(in_node(Vector(at), (0, hinge(w, x0, x1, uh)[1][1], turn[2]))):
        section(flap, "Hardware", w, x0 + 0.3, x1 - 0.3, uh + 0.005, uh + 0.05, 8, 3)
        for x in span(x0 + 0.5, x1 - 0.5, 6):
            section(flap, "Hardware", w, x - 0.25, x + 0.25, uh + 0.02, 0.995, 1, 8, 0.05)
        pipe(
            flap,
            "Detail",
            [w.mid(x, u_) for x, u_ in ((x0, 0.99), (x0 + 4, 1.05), (x0 + 9, 1.01), (x0 + 12.5, 0.91), (x0 + 17, 0.96), (x1, 0.99))],
            0.25,
            8,
            3,
        )
        torn(flap, "Primary", skin(x0, x0 + 9.4, uh + 0.012, 1.05, 1), 9, 6, 0.22, jag=0.35, seed=41)
        torn(flap, "Red", skin(x0 + 9.0, x0 + 16.4, uh + 0.012, 0.9, 1), 8, 6, 0.22, holes=[(0.55, 0.4, 0.17)], jag=0.55, seed=42)
        torn(flap, "Secondary", skin(x0 + 17.0, x1, uh + 0.012, 0.99, 1), 8, 6, 0.22, jag=0.4, seed=43)
        panel(flap, "Primary", w, x0, x1, uh + 0.012, 0.95, -1, 0.22, 0.02, 10, 5)
        for x in (x0 + 1.5, x0 + 7.5, x0 + 13.0, x1 - 1.6):
            bolts(flap, w, x, uh + 0.05, x, 0.93, 4, 1, 0.2, 0.08)
        patch(flap, "Red", w.frame(x0 + 5.0, 0.87, 1, 0.24), 3.4, 2.3, 44, 0.4)
        for x in (x0 + 3.0, x1 - 3.0):  # the horns that the rams push
            a = w.pt(x, 0.83, -1)
            flap.slab(
                "Hardware",
                frame((x - 0.25, a.y, a.z), (0, 1, 0), (0, 0, 1)),
                [(-1.1, 0.3), (1.1, 0.3), (0.5, -1.5), (-0.4, -1.5)],
                0.5,
                0.08,
            )
    for x in (x0 + 1.0, (x0 + x1) / 2, x1 - 1.0):  # strap hinges
        h = w.mid(x, uh - 0.004)
        d = (w.mid(x1, uh) - w.mid(x0, uh)).normalized()
        spun(p, "Detail", h - d * 0.9, h + d * 0.9, [(0, 0.45), (0.06, 0.62), (0.94, 0.62), (1, 0.45)], 12)
        for side in (1, -1):
            strap(p, [w.pt(x, uh - 0.09, side, 0.3), w.pt(x, uh - 0.035, side, 0.5), w.pt(x, uh + 0.004, side, 0.25)], 0.8, (1, 0, 0))
    wire(p, w.mid(x1 - 3.2, uh), w.mid(x1 - 1.4, uh), 0.9, 6, 0.14)
    for x in (x0 + 3.0, x1 - 3.0):
        a, c = w.pt(x, 0.57, -1, 0.55), w.pt(x, 0.82, -1, 1.15)
        p.piston(a, c, 0.62, 0.45)
        p.slab("Hardware", w.frame(x, 0.57, -1), box(-0.9, -0.7, 0.9, 0.7, 0.2), 0.75, 0.12)

    # ---- the aileron: whole, one sheet of each of two colours, its own ram and hinges
    u = 0.735
    for x in span(7.4, 27.4, 6):
        section(p, "Hardware", w, x - 0.2, x + 0.2, u + 0.02, 0.995, 1, 7, 0.05)
    section(p, "Hardware", w, 7.2, 27.6, u + 0.006, u + 0.05, 8, 3)
    pipe(
        p,
        "Detail",
        [
            w.mid(x, u_) + Vector((0, 0, z))
            for x, u_, z in ((7.0, 0.99, 0), (11.5, 1.04, 0.25), (16.4, 1.05, 0.4), (19, 0.95, -0.1), (23.5, 0.93, 0.15), (27.8, 0.98, 0))
        ],
        0.22,
        8,
        3,
    )
    panel(p, "Primary", w, 7.0, 16.6, u + 0.012, 1.06, 1, 0.2, 0.02, 6, 5, bend=lambda a, c: 0.55 * c * a)
    panel(p, "Secondary", w, 17.1, 27.8, u + 0.012, 0.93, 1, 0.2, 0.03, 6, 5, bend=lambda a, c: 0.6 * c * (1 - a) - 0.1 * c)
    panel(p, "Red", w, 7.0, 27.8, u + 0.012, 0.95, -1, 0.2, 0.02, 10, 5)
    bolts(p, w, 8.0, 0.82, 26.8, 0.82, 9, 1, 0.2, 0.05)
    for x in (8.2, 17.0, 26.6):
        h = w.mid(x, u - 0.004)
        spun(
            p,
            "Detail",
            h - Vector((0.7, -0.2, -0.04)),
            h + Vector((0.7, -0.2, -0.04)),
            [(0, 0.35), (0.1, 0.48), (0.9, 0.48), (1, 0.35)],
            10,
        )
        for side in (1, -1):
            strap(p, [w.pt(x, u - 0.09, side, 0.24), w.pt(x, u - 0.03, side, 0.38), w.pt(x, u + 0.02, side, 0.2)], 0.6, (1, 0, 0))
    p.piston(w.pt(13.0, 0.55, -1, 0.4), w.pt(13.0, 0.85, -1, 0.7), 0.5, 0.45)
    p.slab("Hardware", w.frame(13.0, 0.55, -1), box(-0.8, -0.6, 0.8, 0.6, 0.2), 0.55, 0.1)

    # ---- the tip: a bent tube bow, and a fin cut from a road sign
    bow = [w.mid(25.6, 0.0), w.mid(27.6, 0.01), w.mid(29, 0.14), w.mid(29, 0.5) + Vector((0.5, 0, 0)), w.mid(29, 0.86), w.mid(28.2, 0.99)]
    pipe(p, "Detail", bow, 0.45, 10, 6)
    tip = w.mid(28.6, 0.5)
    fin = frame((28.74, tip.y, tip.z), (0, 1, 0), (0, 0, 1))
    p.slab("Secondary", fin, [(-4.4, -0.9), (2.6, -0.6), (0.2, 2.8), (-3.2, 3.0)], 0.4, 0.1)
    p.slab("Hardware", fin @ Matrix.Translation((0, 0, 0.35)), box(-3.4, 0.3, 0.6, 1.1, 0.2), 0.14, 0.04)
    for y, z in ((-3.4, -0.2), (1.2, 0.0), (-2.6, 2.3), (-0.2, 2.2)):
        p.bolt(fin, y, z, 0.4, 0.24, "Detail")
    wire(p, (28.82, tip.y - 1.5, tip.z - 0.6), (28.9, tip.y - 1.5, tip.z + 0.8), 0.5, 4, 0.11)

    # ---- bracing: two struts under the wing and crossed wires on top, from the mount's corners
    for y, u in ((8.0, 0.16), (-4.0, 0.68)):
        a, c = Vector((-27.6, y, -4.4)), w.pt(4.2, u, -1, 0.35)
        beam(p, "Secondary", a, c, 0.75, 1.25)
        for e, d in ((a, c - a), (c, a - c)):
            d.normalize()
            spun(p, "Hardware", e, e + d * 2.0, [(0, 0.9), (0.8, 0.95), (1, 0.7)], 10)
            wire(p, e + d * 2.0, e + d * 3.2, 0.75, 5, 0.12)
        p.slab("Hardware", w.frame(4.2, u, -1), box(-1.1, -0.9, 1.1, 0.9, 0.3), 0.55, 0.12)
        top, end = Vector((-27.4, y, 4.75)), w.pt(13.8, 0.16 if y > 0 else 0.68, 1, 0.35)
        pipe(p, "Detail", [top, end], 0.17, 6, 1)
        mid_ = top.lerp(end, 0.3)
        d = (end - top).normalized()
        spun(p, "Accent", mid_ - d * 0.9, mid_ + d * 0.9, [(0, 0.18), (0.2, 0.42), (0.8, 0.42), (1, 0.18)], 8)
        for e in (top, end):
            p.slab("Hardware", frame(e - Vector((0, 0, 0.5)), (1, 0, 0), (0, 1, 0)), box(-0.6, -0.45, 0.6, 0.45, 0.15), 0.7, 0.1)
    pipe(p, "Detail", [Vector((-22, 6.2, -3.6)), w.pt(4.2, 0.68, -1, 0.5)], 0.13, 6, 1)
    pipe(p, "Detail", [Vector((-22, -3.0, -3.6)), w.pt(4.2, 0.16, -1, 0.5)], 0.13, 6, 1)
    # fuel line and a feed to the fan's motor, along the underside
    braid(p, [Vector((-28.4, 4.0, -2.4)), Vector((-20, 3.5, -4.3)), w.pt(-13.5, 0.5, -1, 0.7), Vector((cx - 1.4, cy, lo - 0.2))], 0.34)
    braid(p, [Vector((-28.4, -2.0, -2.4)), Vector((-21, -5.5, -4.0)), w.pt(-14, 0.66, -1, 0.6), w.pt(-6, 0.7, -1, 0.5)], 0.28)
    chips(p, 40, 3, "Primary", 1.1)
    chips(p, 34, 5, "Secondary", 1.1)
    chips(p, 24, 6, "Red", 1.0)
    return game(b, light={"*": 0.62}, poses={"flap": 0.07}, spin=FAN)
