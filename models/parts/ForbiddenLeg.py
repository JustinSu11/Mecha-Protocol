"""Worldstrider: a leg that carries a small world in its thigh, with a compass star on the knee and twin moon blades behind the shin.

The world hangs in the rings of an armillary sphere (https://en.wikipedia.org/wiki/Armillary_sphere), and the knee guard is the star
of a compass rose (https://en.wikipedia.org/wiki/Compass_rose). The bent mech leg follows Phantom Brigade
(https://store.steampowered.com/app/553540), MechWarrior 5 (https://store.steampowered.com/app/784080) and MechWarrior Online
(https://store.steampowered.com/app/342200). y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1), ankle (0,-2.6,-18),
sole z = -25."""

from contextlib import contextmanager

from kit.kit import inset
from kit.remake import *  # noqa: F403
from kit.remake import linear
from mathutils import kdtree

GRADE = "Forbidden"
PAINTS = dict(
    Primary="#2a2145",  # near-black violet
    Secondary="#1c9fab",  # cyan enamel
    Accent="#d6b06a",  # gold
    Hardware="#0e0d14",
    Detail="#7f7b96",
    Glow="#ffdcfb",
)
GLOW = "#ffdcfb"
PLAIN = 10500


def meshes():
    out = {}
    for node, cap in (("thigh", "Thigh"), ("shin", "Shin"), ("foot", "Foot")):
        for channel, holds in (
            ("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Accent", "Gold", "Copper")),
            ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",)),
        ):
            out[f"{channel}.{cap}"] = [(f"keep{node}", holds), (f"keepair{node}", holds), (f"trim{node}", holds), (node, holds)]
    return out


MESHES = meshes()
V = Vector
Xv, Yv, Zv = V(X), V(Y), V(Z)
HIP, KNEE, ANKLE = V((0, -1.5, 19.5)), V((0, 2.6, 1.0)), V((0, -2.6, -18.6))

# ---------------------------------------------------------------- light: every point of a glowing mesh gets its own color

TINTS, TREE = [], [None, None]


def hex_(code):
    return tuple(int(code[i : i + 2], 16) / 255 for i in (1, 3, 5))


def blend(colors, t):
    """A color on the way through these, 0 to 1."""
    t = min(max(t, 0.0), 0.9999) * (len(colors) - 1)
    a, b, u = colors[int(t)], colors[int(t) + 1], t - int(t)
    return tuple(i + (j - i) * u for i, j in zip(a, b))


def tinted(glow):
    paint = linear(glow)

    def shade(at, _normal):
        if TREE[0] is None:
            TREE[0] = kdtree.KDTree(len(TINTS))
            for i, (co, _) in enumerate(TINTS):
                TREE[0].insert(co, i)
            TREE[0].balance()
        # The kit squeezes a part that is a little too big, and the colors were noted before that.
        color = TINTS[TREE[0].find([a / b for a, b in zip(at, TREE[1].squeezed)])[1]][1]
        code = "#" + "".join(f"{round(255 * min(1, max(0, c))):02x}" for c in color)
        return tuple(min(1, a / b) for a, b in zip(linear(code), paint))

    return shade


def clouds(at, size=0.5, seed=0.0):
    q = V(at) * size + V((seed, seed * 1.7, -seed))
    return 0.5 + 0.8 * noise.noise(q) + 0.45 * noise.noise(q * 2.3) + 0.25 * noise.noise(q * 5.1)


# ---------------------------------------------------------------- the tools that the three legs share


def spot(f, x, y, z):
    return f(x, y, z) if callable(f) else f @ V((x, y, z))


def flank(s, x):
    """A place on the left or right side: (forward, up, out)."""
    return lambda y, z, d: V((s * (x + d), y, z))


def middle(y, z, d):
    """A place on the middle plane: (forward, up, sideways)."""
    return V((d, y, z))


def arcs(c, r, a0, a1, n):
    return [(c[0] + math.cos(math.radians(a0 + (a1 - a0) * i / n)) * r, c[1] + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * r) for i in range(n + 1)]


def ccw(points):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    return list(points) if area > 0 else list(points)[::-1]


def pull(points, d):
    """The outline, `d` further in."""
    return [tuple(p) for p in inset(ccw(points), d)]


