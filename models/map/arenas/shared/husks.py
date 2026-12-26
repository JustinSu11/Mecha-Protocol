"""Five wrecks for the outer arenas. Blender -b -P husks.py -- <output folder>.

D12262241 gives the envelopes and burial depths. The silhouettes use the
overlapping shells, visible heel rams and broad feet in
docs/references/mech-look/rarity-row.jpg. In profile the knee is about
twice the diameter of a ram pair. The unlit eye slot spans most of the
face so it reads all the way from a lift. Blender front is -Y.
"""

import math
import random
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

# Width, height including burial, depth, burial, faded body and trim.
SPECS = (
    (394, 255, 319, 22, "c86c36", "d6caae"),
    (375, 290, 299, 18, "cbc3a9", "9d4031"),
    (326, 260, 353, 27, "517b9a", "e5b351"),
    (416, 291, 387, 55, "408887", "dfcfa5"),
    (352, 305, 316, 19, "d29a39", "566972"),
)
PAINT = dict(void="16191d", iron="343b40", steel="707777", edge="acaea2",
             rust="8e482a", scab="532e24", soil="655548", stone="887361")


def at(x=0, y=0, z=0, pitch=0, roll=0, yaw=0):
    return (Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
            @ Matrix.Rotation(math.radians(roll), 4, "Y") @ Matrix.Rotation(math.radians(pitch), 4, "X"))


def axis(a, b):
    v = Vector(b) - Vector(a)
    return Matrix.Translation(a) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4(), v.length


def loft(color, frame, rings):
    """Closed sections with a consistent winding, batched by paint."""
    points, faces = layers[color]
    n, first = len(rings[0]), len(points)
    faces.append(tuple(reversed(range(first, first + n))))
    for k, ring in enumerate(rings):
        j = len(points)
        points.extend(frame @ Vector(p) for p in ring)
        if k:
            for i in range(n):
                a, b = j + i, j + (i + 1) % n
                faces.append((a - n, b - n, b, a))
    faces.append(tuple(range(j, j + n)))


def shell(color, frame, w, d, h, taper=.91, shift=0, cut=.35):
    """Folded, octagonal armor with a bevel at the crown."""
    c = cut * min(w, d) / 2
    a, b = w / 2, d / 2
    corners = ((-a+c, -b), (a-c, -b), (a, -b+c), (a, b-c),
               (a-c, b), (-a+c, b), (-a, b-c), (-a, -b+c))
    loft(color, frame, [[(x * f, y * f + dy, z) for x, y in corners]
                        for z, f, dy in ((-h/2, 1, 0), (h*.34, taper, shift), (h/2, taper*.88, shift))])


def hub(color, frame, r, h, n=12):
    angles = [i * math.tau / n for i in range(n)]
    loft(color, frame, [[(radius * math.cos(t), radius * math.sin(t), z) for t in angles]
                        for z, radius in ((0, r), (.84*h, r), (h, .84*r))])


def ram(frame, a, b, radius):
    m, length = axis(a, b)
    hub("edge", frame @ m, radius * .62, length, 8)
    hub("iron", frame @ m, radius, length * .52, 8)
    hub("rust", frame @ m @ at(z=length*.45), radius * 1.13, length*.095, 8)


def cable(frame, points, r, color="void"):
    rings = []
    for i, p in enumerate(points):
        direction = Vector(points[min(i + 1, len(points)-1)]) - Vector(points[max(i-1, 0)])
        rotation = direction.to_track_quat("Z", "Y")
        radius = r * (1.38 if i == 0 else 1)
        rings.append([Vector(p) + rotation @ Vector((radius*math.cos(t*math.tau/7),
                                                    radius*math.sin(t*math.tau/7), 0)) for t in range(7)])
    loft(color, frame, rings)


