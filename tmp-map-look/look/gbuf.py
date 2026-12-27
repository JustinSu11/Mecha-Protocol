"""gbuf.py <map> <view,view> <samples> <wide>: runs scene.py, but writes what each pixel IS (place, normal, own color, sun, skylight, kind of material) instead of a picture."""

import sys, os, subprocess

WORK = os.environ.get("LOOK_WORK", "/home/user/work")
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../models/map/arenas")
OUTG = os.environ.setdefault("GBUF", WORK + "/look/g720")
os.makedirs(OUTG, exist_ok=True)
s = open(A + "/scene.py").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70])
    s = s.replace(a, b)


r("import folders\n", f"import sys\nsys.path.insert(0,{A!r})\nimport folders\n")
# no bump on ground and loose rock: the new pictures bring their own
r(
    "    return k.finish(col, rough, bump=height, strength=1, dist=1.0, glow=emit, glow_color=ecol, spec=spec)",
    "    return k.finish(col, rough, glow=emit, glow_color=ecol, spec=0.0)",
)
r("def set_haze(far):\n", "def set_haze(far):\n    far = 1e12\n")
r('    col, az, el = L["sun"]\n    az = SUN_AZ.get(MAP, az)\n', '    col, az, el = L["sun"]\n    az, el = 38.6, 50.3\n')
r(
    "    scene.collection.objects.link(o)\n\n\n# ---------------------------------------------------------------- things",
    '    scene.collection.objects.link(o)\n    o.lightgroup = "sun"; w.lightgroup = "sky"; SUNDIR.append((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))\n\n\n# ---------------------------------------------------------------- things',
)
r("SUN_AZ = {", "SUNDIR = []\nSUN_AZ = {")
r(
    "def lift_views(lifts):\n",
    """def passes(name):
    import json as J
    vl = bpy.context.view_layer
    for k in ("position", "normal", "z", "material_index", "diffuse_color", "emit", "glossy_color"): setattr(vl, "use_pass_" + k, True)
    have = [g.name for g in vl.lightgroups]
    for g in ("sun", "sky"):
        if g not in have: vl.lightgroups.add(name=g)
    names = {}
    for i, m in enumerate(bpy.data.materials): m.pass_index = i + 1; names[i + 1] = m.name
    J.dump(dict(names=names, sun=SUNDIR[-1], cam=list(scene.camera.location), angle=scene.camera.data.angle, to=[list(q) for q in scene.camera.matrix_world.to_3x3()]), open(f"{GB}/{MAP}-{name}.json", "w"))
    scene.cycles.use_denoising = False
    scene.render.image_settings.media_type = "MULTI_LAYER_IMAGE"; scene.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"; scene.render.image_settings.color_depth = "32"; scene.render.image_settings.exr_codec = "ZIP"
    scene.render.filepath = f"{GB}/{MAP}-{name}.exr"; bpy.ops.render.render(write_still=True); print("PASSES", name, round(time.time() - T0), flush=True)


def lift_views(lifts):
    for index, lift in enumerate(lifts):
        (x, y), turned = LAND["pads"][lift], float(LAND["faces"][lift]); before = set(scene.collection.objects)
        mech(x, y, turned, OTHERS[index % len(OTHERS)]); fx, fy = math.cos(math.radians(turned)), math.sin(math.radians(turned)); back = arena_places.CAMERA_BACK
        game_camera(x - fx * back, y - fy * back, ground(x, y) + arena_places.CAMERA_UP, turned); bpy.context.view_layer.update(); passes(f"lift{lift}")
        for o in set(scene.collection.objects) - before:
            if o is not scene.camera: bpy.data.objects.remove(o)
    return


def lift_views_old(lifts):
""",
)
r(
    '        bpy.ops.render.render(write_still=True)\n        mean = np.asarray(Image.open(scene.render.filepath).convert("RGB"), float).mean()\n',
    "        passes(v)\n        mean = 0\n",
)
r("T0 = time.time()\n", f"T0 = time.time()\nGB = {OUTG!r}\n")
r(
    "    # choose all cameras before any mech stands in the way\n",
    '    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f"{GB}/{MAP}.blend"); np.savez_compressed(f"{GB}/{MAP}-kinds.npz", paint=PAINT, high=HIGH)\n    # choose all cameras before any mech stands in the way\n',
)
own = f"{OUTG}/_scene_{sys.argv[1]}.py"
open(own, "w").write(s)
sys.exit(subprocess.call([sys.executable, "-W", "ignore", own, *sys.argv[1:]]))
