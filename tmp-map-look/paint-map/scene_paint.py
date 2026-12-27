"""scene.py with the painted look: scene_paint.py <map> <views> <samples> <width> <painted folder> <tiles> <looks.json>. Writes <painted folder>/<map>-<view>.jpg"""
import sys, os, json, re, shutil
A = "/tmp/wt14/models/map/arenas"; sys.path.insert(0, A); PAINTED, TILES, LOOK = map(os.path.abspath, sys.argv[5:8]); LOOK = json.load(open(LOOK)); sys.argv = sys.argv[:5]
s = open(A + "/scene.py").read()
def r(a, b): 
    global s; assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
r("    for piece, M in waiting:\n        put(piece, M)\n", """    for name in list(PIECES):
        own = LANDMARK_NAME if name == MAP else name
        if isinstance(name, str) and os.path.exists(f"{PAINTED}/{own}.npz"):
            PIECES[name][:] = [(painted_mesh(own), Matrix())]
        if name == "scrap_heap" and os.path.exists(f"{PAINTED}/CarHillLow.npz"):  # two of the stacks, as giants.py places them
            PIECES[name][:] = [(painted_mesh(old), Matrix.Translation((x / W.GROW, -z / W.GROW, 0)) @ Matrix.Rotation(math.radians(turned), 4, "Z")) for old, x, z, turned in (("CarHillHigh", -66, 12, 8), ("CarHillLow", 96, -34, -24))]
    for piece, M in waiting:
        put(piece, M)
""")
r("def things():\n", '''def painted_mesh(n):
    z = np.load(f"{PAINTED}/{n}.npz"); t = z["t"]; me = bpy.data.meshes.new(n); me.from_pydata((z["v"] / W.GROW).tolist(), [], t.tolist()); me.uv_layers.new(name="p").data.foreach_set("uv", z["uv"].reshape(-1)); me.polygons.foreach_set("use_smooth", [True] * len(t)); me.normals_split_custom_set(z["n"].reshape(-1, 3).tolist())
    k = Nodes("painted" + n); image = bpy.data.images.load(f"{PAINTED}/{n}.png"); k.finish(k.n("ShaderNodeTexImage", {0: k.n("ShaderNodeUVMap", uv_map="p").outputs[0]}, image=image).outputs[0], 0.95); me.materials.append(bpy.data.materials["painted" + n]); return me


def things():
''')
r('''    return [(material, shown("#" + "".join(f"{v:02x}" for v in code), material)) for material, code in kinds]''', '''    return [(m, shown(LOOKED[m]["color"] if m in LOOKED else "#" + "".join(f"{v:02x}" for v in code), m)) for m, code in kinds]''')
r('''    image = bpy.data.images.load(f"{folders.OUT}/pictures/Ground{name}.png", check_existing=True)''', '''    tile = {"Sand": "calm", "Gravel": "rough", "Road": "rough", "Crust": "rough", "Rock": "cliff"}.get(name[:-5]) if name.endswith("Color") else None
    studs = {"calm": 160, "rough": 160, "cliff": 240}.get(tile, studs)
    image = bpy.data.images.load(f"{TILES}/{tile}.png" if tile else f"{folders.OUT}/pictures/Ground{name}.png", check_existing=True)''')
r('''    return k.mul(tiled(k, name + "Height", studs), studs / W.GROW / ground_textures.DEEP)''', '''    return k.mul(tiled(k, name + "Height", studs), 0.0)''')
r("""            PIECES["rock:" + name] = mesh  # apart""", """            if os.path.exists(f"{PAINTED}/{name}.npz"):
                mesh = painted_mesh(name)
            PIECES["rock:" + name] = mesh  # apart""")
r('scene.render.filepath = f"{OUT}/{v}.jpg"', 'scene.render.filepath = f"{PAINTED}/{MAP}-{v}.jpg"')

LANDMARK_NAME = {"dry_dock": "NeedlesEye"}.get(sys.argv[1]); LOOKED = LOOK["ground"]; LOOKED["Snow"]["color"] = "#947673"  # this renderer shows snow without the shade of a picture
head = f"PAINTED, TILES, LOOKED, LANDMARK_NAME = {PAINTED!r}, {TILES!r}, {LOOKED!r}, {LANDMARK_NAME!r}\n"
import subprocess
own = os.path.join(PAINTED, "_scene.py"); s = s.replace('import folders\n', 'import sys\nsys.path.insert(0, ' + repr(A) + ')\nimport folders\n' + head, 1); open(own, "w").write(s); sys.exit(subprocess.call([sys.executable, "-W", "ignore", own, *sys.argv[1:]]))
