"""Giant rocks, ice and everything else that nature made bigger than a mech. A shape is a field of distances to its surface,
which layers, cracks and noise then wear down, as weather does. It becomes one mesh with soft shading and hard edges.

Real ones that are as big as these: an arch in China that is 1,200 feet high
(https://geology.utah.gov/map-pub/survey-notes/what-is-the-biggest-natural-arch-in-the-world/) and the spine of lava that grew
1,000 feet out of Mount Pelee (https://www.usgs.gov/media/images/volcanic-spine-mt-pelee).
"""

import math

import bpy
import numpy as np
from mathutils import Matrix, Vector
from scipy import ndimage as nd
from skimage import measure

import folders
from looks import LANDMARK
from draw import METER, Wreck


class Noise:
    """Smooth noise from 0 to 1 on a grid of random numbers that repeats every 64."""

    def __init__(self, seed):
        self.table = np.random.default_rng(seed).random((64, 64, 64), np.float32)

    def __call__(self, x, y, z):
        out = 0
        parts = []
        for v in (x, y, z):
            whole = np.floor(v)
            t = (v - whole).astype(np.float32)
            parts.append((whole.astype(np.int32) & 63, t * t * (3 - 2 * t)))
        (i, a), (j, b), (k, c) = parts
        for di in (0, 1):
            for dj in (0, 1):
                for dk in (0, 1):
                    share = (a if di else 1 - a) * (b if dj else 1 - b) * (c if dk else 1 - c)
                    out = out + share * self.table[(i + di) & 63, (j + dj) & 63, (k + dk) & 63]
        return out

    def rough(self, x, y, z, octaves=4, fade=0.5):
        total, size, high = 0, 1.0, 0
        for n in range(octaves):
            total = total + size * self(x * 2**n + n * 17.3, y * 2**n + n * 5.1, z * 2**n + n * 9.7)
            high += size
            size *= fade
        return total / high