def erode(frame, width, height, count=6):
    """Angular chips at the bottom edge of a vertical painted face."""
    for _ in range(count):
        x = rng.uniform(-.42, .42) * width
        z = rng.uniform(-.39, -.14) * height
        w = rng.uniform(.02, .14) * width
        h = rng.uniform(.03, .33) * height
        p = ((-w, -h*.3), (w*.6, -h*.5), (w, 0), (-w*.35, h*.5))
        loft(rng.choice(("rust", "scab", "steel")), frame @ at(x, 0, z),
             [[(a*f, y, b*f) for a, b in p] for y, f in ((3, 1), (-.55, .84))])


def grille(m, width):
    shell("iron", m, width, 5, 17)
    for i in range(-1, 2):
        shell("steel" if i == 1 else "rust", m @ at(0, -3, i*4, 22), width*.8, 5, 2.4)


def head(m, kind):
    hub("iron", m @ at(z=-41), 19, 35)
    shell("iron", m, 65, 53, 50, .92)
    shell("body", m @ at(0, 2, 21, 8), 73, 62, 26, .68, 3)
    shell("void", m @ at(0, -26, 2), 56, 12, 20)
    shell("trim", m @ at(0, -28, 12, 7), 65, 16, 8)
    shell("steel", m @ at(0, -25, -19, -13), 37, 24, 22, .78)
    for i in range(-2, 3):
        shell("void", m @ at(i*5, -36, -18, -13), 3, 5, 13)
    for s in (-1, 1):
        shell("body", m @ at(s*26, -21, -11, 4, s*18), 16, 19, 28)
        disc = m @ at(s*27, 2, 0, 0, s*90)
        hub("iron", disc, 19, 10)
        hub("trim" if s == 1 else "rust", disc @ at(z=8), 14, 6)
        hub("void", disc @ at(z=12), 9, 4)
        if s == 1 or kind in (2, 5):
            shell("trim", m @ at(s*35, 8, 21, -18, s*12), 7, 12, 36, .45)
    if kind in (1, 4):
        shell("rust", m @ at(0, 2, 30, 8), 12, 57, 12, .64)
    elif kind == 3:
        for x in (-12, 12):
            shell("trim", m @ at(x, 0, 31, 9), 7, 52, 11, .6)
    erode(m @ at(0, -36, 13), 48, 6, 3)


def torso(m, kind, torn):
    shell("iron", m, 154, 91, 102, 1.08)
    for i in range(3):
        shell("steel" if i == 1 else "iron", m @ at(0, 0, -56-i*9), 99, 74, 8)
    for s in (-1, 1):
        breast = m @ at(s*43, -41, 18, -9, -s*14)
        shell("scab", breast, 82, 53, 61, 1.03)
        shell("body", breast @ at(0, -5, 5), 81, 52, 56, 1.05)
        shell("trim", breast @ at(0, -7, 25), 82, 53, 13, 1)
        erode(breast @ at(0, -31.5, 6, 1), 59, 49)
        if s == torn:
            grille(breast @ at(s*16, -31, 8), 28)
            shell("rust", breast @ at(s*29, -24, -6, 0, -s*12), 8, 17, 31, .56)
        else:
            for j in (-1, 0, 1):
                shell("trim", breast @ at(s*17+j*9, -31, 7, 0, s*18), 5, 3, 16, .96)
        for x in (-25, 25):
            hub("iron", breast @ at(x, -32, 26, 90), 2.4, 3, 7)
        for i in range(3):
            shell("body" if i != 2 else "rust", m @ at(s*45, -30, -9-i*14, 0, -s*14),
                  65-i*5, 46-i*2, 18, 1.09)
        pack = m @ at(s*48, 45, 2)
        shell("body", pack, 61, 35, 97, .94)
        for i in range(4):
            shell("void", pack @ at(0, 16, i*10, 17), 41, 10, 6)
        pipe = pack @ at(s*12, 1, 36, -6, 5*s)
        hub("rust", pipe, 12, 28)
        hub("iron", pipe @ at(z=21), 14, 10)
        hub("void", pipe @ at(z=29), 10, 3)
        ram(m, (s*33, -25, -83), (s*66, -19, -24), 8)
    # Eviscerated turbine. The three interrupted spokes are bent inwards.
    core = m @ at(0, -54, 0, 90)
    for color, z, r, d in (("iron", 0, 33, 15), ("steel", 13, 29, 6), ("void", 17, 24, 4)):
        hub(color, core @ at(z=z), r, d, 16)
    for i in range(9):
        shell("rust" if i < 4 else "iron", core @ at(yaw=i*32) @ at(0, 16, 21, -12, 24), 5, 14, 4)
    hub("scab", core @ at(z=20), 8, 5, 8)
    for x in (-6, 2, 8):
        cable(m, [(x, -73, -7), (x-4, -80, -21), (x, -80, -34),
                  (x+8, -70, -44), (x+9, -52, -42)], 2, "iron" if x == 2 else "rust")
    if kind in (2, 5):
        # The neck has snapped toward the missing shoulder.
        head(m @ at(torn*30, -27, 78, 16, torn*67, torn*9), kind)
    else:
        head(m @ at(-torn*6, -14, 81, (19, 8, 25, -8, 17)[kind-1], torn*17, torn*17), kind)


