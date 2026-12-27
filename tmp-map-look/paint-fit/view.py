"""view.py <out.jpg> <plain|paint> <camera x y z look x y z fov> [size]"""
import os, sys, math, numpy as np
for p in ("models/map/arenas", "models/map", "models/kit"): sys.path.insert(0, "/tmp/wt14/" + p)
os.environ["ARENAS_OUT"] = "/tmp/arenas14"; out, look = sys.argv[1:3]; view = [float(v) for v in sys.argv[3:10]]; W = int(sys.argv[10]) if len(sys.argv) > 10 else 1280; sys.argv = ["x"]
import bpy; from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; import mech
def height(x, y): return 10 * math.sin(x / 210 + 1) * math.cos(y / 260) + 5 * math.sin(x / 90 + y / 130) + min(max((y - 60) / 200, 0), 1) ** 2 * 46
drift = np.load("drift.npy"); bare = height
def height(x, y): return bare(x, y) + float(drift[min(max(int(y + 900), 0), 1499), min(max(int(x + 1000), 0), 1999)])
def skin(name, path):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .95; b.inputs["Specular IOR Level"].default_value = .15
    if look == "plain": b.inputs["Base Color"].default_value = (.42, .40, .38, 1); return m
    i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(path); t.links.new(i.outputs[0], b.inputs["Base Color"]); return m
def earth():
    m = bpy.data.materials.new("earth"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = .1
    if look == "plain": b.inputs["Base Color"].default_value = (.34, .33, .31, 1); return m
    w = t.nodes.new("ShaderNodeTexImage"); w.image = bpy.data.images.load(os.path.abspath("where.png")); w.image.colorspace_settings.name = "Non-Color"; split = t.nodes.new("ShaderNodeSeparateColor"); t.links.new(w.outputs[0], split.inputs[0])
    at = t.nodes.new("ShaderNodeNewGeometry"); scale = t.nodes.new("ShaderNodeVectorMath"); scale.operation = "SCALE"; scale.inputs[3].default_value = 1 / 160; t.links.new(at.outputs["Position"], scale.inputs[0]); last = None
    for i in (3, 0, 1, 2):
        p = t.nodes.new("ShaderNodeTexImage"); p.image = bpy.data.images.load(os.path.abspath(f"tile{i}.png")); t.links.new(scale.outputs[0], p.inputs[0])
        if last is None: last = p.outputs[0]; continue
        x = t.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; share = split.outputs[i]
        t.links.new(share, x.inputs[0]); t.links.new(last, x.inputs[6]); t.links.new(p.outputs[0], x.inputs[7]); last = x.outputs[2]
    t.links.new(last, b.inputs["Base Color"]); return m
stage = np.load("stand2.npy", allow_pickle=True).item(); meshes = {}
for kind, x, y, turn, size, sunk in stage["things"]:
    if kind not in meshes:
        z = np.load(kind + ".npz"); me = bpy.data.meshes.new(kind); me.from_pydata(z["v"].tolist(), [], z["t"].tolist()); me.uv_layers.new(name="u").data.foreach_set("uv", z["uv"].reshape(-1)); me.polygons.foreach_set("use_smooth", [True] * len(z["t"]))
        me.normals_split_custom_set(z["n"].reshape(-1, 3).tolist()); me.materials.append(skin(kind, os.path.abspath(kind + ".png"))); meshes[kind] = me
    o = bpy.data.objects.new(kind, meshes[kind]); o.matrix_world = Matrix.Translation((x, y, (height if kind.startswith('stone') else bare)(x, y) - sunk)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(size, 4); s.collection.objects.link(o)
xs, ys = np.arange(-1000, 1001, 5.0), np.arange(-900, 601, 5.0); X, Y = np.meshgrid(xs, ys); Z = np.vectorize(height)(X, Y); w = len(xs); i = (np.arange(len(ys) - 1)[:, None] * w + np.arange(w - 1)).ravel()
me = bpy.data.meshes.new("g"); f = np.c_[i, i + 1, i + w + 1, i + w]; me.from_pydata(np.dstack([X, Y, Z]).reshape(-1, 3).tolist(), [], f.tolist()); uv = np.c_[(X.ravel() + 1000) / 2000, (Y.ravel() + 900) / 1500][f].reshape(-1, 2); me.uv_layers.new(name="u").data.foreach_set("uv", uv.reshape(-1).astype("f4")); me.polygons.foreach_set("use_smooth", [True] * len(f)); me.materials.append(earth()); s.collection.objects.link(bpy.data.objects.new("g", me))
mx, my, mt = stage["mech"]; m = mech.build("#2a62d8", "#f1ece0"); m.matrix_world = Matrix.Translation((mx, my, height(mx, my) - 1)) @ Matrix.Rotation(mt, 4, "Z") @ Matrix.Scale(2.5, 4)
c = bpy.data.cameras.new("c"); c.lens_unit = "FOV"; c.angle = math.radians(view[6]); c.clip_end = 1e5; o = bpy.data.objects.new("c", c); o.location = view[:3]; o.rotation_euler = (Vector(view[3:6]) - o.location).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(o); s.camera = o
l = bpy.data.lights.new("s", "SUN"); l.energy = 3.2; l.angle = .02; l.color = (1, .95, .86); q = bpy.data.objects.new("s", l); q.rotation_euler = (math.radians(48), 0, math.radians(-38)); s.collection.objects.link(q)
s.world = bpy.data.worlds.new("w"); s.world.use_nodes = True; b = s.world.node_tree.nodes["Background"]; b.inputs[0].default_value = (.36, .60, .92, 1); b.inputs[1].default_value = .8
s.render.engine = "CYCLES"; s.cycles.samples = 14; s.cycles.use_denoising = False; s.cycles.max_bounces = 2; s.render.resolution_x, s.render.resolution_y = W, W * 9 // 16; s.view_settings.view_transform = "Standard"; s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 92; s.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
