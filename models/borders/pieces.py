"""Pieces for the level borders: metal plates, blades, horns, pipes, bolts and gems, seen from the front.
One unit is half the width of the opening. x is right, y is up, z comes toward the camera."""
import math
import bpy
import bmesh
from mathutils import Vector

ALL = []


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ALL.clear()
    MATS.clear()


# ---------------------------------------------------------------- shapes
def _mesh(verts, faces, mat, angle=38, mirror=False):
    if mirror:
        n = len(verts)
        verts = verts + [(-x, y, z) for x, y, z in verts]
        faces = faces + [tuple(n + i for i in reversed(f)) for f in faces]
    me = bpy.data.meshes.new("piece")
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # An open shell can turn inside out: what faces the camera decides.
    if sum(f.normal.z * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(angle))
    ob = bpy.data.objects.new("piece", me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    ALL.append(ob)
    return ob


def area(pts):
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))


def ccw(pts):
    return pts if area(pts) > 0 else pts[::-1]


def offset(pts, d):
    """Grows a counterclockwise outline by d, or shrinks it when d is negative."""
    out = []
    n = len(pts)
    for i in range(n):
        a, b, c = Vector(pts[i - 1][:2]), Vector(pts[i][:2]), Vector(pts[(i + 1) % n][:2])
        e1, e2 = (b - a).normalized(), (c - b).normalized()
        n1, n2 = Vector((e1.y, -e1.x)), Vector((e2.y, -e2.x))
        k = max(1 + n1.dot(n2), 0.35)
        p = b + (n1 + n2) * (d / k)
        out.append((p.x, p.y))
    return out


def plate(pts, z, h, mat, ch=0.05, chz=None, mirror=True, tilt=(0, 0), angle=30):
    """An armor plate with a chamfered edge. tilt leans its face: (rise to the right, rise to the top)."""
    pts = ccw([tuple(p) for p in pts])
    chz = ch if chz is None else chz
    top = offset(pts, -ch)
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    lean = lambda p: tilt[0] * (p[0] - cx) + tilt[1] * (p[1] - cy)
    n = len(pts)
    verts = [(x, y, z - 0.3) for x, y in pts]
    verts += [(p[0], p[1], z + h - chz + lean(p)) for p in pts]
    verts += [(p[0], p[1], z + h + lean(p)) for p in top]
    faces = []
    for r in (0, n):
        for i in range(n):
            j = (i + 1) % n
            faces.append((r + i, r + j, r + n + j, r + n + i))
    faces.append(tuple(range(2 * n, 3 * n)))
    return _mesh(verts, faces, mat, angle, mirror)


def loop(pts, profile, mat, angle=30):
    """A closed frame: profile is (how far outside the outline, height)."""
    pts = ccw([tuple(p) for p in pts])
    n = len(pts)
    verts = []
    for u, v in profile:
        verts += [(x, y, v) for x, y in offset(pts, u)]
    faces = []
    for r in range(len(profile) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append((r * n + i, r * n + j, (r + 1) * n + j, (r + 1) * n + i))
    return _mesh(verts, faces, mat, angle)


BLADE = [(-1, 0), (-0.96, 0.12), (0, 1), (0.96, 0.12), (1, 0)]
FULLER = [(-1, 0), (-0.95, 0.15), (-0.42, 0.85), (-0.16, 0.6), (0.16, 0.6), (0.42, 0.85), (0.95, 0.15), (1, 0)]
BAR = [(-1, 0), (-1, 0.55), (-0.68, 1), (0.68, 1), (1, 0.55), (1, 0)]
ROUND = [(math.cos(math.pi * (1 - i / 12)), math.sin(math.pi * i / 12)) for i in range(13)]


def bezier(a, b, c, d, n=18):
    out = []
    for i in range(n + 1):
        t = i / n
        s = 1 - t
        w = (s * s * s, 3 * s * s * t, 3 * s * t * t, t * t * t)
        out.append(tuple(sum(k * p[q] for k, p in zip(w, (a, b, c, d))) for q in range(2)))
    return out


def sweep(path, width, height, mat, z=0.0, profile=BLADE, mirror=True, angle=30, rise=0.0):
    """Runs a profile along a line. width and height are numbers or functions of 0 to 1."""
    w = width if callable(width) else lambda t: width
    h = height if callable(height) else lambda t: height
    rises = rise if callable(rise) else lambda t: rise * t
    n, k = len(path), len(profile)
    length = [0.0]
    for a, b in zip(path, path[1:]):
        length.append(length[-1] + math.dist(a, b))
    verts = []
    for i, p in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy) or 1
        nx, ny = dy / l, -dx / l
        t = length[i] / length[-1]
        for u, v in profile:
            verts.append((p[0] + nx * u * w(t), p[1] + ny * u * w(t), z + rises(t) + v * h(t)))
    faces = []
    for i in range(n - 1):
        for j in range(k - 1):
            faces.append((i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j))
    faces.append(tuple(range(k)))
    faces.append(tuple((n - 1) * k + j for j in reversed(range(k))))
    return _mesh(verts, faces, mat, angle, mirror)