def socket(m, s):
    """Ruptured shoulder. Torn lamellae surround a deep empty bearing."""
    f = m @ at(roll=90*s)
    for color, z, r, h in (("iron", -22, 44, 25), ("rust", -4, 39, 16), ("void", 8, 31, 5)):
        hub(color, f @ at(z=z), r, h, 16)
    for i in (0, 1, 3, 4, 5, 8, 9, 10, 11):
        shell("body" if i % 3 else "rust", f @ at(yaw=30*i) @ at(0, 42, 8, rng.uniform(-28, 12)),
              19, 8, rng.uniform(26, 54), .42, 3)
    for j in range(3):
        ram(m, (s*8, j*11-13, 5), (s*(38-j*8), j*17-15, 20-j*17), 5)
    for j, paint in enumerate(("void", "rust", "iron", "void")):
        y = j*9 - 15
        cable(m, [(s*9, y, -11), (s*36, y, -19), (s*(42+4*j), y-3, -48),
                  (s*(32+3*j), y-6, -76), (s*(12+j*8), y-6, -87-j*6)], 3.3, paint)

def limb(a, b, r, paint):
    m, length = axis(a, b)
    hub("void", m, r*.76, length)
    shell("iron", m @ at(z=length*.46), r*1.65, r*1.64, length*.8, .78)
    shell(paint, m @ at(z=length*.45), r*2.1, r*1.96, length*.58, .8)
    shell("trim", m @ at(z=length*.27), r*2.19, r*2, length*.11, .94)
    shell("scab", m @ at(z=length*.66), r*1.94, r*1.79, length*.1)
    shell("steel", m @ at(z=length*.74), r*1.84, r*1.7, length*.055)
    hub("iron", m @ at(z=length*.87), r*.9, length*.12)
    for s in (-1, 1):
        ram(m, (s*r*.77, r*.53, length*.17), (s*r*.64, r*.5, length*.95), r*.17)
        # Pins through the outer two cheek plates.
        stud = m @ at(s*r*.81, 0, length*.42, 0, s*90)
        hub("rust", stud, r*.22, r*.23, 8)
        hub("steel", stud @ at(z=r*.17), r*.12, r*.11, 6)


def joint(point, s, r):
    m = Matrix.Translation(point) @ at(roll=s*90)
    hub("iron", m @ at(z=-r), r, r*2)
    hub("rust", m @ at(z=r*.75), .87*r, r*.4)
    hub("steel", m @ at(z=r), .57*r, r*.3)
    hub("void", m @ at(z=r*1.24), .32*r, r*.11, 8)