class Limb:
    """`k` is all that is left far away, as clean low shapes. `o` only shows close up."""

    def __init__(self, name, colors, sky):
        self.b = Remake(name, (12, 16, 50), colors, MESHES)
        self.b.shine = dict(Primary=(0.5, 0.35), Secondary=(0.4, 0.35), Accent=(0.9, 0.3), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
        self.nodes, self.sky, self.count = {}, sky, 0
        for seg in ("thigh", "shin", "foot"):
            self.nodes[seg] = [self.b.node(f"keep{seg}", soft=0), self.b.node(seg, soft=0), self.b.node(f"trim{seg}", soft=0, ornament=True)]
            self.nodes[seg].append(self.b.node(f"keepair{seg}", soft=0))
            self._inside_out(self.nodes[seg][3])
        self.k = self.m = self.o = self.air = None
        TINTS.clear()
        TREE[:] = [None, self.b]

    @staticmethod
    def _inside_out(part):
        """What is in this node looks inward, so a ball of it shows as a bright line around whatever it holds."""
        own = part.finish

        def finish():
            made, gone = own()
            for o in made:
                o.data.flip_normals()
            return made, gone

        part.finish = finish

    def on(self, seg, core):
        """Everything after this belongs to this piece of the leg. A mesh needs one plain block besides what is kept, or the far model
        would keep the ornaments: they hide at `core`."""
        self.k, self.m, self.o, self.air = self.nodes[seg]
        for i, ch in enumerate(("Hardware", "Accent", "Primary", "Secondary")):
            self.m.slab(ch, Matrix.Translation(core), box(-0.4 - i * 0.03, -0.4 - i * 0.03, 0.4 + i * 0.03, 0.4 + i * 0.03), 0.7 + i * 0.05, 0.05)
        with self.tint(hex_("#401040")):
            self.m.slab("Glow", Matrix.Translation(core), box(-0.36, -0.36, 0.36, 0.36), 0.62, 0.05)

    @contextmanager
    def tint(self, color):
        """The light that is built inside gets this color, or what the function says for each of its points."""
        start = [(q, len(q.mesh["Glow"].verts)) for q in (self.k, self.m, self.o, self.air)]
        yield
        for q, n in start:
            verts = q.mesh["Glow"].verts
            verts.ensure_lookup_table()
            for v in verts[n:]:
                TINTS.append((v.co.copy(), color(v.co) if callable(color) else color))

    @contextmanager
    def close(self):
        """What is built inside only shows close up."""
        far, self.k = self.k, self.o
        yield
        self.k = far

    # Flat pieces. `f` is a frame, or a function of (across, up, out).

    def rows(self, q, ch, rows, caps=True):
        q.loft(ch, FLAT, [[tuple(p) for p in row] for row in rows], caps)

    def net(self, q, ch, rows, start=False, end=False, wrap=True):
        """Rows of points joined to a skin that is open where nobody can look: at its ends, and between the last and the first point of
        a row that doesn't `wrap`."""
        bm = q.mesh[ch]
        made = [[bm.verts.new(p) for p in row] for row in rows]
        n = len(made[0])
        for a, b in zip(made, made[1:]):
            for i in range(n if wrap else n - 1):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        if start:
            bm.faces.new(made[0][::-1])
        if end:
            bm.faces.new(made[-1])

    def turn(self, ch, a, b, prof, sides=8, start=False, end=False, q=None):
        """A lathed piece from a to b whose ends stay open where they sit in another piece."""
        f, long = along(a, b), (V(b) - V(a)).length
        self.net(q or self.k, ch, [[f @ V((math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, t * long)) for i in range(sides)] for t, r in prof], start, end)

    def prism(self, q, ch, f, outline, z0, z1, back=True):
        self.net(q, ch, [[spot(f, x, y, z) for x, y in outline] for z in (z0, z1)], back, True)

    def slab(self, q, ch, f, outline, z0, z1, c=0.14, both=False):
        edge, top = ccw(outline), pull(outline, c)
        steps = ([(top, z0), (edge, z0 + c)] if both else [(edge, z0)]) + [(edge, z1 - c), (top, z1)]
        self.rows(q, ch, [[spot(f, x, y, z) for x, y in line] for line, z in steps])

    def inlay(self, f, outline, z, ch="Secondary", high=0.2):
        """Enamel let into a plate."""
        a, b = ccw(outline), pull(outline, 0.08)
        self.net(self.k, ch, [[spot(f, x, y, z + d) for x, y in line] for line, d in ((a, -0.1), (b, high))], end=True)

    def tray(self, f, outline, t=0.45, lip=0.15, ch="Primary", rim="Accent", c=0.14, back=0.2, both=False, q=None):
        """A dark plate in a thin gold tray, so that its edge shines."""
        q = q or self.k
        self.prism(q, rim, f, pull(outline, -lip), -t * 0.45 if both else -0.12, t * 0.45)
        self.slab(q, ch, f, outline, -t if both else -back - 0.12, t, c, both)

    def rim(self, q, f, outline, z0, z1, wide=0.16, ch="Accent"):
        """A raised frame along the inside of an outline. Its low inner wall only shows close up."""
        a, b = ccw(outline), pull(outline, wide)
        for own, steps in ((q, ((a, z0), (a, z1), (b, z1))), (self.o, ((b, z1), (b, z0)))):
            self.net(own, ch, [[spot(f, x, y, z) for x, y in s] for s, z in steps])

    def window(self, f, outline, z=0.0, tone=None, stars=6, wide=0.15, high=0.2, glass=0.05):
        """A window that light shows through, in a gold frame, with stars in it."""
        outline = ccw(outline)
        self.count += 1
        mid = sum((V(p) for p in outline), V((0, 0))) / len(outline)
        with self.tint(tone or self.sky):
            bm = self.k.mesh["Glow"]
            edge, top = [bm.verts.new(spot(f, x, y, z + glass)) for x, y in outline], bm.verts.new(spot(f, mid.x, mid.y, z + glass + 0.02))
            for i, v in enumerate(edge):
                bm.faces.new((v, edge[(i + 1) % len(edge)], top))
            line = []  # close up: finer glass, with room for clouds
            for a, b in zip(outline, outline[1:] + outline[:1]):
                a, b = V(a), V(b)
                cuts = max(1, round((b - a).length / 0.45))
                line += [a.lerp(b, i / cuts) for i in range(cuts)]
            self.net(self.o, "Glow", [[spot(f, *(mid + (q - mid) * k), z + glass + 0.05) for q in line] for k in (0.97, 0.78, 0.58, 0.38, 0.18)], end=True)
        self.rim(self.k, f, pull(outline, -wide * 0.7), z - 0.14, z + high, wide)
        dice = random.Random(self.count)
        with self.tint((1.0, 0.95, 1.0)):
            for _ in range(stars):
                p = mid.lerp(V(outline[dice.randrange(len(outline))]), dice.uniform(0.1, 0.7))
                r = dice.choice((0.05, 0.07, 0.11))
                self.prism(self.o, "Glow", f, [(p.x + r, p.y), (p.x, p.y + r), (p.x - r, p.y), (p.x, p.y - r)], z, z + glass + 0.11)

    def window3(self, points, out, tone=None, stars=6, z=0.0, **more):
        """A window through these points in space."""
        points = [V(p) for p in points]
        mid = sum(points, V((0, 0, 0))) / len(points)
        n = V((0, 0, 0))
        for a, b in zip(points, points[1:] + points[:1]):
            n += (a - mid).cross(b - mid)
        n = n.normalized() if n.dot(V(out)) > 0 else -n.normalized()
        right = points[1] - points[0]
        right = (right - n * right.dot(n)).normalized()
        f = face(mid, right, n.cross(right), n)
        back = f.inverted()
        self.window(f, [tuple((back @ p).to_2d()) for p in points], z, tone, stars, **more)
        return f

    def dome(self, place, line, tone=None, stars=8, frame=0.15, snap=False, high=0.07):
        """A window that follows a curved plate. `line` is its outline in the plate's own (u, v). With `snap` its frame bends exactly
        where the plate does."""
        line = [V(p) for p in line]
        if snap:
            whole = []
            for a, b in zip(line, line[1:] + line[:1]):
                cuts = [(x - a.y) / (b.y - a.y) for x in place.folds if abs(b.y - a.y) > 1e-6]
                cuts += [(x - a.x) / (b.x - a.x) for x in getattr(place, "sides", ()) if abs(b.x - a.x) > 1e-6]
                whole += [a] + [a.lerp(b, t) for t in sorted(cuts) if 0.08 < t < 0.92]
            line = whole
        mid = sum(line, V((0, 0))) / len(line)
        self.count += 1
        at = lambda p, k, lift: place(*(mid + (p - mid) * k), lift)
        cuts = 3 if snap else 5
        fine = [a.lerp(b, i / cuts) for a, b in zip(line, line[1:] + line[:1]) for i in range(cuts)]
        with self.tint(tone or self.sky):
            self.net(self.k, "Glow", [[at(p, k, lift) for p in line] for k, lift in ((1, -0.12), (1, high), (0.5, high))], True, True)
            self.net(self.o, "Glow", [[at(p, k, lift) for p in fine] for k, lift in ((1.04, -0.08), *((k, high + 0.06) for k in (0.95, 0.76, 0.57, 0.38, 0.19)))], True, True)
        self.rib([at(p, 1, 0.08) for p in line + line[:1]], frame * 1.1 if snap else frame, sides=3 if snap else 4)
        dice = random.Random(self.count)
        with self.tint((1.0, 0.95, 1.0)):
            for _ in range(stars):
                p, k, r = dice.choice(fine), dice.uniform(0.1, 0.8), dice.choice((0.05, 0.07, 0.1))
                c = at(p, k, high + 0.06)
                spun(self.o, "Glow", c, c + (at(p, k, 1) - c).normalized() * 0.08, [(0, r), (1, r)], 4)

    def strokes(self, q, ch, place, lines, low=-0.15, high=0.2):
        """Flat strokes on a curved plate, each four points of its (u, v): two at its start and two at its end. They bend with it."""
        for line in lines:
            a, b, c, d = (V(p) for p in line)
            cuts = [t for t in ((x - a.y) / (d.y - a.y) for x in place.folds if abs(d.y - a.y) > 0.05) if 0.05 < t < 0.95]
            pairs = [(a.lerp(d, t), b.lerp(c, t)) for t in [0, *sorted(cuts), 1]]
            self.rows(q, ch, [[place(*m, low), place(*n, low), place(*n, high), place(*m, high)] for m, n in pairs])

    def starlet(self, f, c, r, z, ch="Accent", q=None, rays=4, long=(1.0, 0.45), turn=0.0):
        """A small raised compass star."""
        n = rays * 4
        line = []
        for i in range(n):
            a = TAU * i / n + turn
            k = r * (0.17 if i % 2 else long[0] if i % 4 == 0 else long[1])
            line.append((c[0] + math.cos(a) * k, c[1] + math.sin(a) * k))
        self.net(q or self.o, ch, [[spot(f, x, y, h) for x, y in line] for h in (z - 0.08, z + 0.06)] + [[spot(f, c[0] + (x - c[0]) * 0.1, c[1] + (y - c[1]) * 0.1, z + 0.2) for x, y in line]], end=True)

    def trace(self, f, points, z, dots=(0, -1), w=0.1, ch="Accent"):
        """A thin gold line inlaid on a plate, with a stud at its ends. Only close up."""
        for a, b in zip(points, points[1:]):
            a, b = V(a), V(b)
            d = (b - a).normalized() * w / 2
            n = V((-d.y, d.x))
            self.prism(self.o, ch, f, [a - d - n, b + d - n, b + d + n, a - d + n], z - 0.06, z + 0.07)
        for i in dots:
            x, y = points[i]
            self.prism(self.o, ch, f, [(x + math.cos(TAU * j / 8) * w * 1.9, y + math.sin(TAU * j / 8) * w * 1.9) for j in range(8)], z - 0.06, z + 0.14)

    def nut(self, f, x, y, z, r=0.22, ch="Accent", q=None):
        a, b = spot(f, x, y, z), spot(f, x, y, z + 1)
        self.bolt(a, b - a, r, ch, q)

    def bolt(self, at, way, r=0.22, ch="Accent", q=None):
        """A six-sided bolt on a dark washer."""
        at, way = V(at), V(way).normalized()
        spun(q or self.o, ch, at - way * 0.15, at + way * r * 0.9, [(0, r), (0.75, r), (1, r * 0.7)], 6)
        if not q:
            spun(self.o, "Hardware", at - way * 0.15, at + way * r * 0.3, [(0, r * 1.5), (1, r * 1.35)], 8)

    def vent(self, f, w, h, n, z=0.0, ch="Detail"):
        """A dark opening with thick slats."""
        self.rim(self.k, f, box(-w / 2, -h / 2, w / 2, h / 2, min(w, h) * 0.15), z - 0.1, z + 0.22, 0.16, "Accent")
        self.prism(self.k, "Hardware", f, box(-w / 2 + 0.08, -h / 2 + 0.08, w / 2 - 0.08, h / 2 - 0.08), z - 0.1, z + 0.05, False)
        step = (h - 0.4) / n
        for i in range(n):
            y = -h / 2 + 0.2 + step * (i + 0.5)
            self.prism(self.k, ch, f, box(-w / 2 + 0.22, y - step * 0.26, w / 2 - 0.22, y + step * 0.26), z, z + 0.17)

    def holed(self, f, outline, c, r, t=0.5, back=0.4, lip=0.16, ch="Primary", rim="Accent", n=12):
        """A plate with a round window cut out of it, a gold edge outside and a gold ring around the hole."""
        outline = ccw(outline)
        c = V(c)
        turns = sorted([math.atan2(p[1] - c.y, p[0] - c.x) for p in outline] + [TAU * i / n - math.pi + 0.1 for i in range(n)])
        turns = [a for i, a in enumerate(turns) if i == 0 or a - turns[i - 1] > 0.13]

        def far(a, line):
            d = V((math.cos(a), math.sin(a)))
            best = 0
            for p, q in zip(line, line[1:] + line[:1]):
                p, e = V(p) - c, V(q) - V(p)
                det = d.x * e.y - d.y * e.x
                if abs(det) > 1e-9:
                    u, w = (p.x * e.y - p.y * e.x) / det, (p.x * d.y - p.y * d.x) / det
                    if u > 0 and -1e-6 <= w <= 1 + 1e-6:
                        best = max(best, u)
            return c + d * best

        inner = pull(outline, 0.15)
        circle = lambda k: [c + V((math.cos(a), math.sin(a))) * k for a in turns]
        edge, top = [far(a, outline) for a in turns], [far(a, inner) for a in turns]
        steps = ((edge, -back - 0.12), (edge, t - 0.15), (top, t), (circle(r), t), (circle(r), -back - 0.12))
        self.rows(self.k, ch, [[spot(f, p[0], p[1], z) for p in line] for line, z in steps], False)
        out, low = pull(outline, -lip), pull(outline, 0.3)
        self.rows(self.k, rim, [[spot(f, x, y, z) for x, y in s] for s, z in ((low, -0.12), (out, -0.12), (out, t * 0.5), (low, t * 0.5))], False)
        self.hoop(self.k, rim, f, c, r - 0.12, r + 0.32, t - 0.1, t + 0.22, 14)
        return c

    def hoop(self, q, ch, f, c, r0, r1, z0, z1, sides=16, inside=True):
        """A flat ring on a face."""
        a = [(math.cos(TAU * i / sides), math.sin(TAU * i / sides)) for i in range(sides)]
        self.net(q, ch, [[spot(f, c[0] + x * r, c[1] + y * r, z) for x, y in a] for r, z in ((r1, z0), (r1, z1), (r0, z1), (r0, z0))[: 4 if inside else 3]])

    def disc(self, q, ch, f, c, r, z0, z1, sides=14, top=0.9):
        a = [(math.cos(TAU * (i + 0.5) / sides), math.sin(TAU * (i + 0.5) / sides)) for i in range(sides)]
        self.net(q, ch, [[spot(f, c[0] + x * k, c[1] + y * k, z) for x, y in a] for k, z in ((r, z0), (r, z1 - 0.1), (r * top, z1))], end=True)

    def gear(self, q, ch, f, c, r, teeth, z0, z1, deep=0.3, inner=0.6):
        """A toothed ring on a face."""
        line = []
        for i in range(teeth):
            for t, k in ((0.0, r - deep), (0.14, r), (0.44, r), (0.58, r - deep)):
                a = TAU * (i + t) / teeth
                line.append((math.cos(a), math.sin(a), k))
        self.rows(q, ch, [[spot(f, c[0] + x * (k if out else r * inner), c[1] + y * (k if out else r * inner), z) for x, y, k in line] for out, z in ((0, z0), (1, z0), (1, z1), (0, z1))], False)

    def ticks(self, f, c, r0, r1, n, z, w=0.08, big=0, ch="Accent", q=None, turn=0.0):
        """The marks of a dial. Every `big`th is longer and wider."""
        for i in range(n):
            a = TAU * i / n + turn
            d, e = V((math.cos(a), math.sin(a))), V((-math.sin(a), math.cos(a)))
            wide, low = (w * 2, r0 - (r1 - r0) * 0.5) if big and i % big == 0 else (w, r0)
            p = V(c)
            self.prism(q or self.o, ch, f, [p + d * low - e * wide, p + d * r1 - e * wide, p + d * r1 + e * wide, p + d * low + e * wide], z - 0.05, z + 0.09)

    # Curved armor

    def keel(self, rows, t=0.45, crown=0.3, bend=0.2, ch="Primary", rim="Accent", lip=0.16, side=Xv, spine="Accent", grow=0.16):
        """A plate that is bent across, with a ridge down its middle and a gold edge around it. `rows` run along it as (middle, half
        its width, the way out). Returns place(u, v, lift): u across from -1 to 1, v along from 0 to 1, lift over the skin."""
        rows = [(V(c), w, V(o).normalized()) for c, w, o in rows]
        n = len(rows) - 1

        def pt(i, u, d, wide=0.0, slide=0.0):
            c, w, o = rows[i]
            way = (rows[min(i + 1, n)][0] - rows[max(i - 1, 0)][0]).normalized()
            return c + way * slide + side * u * (w + wide) + o * (d - bend * w * u * u)

        low = [(-1, -0.3), (-1, t * 0.55), (-0.84, t), (0, t + crown), (0.84, t), (1, t * 0.55), (1, -0.3)]
        self.rows(self.k, ch, [[pt(i, u, d) for u, d in low] for i in range(n + 1)])
        if rim:
            edge = [(-1, -0.2), (-1, t * 0.42), (0, t * 0.42), (1, t * 0.42), (1, -0.2)]
            self.net(self.k, rim, [[pt(i, u, d, lip, -grow if i == 0 else grow if i == n else 0) for u, d in edge] for i in range(n + 1)], wrap=False)
            for i, slide in ((0, -grow), (n, grow)):  # the gold ends
                self.net(self.k, rim, [[pt(i, u, d, lip, slide) for u in (-1, 0, 1)] for d in (t * 0.42, -0.2)], wrap=False)

        def place(u, v, lift=0.0):
            x = min(max(v, 0), 0.99999) * n
            i = int(x)
            d = lift + (t + crown * (1 - abs(u) / 0.84) if abs(u) < 0.84 else t - (abs(u) - 0.84) * t * 2.8)
            return pt(i, u, d).lerp(pt(i + 1, u, d), x - i)

        place.folds = [i / n for i in range(1, n)]
        if spine:
            self.rib([place(0, 0.06 + 0.88 * i / (n + 1), 0.0) for i in range(n + 2)], 0.17, spine)
        return place

    def rib(self, points, r, ch="Accent", sides=3, q=None):
        return pipe(q or self.k, ch, points, r, sides, 1)

    def pane(self, place, u0, u1, v0, v1, out, cut=0.0, **more):
        """A window on a curved plate, between u0 and u1 across and v0 and v1 along."""
        points = [place(u0, v0), place(u1, v0 + cut), place(u1, v1 - cut), place(u0, v1)]
        rise = max(0, *((place(u, (v0 + v1) / 2) - sum(points, V((0, 0, 0))) / 4).dot(V(out).normalized()) for u in (u0, (u0 + u1) / 2, u1)))
        self.window3(points, out, z=min(rise, 0.3), **more)

    def studs(self, place, spots, r=0.2, ch="Accent"):
        for u, v in spots:
            self.bolt(place(u, v, -0.02), place(u, v, 1) - place(u, v, 0), r, ch)

    # Round pieces

    def arc(self, q, ch, place, r0, r1, a0, a1, z0, z1, n=6, c=0.0):
        """A piece of a ring in a frame, angles in degrees."""
        cut = [(r0, z0), (r1 - c, z0), (r1, z0 + c), (r1, z1 - c), (r1 - c, z1), (r0, z1)] if c else [(r0, z0), (r1, z0), (r1, z1), (r0, z1)]
        whole = abs(a1 - a0) >= 359.9
        turns = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n if whole else n + 1)]
        self.rows(q, ch, [[place @ V((math.cos(a) * r, math.sin(a) * r, z)) for r, z in cut] for a in turns], not whole)

    def ball(self, q, ch, c, r, sides, rows, squash=1.0):
        c = V(c)
        rings = [[c + V((math.sin(b) * math.cos(TAU * i / sides), math.sin(b) * math.sin(TAU * i / sides), math.cos(b) * squash)) * r for i in range(sides)]
                 for b in (math.pi * (k + 0.35) / (rows + 0.7) for k in range(rows + 1))]
        self.rows(q, ch, rings)

    def collar(self, c, d, r, half=0.4, ch="Accent", sides=8):
        c, d = V(c), V(d).normalized()
        self.turn(ch, c - d * half, c + d * half, [(0, r), (1, r)], sides, True, True)
        spun(self.o, ch, c - d * (half + 0.04), c + d * (half + 0.04), [(0, r * 0.9), (0.2, r * 1.08), (0.4, r * 1.08), (0.45, r * 1.0), (0.55, r * 1.0), (0.6, r * 1.08), (0.8, r * 1.08), (1, r * 0.9)], 18)
        side = d.orthogonal().normalized()
        for s in (-1, 1):
            self.bolt(c + side * s * r * 1.02, side * s, 0.16, "Detail")

    def post(self, a, b, r, clamps=3, ch="Hardware", sides=6, band="Accent", sink=(0, 0), feet=True):
        """A strut with collars and a foot at both ends. `sink` is how deep each end sits in another piece, so its foot stands on it."""
        a, b = V(a), V(b)
        d = (b - a).normalized()
        self.turn(ch, a, b, [(0, r), (1, r)], sides, r > 0.9, r > 0.9)
        for i in range(clamps):
            self.collar(a.lerp(b, (i + 1) / (clamps + 1)), d, r * 1.45, 0.32, band, sides)
        for e, s, deep in ((a, 1, sink[0]), (b, -1, sink[1])) if feet else ():
            e = e + d * s * deep
            spun(self.o, "Detail", e, e + d * s * r * 1.2, [(0, r * 1.6), (0.5, r * 1.6), (1, r * 1.25)], 14)
        long = (b - a).length
        for i in range(int(long / 0.5)):
            c = a + d * 0.5 * (i + 0.5)
            spun(self.o, "Detail" if i % 5 == 2 else ch, c - d * 0.09, c + d * 0.09, [(0, r * 1.02), (0.5, r * 1.12), (1, r * 1.02)], 10)

    def lug(self, c, half, r, ch="Accent"):
        """An axle across the leg with a gold cap at both ends."""
        c = V(c)
        self.turn("Hardware", c - Xv * half, c + Xv * half, [(0, r), (1, r)], 8)
        for s in (-1, 1):
            e = c + Xv * s * half
            self.turn(ch, e - Xv * s * 0.3, e + Xv * s * 0.18, [(0, r * 1.35), (0.7, r * 1.35), (1, r * 1.05)], 6, True, True)
            self.bolt(e + Xv * s * 0.18, Xv * s, r * 0.45, "Detail")
            for x in (0.45, 0.7):
                spun(self.o, "Detail", c + Xv * s * half * x - Xv * 0.09, c + Xv * s * half * x + Xv * 0.09, [(0, r * 1.05), (0.5, r * 1.18), (1, r * 1.05)], 16)

    def ram(self, a, b, r=0.7, share=0.55):
        """A ram: dark barrel, gold gland, bright rod, and a knuckle at both ends."""
        k, o, a, b = self.k, self.o, V(a), V(b)
        d = (b - a).normalized()
        mid = a.lerp(b, share)
        self.turn("Hardware", a, mid, [(0, r), (1, r)], 8, True)
        self.turn("Accent", mid - d * 0.45, mid + d * 0.15, [(0, r * 1.25), (1, r * 1.25)], 6, True, True)
        self.turn("Accent", a.lerp(mid, 0.4) - d * 0.22, a.lerp(mid, 0.4) + d * 0.22, [(0, r * 1.22), (1, r * 1.22)], 6, True, True)
        self.turn("Detail", mid, b, [(0, r * 0.58), (1, r * 0.58)], 6)
        for e, s in ((a, 1), (b, -1)):
            self.turn("Detail", e - d * s * 0.2, e + d * s * 0.55, [(0, r * 1.12), (1, r * 1.12)], 6, True, True)
        long = (mid - a).length
        for i in range(int(long / 0.42)):
            c = a + d * 0.42 * (i + 0.5)
            spun(o, "Hardware", c - d * 0.1, c + d * 0.1, [(0, r * 1.0), (0.5, r * 1.12), (1, r * 1.0)], 14)
        spun(o, "Accent", mid - d * 0.5, mid + d * 0.2, [(0, r * 1.1), (0.15, r * 1.32), (0.4, r * 1.32), (0.5, r * 1.2), (0.6, r * 1.32), (0.85, r * 1.32), (1, r * 1.1)], 20)
        spun(o, "Detail", mid + d * 0.1, b, [(0, r * 0.6), (1, r * 0.6)], 16)

    def hose(self, points, r=0.3, ch="Detail", every=2.8, collar="Accent", far=True):
        """A braided hose with a collar on both ends and in between. Without `far` it only shows close up."""
        q = self.k if far else self.o
        path = pipe(q, ch, points, r, 5, 2)
        gone = every
        for a, b in zip(path, path[1:]):
            gone += (b - a).length
            if gone >= every:
                gone = 0.0
                d = (b - a).normalized()
                self.turn(collar, a - d * 0.05, a + d * 0.42, [(0, r * 1.5), (1, r * 1.5)], 5, True, True, q)
        for a, b in ((path[0], path[1]), (path[-1], path[-2])):
            d = (b - a).normalized()
            self.turn("Hardware", a - d * 0.25, a + d * 0.45, [(0, r * 1.8), (1, r * 1.6)], 5, True, True, q)
        fine = curve([V(p) for p in points], 6)
        long = sum((b - a).length for a, b in zip(fine, fine[1:]))
        for i in range(int(long / 0.34)):
            x = (i + 0.5) / int(long / 0.34) * (len(fine) - 1)
            a, b = fine[int(x)], fine[min(int(x) + 1, len(fine) - 1)]
            if (b - a).length > 0.01:
                c, d = a.lerp(b, x - int(x)), (b - a).normalized()
                spun(self.o, ch, c - d * 0.08, c + d * 0.08, [(0, r * 1.02), (0.5, r * 1.2), (1, r * 1.02)], 8)

    def drum(self, at, r, half, gem=None, gemtone=None, teeth=20, ends=True):
        """A joint: a black ribbed barrel with gold bands, and on both ends a gold wheel around a dark dish with a jewel in it."""
        at = V(at)
        a, b = at - Xv * half, at + Xv * half
        self.turn("Hardware", a, b, [(0, r * 0.9), (0, r), (0.2, r), (0.22, r * 0.84), (0.78, r * 0.84), (0.8, r), (1, r), (1, r * 0.9)], 12)
        for t in (0.3, 0.5, 0.7):
            c = a.lerp(b, t)
            w, q = (0.3, None) if t == 0.5 else (0.18, self.o)
            self.turn("Accent" if t == 0.5 else "Detail", c - Xv * w, c + Xv * w, [(0, r * 0.82), (0, r * 0.95), (1, r * 0.95), (1, r * 0.82)], 12 if t == 0.5 else 24, q=q)
        for i in range(13):  # ribs, close up
            c = a.lerp(b, 0.24 + 0.52 * i / 12)
            spun(self.o, "Hardware", c - Xv * 0.07, c + Xv * 0.07, [(0, r * 0.85), (0.5, r * 0.925), (1, r * 0.85)], 24)
        for s in (-1, 1) if ends else ():
            f = flank(s, half)
            c = (at.y, at.z)
            for i in range(14):  # bolts around the shoulder
                t = TAU * (i + 0.5) / 14
                way = Yv * math.cos(t) + Zv * math.sin(t)
                self.bolt(at + Xv * s * half * 0.875 + way * r * 0.985, way, 0.17, "Accent" if i % 2 else "Detail")
            self.hoop(self.k, "Accent", f, c, r * 0.62, r * 0.9, -0.1, 0.22, 12, False)
            self.gear(self.o, "Accent", f, c, r * 0.99, teeth, -0.12, 0.16, 0.22)
            self.prism(self.k, "Hardware", f, [(c[0] + math.cos(TAU * i / 12) * r * 0.7, c[1] + math.sin(TAU * i / 12) * r * 0.7) for i in range(12)], 0.1, 0.34, False)
            self.hoop(self.k, "Accent", f, c, r * 0.36, r * 0.5, 0.2, 0.52, 10, False)
            self.ticks(f, c, r * 0.56, r * 0.66, 24, 0.34, 0.035, 6)
            if gem:
                with self.tint(gemtone or self.sky):
                    self.disc(self.k, gem, f, c, r * 0.38, 0.2, 0.56, 10, 0.5)
                    for q, w in ((self.o, 24),):  # a cut stone, close up
                        a = [(math.cos(TAU * i / w), math.sin(TAU * i / w)) for i in range(w)]
                        self.net(q, gem, [[spot(f, c[0] + x * r * k, c[1] + y * r * k, z) for x, y in a] for k, z in ((0.38, 0.42), (0.34, 0.58), (0.24, 0.66), (0.12, 0.7))], end=True)
                for i in range(8):  # held by claws
                    a = TAU * i / 8 + 0.2
                    d, e = V((math.cos(a), math.sin(a))), V((-math.sin(a), math.cos(a)))
                    self.prism(self.o, "Accent", f, [V(c) + d * r * k + e * w for k, w in ((0.4, -0.09), (0.4, 0.09), (0.24 if i % 2 else 0.3, 0.0))], 0.5, 0.78 if i % 2 else 0.72)

    def mount(self, ch="Accent"):
        """The top: a black turntable, a gold crown wheel and a bright line of light in the groove."""
        self.turn("Hardware", (0, 0, 25), (0, 0, 23.5), [(0, 4.45), (0.12, 4.75), (1, 4.75), (1, 4.4)], 16, True)
        self.turn(ch, (0, 0, 23.55), (0, 0, 22.95), [(0, 4.55), (0.8, 4.55), (1, 3.7)], 16)
        self.turn("Hardware", (0, 0, 23.0), (0, 0, 21.6), [(0, 3.8), (1, 2.9)], 10, end=True)
        for i in range(36):
            f = Matrix.Rotation(TAU * i / 36, 4, "Z") @ face((4.72, 0, 24.2), Y, Z, X)
            self.o.slab("Accent" if i % 3 == 0 else "Detail", f, box(-0.16, -0.42, 0.16, 0.42, 0.06), 0.16, 0.04)
        for i in range(18):
            a = TAU * (i + 0.5) / 18
            self.bolt((math.cos(a) * 4.5, math.sin(a) * 4.5, 23.3), (math.cos(a), math.sin(a), 0), 0.15, "Hardware")

    def spike(self, q, ch, points, radii, sides=5):
        """A closed horn with one ring at each point."""
        pipe(q, ch, points, lambda t: radii[round(t * (len(radii) - 1))], sides, 1)

    def core(self, points, radii, tone, seed=3, sides=8, hot=None):
        """The light inside: a faceted column, and close up bright strands that wind around it."""
        path = curve([V(p) for p in points], 3)
        rnd = random.Random(seed)
        n = len(path) - 1

        def size(t):
            x = min(max(t, 0), 0.9999) * (len(radii) - 1)
            return radii[int(x)] + (radii[int(x) + 1] - radii[int(x)]) * (x - int(x))

        rings, ways = [], []
        for i, c in enumerate(path):
            d = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
            w = d.cross(Xv).normalized()
            ways.append((Xv, w))
            rings.append([c + (Xv * math.cos(TAU * (j + 0.5 * (i % 2)) / sides) + w * math.sin(TAU * (j + 0.5 * (i % 2)) / sides)) * size(i / n) * rnd.uniform(0.9, 1.08) for j in range(sides)])
        with self.tint(tone):
            self.rows(self.k, "Glow", rings)
        fine = curve([V(p) for p in points], 16)
        skin = []
        for i, c in enumerate(fine):
            d = (fine[min(i + 1, len(fine) - 1)] - fine[max(i - 1, 0)]).normalized()
            w, t = d.cross(Xv).normalized(), i / (len(fine) - 1)
            skin.append([c + (Xv * math.cos(TAU * j / 26) + w * math.sin(TAU * j / 26)) * size(t) * (1.06 + 0.05 * math.sin(j * 1.45 + t * 30)) for j in range(26)])
        with self.tint(tone):
            self.net(self.o, "Glow", skin)
        with self.tint(hot or HOT):
            for q in range(4):
                line = []
                for i, c in enumerate(fine):
                    t = i / (len(fine) - 1)
                    d = (fine[min(i + 1, len(fine) - 1)] - fine[max(i - 1, 0)]).normalized()
                    w = d.cross(Xv).normalized()
                    a = TAU * q / 4 + t * 9
                    line.append(c + (Xv * math.cos(a) + w * math.sin(a)) * size(t) * 1.14)
                pipe(self.o, "Glow", line, 0.07, 4, 1)
        return path


