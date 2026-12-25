"""Dresses and renders the seven arenas: python3 -W ignore scene.py <map> <view,view,...> [samples] [width]  -> <map>/<view>.jpg
Views: air, hero, lifts, loading, play, scale. `find` lists camera candidates for hero and play without rendering."""

import folders
import sys, os, re, math, json, fcntl, time, importlib, importlib.util, warnings

warnings.simplefilter("ignore")
import numpy as np, bpy
from scipy import ndimage as nd
from mathutils import Vector, Matrix

sys.dont_write_bytecode = True
T0 = time.time()
MAP, VIEWS = sys.argv[1], sys.argv[2].split(",")
SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 24
WIDE = int(sys.argv[4]) if len(sys.argv) > 4 else 960
OUT = folders.run(MAP)[:-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
import wrecks as W, wreckmat, plants, tracks
import arena_export
from nature import earthen
from looks import CRUST, LOOKS, LANDMARK, HERO, LOADING, PLANTS, mixed, shaded, shown, usual

L = LOOKS[MAP]
R = 3200
HAZE = L["haze"]
# fill height of the second ground: flat below it (liquids), or covers ground up to it (salt, ice)
LEVEL = {"dry_dock": 15, "glacier": 9, "fairground": -8, "caldera": -70, "slag_works": -11}.get(MAP)
KIND = L["second"][0] if L["second"] else None


def lin(code):
    c = [int(code[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1,)


def shade(code, k):
    return "#" + "".join(f"{min(255, int(int(code[i : i + 2], 16) * k)):02x}" for i in (1, 3, 5))


# ---------------------------------------------------------------- height map
F = np.load(f"{OUT}/ground.npz")
LAND = np.load(f"{OUT}/land.npz")
H0 = LAND["h"].astype(np.float32)
N = H0.shape[0]
CELL = 2 * R / (N - 1)
AX = np.linspace(-R, R, N).astype(np.float32)
X, Y = np.meshgrid(AX, AX)
RAD = np.hypot(X, Y)
LOOK = F["look"] > 0
H = H0.copy()
if KIND in ("water", "lava", "acid"):
    pool = nd.binary_dilation(LOOK, iterations=6)
    if KIND == "lava":
        pool &= RAD < 700
    H = np.where(pool & (H0 < LEVEL), LEVEL, H0).astype(np.float32)


def painted():
    """How much of each kind of ground from arena_export.py is around each point, with soft edges."""
    middles = arena_export.middles
    second = middles(LAND["second"].astype(float)) >= 0.5 if "second" in LAND else None
    lifts = np.c_[LAND["pads"], LAND["faces"]]
    kind = arena_export.paint(middles(LAND["h"]), middles(LAND["slope"]), LAND["roads"], second, lifts=lifts)
    kind = np.pad(kind, ((0, 1), (0, 1)), mode="edge")
    soft = lambda *of: nd.gaussian_filter(np.isin(kind, of).astype(np.float32), 0.8)
    e = arena_export
    return dict(band=soft(e.PATCH), way=soft(e.ROAD, e.RUT), worn=soft(e.RUT), dried=soft(e.CRUST), gravel=soft(e.GRAVEL))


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
    steep = slope_of(H, 1.4)
    # contact shade: how far a point lies under the ground around it, at two sizes; lip: how far it stands over it
    b1, b2 = nd.gaussian_filter(H, 7), nd.gaussian_filter(H, 26)
    ao = 1 - np.clip(np.clip(b1 - H, 0, None) / 45 * 0.6 + np.clip(b2 - H, 0, None) / 170 * 0.5, 0, 0.65)
    edge = smooth01((H - nd.gaussian_filter(H, 3.5) - 1.5) / 12)
    out = dict(steep=steep, road=np.clip(F["road"], -150, 400), ao=ao, edge=edge, high=np.clip((H - 60) / 90, 0, 1))
    soft = nd.gaussian_filter(LOOK.astype(np.float32), 9)
    if KIND in ("salt", "ice"):
        sec = smooth01(soft * 1.6 - 0.3) * smooth01((LEVEL + 7 - H) / 10) * smooth01((34 - steep) / 12)
    elif KIND == "water":
        sec = smooth01((LEVEL + 2 - H0) / 4) * (nd.binary_dilation(LOOK, iterations=8))
    elif KIND == "acid":
        sec = smooth01((LEVEL + 3.5 - H0) / 4) * (nd.binary_dilation(LOOK, iterations=5))
    elif KIND == "lava":
        flat = smooth01((30 - steep) / 10)
        sec = np.maximum(
            smooth01((LEVEL + 9 - H0) / 8) * (RAD < 700),
            nd.gaussian_filter((LOOK & (RAD > 1000)).astype(np.float32), 4) * flat,
        )
    else:
        sec = np.zeros_like(H)
    out["sec"] = sec.astype(np.float32)
    out["depth"] = np.clip((LEVEL - H0) / 34, 0, 1) if KIND in ("water", "acid", "lava") else np.zeros_like(H)
    # how close a shore is: foam on water and acid
    if KIND in ("water", "acid"):
        d = nd.distance_transform_edt(sec > 0.5).astype(np.float32) * CELL
        out["shore"] = np.clip(1 - d / 40, 0, 1)
    else:
        out["shore"] = np.zeros_like(H)
    glow = np.zeros_like(H)
    if KIND == "lava":
        glow = (
            np.clip(nd.gaussian_filter((sec > 0.5).astype(np.float32), 30) * 2.2, 0, 1)
            * (1 - sec)
            * smooth01((140 - H) / 160)
        )
    out["glow"] = glow.astype(np.float32)
    # ground that runs over a cliff's lip
    near = nd.maximum_filter(H, 9)
    out["lip"] = smooth01((H - near + 34) / 22).astype(np.float32)
    return out | painted()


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
    e.inputs[1].default_value = 0.9
    t.links.new(mul.outputs[0], mx.inputs[0])
    t.links.new(shader, mx.inputs[1])
    t.links.new(e.outputs[0], mx.inputs[2])
    return mx.outputs[0]


def flat_mat(code, rough=0.7, metal=0.0, glow=0.0, name=None, grain=0.0):
    k = Nodes(name or "m" + code)
    col = lin(code)
    if grain:
        p = k.n("ShaderNodeNewGeometry").outputs["Position"]
        col = k.mix(k.ramp(k.noise(0.02, p), 0.35, 0.65), lin(shade(code, 1 - grain)), lin(shade(code, 1 + grain)))
    return k.finish(col, rough, metal, glow=glow if glow else None, glow_color=lin(code) if glow else None)


# ---------------------------------------------------------------- ground
def ground_material():
    k = Nodes("ground")
    p = k.n("ShaderNodeNewGeometry").outputs["Position"]
    s = k.n("ShaderNodeSeparateXYZ", {0: p})
    px, py, pz = s.outputs[0], s.outputs[1], s.outputs[2]
    steep, ao, edge = k.attr("steep"), k.attr("ao"), k.attr("edge")
    big, mid, small, grain = k.noise(0.0022, p, 4), k.noise(0.009, p, 5), k.noise(0.05, p, 5), k.noise(0.3, p, 3)
    a, b = L["ground"]
    col = k.mix(k.ramp(big, 0.44, 0.56), lin(a), lin(b))
    col = k.mix(k.mul(k.ramp(mid, 0.55, 0.66), 0.25), col, lin(L["patch"]))
    col = k.mix(k.mul(k.ramp(k.noise(0.028, p, 6), 0.6, 0.68), 0.35), col, lin(L["light"]))
    col = k.mix(k.mul(k.ramp(small, 0.3, 0.75), 0.22), col, lin(L["light"]))
    col = k.mix(k.mul(k.ramp(grain, 0.56, 0.72), 0.35), col, lin(L["patch"]))
    # What Roblox paints on it: dried crusts, gravel under the cliffs, and a band of loose earth along the roads.
    jag = k.mul(k.math("SUBTRACT", small, 0.5), 0.5)
    ragged = lambda name: k.ramp(k.add(k.attr(name), jag), 0.35, 0.65)
    rubble = k.mix(k.ramp(grain, 0.4, 0.62), lin(shade(L["rock"][0], 1.0)), lin(L["rock"][1]))
    col = k.mix(k.mul(ragged("dried"), 0.9), col, lin(mixed(L["ground"][0], *CRUST[MAP])))
    col = k.mix(k.mul(ragged("gravel"), 0.55), col, rubble)
    ra, rb, _ = L["road"]
    grit = k.mix(k.ramp(grain, 0.35, 0.7), lin(ra), lin(rb))
    col = k.mix(k.mul(ragged("band"), 0.45), col, grit)
    onroad = ragged("way")
    grit = k.mix(k.mul(ragged("worn"), 0.8), grit, lin(shaded(ra, 1.18)))
    col = k.mix(k.mul(onroad, 0.94), col, grit)
    ground_h = k.add(k.mul(small, 2.6), k.mul(grain, 0.6))
    ground_r = 0.9
    # rock: layers with darker seams, streaked from top to bottom, broken into tilted blocks
    dark, pale, seam, high = L["rock"]
    lay = k.noise(0.62, k.xyz(k.mul(px, 0.0022), k.mul(py, 0.0022), k.add(k.mul(pz, 0.05), k.mul(mid, 0.9))), 2, 0.4)
    stk = k.noise(1.0, k.xyz(k.mul(px, 0.045), k.mul(py, 0.045), k.mul(pz, 0.005)), 4, 0.55)

    def blocks(scale, tall):
        v = k.xyz(k.add(px, k.mul(small, 14.0)), k.add(py, k.mul(small, 14.0)), k.mul(pz, tall))
        o = k.n("ShaderNodeTexVoronoi", {"Vector": v, "Scale": scale})
        d = k.n("ShaderNodeVectorMath", {0: v, 1: o.outputs["Position"]}, operation="SUBTRACT").outputs[0]
        c0 = k.n("ShaderNodeVectorMath", {0: o.outputs["Color"], 1: (0.5, 0.5, 0.5)}, operation="SUBTRACT").outputs[0]
        return k.n("ShaderNodeVectorMath", {0: d, 1: c0}, operation="DOT_PRODUCT").outputs["Value"], k.n(
            "ShaderNodeSeparateColor", {0: o.outputs["Color"]}
        ).outputs[0]

    b1, t1 = blocks(0.016, 0.55)
    b2, t2 = blocks(0.048, 0.6)
    rock = k.mix(k.ramp(lay, 0.40, 0.60), lin(dark), lin(pale))
    rock = k.mix(k.mul(k.ramp(stk, 0.52, 0.70), 0.6), rock, lin(seam))
    rock = k.mix(
        k.mul(k.ramp(k.noise(0.55, k.xyz(k.mul(px, 0.002), k.mul(py, 0.002), k.mul(pz, 0.11)), 1), 0.57, 0.64), 0.85),
        rock,
        lin(high),
    )
    rock = k.mix(k.mul(k.ramp(lay, 0.33, 0.37), k.inv(k.ramp(lay, 0.37, 0.41)), 0.8), rock, lin(seam))
    rock = k.mix(k.mul(t1, 0.3), rock, lin(dark))
    rock = k.mix(k.mul(t2, 0.25), rock, lin(high))
    face = k.add(k.mul(b1, 1.1), k.mul(b2, 0.9), k.mul(lay, 4.0), k.mul(stk, 4.0))
    rough_rock = 0.9
    if MAP == "glacier":
        rough_rock = 0.16
        rock = k.mix(k.mul(k.ramp(stk, 0.62, 0.75), 0.5), rock, lin("#e8f7ff"))
    f = k.ramp(k.add(steep, k.mul(k.math("SUBTRACT", small, 0.5), 20.0)), 30.0, 40.0)
    if MAP in ("watch_hill", "fairground", "glacier", "crevasse"):
        # grass, or snow, hangs over the lip of the cliffs
        drip = k.noise(1.0, k.xyz(k.mul(px, 0.06), k.mul(py, 0.06), k.mul(pz, 0.008)), 3)
        over = k.ramp(k.add(k.attr("lip"), k.mul(k.math("SUBTRACT", drip, 0.5), 3.2)), 0.55, 0.72)
        f = k.mul(f, k.inv(k.mul(over, k.inv(k.ramp(steep, 74.0, 86.0)) if MAP != "watch_hill" else 1.0)))
    col = k.mix(f, col, rock)
    height = k.val(f, ground_h, face)
    rough = k.val(f, ground_r, rough_rock)
    # light rims on top of cliffs, shade at their feet
    col = k.mix(
        k.mul(edge, 0.45), col, lin(high if MAP in ("caldera", "crevasse", "dry_dock", "slag_works") else L["light"])
    )
    col = k.mix(k.mul(k.inv(ao), 0.9), col, lin(shade(seam, 0.55)))
    emit, ecol = None, None
    cracks = None
    if MAP == "caldera":  # old flows that still glow in their cracks, off the roads
        cw = k.n(
            "ShaderNodeVectorMath", {0: p, 1: k.xyz(k.mul(mid, 60.0), k.mul(small, 16.0), 0.0)}, operation="ADD"
        ).outputs[0]
        cracks = k.mul(
            k.inv(k.ramp(k.cells(1 / 75.0, cw), 0.008, 0.05)),
            k.ramp(k.noise(0.0028, p, 3), 0.50, 0.58),
            k.inv(onroad),
            k.inv(f),
        )
        col = k.mix(cracks, col, lin("#ff6a10"))
    sec = k.attr("sec")
    if KIND:
        kind, ca, cb, cg = L["second"]
        jag = k.mul(k.math("SUBTRACT", k.noise(0.02, p, 5, 0.65), 0.5), 1.1)
        m = k.ramp(k.add(sec, jag if kind in ("salt", "ice") else k.mul(jag, 0.3)), 0.40, 0.60)
        m = k.mul(m, k.ramp(sec, 0.02, 0.15))
        flat2 = k.add(p, (0, 0, 0)) if False else p
        warp = k.n(
            "ShaderNodeVectorMath", {0: p, 1: k.xyz(k.mul(mid, 46.0), k.mul(small, 14.0), 0.0)}, operation="ADD"
        ).outputs[0]
        if kind == "salt":
            e1 = k.cells(1 / 58.0, warp)
            e2 = k.cells(1 / 19.0, warp)
            c1 = k.inv(k.ramp(e1, 0.015, 0.055))
            c2 = k.mul(k.inv(k.ramp(e2, 0.02, 0.07)), k.ramp(mid, 0.48, 0.62))
            sc = k.mix(k.ramp(big, 0.4, 0.62), lin(ca), lin(cb))
            sc = k.mix(k.mul(k.ramp(mid, 0.55, 0.72), 0.55), sc, lin("#e9b9b0"))
            sc = k.mix(k.mul(k.inv(k.ramp(e1, 0.05, 0.22)), 0.5), sc, lin("#f8f4ee"))
            crack = k.math("MAXIMUM", c1, k.mul(c2, 0.7))
            sc = k.mix(crack, sc, lin("#d78580"))
            sh = k.add(k.mul(k.inv(k.ramp(e1, 0.0, 0.2)), 3.0), k.mul(crack, -1.2), k.mul(grain, 0.5))
            sr = 0.75
        elif kind == "ice":
            e1 = k.cells(1 / 150.0, warp)
            e2 = k.cells(1 / 55.0, warp)
            sc = k.mix(k.ramp(big, 0.4, 0.6), lin("#3fc3cf"), lin("#1e8fb5"))
            sc = k.mix(k.mul(k.ramp(mid, 0.5, 0.7), 0.6), sc, lin("#7fdce0"))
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
        elif kind == "acid":
            shore = k.attr("shore")
            sc = k.mix(k.ramp(mid, 0.4, 0.62), lin("#bdf22a"), lin("#72b50c"))
            sc = k.mix(k.mul(k.ramp(small, 0.58, 0.72), 0.7), sc, lin("#e4ff7a"))
            bubble = k.inv(k.ramp(k.cells(1 / 24.0, warp), 0.0, 0.09))
            sc = k.mix(k.mul(bubble, k.ramp(big, 0.45, 0.6), 0.7), sc, lin("#e6ff9a"))
            foam = k.ramp(k.add(shore, k.mul(k.math("SUBTRACT", k.noise(0.06, p), 0.5), 1.8)), 0.62, 0.9)
            sc = k.mix(foam, sc, lin("#ecffb8"))
            sh = k.add(k.mul(k.noise(0.04, p, 3), 1.6), k.mul(foam, 1.0))
            sr = 0.1
            emit = k.mul(m, 0.28)
            ecol = lin("#86d812")
        elif kind == "lava":
            e1 = k.cells(1 / 62.0, warp)
            e2 = k.cells(1 / 23.0, warp)
            crack = k.math(
                "MAXIMUM", k.inv(k.ramp(e1, 0.02, 0.13)), k.mul(k.inv(k.ramp(e2, 0.02, 0.11)), k.ramp(mid, 0.42, 0.6))
            )
            openp = k.ramp(k.noise(0.0085, p, 4), 0.52, 0.60)
            hot = k.math("MAXIMUM", crack, openp)
            sc = k.mix(hot, lin("#241712"), lin("#ff5a0a"))
            sh = k.add(k.mul(k.inv(hot), 3.0), k.mul(grain, 0.8))
            sr = 0.75
            flow = k.noise(0.03, warp, 4)
            ecol = k.mix(k.ramp(flow, 0.4, 0.66), lin("#ff3c00"), lin("#ffb414"))
            emit = k.mul(m, hot, 2.2)
            sc = k.mix(hot, sc, lin("#7a1c02"))
        col = k.mix(m, col, sc)
        height = k.val(m, height, sh)
        rough = k.val(m, rough, sr)
    if KIND == "lava":
        glow = k.mul(k.attr("glow"), k.inv(m), 0.35)
        ecol = k.mix(k.ramp(m, 0.0, 0.5), lin("#d8420a"), ecol)
        emit = k.add(emit, glow, k.mul(cracks, k.inv(m), 1.8))
    spec = 0.3
    if MAP == "glacier":
        spec = 0.5
    return k.finish(col, rough, bump=height, strength=0.9, dist=1.0, glow=emit, glow_color=ecol, spec=spec)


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
    if smooth:
        me.shade_smooth()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def terrain():
    i = np.arange(N * N).reshape(N, N)
    q = np.c_[i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()]
    rad = RAD.ravel()
    q = q[rad[q[:, 0]] < 3125]
    used = np.zeros(N * N, bool)
    used[q.ravel()] = True
    new = np.cumsum(used) - 1
    v = np.c_[X.ravel()[used], Y.ravel()[used], H.ravel()[used]]
    o = add_mesh("ground", v, new[q], ground_material(), smooth=True)
    for name, a in attributes().items():
        at = o.data.attributes.new(name, "FLOAT", "POINT")
        at.data.foreach_set("value", np.ascontiguousarray(a.ravel()[used], np.float32))


def ring_band(r0, r1, z0, z1, mat, n=192):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    v = np.r_[
        np.c_[r0 * np.cos(a), r0 * np.sin(a), np.full(n, z0)], np.c_[r1 * np.cos(a), r1 * np.sin(a), np.full(n, z1)]
    ]
    q = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]
    return add_mesh("band", v, q, mat)


def outside():
    """Land beyond the wall, so no corner of a picture is empty."""
    mat = flat_mat(shade(L["ground"][1], 0.62), 0.95, grain=0.12, name="outland")
    ring_band(3100, 24000, -6, -6, mat)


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
    st.inputs[4].default_value = 1.08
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
# "stone" is what the quarries cut out of the map's rock.
STONES = {"stone": dict(code=usual(MAP)["stone"], rough=0.95, grain=0.1)}


def stone_material(kind):
    """What a landmark's own rock is made of: the same as the ground and the cliffs."""
    if kind == "rock" or STONES.get(kind, 0) is None:
        return bpy.data.materials.get("ground") or ground_material()
    if kind in STONES:
        return bpy.data.materials.get(kind) or flat_mat(name=kind, **STONES[kind])
    return None


def grounded(paint, material, color):
    """What lies on the ground in the ground's own color, as groundColor in wrecks.luau has it. The material and the color are those
    that Roblox gets."""
    own, hole = shown(color, material), "#262019"
    code = {
        "stain": own,
        "fade": mixed(own, usual(MAP)["ground"], 0.5),
        "print": mixed(own, hole, 0.3),
        "worn": mixed(own, hole, 0.15),
        "deep": mixed(own, hole, 0.5),
        "clod": mixed(own, "#ffffff", 0.04),
    }[paint]
    name = f"{paint}{code}"
    return bpy.data.materials.get(name) or flat_mat(code, 0.95, name=name, grain=0.07)


def own_material(wreck):
    """What some paints of a wreck are made of instead of the wrecks' sheet."""

    def own(paint):
        if paint in ("stain", "fade", "print", "worn", "deep", "clod") and wreck.ground:
            return grounded(paint, wreck.ground["material"], wreck.ground["color"])
        if paint in W.LIGHTS or paint == "lamp" or paint.startswith("#"):
            code = paint if paint.startswith("#") else W.LIGHTS.get(paint, "#ffa03c")
            return bpy.data.materials.get(paint) or flat_mat(code, glow=3.0, name=paint)
        if paint in ("stone_top", "stone_low"):
            code = shaded(usual(MAP)["stone"], 1.05 if paint == "stone_top" else 0.84)
            return bpy.data.materials.get(paint) or flat_mat(code, 0.95, name=paint, grain=0.1)
        if paint == "sand":
            return bpy.data.materials.get("sand") or flat_mat(usual(MAP)["ground"], 0.95, name="sand", grain=0.07)
        return stone_material(paint)

    return own


def beam(at, code):
    """The light over a place, as beam() in wrecks.luau makes it: a dark edge around a bright middle, gone toward the sky."""
    for wide, dark, clear in ((96, 0.45, 0.6), (46, 0, 0.25)):
        name = f"beam{code}{wide}"
        material = bpy.data.materials.get(name)
        if not material:
            k = Nodes(name)
            high = k.n("ShaderNodeSeparateXYZ", {0: k.n("ShaderNodeTexCoord").outputs["Generated"]}).outputs[2]
            side = k.math("ABSOLUTE", k.n("ShaderNodeLayerWeight", {"Blend": 0.5}).outputs["Facing"])
            seen = k.mul(1 - clear, k.inv(k.ramp(high, 0.5, 1.0)), k.inv(side))
            light = k.n("ShaderNodeEmission", {0: lin(mixed(code, "#000000", dark)), 1: 1.0 if dark else 1.4}).outputs[0]
            both = k.n("ShaderNodeMixShader", {0: seen, 1: k.n("ShaderNodeBsdfTransparent").outputs[0], 2: light}).outputs[0]
            k.n("ShaderNodeOutputMaterial", {"Surface": both})
            material = k.m
        turns, r, high = np.linspace(0, 2 * math.pi, 13)[:-1], wide / 2 / W.GROW, 4000 / W.GROW
        ring = [(at[0] + r * math.cos(a), at[1] + r * math.sin(a), at[2] + up) for up in (0, high) for a in turns]
        add_mesh("beam", ring, [(i, (i + 1) % 12, 12 + (i + 1) % 12, 12 + i) for i in range(12)], material, smooth=True)


def rocks(wreck):
    """The rocks to hide behind and the footprints, which every map shares: made of the map's own rock and earth."""
    if wreck.rocks and "Butte" not in PIECES:
        for thing in W.rocks():
            high = np.array([v.co.z for v in thing.data.vertices])
            deep = 1 - 0.45 * smooth01(1 - high / 22) if thing.name != "Track" else np.where(high < 0.4, 0.55, 1)
            earthen(thing.data, deep, smooth01((high / high.max() - 0.93) / 0.07) * 0.5 if thing.name != "Track" else 0)
            thing.data.materials.append(stone_material("rock"))
            PIECES[thing.name] = thing.data
            bpy.data.objects.remove(thing)
    for name, at, size in wreck.rocks:
        thing = bpy.data.objects.new(name, PIECES[name])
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
# What tracks.py makes.
MARKS = ("Footprints", "Treads", "TreadsEnd", "Bank1", "Bank2", "Spill", "Scorch")


def things():
    flora = module("flora", folders.HERE / "flora.py")
    lm = module("landmark_" + MAP, folders.HERE / f"landmarks/{MAP}.py")
    listed = []
    for path in (f"{OUT}/fixed.json", f"{OUT}/open.json"):
        if os.path.exists(path):
            listed += json.load(open(path))
    if lm:
        STONES.update(getattr(lm, "KINDS", {}))
        PIECES[MAP] = take(lm.landmark)
        if not any(it["piece"] == MAP for it in listed):
            put(PIECES[MAP], landmark_frame())
            INFO["landmark"] = landmark_frame()
    boulder = None

    def make(name):
        nonlocal boulder
        if name in W.MODULES:
            return take(W.MODULES[name])
        if name in W.FIXED:
            return take(W.FIXED[name])
        if name == "LiftFrame":
            return take(W.lift_frame)
        if name.startswith(("Boulder", "Rubble")):
            if boulder is None:
                k = Nodes("rockthing")
                g = k.n("ShaderNodeNewGeometry")
                p = g.outputs["Position"]
                col = k.mix(
                    k.ramp(k.noise(0.035, p, 6), 0.38, 0.62),
                    lin(shade(L["boulder"], 0.72)),
                    lin(shade(L["boulder"], 1.14)),
                )
                up = k.n("ShaderNodeSeparateXYZ", {0: g.outputs["True Normal"]}).outputs[2]
                cap = {
                    "glacier": "#eef6fc",
                    "crevasse": "#a9dccb",
                    "watch_hill": "#86bc4c",
                    "fairground": "#a88cd8",
                }.get(MAP)
                if cap:
                    col = k.mix(k.ramp(up, 0.62, 0.86), col, lin(cap))
                boulder = k.finish(
                    col, 0.2 if MAP == "glacier" else 0.9, bump=k.noise(0.09, p, 5), strength=0.9, dist=3.0
                )
                before = set(bpy.data.objects)
                for b in W.boulders() + W.scatter():
                    PIECES[b.name] = [(b.data, b.matrix_world.copy())]
                    b.data.materials.clear()
                    b.data.materials.append(boulder)
                for o in [o for o in bpy.data.objects if o not in before]:
                    bpy.data.objects.remove(o)
            return PIECES.get(name)
        if name in plants.PLANTS or name in MARKS:
            colors = dict(zip((plants.STRAW, *plants.SAGE, plants.WOOD), (PLANTS[MAP][0], *[PLANTS[MAP][1]] * 2, PLANTS[MAP][2])))
            for group, things in plants.plants() if name in plants.PLANTS else tracks.marks():
                PIECES[group] = []
                for thing, kind in things:
                    if name in plants.PLANTS:
                        code = colors[kind]
                        thing.data.materials.clear()
                        thing.data.materials.append(bpy.data.materials.get("grown" + code) or flat_mat(code, 0.95, name="grown" + code, grain=0.12))
                    PIECES[group].append((thing.data, Matrix(), kind))
                    if thing.name in scene.collection.objects:
                        bpy.data.objects.remove(thing)
            if name in plants.PLANTS:
                for group in plants.PLANTS:
                    PIECES[group] = [part[:2] for part in PIECES[group]]
            return PIECES[name]
        if name.startswith("Tree:") and flora:
            _, kind, index = name.split(":")[:3]
            variant = name.split(":")[3] if name.count(":") > 2 else 0
            tints = flora.tints(kind)
            colors = tints[int(variant) % len(tints)]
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

    missing = set()
    for it in listed:
        name = it["piece"]
        a = it["at"]
        if name.startswith("Tree:"):  # groves share their leaves' color
            name = f"{name}:{flora.grove(a[0], a[1])}"
        if name not in PIECES:
            try:
                PIECES[name] = make(name)
            except Exception as e:
                print("piece failed", name, repr(e))
                PIECES[name] = None
        if not PIECES.get(name):
            missing.add(name)
            continue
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
        put(PIECES[name], M)
        if name == MAP:
            INFO["landmark"] = M
    if "landmark" not in INFO and lm:
        put(PIECES[MAP], landmark_frame())
        INFO["landmark"] = landmark_frame()
    if missing:
        print("missing pieces", sorted(missing))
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
    e.inputs[1].default_value = 1.05
    t.links.new(hazed(t, e.outputs[0]), o.inputs[0])
    return m


def sector_material(own, sector):
    """The paints of a sector of the stands: its lights and its crowd have a color of their own, as in wrecks.luau."""
    text = (folders.HERE.parent / "wrecks.luau").read_text()
    worn = re.findall("#[0-9A-F]{6}", re.search("local SECTIONS = {(.*?)}", text, re.S)[1])

    def paint(name):
        if name in ("crowd", "fans"):  # the blocks of the guests wear the color of the sector across the arena
            return wreckmat.paint_material(name, lambda t, sh: hazed(t, sh), worn[(sector + (4 if name == "fans" else 0)) % 8])
        if name == "tier":
            code = W.SECTORS[sector]
            return bpy.data.materials.get("tier" + code) or flat_mat(code, glow=3.0, name="tier" + code)
        return own(name)

    return paint


def stadium():
    s = module("stadium", folders.HERE.parent / "stadium.py")
    if s:
        try:
            kinds = {}
            places = []
            for i, (kind, M) in enumerate(s.ring()):  # each segment has the colors of its sector, and its number
                sector = i // (s.SEGMENTS // s.SECTORS)
                places += [((kind, sector), M), (("number", sector), M)]
            for key, M in places:
                kind, sector = key
                if key not in kinds:
                    w = s.number(sector + 1) if kind == "number" else s.KINDS[kind]()
                    before = set(bpy.data.objects)
                    wreckmat.place(w, Matrix(), lambda t, sh: hazed(t, sh), sector_material(own_material(w), sector))
                    bpy.context.view_layer.update()
                    obs = [o for o in bpy.data.objects if o not in before]
                    glass = None
                    for o in obs:
                        if kind == "screen" and any(m and m.name == "paint_screen" for m in o.data.materials):
                            if glass is None:
                                glass = bpy.data.materials.get("glass_screen") or glass_material()
                            o.data.materials.clear()
                            o.data.materials.append(glass)
                    kinds[key] = [(o.data, o.matrix_world.copy()) for o in obs]
                    for o in obs:
                        bpy.data.objects.remove(o)
                put(kinds[key], M)
            INFO["stadium"] = len(places)
            return
        except Exception:
            import traceback

            traceback.print_exc()
    # until then: a plain ring wall in pale steel with posts, a rim in the map's color and screens
    steel, dark = (
        flat_mat("#b9c2cc", 0.55, 0.3, name="steel", grain=0.08),
        flat_mat("#77828e", 0.6, 0.4, name="steeld", grain=0.08),
    )
    trim = flat_mat(shade(L["ground"][0], 0.95) if MAP != "caldera" else "#e8661c", 0.5, name="trim")
    ring_band(3104, 3112, -20, 400, steel)
    ring_band(3112, 3200, 400, 400, dark)
    ring_band(3100, 3104, 330, 372, trim)
    ring_band(3098, 3104, -20, 60, dark)
    for j in range(48):
        a = 2 * math.pi * j / 48
        M = Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((3100, 0, 215))
        box(M, (34, 46, 440), dark)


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


def mech(x, y, heading, paint=None, scale=1.0):
    """heading: where it faces, in degrees from +x."""
    paint = paint or PAINTS[MAP]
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
    z = min(ground(x + dx, y + dy) for dx in (-6, 0, 6) for dy in (-6, 0, 6))
    put(
        MECHS[paint],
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
def sight(a, b, deps, margin=30):
    """Whether b can be seen from a: over the ground, and past the things (but not the last `margin` studs)."""
    d = Vector(b) - Vector(a)
    n = int(d.length / 8) + 2
    for t in np.linspace(0.02, 0.93, n):
        p = Vector(a) + d * t
        if ground(p.x, p.y) > p.z - 1:
            return False
    hit, loc = scene.ray_cast(deps, Vector(a), d.normalized(), distance=max(d.length - margin, 1))[:2]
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


def find_hero(deps, top=5):
    M = INFO["landmark"]
    c = M.translation
    zs = [(M2 @ Vector(v)) for o in [None] for v, M2 in []]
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
    targets = [(mid[0], mid[1], c.z + tall * f) for f in (0.55, 0.75)]
    for f in (-0.32, 0.32):
        targets += [
            (mid[0] + f * (hi[0] - lo[0]), mid[1], c.z + tall * 0.55),
            (mid[0], mid[1] + f * (hi[1] - lo[1]), c.z + tall * 0.55),
        ]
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
    INFO["tall"] = float(tall)
    INFO["top"] = float(hi[2])
    INFO["mid"] = (float(mid[0]), float(mid[1]))
    return keep


# a typical fighting place of each map: where, and which way it is looked at (degrees from +x)
PLAY = {
    "dry_dock": (-1150, -150, 40),  # out on the salt, between the sand bars
    "glacier": (1010, 1500, -95),  # down a meltwater canyon
    "crevasse": (1470, 900, -100),  # a canyon that opens into a room
    "fairground": (-1500, 800, -35),  # the river bend
    "watch_hill": (-1400, 300, -40),  # the moat under the hill
    "caldera": (None, None, None),  # a breach in the crater's rim
    "slag_works": (-545, -1700, 90),  # a canal between two blocks
}


def play_at():
    if MAP == "caldera":
        a = math.radians(214)
        return (1650 * math.cos(a), 1650 * math.sin(a), 34)
    if MAP == "slag_works":
        t = math.radians(17)
        u, v = -545, -1750
        return (u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t), 107)
    return PLAY[MAP]


def find_play(deps, top=3):
    x0, y0, f0 = play_at()
    best = []
    for dx in range(-240, 241, 60):
        for dy in range(-240, 241, 60):
            for da in (-24, -12, 0, 12, 24):
                for up in (36, 52):
                    x, y, fwd = x0 + dx, y0 + dy, f0 + da
                    z = ground(x, y) + up
                    ahead = all(
                        sight(
                            (x, y, z),
                            (
                                x + d * math.cos(math.radians(fwd)),
                                y + d * math.sin(math.radians(fwd)),
                                ground(x + d * math.cos(math.radians(fwd)), y + d * math.sin(math.radians(fwd))) + 30,
                            ),
                            deps,
                            0,
                        )
                        for d in (200, 330, 480)
                    )
                    if not ahead:
                        continue
                    r = room(x, y, z, deps, fwd, 30)
                    if not r:
                        continue
                    score = (
                        r * 2
                        + shapes(x, y, fwd, 70) * 1.3
                        + sun_side(fwd) * 1.1
                        - math.hypot(dx, dy) / 900
                        - abs(da) / 80
                    )
                    best.append((score, round(x), round(y), up, round(fwd)))
    best.sort(reverse=True)
    return best[:top]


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
    eye = Vector((0, -4550, 2650))
    a = np.linspace(0, 2 * math.pi, 181)
    far = [(3104 * math.cos(t), 3104 * math.sin(t), 420 if math.sin(t) > 0.2 else 40) for t in a]
    near = [(3104 * math.cos(t) * 0.96, max(3104 * math.sin(t), -2850), 0) for t in a]
    pts = np.array(far + near)
    best = None
    for pitch in np.linspace(20, 45, 101):
        t = math.radians(pitch)
        fw = np.array((0, math.cos(t), -math.sin(t)))
        up = np.array((0, math.sin(t), math.cos(t)))
        d = pts - np.array(eye)
        z = d @ fw
        u = d[:, 0] / z
        v = d @ up / z
        half = max((v.max() - v.min()) / 2 * 16 / 9 * 1.03, np.abs(u[np.abs(pts[:, 1]) < 700]).max() * 1.01)
        off = abs((v.max() + v.min()) / 2)
        if best is None or off < best[0]:
            best = (off, pitch, half)
    _, pitch, half = best
    t = math.radians(pitch)
    camera(eye, eye + Vector((0, math.cos(t), -math.sin(t))) * 1000, 2 * math.degrees(math.atan(half)))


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
PLAYC = {"watch_hill": (-1340, 300, 52, -16)}  # (x, y, height over ground, heading)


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
    f = math.radians(fwd)
    fx, fy = math.cos(f), math.sin(f)
    rx, ry = fy, -fx

    def at(d, u):
        return x + fx * d + rx * u, y + fy * d + ry * u

    mech(*at(175, -62), fwd + 14)
    for k, (d, u, h) in enumerate(((330, 55, 180), (520, -40, 190), (700, 90, 160), (290, -140, 40))):
        px, py = at(d, u)
        if abs(ground(px, py) - ground(x, y)) < 90:
            mech(px, py, fwd + h, OTHERS[(k + 1) % len(OTHERS)])


def lift_views(count=8):
    """What players see when they come up: one picture from each of some lifts, on one sheet."""
    from PIL import Image

    faces, wide, high = LAND["faces"], WIDE // 2, WIDE * 9 // 32
    sheet = Image.new("RGB", (wide * 4, high * math.ceil(count / 4)))
    scene.render.resolution_x, scene.render.resolution_y = wide, high
    for index, lift in enumerate(range(0, len(faces), len(faces) // count)):
        (x, y), fwd = LAND["pads"][lift], float(faces[lift])
        before = set(scene.collection.objects)
        mech(x, y, fwd, OTHERS[index % len(OTHERS)])
        fx, fy = math.cos(math.radians(fwd)), math.sin(math.radians(fwd))
        z = ground(x, y) + 66
        camera((x - fx * 92, y - fy * 92, z), (x + fx * 500, y + fy * 500, z - 25), 84)
        scene.render.filepath = f"{OUT}/lift.jpg"
        bpy.ops.render.render(write_still=True)
        with Image.open(scene.render.filepath) as picture:
            sheet.paste(picture, (index % 4 * wide, index // 4 * high))
        for o in set(scene.collection.objects) - before:
            if o is not scene.camera:
                bpy.data.objects.remove(o)
    sheet.save(f"{OUT}/lifts.jpg", quality=90)


# ---------------------------------------------------------------- render
def set_haze(far):
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        for nd_ in m.node_tree.nodes:
            if (
                nd_.bl_idname == "ShaderNodeMath"
                and nd_.operation == "DIVIDE"
                and nd_.inputs[0].is_linked
                and nd_.inputs[0].links[0].from_node.bl_idname == "ShaderNodeCameraData"
            ):
                nd_.inputs[1].default_value = -far


# How much brighter or darker the pictures of a map are taken, and those of the others.
EXPOSURE = {"caldera": 0.42, "crevasse": 0.1, "glacier": -0.48, "dry_dock": -0.1, "slag_works": -0.22}
PLAIN = 0.02


def main():
    lock = open(folders.OUT / f".lock{sum(map(ord, MAP)) % 2}", "w")
    fcntl.flock(lock, fcntl.LOCK_EX)
    t0 = time.time()
    terrain()
    outside()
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
    scene.render.threads = 2
    scene.render.use_persistent_data = True
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = EXPOSURE.get(MAP, PLAIN)
    scene.render.resolution_x = WIDE
    scene.render.resolution_y = int(WIDE * 9 / 16)
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 92
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    print(
        f"{MAP}: built in {time.time() - t0:.0f} s, {INFO.get('count', 0)} things, stadium {INFO.get('stadium', 'stand-in')}"
    )
    shots = {}
    # choose all cameras before any mech stands in the way
    for v in VIEWS:
        if v in ("hero", "loading", "find"):
            found = find_hero(deps)
            if v == "find":
                print("hero", found)
            if HERO.get(MAP):
                x, y, up, tx, ty, tz = HERO[MAP]
            elif found:
                _, x, y, up, tx, ty, tz, _ = found[0]
            else:
                x, y, up, (tx, ty), tz = 0, -1100, 120, INFO["mid"], 150
            shots["hero"] = shots["loading"] = (x, y, up, tx, ty, tz)
        if v in ("play", "find"):
            found = find_play(deps)
            if v == "find":
                print("play", found)
            if PLAYC.get(MAP):
                shots["play"] = PLAYC[MAP]
            elif found:
                shots["play"] = found[0][1:]
            else:
                px, py, pf = play_at()
                shots["play"] = (px, py, 120, pf)
        if v in ("scale", "find"):
            found = find_scale(deps)
            if v == "find":
                print("scale", found)
            shots["scale"] = SCALE.get(MAP) or (found[0][1:] if found else None)
    for v in VIEWS:
        if v == "find" or (v == "scale" and not shots["scale"]):
            continue
        if v == "lifts":
            set_haze(46000.0)
            lift_views()
            continue
        mechs_before = set(scene.collection.objects)
        set_haze(110000.0 if v == "air" else 46000.0)
        if v == "air":
            air_view()
            scene.view_settings.exposure += 0.1
            for k, (x, y) in enumerate(((-1400, -900), (900, -1500), (1500, 500), (-700, 900), (300, -600))):
                mech(x, y, 60 * k, OTHERS[k], 1.6)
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
            camera((x, y, z), (x + math.cos(math.radians(fwd)) * 500, y + math.sin(math.radians(fwd)) * 500, z - 6), 68)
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
        if v != "air":
            scene.view_settings.exposure = EXPOSURE.get(MAP, PLAIN)
        scene.render.filepath = f"{OUT}/{v}.jpg"
        bpy.ops.render.render(write_still=True)
        from PIL import Image

        mean = np.asarray(Image.open(scene.render.filepath).convert("RGB"), float).mean()
        print(f"{MAP} {v}: {time.time() - t:.0f} s, brightness {mean:.0f}")
        for o in set(scene.collection.objects) - mechs_before:
            if o is not scene.camera:
                bpy.data.objects.remove(o)
    print(f"total {time.time() - T0:.0f} s")


if __name__ == "__main__":
    main()
