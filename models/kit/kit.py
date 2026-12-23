"""Building blocks for part models, shared by both agents so that all parts look like one hand made them.

Sizes are in studs. The axes are Blender's: +Y is the front of the part, +X its right side and Z is up.
A block goes into a channel: Primary, Secondary, Accent, Hardware, Glow or Detail. Each channel becomes one mesh, and each
piece that turns becomes one more.
"""

import math
import random
from contextlib import contextmanager

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

CHANNELS = ("Primary", "Secondary", "Accent", "Hardware", "Glow", "Detail")

# The same numbers on every part. Change them here, never in one model.
CHAMFER = 0.22  # flat edge of an armor slab
TRIM_WIDTH = 0.42
TRIM_HEIGHT = 0.16
TRIM_INSET = 0.18  # from the edge of the slab to the trim
LAYER_INSET = 1.05  # from the edge of the slab to the second plate
LAYER_HEIGHT = 0.3
RIVET = 0.15
RIVET_SPACING = 1.25
HUB = 2.61  # radius of the ring around the hub of every weapon's bearing and clutch
# The pieces of a leg, which bend apart in the game: `Primary.Shin` is the shin's mesh in the Primary channel.
LEG = ("Thigh", "Shin", "Foot")
ARM = ("Upper", "Fore", "Hand")  # the same for a punching arm
# The pieces that a scene of the game moves (src/shared/CalmScenes.luau), so they don't roll like wheels.
LOOSE = ("HaloA", "HaloB", "LawA", "LawB", "LampA", "LampB")
CREASE = math.radians(32)  # sharper edges stay hard, the rest is shaded smooth


def frame(origin, u, v):
    """A plane to draw on: u is right, v is up, and the piece grows along u x v."""
    u, v = Vector(u).normalized(), Vector(v).normalized()
    w = u.cross(v)
    m = Matrix((u, v, w)).transposed().to_4x4()
    m.translation = Vector(origin)
    return m


def along(a, b, up=(0, 0, 1)):
    """A frame at a whose third axis points to b."""
    w = (Vector(b) - Vector(a)).normalized()
    ref = Vector(up)
    if abs(w.dot(ref)) > 0.95:
        ref = Vector((1, 0, 0))
    u = ref.cross(w).normalized()
    return frame(a, u, w.cross(u))


def inset(points, d):
    """Moves every edge of a counterclockwise outline inward by d."""
    out, n = [], len(points)
    for i in range(n):
        p, q, r = Vector(points[i - 1]), Vector(points[i]), Vector(points[(i + 1) % n])
        a, b = (q - p).normalized(), (r - q).normalized()
        na, nb = Vector((-a.y, a.x)), Vector((-b.y, b.x))
        out.append(q + (na + nb) * (d / max(1 + na.dot(nb), 0.35)))
    return out


def bite(points, edge, at, width, depth):
    """Cuts a slanted notch into one edge, like a chip or a cutout. at goes from 0 to 1 along the edge."""
    a, b = Vector(points[edge]), Vector(points[(edge + 1) % len(points)])
    t = (b - a).normalized()
    n, m = Vector((-t.y, t.x)), a.lerp(b, at)
    half, slant = width / 2, min(depth, width / 3)
    if min(at, 1 - at) * (b - a).length < half:
        raise ValueError(f"A notch of {width} doesn't fit on edge {edge}, which is {(b - a).length:.2f} long")
    cut = [m - t * half, m - t * (half - slant) + n * depth, m + t * (half - slant) + n * depth, m + t * half]
    return list(points[: edge + 1]) + cut + list(points[edge + 1 :])


def box(x0, y0, x1, y1, cut=0.0):
    """A rectangle with its corners cut off."""
    if cut <= 0:
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return [
        (x0 + cut, y0), (x1 - cut, y0), (x1, y0 + cut), (x1, y1 - cut),
        (x1 - cut, y1), (x0 + cut, y1), (x0, y1 - cut), (x0, y0 + cut),
    ]  # fmt: skip


