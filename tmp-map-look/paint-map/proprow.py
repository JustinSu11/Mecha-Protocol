"""proprow.py <folder> <picture> <earth code> <floor> <model,...>: painted things side by side, near and far"""
import sys, math, numpy as np, bpy
D, OUT, EARTH, FLOOR, NAMES = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5].split(',')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
def mat(name, image=None, code=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
    if image: x = m.node_tree.nodes.new("ShaderNodeTexImage"); x.image = bpy.data.images.load(image); m.node_tree.links.new(x.outputs[0], b.inputs[0])
    else: b.inputs[0].default_value = (*[lin(int(code[i:i+2], 16) / 255) for i in (1, 3, 5)], 1)
    return m
x = 0; high = 0
for n in NAMES:
    z = np.load(f"{D}/{n}.npz"); v = z["v"]; t = z["t"]; me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], t.tolist()); u = z["uv"]
    me.uv_layers.new().data.foreach_set("uv", (u if u.ndim == 2 else u.reshape(-1, 2)).astype("f4").ravel()); me.materials.append(mat(n, f"{D}/{n}.png")); o = bpy.data.objects.new(n, me); w = np.ptp(v[:, 0]); o.location = (x - v[:, 0].min(), 0, -FLOOR); x += w * 1.12; high = max(high, v[:, 2].max()); sc.collection.objects.link(o)
g = bpy.data.meshes.new("g"); q = 9000; g.from_pydata([(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)], [], [(0, 1, 2, 3)]); g.materials.append(mat("g", code=EARTH)); sc.collection.objects.link(bpy.data.objects.new("g", g))
l = bpy.data.lights.new("s", "SUN"); l.energy = 3.2; q = bpy.data.objects.new("s", l); q.rotation_euler = (math.radians(48), 0, math.radians(-38)); sc.collection.objects.link(q)
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .7, .85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55; sc.world = w
c = bpy.data.cameras.new("c"); c.angle = math.radians(40); o = bpy.data.objects.new("c", c); d = x / 2 / math.tan(math.radians(20)) * 1.05; o.location = (x / 2, -d, high * .75); o.rotation_euler = (math.radians(84), 0, 0); sc.collection.objects.link(o); sc.camera = o; c.clip_end = 20000
sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.cycles.max_bounces = 1; sc.render.resolution_x, sc.render.resolution_y = 1300, 900; sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "JPEG"; sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