def lathe(at, profile, mat, sides=6, turn=0.0, mirror=True, angle=30):
    """Something round or six-sided facing the camera: profile is (radius, height)."""
    verts, faces = [], []
    for r, h in profile:
        for i in range(sides):
            a = turn + 2 * math.pi * i / sides
            verts.append((at[0] + r * math.cos(a), at[1] + r * math.sin(a), at[2] + h))
    for q in range(len(profile) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((q * sides + i, q * sides + j, (q + 1) * sides + j, (q + 1) * sides + i))
    last = (len(profile) - 1) * sides
    faces.append(tuple(last + i for i in range(sides)))
    return _mesh(verts, faces, mat, angle, mirror and abs(at[0]) > 1e-6)


def bolt(at, r, mat, mirror=True, turn=0.3):
    lathe(at, [(r * 1.35, 0), (r * 1.35, r * 0.25), (r * 1.2, r * 0.35)], mat, 20, 0, mirror)
    lathe((at[0], at[1], at[2] + r * 0.35), [(r, 0), (r, r * 0.6), (r * 0.78, r * 0.85)], mat, 6, turn, mirror)


def rivet(at, r, mat, mirror=True):
    lathe(at, [(r, 0), (r * 0.92, r * 0.4), (r * 0.65, r * 0.7), (r * 0.25, r * 0.85)], mat, 14, 0, mirror, 60)


def gem(pts, z, h, mat, table=0.45, mirror=False):
    """A cut stone: every facet runs from the outline to a smaller table."""
    pts = ccw([tuple(p) for p in pts])
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    n = len(pts)
    verts = [(x, y, z) for x, y in pts]
    verts += [(cx + (x - cx) * table, cy + (y - cy) * table, z + h) for x, y in pts]
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces += [(i, j, n + j), (i, n + j, n + i)]
    faces.append(tuple(range(n, 2 * n)))
    return _mesh(verts, faces, mat, 1, mirror)


def octagon(half, cut):
    a, c = half, half - cut
    return [(c, -a), (a, -c), (a, c), (c, a), (-c, a), (-a, c), (-a, -c), (-c, -a)]


def turned(pts, degrees, about=(0, 0), move=(0, 0)):
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    return [
        (about[0] + (x - about[0]) * c - (y - about[1]) * s + move[0],
         about[1] + (x - about[0]) * s + (y - about[1]) * c + move[1])
        for x, y in pts
    ]


# ---------------------------------------------------------------- materials
MATS = {}


def rgb(hexcode):
    h = hexcode.lstrip("#")
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v) + (1,)


