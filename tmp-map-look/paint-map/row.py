"""row.py <folder> <picture> <earth code> <model,model,...>: painted rocks side by side in the sun"""
import sys, math, numpy as np, bpy
D, OUT, EARTH, NAMES = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
def mat(name, image=None, code=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
    if image: x = m.node_tree.nodes.new("ShaderNodeTexImage"); x.image = bpy.data.images.load(image); m.node_tree.links.new(x.outputs[0], b.inputs[0])
    else: b.inputs[0].default_value = (*[lin(int(code[i:i+2], 16) / 255) for i in (1, 3, 5)], 1)
    return m
x = 0; W = []
SC = {'Boulder': .6, 'CliffBl': .4}
for n in NAMES:
    z = np.load(f"{D}/{n}.npz"); s = SC.get(n[:7], 1.0); v = z["v"] * s; t = z["t"]; me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], t.tolist()); me.uv_layers.new().data.foreach_set("uv", z["uv"].reshape(-1)); me.polygons.foreach_set("use_smooth", [True] * len(t)); me.normals_split_custom_set(z["n"].reshape(-1, 3).tolist()); me.materials.append(mat(n, f"{D}/{n}.png"))
    o = bpy.data.objects.new(n, me); w = np.ptp(v[:, 0]); o.location = (x - v[:, 0].min(), 0, -(58 if n.startswith("Face") else 8 * s if not n.startswith("Cliff") else -30)); x += w + 40; sc.collection.objects.link(o)
g = bpy.data.meshes.new("g"); q = 9000; g.from_pydata([(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)], [], [(0, 1, 2, 3)]); g.materials.append(mat("g", code=EARTH)); sc.collection.objects.link(bpy.data.objects.new("g", g))
c = bpy.data.cameras.new("c"); c.angle = math.radians(40); o = bpy.data.objects.new("c", c); d = x / 2 / math.tan(math.radians(20)) * 1.02; o.location = (x / 2, -d, 170); o.rotation_euler = (math.radians(88), 0, 0); c.clip_end = 1e5; sc.collection.objects.link(o); sc.camera = o
l = bpy.data.lights.new("s", "SUN"); l.energy = 3.2; q = bpy.data.objects.new("s", l); q.rotation_euler = (math.radians(48), 0, math.radians(-38)); sc.collection.objects.link(q); w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.45, .62, .85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .6; sc.world = w
sc.render.engine = "CYCLES"; sc.cycles.samples = 12; sc.cycles.max_bounces = 1; sc.render.resolution_x, sc.render.resolution_y = 1600, 520; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "JPEG"; sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