def hand(m, s):
    shell("iron", m, 57, 49, 23)
    shell("body", m @ at(z=10), 51, 39, 15, .85)
    shell("scab", m @ at(z=-9), 40, 31, 9)
    for k in (-1, 0, 1):
        shell("steel", m @ at(k*11, -2, -13), 5, 23, 5)
    for j in range(4):
        finger = m @ at((j-1.5)*13, -21, 0, 4+j*3, 0, (j-1.5)*8)
        h = (21, 26, 25, 19)[j]
        shell("steel", finger @ at(y=-h*.5), 12, h, 17)
        shell("iron", finger @ at(y=-h), 11, 10, 14)
        shell("rust" if j == 0 else "steel", finger @ at(0, -h-9, -3, 20), 10, 20, 13, .68)
    shell("steel", m @ at(-s*31, -9, 0, 0, 0, -s*42), 15, 30, 18)
    shell("iron", m @ at(-s*41, -29, -2, 14, 0, -s*8), 13, 23, 15)


def arm(shoulder, s, elbow, wrist, palm):
    p = shoulder.translation
    limb(p, elbow, 26, "rust")
    joint(elbow, s, 25)
    limb(elbow, wrist, 31, "body")
    hub("iron", shoulder @ at(0, 0, -10, 0, -s*90), 29, 56)
    for i in range(3):
        m = shoulder @ at(s*(10+i*8), 0, 23-i*17, -4, s*17)
        shell("trim" if i == 1 else "body", m, 88-i*6, 102-i*5, 35, .74)
        erode(m @ at(0, -44+i*2.25, 0, -24), 48, 25, 4)
        if i == 0:
            grille(m @ at(0, -44, 0, -24), 38)
            shell("rust", m @ at(0, 1, 12), 57, 69, 13, .89)
            shell("body", m @ at(0, -3, 16), 46, 59, 10, .85)
        for x in (-22, 22):
            hub("iron", m @ at(x, -41+i*2.25, 0, 66), 3, 6, 7)
    hand(Matrix.Translation(wrist) @ at(*palm) @ at(y=-20), s)


def leg(hip, s, knee, ankle, yaw):
    limb(hip, knee, 34, "body")
    joint(knee, s, 31)
    knee_plate = Matrix.Translation(knee) @ at(0, -22, 8, 12, s*7)
    shell("trim", knee_plate, 54, 25, 51, .82)
    shell("body", knee_plate @ at(y=-6), 43, 22, 37)
    erode(knee_plate @ at(y=-17), 31, 31)
    for side in (-1, 1):
        hub("iron", knee_plate @ at(side*14, -14, 7, 90), 3, 5, 7)
    limb(knee, ankle, 32, "body")
    foot = Matrix.Translation(ankle) @ at(yaw=yaw)
    joint(ankle, s, 22)
    shell("iron", foot @ at(0, -16, -11), 68, 85, 21)
    shell("rust", foot @ at(0, -16, -20), 73, 88, 10)
    shell("body", foot @ at(0, -19, 2), 63, 65, 30, .81, 9)
    shell("scab", foot @ at(0, -23, 11), 55, 39, 13)
    shell("body", foot @ at(0, -23, 17), 49, 34, 10)
    for j in range(3):
        shell("iron", foot @ at(0, -31+j*7, 22), 31, 4, 4)
    for x in (-16, 16):
        shell("steel", foot @ at(x, -48, -6), 28, 40, 24, .67, 5)


# Ribcage frame, absent arm side, surviving elbow and wrist, palm attitude,
# pelvis center and two leg paths (knee, ankle, toe angle).
POSES = (
    (at(0, 48, 125, -12, -13), 1, (-141, 33, 65), (-171, -55, 23), (0, 0, 0, 8, 9, -12),
     (6, 38, 35), (((-66, -46, 104), (-82, -124, 26), -17), ((97, -41, 37), (134, -136, 23), 23))),
    (at(3, -7, 152, 27, -9), -1, (156, 13, 57), (180, -72, 12), (0, 0, 0, 8, -74, 22),
     (0, 46, 87), (((-85, -58, 105), (-102, -36, 23), -26), ((67, -32, 20), (86, 82, 20), 166))),
    (at(-18, 52, 121, -17, 19), -1, (138, 41, 48), (104, -49, 24), (0, 0, 0, 7, -17, -32),
     (-25, 34, 35), (((-87, -41, 38), (-107, -145, 22), -8), ((51, -53, 103), (54, -129, 22), 7))),
    (at(0, 26, 92, -24, 20), -1, (142, -3, 29), (190, -71, 17), (0, 0, 0, 14, 28, 43),
     (-18, -18, 7), (((-101, -119, 67), (-132, -179, 6), -32), ((72, -95, 20), (103, -181, 5), 22))),
    (at(8, 4, 163, 13, 7), 1, (-134, -19, 70), (-185, -82, 15), (0, 0, 0, 8, 101, -30),
     (4, 26, 91), (((-48, -40, 20), (-79, 73, 16), -151), ((87, -44, 117), (106, -61, 22), 31))),
)