def smoothstep(low, high, v):
    t = np.clip((v - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def either(a, b, soft):
    """Two shapes as one, with a soft seam."""
    h = np.clip(0.5 + 0.5 * (b - a) / soft, 0, 1)
    return b * (1 - h) + a * h - soft * h * (1 - h)


class Rock:
    """A field over the box from `low` to `high`, one number every `step` studs: below 0 is inside."""

    def __init__(self, low, high, step=3.0, seed=1):
        self.low, self.step = np.array(low, np.float32), step
        axes = [np.arange(a, b + step, step, dtype=np.float32) for a, b in zip(low, high)]
        self.x, self.y, self.z = np.meshgrid(*axes, indexing="ij")
        self.d = np.full(self.x.shape, 1e3, np.float32)
        self.noise, self.random = Noise(seed), np.random.default_rng(seed)

    def add(self, d, soft=20.0):
        self.d = either(self.d, d, soft)

    def cut(self, d, soft=8.0):
        self.d = -either(-self.d, d, soft)

    def limb(self, points, soft=30.0, deep=1.0, turned=0.0):
        """A run of cones through points of (x, y, z, radius). `deep` is how much thicker it is along its own Y."""
        for (x0, y0, z0, r0), (x1, y1, z1, r1) in zip(points, points[1:]):
            c, s = math.cos(turned), math.sin(turned)
            px, py = self.x - x0, self.y - y0
            px, py = px * c + py * s, (py * c - px * s) / deep
            ax, ay = x1 - x0, y1 - y0
            ax, ay = ax * c + ay * s, (ay * c - ax * s) / deep
            pz, az = self.z - z0, z1 - z0
            t = np.clip((px * ax + py * ay + pz * az) / (ax * ax + ay * ay + az * az), 0, 1)
            d = np.sqrt((px - ax * t) ** 2 + (py - ay * t) ** 2 + (pz - az * t) ** 2) - (r0 + (r1 - r0) * t)
            self.add(d, soft)

    def warp(self, size, far):
        """Bends the field, so that no straight line is left."""
        n = self.noise
        by = [(n.rough(self.x / size + 31 * k, self.y / size, self.z / size + 7 * k, 2) - 0.5) * 2 * far / self.step for k in range(3)]
        at = np.indices(self.d.shape, np.float32)
        self.d = nd.map_coordinates(self.d, [a + b for a, b in zip(at, by)], order=1, mode="nearest")

    def layers(self, thick=(9, 30), out=7.0, tilt=(0.05, 0.02), wave=16.0):
        """Beds of hard and soft rock: hard ones stand out as ledges."""
        n = self.noise
        height = self.z + self.x * tilt[0] + self.y * tilt[1] + (n.rough(self.x / 210, self.y / 210, self.z * 0, 2) - 0.5) * wave
        low, high = float(height.min()), float(height.max())
        edges, sizes = [low], []
        while edges[-1] < high + thick[1]:
            edges.append(edges[-1] + self.random.uniform(*thick) ** 1.0)
            sizes.append(self.random.uniform(-1, 1))
        at = np.arange(low, high + thick[1], 0.5)
        profile = np.array(sizes)[np.clip(np.searchsorted(edges, at, "right") - 1, 0, len(sizes) - 1)]
        profile = nd.gaussian_filter1d(profile, 1.6)
        self.d -= np.interp(height, at, profile).astype(np.float32) * out

    def joints(self, wide=34.0, deep=11.0, tall=0.12):
        """Upright cracks that split a cliff into buttresses, each standing out a little more or less than the next."""
        n = self.noise
        bent = (n.rough(self.x / 70, self.y / 70, self.z / 90, 2) - 0.5) * wide
        px, py = (self.x + bent) / wide, (self.y - bent) / wide
        up = self.z / wide * tall
        a, b = np.full(self.d.shape, 9.0, np.float32), np.full(self.d.shape, 9.0, np.float32)
        level = np.zeros(self.d.shape, np.float32)
        i, j = np.floor(px).astype(np.int32), np.floor(py).astype(np.int32)
        table = n.table
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                ci, cj = (i + di) & 63, (j + dj) & 63
                far = np.hypot(i + di + table[ci, cj, 3] - px + (up - np.floor(up)) * 0, j + dj + table[ci, cj, 9] - py)
                new = far < a
                b = np.where(new, a, np.minimum(b, far))
                level = np.where(new, table[ci, cj, 21], level)
                a = np.where(new, far, a)
        edge = b - a
        self.d += deep * (1 - smoothstep(0.0, 0.16, edge)) * 0.8 + (level - 0.5) * deep * 1.1

    def veins(self, size=80.0, wide=0.03, deep=20.0, tall=0.4):
        """Winding cracks as a net all over it, each a few studs wide. `tall` under 1 makes them run upright."""
        n = self.noise
        a = np.abs(n.rough(self.x / size + 5, self.y / size, self.z / size * tall, 3) - 0.5)
        self.d += deep * (1 - smoothstep(wide * 0.4, wide, a))

    def wear(self, amounts=((70, 10.0), (26, 5.0), (10, 2.0))):
        """Noise of several sizes: (size, how far it moves the surface)."""
        for k, (size, far) in enumerate(amounts):
            ridged = 1 - np.abs(self.noise(self.x / size + 11 * k, self.y / size, self.z / size * 0.8) * 2 - 1)
            self.d += (ridged - 0.62) * 2 * far

    def mesh(self, most=60000):
        """Points, faces, and for each point how shaded and how exposed it is, for the material."""
        # Its faces look out of the rock already. Turned around, Roblox would show only the far side of it, from inside.
        points, faces, _, _ = measure.marching_cubes(self.d, 0.0, spacing=(self.step,) * 3)
        data = bpy.data.meshes.new("rock")
        data.from_pydata((points + self.low).tolist(), [], faces.tolist())
        # Small loose bits hang in the air: only the largest piece stays, and any that is a tenth as large.
        thing = bpy.data.objects.new("rock", data)
        bpy.context.scene.collection.objects.link(thing)
        less = thing.modifiers.new("less", "DECIMATE")
        less.ratio = min(1, most / len(faces))
        bpy.context.view_layer.update()
        done = bpy.data.meshes.new_from_object(thing.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(thing)
        v = np.zeros(len(done.vertices) * 3, np.float32)
        done.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        done.calc_loop_triangles()
        f = np.zeros(len(done.loop_triangles) * 3, np.int32)
        done.loop_triangles.foreach_get("vertices", f)
        bpy.data.meshes.remove(done)
        v, f = self._largest(v, f.reshape(-1, 3))
        a, b, c = (v[f[:, k]] - v.mean(0) for k in range(3))
        assert (a * np.cross(b, c)).sum() > 0, "this rock is inside out: Roblox draws a face only from the side it looks to"
        return v, f

    def _largest(self, v, f):
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components

        links = coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(v),) * 2)
        _, part = connected_components(links, False)
        size = np.bincount(part[f[:, 0]], minlength=part.max() + 1)
        keep = size[part] >= size.max() * 0.1
        new = np.cumsum(keep) - 1
        return v[keep], new[f[keep[f[:, 0]]]]

    def shade(self, v):
        """How much of the space around each point is rock, at two sizes: more than half is a hollow, less is an edge."""
        inside = (self.d < 0).astype(np.float32)
        at = ((v - self.low) / self.step).T
        near, wide = (nd.map_coordinates(nd.gaussian_filter(inside, s / self.step), at, order=1, mode="nearest") for s in (7, 24))
        dark = np.clip(1 - np.clip(near - 0.5, 0, 1) * 1.5 - np.clip(wide - 0.5, 0, 1) * 1.1, 0.35, 1)
        return dark, smoothstep(0.05, 0.24, 0.5 - near)

    def boxes(self, size=18.0, least=0.0):
        """Boxes that fill the rock, for what mechs and shots touch: (middle, size)."""
        k = max(1, round(size / self.step))
        n = [s // k for s in self.d.shape]
        full = (self.d[: n[0] * k, : n[1] * k, : n[2] * k] < 0).reshape(n[0], k, n[1], k, n[2], k).mean((1, 3, 5)) > 0.45
        cell, out = k * self.step, []
        while full.any():
            i, j, m = np.argwhere(full)[0]
            a, b, c = i + 1, j + 1, m + 1
            grown = True
            while grown:
                grown = False
                if c < n[2] and full[i:a, j:b, c].all():
                    c, grown = c + 1, True
                if a < n[0] and full[a, j:b, m:c].all():
                    a, grown = a + 1, True
                if b < n[1] and full[i:a, b, m:c].all():
                    b, grown = b + 1, True
            full[i:a, j:b, m:c] = False
            low, high = self.low + np.array((i, j, m)) * cell, self.low + np.array((a, b, c)) * cell
            if high[2] > least and np.prod(high - low) > cell**3 * 1.5:
                out.append(((low + high) / 2, high - low))
        return out


def earthen(mesh, dark=1.0, edge=0.0, crust=0.0):
    """What the ground's own material in the pictures wants to know about each point of a rock. A road is far away."""
    count = len(mesh.vertices)
    up = np.zeros(count * 3, np.float32)
    mesh.vertices.foreach_get("normal", up)
    steep = np.degrees(np.arccos(np.clip(up[2::3], -1, 1)))
    for name, values in (("steep", steep), ("ao", dark), ("edge", edge), ("road", 400), ("sec", crust)):
        values = np.broadcast_to(np.asarray(values, np.float32), count).copy()
        mesh.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", values)


class Landmark(Wreck):
    """A wreck that can also have rock in it. Rock has no paint: it takes the map's own rock, or what its `kind` says.
    `key` is the map it stands on, so that what is small lies right on the ground."""

    def __init__(self, name, key, seed=1):
        super().__init__(name, seed)
        # kind: [(points, faces, shade, edges, how much it is the map's second ground, normals if nothing on it is sharp)]
        self.stones = {}
        land = np.load(folders.run(key) + "ground.npz")
        self.heights, self.crust = land["h"], (land["look"] > 0).astype(np.float32)
        x, y, turned, z = LANDMARK[key]
        self.place = Matrix.Translation((x, y, self._height(x, y) if z is None else z)) @ Matrix.Rotation(math.radians(turned), 4, "Z")

    def _height(self, x, y, of=None):
        cell = 6400 / (len(self.heights) - 1)
        i, j = (y + 3200) / cell, (x + 3200) / cell
        return float(nd.map_coordinates(self.heights if of is None else of, [[i], [j]], np.float32, order=1, mode="nearest")[0])

    def ground_at(self, x, y):
        """How high the ground lies at a place, both as the landmark counts them, in studs."""
        p = self.place @ Vector((x, y, 0))
        return self._height(p.x, p.y) - self.place.translation.z

    def at(self, x, y, turned=0.0, size=0.0, lean=False):
        """A frame in meters on the ground at a place in studs. What is `size` meters wide sinks in as far as its lowest
        corner needs, or leans with the ground."""
        r = max(size * 0.57, 1.0)
        z = [self.ground_at(x + a * r, y + b * r) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        turn_ = Matrix.Rotation(math.radians(turned), 4, "Z")
        if lean:
            up = Vector(((z[1] - z[0]) / (2 * r), (z[3] - z[2]) / (2 * r), 1)).normalized()
            turn_ = Vector((0, 0, 1)).rotation_difference(up).to_matrix().to_4x4() @ turn_
            low = sum(z) / 4
        else:
            low = min(*z, self.ground_at(x, y))
        return METER.inverted() @ Matrix.Translation((x, y, low)) @ turn_ @ METER

    def footprint(self, x, y, turned=0.0, size=1.0):
        """Where a mech stepped: a dent with a wall of broken ground around it, the shape of a foot with three toes."""
        ways = 40
        points, dark, edge, crust = [], [], [], []
        middle = self.place @ Vector((x, y, 0))
        crusted = self._height(middle.x, middle.y, self.crust) > 0.5
        c, s = math.cos(math.radians(turned)), math.sin(math.radians(turned))
        for far, up, shade, rim in ((1.6, -0.3, 1, 0), (1.24, 1.1, 1, 1), (1.06, 1.2, 0.95, 1), (0.92, 0.12, 0.38, 0), (0.0, 0.08, 0.5, 0)):
            block = 0.0
            for k in range(ways):
                if k % 3 == 0:  # the crust broke into plates that stand up unevenly
                    block = self.random.uniform(-0.75, 0.55)
                a = 2 * math.pi * k / ways
                toes = 0.16 * max(0, math.cos(a)) * math.cos(a * 5) if math.cos(a) > 0 else 0
                rough = self.random.uniform(-0.05, 0.05)
                px, py = math.cos(a) * 7.2 * (1 + toes) * (far + rough) * size, math.sin(a) * 5.0 * (1 + toes) * (far + rough) * size
                gx, gy = x + px * c - py * s, y + px * s + py * c
                points.append((gx, gy, self.ground_at(gx, gy) + (up + (block if rim else 0)) * size))
                dark.append(shade)
                edge.append(rim * 0.6)
                crust.append(float(crusted and far > 1))
        faces = []
        for r in range(4):
            for k in range(ways):
                a, b = r * ways + k, r * ways + (k + 1) % ways
                faces += [(a, b, b + ways), (a, b + ways, a + ways)]
        self.stones.setdefault("rock", []).append((np.array(points, np.float32), np.array(faces), np.array(dark), np.array(edge), np.array(crust)))

    def tracks(self, points, stride=17.0, wide=9.0, size=1.0):
        """A walk of footprints, left and right, along some places."""
        points = [Vector(p) for p in points]
        side, left = 1, 0.0
        for p, q in zip(points, points[1:]):
            way = (q - p).normalized()
            t = left
            while t < (q - p).length:
                at = p + way * t + Vector((-way.y, way.x, 0)) * side * wide / 2
                self.footprint(at.x, at.y, math.degrees(math.atan2(way.y, way.x)), size)
                side, t = -side, t + stride
            left = t - (q - p).length

    def stone(self, rock, kind="rock", most=60000, solid=18.0, frame=Matrix(), crust=0.0):
        """Puts a field into the landmark as a mesh of at most `most` triangles, with solid boxes of at least `solid` studs.
        A `crust` of 1 makes it the map's second ground, such as salt or lava."""
        v, f = rock.mesh(most)
        dark, edge = rock.shade(v)
        m = np.array(frame, np.float32)
        self.stones.setdefault(kind, []).append((v @ m[:3, :3].T + m[:3, 3], f, dark, edge, np.full(len(v), crust)))
        if solid:
            for middle, size in rock.boxes(solid):
                self.solid.append({"shape": "Block", "size": [round(float(s), 2) for s in size], "frame": frame @ Matrix.Translation(middle.tolist())})

    def objects(self):
        made = super().objects()
        for kind, stones in self.stones.items():
            for v, f, dark, edge, crust, *normals in stones:
                data = bpy.data.meshes.new(f"{self.name}_{kind}")
                data.from_pydata(v.tolist(), [], f.tolist())
                data.uv_layers.new(name="UVMap")
                data.shade_smooth()
                if normals:
                    data.normals_split_custom_set_from_vertices(normals[0].tolist())
                else:
                    data.set_sharp_from_angle(angle=math.radians(38))
                earthen(data, dark, edge, crust)
                thing = bpy.data.objects.new(data.name, data)
                bpy.context.scene.collection.objects.link(thing)
                made.setdefault(kind, []).append(thing)
        return made