# ---------------------------------------------------------------- Worldstrider: the light

INK, PLUM, MAGENTA, PINK, HOT, CYAN = (hex_(c) for c in ("#12082a", "#4c1470", "#d02cc0", "#ff70ea", "#ffe4fc", "#37e6e0"))
WORLD, BALL = V((0, 3.0, 15.4)), 2.75


def sky(at):
    """What the windows show: the night of another world, with magenta clouds and cyan in the thinnest places."""
    n = clouds(at, 0.42, 3.0)
    return blend([INK, INK, PLUM, MAGENTA, PINK], (n - 0.12) * 1.05)


def heat(at):
    return blend([INK, PLUM, (0.6, 0.1, 0.62), MAGENTA, MAGENTA, PINK], clouds(at, 0.55, 8.0))


def night(at):
    """The sky behind the world: darker than the world, so that it stands out."""
    return blend([INK, INK, PLUM, (0.5, 0.12, 0.6)], (clouds(at, 0.42, 3.0) - 0.2) * 1.1)


def jewel(c, r):
    """A stone that is hot in the middle and dark at its edge."""
    c = V(c)
    return lambda at: blend([HOT, PINK, MAGENTA, PLUM], (V((0, at.y - c.y, at.z - c.z)).length / r) ** 1.5)


