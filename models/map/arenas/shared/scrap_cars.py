"""Blender -b -t 3 --python scrap_cars.py -- <output folder>

Each crusher load has a run of one paint interrupted by a few traded-in cars.
Keep the stockyard skyline of wrecks.car_wall, but spend triangles on visible
shells only. These are in game studs (a midsize sedan is 12.9 studs).
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

# Whole size, buried depth, and the six original crusher piles measured from
# the CarHill solids: centre x, depth offset, width, stack height, pitch.
PILES = {
    "Low": ((283, 140, 119), 10, 54, [
        (-109, -5, 50, 119, 7), (-65, 4, 39, 90, 7), (-11, -6, 48, 115, -7),
        (31, 5, 35, 62, -9), (68, -5, 41, 121, -8), (117, 6, 36, 64, -13),
    ]),
    "Wide": ((295, 164, 115), 11, 59, [
        (-109, -7, 50, 76, 13), (-55, 7, 40, 138, -8), (-12, -6, 46, 96, -10),
        (30, 6, 38, 116, -7), (81, -6, 38, 83, 7), (117, 6, 35, 116, 7),
    ]),
    "High": ((298, 213, 146), 13, 81, [
        (-113, -7, 37, 194, -6), (-72, 7, 44, 99, -8), (-19, -8, 40, 191, 7),
        (18, 7, 35, 94, 8), (58, -7, 44, 186, 7), (112, 9, 38, 110, -11),
    ]),
}
PAINT = ("B34D34", "F6B534", "618A8F", "F4EEE0", "596D82", "874034", "638172")
GLASS = ("182530", "22303A")
TYRE = ("191B1E", "242223")
RIM = "868073"


def frame(x, y, z, yaw=0, pitch=0, roll=0):
    m = Matrix.Translation((x, y, z))
    for a, axis in ((yaw, "Z"), (pitch, "Y"), (roll, "X")):
        if a:
            m = m @ Matrix.Rotation(math.radians(a), 4, axis)
    return m


class Yard:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.faces = {color: [] for color in (*PAINT, *GLASS, *TYRE, RIM)}
        self.cars = 0

    def car(self, pose, length, height, paint, close=False, loose=False, fresh=False):
        """The -Y flank faces out. On the buried side omit the wheels and glass."""
        self.cars += 1
        r = self.rng.uniform
        half = length / 2
        width = r(2.37, 2.75)
        sill = height * r(.55, .64)
        # A bent hood and buckled front quarter, then a crushed greenhouse
        # varying from long wagon to two-door coupe.
        rear, nose = r(-.92, -.56), r(.33, .57)
        roof = height * r(.94, 1.04)
        drop = r(.05, .32)
        if fresh:
            # Full-height sedan, unbuckled hood, wide rear deck and a
            # dark glass cabin to separate its profile against the sky.
            rear, nose, roof, sill, drop = -.68, .5, height, .5*height, .035
        flip = self.rng.choice((-1, 1))
        glass = self.rng.choice(GLASS)
        detail = close or self.cars % 4 == 0

        def point(x, y, z):
            return pose @ Vector((x * half * flip, y * width, z))

        def face(color, *points):
            self.faces[color].append(points if flip == 1 else points[::-1])

        def bridge(color, a, b):
            face(color, a[0], a[1], b[1], b[0])

        def pair(x, w, z, dent=0):
            return point(x, -w, z), point(x, w, z + dent)

        foot = pair(-.95, .94, .33)
        heel = pair(-1, 1, sill * .87)
        trunk = pair(rear, 1, sill)
        top = pair(rear + .17, .76, roof, -drop)
        brow = pair(nose - .28, .73, roof - drop)
        hood = pair(nose, 1, sill, -.08)
        grille = pair(1, .94, sill * .81, drop)
        chin = pair(.93, .92, .38)
        # Winding of the transverse strips follows the top from nose to tail.
        bridge(paint, heel, foot)
        bridge(paint, trunk, heel)
        bridge(glass, top, trunk)
        valley = pair((nose + rear)/2 - .03, .73, roof - .16 - drop, .11)
        bridge(paint, brow, valley)
        bridge(paint, valley, top)
        bridge(glass, hood, brow)
        bridge(paint, grille, hood)
        bridge(paint, chin, grille)
        if loose:
            bridge(TYRE[0], foot, chin)
        for side in range(1 + int(loose)):
            sign = 1 if side else -1
            x = (rear + nose) / 2
            # The door belt folds into a V in the press. The two shoulders
            # keep their car profile while the door below them caves in.
            dent = point(x, sign * (.88 - .3 * drop), sill * .68)
            rocker = point(x+.08, sign * .91, .27 + .64 * drop)
            belt = point(x, sign * 1.04, sill - .16)
            for section in ((foot[side], rocker, dent, heel[side]),
                            (heel[side], dent, belt, trunk[side]),
                            (rocker, chin[side], grille[side], dent),
                            (dent, grille[side], hood[side], belt)):
                face(paint, *(section if not side else section[::-1]))
            for section in ((trunk[side], belt, valley[side], top[side]),
                            (belt, hood[side], brow[side], valley[side])):
                face(glass, *(section if not side else section[::-1]))
            if detail:
                # Window pillar is set into the roof and sill.
                post = (point(x-.036, sign*1.02, sill-.03), point(x+.036, sign*1.02, sill-.03),
                        point(x+.012, sign*.78, roof-.15-drop), point(x-.065, sign*.78, roof-.15-drop))
                face(paint, *(post if not side else post[::-1]))
            for axle in (-.65, .66):
                rad = 1.19 if fresh else min(1.06, height * .305)
                count = 10 if close else 6
                def ring(scale, y, n):
                    for j in range(n):
                        angle = math.tau * j / n
                        yield point(axle + scale * rad * math.cos(angle) / half,
                                    y * (1 if side else -1), rad * (.86 + .89 * scale * math.sin(angle)))
                outside = tuple(ring(1, 1.05, count))
                rubber = TYRE[self.cars % 2]
                face(rubber, *(outside if not side else outside[::-1]))
                if detail or self.cars % 8 == 1:
                    hub = tuple(ring(.52, 1.065, 7 if close else 5))
                    face(RIM, *(hub if not side else hub[::-1]))
                    if loose:
                        inner = tuple(ring(1, .86, count))
                        for i in range(count):
                            band = (outside[i-1], inner[i-1], inner[i], outside[i])
                            face(rubber, *(band if not side else band[::-1]))
        if detail:
            for direction in (-1, 1):
                # Battered chrome rub strips curled around the corners.
                low = pair(direction * 1.014, .84, .63)
                high = pair(direction * 1.022, .89, .85)
                if direction > 0:
                    bridge(RIM, low, high)
                else:
                    bridge(RIM, high, low)
                if close:
                    for edge in (-1, 1):
                        light = tuple(point(direction*1.004, edge*y, sill*z)
                                      for y,z in ((.51,.58),(.86,.57),(.85,.75),(.47,.78)))
                        face(RIM, *(light if direction == edge else light[::-1]))

    def stack(self, i, columns, depth):
        x, y, width, tall, lean = columns[i]
        r = self.rng.uniform
        root = frame(x, y, -3, pitch=lean, roll=r(-3, 3))
        rows = round(tall / 3.42)
        step = tall / rows
        for j in range(-2, rows):
            z = j * step
            if j % 5 == 0 or j == -2:
                shift = frame(r(-2.4, 2.4), r(-2.4, 2.4), 0, r(-5, 5), r(-3, 3), r(-3, 3))
            layer = root @ frame(0, 0, z) @ shift
            thick = depth * (1 - .35 * j / rows)
            # Twelve to fourteen layers of a common paint read as a single load
            # at range. Offset the seams between neighboring columns.
            base = 2*i + self.seed
            for angle, span, across in ((0, width, thick), (180, width, thick),
                                         (90, thick-10, width), (-90, thick-10, width)):
                if abs(angle) == 90:
                    k = i + (1 if angle == 90 else -1)
                    if 0 <= k < len(columns):
                        ox, _, ow, oh, tilt = columns[k]
                        slot = abs(ox-x + z*math.radians(tilt-lean)) - (ow+width)/2
                        if slot < 2 and z < oh-4:
                            continue
                n = max(1, round(span / 13))
                long = span / n
                edge = layer @ frame(0, 0, 0, angle)
                for b in range(n):
                    at = (b + .5) * long - span/2
                    car = edge @ frame(at, -across/2 + 2.4 + r(-.9, .9), r(-.14, .14),
                                       r(-5, 5), r(-3, 3), r(-5, 5))
                    # Gradual changes in batches follow the forklift lanes.
                    batch = (j + (b + i) % 4 * 2) // (12 + (i % 3))
                    paint = PAINT[(base + batch + (r(0, 1) < .035)) % len(PAINT)]
                    self.car(car, long * r(.94, 1), step, paint, -1 <= j <= 2)
            self.core(layer, width-6, thick-6, step)
        # Exposed roofs, the only place where the inner ranks are in view.
        for a in range(round(width/13)):
            for b in range(round((thick-10)/5)):
                at = layer @ frame((a+.5)*13-width/2, (b+.5)*5-(thick-10)/2,
                                   r(-.4, .35), r(-7, 7), r(-5, 5))
                self.car(at, 12.8, step, PAINT[(base + batch) % len(PAINT)])
        for c in range(1 + (i + self.seed) % 5):
            # Perch the slipped cars at alternating edges of the last load.
            lip = (1 if i%2 else -1) * (thick/2-2)
            topple = layer @ frame((c-2)*5 + r(-1, 1), lip + r(-1, 1), step-.5 + c*.34,
                                   r(-38, 38), r(-23, 23), r(-44, 44))
            self.car(topple, 13, step, PAINT[(base + batch) % len(PAINT)], True, True)

        # The first undamaged pair at the outer lip is visible in silhouette.
        edge = (1 if i%2 == 0 else -1) * (thick/2-2)
        self.arrivals.extend((layer @ frame(x, edge, step-.2), base) for x in (-8, 8))

    def core(self, at, width, depth, step):
        # A dark recessed fill behind each row stops daylight in the wheel wells.
        corners = [at @ Vector((x*width/2, y*depth/2, z))
                   for z in (-.3, step) for x, y in ((-1,-1),(1,-1),(1,1),(-1,1))]
        for i in range(4):
            k = (i+1)%4
            self.faces[GLASS[0]].append((corners[i], corners[k], corners[k+4], corners[i+4]))
        self.faces[GLASS[0]].append(corners[4:])

    def build(self, depth, columns):
        self.arrivals = []
        self.seed = self.rng.randrange(7)
        r = self.rng.uniform
        for i in range(len(columns)):
            self.stack(i, columns, depth)
        for side in (-1, 1):
            for i in range(8):
                x = -116 + i*33 + r(-6, 6)
                y = side * (depth/2 + r(8, 12) + (11 if i % 3 == 0 else 0))
                for b in range(self.rng.randint(2, 5)):
                    at = frame(x+r(-2.8, 2.8), y+r(-1.6, 1.6)-side*b*.65, b*2.15-.7,
                               r(-65, 65), r(-23, 23), r(-24, 24))
                    self.car(at, r(11.6, 14.2), 3.5, self.rng.choice(PAINT), True, True)

    def deliveries(self, depth, size, sunk):
        # A few fresh arrivals make it clear what the smaller crushed cars
        # were. Leave the salvaged loads and collision columns in place.
        for pose, base in self.arrivals:
            self.car(pose, 14.7, 5.1, PAINT[3 if base%3 else 1], True, True, True)
        heights = [p.z for group in self.faces.values() for f in group for p in f]
        ground = min(heights) + sunk * (max(heights) - min(heights)) / size[1]
        for side in (-1, 1):
            for i in (0, 1, 3, 4, 6):
                pose = frame(-99 + i*33, side*(depth/2+21), ground, -4 + i)
                self.car(pose, 14.7, 5.1, PAINT[3 if i%2 else 1], True, True, True)
            for y in (-10, 8):
                pose = frame(side*137, y, ground, 90)
                self.car(pose, 14.7, 5.1, PAINT[3], True, True, True)

    def export(self, path, size, sunk):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bounds = [(min(a), max(a)) for a in zip(*(p for group in self.faces.values() for f in group for p in f))]
        scale = [s/(b-a) for (a,b), s in zip(bounds, (size[0], size[2], size[1]))]
        offset = [(a+b)/2 for a,b in bounds]
        offset[2] = bounds[2][0] + sunk/scale[2]
        print(path, self.cars, "shells", scale)
        for color, faces in self.faces.items():
            verts = {}
            polys = [[verts.setdefault(tuple(p), len(verts)) for p in face] for face in faces]
            tris = sum(len(face)-2 for face in faces)
            if tris > 20_000:
                raise ValueError(f"{path}: {color} exceeds mesh budget at {tris} triangles")
            print(color, tris)
            mesh = bpy.data.meshes.new("Salvage" + color)
            mesh.from_pydata([tuple((p[i]-offset[i])*scale[i] for i in range(3)) for p in verts], [], polys)
            mesh.update()
            if mesh.validate():
                raise ValueError(f"{path}: invalid {color} geometry")
            mesh.shade_smooth()
            mesh.set_sharp_from_angle(angle=math.radians(36))
            obj = bpy.data.objects.new(mesh.name, mesh)
            bpy.context.collection.objects.link(obj)
            mat = bpy.data.materials.new(color)
            mat.diffuse_color = [pow(v / 255, 2.2) for v in bytes.fromhex(color)] + [1]
            mat.use_nodes = True
            shader = mat.node_tree.nodes.get("Principled BSDF")
            shader.inputs["Base Color"].default_value = mat.diffuse_color
            shader.inputs["Roughness"].default_value = .72
            mesh.materials.append(mat)
        bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_normals=True)


if __name__ == "__main__":
    folder = Path(sys.argv[sys.argv.index("--") + 1]).resolve() / "map" / "large"
    folder.mkdir(parents=True, exist_ok=True)
    for index, (name, (size, sunk, depth, columns)) in enumerate(PILES.items()):
        yard = Yard(61 + index)
        yard.build(depth, columns)
        yard.deliveries(depth, size, sunk)
        yard.export(folder / f"ScrapCars{name}.glb", size, sunk)
