"""The pictures of what players earn and spend: Scrap and XP, as real metal pieces.

    pip install bpy==5.2.6 pillow numpy
    python models/icons/icons.py <folder> [names, such as scrap,xp]

They use the metal, the light and the dark outline of the level borders in models/borders. Each one is drawn at 512
pixels, and models/borders/finish.py makes the picture in docs/screens/icons from that.
"""
import math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
BORDERS = os.path.join(HERE, '..', 'borders')
sys.path.insert(0, BORDERS)
from pieces import *
from mathutils import Euler, Matrix
import pieces


def gold():
    return metal('#ffb81c', '#fff3bd', 0.34, 0.62, '#b86a12', 0.12, 0.05, 3.0)


def steel(rough=0.5):
    return metal('#8b939c', '#eef3f8', rough, 0.6, '#6d4a35', 0.18, 0.04, 3.0)


def copper():
    return metal('#c56a34', '#ffd0a0', 0.36, 0.75, '#6a3a20', 0.2, 0.04, 3.0)


def spin(pieces_, turn, at=(0, 0, 0), size=1.0):
    """Turns finished pieces as one: first around the line to the camera, then sideways, then up or down (degrees)."""
    x, y, z = (math.radians(v) for v in turn)
    m = Matrix.Translation(at) @ Euler((x, y, 0)).to_matrix().to_4x4() @ Matrix.Rotation(z, 4, 'Z') @ Matrix.Scale(size, 4)
    for ob in pieces_:
        ob.data.transform(m)


def placed(draw, turn, at=(0, 0, 0), size=1.0):
    before = len(ALL)
    draw()
    spin(ALL[before:], turn, at, size)