def land(at):
    """The small world: seas of magenta light, black continents, and cyan along the coasts."""
    q = (V(at) - WORLD).normalized()
    high = noise.noise(q * 1.25 + V((4.2, 0.4, 2.2))) + 0.4 * noise.noise(q * 2.9 + V((1, 7, 3))) + 0.12 * noise.noise(q * 6)
    return blend([(0.4, 0.05, 0.5), MAGENTA, PINK, CYAN, (0.16, 0.5, 0.62), (0.06, 0.04, 0.17), (0.06, 0.04, 0.17), (0.12, 0.07, 0.26), (0.16, 0.1, 0.34)], 0.36 + high * 1.25)


# ---------------------------------------------------------------- thigh


BLADE = [(1.6, 22.3), (4.7, 22.3), (6.7, 20.5), (7.4, 18.0), (7.3, 14.6), (6.5, 11.6), (5.9, 8.0), (5.2, 4.0), (4.0, 5.2), (2.0, 9.4), (-0.6, 12.0), (-1.4, 14.6), (-0.6, 16.6), (1.3, 17.9)]


def thigh(g):
    g.on("thigh", WORLD)
    g.mount()
    g.drum(HIP, 2.4, 5.0, "Secondary")
    for s in (-1, 1):  # the yoke from the mount down to the hip
        f = flank(s, 1.9)
        g.slab(g.k, "Hardware", f, [(-3.6, 22.6), (-3.9, 19.0), (-1.6, 17.4), (1.4, 19.6), (1.8, 22.6)], 0, 1.0, 0.2)
        g.slab(g.k, "Accent", f, [(-2.9, 22.2), (-3.1, 21.7), (1.1, 21.7), (1.0, 22.2)], 0.8, 1.2, 0.08)

    # The world, with its bright edge, in a gold armillary: a meridian through both poles and a tilted equator with a moon on it.
    with g.tint(land):
        g.ball(g.k, "Glow", WORLD, BALL, 18, 9)
        g.ball(g.o, "Glow", WORLD, BALL + 0.045, 88, 52)
    with g.tint(PINK):
        g.ball(g.air, "Glow", WORLD, BALL * 1.085, 18, 7)
    lean = Matrix.Translation(WORLD) @ Matrix.Rotation(math.radians(-12), 4, "X")
    upright = lean @ Matrix.Rotation(math.pi / 2, 4, "Y")
    g.arc(g.k, "Accent", upright, 3.2, 3.55, 0, 360, -0.26, 0.26, 16)
    equator = lean @ Matrix.Rotation(math.radians(24), 4, "Y") @ Matrix.Rotation(math.radians(-14), 4, "X")
    g.arc(g.k, "Accent", equator, 3.12, 3.62, 0, 360, -0.2, 0.2, 18)
    for i in range(48):
        a = TAU * i / 48
        m = equator @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((3.62, 0, 0))
        g.o.slab("Hardware", face(m @ V((0, 0, 0)), m.to_3x3() @ Yv, m.to_3x3() @ Zv, m.to_3x3() @ Xv), box(-0.05, -0.14 if i % 4 else -0.2, 0.05, 0.14 if i % 4 else 0.2), 0.06, 0.01)
    moon = equator @ V((math.cos(math.radians(52)) * 3.4, math.sin(math.radians(52)) * 3.4, 0))
    g.ball(g.k, "Secondary", moon, 0.62, 10, 6)
    g.arc(g.k, "Accent", Matrix.Translation(moon) @ Matrix.Rotation(0.5, 4, "X"), 0.6, 0.8, 0, 360, -0.1, 0.1, 10)
    axis = lean.to_3x3() @ Zv
    for s in (-1, 1):  # the poles
        p = WORLD + axis * s * (BALL - 0.1)
        spun(g.k, "Accent", p, p + axis * s * 0.55, [(0, 0.85), (0.5, 0.85), (1, 0.6)], 10)
        spun(g.k, "Hardware", p + axis * s * 0.4, p + axis * s * (1.7 if s > 0 else 1.3), [(0, 0.62), (1, 0.62)], 8)

    # The night sky behind it: a hollow dish, black outside.
    rings, back = [], []
    for row in range(5):
        b = math.radians(-52 + 82 * row / 4)
        rings.append([]), back.append([])
        for i in range(7):
            a = math.radians(-90 - 50 + 100 * i / 6)
            d = V((math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)))
            rings[-1].append(WORLD + d * 3.86)
            back[-1].append(WORLD + d * 4.2)
    with g.tint(night):
        g.rows(g.k, "Glow", [r + [p + (p - WORLD).normalized() * 0.1 for p in r[::-1]] for r in rings])
    g.rows(g.k, "Hardware", [[p + (p - WORLD).normalized() * 0.06 for p in r] + q[::-1] for r, q in zip(rings, back)])
    dice = random.Random(4)
    with g.tint(HOT):
        for _ in range(60):
            a, b = math.radians(-90 + dice.uniform(-48, 48)), math.radians(dice.uniform(-50, 28))
            d = V((math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)))
            r = dice.choice((0.05, 0.07, 0.1))
            spun(g.o, "Glow", WORLD + d * 3.8, WORLD + d * 3.9, [(0, r), (1, r)], 4)

    # The fork: two black blades. The world shows through a round window in each.
    for s in (-1, 1):
        f = flank(s, 4.35)
        c = g.holed(f, BLADE, (WORLD.y, WORLD.z), 3.0, 0.55, 0.35)
        g.ticks(f, c, 3.0, 3.24, 48, 0.77, 0.04, 4, "Hardware")
        for i in range(8):
            a = TAU * (i + 0.5) / 8
            g.nut(f, c.x + math.cos(a) * 3.62, c.y + math.sin(a) * 3.62, 0.55, 0.17)
        g.window(f, [(4.9, 11.0), (6.2, 10.9), (5.7, 8.3), (4.0, 8.3)], 0.55)
        g.window(f, [(3.75, 7.85), (5.6, 7.85), (5.15, 5.6), (4.5, 5.9)], 0.55, stars=4)
        g.inlay(f, [(2.6, 21.7), (4.4, 21.7), (5.8, 20.4), (5.0, 19.6), (2.6, 19.7)], 0.50, high=0.30)
        g.starlet(f, (3.95, 20.65), 0.85, 0.86)
        g.rim(g.o, f, [(2.45, 21.85), (4.5, 21.85), (6.05, 20.4), (5.1, 19.45), (2.45, 19.55)], 0.5, 0.92, 0.13)
        g.inlay(f, [(2.6, 11.2), (4.2, 11.0), (2.9, 8.8)], 0.50, high=0.30)
        g.trace(f, [(0.0, 12.6), (-0.6, 14.6), (0.0, 16.2), (1.6, 17.6)], 0.55, (0, 1, 2, 3))
        g.trace(f, [(6.4, 20.0), (6.95, 17.8), (6.9, 14.8), (6.4, 12.6)], 0.55, (0, 1, 2, 3))
        for y, z in ((2.1, 21.8), (5.1, 21.5), (2.1, 19.2), (5.6, 19.2)):
            g.nut(f, y, z, 0.55, 0.2)
        # Its inner face, which shows through the fork: a second ring, ribs, and a line of light.
        g2 = lambda y, z, d, s=s: V((s * (3.95 - d), y, z))
        g.hoop(g.o, "Accent", g2, c, 3.0, 3.3, -0.1, 0.14, 24)
        for ys in ([(2.3, 21.6), (4.4, 21.6), (5.9, 20.2), (5.0, 19.4), (2.4, 19.4)], [(5.0, 10.9), (5.9, 10.9), (5.3, 6.6), (4.6, 6.2), (3.6, 8.2)]):
            g.prism(g.k, "Hardware", g2, ys, -0.1, 0.3, False)
            g.rim(g.o, g2, pull(ys, -0.12), -0.1, 0.2, 0.2)
        for i in range(5):
            z = 20.95 - i * 0.32
            g.slab(g.o, "Detail", g2, box(2.7, z - 0.09, 5.0, z + 0.09), 0.25, 0.45, 0.04)
            z = 10.3 - i * 0.6
            g.slab(g.o, "Detail", g2, box(4.5, z - 0.12, 5.3, z + 0.12), 0.25, 0.45, 0.04)
        # Brackets that hold the blade: to the hip, and to the thigh bone.
        g.post((s * 2.6, 3.0, 21.2), (s * 4.3, 3.2, 21.0), 0.6, 0)
        g.post((s * 1.6, 4.0, 9.6), (s * 4.2, 4.2, 9.6), 0.65, 1)

    # Over the world: a brow, on the block that its upper pole turns in.
    g.slab(g.k, "Hardware", Matrix.Translation((0, 0, 19.3)), [(-3.3, 0.4), (3.3, 0.4), (3.3, 3.6), (2.0, 4.9), (-2.0, 4.9), (-3.3, 3.6)], 0, 3.0, 0.3)
    out = V((0, 1, 0.25))
    brow = g.keel([((0, 4.4, 22.5), 2.9, out), ((0, 5.2, 21.0), 3.6, out), ((0, 5.7, 19.4), 3.0, out), ((0, 5.8, 18.6), 1.5, out)], 0.5, 0.35)
    for s in (-1, 1):
        g.pane(brow, s * 0.2, s * 0.78, 0.2, 0.62, out, 0.04)
        g.studs(brow, [(s * 0.86, 0.12), (s * 0.86, 0.6), (s * 0.4, 0.8)])

    # Under it: the bone, two black beams with clamps, and three lames in front.
    spun(g.k, "Hardware", (0, 2.7, 12.4), (0, 2.7, 10.6), [(0, 1.7), (0.3, 2.4), (1, 2.6)], 12)
    spun(g.k, "Accent", (0, 2.7, 12.5), (0, 2.7, 12.1), [(0, 1.75), (1, 2.2)], 12)
    for s in (-1, 1):
        g.post((s * 1.5, 2.4, 11.6), (s * 1.9, 2.5, 2.2), 0.95, 2, sink=(1.2, 1.75))
        g.hose([(s * 3.0, -1.4, 17.4), (s * 3.3, -1.6, 13.0), (s * 3.0, 0.2, 8.6), (s * 2.2, 1.5, 2.8)], 0.32)
    g.slab(g.k, "Hardware", Matrix.Translation((0, 2.8, 5.0)), box(-1.5, -1.0, 1.5, 1.6, 0.3), 0, 5.8, 0.2)
    lames = (
        ([((0, 4.7, 12.0), 2.4, (0, 1, 0.1)), ((0, 5.35, 10.4), 3.0, (0, 1, 0)), ((0, 5.3, 8.6), 2.4, (0, 1, 0))], 0.15, 0.7),
        ([((0, 4.6, 8.5), 2.3, (0, 1, 0)), ((0, 4.9, 6.9), 2.5, (0, 1, -0.1)), ((0, 4.6, 5.0), 1.7, (0, 1, -0.2)), ((0, 4.3, 4.1), 0.8, (0, 1, -0.2))], 0.16, 0.5),
    )
    for rows, v0, v1 in lames:
        lame = g.keel(rows, 0.45, 0.3)
        for s in (-1, 1):
            g.pane(lame, s * 0.2, s * 0.74, v0, v1, (0, 1, 0), 0.05, stars=4)
            g.studs(lame, [(s * 0.86, 0.12), (s * 0.84, 0.8)], 0.17)

    # Behind: armor on the dish, the pair of rams, and the tail blade.
    out = V((0, -1, 0))
    shield = g.keel([((0, -1.35, 16.6), 2.4, out), ((0, -1.75, 14.6), 3.3, out), ((0, -1.4, 12.2), 3.0, out), ((0, -0.7, 10.8), 1.8, out)], 0.45, 0.25, 0.28)
    for s in (-1, 1):
        g.pane(shield, s * 0.45, s * 0.8, 0.2, 0.62, out, 0.05)
        g.studs(shield, [(s * 0.88, 0.1), (s * 0.88, 0.66), (s * 0.5, 0.82)])
    g.lug((0, -3.0, 15.0), 2.3, 0.75)
    g.lug((0, -0.3, 4.6), 2.5, 0.62)
    for s in (-1, 1):
        g.ram((s * 1.35, -3.0, 15.0), (s * 1.35, -0.3, 4.6), 0.72)
        g.post((s * 0.9, 1.6, 5.2), (s * 0.9, -0.3, 4.6), 0.5, 0)
        g.post((s * 1.9, -0.8, 15.2), (s * 1.9, -3.0, 15.0), 0.5, 0)
    tail = g.keel([((0, -3.6, 21.2), 0.9, (0, -1, 0.5)), ((0, -4.7, 18.6), 2.0, (0, -1, 0.2)), ((0, -5.2, 15.2), 2.1, (0, -1, 0.15)), ((0, -6.0, 12.0), 1.4, (0, -1, 0.2)), ((0, -7.0, 8.8), 0.15, (0, -1, 0.3))], 0.45, 0.4, 0.3)
    for s in (-1, 1):  # cyan feathers above and below the windows
        for v0, v1 in ((0.08, 0.26), (0.66, 0.86)):
            g.strokes(g.k, "Secondary", tail, [((s * 0.2, v0), (s * 0.74, v0 + 0.03), (s * 0.74, v1 - 0.04), (s * 0.2, v1))], -0.2, 0.14)
    for s in (-1, 1):
        g.pane(tail, s * 0.22, s * 0.74, 0.3, 0.62, out, 0.03, stars=4)
        g.studs(tail, [(s * 0.86, 0.3), (s * 0.86, 0.6)], 0.15)
    g.post((0, -3.0, 15.0), (0, -5.0, 14.8), 0.6, 0)
    g.post((0, -2.6, 19.6), (0, -4.4, 18.8), 0.7, 0)


