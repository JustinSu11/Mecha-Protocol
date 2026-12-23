"""SalvageFlak

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_salvage import MAT, SEG, adapter, donor, flange, ratchet, strap

GRADE = "Salvage"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {"Primary": "#cf6a22", "Secondary": "#d6d2c4", "Accent": "#2f7f78", "Hardware": "#17181a", "Ivory": "#8f959b", "Detail": "#8f959b", "Gold": "#3b3d44"}
MESHES = {
    "Detail": [("*", ("Ivory",))],
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (6.363, 15.03, 6.285)


def tuck(b, over):
    """Presses what stands past the block into its outer part. What hides in the mech behind the mount is cut flat."""
    for _name, part, at, turn in b.nodes:
        place = Matrix.Translation(at)
        if turn:
            place = place @ Euler(turn).to_matrix().to_4x4()
        back = place.inverted()
        for made in part.mesh.values():
            for v in made.verts:
                p = place @ v.co
                for i in range(3):
                    half = b.size[i] / 2
                    start = half * 0.62
                    if i == 0 and p.x < 0:
                        p.x = max(p.x, -half)
                    elif over[i] > half and abs(p[i]) > start:
                        p[i] = math.copysign(start + (abs(p[i]) - start) * (half - start) / (over[i] - start), p[i])
                v.co = back @ p


def build():
    F = FLAT
    b = Remake("SalvageFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main
    face_ = lambda o, t, u, e: frame(o, t, u) if Vector(t).cross(Vector(u)).dot(Vector(e)) > 0 else frame(o, -Vector(t), u)

    def block(ch, x0, x1, y0, y1, z0, z1, c=0.4):
        p.slab(
            ch, frame(((x0 + x1) / 2, (y0 + y1) / 2, z0), X, Y), box(-(x1 - x0) / 2, -(y1 - y0) / 2, (x1 - x0) / 2, (y1 - y0) / 2, c), z1 - z0, min(0.18, c / 2)
        )

    def lathe(ch, x, z, prof, sides=28):
        p.loft(ch, F, [[(x + math.cos(TAU * i / sides) * r, y, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof], True)

    def band(x, z, y, r, ch, w=0.5):
        tube(p, ch, [(y, r - 0.3), (y, r), (y + 0.1, r + 0.1), (y + w - 0.1, r + 0.1), (y + w, r), (y + w, r - 0.3)], 28, Matrix.Translation((x, 0, z)))

    CX = 0.8

    def digits(f, text, h):  # whole digits from plain bars, in a node the plain model does not thin
        k = b.node("keep")
        w = h * 0.6
        t = h * 0.16
        x = -(len(text) * (w + t * 1.6) - t * 1.6) / 2
        with k.readable(f):
            for c in text:
                P = dict(
                    a=(0, h / 2 - t, w, h / 2),
                    g=(0, -t / 2, w, t / 2),
                    d=(0, -h / 2, w, -h / 2 + t),
                    f=(0, t * 0.1, t, h / 2),
                    b=(w - t, t * 0.1, w, h / 2),
                    e=(0, -h / 2, t, -t * 0.1),
                    c=(w - t, -h / 2, w, -t * 0.1),
                )
                for seg in SEG[c]:
                    x0, y0, x1, y1 = P[seg]
                    k.slab("Hardware", f, box(x + x0, y0, x + x1, y1), 0.22, 0.03)
                x += w + t * 1.6

    # ---- two short thick barrels from two different guns, each with a wide flash cone
    for k, (s, ch, ch2) in enumerate(((-1, "Secondary", "Primary"), (1, "Primary", "Secondary"))):
        x = CX + s * 2.15
        lathe(ch2, x, 0, [(-2.0, 1.55), (-1.7, 1.85), (3.2, 1.85), (3.5, 1.6)])  # breech sleeve
        lathe("Hardware", x, 0, [(3.4, 1.25), (11.6, 1.2)])
        for y in (4.2, 4.95, 5.7):
            band(x, 0, y, 1.55, "Hardware", 0.45)
        lathe("Accent", x, 0, [(6.7, 1.35), (6.95, 1.6), (9.5, 1.6), (9.75, 1.35)])  # sleeve off a third machine
        band(x, 0, 6.5, 1.65, "Ivory")
        band(x, 0, 9.5, 1.65, "Ivory")
        tube(p, ch, [(11.4, 0.95), (11.4, 1.45), (11.9, 1.5), (14.3, 2.08), (14.55, 2.08), (14.55, 1.7), (12.0, 1.1)], 32, Matrix.Translation((x, 0, 0)))
        tube(p, "Ivory", [(14.4, 1.6), (14.4, 2.1), (14.55, 2.18), (14.95, 2.1), (15.0, 1.95), (15.0, 1.6)], 32, Matrix.Translation((x, 0, 0)))
        tube(p, "Hardware", [(14.9, 1.62), (11.9, 1.05), (11.9, 0.95), (14.9, 1.5)], 24, Matrix.Translation((x, 0, 0)))
        band(x, 0, 11.0, 1.65, "Ivory", 0.65)
        for i in range(6):
            a = TAU * i / 6 + 0.4
            e = Vector((math.cos(a), 0, math.sin(a)))
            p.bolt(face_(Vector((x, 11.32, 0)) + e * 1.72, Y, e.cross(Vector((0, 1, 0))), e), 0, 0, 0, 0.2, "Detail")
            p.bolt(face_(Vector((x, -0.9 + (i % 2) * 3.2, 0)) + e * 1.8, Y, e.cross(Vector((0, 1, 0))), e), 0, 0, 0, 0.24, "Detail")
    # ---- front yoke: a bare steel bridge that makes the two barrels one gun
    adapter(p, frame((CX, 10.2, 0), X, Z), 7.6, 1.6, 0.55, 0.5, 0.25, (4, 2))
    # ---- short heavy cradle under the barrels, two cheeks cut from a crane
    for s in (1, -1):
        x = CX + s * 4.15
        f = face_((x - s * 0.25, 1.0, -2.0), Y, Z, (s, 0, 0))
        donor(p, "Accent", f, [(-4.2, -1.5), (3.0, -1.5), (5.2, -0.2), (5.2, 1.0), (3.4, 2.1), (-4.2, 2.1)], 0.65, holes=((-3.4, -0.8), (-3.4, 1.4)))
        flange(p, (x + s * 0.65, -0.2, -0.6), X, 0.5, 1.45, 0.5, 8)
        spun(p, "Primary" if s > 0 else "Secondary", (x + s * 0.7, -0.2, -0.6), (x + s * 1.2, -0.2, -0.6), [(0, 0.9), (0.6, 0.85), (1, 0.5)], 20)
        for y in (2.2, 4.6):
            p.bolt(face_((x + s * 0.42, y, -2.6), Y, Z, (s, 0, 0)), 0, 0, 0, 0.25, "Detail")
        p.piston((CX + s * 3.2, -1.2, -3.35), (CX + s * 3.0, 6.4, -2.45), 0.55, 0.34)  # recoil cylinder
        spun(p, "Ivory", (CX + s * 3.2, -0.2, -3.25), (CX + s * 3.15, 0.5, -3.18), [(0, 0.72), (0.5, 0.8), (1, 0.72)], 16)
    block("Hardware", CX - 3.9, CX + 3.9, -2.6, 4.2, -3.0, -1.5)
    block("Ivory", CX - 4.0, CX + 4.0, 5.3, 6.6, -2.7, -1.5, 0.25)
    for i in range(5):
        p.bolt(face_((CX - 2.8 + i * 1.4, 6.6, -2.1), X, Z, Y), 0, 0, 0, 0.2, "Detail")
    # ---- the receiver: dark machinery clad in donors
    block("Hardware", CX - 3.4, CX + 3.4, -13.0, -1.6, -2.7, 2.7, 0.5)
    for y in (-12.2, -10.8, -4.8, -3.4):
        block("Hardware", CX - 3.7, CX + 3.7, y, y + 0.7, -2.95, 2.95, 0.2)
    # outer side: orange engine cover with louvres behind, white door panel with a number in front
    x = CX + 3.55
    f = frame((x, -10.0, 0), Y, Z)
    donor(p, "Primary", f, box(-3.0, -2.6, 2.4, 2.6, 0.7), 0.55, holes=((-2.4, 1.9), (-2.4, -1.9)))
    for i in range(4):
        g = f @ Matrix.Translation((-1.5 + i * 0.85, 0, 0.5))
        p.slab("Hardware", g, box(-0.27, -1.8, 0.27, 1.8, 0.2), 0.14, 0.04)
        p.slab("Primary", g @ Matrix.Translation((0.16, 0, 0.06)) @ Matrix.Rotation(math.radians(-28), 4, "Y"), box(-0.27, -1.8, 0.2, 1.8, 0.15), 0.14, 0.04)
    f = frame((x + 0.1, -4.6, 0), Y, Z)
    donor(p, "Secondary", f, [(-2.3, -2.5), (2.0, -2.5), (2.8, -1.6), (2.8, 2.5), (-2.3, 2.5)], 0.6, holes=((-1.8, 1.9), (2.2, 1.9)))
    digits(f @ Matrix.Translation((-0.05, 0.15, 0.58)), "27", 2.6)
    adapter(p, frame((x + 0.5, -7.2, 0), Y, Z), 1.7, 4.4, 0.45, 0.4, 0.24, (2, 3))
    # inner side
    donor(p, "Accent", frame((CX - 3.35, -7.0, 0), (0, -1, 0), Z), box(-5.4, -2.5, 4.6, 2.5, 0.8), 0.5, 3, 7.0, 1.4, ((-4.6, 1.8), (3.8, -1.8)))
    # ---- back: a white tailgate on an orange plate, joined with bare steel
    back = face_((CX, -13.0, 0), X, Z, (0, -1, 0))
    donor(p, "Primary", back, box(-3.7, -3.0, 3.7, 3.0, 1.0), 0.5, holes=((-3.0, 2.3), (3.0, -2.3)))
    donor(p, "Secondary", back @ Matrix.Translation((0, 0, 0.45)), box(-2.7, -2.3, 2.7, 2.3, 0.7), 0.4, 3, 4.4, 1.3)
    adapter(p, back @ Matrix.Translation((0, 0, 0.9)), 5.0, 1.3, 0.32, 0.3, 0.22, (4, 2))
    for s in (1, -1):
        spring(p, (CX + s * 2.0, -13.6, -1.7), (CX + s * 2.0, -14.9, -1.7), 0.5, 4, 0.14)
        braid(p, [(CX + s * 2.2, -13.5, 1.6), (CX + s * 2.9, -14.7, 2.0), (CX + s * 3.6, -14.2, 0.4), (CX + s * 3.9, -12.6, -0.6)], 0.27, "Ivory", "Hardware")

    # ---- clips of big shells, above and below
    def shell_(x, z, nose, dy):
        lathe = lambda ch, x, z, prof, sides: p.loft(
            ch, F, [[(x + math.cos(TAU * i / sides) * r, y + dy, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof], True
        )
        lathe("Hardware", x, z, [(-12.0, 0.9), (-11.7, 1.02), (-11.4, 0.78)], 18)
        lathe("Ivory", x, z, [(-11.45, 0.93), (-11.2, 1.0), (-7.9, 1.0), (-7.0, 0.72), (-6.4, 0.72)], 20)
        lathe("Detail", x, z, [(-6.5, 0.82), (-6.35, 0.88), (-5.9, 0.88), (-5.8, 0.82)], 20)
        lathe(nose, x, z, [(-5.85, 0.82), (-4.4, 0.9), (-3.0, 0.74), (-1.6, 0.5), (-0.8, 0.3)], 20)
        lathe("Hardware", x, z, [(-0.95, 0.36), (-0.4, 0.14), (-0.3, 0.05)], 12)

    for s, ch, noses in ((1, "Accent", ("Primary", "Secondary", "Primary", "Primary")), (-1, "Primary", ("Secondary", "Accent", "Secondary", "Accent"))):
        zz = lambda a, c: (min(s * a, s * c), max(s * a, s * c))
        block(ch, CX - 4.2, CX + 4.2, -11.0, -2.6, *zz(2.9, 3.75), 0.6)  # tray
        for i in range(4):
            shell_(CX + (i - 1.5) * 2.05, s * 4.95, noses[i], 1.3 + (i % 2) * 0.5)
        for y in (-10.2, -6.0):  # the clip over the shells
            block("Ivory" if y < -8 else "Hardware", CX - 4.2, CX + 4.2, y, y + 0.9, *zz(5.55, 6.05), 0.2)
            for i in range(5):
                xx = CX + (i - 2) * 2.05
                block("Hardware", xx - 0.14, xx + 0.14, y + 0.15, y + 0.75, *zz(3.6, 5.65), 0.08)
                p.bolt(face_((xx, y + 0.45, s * 6.05), X, Y, (0, 0, s)), 0, 0, 0, 0.22, "Detail")
        adapter(p, face_((CX, -12.05, s * 3.9), X, Z, (0, -1, 0)), 8.2, 2.2, 0.45, 0.4, 0.25, (5, 2))  # end stop
    # ratchet straps round the receiver sides
    for s in (1, -1):
        strap(
            p,
            [(CX + s * 4.35, -8.6, -3.4), (CX + s * 4.55, -8.6, 0), (CX + s * 4.35, -8.6, 3.4)][:3] + [(CX + s * 3.9, -8.6, 3.7), (CX + s * 3.9, -8.6, -3.7)],
            Y,
            0.8,
            0.2,
        )
    ratchet(p, (CX + 4.75, -8.6, 0.3), Z, X, 0.8)
    # ---- the bearing at the mech side, on an adapter that never belonged to it
    lug(p, (-6.0, -5.0, 0), (-4.4, -5.0, 0), 2.4)
    flange(p, (-4.3, -5.0, 0), X, 1.3, 2.9, 0.65, 10)
    p.slab("Primary", face_((-4.0, -5.0, 0), Y, Z, X), box(-3.0, -2.5, 3.0, 2.5, 0.8), 0.8, 0.18)
    adapter(p, face_((-3.4, -5.0, 0), Y, Z, X), 7.2, 4.2, 0.5, 0.8, 0.3, (4, 3))
    for s in (1, -1):
        braid(p, [(-3.6, -1.2, s * 1.6), (-4.2, 0.8, s * 2.4), (-3.4, 2.4, s * 2.6), (-2.2, 3.0, s * 1.9)], 0.28, "Ivory", "Hardware")
    for ch, n, s in (("Primary", 40, 3), ("Secondary", 26, 5), ("Accent", 26, 8)):
        chips(p, n, s, ch, 0.8)

    def fold_in(src, dst):  # the game model takes five paints: one channel goes into another
        m = bpy.data.meshes.new("m")
        p.mesh[src].to_mesh(m)
        p.mesh[dst].from_mesh(m)
        bpy.data.meshes.remove(m)
        p.mesh[src].clear()

    fold_in("Gold", "Hardware")
    fold_in("Detail", "Ivory")
    b.shine = dict(**dict(MAT, Detail=(0.7, 0.55), Ivory=(0.7, 0.55)))

    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # Blender numbers a name that is still taken (Detail.001), and the game would take that mesh for a wheel.
    whole = b.finish

    def finish():
        objects, removed = whole()
        names = [re.sub(r"\.\d+$", "", o.name) for o in objects]
        for o in objects:
            o.name = o.data.name = "free"
        for o, name in zip(objects, names, strict=True):
            o.name = o.data.name = name
        return objects, removed

    b.finish = finish
    return b