def metal(color, edge=None, rough=0.42, metallic=0.75, dirt=None, wear=0.0, wide=0.035, scale=5.0):
    """Metal or paint: lighter on its worn edges, darker in its corners. wear is how much paint is gone."""
    key = ("metal", color, edge, rough, metallic, dirt, wear, wide, scale)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new("metal")
    m.use_nodes = True
    t = m.node_tree
    n, link = t.nodes, t.links.new
    b = n["Principled BSDF"]
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    geo = n.new("ShaderNodeNewGeometry")
    bev = n.new("ShaderNodeBevel")
    bev.samples = 6
    bev.inputs["Radius"].default_value = wide
    dot = n.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    link(geo.outputs["True Normal"], dot.inputs[0])
    link(bev.outputs["Normal"], dot.inputs[1])
    ramp = n.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 0.985
    ramp.inputs["From Max"].default_value = 0.86
    link(dot.outputs["Value"], ramp.inputs["Value"])
    coord = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 8
    noise.inputs["Roughness"].default_value = 0.68
    link(coord.outputs["Object"], noise.inputs["Vector"])
    # Patches where the paint is gone, or rust on bare metal.
    patch = n.new("ShaderNodeMapRange")
    patch.inputs["From Min"].default_value = 0.72 - 0.35 * wear
    patch.inputs["From Max"].default_value = 0.76 - 0.35 * wear
    link(noise.outputs["Fac"], patch.inputs["Value"])
    base = n.new("ShaderNodeMix")
    base.data_type = "RGBA"
    base.inputs[6].default_value = rgb(color)
    base.inputs[7].default_value = rgb(dirt or color)
    link(patch.outputs["Result"], base.inputs[0])
    vary = n.new("ShaderNodeMix")
    vary.data_type = "RGBA"
    vary.blend_type = "MULTIPLY"
    shade = n.new("ShaderNodeMapRange")
    shade.inputs["From Min"].default_value = 0.3
    shade.inputs["From Max"].default_value = 0.7
    shade.inputs["To Min"].default_value = 0.72
    shade.inputs["To Max"].default_value = 1.12
    link(noise.outputs["Fac"], shade.inputs["Value"])
    vary.inputs[0].default_value = 1
    link(base.outputs[2], vary.inputs[6])
    link(shade.outputs["Result"], vary.inputs[7])
    lit = n.new("ShaderNodeMix")
    lit.data_type = "RGBA"
    lit.inputs[7].default_value = rgb(edge or color)
    link(vary.outputs[2], lit.inputs[6])
    amount = n.new("ShaderNodeMath")
    amount.operation = "MULTIPLY"
    amount.inputs[1].default_value = 0.85
    link(ramp.outputs["Result"], amount.inputs[0])
    link(amount.outputs["Value"], lit.inputs[0])
    ao = n.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.45
    dark = n.new("ShaderNodeMapRange")
    dark.inputs["From Min"].default_value = 0.25
    dark.inputs["From Max"].default_value = 0.95
    dark.inputs["To Min"].default_value = 0.12
    dark.inputs["To Max"].default_value = 1.0
    link(ao.outputs["AO"], dark.inputs["Value"])
    corner = n.new("ShaderNodeMix")
    corner.data_type = "RGBA"
    corner.blend_type = "MULTIPLY"
    corner.inputs[0].default_value = 1
    link(lit.outputs[2], corner.inputs[6])
    link(dark.outputs["Result"], corner.inputs[7])
    # Each piece runs from light at its top to dark at its bottom, as if painted.
    sep = n.new("ShaderNodeSeparateXYZ")
    link(coord.outputs["Generated"], sep.inputs[0])
    fall = n.new("ShaderNodeMapRange")
    fall.inputs["To Min"].default_value = 0.42
    fall.inputs["To Max"].default_value = 1.25
    link(sep.outputs["Y"], fall.inputs["Value"])
    grade = n.new("ShaderNodeMix")
    grade.data_type = "RGBA"
    grade.blend_type = "MULTIPLY"
    grade.clamp_result = True
    grade.inputs[0].default_value = 1
    link(corner.outputs[2], grade.inputs[6])
    link(fall.outputs["Result"], grade.inputs[7])
    link(grade.outputs[2], b.inputs["Base Color"])
    MATS[key] = m
    return m


def light(color, strength=3.0, deep=None, facets=0.0):
    """Something that glows. With facets, the sides turned from the light are deeper, as in a cut stone."""
    key = ("light", color, strength, deep, facets)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new("light")
    m["glows"] = True
    m.use_nodes = True
    t = m.node_tree
    n, link = t.nodes, t.links.new
    n.remove(n["Principled BSDF"])
    e = n.new("ShaderNodeEmission")
    link(e.outputs[0], n["Material Output"].inputs[0])
    e.inputs["Strength"].default_value = strength
    if facets:
        geo = n.new("ShaderNodeNewGeometry")
        dot = n.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        dot.inputs[1].default_value = Vector((-0.55, 0.6, 0.58)).normalized()
        link(geo.outputs["True Normal"], dot.inputs[0])
        ramp = n.new("ShaderNodeMapRange")
        ramp.inputs["From Min"].default_value = 0.0
        ramp.inputs["From Max"].default_value = 1.0
        link(dot.outputs["Value"], ramp.inputs["Value"])
        mix = n.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs[6].default_value = rgb(deep or color)
        mix.inputs[7].default_value = rgb(color)
        link(ramp.outputs["Result"], mix.inputs[0])
        link(mix.outputs[2], e.inputs["Color"])
    else:
        e.inputs["Color"].default_value = rgb(color)
    MATS[key] = m
    return m


def flat(color):
    return light(color, 1.0)


# ---------------------------------------------------------------- picture
HALF = 2.3