# ---------------------------------------------------------------- the star on the knee, and the shin


def star(g, at, tips, corner, apex, colors, lip=0.3):
    """The star of a compass: each ray has a bright and a dark half that meet in a ridge, on a gold star that is a little bigger, on
    a black one. `tips` are the ends of its rays, around, as points."""
    at, top = V(at), V(at) + Yv * apex
    n = len(tips)
    tips = [V(t) for t in tips]
    corners = []
    for i in range(n):
        d = ((tips[i] - at).normalized() + (tips[(i + 1) % n] - at).normalized()).normalized()
        corners.append(at + d * corner - Yv * 0.12)
    for i in range(n):
        long = (tips[i] - at).normalized()
        for j, c in enumerate((corners[i - 1], corners[i])):
            solid = [top, tips[i], c]
            g.rows(g.k, colors[j], [solid, [p - Yv * (0.3 + (apex if p is top else 0)) for p in solid]])
            wide = [at, tips[i] + long * lip * 1.8, c + (c - at).normalized() * lip]
            g.rows(g.k, "Accent", [[p - Yv * 0.16 for p in wide], [p - Yv * 0.42 for p in wide]])
            low = [at, tips[i] - long * 0.5, c]
            g.rows(g.k, "Hardware", [[p - Yv * 0.38 for p in low], [p - Yv * (0.75 + (0.5 if p is at else 0)) for p in low]])
        g.rib([top.lerp(tips[i], t) + Yv * 0.02 for t in (0.05, 0.97)], 0.13)


