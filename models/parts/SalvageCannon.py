"""SalvageCannon

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_salvage import MAT, V, adapter, donor, flange, ratchet, strap, twin_bracket

GRADE = "Salvage"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {"Primary": "#cf6a22", "Secondary": "#d6d2c4", "Accent": "#2f7f78", "Hardware": "#17181a", "Ivory": "#a0a6ab", "Detail": "#d9dde0", "Gold": "#3b3d44"}
MESHES = {
    "Detail": [("*", ("Ivory",))],
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent",))],
    "Secondary": [("*", ("Secondary",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (5.887, 18.254, 6.005)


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
    b = Remake("SalvageCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    face_ = lambda o, t, u, e: frame(o, t, u) if Vector(t).cross(Vector(u)).dot(Vector(e)) > 0 else frame(o, -Vector(t), u)
    CX, BZ = 0.7, 0.5
    B = lambda y, dx=0.0, dz=0.0: V(CX + dx, y, BZ + dz)

    def lathe(ch, prof, sides=44, dx=0.0, dz=0.0):
        y0, y1 = prof[0][0], prof[-1][0]
        spun(p, ch, B(y0, dx, dz), B(y1, dx, dz), [((y - y0) / (y1 - y0), r) for y, r in prof], sides)

    def block(ch, x0, x1, y0, y1, z0, z1, c=0.4):
        p.slab(
            ch, frame(((x0 + x1) / 2, (y0 + y1) / 2, z0), X, Y), box(-(x1 - x0) / 2, -(y1 - y0) / 2, (x1 - x0) / 2, (y1 - y0) / 2, c), z1 - z0, min(0.18, c / 2)
        )

    # ---- one thick barrel out of three donor tubes, joined by bolted flanges
    lathe("Secondary", [(-3.4, 2.35), (-3.1, 2.65), (2.6, 2.65), (3.0, 2.35)])  # root jacket: truck white
    lathe("Primary", [(3.2, 1.55), (3.5, 1.75), (8.8, 1.75), (9.2, 1.5)])  # middle: machine orange
    lathe("Accent", [(9.3, 1.45), (9.6, 1.62), (13.8, 1.5), (14.2, 1.35)])  # front: sea green
    flange(p, B(3.1), Y, 1.6, 2.85, 0.65, 8)
    flange(p, B(9.25), Y, 1.3, 2.25, 0.55, 8)
    for y, r in ((-2.4, 2.7), (0.9, 2.7), (6.0, 1.8), (12.0, 1.58)):
        tube(
            p,
            "Hardware",
            [(y, r - 0.3), (y, r + 0.06), (y + 0.1, r + 0.16), (y + 0.36, r + 0.16), (y + 0.46, r + 0.06), (y + 0.46, r - 0.3)],
            28,
            Matrix.Translation((CX, 0, BZ)),
        )
    # ---- muzzle brake: cut off another gun, two thick rings and two bridges, ports open to both sides
    flange(p, B(14.1), Y, 1.3, 2.35, 0.6, 10)
    lathe("Hardware", [(14.2, 1.3), (17.6, 1.3)], 32)
    for y0, y1, r in ((14.65, 15.55, 2.9), (16.65, 17.95, 3.05)):
        tube(p, "Primary", [(y0, 1.2), (y0, r - 0.2), (y0 + 0.2, r), (y1 - 0.2, r), (y1, r - 0.2), (y1, 1.2)], 44, Matrix.Translation((CX, 0, BZ)))
    for s in (1, -1):
        p.slab("Primary", frame(B(16.1, 0, s * 2.15 - 0.35), X, Y), box(-1.45, -0.7, 1.45, 0.7, 0.15), 0.7, 0.1)
        adapter(p, face_(B(16.3, 0, s * 2.5), Y, X, (0, 0, s)), 3.0, 1.9, 0.3, 0.3, 0.2, (2, 2))
    tube(p, "Ivory", [(17.8, 1.3), (17.8, 2.1), (17.92, 2.3), (18.0, 2.1), (18.0, 1.3)], 36, Matrix.Translation((CX, 0, BZ)))
    lathe("Hardware", [(17.55, 1.28), (17.7, 1.28)], 28)
    # ---- two recoil cylinders from two machines, beside the barrel, held by split yokes
    RX, RZ = 3.6, -2.3
    for s, ch in ((1, "Accent"), (-1, "Primary")):
        lathe("Hardware", [(-3.6, 0.7), (-3.2, 1.2), (-2.4, 1.2)], 24, s * RX, RZ)
        lathe(ch, [(-2.5, 0.9), (-2.2, 1.12), (4.4, 1.12), (4.7, 0.9)], 28, s * RX, RZ)
        for y in (-1.3, 3.5):
            lathe("Hardware", [(y, 1.15), (y + 0.1, 1.3), (y + 0.55, 1.3), (y + 0.65, 1.15)], 28, s * RX, RZ)
        lathe("Ivory", [(4.7, 0.85), (5.4, 0.85), (5.55, 0.68)], 20, s * RX, RZ)
        lathe("Detail", [(5.4, 0.55), (10.9, 0.55)], 18, s * RX, RZ)
        lathe("Hardware", [(10.6, 0.75), (10.8, 0.95), (11.7, 0.95), (11.9, 0.75)], 18, s * RX, RZ)
        for y in (11.25,):
            spun(p, "Detail", B(y, s * (RX + 0.8), RZ), B(y, s * (RX + 1.25), RZ), [(0, 0.5), (0.6, 0.46), (1, 0.26)], 6)
        braid(p, [B(-3.0, s * RX, RZ + 0.9), B(-3.6, s * (RX + 0.2), RZ + 2.2), B(-4.6, s * 2.6, 1.9)], 0.28, "Ivory", "Hardware")
    # yoke at the rod ends and a cradle under the jacket
    flange(p, B(11.25), Y, 1.6, 2.35, 0.7, 10)
    for s in (1, -1):
        p.bent("Ivory", [B(11.25, s * 1.6, -1.3), B(11.25, s * RX, RZ)], [1.0, 1.0], 0.6, Y)
    block("Accent", CX - 2.6, CX + 2.6, -3.0, 2.4, -4.2, -2.4, 0.5)
    block("Hardware", CX - 2.0, CX + 2.0, -3.6, 8.4, -2.9, -1.6, 0.3)
    for s in (1, -1):
        twin_bracket(p, (CX + s * 1.5, -3.6, -4.3), (CX + s * 1.0, 8.0, -2.0), 0.5, X, 0.25, "Ivory", "Secondary")
        for y in (-2.1, -0.3, 1.5):
            p.bolt(face_((CX + s * 2.6, y, -3.3), Y, Z, (s, 0, 0)), 0, 0, 0, 0.24, "Detail")
    adapter(p, frame((CX, -0.3, -4.2), X, (0, -1, 0)), 3.8, 3.6, 0.4, 0.5, 0.26, (3, 3))
    strap(
        p,
        [B(-0.6, math.cos(a) * 2.82, math.sin(a) * 2.82) for a in [math.radians(-30 + 30 * i) for i in range(9)]]
        + [B(-0.6, -2.7, -3.0), B(-0.6, -2.0, -4.75), B(-0.6, 2.0, -4.75), B(-0.6, 2.7, -3.0)],
        Y,
        0.85,
        0.18,
        "Hardware",
    )
    ratchet(p, B(-0.6, math.cos(1.1) * 2.9, math.sin(1.1) * 2.9), (-math.sin(1.1), 0, math.cos(1.1)), (math.cos(1.1), 0, math.sin(1.1)), 0.85)
    # ---- receiver: dark machinery, clad in plates off other machines
    block("Hardware", -2.3, 3.7, -16.6, -3.4, -4.3, 4.0, 0.7)
    # outer side: orange engine cover with louvres behind, white truck door in front
    f = frame((3.7, -12.6, 0), Y, Z)
    donor(p, "Primary", f, box(-4.0, -4.0, 3.5, 3.5, 0.9), 0.6, holes=((-3.3, 2.7), (-3.3, -3.2), (2.9, -3.2)))
    for i in range(5):
        g = f @ Matrix.Translation((-2.3 + i * 0.95, -0.2, 0.55))
        p.slab("Hardware", g, box(-0.3, -2.4, 0.3, 2.4, 0.2), 0.14, 0.04)
        p.slab("Primary", g @ Matrix.Translation((0.18, 0, 0.06)) @ Matrix.Rotation(math.radians(-28), 4, "Y"), box(-0.3, -2.4, 0.22, 2.4, 0.15), 0.14, 0.04)
    f = frame((3.85, -6.45, -0.1), Y, Z)
    donor(p, "Secondary", f, [(-2.4, -4.0), (1.6, -4.0), (2.6, -2.8), (2.6, 3.6), (-2.4, 3.6)], 0.6, holes=((-1.85, 3.0), (2.0, 3.0)))
    k = b.node("keep")  # the 29 from plain whole bars, kept from the triangle cut
    g = f @ Matrix.Translation((-0.1, -0.2, 0.58))
    with k.readable(g):
        for x, segs in ((-1.58, "abged"), (0.18, "abfgcd")):
            bars = dict(
                a=(0, 0.91, 1.4, 1.3),
                g=(0, -0.195, 1.4, 0.195),
                d=(0, -1.3, 1.4, -0.91),
                f=(0, 0.195, 0.39, 0.91),
                b=(1.01, 0.195, 1.4, 0.91),
                e=(0, -0.91, 0.39, -0.195),
                c=(1.01, -0.91, 1.4, -0.195),
            )
            for c in segs:
                x0, y0, x1, y1 = bars[c]
                k.slab("Hardware", g, box(x + x0, y0, x + x1, y1, 0.03), 0.2, 0.03)
    adapter(p, frame((4.3, -9.2, -0.1), Y, Z), 1.4, 5.0, 0.42, 0.35, 0.22, (2, 4))
    # inner side
    donor(p, "Accent", frame((-2.3, -13.2, 0), (0, -1, 0), Z), box(-3.2, -3.8, 3.3, 3.5, 0.8), 0.55, 3, 4.6, 1.5, ((-2.6, 2.3), (2.7, -2.4)))
    donor(p, "Secondary", frame((-2.3, -6.6, 0), (0, -1, 0), Z), box(-3.2, -3.8, 3.0, 3.5, 0.6), 0.5, holes=((-2.5, 2.3), (2.3, -2.4)))
    # top: a sea green ribbed guard at the back, an orange hood panel in front, steel between
    donor(p, "Accent", frame((0.7, -13.0, 4.0), X, Y), box(-3.3, -3.6, 3.3, 3.3, 0.9), 0.55, 4, 4.8, 1.35, ((-2.7, -2.9), (2.7, 2.6)))
    donor(p, "Primary", frame((0.7, -6.6, 4.0), X, Y), box(-3.1, -2.7, 3.1, 3.0, 0.7), 0.6, holes=((-2.4, -2.0), (2.4, -2.0), (2.4, 2.3)))
    adapter(p, frame((0.7, -9.5, 4.5), X, Y), 5.6, 1.7, 0.4, 0.4, 0.28, (3, 2))
    # belly: a white sump guard and an orange one
    donor(p, "Secondary", frame((0.7, -13.0, -4.3), X, (0, -1, 0)), box(-3.3, -3.5, 3.3, 3.5, 0.9), 0.55, 4, 4.8, 1.3, ((-2.7, -2.8), (2.7, 2.8)))
    donor(p, "Primary", frame((0.7, -6.4, -4.3), X, (0, -1, 0)), box(-3.0, -2.9, 3.0, 2.9, 0.6), 0.6, holes=((-2.3, -2.2), (2.3, 2.2)))
    adapter(p, frame((0.7, -9.6, -4.85), X, (0, -1, 0)), 5.6, 1.7, 0.4, 0.4, 0.28, (3, 2))
    # the collar where the barrel enters
    adapter(
        p, frame((CX, -3.45, 0.25), X, Z) if face_((0, 0, 0), X, Z, Y).col[0][0] > 0 else face_((CX, -3.45, 0.25), X, Z, Y), 7.6, 7.6, 0.55, 1.6, 0.34, (3, 3)
    )
    flange(p, B(-2.75), Y, 2.3, 3.35, 0.6, 10)
    # breech at the back: a white tailgate, a sea green breech block and its lever
    adapter(p, face_((0.7, -16.55, 0.1), X, Z, (0, -1, 0)), 6.4, 6.8, 0.45, 1.2, 0.32, (3, 3))
    donor(p, "Secondary", face_((0.7, -16.9, 0.1), X, Z, (0, -1, 0)), box(-2.4, -2.7, 2.4, 2.7, 0.8), 0.45, holes=((-1.8, 2.0), (1.8, -2.0)))
    flange(p, (0.7, -17.45, 0.1), Y, 0.8, 1.9, 0.45, 8)
    spun(p, "Accent", (0.7, -17.2, 0.1), (0.7, -18.0, 0.1), [(0, 1.15), (0.7, 1.15), (1, 0.7)], 24)
    p.bent("Ivory", [(0.7, -17.75, 0.1), (2.2, -17.75, -1.3), (3.0, -17.7, -2.7)], [0.7, 0.55, 0.5], 0.35, Y)
    spun(p, "Primary", (2.7, -17.7, -2.7), (4.2, -17.7, -2.7), [(0, 0.35), (0.2, 0.55), (0.9, 0.55), (1, 0.35)], 16)
    # straps round the receiver
    for y, lv in ((-15.2, 1), (-3.7, -1)):
        strap(
            p,
            [(-3.1, y, -3.6), (-3.1, y, 3.3), (-2.2, y, 4.9), (3.9, y, 4.9), (5.0, y, 3.4), (5.0, y, -3.8), (3.9, y, -5.2), (-2.2, y, -5.2)],
            Y,
            0.8,
            0.2,
            "Hardware",
        )
        ratchet(p, (5.1, y, 1.2 * lv), Z, X, 0.8)
    for s, ch in ((1, "Primary"), (-1, "Accent")):
        braid(p, [(CX + s * 1.6, -11.6, 4.7), (CX + s * 2.3, -8.6, 5.65), (CX + s * 2.2, -5.0, 5.4), (CX + s * 1.6, -3.3, 3.8)], 0.3, "Ivory", "Hardware")
    for s in (1, -1):  # lifting eyes, bolted to the top guard
        p.loop("Ivory", [(0.7 + s * 2.0, -15.4 + math.cos(TAU * i / 16) * 0.6, 5.15 + math.sin(TAU * i / 16) * 0.6) for i in range(16)], 0.2, 8)
    # ---- the bearing at the mech side
    lug(p, (-5.6, -9.6, 0), (-4.1, -9.6, 0), 2.6)
    flange(p, (-3.9, -9.6, 0), X, 1.5, 3.1, 0.6, 10)
    adapter(p, face_((-3.5, -9.6, 0), Y, Z, X), 6.8, 6.0, 0.7, 1.2, 0.3, (4, 3))
    for y in (-13.6, -5.6):
        braid(p, [(-4.0, y, 1.4), (-3.9, y, 3.0), (-3.0, y, 3.6), (-1.6, y, 4.2)], 0.25, "Ivory", "Hardware")
    for ch, n, s in (("Primary", 26, 3), ("Secondary", 18, 5), ("Accent", 18, 8)):
        chips(p, n, s, ch, 0.8)

    def fold_in(src, dst):  # the game model takes five paints: the new bolts go with the bare steel
        m = bpy.data.meshes.new("m")
        p.mesh[src].to_mesh(m)
        p.mesh[dst].from_mesh(m)
        bpy.data.meshes.remove(m)
        p.mesh[src].clear()

    fold_in("Detail", "Ivory")
    b.shine = dict(**MAT)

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
