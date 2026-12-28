"""One sample mech from the game's own part models, for the foreground of map pictures.

build(paint1="#c8372d", paint2="#e8e4da") -> the parent empty "Mech" (8 joined meshes are its children): feet at z = 0,
facing +y, 40 design studs tall, about 23 wide. Move or turn the empty. Parts: WarlordLeg x2, WarlordFrame x3,
WarlordFrame2, WarlordShield x2, WarlordCannon x2 (GLBs in $ARENAS_OUT/parts, built by models/kit/build.py);
the cockpit, sensor head, hip axle, cannon yokes and rear exhausts are made here.
Test pictures: python3 mech.py  ->  log/mech.jpg
"""

import math
import folders
import bpy, bmesh
from mathutils import Vector, Matrix

PARTS = str(folders.OUT / "parts")
SCALE = 0.4  # the parts are modeled in game studs, where this mech is 100 tall


def _mat(name, code, rough, metal, glow=0.0, wear=0.0):
    c = [int(code[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    n = nt.nodes["Principled BSDF"]
    n.inputs["Base Color"].default_value = (*c, 1)
    n.inputs["Roughness"].default_value = rough
    n.inputs["Metallic"].default_value = metal
    if glow:
        n.inputs["Emission Color"].default_value = (*c, 1)
        n.inputs["Emission Strength"].default_value = glow
    if wear:
        # blotchy, sun-faded paint: the base color times a slow noise
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 0.55
        tex.inputs["Detail"].default_value = 7
        tex.inputs["Roughness"].default_value = 0.7
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        e = ramp.color_ramp.elements
        e[0].position, e[1].position = 0.38, 0.62
        e[0].color = (*[v * (1 - wear) for v in c], 1)
        e[1].color = (*c, 1)
        nt.links.new(geo.outputs["Position"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], n.inputs["Base Color"])
    return m


class _Mech:
    def __init__(self):
        self.groups = {}  # material key -> [object]

    def keep(self, o, key):
        self.groups.setdefault(key, []).append(o)

    def part(self, name, at, keys, turn=0.0, scale=1.0):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=f"{PARTS}/{name}.glb")
        new = [o for o in bpy.data.objects if o not in before]
        bpy.context.view_layer.update()
        place = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(scale, 4)
        meshes = [(o, place @ o.matrix_world) for o in new if o.type == "MESH"]
        for o, world in meshes:
            me = o.data.copy()
            me.transform(world)
            made = bpy.data.objects.new(o.name, me)
            bpy.context.scene.collection.objects.link(made)
            channel = o.name.split(".")[0]
            self.keep(made, keys[channel])
        for o in new:
            bpy.data.objects.remove(o)

    def solid(self, key, points, bevel=0.45):
        """A beveled block of armor: the hull of `points`."""
        bm = bmesh.new()
        for p in points:
            bm.verts.new(p)
        out = bmesh.ops.convex_hull(bm, input=bm.verts)
        bmesh.ops.delete(
            bm, geom=[v for v in out["geom_interior"] if isinstance(v, bmesh.types.BMVert)], context="VERTS"
        )
        bmesh.ops.dissolve_limit(bm, angle_limit=0.02, verts=bm.verts, edges=bm.edges)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect="EDGES", profile=0.5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("s")
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new("s", me)
        bpy.context.scene.collection.objects.link(o)
        self.keep(o, key)

    def slab(self, key, x, profile, bevel=0.45):
        """A shape drawn from the side [(y, z)], pulled out to half width `x` (a number, or one for each point)."""
        xs = x if isinstance(x, (list, tuple)) else [x] * len(profile)
        self.solid(key, [(s * w, y, z) for s in (-1, 1) for (y, z), w in zip(profile, xs)], bevel)

    def slab_at(self, key, x, half, profile, bevel=0.45):
        self.solid(key, [(x + s * half, y, z) for s in (-1, 1) for y, z in profile], bevel)

    def rod(self, key, a, b, radius, collar=1.35, sides=10):
        """A pipe or axle from a to b with a flange at each end."""
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        length = (b - a).length
        stops = [
            (0, collar * 0.8),
            (0.3, collar),
            (1.3, collar),
            (1.5, 1),
            (length - 1.5, 1),
            (length - 1.3, collar),
            (length - 0.3, collar),
            (length, collar * 0.8),
        ]
        V = []
        for t, m in stops:
            V += [
                a + d * t + (u * math.cos(k * math.tau / sides) + v * math.sin(k * math.tau / sides)) * radius * m
                for k in range(sides)
            ]
        F = [
            [i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k]
            for i in range(len(stops) - 1)
            for k in range(sides)
        ]
        F += [list(range(sides))[::-1], [(len(stops) - 1) * sides + k for k in range(sides)]]
        me = bpy.data.meshes.new("r")
        me.from_pydata(V, [], F)
        me.set_sharp_from_angle(angle=math.radians(40))
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        o = bpy.data.objects.new("r", me)
        bpy.context.scene.collection.objects.link(o)
        self.keep(o, key)


def build(paint1="#c8372d", paint2="#e8e4da"):
    m = _Mech()
    armor = {
        "Primary": "p1",
        "Secondary": "p2",
        "Accent": "brass",
        "Hardware": "dark",
        "Detail": "steel",
        "Glow": "glow",
    }
    # in game studs: legs 50 tall, frame blocks 20 on each side
    for side in (-1, 1):
        m.part("WarlordLeg", (side * 19, 0, 25), armor)
    m.part("WarlordFrame", (0, 0, 44), dict(armor, Primary="p2", Secondary="dark"))
    # the chest is three blocks wide, one more block stands on the middle one
    for x in (-20, 0, 20):
        m.part("WarlordFrame", (x, 0, 64), armor if x else dict(armor, Primary="p2", Secondary="p1"))
    m.part("WarlordFrame2", (0, 0, 84), dict(armor, Primary="p2", Secondary="p1"))
    gun = {"Primary": "p1", "Secondary": "dark", "Accent": "p2", "Hardware": "brass", "Glow": "glow"}
    for side in (-1, 1):
        # a cannon as each arm, held off the side of the chest by a thick yoke
        m.part("WarlordCannon" if side > 0 else "WarlordCannonLeft", (side * 39, 7, 61), gun)
        m.rod("steel", (side * 29.4, 1, 61), (side * 34, 1, 61), 3.6)
        m.slab_at("dark", side * 31.2, 1.6, [(-5, 56), (6, 56), (6, 66), (-5, 66)], 0.8)
        # hip axle into the leg
        m.rod("steel", (side * 9.5, 0, 44), (side * 15.5, 0, 44), 4.2)

        # pauldron over the outer chest block and a plate down its side
        def pts(shape):
            return [(side * x, y, z) for x, y, z in shape]

        m.solid(
            "p1",
            pts(
                [
                    (x, y, z)
                    for y, t in ((-11, 0), (11.5, 1))
                    for x, z in ((22.5, 73.8), (33.5, 71), (34, 75.5 - t), (30, 80 - t), (23, 79 - t))
                ]
            ),
            1.0,
        )
        for y in (-5, 0, 5):
            m.rod("steel", (side * 32.6, y, 75), (side * 35.2, y, 75), 0.8, 1.5, 8)
    # cockpit: a nose built out of the chest, a slanted glowing window under a heavy brow, a chin guard
    m.slab("p2", [8.6, 8.6, 6.6, 6.6, 8.6], [(9, 55), (9, 66), (17, 63), (19.5, 59), (16, 54)], 0.7)
    m.slab("glow", [6.6, 6.6, 5.2, 5.2], [(10, 65.6), (10, 71.4), (16.6, 64.2), (15.4, 63)], 0.25)
    for x in (-6.4, 0, 6.4):
        w = 1.0 if x == 0 else 1.2
        m.solid(
            "dark",
            [
                (x * (1 if y < 12 else 0.8) + s * w * 0.5, y, z + t)
                for s in (-1, 1)
                for t in (0, 1.1)
                for y, z in ((10, 71), (16.9, 63.6))
            ],
            0.2,
        )
    m.slab("p1", [9.6, 9.6, 6.4, 6.4], [(9, 70.5), (9, 74.6), (15.5, 70), (15, 68.6)], 0.7)
    m.slab("p1", [6.4, 6.4, 4.2, 4.2], [(14, 53), (16, 58.4), (21, 58), (19.5, 54)], 0.6)
    for side in (-1, 1):
        m.solid(
            "p1",
            [
                (side * x, y, z)
                for x, y, z in (
                    (6.2, 9, 63),
                    (9.4, 9, 63),
                    (6.2, 9, 71),
                    (9.4, 9, 71),
                    (6.2, 17.4, 61),
                    (7.6, 17.4, 61),
                    (6.2, 16, 65),
                )
            ],
            0.4,
        )
        m.rod("glow", (side * 4.2, 19.6, 56.2), (side * 4.2, 21.8, 56.2), 1.0, 1.25, 8)
    m.slab("p1", [5.5, 5.5, 3.0, 3.0], [(9.6, 50), (11.6, 49), (11.6, 37), (9.6, 36)], 0.6)
    m.slab("dark", [3.6, 3.6, 2.4, 2.4], [(8, 34.5), (11, 34.5), (11, 38), (8, 38)], 0.5)
    for side in (-1, 1):
        # intake boxes on the shoulders, beside the top block
        m.solid(
            "dark",
            [
                (side * x, y, z)
                for x, y, z in (
                    (9.5, -7, 73.6),
                    (19, -7, 73.6),
                    (9.5, 7, 73.6),
                    (19, 7, 73.6),
                    (9.5, -6, 84),
                    (16, -6, 81),
                    (9.5, 4, 84),
                    (16, 4, 81),
                )
            ],
            1.0,
        )
        for y in (-3.5, 0, 3.5):
            m.rod("steel", (side * 11, y - 1, 83.5), (side * 16, y - 1, 81.4), 0.9, 1.3, 8)
    # sensor head on top
    m.rod("dark", (0, 0, 92.5), (0, 0, 95), 3.6, 1.2)
    m.slab("p1", [5.6, 5.6, 4.0, 4.0, 4.4, 4.4], [(-5, 94), (6, 94), (4, 100), (-3.5, 100), (-6, 97), (7.4, 96)], 0.6)
    m.slab("glow", 3.6, [(5.6, 95.8), (8.0, 95.8), (7.2, 97.1), (5.4, 97.1)], 0.15)
    m.rod("steel", (-3.6, -3, 98), (-6.5, -5, 108 - 8.0), 0.45, 1.5, 6)
    # engine pack and two exhaust stacks behind
    m.slab("dark", [8, 8, 6.5, 6.5], [(-9, 54), (-9, 76), (-16, 72), (-16, 58)], 0.9)
    for z in (60.5, 64.5, 68.5):
        m.slab("steel", 5.0, [(-15.6, z), (-17, z + 0.3), (-17, z + 1.7), (-15.6, z + 2)], 0.25)
    for side in (-1, 1):
        m.rod("steel", (side * 7.6, -13.5, 68), (side * 9.4, -17, 88), 2.3, 1.35)
        m.rod("dark", (side * 9.25, -16.7, 86), (side * 9.8, -17.8, 92), 2.7, 1.2)

    mats = {
        "p1": _mat("mech paint 1", paint1, 0.42, 0.25, wear=0.38),
        "p2": _mat("mech paint 2", paint2, 0.48, 0.15, wear=0.28),
        "dark": _mat("mech hardware", "#33353c", 0.42, 0.75),
        "steel": _mat("mech steel", "#9a9ea6", 0.34, 0.85, wear=0.3),
        "brass": _mat("mech brass", "#d39a35", 0.34, 0.8),
        "glow": _mat("mech glow", "#38d6ff", 0.3, 0, glow=2.4),
    }
    root = bpy.data.objects.new("Mech", None)
    bpy.context.scene.collection.objects.link(root)
    made = []
    for key, objects in m.groups.items():
        # one mesh for each material
        bm = bmesh.new()
        for o in objects:
            me = o.data
            me.materials.clear()
            for layer in list(me.color_attributes):
                me.color_attributes.remove(layer)
            bm.from_mesh(me)
        joined = bpy.data.meshes.new(f"mech_{key}")
        bm.to_mesh(joined)
        bm.free()
        for o in objects:
            old = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(old)
        joined.materials.append(mats[key])
        joined.set_sharp_from_angle(angle=math.radians(35))
        joined.polygons.foreach_set("use_smooth", [True] * len(joined.polygons))
        o = bpy.data.objects.new(f"mech_{key}", joined)
        bpy.context.scene.collection.objects.link(o)
        made.append(o)
    # feet on the ground, 40 design studs tall
    low = min(v.co.z for o in made for v in o.data.vertices)
    high = max(v.co.z for o in made for v in o.data.vertices)
    fit = Matrix.Scale(40 / (high - low), 4) @ Matrix.Translation((0, 0, -low))
    for o in made:
        o.data.transform(fit)
        o.parent = root
    return root