def shin(g):
    path = [V((0, 2.4, -2.8)), V((0, 2.7, -6.2)), V((0, 1.5, -10.4)), V((0, -0.7, -15.0))]
    g.on("shin", path[1])
    g.drum(KNEE, 2.6, 4.3, "Glow", jewel(KNEE, 1.05))

    # The compass star, its long ray up in front of the thigh.
    at = V((0, 5.9, 1.8))
    g.slab(g.k, "Hardware", Matrix.Translation((0, 0, 0.2)), box(-1.5, 3.2, 1.5, 5.6, 0.3), 0, 3.0, 0.2)
    for s in (-1, 1):
        g.post((s * 1.9, 4.2, 2.6), (s * 1.9, 5.3, 2.4), 0.45, 0)
    # The keel behind its long ray, on the same bracket.
    g.slab(g.k, "Hardware", middle, [(4.3, 2.0), (5.8, 2.0), (6.3, 5.0), (7.1, 9.0), (6.3, 6.2), (5.2, 4.2)], -0.45, 0.45, 0.15, both=True)
    g.rib([(0, 4.95, 3.7), (0, 5.95, 5.8), (0, 6.65, 8.0)], 0.3)
    tips = [(0, 7.6, 10.6), (4.3, 5.0, 2.0), (0, 5.3, -3.4), (-4.3, 5.0, 2.0)]
    gold = [(2.5, 5.2, 4.8), (2.4, 5.0, -0.8), (-2.4, 5.0, -0.8), (-2.5, 5.2, 4.8)]
    for t in gold:  # the four short rays between
        t, side = V(t), (V(t) - at).normalized().cross(Yv).normalized()
        g.rows(g.k, "Accent", [[at + side * 0.7 - Yv * 0.35, at + side * 0.7 - Yv * 0.8, at - side * 0.7 - Yv * 0.8, at - side * 0.7 - Yv * 0.35], [t + side * 0.06, t + side * 0.06 - Yv * 0.3, t - side * 0.06 - Yv * 0.3, t - side * 0.06]])
    star(g, at, tips, 1.75, 0.75, ("Primary", "Secondary"))
    spun(g.k, "Accent", at + Yv * 0.35, at + Yv * 0.95, [(0, 1.15), (0.7, 1.15), (1, 0.95)], 12)
    with g.tint(heat):
        spun(g.k, "Glow", at + Yv * 0.7, at + Yv * 1.25, [(0, 0.8), (0.4, 0.75), (1, 0.3)], 10)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        g.bolt(at + V((math.cos(a) * 1.0, 0.85, math.sin(a) * 1.0)), Yv, 0.1, "Hardware")

    # The light in the shin, and the bone around it: two posts with clamps, hoops across.
    g.core(path, [1.3, 2.0, 1.8, 0.9], heat)
    for s in (-1, 1):
        g.post(KNEE + V((s * 2.7, -0.6, -1.4)), ANKLE + V((s * 2.3, 0.2, 1.0)), 0.6, 3, sink=(1.5, 1.2))
        g.hose([(s * 1.6, 1.0, -0.4), (s * 1.9, -1.4, -5.0), (s * 1.7, -2.6, -10.6), (s * 1.3, -3.0, -16.6)], 0.3)

    # In front: five lames like the prow of a ship, with light between them.
    line = [V((0, 5.0, -2.0)), V((0, 5.9, -4.6)), V((0, 5.8, -7.6)), V((0, 4.7, -10.7)), V((0, 2.9, -13.7)), V((0, 0.8, -16.6))]
    for i, (a, b) in enumerate(zip(line, line[1:])):
        w = (2.3, 2.9, 3.0, 2.6, 1.9)[i]
        way = (b - a).normalized()
        out = V((0, -way.z, way.y)).normalized()
        a, b = a - out * 0.45, b - way * 0.3 + out * 0.1
        lame = g.keel([(a, w * 0.82, out), (a.lerp(b, 0.6), w, out), (b, w * 0.86, out)], 0.5, 0.5, 0.42)
        for s in (-1, 1):
            g.pane(lame, s * 0.18, s * 0.72, 0.2, 0.78, out + Xv * s * 0.5, 0.06, stars=4)
            g.studs(lame, [(s * 0.86, 0.25), (s * 0.86, 0.75)], 0.16)
            c = a.lerp(b, 0.5)
            t = min(1, max(0, (-0.4 - c.z) / 17.2))
            p = (KNEE + V((s * 2.7, -0.6, -1.4))).lerp(ANKLE + V((s * 2.3, 0.2, 1.0)), t)
            g.post(p, c + Xv * s * w * 0.72 - out * 0.35, 0.36, 0)

    # On the flanks: a cyan leaf that half covers the light.
    leaf = [(3.4, -2.6), (4.3, -5.2), (4.0, -8.6), (2.4, -11.6), (0.9, -13.8), (1.5, -9.8), (1.9, -5.6)]
    for s in (-1, 1):
        f = flank(s, 3.55)
        g.tray(f, leaf, 0.4)
        g.inlay(f, [(3.0, -4.0), (3.85, -5.4), (3.6, -8.4), (2.2, -11.2), (1.7, -12.0), (1.95, -9.6), (2.3, -5.8)], 0.40, high=0.22)
        g.window(f, [(2.95, -5.4), (3.4, -6.0), (3.1, -8.4), (2.3, -10.0), (2.55, -6.6)], 0.62, stars=4)
        for y, z in ((3.3, -3.5), (1.5, -12.2)):
            g.nut(f, y, z, 0.4, 0.2)
        g.post((s * 2.6, 0.9, -6.6), (s * 3.6, 2.2, -6.8), 0.4, 0)
        g.post((s * 2.5, -0.6, -11.2), (s * 3.6, 1.6, -11.2), 0.4, 0)

    # Behind: two moons, one beside the other, on two axles, with the ram between them.
    outer = [(-7.75, 2.9), (-7.7, -0.6), (-7.3, -4.2), (-6.6, -8.0), (-5.6, -12.0), (-4.3, -16.0)]
    inner = [(-3.5, -12.8), (-3.5, -9.4), (-4.1, -5.8), (-5.2, -2.4), (-6.6, 0.6)]
    for s in (-1, 1):
        f = flank(s, 2.0)
        g.tray(f, outer + inner, 0.42, 0.16, back=0.42)
        g.window(f, [(-7.0, -1.8), (-6.2, -2.0), (-5.2, -4.6), (-6.6, -4.6)], 0.42, stars=4)
        g.window(f, [(-6.5, -5.0), (-5.1, -5.0), (-4.6, -6.6), (-6.15, -6.9)], 0.42, stars=4)
        g.window(f, [(-5.75, -9.0), (-4.3, -8.9), (-4.2, -11.2), (-5.2, -11.4)], 0.42, stars=4)
        g.inlay(f, [(-7.35, 1.2), (-6.7, -0.2), (-6.1, -1.4), (-7.15, -1.3)], 0.40, high=0.22)
        g.inlay(f, [(-5.0, -12.0), (-3.95, -12.0), (-4.35, -14.4)], 0.40, high=0.22)
        for y, z in ((-4.85, -7.8), (-4.55, -11.75)):
            g.disc(g.k, "Accent", f, (y - 0.4, z), 0.72, 0.3, 0.75, 10)
            g.nut(f, y - 0.4, z, 0.75, 0.3, "Hardware")
        f = lambda y, z, d, s=s: V((s * (1.46 - d), y, z))  # the inner face
        for line in ([(-7.1, 0.4), (-6.3, -1.2), (-5.4, -3.6), (-6.7, -3.4)], [(-6.6, -4.2), (-5.1, -4.4), (-4.5, -6.8), (-6.2, -6.8)], [(-5.7, -8.8), (-4.2, -8.8), (-4.0, -10.8), (-5.3, -10.8)], [(-5.0, -12.8), (-4.0, -12.8), (-4.3, -14.9)]):
            g.prism(g.k, "Hardware", f, line, -0.1, 0.24, False)
            g.rim(g.o, f, pull(line, -0.1), -0.1, 0.16, 0.17)
    for y, z, to in ((-5.25, -7.8, (0.2, -7.4)), (-4.95, -11.75, (-0.9, -11.4))):
        spun(g.k, "Hardware", (-2.2, y, z), (2.2, y, z), [(0, 0.55), (1, 0.55)], 8)
        for s in (-1, 1):
            g.post((s * 1.2, y, z), (s * 1.9, to[0], to[1]), 0.5, 1)
    for z, y in ((-1.4, -6.6), (-3.6, -5.9), (-14.0, -4.4)):  # rungs between the moons
        spun(g.k, "Accent", (-1.7, y, z), (1.7, y, z), [(0, 0.32), (1, 0.32)], 6)
    g.lug((0, -2.0, -4.2), 1.5, 0.7)
    g.post((0, 1.2, -3.4), (0, -2.0, -4.2), 0.6, 0)
    g.ram((0, -2.0, -4.2), (0, -3.4, -16.4), 0.85)
    g.lug((0, -3.4, -16.4), 1.5, 0.6)
    g.post((0, -3.4, -16.4), (0, -2.6, -18.0), 0.6, 0)