def heave(x, y, size, height):
    rings = []
    for z, scale in ((-16, 1), (height*.68, .68), (height, .29)):
        ring = []
        for i in range(8):
            t = math.tau*i/8
            r = size * scale * rng.uniform(.74, 1.17)
            ring.append((r*math.cos(t), r*math.sin(t)*.74, z*rng.uniform(.84, 1.16)))
        rings.append(ring)
    loft(rng.choice(("soil", "soil", "stone")), at(x, y, 0, yaw=rng.uniform(-60, 60)), rings)


def build(kind):
    m, torn, elbow, wrist, palm, hip, legs = POSES[kind-1]
    torso(m, kind, torn)
    socket(m @ at(torn*82, 0, 13), torn)
    arm(m @ at(-torn*104, 0, 16), -torn, elbow, wrist, palm)
    base = Matrix.Translation(hip)
    shell("iron", base, 125, 72, 63)
    shell("body", base @ at(y=-14), 116, 64, 55, .87)
    for s, (knee, ankle, yaw) in zip((-1, 1), legs):
        leg(base @ Vector((s*44, 0, 0)), s, knee, ankle, yaw)
    # Armor fragments pushed up at the shear site.
    for i in range(3):
        debris = at(torn*(103+i*21), -42+i*29, 13, -28+i*22, -torn*(55-i*23), 31*i)
        shell("scab", debris, 47-i*5, 12, 55, .6)
        shell("body" if i == 0 else "rust", debris @ at(y=-6), 38-i*5, 7, 48, .57)
    for x, y in ((hip[0], hip[1]), (torn*118, 26), (-torn*130, 26), (torn*75, -88)):
        heave(x, y, 73, 45)
        for _ in range(6):
            heave(x+rng.uniform(-55, 55), y+rng.uniform(-42, 42), rng.uniform(16, 44), rng.uniform(12, 31))


def export(folder, kind):
    w, h, d, burial, body, trim = SPECS[kind-1]
    paints = dict(PAINT, body=body, trim=trim)
    coords = [p for points, _ in layers.values() for p in points]
    bounds = [(min(c), max(c)) for c in zip(*coords)]
    scale = Vector(size/(b-a) for size, (a, b) in zip((w, d, h), bounds))
    origin = Vector((a+b)/2 for a, b in bounds)
    origin.z = bounds[2][0] + burial/scale.z
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    for color, (points, faces) in layers.items():
        name = f"Husk{kind}_{color}"
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(p-origin)*scale for p in points], [], faces)
        mesh.update()
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(48))
        mesh.calc_loop_triangles()
        assert len(mesh.loop_triangles) <= 20000
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        material = bpy.data.materials.new(name)
        material.diffuse_color = [((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(paints[color])] + [1]
        material.roughness = .82
        material.use_nodes = True
        shader = material.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = material.diffuse_color
        shader.inputs["Roughness"].default_value = .82
        mesh.materials.append(material)
    bpy.ops.export_scene.gltf(filepath=str(folder / f"Husk{kind}.glb"), export_format="GLB", export_yup=True)


if __name__ == "__main__":
    folder = Path(sys.argv[sys.argv.index("--")+1]).resolve() / "map" / "large"
    folder.mkdir(parents=True, exist_ok=True)
    for index in range(1, 6):
        rng = random.Random(127 + index)
        layers = defaultdict(lambda: ([], []))
        build(index)
        export(folder, index)