class Part:
    # Whether any text was drawn, and whether this is for the left of a mech. See `readable`.
    has_text = is_left = False

    def __init__(self, name, size, seed=1):
        self.name, self.size = name, size
        self.mesh = {c: bmesh.new() for c in CHANNELS}
        self.random = random.Random(seed)
        # Channels whose mesh is the same on several parts, so that the game only has to load it once.
        self.shared = set()
        self.groups = []
        # How closely hidden faces are looked for, and how big a face may be to go at all, in square studs. With fewer rays,
        # faces that show through a thin gap went missing on most parts. A big one can go missing even with this many.
        self.rays, self.keeps = 1200, 1.0
        # How wide the soft edge on all painted armor is, in studs. Its big faces stay flat.
        self.bevel = 0
        # Meshes that keep their raw edges, such as `Secondary.Shin` when it is rock.
        self.raw = ()

    @contextmanager
    def group(self, name):
        """Names what is built inside the `with` block, so that the exploded picture can pull it out and label it."""
        start = {c: len(bm.verts) for c, bm in self.mesh.items()}
        yield
        end = {c: len(bm.verts) for c, bm in self.mesh.items()}
        self.groups.append((name, {c: start.get(c, 0) for c in end}, end))

    @contextmanager
    def turns(self, name, channel):
        """What is built in this channel inside the `with` block becomes a mesh of its own that turns about the left to right line
        through its middle, such as a pair of road wheels. Its middle has to be on the axle."""
        still, self.mesh[channel] = self.mesh[channel], bmesh.new()
        yield
        self.mesh[f"{channel}.{name}"], self.mesh[channel] = self.mesh[channel], still

    @contextmanager
    def piece(self, name):
        """What is built inside the `with` block belongs to this piece of a leg and gets meshes of its own."""
        still = {c: self.mesh[c] for c in CHANNELS}
        self.mesh.update({c: bmesh.new() for c in CHANNELS})
        yield
        for c in CHANNELS:
            self.mesh[f"{c}.{name}"], self.mesh[c] = self.mesh[c], still[c]

    # The two shapes that everything else is made of.

    def loft(self, channel, place, rings, caps=True):
        """Joins rings of equally many points. Each ring is a list of (x, y, z) in the frame."""
        bm = self.mesh[channel]
        made = [[bm.verts.new(place @ Vector(p)) for p in ring] for ring in rings]
        n = len(made[0])
        for low, high in zip(made, made[1:]):
            for i in range(n):
                bm.faces.new((low[i], low[(i + 1) % n], high[(i + 1) % n], high[i]))
        if caps:
            bm.faces.new(list(reversed(made[0])))
            bm.faces.new(made[-1])
        else:
            for i in range(n):
                bm.faces.new((made[-1][i], made[-1][(i + 1) % n], made[0][(i + 1) % n], made[0][i]))

    @contextmanager
    def placed(self, place):
        """Moves everything that is built inside the `with` block, such as a whole barrel that was drawn lying flat."""
        start = {channel: len(bm.verts) for channel, bm in self.mesh.items()}
        yield
        for channel, bm in self.mesh.items():
            bm.verts.ensure_lookup_table()
            for v in bm.verts[start[channel] :]:
                v.co = place @ v.co

    @contextmanager
    def readable(self, place):
        """Text in the frame `place`, along its x. A model for the left of a mech is the mirror image of the one for the right, so its
        text starts out backward, in the same spot."""
        start = {channel: len(bm.verts) for channel, bm in self.mesh.items()}
        yield
        Part.has_text = True
        if not Part.is_left:
            return
        text = {}
        for channel, bm in self.mesh.items():
            bm.verts.ensure_lookup_table()
            text[channel] = bm.verts[start[channel] :]
        away = place.inverted()
        across = [(away @ v.co).x for verts in text.values() for v in verts]
        # What was at x ends up as far from the middle on the other side.
        turn = place @ Matrix.Translation((min(across) + max(across), 0, 0)) @ Matrix.Scale(-1, 4, (1, 0, 0)) @ away
        for channel, verts in text.items():
            for v in verts:
                v.co = turn @ v.co
            bmesh.ops.reverse_faces(self.mesh[channel], faces=list({face for v in verts for face in v.link_faces}))

    def turned(self, channel, a, b, profile, sides=24):
        """A lathed piece from a to b. The profile lists (part of the way, radius). With fewer than 12 sides it shows facets.

        A profile that comes back to where it started is a ring: it gets no caps, or they would close its hole."""
        length = (Vector(b) - Vector(a)).length
        rings = []
        for t, r in profile:
            ring = [2 * math.pi * i / sides for i in range(sides)]
            rings.append([(math.cos(x) * r, math.sin(x) * r, t * length) for x in ring])
        is_ring = len(profile) > 3 and profile[0][0] == profile[-1][0]
        self.loft(channel, along(a, b), rings, caps=not is_ring)

    # Armor

    def slab(self, channel, place, outline, depth, chamfer=CHAMFER, both=False):
        """A thick plate with flat chamfers."""
        edge, top = [Vector(p) for p in outline], inset(outline, chamfer)
        rings = [[(p.x, p.y, 0) for p in (top if both else edge)]]
        if both:
            rings.append([(p.x, p.y, chamfer) for p in edge])
        rings.append([(p.x, p.y, depth - chamfer) for p in edge])
        rings.append([(p.x, p.y, depth) for p in top])
        self.loft(channel, place, rings)

    def band(self, channel, place, outline, outer, inner, z, height):
        """A raised band that follows an outline."""
        c = min(height * 0.5, (inner - outer) * 0.25)
        steps = [(outer, z - 0.05), (outer, z + height - c), (outer + c, z + height)]
        steps += [(inner - c, z + height), (inner, z + height - c), (inner, z - 0.05)]
        self.loft(channel, place, [[(p.x, p.y, h) for p in inset(outline, d)] for d, h in steps], caps=False)

    def armor(self, channel, place, outline, depth, layer=None, trim="Accent", rivets=True, chips=0):
        """The armor of every part: a slab, a raised trim with rivets, and a second plate bolted on top. Cut the corners of a
        plate with a second one by at least 0.8, and don't notch it, or the second plate folds over itself."""
        self.slab(channel, place, self.chipped(outline, chips), depth)
        start = CHAMFER + TRIM_INSET
        self.band(trim, place, outline, start, start + TRIM_WIDTH, depth, TRIM_HEIGHT)
        if rivets:
            self.rivets(place, inset(outline, start + TRIM_WIDTH / 2), depth + TRIM_HEIGHT)
        if layer:
            self.slab(layer, place, inset(outline, LAYER_INSET), depth + LAYER_HEIGHT, 0.14)

    # Wear. Players paint every channel, so damage has to be shape and not color.

    def chipped(self, outline, count, size=0.7):
        """Breaks small pieces out of the long edges of an outline. They stay outside of the trim."""
        for _ in range(count):
            long = [i for i, p in enumerate(outline) if (Vector(outline[(i + 1) % len(outline)]) - Vector(p)).length > 3.2]
            if not long:
                break
            width = size * self.random.uniform(0.8, 1.5)
            outline = bite(outline, self.random.choice(long), self.random.uniform(0.3, 0.7), width, min(width * 0.35, CHAMFER + TRIM_INSET - 0.05))
        return outline

    def patch(self, channel, place, x, y, width, height, turn=0.0, welded=False):
        """A repair plate: riveted on, or welded on with an uneven seam."""
        m = place @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(turn, 4, "Z")
        outline = box(-width / 2, -height / 2, width / 2, height / 2, 0.2)
        self.slab(channel, m, outline, 0.2, 0.06)
        if not welded:
            for i in (-1, 1):
                for j in (-1, 1):
                    self.rivet(m, i * (width / 2 - 0.35), j * (height / 2 - 0.35), 0.2, 0.12)
            return
        for p, q in zip(outline, outline[1:] + outline[:1]):
            a, b = Vector(p), Vector(q)
            for i in range(max(int((b - a).length / 0.32), 1)):
                spot = a.lerp(b, (i + 0.5) * 0.32 / max((b - a).length, 0.32))
                self.rivet(m, spot.x, spot.y, 0, self.random.uniform(0.14, 0.2), plain=True)

    # Fasteners

    def rivet(self, place, x, y, z, r=RIVET, plain=False):
        m = place @ Matrix.Translation((x, y, z))
        rings = []
        # Below 0.1 studs nobody can see the washer, and a row of forty would cost more than the plate it holds.
        # A plain one never has a washer, such as a bead of weld.
        washer = r >= 0.1 and not plain
        shape, sides = (((1.25, -0.05), (1.25, 0.25), (0.95, 0.4), (0.85, 0.85), (0.4, 1.1)), 8) if washer else (((1.05, -0.4), (0.9, 0.55), (0.45, 1)), 6) if r >= 0.1 else (((1.05, -0.4), (0.6, 1)), 5)
        for radius, h in shape:
            rings.append([(math.cos(a) * r * radius, math.sin(a) * r * radius, h * r) for a in _angles(sides)])
        self.loft("Detail", m, rings)

    def rivets(self, place, path, z, spacing=RIVET_SPACING):
        # Two points are a single row. Closing that one too would put every rivet there twice.
        ends = [path[1]] if len(path) == 2 else list(path[1:]) + [path[0]]
        for a, b in zip(path, ends):
            count = int((b - a).length // spacing)
            for i in range(count):
                p = a.lerp(b, (i + 0.5) / count)
                self.rivet(place, p.x, p.y, z)

    def bolt(self, place, x, y, z, r=0.34, channel="Detail"):
        """A hexagon head on a washer."""
        m = place @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(self.random.random(), 4, "Z")
        washer = [[(math.cos(a) * r * k, math.sin(a) * r * k, h * r) for a in _angles(12)] for k, h in ((1.35, -0.1), (1.35, 0.2), (1.2, 0.32))]
        head = [[(math.cos(a) * r * k, math.sin(a) * r * k, h * r) for a in _angles(6)] for k, h in ((1, 0.3), (1, 0.85), (0.78, 1.05))]
        self.loft(channel, m, washer)
        self.loft(channel, m, head)

    def ring_of_bolts(self, place, radius, count, z, r=0.34, turn=0.0):
        for a in _angles(count):
            self.bolt(place, math.cos(a + turn) * radius, math.sin(a + turn) * radius, z, r)

    # Machinery

    def joint(self, a, b, r, channel="Hardware"):
        """A heavy bolted bearing: flange, ribs and a stepped cap at b."""
        d = (Vector(b) - Vector(a)).length
        f = lambda studs: studs / d
        steps = [(0, r), (f(0.25), r * 1.06), (f(0.75), r * 1.06), (f(0.95), r * 0.9)]
        at = 1.1
        while at < d - 1.0:
            steps += [(f(at), r * 0.82), (f(at + 0.16), r * 0.94), (f(at + 0.36), r * 0.94), (f(at + 0.5), r * 0.82)]
            at += 0.62
        steps += [(f(d - 0.6), r * 0.82), (f(d - 0.5), r * 0.96), (f(d - 0.15), r * 0.96), (1, r * 0.84)]
        self.turned(channel, a, b, steps, 32)

    def mount(self, face, body, r=3.6):
        """The bearing on the left that a weapon turns on, around the pivot of its block. The rim ends at x = face, and
        the hub with its six dogs sits in a recess behind it."""
        d = abs(face - body)
        f = lambda studs: studs / d
        floor = d - 0.8
        steps = [(0, r), (f(0.2), r * 1.06), (f(0.55), r * 1.06), (f(0.7), r * 0.88)]
        at = 0.8
        while at < floor - 0.1:
            steps += [(f(at), r * 0.86), (f(at + 0.1), r * 0.97), (f(at + 0.26), r * 0.97), (f(at + 0.36), r * 0.86)]
            at += 0.5
        steps += [(f(d - 0.4), r * 0.98), (f(d - 0.14), r * 0.98), (1, r * 0.92), (1, HUB + 0.14), (f(d - 0.14), HUB), (f(floor), HUB)]
        self.turned("Hardware", (body, 0, 0), (face, 0, 0), steps, 32)
        out = 1 if face > body else -1
        self.dogs(frame((body + out * floor, 0, 0), (0, out, 0), (0, 0, 1)), 0.7)

    def clutch(self, body, face, r=HUB):
        """The stepped disk on the other side of the pivot, on the cheek that players see."""
        d = abs(face - body)
        out = 1 if face > body else -1
        f = lambda studs: studs / d
        half = d * 0.5
        steps = [(0, r * 1.12), (f(0.3), r * 1.12), (f(0.42), r * 1.02), (f(half * 0.75), r * 1.02), (f(half * 0.8), r * 0.95)]
        steps += [(f(half * 0.95), r * 0.95), (f(half), r), (f(d - 0.72), r), (f(d - 0.6), r * 0.95)]
        self.turned("Hardware", (body, 0, 0), (face, 0, 0), [(t, x) for t, x in steps], 32)
        # Teeth around the rim, so it reads as a clutch and not as a plain disk.
        place = frame((body, 0, 0), (0, out, 0), (0, 0, 1))
        for a in _angles(12):
            tooth = place @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((r * 1.0, 0, 0.35))
            self.slab("Hardware", tooth, box(-0.1, -0.3, 0.34, 0.3, 0.08), half * 0.75 - 0.1, 0.06)
        self.dogs(place @ Matrix.Translation((0, 0, d - 0.6)), 0.55)

    def dogs(self, place, height):
        """A ribbed hub with six bolted clamps around it."""
        hub = [(0, 0.95), (0.2, 0.95), (0.28, 0.8), (0.42, 0.8), (0.5, 0.95), (0.7, 0.95), (0.78, 0.8), (0.9, 0.8), (1, 0.62)]
        self.turned("Accent", place @ Vector((0, 0, -0.05)), place @ Vector((0, 0, height)), hub, 20)
        for a in _angles(6):
            at = place @ Matrix.Rotation(a, 4, "Z")
            self.slab("Accent", at, [(1.12, -0.34), (2.3, -0.5), (2.3, 0.5), (1.12, 0.34)], height * 0.55, 0.09)
            self.bolt(at, 1.75, 0, height * 0.55, 0.2)

    def piston(self, a, b, r, out=0.45):
        """A cylinder with a gland nut, and a thinner rod with an eye. out is how much of the rod shows."""
        a, b = Vector(a), Vector(b)
        m = a.lerp(b, 1 - out)
        self.turned("Hardware", a, m, [(0, r * 0.7), (0.03, r), (0.1, r), (0.12, r * 0.88), (0.82, r * 0.88), (0.84, r * 1.12), (0.95, r * 1.12), (1, r * 0.8)], 16)
        self.turned("Detail", m, b, [(0, r * 0.5), (0.86, r * 0.5), (0.88, r * 0.85), (0.97, r * 0.85), (1, r * 0.6)], 14)

    def hose(self, points, r=0.22, channel="Detail", sides=12, clamps=True):
        """A sagging hose through points, with clamps at both ends."""
        path = self.horn(channel, points, [r], sides)
        if clamps:
            for a, b in ((path[0], path[1]), (path[-1], path[-2])):
                end = a + (b - a).normalized() * r * 2.4
                self.turned(channel, a, end, [(0, r * 1.2), (0.15, r * 1.55), (0.7, r * 1.55), (1, r * 1.1)], 12)

    def horn(self, channel, points, radii, sides=12, flat=1.0, wide=None):
        """A curved piece through points that changes its thickness: horns, claws, bones and cables. The radii are spread evenly
        over its length. `flat` squeezes it, and `wide` is the direction that stays wide. Armor gets 6 sides, so it has edges."""
        path = _curve([Vector(p) for p in points], 6)
        rings = []
        last = None
        for i, p in enumerate(path):
            t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            u = last if last else Vector(wide) if wide else Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            u = (u - t * u.dot(t)).normalized()
            last, v = u, t.cross(u)
            at = i / max(len(path) - 1, 1) * (len(radii) - 1)
            low = min(int(at), len(radii) - 1)
            r = radii[low] + (radii[min(low + 1, len(radii) - 1)] - radii[low]) * (at - low)
            rings.append([tuple(p + (u * math.cos(a) + v * math.sin(a) * flat) * r) for a in _angles(sides)])
        self.loft(channel, Matrix.Identity(4), rings)
        return path

    def bones(self, channel, points, radii, joint="Hardware", flat=0.8, wide=None):
        """A finger or a spine: an armored piece between each two points, with a dark knuckle that shows in the gaps."""
        for i in range(len(points) - 1):
            a, b = Vector(points[i]), Vector(points[i + 1])
            r, end = radii[i], radii[i + 1]
            q = [a.lerp(b, t) for t in (0.12, 0.3, 0.75, 0.96)]
            self.horn(channel, q, [r * 0.8, r * 1.08, r * 0.9, end * 0.85], 6, flat, wide)
            self.turned(joint, a.lerp(b, -0.06), a.lerp(b, 0.2), [(0, r * 0.5), (0.2, r * 0.72), (0.8, r * 0.72), (1, r * 0.5)], 12)

    def bent(self, channel, points, widths, thick, wide, chamfer=0.07):
        """A plate that follows a path: petals, fan blades, hull plating and straps. `wide` is the direction of its width, one for
        the whole plate or one for each point, so it can twist."""
        points = [Vector(p) for p in points]
        rings = []
        for i, p in enumerate(points):
            t = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            w = Vector(wide[i] if isinstance(wide, list) else wide)
            w = (w - t * w.dot(t)).normalized()
            n = t.cross(w)
            rings.append([tuple(p + w * x + n * z) for x, z in box(-widths[i] / 2, -thick / 2, widths[i] / 2, thick / 2, min(chamfer, thick * 0.4, widths[i] * 0.4))])
        self.loft(channel, Matrix.Identity(4), rings)

    def loop(self, channel, points, r, sides=8):
        """A closed tube through points: chain links, rails and pipes that run around something."""
        points = [Vector(p) for p in points]
        middle = sum(points, Vector()) / len(points)
        rings = []
        for i, p in enumerate(points):
            t = (points[(i + 1) % len(points)] - points[i - 1]).normalized()
            u = p - middle
            u = (u - t * u.dot(t)).normalized()
            v = t.cross(u)
            rings.append([tuple(p + (u * math.cos(a) + v * math.sin(a)) * r) for a in _angles(sides)])
        self.loft(channel, Matrix.Identity(4), rings, caps=False)

    def ball(self, channel, center, r, sides=20):
        c = Vector(center)
        steps = [math.pi * (i + 0.5) / 12 for i in range(12)]
        self.turned(channel, c - Vector((0, 0, r)), c + Vector((0, 0, r)), [((1 - math.cos(a)) / 2, math.sin(a) * r) for a in steps], sides)

    def boulder(self, channel, center, size):
        """A broken rock. Its facets are meant to be there."""
        place = Matrix.Translation(center) @ Matrix.Rotation(self.random.uniform(0, 6), 4, (0.3, 0.5, 0.8)) @ Matrix.Diagonal((*size, 1))
        made = bmesh.ops.create_icosphere(self.mesh[channel], subdivisions=2, radius=1)["verts"]
        for v in made:
            v.co = place @ (v.co * self.random.uniform(0.8, 1.04))

    def caged_glow(self, a, b, r, bars=10, cage="Hardware"):
        """A light behind bars, between two collars. Never use a bare glowing ring: it looks like a toy."""
        a, b = Vector(a), Vector(b)
        m, d = along(a, b), (b - a).length
        self.turned("Glow", a, b, [(0, r * 0.8), (1, r * 0.8)], 16)
        for x in _angles(bars):
            at = m @ Matrix.Rotation(x, 4, "Z") @ Matrix.Translation((r * 0.78, 0, 0))
            self.slab(cage, at, box(0, -r * 0.13, r * 0.24, r * 0.13), d, 0.02)

    def fins(self, channel, place, width, height, length, count, thick=0.16):
        """Cooling fins that stand on a surface, one behind the other along v."""
        for i in range(count):
            y = -length / 2 + length * (i + 0.5) / count
            m = place @ Matrix.Translation((0, y + thick / 2, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")
            c = min(width, height) * 0.3
            shape = [(-width / 2, 0), (width / 2, 0), (width / 2, height - c), (width / 2 - c, height), (-width / 2 + c, height), (-width / 2, height - c)]
            self.slab(channel, m, shape, thick, 0.04, both=True)

    def vent(self, place, width, height, slats, channel="Hardware"):
        """A frame with slanted slats."""
        outline = box(-width / 2, -height / 2, width / 2, height / 2, min(width, height) * 0.12)
        self.band(channel, place, outline, 0, 0.22, 0, 0.28)
        step = (height - 0.5) / slats
        for i in range(slats):
            y = -height / 2 + 0.25 + step * (i + 0.5)
            m = place @ Matrix.Translation((0, y, 0.04)) @ Matrix.Rotation(math.radians(35), 4, "X")
            self.slab("Detail", m, box(-width / 2 + 0.2, -step * 0.42, width / 2 - 0.2, step * 0.42), 0.1, 0.03)

    # Finishing

    def trim_hidden(self):
        """Removes faces nobody can see. Detail never counts as cover, because it goes away at a distance. A shared channel
        stays as it is, because other armor covers it on each part. So does a piece that turns, and it covers nothing. Each
        piece of a leg only counts itself as cover, because the others bend away."""
        self.random.seed(7)
        removed = 0
        for ending in ("", *(f".{name}" for name in (*LEG, *ARM))):
            everything = [(c, self.mesh[c + ending]) for c in CHANNELS if c + ending in self.mesh]
            if not any(bm.faces for _, bm in everything):
                continue
            near, far = _tree(everything), _tree([(c, bm) for c, bm in everything if c != "Detail"])
            for channel, bm in everything:
                if channel in self.shared:
                    continue
                tree = near if channel == "Detail" else far
                # It looks at the big faces too, so that keeping them doesn't change the random rays of all the others.
                gone = [f for f in bm.faces if not self._seen(f, tree, self.rays) and f.calc_area() <= self.keeps]
                removed += sum(len(f.verts) - 2 for f in gone)
                bmesh.ops.delete(bm, geom=gone, context="FACES")
        return removed

    def _seen(self, face, tree, rays):
        # Big faces get more rays, because often only a strip of them shows.
        n, mid = face.normal, face.calc_center_median()
        corners = [v.co for v in face.verts]
        for i in range(int(rays + face.calc_area() * 40)):
            a, b = corners[i % len(corners)], corners[(i + 1) % len(corners)]
            s, t = math.sqrt(self.random.random()) * 0.995, self.random.random()
            spot = mid + (a.lerp(b, t) - mid) * s
            d = Vector([self.random.gauss(0, 1) for _ in range(3)]).normalized()
            d = d if d.dot(n) > 0 else -d
            if tree.ray_cast(spot + n * 0.004, d)[0] is None:
                return True
        return False

    def loose(self, without_detail):
        """Pieces that touch nothing on the way to the biggest one, as (channel, center). Nothing may float by accident, also not
        when Detail goes away at a distance."""
        pieces = []
        for channel, bm in self.mesh.items():
            if not (without_detail and channel.startswith("Detail")):
                pieces += [(channel, *piece) for piece in _islands(bm)]
        group = list(range(len(pieces)))

        def root(i):
            while group[i] != i:
                i = group[i]
            return i

        for i, a in enumerate(pieces):
            for j in range(i):
                if root(i) != root(j) and _touch(a, pieces[j]):
                    group[root(i)] = root(j)
        area = {}
        for i, (_, verts, _) in enumerate(pieces):
            area[root(i)] = area.get(root(i), 0) + len(verts)
        main = max(area, key=area.get)
        return [(c, tuple(round(x, 1) for x in sum(v, Vector()) / len(v))) for i, (c, v, _) in enumerate(pieces) if root(i) != main]

    def finish(self):
        """Turns the channels into objects with normals and UVs, and returns them."""
        for bm in self.mesh.values():
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.normal_update()
            _turn_out(bm)
        removed = self.trim_hidden()
        made = []
        for channel, bm in self.mesh.items():
            if not bm.faces:
                continue
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
            uv = bm.loops.layers.uv.new("UVMap")
            for f in bm.faces:
                f.smooth = True
                k = max(range(3), key=lambda i: abs(f.normal[i]))
                i, j = [x for x in range(3) if x != k]
                for loop in f.loops:
                    loop[uv].uv = (loop.vert.co[i] / 8, loop.vert.co[j] / 8)
            for e in bm.edges:
                e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < CREASE
            mesh = bpy.data.meshes.new(channel)
            bm.to_mesh(mesh)
            o = bpy.data.objects.new(channel, mesh)
            bpy.context.scene.collection.objects.link(o)
            made.append(o)
            if self.bevel and channel not in self.raw and channel.split(".")[0] in ("Primary", "Secondary", "Accent"):
                soft = o.modifiers.new("Soft", "BEVEL")
                soft.width, soft.segments, soft.harden_normals = self.bevel, 2, True
                soft.limit_method, soft.angle_limit = "ANGLE", math.radians(28)
                o.data = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
                o.modifiers.clear()
        return made, removed


def _angles(n):
    return [2 * math.pi * i / n for i in range(n)]


def _tree(meshes):
    verts, faces = [], []
    for _, bm in meshes:
        bm.verts.index_update()
        start = len(verts)
        verts += [v.co.copy() for v in bm.verts]
        faces += [[start + v.index for v in f.verts] for f in bm.faces]
    return BVHTree.FromPolygons(verts, faces)


def _turn_out(bm):
    """Blender sometimes turns a closed piece inside out, and then all of it counts as hidden. Its volume is negative then."""
    seen = set()
    for start in bm.faces:
        if start in seen:
            continue
        seen.add(start)
        piece = [start]
        for f in piece:
            for other in (g for e in f.edges for g in e.link_faces):
                if other not in seen:
                    seen.add(other)
                    piece.append(other)
        if any(len(e.link_faces) != 2 for f in piece for e in f.edges):
            continue
        middle = piece[0].verts[0].co
        volume = sum((f.calc_center_median() - middle).dot(f.normal) * f.calc_area() for f in piece)
        if volume < 0:
            bmesh.ops.reverse_faces(bm, faces=piece)
    bm.normal_update()


def _islands(bm):
    """The separate pieces of a channel: their corners and a tree to measure with."""
    seen, out = set(), []
    for start in bm.verts:
        if start in seen:
            continue
        seen.add(start)
        piece, todo = [], [start]
        while todo:
            v = todo.pop()
            piece.append(v)
            for e in v.link_edges:
                other = e.other_vert(v)
                if other not in seen:
                    seen.add(other)
                    todo.append(other)
        index = {v: i for i, v in enumerate(piece)}
        faces = {f for v in piece for f in v.link_faces}
        verts = [v.co.copy() for v in piece]
        out.append((verts, BVHTree.FromPolygons(verts, [[index[v] for v in f.verts] for f in faces])))
    return out


def _touch(a, b, gap=0.03):
    (_, va, ta), (_, vb, tb) = a, b
    for i in range(3):
        if min(v[i] for v in va) > max(v[i] for v in vb) + gap or min(v[i] for v in vb) > max(v[i] for v in va) + gap:
            return False
    if ta.overlap(tb):
        return True
    for verts, tree in ((va, tb), (vb, ta)):
        if any(tree.find_nearest(v, gap)[0] for v in verts):
            return True
        # One piece can also be inside the other: a ray out of it then hits an odd number of faces.
        at, way, hits = verts[0], Vector((0.31, 0.52, 0.79)).normalized(), 0
        while hits < 50:
            spot = tree.ray_cast(at, way)[0]
            if not spot:
                break
            at, hits = spot + way * 1e-4, hits + 1
        if hits % 2:
            return True
    return False


def _curve(p, steps):
    """A smooth line through all points."""
    if len(p) < 3:
        return p
    q = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1 : i + 3]
        for s in range(steps):
            t = s / steps
            out.append(0.5 * (b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t**3))
    return out + [p[-1]]