# ---------------------------------------------------------------- foot


def foot(g):
    g.on("foot", (0, 0.4, -21.8))
    g.drum(ANKLE, 1.95, 3.3, "Secondary")
    # The arch: a black bridge from the heel to the toe, over a round gate of light.
    side = [(-3.6, -20.0), (-1.6, -20.6), (1.6, -20.2), (4.4, -22.5), (6.7, -24.3), (6.7, -24.9), (2.6, -24.9), (1.6, -23.8), (-1.8, -23.2), (-3.4, -22.6)]
    g.slab(g.k, "Hardware", middle, side, -1.7, 1.7, 0.3, both=True)
    top = g.keel([((0, -0.2, -19.9), 1.7, (0, 0.2, 1)), ((0, 1.8, -20.1), 2.6, (0, 0.4, 1)), ((0, 3.6, -21.1), 2.7, (0, 0.6, 1)), ((0, 4.5, -21.9), 2.2, (0, 0.6, 1))], 0.5, 0.02, 0.2, spine=None)
    toe = g.keel([((0, 4.1, -22.1), 2.4, (0, 0.55, 1)), ((0, 5.6, -23.0), 2.3, (0, 0.5, 1)), ((0, 6.8, -23.8), 1.5, (0, 0.5, 1)), ((0, 7.55, -24.4), 0.5, (0, 0.5, 1))], 0.45, 0.35, 0.35)
    g.dome(top, [(0, 0.2), (0.5, 0.4), (0.44, 0.74), (0, 0.92), (-0.44, 0.74), (-0.5, 0.4)])
    g.spike(g.k, "Accent", [(0, 6.6, -23.5), (0, 7.5, -24.1), (0, 8.0, -24.75)], [0.85, 0.6, 0.12], 6)
    for s in (-1, 1):
        g.studs(top, [(s * 0.86, 0.35), (s * 0.86, 0.72), (s * 0.5, 0.14)], 0.18)
        for v in (0.12, 0.3, 0.48):  # chevrons that point to the toe
            g.strokes(g.k, "Secondary" if v == 0.3 else "Accent", toe, [((0, v + 0.1), (s * 0.8, v), (s * 0.8, v + 0.07), (0, v + 0.19))], -0.15, 0.13)
        f = flank(s, 1.75)
        g.tray(f, [(-2.6, -20.9), (0.6, -21.2), (3.4, -22.6), (5.2, -23.9), (5.0, -24.6), (2.8, -24.6), (1.8, -23.4), (-1.6, -22.7), (-2.8, -22.0)], 0.45)
        g.window(f, [(-1.9, -21.5), (0.3, -21.7), (1.7, -22.6), (-1.5, -22.3)], 0.45, stars=3)
        g.inlay(f, [(2.5, -22.9), (3.4, -23.2), (4.4, -24.1), (3.0, -24.2)], 0.40, high=0.25)
    # The gate under the arch.
    g.arc(g.k, "Accent", Matrix.Translation((0, -0.2, -23.5)), 1.5, 2.0, 0, 360, -0.35, 0.25, 14)
    with g.tint(sky):
        spun(g.k, "Glow", (0, -0.2, -23.3), (0, -0.2, -23.65), [(0, 1.6), (1, 1.6)], 14)
    # The sole: treads under the toe.
    for i, (y, w) in enumerate(((3.2, 2.2), (4.6, 2.1), (6.0, 1.6))):
        g.slab(g.k, "Detail", Matrix.Translation((0, y, -25)), box(-w, -0.45, w, 0.45, 0.12), 0, 0.7, 0.1)
    # The heel: a high spur.
    g.spike(g.k, "Hardware", [(0, -2.6, -21.2), (0, -5.0, -21.6), (0, -6.4, -23.2), (0, -6.9, -24.95)], [1.5, 1.2, 0.8, 0.25], 6)
    heel = g.keel([((0, -3.8, -20.2), 1.2, (0, -0.4, 1)), ((0, -5.4, -20.8), 1.7, (0, -0.7, 0.8)), ((0, -6.8, -22.3), 1.2, (0, -1, 0.4)), ((0, -7.4, -23.8), 0.3, (0, -1, 0.2))], 0.4, 0.35, 0.35)
    for s in (-1, 1):
        g.studs(heel, [(s * 0.6, 0.1), (s * 0.6, 0.68)], 0.17)
        g.strokes(g.k, "Secondary", heel, [((s * 0.2, 0.2), (s * 0.72, 0.24), (s * 0.72, 0.52), (s * 0.2, 0.6))], -0.2, 0.18)
        g.post((s * 1.2, -2.6, -21.0), (s * 0.8, -5.0, -21.3), 0.4, 1)


def build():
    g = Limb("ForbiddenLeg", PAINTS, sky)
    thigh(g)
    shin(g)
    foot(g)
    return g.b


SHADES = {"Glow": tinted(GLOW)}