def ringed(outside, inside, profile, mat, sides=48, angle=32):
    """A ring whose outline is any shape and whose hole is round. profile is (0 outline to 1 hole, height, grow)."""
    verts, faces = [], []
    for share, height, grow in profile:
        for i in range(sides):
            a = 2 * math.pi * i / sides
            r = outside(a) * (1 - share) + inside * share + grow
            verts.append((r * math.cos(a), r * math.sin(a), height))
    n = len(profile)
    for q in range(n):
        for i in range(sides):
            j, w = (i + 1) % sides, (q + 1) % n
            faces.append((q * sides + i, q * sides + j, w * sides + j, w * sides + i))
    me = bpy.data.meshes.new('ring')
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(angle))
    ob = bpy.data.objects.new('ring', me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    ALL.append(ob)
    return ob


def six(radius):
    """The outline of a hexagon, corners included."""
    def at(a):
        k = (a + math.pi / 6) % (math.pi / 3) - math.pi / 6
        return radius * math.cos(math.pi / 6) / math.cos(math.pi / 6 - abs(k))
    return at


def nut(mat=None, thick=0.56, hole=0.98):
    """A heavy hex nut with a raised collar and a thread in its hole."""
    mat = mat or gold()
    h = thick
    ringed(six(1.9), hole, [
        (0, -h, -0.16), (0, -h + 0.16, 0), (0, h - 0.2, 0), (0, h, -0.2),
        (0.46, h, 0), (0.56, h + 0.12, 0), (0.86, h + 0.12, 0), (1, h - 0.04, 0),
        (1, h - 0.2, 0.09), (1, h - 0.32, 0), (1, h - 0.46, 0.09), (1, h - 0.6, 0), (1, -h, 0),
    ], mat, 96)


def turning(points, mat, sides=40, angle=30):
    """A round piece around the x line: points are (x, radius)."""
    verts, faces = [], []
    for x, r in points:
        for i in range(sides):
            a = 2 * math.pi * i / sides
            verts.append((x, r * math.cos(a), r * math.sin(a)))
    n = len(points)
    for q in range(n - 1):
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((q * sides + i, (q + 1) * sides + i, (q + 1) * sides + j, q * sides + j))
    faces.append(tuple(range(sides)))
    faces.append(tuple((n - 1) * sides + i for i in reversed(range(sides))))
    return solid(verts, faces, mat, angle)


def solid(verts, faces, mat, angle=30):
    me = bpy.data.meshes.new('solid')
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(angle))
    ob = bpy.data.objects.new('solid', me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    ALL.append(ob)
    return ob


def screw(mat, long=2.6, thick=0.42):
    """A hex bolt along the x line, its head at the left."""
    head = []
    for x, k in ((-0.62, 0.86), (-0.5, 1), (0, 1)):
        head.append((x, k))
    verts = [(x, 0.86 * k * math.cos(math.pi * i / 3), 0.86 * k * math.sin(math.pi * i / 3)) for x, k in head for i in range(6)]
    faces = [(q * 6 + i, q * 6 + (i + 1) % 6, q * 6 + 6 + (i + 1) % 6, q * 6 + 6 + i) for q in range(2) for i in range(6)]
    faces += [tuple(reversed(range(6))), tuple(range(12, 18))]
    solid(verts, faces, mat)
    points = [(-0.02, 0.98), (0.12, 0.98), (0.14, thick), (0.7, thick)]
    x = 0.7
    while x < long - 0.2:
        points += [(x + 0.02, thick * 0.8), (x + 0.12, thick * 1.04), (x + 0.17, thick * 1.04), (x + 0.25, thick * 0.8)]
        x += 0.25
    points += [(long, thick * 0.8), (long + 0.1, thick * 0.6)]
    turning(points, mat)


def cog(mat, teeth=9, radius=1.5, tall=0.46, thick=0.3, hole=0.62):
    """A toothed wheel with a hub around its hole."""
    def outside(a):
        t = (a * teeth / (2 * math.pi)) % 1
        share = min(1, max(0, (0.32 - abs(t - 0.5)) / 0.1))
        return radius + tall * share
    h = thick
    ringed(outside, hole, [(0, -h, -0.06), (0, -h + 0.07, 0), (0, h - 0.07, 0), (0, h, -0.06), (1, h, 0), (1, -h, 0)], mat, 18 * teeth, 28)
    ringed(lambda a: radius * 0.86, radius * 0.7, [(0, h - 0.1, 0), (0, h + 0.1, 0), (1, h + 0.1, 0), (1, h - 0.1, 0)], mat, 60)
    ringed(lambda a: hole * 1.55, hole, [(0, h - 0.1, 0), (0, h + 0.16, 0), (0.15, h + 0.22, 0), (1, h + 0.22, 0), (1, -h, 0)], mat, 48)


def scrap():
    placed(nut, (-26, 28, 8))


def pile():
    """A handful: one gold nut in front of a cog and a bolt."""
    placed(lambda: cog(steel(), 8), (-10, 26, 6), (0.95, 0.85, -1.6), 0.7)
    placed(lambda: screw(copper(), 2.4, 0.5), (30, 34, 152), (1.35, -1.25, 1.3), 0.74)
    placed(nut, (-26, 28, 8), (-0.5, -0.4, 0.9), 0.9)


def heap():
    """A lot of it: a mound of gold nuts with a cog and a bolt in it."""
    placed(lambda: cog(steel(), 8), (-10, 26, 6), (1.2, 1.75, -2.4), 0.86)
    placed(nut, (-34, -24, 26), (-0.75, 1.75, -1.6), 0.8)
    placed(nut, (-58, 14, 4), (1.8, -0.2, -0.9), 0.78)
    placed(nut, (-30, -34, 14), (-1.75, -0.2, -0.8), 0.78)
    placed(lambda: screw(copper(), 2.4, 0.5), (30, 34, 152), (1.75, -1.75, 1.2), 0.72)
    placed(nut, (-26, 28, 8), (-0.15, -1.0, 1.2), 0.92)


def chevron(y, wide=1.8, drop=1.0, thick=0.95):
    """One stripe that points up, in a thin steel rim."""
    v = [(0, y), (wide, y - drop), (wide, y - drop - thick), (0, y - thick), (-wide, y - drop - thick), (-wide, y - drop)]
    blue = metal('#36a3ff', '#e2f4ff', 0.34, 0.35, '#1f6fc4', 0.1, 0.05, 3.0)
    armor(v, 0.0, 0.36, blue, metal('#c3ccd6', '#ffffff', 0.4, 0.6), 0.08, 0.1, 0.12, (0, 0.06), False)


def xp():
    """Two chevrons, the rank on a soldier's sleeve."""
    chevron(1.95)
    chevron(0.5)
    spin(list(ALL), (-12, 16, 0))


def frame(share):
    """The middle of everything drawn, and half the width that shows all of it, with room for the outline, on this share
    of the picture."""
    at = [ob.matrix_world @ v.co for ob in ALL for v in ob.data.vertices]
    low = [min(p[i] for p in at) for i in (0, 1)]
    high = [max(p[i] for p in at) for i in (0, 1)]
    return tuple((a + b) / 2 for a, b in zip(low, high)), max(b - a for a, b in zip(low, high)) / 2 * 1.07 / share


# What there is, and the share of its picture that it fills: a handful has to look smaller than a heap.
NAMES = {'scrap': (scrap, 1), 'scrap-pile': (pile, 0.86), 'scrap-heap': (heap, 1), 'xp': (xp, 1)}
# How big a picture is in pixels, and how wide its dark outline is as a share of that.
SIZE = '256'
LINE = '0.017'

if __name__ == '__main__':
    folder = os.path.abspath(sys.argv[1])
    os.makedirs(folder, exist_ok=True)
    for name in sys.argv[2].split(',') if len(sys.argv) > 2 else NAMES:
        reset()
        draw, share = NAMES[name]
        draw()
        middle, pieces.HALF = frame(share)
        shoot(f'{folder}/raw-{name}', 512, 24, middle)
        subprocess.run([sys.executable, f'{BORDERS}/finish.py', f'{folder}/raw-{name}', f'{folder}/{name}.png', SIZE, '1', LINE], check=True)
