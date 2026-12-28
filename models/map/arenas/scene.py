"""Dresses and renders the seven arenas: python3 -W ignore scene.py <map> <view,view,...> [samples] [width]  -> <map>/<view>.jpg
The ground is the one that Roblox builds: its colors, its pictures in the folder `pictures` beside the maps, and its cliffs (cliffs.py).
Views: air, hero, lifts (or lift3-17 for two of the 32), loading, play, scale. `find` lists camera candidates for hero and play without rendering."""

import folders
import sys, os, re, copy, math, json, time, importlib, importlib.util, multiprocessing, warnings

warnings.simplefilter("ignore")
import numpy as np, bpy
from PIL import Image
from scipy import ndimage as nd
from mathutils import Vector, Matrix
from types import SimpleNamespace

sys.dont_write_bytecode = True
T0 = time.time()
MAP, VIEWS = sys.argv[1], sys.argv[2].split(",")
SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 24
WIDE = int(sys.argv[4]) if len(sys.argv) > 4 else 960
OUT = folders.run(MAP)[:-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
import wrecks as W, wreckmat, plants, tracks
import cliffs
import camps
import footing
import arena_export
import arena_places
import ground_textures
from nature import earthen
import looks
from looks import LOOKS, LANDMARK, HERO, LOADING, PLANTS, mixed, shaded, shown, usual

L = LOOKS[MAP]
R = 3200
HAZE = L["haze"]
LEVEL = looks.LEVEL.get(MAP)
KIND = L["second"][0] if L["second"] else None


# How many stops brighter than white the pictures are taken, the same on every map: a color of the ground then looks as light as in
# Roblox (measured on the first arena's pictures of 2026-12-25). What shines by itself, such as the sky, gets that much less.
BRIGHT = 0.6
SHINE = 2**-BRIGHT


def lin(code):
    c = [int(code[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1,)


def shade(code, k):
    return "#" + "".join(f"{min(255, int(int(code[i : i + 2], 16) * k)):02x}" for i in (1, 3, 5))


# ---------------------------------------------------------------- height map
LAND = np.load(f"{OUT}/land.npz")
H0 = LAND["h"].astype(np.float32)
N = H0.shape[0]
CELL = 2 * R / (N - 1)
AX = np.linspace(-R, R, N).astype(np.float32)
X, Y = np.meshgrid(AX, AX)
RAD = np.hypot(X, Y)
# Where the map's second ground lies, with a rim for the drawing of its water.
LOOK = nd.binary_dilation(LAND["second"], iterations=3) if "second" in LAND else np.zeros_like(H0, bool)


def painted():
    """What each cell of the ground is made of, as arena_export.py has it."""
    middles = arena_export.middles
    second = middles(LAND["second"].astype(float)) >= 0.5 if "second" in LAND else None
    lifts = np.c_[LAND["pads"], LAND["faces"]]
    return arena_export.paint(
        middles(LAND["h"]),
        middles(LAND["slope"]),
        LAND["roads"],
        second,
        LAND["earth"][:-1, :-1],
        lifts,
        LAND["shore"] if "shore" in LAND else None,
        LAND["blown"],
        LAND["yards"],
        stains=LAND["stains"] if "stains" in LAND else None,
        meadow="meadow" in LAND,
    )


PAINT = painted()
with open(f"{OUT}/prints.json") as file:
    PRINTS = np.array(json.load(file)["prints"]).reshape(-1, 3)
Image.fromarray(cliffs.marks(H0 * W.GROW, PRINTS)[::-1]).save(f"{OUT}/marks.png", compress_level=1)
# The ground as Roblox builds it, in points of 2 studs, and every second one of them.
FINE = cliffs.built(H0 * W.GROW, PAINT == arena_export.ROCK, PRINTS) / W.GROW
if KIND == "water":  # acid is tiles of its own (lava_tiles)
    pool = LOOK & (H0 < LEVEL)
    H0 = np.where(pool, H0, FINE[::2, ::2]).astype(np.float32)
    FINE = np.where(np.pad(np.repeat(np.repeat(pool[:-1, :-1], 2, 0), 2, 1), ((0, 1), (0, 1))), LEVEL, FINE)
H = FINE[::2, ::2].astype(np.float32)
# The same in studs of the game.
HIGH = (FINE * W.GROW).astype(np.float32)


def ground(x, y):
    return float(H[min(max(int((y + R) / CELL + 0.5), 0), N - 1), min(max(int((x + R) / CELL + 0.5), 0), N - 1)])


def slope_of(a, sigma):
    s = nd.gaussian_filter(a, sigma)
    gy, gx = np.gradient(s, CELL)
    return np.degrees(np.arctan(np.hypot(gx, gy))).astype(np.float32)


def smooth01(a):
    a = np.clip(a, 0, 1)
    return a * a * (3 - 2 * a)


def attributes():
    out = {}
    kind = np.pad(PAINT, ((0, 1), (0, 1)), mode="edge")
    soft = lambda *of: nd.gaussian_filter(np.isin(kind, of).astype(np.float32), 0.8)
    # Water and acid are flat tiles, hidden where the ground is higher.
    sec = smooth01((LEVEL + 2 - H0) / 4) * LOOK if KIND in ("water", "acid") else soft(arena_export.SECOND)
    out["sec"] = sec.astype(np.float32)
    out["depth"] = np.clip((LEVEL - H0) / 34, 0, 1) if KIND in ("water", "acid") else np.zeros_like(H)
    # how close a shore is: foam on water and acid
    if KIND in ("water", "acid"):
        d = nd.distance_transform_edt(sec > 0.5).astype(np.float32) * CELL
        out["shore"] = np.clip(1 - d / 40, 0, 1)
    else:
        out["shore"] = np.zeros_like(H)
    e = arena_export
    out |= dict(
        band=soft(e.PATCH), way=soft(e.ROAD, e.RUT), worn=soft(e.RUT), dried=soft(e.CRUST), gravel=soft(e.GRAVEL)
    )
    rock = np.maximum(soft(e.ROCK), cliffs.cut(HIGH, kind == e.ROCK)[::2, ::2])
    if KIND not in ("water", "acid"):
        out["sec"] *= 1 - rock
    return out | dict(rock=rock)


# ---------------------------------------------------------------- shader helper
class Nodes:
    """Small helper to write shader graphs in a few lines."""

    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()

    def n(self, kind, _in=None, **props):
        node = self.t.nodes.new(kind)
        for k, v in props.items():
            setattr(node, k, v)
        for k, v in (_in or {}).items():
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, node.inputs[k])
            else:
                node.inputs[k].default_value = v
        return node

    def math(self, op, a, b=0.0, clamp=False):
        return self.n("ShaderNodeMath", {0: a, 1: b}, operation=op, use_clamp=clamp).outputs[0]

    def mul(self, *a):
        v = a[0]
        for b in a[1:]:
            v = self.math("MULTIPLY", v, b)
        return v

    def add(self, *a):
        v = a[0]
        for b in a[1:]:
            v = self.math("ADD", v, b)
        return v

    def inv(self, a):
        return self.math("SUBTRACT", 1.0, a)

    def mix(self, f, a, b, mode="MIX"):
        return self.n("ShaderNodeMix", {0: f, 6: a, 7: b}, data_type="RGBA", blend_type=mode).outputs[2]

    def val(self, f, a, b):
        return self.n("ShaderNodeMix", {0: f, 2: a, 3: b}, data_type="FLOAT").outputs[0]

    def ramp(self, v, a, b):
        return self.n("ShaderNodeMapRange", {0: v, 1: a, 2: b}, interpolation_type="SMOOTHSTEP").outputs[0]

    def attr(self, name):
        return self.n("ShaderNodeAttribute", attribute_name=name).outputs["Fac"]

    def noise(self, scale, vec, detail=5, rough=0.55):
        return self.n(
            "ShaderNodeTexNoise", {"Vector": vec, "Scale": scale, "Detail": detail, "Roughness": rough}
        ).outputs[0]

    def cells(self, scale, vec, feature="DISTANCE_TO_EDGE"):
        o = self.n("ShaderNodeTexVoronoi", {"Vector": vec, "Scale": scale}, feature=feature, voronoi_dimensions="2D")
        return o.outputs["Distance"] if feature == "DISTANCE_TO_EDGE" else o

    def xyz(self, x, y, z):
        return self.n("ShaderNodeCombineXYZ", {0: x, 1: y, 2: z}).outputs[0]

    def finish(
        self, color, rough=0.85, metal=0.0, bump=None, strength=0.5, dist=1.0, glow=None, glow_color=None, spec=0.3
    ):
        inp = {"Base Color": color, "Roughness": rough, "Metallic": metal, "Specular IOR Level": spec}
        if bump is not None:
            inp["Normal"] = self.n("ShaderNodeBump", {"Height": bump, "Strength": strength, "Distance": dist}).outputs[
                0
            ]
        if glow is not None:
            inp["Emission Color"], inp["Emission Strength"] = glow_color, glow
        s = self.n("ShaderNodeBsdfPrincipled", inp).outputs[0]
        self.n("ShaderNodeOutputMaterial", {"Surface": hazed(self.t, s)})
        return self.m


HAZE_FAR = [-46000.0]


def hazed(t, shader):
    """Dust in the air: far things fade into the sky."""
    n = lambda kind: t.nodes.new(kind)
    cd, div, ex, sub, mul, lp = (
        n("ShaderNodeCameraData"),
        n("ShaderNodeMath"),
        n("ShaderNodeMath"),
        n("ShaderNodeMath"),
        n("ShaderNodeMath"),
        n("ShaderNodeLightPath"),
    )
    div.operation, ex.operation, sub.operation, mul.operation = "DIVIDE", "EXPONENT", "SUBTRACT", "MULTIPLY"
    t.links.new(cd.outputs["View Distance"], div.inputs[0])
    div.inputs[1].default_value = HAZE_FAR[0]
    t.links.new(div.outputs[0], ex.inputs[0])
    sub.inputs[0].default_value = 1.0
    t.links.new(ex.outputs[0], sub.inputs[1])
    t.links.new(sub.outputs[0], mul.inputs[0])
    t.links.new(lp.outputs["Is Camera Ray"], mul.inputs[1])
    e, mx = n("ShaderNodeEmission"), n("ShaderNodeMixShader")
    e.inputs[0].default_value = lin(HAZE)
    e.inputs[1].default_value = 0.9 * SHINE
    t.links.new(mul.outputs[0], mx.inputs[0])
    t.links.new(shader, mx.inputs[1])
    t.links.new(e.outputs[0], mx.inputs[2])
    return mx.outputs[0]


# The picture of each kind of ground, and how many studs it covers in the game. Grass and snow are Roblox's own.
GROUNDS = dict(
    Sand=("Sand", 120),
    Ground=("Gravel", 100),
    Mud=("Road", 110),
    Salt=("Road", 90),
    Sandstone=("Crust", 130),
    Pavement=("Crust", 180),
)
GROUNDS |= dict(Cobblestone=("Gravel", 84), Rock=("Rock", 160), Snow=("Sand", 120))


def laid(k, material):
    """The light and dark in a kind of ground, around 1."""
    if GROUNDS.get(material):
        share = 0.45 if material == "Snow" else 1.0
        return k.mix(share, (1, 1, 1, 1), picture(k, *GROUNDS[material]))
    # Roblox's own grass: leaves in clumps of 4 to 12 studs.
    p = k.n("ShaderNodeNewGeometry").outputs["Position"]
    clumps = k.val(0.6, k.noise(0.22, p, 4, 0.7), k.noise(0.7, p, 3, 0.7))
    return k.mix(k.ramp(clumps, 0.32, 0.68), (0.62, 0.62, 0.62, 1), (1.42, 1.42, 1.42, 1))


def marks(k, place):
    """Where the ruts of the roads are and where feet stood. Both are smaller than the cells of the map."""
    image = bpy.data.images.load(f"{OUT}/marks.png")
    image.colorspace_settings.name = "Non-Color"
    at = k.n("ShaderNodeVectorMath", {0: place, 1: (R, R, R)}, operation="ADD").outputs[0]
    at = k.n("ShaderNodeVectorMath", {0: at, 3: 1 / (2 * R)}, operation="SCALE").outputs[0]
    return k.n("ShaderNodeSeparateColor", {0: k.n("ShaderNodeTexImage", {0: at}, image=image).outputs[0]}).outputs


def relief(k, material):
    """How high each point of a kind of ground stands out."""
    if material not in GROUNDS:
        return k.mul(k.n("ShaderNodeRGBToBW", {0: laid(k, material)}).outputs[0], 1.4)
    return raised(k, *GROUNDS[material])


def picture(k, name, studs):
    """A picture of the ground (ground_textures.py) as light and dark around 1."""
    return k.n("ShaderNodeVectorMath", {0: tiled(k, name + "Color", studs), 3: 1 / 0.6}, operation="SCALE").outputs[0]


def raised(k, name, studs):
    """How high each point of that picture stands out."""
    return k.mul(tiled(k, name + "Height", studs), studs / W.GROW / ground_textures.DEEP)


def tiled(k, name, studs):
    """One of its files, which repeats every so many studs of the game."""
    image = bpy.data.images.load(f"{folders.OUT}/pictures/Ground{name}.png", check_existing=True)
    if name.endswith("Height"):
        image.colorspace_settings.name = "Non-Color"
    return k.n(
        "ShaderNodeTexImage",
        {
            0: k.n(
                "ShaderNodeVectorMath",
                {0: k.n("ShaderNodeNewGeometry").outputs["Position"], 3: W.GROW / studs},
                operation="SCALE",
            ).outputs[0]
        },
        image=image,
        projection="BOX",
        projection_blend=0.25,
    ).outputs[0]


def flat_mat(code, rough=0.7, metal=0.0, glow=0.0, name=None, grain=0.0):
    k = Nodes(name or "m" + code)
    col = lin(code)
    if grain:
        p = k.n("ShaderNodeNewGeometry").outputs["Position"]
        col = k.mix(k.ramp(k.noise(0.02, p), 0.35, 0.65), lin(shade(code, 1 - grain)), lin(shade(code, 1 + grain)))
    return k.finish(col, rough, metal, glow=glow if glow else None, glow_color=lin(code) if glow else None)


# ---------------------------------------------------------------- ground
def ground_kinds():
    """Material and color of each kind of ground, as pack.py gives them to the game."""
    with open(f"{OUT}/looks.json") as file:
        kinds = json.load(file)["kinds"]
    return [(material, shown("#" + "".join(f"{v:02x}" for v in code), material)) for material, code in kinds]


def ground_material():
    k = Nodes("ground")
    p = k.n("ShaderNodeNewGeometry").outputs["Position"]
    s = k.n("ShaderNodeSeparateXYZ", {0: p})
    px, py = s.outputs[0], s.outputs[1]
    mid, small, grain = k.noise(0.009, p, 5), k.noise(0.05, p, 5), k.noise(0.3, p, 3)
    materials, codes = zip(*ground_kinds())
    kinds = [lin(code) for code in codes]
    e = arena_export
    jag = k.mul(k.math("SUBTRACT", small, 0.5), 0.5)
    # Roblox draws a hard border between two kinds of ground.
    ragged = lambda name: k.ramp(k.add(k.attr(name), jag), 0.46, 0.54)
    onroad, (rut, foot, _) = ragged("way"), marks(k, p)
    col = k.mix(ragged("band"), kinds[e.DUST], kinds[e.PATCH])
    col = k.mix(ragged("dried"), col, kinds[e.CRUST])
    col = k.mix(ragged("gravel"), col, kinds[e.GRAVEL])
    col = k.mix(onroad, col, k.mix(k.math("MAXIMUM", ragged("worn"), rut), kinds[e.ROAD], kinds[e.RUT]))
    # A foot presses each kind of ground to a darker one, as PRESSED in arena_ground.luau has it.
    pressed = k.mix(ragged("band"), kinds[e.PATCH], kinds[e.ROAD])
    pressed = k.mix(ragged("gravel"), pressed, kinds[e.ROAD])
    dark = (*(v * 0.58 for v in kinds[e.ROAD][:3]), 1)  # 0.78 of the road's color
    col = k.mix(foot, col, k.mix(onroad, pressed, dark))
    ground_h = k.mul(small, 1.6)
    ground_r = 0.9
    # rock: its colors lie in layers, as pack.py gives them to the game
    rock = k.n("ShaderNodeAttribute", attribute_name="layer").outputs["Color"]
    face, rough_rock = k.mul(small, 0.4), 0.16 if MAP == "glacier" else 0.9
    f = ragged("rock")
    col = k.mix(f, col, rock)
    height = k.val(f, ground_h, face)
    rough = k.val(f, ground_r, rough_rock)
    # The pictures that the game lays over these colors.
    lie = lambda index: laid(k, materials[index])
    detail, deep = lie(e.DUST), relief(k, materials[e.DUST])
    for name, index in (("band", e.PATCH), ("dried", e.CRUST), ("gravel", e.GRAVEL), ("way", e.ROAD), ("rock", e.ROCK)):
        much = f if name == "rock" else ragged(name)
        detail, deep = k.mix(much, detail, lie(index)), k.val(much, deep, relief(k, materials[index]))
    col = k.mix(1.0, col, detail, "MULTIPLY")
    height = k.add(height, deep)
    emit, ecol = None, None
    sec = k.attr("sec")
    if not KIND:  # a second tone of the loose ground, as the meadows of Watch Hill
        col = k.mix(k.ramp(k.add(sec, k.mul(jag, 0.6)), 0.46, 0.54), col, kinds[e.SECOND])
    if KIND:
        kind, ca, cb, cg = L["second"]
        jag = k.mul(k.math("SUBTRACT", k.noise(0.02, p, 5, 0.65), 0.5), 1.1)
        m = k.ramp(k.add(sec, jag if kind in ("salt", "ice") else k.mul(jag, 0.3)), 0.46, 0.54)
        m = k.mul(m, k.ramp(sec, 0.02, 0.15))
        warp = k.n(
            "ShaderNodeVectorMath", {0: p, 1: k.xyz(k.mul(mid, 46.0), k.mul(small, 14.0), 0.0)}, operation="ADD"
        ).outputs[0]
        if kind == "salt":
            sc = k.mix(1.0, kinds[e.SECOND], lie(e.SECOND), "MULTIPLY")
            sh, sr = relief(k, materials[e.SECOND]), 0.9
        elif kind == "ice":
            e1 = k.cells(1 / 150.0, warp)
            e2 = k.cells(1 / 55.0, warp)
            sc = k.mix(1.0, kinds[e.SECOND], lie(e.SECOND), "MULTIPLY")
            crack = k.math(
                "MAXIMUM",
                k.inv(k.ramp(e1, 0.006, 0.02)),
                k.mul(k.inv(k.ramp(e2, 0.005, 0.02)), k.ramp(small, 0.45, 0.62), 0.75),
            )
            sc = k.mix(k.mul(crack, 0.85), sc, lin("#e6fbff"))
            drift = k.noise(1.0, k.xyz(k.mul(px, 0.004), k.mul(py, 0.014), 0.0), 7, 0.62)
            snow = k.ramp(drift, 0.55, 0.62)
            sc = k.mix(snow, sc, lin("#eef6fc"))
            sh = k.add(k.mul(snow, 2.0), k.mul(grain, 0.05))
            sr = k.val(snow, 0.08, 0.8)
        elif kind == "water":
            depth = k.attr("depth")
            shore = k.attr("shore")
            sc = k.mix(k.ramp(depth, 0.05, 0.85), lin("#3fa9c4"), lin("#15628f"))
            sc = k.mix(k.mul(k.ramp(shore, 0.35, 0.95), 0.75), sc, lin("#8fd8d4"))
            foam = k.mul(k.ramp(k.add(shore, k.mul(k.math("SUBTRACT", k.noise(0.07, p), 0.5), 1.6)), 0.8, 1.0), 0.9)
            sc = k.mix(foam, sc, lin("#f0faf8"))
            sh = k.noise(0.05, k.xyz(px, k.mul(py, 1.8), 0.0), 3)
            sr = 0.07
        elif kind == "acid":  # the dark floor under the tiles and the wet rim
            sc = lin("#22330c")
            sh, sr = k.noise(0.05, p, 3), 0.25
        elif kind == "lava":  # its crust: the lava itself is tiles of its own (lava_tiles)
            sc = k.mix(1.0, kinds[e.SECOND], lie(e.SECOND), "MULTIPLY")
            sh, sr = relief(k, materials[e.SECOND]), 0.9
        col = k.mix(m, col, sc)
        height = k.val(m, height, sh)
        rough = k.val(m, rough, sr)
    spec = 0.3
    if MAP == "glacier":
        spec = 0.5
    return k.finish(col, rough, bump=height, strength=1, dist=1.0, glow=emit, glow_color=ecol, spec=spec)


def add_mesh(name, verts, quads, mat, smooth=False):
    me = bpy.data.meshes.new(name)
    v = np.asarray(verts, np.float32)
    q = np.asarray(quads, np.int32)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.ravel())
    me.loops.add(q.size)
    me.loops.foreach_set("vertex_index", q.ravel())
    me.polygons.add(len(q))
    me.polygons.foreach_set("loop_start", np.arange(0, q.size, q.shape[1], dtype=np.int32))
    me.update()
    # Blender takes a mesh made like this for smooth until told otherwise.
    me.shade_smooth() if smooth else me.shade_flat()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def crusted(name, color, crust, thin):
    """What glows under the plates of its crust (pool_crust.py)."""
    k = Nodes(name)
    code = lambda rgb: lin("#" + "".join(f"{v:02x}" for v in rgb))
    at = k.n("ShaderNodeVectorMath", {0: k.n("ShaderNodeNewGeometry").outputs["Position"]}, operation="SCALE")
    at.inputs["Scale"].default_value = 1 / crust["wide"]
    image = bpy.data.images.load(f"{folders.OUT}/pictures/PoolCrust.png", check_existing=True)
    plates = k.n("ShaderNodeTexImage", {0: at.outputs[0]}, image=image)
    over = k.mul(plates.outputs["Alpha"], 1 - crust["clear"] - thin)
    shown_ = k.mix(1.0, plates.outputs["Color"], code(crust["color"]), "MULTIPLY")
    return k.finish(k.mix(over, code(color), shown_), 0.8, 0.0, glow=k.inv(over), glow_color=code(color))


def pool_tiles():
    """Acid and lava as the game builds them: flat glowing tiles that the ground hides wherever it is higher."""
    with open(f"{OUT}/looks.json") as file:
        pool = json.load(file).get("pool") or {}
    made = {}
    for x, y, wide, deep, level, hot, *turned in pool.get("tiles", ()):
        turned = math.radians(turned[0]) if turned else 0.0
        outline = [(-wide / 2, -deep / 2), (wide / 2, -deep / 2), (wide / 2, deep / 2), (-wide / 2, deep / 2)]
        c, s = math.cos(turned), math.sin(turned)
        made.setdefault(hot, []).append([(x + u * c - v * s, y + u * s + v * c, level) for u, v in outline])
    for hot, faces in made.items():
        corners = [p for face in faces for p in face]
        add_mesh(
            f"pool{hot}",
            corners,
            np.arange(len(corners)).reshape(-1, len(faces[0])),
            crusted(f"pool{hot}", pool["hot" if hot else "color"], pool["crust"], 0.35 * hot),
        )


def lift_plates():
    """The plate that a mech stands on (lift_plate.py), level with the steel around it."""
    k = Nodes("liftplate")
    image = bpy.data.images.load(f"{folders.OUT}/pictures/LiftPlate.png")
    shown_ = k.n(
        "ShaderNodeTexImage", {0: k.n("ShaderNodeAttribute", attribute_name="uv").outputs["Vector"]}, image=image
    )
    material = k.finish(shown_.outputs[0], 0.6, 0.3)
    half, corners, uvs = 180 / W.GROW, [], []
    for (x, y), turned in zip(LAND["pads"], np.radians(LAND["faces"])):
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            u, v = a * half, b * half
            corners.append(
                (
                    x + u * math.cos(turned) - v * math.sin(turned),
                    y + u * math.sin(turned) + v * math.cos(turned),
                    ground(x, y) + 0.6,
                )
            )
            uvs.append((b / 2 + 0.5, 0.5 - a / 2, 0))
    plate = add_mesh("plates", corners, np.arange(len(corners)).reshape(-1, 4), material)
    plate.data.attributes.new("uv", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.ravel(uvs))


def layers(points):
    """The color of the rock at these points of the map."""
    kinds = [lin(code) for _, code in ground_kinds()]
    # Rock, dark and pale rock, the orange layer that only the first map has, and gravel.
    colors = np.array([kinds[number] for number in (4, 5, 6, 10 if len(kinds) > 10 else 4, arena_export.GRAVEL)])
    x, z, y = ((points[:, 0] + R) * W.GROW, (points[:, 1] + R) * W.GROW, points[:, 2] * W.GROW)
    foot = nd.map_coordinates(FOOT, (z / cliffs.CELL, x / cliffs.CELL), order=0, mode="nearest")
    return colors[cliffs.color(x, z, y, foot)]


FOOT = nd.minimum_filter(HIGH, 17)
# How far from a camera the cliffs are drawn with their ledges, and how many degrees from its middle. The others are coarser.
REACH, ASIDE = 1000, 53


def cliff(corner):
    return cliffs.piece(HIGH, *corner)


def terrain(eyes):
    """The ground, and the cliffs with their ledges that a camera at one of these places sees, turned this many degrees."""
    wide = cliffs.PIECE
    north, east = np.gradient(HIGH, cliffs.CELL)
    steep = nd.maximum_filter(np.hypot(north, east) > 0.6, 17)
    cut = np.add.reduceat(
        np.add.reduceat(steep[:-1, :-1], np.arange(0, 3200, wide), 0, int), np.arange(0, 3200, wide), 1
    )
    middle = (np.arange(len(cut)) + 0.5) * wide * 2 - R
    seen = np.zeros(cut.shape, bool)
    for x, y, turned in eyes:
        far, way = np.hypot(middle - x, middle[:, None] - y), np.degrees(np.arctan2(middle[:, None] - y, middle - x))
        # A piece reaches 60 from its middle.
        aside = np.abs((way - turned + 180) % 360 - 180) - np.degrees(np.arctan2(60, far))
        seen |= (far < 240) | (far < REACH) & (aside < ASIDE)
    cut = (cut > 40) & seen & (np.hypot(middle, middle[:, None]) < 3090)
    print(f"{MAP}: {cut.sum()} pieces of cliff", flush=True)
    first = 0
    corners = [(r * wide, c * wide) for r, c in np.argwhere(cut)]
    if "fork" in multiprocessing.get_all_start_methods():
        with multiprocessing.get_context("fork").Pool(3) as pool:
            made = pool.map(cliff, corners)
    else:  # Windows
        made = [cliff(corner) for corner in corners]
    corners, triangles = [], []
    for points, faces in made:
        corners.append(points / W.GROW - (R, R, 0))
        triangles.append(faces + first)
        first += len(points)

    i = np.arange(N * N).reshape(N, N)
    q = np.c_[i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()]
    q = q[RAD.ravel()[q[:, 0]] < 3125]
    # Behind the ledges the plain ground stays, a little deeper, so no gap shows between two pieces.
    inside = np.pad(np.repeat(np.repeat(cut, wide // 2, 0), wide // 2, 1), 1)
    inside = nd.minimum_filter(inside, 2)[1:, 1:]
    plain = np.where(inside, nd.grey_erosion(FINE, size=(17, 17))[::2, ::2] - 2, H)
    used = np.zeros(N * N, bool)
    used[q.ravel()] = True
    new = np.cumsum(used) - 1
    material, given = ground_material(), attributes()
    # From far away Roblox draws a cliff from large, rough facets, not as a curtain.
    bent = [X.ravel()[used], Y.ravel()[used]]
    rough = given["rock"].ravel()[used]
    for axis, seed in ((0, 3.3), (1, 7.7)):
        bent[axis] = bent[axis] + rough * 13 * cliffs.noise(
            X.ravel()[used] / 19, Y.ravel()[used] / 19, plain.ravel()[used] / 26 + seed
        )
    grounds = [(np.c_[bent[0], bent[1], plain.ravel()[used]], new[q])]
    if corners:
        grounds.append((np.concatenate(corners), np.concatenate(triangles)))
    for index, (points, faces) in enumerate(grounds):
        o = add_mesh("ground", points, faces, material, smooth=index == 0)
        at = (points[:, 1] + R) / CELL, (points[:, 0] + R) / CELL
        for name, a in given.items():
            values = nd.map_coordinates(np.asarray(a, np.float32), at, order=1, mode="nearest")
            if name == "sec" and index and KIND in ("water", "acid"):
                values *= points[:, 2] < LEVEL + 1  # no water runs up a cliff
            o.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", values)
            if name == "rock":  # Roblox draws only rock with flat faces
                o.data.polygons.foreach_set("use_smooth", values[faces].mean(1) < 0.5)
        o.data.attributes.new("layer", "FLOAT_COLOR", "POINT").data.foreach_set(
            "color", layers(points).astype(np.float32).ravel()
        )


# ---------------------------------------------------------------- sky and light
SUN_AZ = {"crevasse": 312}  # its long view looks west: the sun from behind the camera


def sky():
    col, az, el = L["sun"]
    az = SUN_AZ.get(MAP, az)
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()
    scene.world = w
    n = lambda kind: t.nodes.new(kind)
    co, sep, rm, bg, out = (
        n("ShaderNodeTexCoord"),
        n("ShaderNodeSeparateXYZ"),
        n("ShaderNodeValToRGB"),
        n("ShaderNodeBackground"),
        n("ShaderNodeOutputWorld"),
    )
    t.links.new(co.outputs["Generated"], sep.inputs[0])
    t.links.new(sep.outputs[2], rm.inputs[0])
    e = rm.color_ramp.elements
    e[0].position, e[0].color = 0.0, lin(HAZE)
    e[1].position, e[1].color = 0.5, lin("#1d6cc8")
    m = e.new(0.1)
    m.color = lin("#6cb6ec")
    no, mp, cr, mx = n("ShaderNodeTexNoise"), n("ShaderNodeMapping"), n("ShaderNodeValToRGB"), n("ShaderNodeMix")
    mx.data_type = "RGBA"
    mp.inputs["Scale"].default_value = (1.6, 1.6, 6.0)
    no.inputs["Scale"].default_value = 2.1
    no.inputs["Detail"].default_value = 9
    no.inputs["Roughness"].default_value = 0.6
    t.links.new(co.outputs["Generated"], mp.inputs[0])
    t.links.new(mp.outputs[0], no.inputs["Vector"])
    t.links.new(no.outputs[0], cr.inputs[0])
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = 0.49, 0.70
    t.links.new(cr.outputs[0], mx.inputs[0])
    t.links.new(rm.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = lin("#ffffff")
    t.links.new(mx.outputs[2], bg.inputs[0])
    t.links.new(bg.outputs[0], out.inputs[0])
    # what the camera sees is the sky as painted; what lights the ground is a bit softer and less blue
    lp, st = n("ShaderNodeLightPath"), n("ShaderNodeMapRange")
    t.links.new(lp.outputs["Is Camera Ray"], st.inputs[0])
    st.inputs[3].default_value = 0.95
    st.inputs[4].default_value = 1.08 * SHINE
    t.links.new(st.outputs[0], bg.inputs[1])
    d = bpy.data.lights.new("sun", "SUN")
    d.energy, d.angle, d.color = 4.4, 0.012, lin(col)[:3]
    o = bpy.data.objects.new("sun", d)
    a, b = math.radians(az), math.radians(el)
    o.rotation_euler = (
        Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))).to_track_quat("Z", "Y").to_euler()
    )
    scene.collection.objects.link(o)


# ---------------------------------------------------------------- things
def module(name, path):
    if not os.path.exists(path):
        return None
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(m)
        return m
    except Exception as e:
        print("could not load", path, repr(e))
        return None


# What else a landmark is made of, by its name, from KINDS in the landmark's file: the words of flat_mat, or None for the ground.
STONES = {}


def loose_rock(name="loose", code=None):
    """What boulders and the rock of a landmark are made of. Their tops are lighter by what wrecks.luau has."""
    if name not in bpy.data.materials:
        k, code = Nodes(name), code or usual(MAP)[name]
        up = k.n("ShaderNodeSeparateXYZ", {0: k.n("ShaderNodeNewGeometry").outputs["True Normal"]}).outputs[2]
        col = k.mix(k.ramp(up, 0.62, 0.86), lin(code), lin(mixed(code, "#ffffff", 0.15)))
        k.finish(
            k.mix(1.0, col, picture(k, "Rock", 160), "MULTIPLY"),
            0.2 if MAP == "glacier" else 0.9,
            bump=raised(k, "Rock", 160),
            strength=1,
        )
    return bpy.data.materials[name]


def stone_material(kind):
    """What a landmark's own rock is made of: the same as the ground and the cliffs."""
    if kind == "rock":
        return loose_rock("landmark", STONES["rock"]["code"]) if "rock" in STONES else loose_rock("rock")
    if STONES.get(kind, 0) is None:  # lava or acid
        code = ground_kinds()[arena_export.SECOND][1]
        return bpy.data.materials.get("second") or flat_mat(
            code, 0.2, glow=0.0 if MAP == "glacier" else 0.6, name="second"
        )
    if kind in STONES:
        return bpy.data.materials.get(kind) or flat_mat(name=kind, **STONES[kind])
    return None


def grounded(paint, material, color):
    """What lies on the ground in the ground's own color, as groundColor in wrecks.luau has it. The material and the color are those
    that Roblox gets."""
    own, hole = shown(color, material), "#262019"
    code = {
        "stain": own,
        **{paint: mixed(own, usual(MAP)["ground"], share) for paint, share in W.BORDER.items()},
        "print": mixed(own, hole, 0.3),
        "worn": mixed(own, hole, 0.15),
        "deep": mixed(own, hole, 0.5),
        "clod": mixed(own, "#ffffff", 0.04),
        "oil": mixed(own, hole, 0.55),
        "soak": mixed(own, hole, 0.7),
    }[paint]
    name = f"{paint}{code}"
    if name not in bpy.data.materials:
        k = Nodes(name)
        k.finish(k.mix(1.0, lin(code), laid(k, material), "MULTIPLY"), 0.95, bump=relief(k, material), strength=1)
    return bpy.data.materials[name]


def own_material(wreck):
    """What some paints of a wreck are made of instead of the wrecks' sheet."""

    def own(paint):
        if paint in ("stain", *W.BORDER, "print", "worn", "deep", "clod", "oil", "soak") and wreck.ground:
            return grounded(paint, wreck.ground["material"], wreck.ground["color"])
        if paint in W.LIGHTS or paint == "lamp" or paint.startswith("#"):
            code = paint if paint.startswith("#") else W.LIGHTS.get(paint, "#ffa03c")
            return bpy.data.materials.get(paint) or flat_mat(code, glow=3.0, name=paint)
        if paint in ("stone", "stone_top", "stone_low"):
            if paint not in bpy.data.materials:
                k, bright = Nodes(paint), {"stone_top": 1.05, "stone_low": 0.84}.get(paint, 1)
                code = shaded(usual(MAP)["stone"], bright)
                k.finish(
                    k.mix(1.0, lin(code), picture(k, "Stone", 60), "MULTIPLY"),
                    0.95,
                    bump=raised(k, "Stone", 60),
                    strength=1,
                )
            return bpy.data.materials[paint]
        if paint == "sand":
            if paint not in bpy.data.materials:
                k = Nodes(paint)
                k.finish(
                    k.mix(1.0, lin(usual(MAP)["dust"]), picture(k, "Sand", 120), "MULTIPLY"),
                    0.95,
                    bump=raised(k, "Sand", 120),
                    strength=1,
                )
            return bpy.data.materials[paint]
        return stone_material(paint)

    return own


def beam(at, look):
    """The light over a place, as beam() in wrecks.luau makes it: a dark edge around a bright middle, gone toward the sky. Some have
    gaps: 420 studs of light, and 260 without."""
    code = look["color"]
    for wide, dark, clear in ((96, 0.45, 0.6), (46, 0, 0.25)):
        name = f"beam{code}{wide}"
        material = bpy.data.materials.get(name)
        if not material:
            k = Nodes(name)
            high = k.n("ShaderNodeSeparateXYZ", {0: k.n("ShaderNodeTexCoord").outputs["Generated"]}).outputs[2]
            side = k.math("ABSOLUTE", k.n("ShaderNodeLayerWeight", {"Blend": 0.5}).outputs["Facing"])
            seen = k.mul(1 - clear, k.inv(k.ramp(high, 0.5, 1.0)), k.inv(side))
            light = k.n(
                "ShaderNodeEmission", {0: lin(mixed(code, "#000000", dark)), 1: (1.0 if dark else 1.4) * SHINE}
            ).outputs[0]
            both = k.n(
                "ShaderNodeMixShader", {0: seen, 1: k.n("ShaderNodeBsdfTransparent").outputs[0], 2: light}
            ).outputs[0]
            k.n("ShaderNodeOutputMaterial", {"Surface": both})
            material = k.m
        turns, r = np.linspace(0, 2 * math.pi, 13)[:-1], wide / 2 / W.GROW
        ring, sides = [], []
        for low in range(0, 4000 - 420, 680) if look.get("dashed") else (0,):
            first = len(ring)
            for up in (low, low + 420 if look.get("dashed") else 4000):
                ring += [(at[0] + r * math.cos(a), at[1] + r * math.sin(a), at[2] + up / W.GROW) for a in turns]
            sides += [[first + n for n in (i, (i + 1) % 12, 12 + (i + 1) % 12, 12 + i)] for i in range(12)]
        add_mesh("beam", ring, sides, material, smooth=True).visible_shadow = False


def kept(name, make, source):
    """The meshes that make() builds, by name. They take minutes, so they stay in a file until their script changes."""
    file = folders.OUT / f"{name}.blend"
    if not file.exists() or file.stat().st_mtime < os.path.getmtime(source):
        things = make()
        found = {thing.name: thing.data for thing in things}
        for key, mesh in found.items():
            mesh.name = f"{name}:{key}"
        bpy.data.libraries.write(str(file), set(found.values()))
        for thing in things:
            bpy.data.objects.remove(thing)
        return found
    with bpy.data.libraries.load(str(file)) as (there, here):
        names, here.meshes = list(there.meshes), list(there.meshes)
    return {key.split(":")[1]: mesh for key, mesh in zip(names, here.meshes)}


def rocks(wreck):
    """The rocks to hide behind and the footprints, which every map shares: made of the map's own rock and earth."""
    if wreck.rocks and "rock:Butte" not in PIECES:
        for name, mesh in kept("rocks", W.rocks, W.rocks.__code__.co_filename).items():
            high = np.array([v.co.z for v in mesh.vertices])
            deep = 1 - 0.45 * smooth01(1 - high / 22) if name != "Track" else np.where(high < 0.4, 0.55, 1)
            earthen(mesh, deep, smooth01((high / high.max() - 0.93) / 0.07) * 0.5 if name != "Track" else 0)
            mesh.materials.append(loose_rock("rock"))
            PIECES["rock:" + name] = mesh  # apart from the map's own pieces: both have a Stack
    for name, at, size in wreck.rocks:
        thing = bpy.data.objects.new(name, PIECES["rock:" + name])
        thing.matrix_world = at @ Matrix.Diagonal((*size, 1))
        scene.collection.objects.link(thing)


def take(build):
    """Runs build() and returns what it put into the scene, taken out of it again: a piece to copy."""
    before = set(bpy.data.objects)
    result = build()
    if isinstance(result, W.Wreck):
        W.gather(result)
        wreckmat.place(result, Matrix(), lambda t, s: hazed(t, s), own_material(result))
        rocks(result)
        if result.beam:
            beam(*result.beam)
    bpy.context.view_layer.update()
    obs = [o for o in bpy.data.objects if o not in before]
    out = [(o.data, o.matrix_world.copy()) for o in obs if o.type == "MESH"]
    for o in obs:
        bpy.data.objects.remove(o)
    return out


def put(piece, M):
    for data, m in piece:
        o = bpy.data.objects.new("c", data)
        o.matrix_world = M @ m
        scene.collection.objects.link(o)


def landmark_frame():
    if LANDMARK[MAP] is None:
        t = math.radians(17)
        x, y = 70 * math.cos(t) + 45 * math.sin(t), 70 * math.sin(t) - 45 * math.cos(t)
        turn, z = 17, None
    else:
        x, y, turn, z = LANDMARK[MAP]
    z = ground(x, y) if z is None else z
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z")


PIECES = {}
INFO = {}
# What plants.py makes.
PLANTED = plants.PLANTS | plants.SCRUB
# What tracks.py makes.
MARKS = ("Bank1", "Bank2", "Spill", "Scorch")


def things():
    flora = module("flora", folders.HERE / "flora.py")
    lm = importlib.import_module(MAP)  # in landmarks/
    listed, waiting = [], []  # everything gets put down at the end: take() goes through all objects each time
    for path in (f"{OUT}/fixed.json", f"{OUT}/open.json"):
        if os.path.exists(path):
            listed += json.load(open(path))
    if lm:
        STONES.update(getattr(lm, "KINDS", {}))
        PIECES[MAP] = take(lm.landmark)
        if not any(it["piece"] == MAP for it in listed):
            waiting.append((PIECES[MAP], landmark_frame()))
            INFO["landmark"] = landmark_frame()
    boulder = None

    def make(name):
        nonlocal boulder
        if name in W.MODULES:
            return take(lambda: W.whole(W.MODULES[name]()))
        if name in W.FIXED:
            return take(W.FIXED[name])
        if name.startswith("LiftFrame"):
            return take(lambda: W.lift_frame(int(name[-1])))
        if name.startswith(("Boulder", "CliffBlock", "Rubble", "Face", "Stack", "Fin", "Arch")):
            if boulder is None:
                boulder = loose_rock()
                before = set(bpy.data.objects)
                for b in W.rocks() + W.boulders() + W.cliff_blocks() + W.scatter():
                    PIECES[b.name] = [(b.data, b.matrix_world.copy())]
                    b.data.materials.clear()
                    b.data.materials.append(boulder)
                for o in [o for o in bpy.data.objects if o not in before]:
                    bpy.data.objects.remove(o)
            return PIECES.get(name)
        if name.startswith("Meadow"):  # the straw of a clump in the color of the map's bushes (pieces.py)
            if name not in PIECES:
                straw = make("Grass1")[0][0].copy()
                straw.materials.clear()
                straw.materials.append(flat_mat(PLANTS[MAP][1], 0.95, name=name, grain=0.12))
                PIECES[name] = [(straw, Matrix())]
            return PIECES[name]
        if name in PLANTED or name in MARKS:
            colors = dict(
                zip((plants.STRAW, *plants.SAGE, plants.WOOD), (PLANTS[MAP][0], *[PLANTS[MAP][1]] * 2, PLANTS[MAP][2]))
            )
            for group, things in plants.plants() if name in PLANTED else tracks.marks():
                PIECES[group] = []
                for thing, kind in things:
                    if name in PLANTED:
                        code = colors[kind]
                        thing.data.materials.clear()
                        thing.data.materials.append(
                            bpy.data.materials.get("grown" + code)
                            or flat_mat(code, 0.95, name="grown" + code, grain=0.12)
                        )
                    PIECES[group].append((thing.data, Matrix(), kind))
                    if thing.name in scene.collection.objects:
                        bpy.data.objects.remove(thing)
            if name in PLANTED:
                for group in PLANTED:
                    PIECES[group] = [part[:2] for part in PIECES[group]]
            return PIECES[name]
        if name.startswith("Tree:") and flora:
            _, kind, index = name.split(":")[:3]
            variant = name.split(":")[3] if name.count(":") > 2 else 0
            tints = flora.tints(kind)
            colors = tints[int(variant) % len(tints)]
            if MAP == "caldera" and kind == "burnt":
                colors = dict(colors, wood="#6e6056", leaf2="#a08a7c")
            before = set(bpy.data.objects)
            parts = flora.KINDS[kind][int(index)]()
            out = []
            for role, mesh in parts:
                data = mesh.data if isinstance(mesh, bpy.types.Object) else mesh
                key = f"tree_{kind}_{role}_{colors[role]}"
                mat = bpy.data.materials.get(key) or flat_mat(colors[role], 0.8, name=key, grain=0.16)
                data.materials.clear()
                data.materials.append(mat)
                out.append((data, mesh.matrix_world.copy() if isinstance(mesh, bpy.types.Object) else Matrix()))
            for o in [o for o in bpy.data.objects if o not in before]:
                bpy.data.objects.remove(o)
            return out
        return None

    stops = camps.stops(MAP)
    for it in listed:
        name = it["piece"]
        a = it["at"]
        if name in stops:
            M = Matrix((a[3:6], a[6:9], a[9:12])).to_4x4()
            M.translation = Vector(a[:3])
            here = copy.copy(stops[name])
            # Each thing stands on the ground under it, as settle in wrecks.luau sees to.
            under = [(M @ frame).translation for _, frame, _ in here.props]
            here.props = [
                (thing, Matrix.Translation((0, 0, ground(at.x, at.y) - at.z)) @ frame, paint)
                for (thing, frame, paint), at in zip(here.props, under)
            ]
            here.meshes = {}
            waiting.append((take(lambda: here), M))
            continue
        if name.startswith("Tree:"):  # groves share their leaves' color
            name = f"{name}:{flora.grove(a[0], a[1])}"
        if name not in PIECES:
            PIECES[name] = make(name)
            assert PIECES[name], f"nothing to draw for {name}"
        M = Matrix((a[3:6], a[6:9], a[9:12])).to_4x4()
        M.translation = Vector(a[:3])
        if "scale" in it:
            M = M @ Matrix.Diagonal((*it["scale"], 1))
        if "ground" in it:  # a footprint takes the color of what it lies on
            key = name, it["ground"]["color"]
            if key not in PIECES:
                PIECES[key] = []
                for data, at, paint in PIECES[name]:
                    data = data.copy()
                    data.materials.clear()
                    data.materials.append(grounded(paint, **it["ground"]))
                    PIECES[key].append((data, at))
            name = key
        waiting.append((PIECES[name], M))
        if name == MAP:
            INFO["landmark"] = M
    if "landmark" not in INFO and lm:
        waiting.append((PIECES[MAP], landmark_frame()))
        INFO["landmark"] = landmark_frame()
    for piece, M in waiting:
        put(piece, M)
    INFO["count"] = len(listed)


# ---------------------------------------------------------------- the wall around it all
def screen_picture():
    """A glowing picture for the screens: the map's color and a big white mech outline."""
    main = {
        "dry_dock": "#e0607a",
        "glacier": "#2fa8e8",
        "crevasse": "#1fb592",
        "fairground": "#8a4fd8",
        "watch_hill": "#4cae2c",
        "caldera": "#ff5a14",
        "slag_works": "#8fd016",
    }[MAP]
    from PIL import Image, ImageDraw

    w, h = 256, 144
    y, x = np.mgrid[0:h, 0:w]
    c = np.array([int(main[i : i + 2], 16) for i in (1, 3, 5)], float)
    d = np.hypot((x - w / 2) / w, (y - h / 2) / h)
    a = np.clip(c * (1.15 - d[..., None] * 0.9), 0, 255)
    im = Image.fromarray(a.astype(np.uint8))
    dr = ImageDraw.Draw(im)
    P = lambda pts: [(w / 2 + px, h / 2 + py) for px, py in pts]
    dr.ellipse([w / 2 - 66, h / 2 - 66, w / 2 + 66, h / 2 + 66], outline=(255, 255, 255), width=5)
    for s in (1, -1):
        dr.polygon(
            P([(s * 6, 8), (s * 22, 8), (s * 32, 34), (s * 27, 50), (s * 42, 56), (s * 16, 56), (s * 19, 38)]),
            fill=(255, 255, 255),
        )
        dr.polygon(
            P([(s * 27, -34), (s * 50, -26), (s * 52, 6), (s * 38, 10), (s * 36, -12), (s * 26, -16)]),
            fill=(255, 255, 255),
        )
    dr.polygon(P([(-24, -34), (24, -34), (15, 6), (-15, 6)]), fill=(255, 255, 255))
    dr.polygon(P([(-9, -52), (9, -52), (12, -38), (-12, -38)]), fill=(255, 255, 255))
    path = f"{OUT}/.screen.png"
    im.save(path)
    return path


def glass_material():
    m = bpy.data.materials.new("glass_screen")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    n = lambda kind: t.nodes.new(kind)
    tc, tx, e, o = (
        n("ShaderNodeTexCoord"),
        n("ShaderNodeTexImage"),
        n("ShaderNodeEmission"),
        n("ShaderNodeOutputMaterial"),
    )
    tx.image = bpy.data.images.load(screen_picture())
    tx.extension = "EXTEND"
    t.links.new(tc.outputs["UV"], tx.inputs[0])
    t.links.new(tx.outputs[0], e.inputs[0])
    e.inputs[1].default_value = 1.05 * SHINE
    t.links.new(hazed(t, e.outputs[0]), o.inputs[0])
    return m


def in_sector(data, sector):
    """A mesh of the stands in one of its sectors: the lights and the crowd there have a color of their own, as in wrecks.luau."""
    paint = data.materials[0].name.removeprefix("paint_")
    if paint == "tier":
        code = W.SECTORS[sector]
        material = bpy.data.materials.get("tier" + code) or flat_mat(code, glow=1.2, name="tier" + code)
    elif paint in ("crowd", "fans"):  # the blocks of the guests wear the color of the sector across the arena
        text = (folders.HERE.parent / "wrecks.luau").read_text()
        worn = re.findall("#[0-9A-F]{6}", re.search("local SECTIONS = {(.*?)}", text, re.S)[1])
        code = worn[(sector + (len(worn) // 2 if paint == "fans" else 0)) % len(worn)]
        material = wreckmat.paint_material(paint, lambda t, sh: hazed(t, sh), code)
    elif paint == "screen":
        material = bpy.data.materials.get("glass_screen") or glass_material()
    else:
        return data
    data = data.copy()
    data.materials.clear()
    data.materials.append(material)
    return data


def stadium():
    s = module("stadium", folders.HERE.parent / "stadium.py")
    plain, made = {}, {}

    def segment(wreck):
        before = set(bpy.data.objects)
        wreckmat.place(wreck, Matrix(), lambda t, sh: hazed(t, sh), own_material(wreck))
        bpy.context.view_layer.update()
        things = [o for o in bpy.data.objects if o not in before]
        found = [(o.data, o.matrix_world.copy()) for o in things]
        for o in things:
            bpy.data.objects.remove(o)
        return found

    for index, (kind, M) in enumerate(s.ring()):  # each segment has the colors of its sector, and its number
        sector = index // (s.SEGMENTS // s.SECTORS)
        if kind not in plain:
            plain[kind] = segment(s.KINDS[kind]())
        for key in ((kind, sector), ("number", sector)):
            if key not in made:
                things = plain[kind] if key[0] == kind else segment(s.number(sector + 1))
                made[key] = [(in_sector(data, sector), at) for data, at in things]
            put(made[key], M)
    INFO["stadium"] = s.SEGMENTS


def box(M, size, mat, bevel=0.0):
    import bmesh

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect="EDGES", profile=0.7)
    me = bpy.data.meshes.new("box")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new("box", me)
    o.matrix_world = M
    scene.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- mechs
PAINTS = {
    "dry_dock": ("#1789d6", "#f4f4ee"),
    "glacier": ("#f2601c", "#3a3f48"),
    "crevasse": ("#ffb514", "#3c3a46"),
    "fairground": ("#2a62d8", "#f1ece0"),
    "watch_hill": ("#d9362b", "#f4efe2"),
    "caldera": ("#20c4d8", "#e9edf0"),
    "slag_works": ("#c2307e", "#f0ecf0"),
}
OTHERS = [
    ("#d9362b", "#3c3a40"),
    ("#f2b21c", "#2f3c48"),
    ("#7a48c8", "#d8d6e0"),
    ("#2a9d5c", "#e8e4d4"),
    ("#e8e4da", "#d0521c"),
    ("#2a62d8", "#c9ced6"),
]


def stand_in(p1, p2):
    a, b = flat_mat(p1, 0.45, 0.35, name="m1" + p1, grain=0.1), flat_mat(p2, 0.5, 0.35, name="m2" + p2)
    dk = bpy.data.materials.get("mdark") or flat_mat("#3b3d44", 0.5, 0.6, name="mdark")
    T = Matrix.Translation
    Rx = lambda d: Matrix.Rotation(math.radians(d), 4, "X")
    for s in (-1, 1):
        box(T((s * 8, 2, 1.6)), (8, 13, 3.2), dk, 0.9)
        box(T((s * 8, -1, 7.5)) @ Rx(18), (4.6, 5, 11), a, 1.0)
        box(T((s * 7, -0.5, 16)) @ Rx(-20), (5.4, 6, 10), b, 1.2)
        box(T((s * 8, 1.5, 12)), (6, 4, 4), dk, 1.0)
        box(T((s * 14.5, 0, 31)), (9, 11, 8), a, 2.0)
        box(T((s * 15.5, 1, 23)), (5, 6, 11), dk, 1.2)
        box(T((s * 15.5, 7, 19)), (4.5, 16, 5), b, 1.0)
        box(T((s * 15.5, 17, 19)), (2.6, 7, 2.6), dk, 0.6)
    box(T((0, 0, 20.5)), (13, 9, 5), dk, 1.2)
    box(T((0, 0, 28)), (18, 13, 11), a, 2.6)
    box(T((0, 7, 27)), (11, 3, 7), b, 1.0)
    box(T((0, -8, 30)), (13, 5, 11), dk, 1.4)
    box(T((0, 1, 36.4)), (8, 9, 6), b, 1.8)
    box(T((0, 5.6, 36.6)), (6, 1, 1.8), flat_mat("#7ff4ff", 0.3, glow=4.0, name="eye" + p1))


MECHS = {}


def mech_in(paint):
    """The pieces of a mech in these two colors."""
    if paint not in MECHS:
        m = module("mech", folders.HERE / "mech.py")

        def build():
            if m:
                before = set(bpy.data.objects)
                try:
                    r = m.build(*paint)
                    if isinstance(r, W.Wreck):
                        return r
                    return None
                except Exception as e:
                    print("mech failed", repr(e))
                    for o in [o for o in bpy.data.objects if o not in before]:
                        bpy.data.objects.remove(o)
            stand_in(*paint)

        MECHS[paint] = take(build)
    return MECHS[paint]


def mech(x, y, heading, paint=None, scale=1.0):
    """heading: where it faces, in degrees from +x."""
    z = min(ground(x + dx, y + dy) for dx in (-6, 0, 6) for dy in (-6, 0, 6))
    put(
        mech_in(paint or PAINTS[MAP]),
        Matrix.Translation((x, y, max(z, ground(x, y) - 2)))
        @ Matrix.Rotation(math.radians(heading - 90), 4, "Z")
        @ Matrix.Scale(scale, 4),
    )


def pilot(x, y, heading, suit="#e8701c"):
    """A player's own figure, 5 studs tall in the game and 2 here, in the prison's orange."""
    key = "pilot" + suit
    if key not in MECHS:

        def build():
            T = Matrix.Translation
            cloth, skin, dark = (
                flat_mat(suit, 0.8, name=key),
                flat_mat("#d9a57c", 0.6, name="skin"),
                flat_mat("#2b2d33", 0.6, name="pdark"),
            )
            for s in (-1, 1):
                box(T((s * 0.2, 0, 0.4)), (0.38, 0.38, 0.8), cloth, 0.04)
                box(T((s * 0.2, 0.04, 0.06)), (0.4, 0.5, 0.14), dark, 0.04)
                box(T((s * 0.6, 0, 1.2)), (0.36, 0.36, 0.72), cloth, 0.05)
                box(T((s * 0.6, 0, 0.82)), (0.34, 0.34, 0.14), skin, 0.05)
            box(T((0, 0, 1.2)), (0.8, 0.4, 0.8), cloth, 0.05)
            box(T((0, 0.01, 1.02)), (0.82, 0.42, 0.09), dark, 0.02)
            box(T((0, 0, 1.22)), (0.81, 0.41, 0.1), flat_mat("#f2efe6", 0.7, name="stripe"), 0.01)
            box(T((0, 0, 1.82)), (0.48, 0.46, 0.44), skin, 0.1)
            box(T((0, -0.02, 2.0)), (0.54, 0.52, 0.2), dark, 0.08)

        MECHS[key] = take(build)
    put(MECHS[key], Matrix.Translation((x, y, ground_at(x, y))) @ Matrix.Rotation(math.radians(heading - 90), 4, "Z"))


def ground_at(x, y):
    """The ground between the grid's points too: a pilot is smaller than a cell."""
    u, v = (x + R) / CELL, (y + R) / CELL
    i, j = int(v), int(u)
    a, b = v - i, u - j
    return float((H[i, j] * (1 - a) + H[i + 1, j] * a) * (1 - b) + (H[i, j + 1] * (1 - a) + H[i + 1, j + 1] * a) * b)


def find_scale(deps, top=4):
    """Where a pilot, a mech and the landmark's foot fit into one picture: at eye height, close to the landmark."""
    M = INFO["landmark"]
    c = M.translation
    best = []
    for az in range(0, 360, 5):
        d = Vector((math.cos(math.radians(az)), math.sin(math.radians(az)), 0))
        for z in (18, 45):
            hit, loc, _, _, ob, _ = scene.ray_cast(deps, Vector((c.x, c.y, c.z + z)) + d * 1000, -d, distance=1000)
            if not hit or ob.name.startswith("ground"):
                continue
            for back in (170, 230, 290, 380, 480, 600, 750):
                e = loc + d * back
                x, y = e.x, e.y
                g = ground(x, y)
                fwd = az + 180
                rx, ry = math.sin(math.radians(fwd)), -math.cos(math.radians(fwd))
                line = [
                    ground(x - d.x * t + rx * u, y - d.y * t + ry * u)
                    for t in range(0, 130, 10)
                    for u in (-t * 0.4, 0, t * 0.4)
                ]
                if max(line) - min(line) > 12 or max(line[:12]) - min(line[:12]) > 2.5:
                    continue
                eye = (x, y, g + 4.2)
                near = min(
                    (
                        scene.ray_cast(
                            deps,
                            Vector(eye),
                            Vector(
                                (-d.x * math.cos(k) - rx * math.sin(k), -d.y * math.cos(k) - ry * math.sin(k), 0.06)
                            ).normalized(),
                            distance=1200,
                        )[1]
                        - Vector(eye)
                    ).length
                    for k in (-0.45, -0.25, 0, 0.25, 0.45)
                )
                if near < 125:
                    continue
                wet = LOOK[int((y - d.y * 40 + R) / CELL), int((x - d.x * 40 + R) / CELL)]
                best.append(
                    (
                        sun_side(fwd) * 2.2
                        - abs(back - 230) / 300
                        - (1.5 if wet and KIND not in ("salt", "ice") else 0)
                        + 0.3 * (z == 18),
                        round(x),
                        round(y),
                        round(fwd % 360),
                    )
                )
    best.sort(reverse=True)
    return best[:top]


def place_scale(x, y, fwd):
    f = math.radians(fwd)
    fx, fy = math.cos(f), math.sin(f)
    rx, ry = fy, -fx

    def at(d, u):
        return x + fx * d + rx * u, y + fy * d + ry * u

    pilot(*at(14.5, -5.2), fwd + 150)
    pilot(*at(16, -3.0), fwd + 215)
    pilot(*at(21, -10.5), fwd + 20)
    mech(*at(112, 34), fwd + 205)
    mech(*at(300, -90), fwd + 40, OTHERS[1])


# ---------------------------------------------------------------- cameras
def sight(a, b, deps, margin=30, own=None):
    """Whether b can be seen from a: over the ground, and past the things (but not the last `margin` studs).
    What stands inside the box `own` (its lowest and highest corner) belongs to b."""
    d = Vector(b) - Vector(a)
    n = int(d.length / 8) + 2
    for t in np.linspace(0.02, 0.93, n):
        p = Vector(a) + d * t
        if ground(p.x, p.y) > p.z - 1:
            return False
    hit, loc = scene.ray_cast(deps, Vector(a), d.normalized(), distance=max(d.length - margin, 1))[:2]
    if hit and own is not None and (own[0] <= np.array(loc)).all() and (np.array(loc) <= own[1]).all():
        return True
    if hit and (loc - Vector(a)).length < d.length - 260:
        return False
    return True


def room(x, y, z, deps, forward, half):
    """Free air around a camera: the ground near it lies below, and nothing stands right in front of it."""
    if math.hypot(x, y) > 2950:
        return 0
    for r in (12, 30, 60):
        for a in range(0, 360, 45):
            if ground(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) > z - (6 if r < 40 else -4):
                return 0
    near = []
    for da in np.linspace(-half, half, 7):
        for dz in (-0.12, 0, 0.14):
            v = Vector((math.cos(math.radians(forward + da)), math.sin(math.radians(forward + da)), dz)).normalized()
            hit, loc = scene.ray_cast(deps, Vector((x, y, z)), v, distance=1500)[:2]
            dist = (loc - Vector((x, y, z))).length if hit else 1500
            near.append(dist)
    near = np.array(near)
    if (near < 90).sum() > 1 or (near < 40).any():
        return 0
    return float(np.clip(near, 0, 900).mean() / 900) * (1 - (near < 220).mean() * 0.8)


def shapes(x, y, forward, hfov):
    """How much the land rises to the left and right of the view: a frame for the picture."""
    score = 0
    for side in (-1, 1):
        best = 0
        for a in (hfov * 0.28, hfov * 0.42):
            for d in (250, 420, 650, 900):
                t = math.radians(forward + side * a)
                best = max(best, ground(x + d * math.cos(t), y + d * math.sin(t)) - ground(x, y))
        score += min(best, 220) / 220
    return score


def sun_side(forward):
    """1 with the sun behind the camera or to its side, 0 when it stands behind the target."""
    return (1 - math.cos(math.radians(SUN_AZ.get(MAP, L["sun"][1]) - forward))) / 2


# from which side a long or flat landmark shows its shape: degrees from its own x axis, and how much that counts
SIDE = {"dry_dock": (90, 2.5), "fairground": (90, 3.0), "crevasse": (90, 1.5)}
DISTS = {"dry_dock": (1200, 1350, 1500, 1650), "crevasse": (900, 1050, 1200, 1350)}


def find_hero(deps, search, top=5):
    """Measures the landmark, and looks for spots to take its picture from if asked to."""
    M = INFO["landmark"]
    c = M.translation
    pts = []
    for data, m in PIECES[MAP]:
        n = len(data.vertices)
        co = np.zeros(n * 3, np.float32)
        data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        Mm = np.array(M @ m)
        pts.append(co @ Mm[:3, :3].T + Mm[:3, 3])
    P = np.concatenate(pts)
    lo, hi = P.min(0), P.max(0)
    tall = hi[2] - c.z
    mid = (lo + hi) / 2
    INFO["tall"] = float(tall)
    INFO["top"] = float(hi[2])
    INFO["mid"] = (float(mid[0]), float(mid[1]))
    targets = [(mid[0], mid[1], c.z + tall * f) for f in (0.55, 0.75)]
    for f in (-0.32, 0.32):
        targets += [
            (mid[0] + f * (hi[0] - lo[0]), mid[1], c.z + tall * 0.55),
            (mid[0], mid[1] + f * (hi[1] - lo[1]), c.z + tall * 0.55),
        ]
    if not search:
        x, y, up = HERO[MAP][:3]
        shown = sum(sight((x, y, ground(x, y) + up), t, deps, own=(lo, hi)) for t in targets)
        print("the picture's spot sees", shown, "of", len(targets), "points of the landmark")
        assert shown >= 3, "something hides the landmark: choose another spot with the view `find`"
        return []
    best = []
    for az in range(0, 360, 6):
        for dist in DISTS.get(MAP, (750, 900, 1050, 1200, 1350)):
            x, y = mid[0] + dist * math.cos(math.radians(az)), mid[1] + dist * math.sin(math.radians(az))
            if math.hypot(x, y) > 2900:
                continue
            for up in (36, 48):
                z = ground(x, y) + up
                fwd = az + 180
                seen = sum(sight((x, y, z), t, deps) for t in targets)
                if seen < 3:
                    continue
                r = room(x, y, z, deps, fwd, 30)
                if not r:
                    continue
                elev = math.degrees(math.atan2(c.z + tall - z, dist))
                size = 1 - min(abs(elev - 15) / 18, 1)
                score = (
                    seen / len(targets) * 2.0 + r * 1.2 + shapes(x, y, fwd, 68) * 0.9 + sun_side(fwd) * 1.4 + size * 1.2
                )
                if KIND:
                    wet = sum(
                        bool(
                            LOOK[
                                int((y + d * math.sin(math.radians(fwd)) + R) / CELL),
                                int((x + d * math.cos(math.radians(fwd)) + R) / CELL),
                            ]
                        )
                        for d in (250, 400, 550, 700)
                        if abs(x + d * math.cos(math.radians(fwd))) < R and abs(y + d * math.sin(math.radians(fwd))) < R
                    )
                    score += wet * 0.2
                if MAP in SIDE:
                    score += SIDE[MAP][1] * math.cos(math.radians(az - LANDMARK[MAP][2] - SIDE[MAP][0])) ** 2
                best.append(
                    (
                        score,
                        round(float(x)),
                        round(float(y)),
                        up,
                        round(float(mid[0])),
                        round(float(mid[1])),
                        round(float(c.z + tall * 0.5)),
                        seen,
                    )
                )
    best.sort(reverse=True)
    keep = []
    for b in best:
        if all(math.hypot(b[1] - k[1], b[2] - k[2]) > 450 for k in keep):
            keep.append(b)
        if len(keep) >= top:
            break
    return keep


# How far from the middle of a place its picture is taken: the mech in it stands where a player gets the first shot at it.
PLACE_FROM = 300


def place_view():
    """A camera spot like the game's own, behind a mech that comes to a wreck, with the landmark behind it and the sun from the side:
    x, y, height and heading. Nothing on the way hides the wreck."""
    land, solids = SimpleNamespace(at=ground), np.load(f"{OUT}/solids.npy")
    height = footing.raised(H, solids)
    at = lambda a, x, y: a[
        ((np.asarray(y) + R) / CELL + 0.5).astype(int), ((np.asarray(x) + R) / CELL + 0.5).astype(int)
    ]
    rock = np.pad(PAINT == arena_export.ROCK, ((0, 1), (0, 1)), mode="edge")
    second = np.pad(PAINT == arena_export.SECOND, ((0, 1), (0, 1)), mode="edge")
    best = None
    mx, my = (LANDMARK[MAP] or (0, 0))[:2]
    for x, y, *_ in LAND["sites"]:
        for turned in range(0, 360, 10):
            east, north = math.cos(math.radians(turned)), math.sin(math.radians(turned))
            ex, ey = x - PLACE_FROM * east, y - PLACE_FROM * north
            if math.hypot(ex, ey) > 2850:
                continue
            eye = land.at(ex, ey) + arena_places.CAMERA_UP
            share = np.linspace(0, 0.8, 60)
            way = at(height, ex + PLACE_FROM * share * east, ey + PLACE_FROM * share * north)
            if (way > eye - (eye - land.at(x, y) - 30) * share).any():
                continue
            back = np.linspace(0, 160, 20)  # where the mech stands and what it walks on
            if at(rock | second, ex + back * east, ey + back * north).any():
                continue
            near = [
                at(height, ex + r * math.cos(a), ey + r * math.sin(a)) for r in (25, 60) for a in np.arange(0, 6.2, 0.6)
            ]
            if max(near) > eye - 8:
                continue
            # Rocks right in front of the camera hide the place, also when it looks over them.
            low = lambda a, r, w: at(a, ex + r * math.cos(w), ey + r * math.sin(w))
            fan = [(r, math.radians(turned + w)) for r in range(30, 230, 20) for w in range(-36, 37, 12)]
            if sum(low(height, *spot) - low(H, *spot) > 16 for spot in fan) > 5:
                continue
            aside = abs((math.degrees(math.atan2(my - ey, mx - ex)) - turned + 180) % 360 - 180)
            far = math.hypot(mx - ex, my - ey)
            score = max(0, 1 - aside / 45) * (far > 700) + sun_side(turned) * 0.8 + shapes(ex, ey, turned, 70) * 0.3
            if best is None or score > best[0]:
                best = score, ex, ey, arena_places.CAMERA_UP, turned
    return best[1:]


def camera(at, to, fov):
    c = scene.camera
    if not c:
        c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        scene.collection.objects.link(c)
        scene.camera = c
    c.data.clip_end = 60000
    c.data.clip_start = 2
    c.data.angle = math.radians(fov)
    c.location = at
    c.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()


def air_view():
    """From over the stands across the whole arena to the other side, 40 degrees down."""
    down = math.radians(40)
    eye = Vector((0, -2750, 2100))
    camera(eye, eye + Vector((0, math.cos(down), -math.sin(down))) * 1000, 91.5)


FOV = {"watch_hill": 76}
# Camera spots that were picked by eye, among them those of the pictures from before the mechs became the giants.
SCALE = {
    "dry_dock": (104, -275, 126),
    "glacier": (-204, 49, 358),
    "crevasse": (250, -100, 137),
    "fairground": (-172, -324, 63),
    "watch_hill": (150, -250, 118),
    "caldera": (-190, -300, 62),
    "slag_works": (-87, -395, 69),
}  # (x, y, heading)


def place_mechs_hero(eye, fwd, fov):
    """Places the mechs and returns the lowest pitch the camera needs to show the sample mech whole."""
    f = math.radians(fwd)
    fx, fy = math.cos(f), math.sin(f)
    rx, ry = fy, -fx
    half = math.tan(math.radians(fov) / 2)
    half_v = math.atan(half * 9 / 16)

    def at(d, u):
        return eye[0] + fx * d + rx * u * half * d, eye[1] + fy * d + ry * u * half * d

    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()

    def free(x, y, z):
        a = Vector(eye)
        b = Vector((x, y, z))
        d = b - a
        if any(ground((a + d * t).x, (a + d * t).y) > (a + d * t).z for t in np.linspace(0.05, 0.92, 24)):
            return False
        return not scene.ray_cast(deps, a, d.normalized(), distance=d.length - 14)[0]

    best = None
    for d in range(160, 721, 20):
        for u in (-0.55, 0.55, -0.4, 0.4, -0.22, 0.22, 0.0):
            x, y = at(d, u)
            g = ground(x, y)
            ang = math.atan2(g - eye[2], d)
            pitch = ang + half_v * 0.84  # the highest pitch that still shows its feet
            if pitch < INFO["pitch"] - math.radians(7 if MAP == "crevasse" else 14) or g > eye[2] - 6:
                continue
            if not all(free(x + rx * s_, y + ry * s_, g + h) for s_, h in ((0, 16), (0, 36), (-9, 28), (9, 28))):
                continue
            score = abs(d - 220) / 160 + abs(abs(u) - 0.52) + max(0, INFO["pitch"] - pitch) * 5
            if best is None or score < best[0]:
                best = (score, x, y, u, pitch)
    side = 1
    if best:
        _, x, y, u, pitch = best
        side = 1 if u >= 0 else -1
        mech(x, y, fwd - side * 16)
    else:
        pitch = INFO["pitch"]
        print("mech: no free place")
    for k, (dist, u) in enumerate(((430, -0.25 * side), (640, 0.34 * side), (560, -0.62 * side), (860, -0.1 * side))):
        x, y = at(dist, u)
        if ground(x, y) < eye[2] + 60:
            mech(x, y, fwd + 180 + (30 if u < 0 else -30), OTHERS[k])
    return pitch


def place_mechs_play(x, y, fwd):
    """The player's mech in front of the camera, and others that fight at the place."""
    f = math.radians(fwd)
    fx, fy = math.cos(f), math.sin(f)
    mech(x + fx * arena_places.CAMERA_BACK, y + fy * arena_places.CAMERA_BACK, fwd)
    for k, (d, u, h) in enumerate(((210, -70, 30), (260, 90, 200), (400, -120, 170))):
        px, py = x + fx * d + fy * u, y + fy * d - fx * u
        if abs(ground(px, py) - ground(x, y)) < 90:
            mech(px, py, fwd + h, OTHERS[(k + 1) % len(OTHERS)])


def game_camera(x, y, z, turned):
    """The camera that a match starts with, at this spot: it looks 12 degrees down and shows 70 degrees from top to bottom."""
    fx, fy, down = math.cos(math.radians(turned)), math.sin(math.radians(turned)), math.tan(math.radians(12))
    wide_open = 2 * math.degrees(math.atan(math.tan(math.radians(35)) * 16 / 9))
    camera((x, y, z), (x + fx * 500, y + fy * 500, z - down * 500), wide_open)


def lifts_in(views):
    """The lifts that these views ask for: every fourth one for lifts, and two of them for lift3-17."""
    asked = [view[4:] for view in views if view.startswith("lift")]
    return [int(number) for some in asked for number in (range(0, 32, 4) if some == "s" else some.split("-"))]


def lift_views(lifts):
    """What players see when they come up: one picture from each of these lifts, on one sheet."""
    faces, wide, high = LAND["faces"], WIDE // 2, WIDE * 9 // 32
    sheet = Image.new("RGB", (wide * min(len(lifts), 4), high * math.ceil(len(lifts) / 4)))
    scene.render.resolution_x, scene.render.resolution_y = wide, high
    before = set(scene.collection.objects)
    # One film with a picture for each lift: Blender takes in the scene only once for it, which takes it longer than a picture.
    for index, lift in enumerate(lifts):
        (x, y), turned = LAND["pads"][lift], float(faces[lift])
        mech(x, y, turned, OTHERS[index % len(OTHERS)])
        fx, fy = math.cos(math.radians(turned)), math.sin(math.radians(turned))
        # The camera that a match starts with.
        back = arena_places.CAMERA_BACK
        game_camera(x - fx * back, y - fy * back, ground(x, y) + arena_places.CAMERA_UP, turned)
        scene.camera.keyframe_insert("location", frame=index)
        scene.camera.keyframe_insert("rotation_euler", frame=index)
    scene.frame_start, scene.frame_end, scene.render.filepath = 0, len(lifts) - 1, f"{OUT}/lift"
    bpy.ops.render.render(animation=True)
    scene.camera.animation_data_clear()
    for index in range(len(lifts)):
        with Image.open(f"{OUT}/lift{index:04d}.jpg") as picture:
            sheet.paste(picture, (index % 4 * wide, index // 4 * high))
        os.remove(f"{OUT}/lift{index:04d}.jpg")
    for o in set(scene.collection.objects) - before:
        if o is not scene.camera:
            bpy.data.objects.remove(o)
    sheet.save(f"{OUT}/lifts.jpg", quality=90)
    scene.render.resolution_x, scene.render.resolution_y = WIDE, WIDE * 9 // 16


# ---------------------------------------------------------------- render
def set_haze(far):
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        # Dust glows in every material, and Blender would take each of the 15 million triangles for a lamp, with 7 GB of memory.
        m.cycles.emission_sampling = "NONE"
        for nd_ in m.node_tree.nodes:
            if (
                nd_.bl_idname == "ShaderNodeMath"
                and nd_.operation == "DIVIDE"
                and nd_.inputs[0].is_linked
                and nd_.inputs[0].links[0].from_node.bl_idname == "ShaderNodeCameraData"
            ):
                nd_.inputs[1].default_value = -far


def main():
    if os.name == "posix":  # two at a time, or the memory runs out
        import fcntl

        lock = open(folders.OUT / f".lock{sum(map(ord, MAP)) % 2}", "w")
        fcntl.flock(lock, fcntl.LOCK_EX)
    t0 = time.time()
    # Blender updates the whole scene after each step of a mech, which takes minutes once the ground is there.
    for paint in (PAINTS[MAP], *OTHERS):
        mech_in(paint)
    eyes, back, shots = [], arena_places.CAMERA_BACK, {}
    for lift in lifts_in(VIEWS):
        (x, y), turned = LAND["pads"][lift][:2], float(LAND["faces"][lift])
        eyes.append((x - back * math.cos(math.radians(turned)), y - back * math.sin(math.radians(turned)), turned))
    if {"hero", "loading"} & set(VIEWS):
        for x, y, _, to_x, to_y, *_ in filter(None, (HERO.get(MAP), "loading" in VIEWS and LOADING.get(MAP))):
            eyes.append((x, y, math.degrees(math.atan2(to_y - y, to_x - x))))
    if "play" in VIEWS:
        shots["play"] = x, y, _, turned = place_view()
        eyes.append((x, y, turned))
    terrain(eyes)
    lift_plates()
    pool_tiles()
    sky()
    things()
    stadium()
    scene.render.engine = "CYCLES"
    c = scene.cycles
    c.samples = SAMPLES
    c.use_denoising = True
    c.max_bounces = 3
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.05
    c.sample_clamp_indirect = 6.0
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4
    scene.render.use_persistent_data = True
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = BRIGHT
    scene.render.resolution_x = WIDE
    scene.render.resolution_y = int(WIDE * 9 / 16)
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 92
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    print(
        f"{MAP}: built in {time.time() - t0:.0f} s, {INFO.get('count', 0)} things, stadium {INFO.get('stadium', 'stand-in')}"
    )
    # choose all cameras before any mech stands in the way
    for v in VIEWS:
        if v in ("hero", "loading", "find"):
            found = find_hero(deps, v == "find" or not HERO.get(MAP))
            if v == "find":
                print("hero", found)
            if HERO.get(MAP):
                x, y, up, tx, ty, tz = HERO[MAP]
            elif found:
                _, x, y, up, tx, ty, tz, _ = found[0]
            else:
                x, y, up, (tx, ty), tz = 0, -1100, 120, INFO["mid"], 150
            shots["hero"] = shots["loading"] = (x, y, up, tx, ty, tz)
        if v in ("scale", "find"):
            found = find_scale(deps)
            if v == "find":
                print("scale", found)
            shots["scale"] = SCALE.get(MAP) or (found[0][1:] if found else None)
    for v in VIEWS:
        if v == "find" or (v == "scale" and not shots["scale"]):
            continue
        if v.startswith("lift"):  # lifts: every fourth one, lift3-17: these two
            set_haze(46000.0)
            lift_views(lifts_in([v]))
            continue
        mechs_before = set(scene.collection.objects)
        set_haze(110000.0 if v == "air" else 46000.0)
        if v == "air":
            air_view()
            for k, (x, y) in enumerate(((-1400, -900), (900, -1500), (1500, 500), (-700, 900), (300, -600))):
                mech(x, y, 60 * k, OTHERS[k])
        elif v in ("hero", "loading"):
            x, y, up, tx, ty, tz, *tuned = LOADING.get(MAP, shots[v]) if v == "loading" else shots[v]
            z = ground(x, y) + up
            fwd = math.degrees(math.atan2(ty - y, tx - x))
            dist = math.hypot(tx - x, ty - y)
            fov = tuned[0] if tuned else FOV.get(MAP, 66)
            # keep the whole landmark in the picture: tip the camera up so its top stays inside
            half_v = math.atan(math.tan(math.radians(fov) / 2) * 9 / 16)
            top = math.atan2(INFO["top"] - z, dist * 0.9)
            pitch = max(math.atan2(tz - z, dist) * 0.5, top - half_v * 0.86)
            pitch = math.radians(tuned[1]) if tuned else min(max(pitch, math.radians(-4)), math.radians(9))
            INFO["pitch"] = pitch
            pitch = min(pitch, place_mechs_hero((x, y, z), fwd, fov))
            camera(
                (x, y, z),
                (
                    x + math.cos(math.radians(fwd)) * 1000,
                    y + math.sin(math.radians(fwd)) * 1000,
                    z + math.tan(pitch) * 1000,
                ),
                fov,
            )
            print(v, "camera", x, y, up, tx, ty, tz, *tuned)
        elif v == "play":
            x, y, up, fwd = shots["play"]
            z = ground(x, y) + up
            game_camera(x, y, z, fwd)
            place_mechs_play(x, y, fwd)
            print("play camera", shots["play"])
        elif v == "scale":
            x, y, fwd = shots["scale"]
            z = ground_at(x, y) + 3.4
            f = math.radians(fwd)
            tx, ty = x + math.cos(f) * 100, y + math.sin(f) * 100
            camera((x, y, z), (tx, ty, max(z, ground_at(tx, ty)) + 13), 68)
            place_scale(x, y, fwd)
            scene.camera.data.clip_start = 0.5
            print("scale camera", shots["scale"])
        t = time.time()
        scene.render.filepath = f"{OUT}/{v}.jpg"
        bpy.ops.render.render(write_still=True)
        mean = np.asarray(Image.open(scene.render.filepath).convert("RGB"), float).mean()
        print(f"{MAP} {v}: {time.time() - t:.0f} s, brightness {mean:.0f}")
        for o in set(scene.collection.objects) - mechs_before:
            if o is not scene.camera:
                bpy.data.objects.remove(o)
    print(f"total {time.time() - T0:.0f} s")


if __name__ == "__main__":
    main()