def _lamp(kind, at, energy, color, size=1.0):
    d = bpy.data.lights.new("lamp", kind)
    d.energy = energy
    d.color = color
    if kind == "AREA":
        d.size = size
    elif kind == "SUN":
        d.angle = math.radians(size)
    o = bpy.data.objects.new("lamp", d)
    o.location = at
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def shoot(path, size=512, samples=48, center=(0, 0.1)):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 4
    s.render.film_transparent = True
    s.render.resolution_x = s.render.resolution_y = size
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    cam = bpy.data.cameras.new("cam")
    cam.type = "ORTHO"
    cam.ortho_scale = 2 * HALF
    co = bpy.data.objects.new("cam", cam)
    co.location = (center[0], center[1], 12)
    s.collection.objects.link(co)
    s.camera = co
    lamps = [
        _lamp("SUN", (-6, 7, 4), 4.6, (1.0, 0.96, 0.9), 10),
        _lamp("SUN", (8, 1.5, 2.4), 2.0, (0.66, 0.8, 1.0), 16),
        _lamp("SUN", (0, -7, 3), 0.5, (0.8, 0.85, 1.0), 20),
    ]
    w = bpy.data.worlds.new("world")
    s.world = w
    w.use_nodes = True
    t = w.node_tree
    n, link = t.nodes, t.links.new
    # A bright band above and a dark floor, so that bent metal shows where it bends.
    coord = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    link(coord.outputs["Generated"], sep.inputs[0])
    ramp = n.new("ShaderNodeValToRGB")
    r = ramp.color_ramp
    r.elements[0].position, r.elements[0].color = 0.0, (0.03, 0.035, 0.05, 1)
    r.elements[1].position, r.elements[1].color = 1.0, (0.75, 0.8, 0.9, 1)
    for at, v in ((0.36, 0.12), (0.47, 0.3), (0.52, 0.85), (0.60, 0.55), (0.70, 1.7), (0.80, 0.6)):
        e = r.elements.new(at)
        e.color = (v, v, v * 1.05, 1)
    half = n.new("ShaderNodeMapRange")
    half.inputs["From Min"].default_value = -1
    link(sep.outputs["Y"], half.inputs["Value"])
    link(half.outputs["Result"], ramp.inputs[0])
    link(ramp.outputs[0], n["Background"].inputs[0])
    n["Background"].inputs[1].default_value = 0.9
    s.render.filepath = path + ".png"
    bpy.ops.render.render(write_still=True)
    # The same once more with only what glows, for the light around it.
    glowing = [m for m in MATS.values() if m.get("glows")]
    if glowing:
        black = bpy.data.materials.new("black")
        black.use_nodes = True
        nt = black.node_tree
        nt.nodes.remove(nt.nodes["Principled BSDF"])
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (0, 0, 0, 1)
        nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
        for ob in ALL:
            if not ob.data.materials[0].get("glows") or ob.get("quiet"):
                ob.data.materials[0] = black
        for lamp in lamps:
            lamp.hide_render = True
        n["Background"].inputs[1].default_value = 0
        s.cycles.samples = 12
        s.render.filepath = path + "-glow.png"
        bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- pieces of armor
def armor(pts, z, h, main, trim, rim=0.075, ch=0.09, lift=0.05, tilt=(0, 0), mirror=True, seam=True):
    """A plate in a metal rim: the rim below, the colored face inside it. Points with x = 0 lie on the middle."""
    pts = ccw([tuple(p) for p in pts])
    plate(pts, z, h, trim, 0.05, None, mirror, tilt)
    inner = offset(pts, -rim)
    # Two halves that meet in the middle keep one face there, without a rim between them.
    if mirror and seam:
        inner = [(0.012 if p[0] < 1e-6 else q[0], q[1]) for p, q in zip(pts, inner)]
    return plate(inner, z + h - 0.03, lift + 0.03, main, ch, min(ch, lift + 0.02), mirror, tilt)


def knife(root, angle, length, width, mat, z, height=0.16, bend=0.0, belly=0.3, mirror=True):
    """A blade with a ridge: nearly even in width, then a long point. bend curves it upward."""
    a = math.radians(angle)
    d, q = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    path = []
    for i in range(25):
        t = i / 24
        b = bend * length * t * t
        path.append((root[0] + d[0] * length * t + q[0] * b, root[1] + d[1] * length * t + q[1] * b))
    w = lambda t: max(width * ((0.72 + belly * t / 0.55) if t < 0.55 else (0.72 + belly) * (1 - ((t - 0.55) / 0.45) ** 1.5)), 0.006)
    return sweep(path, w, lambda t: height * (1 - 0.6 * t) + 0.01, mat, z, BLADE, mirror, 25)


def groove(path, mat, z, w=0.022, mirror=True):
    ob = sweep(path, w, 0.012, mat, z, BAR, mirror)
    return ob
