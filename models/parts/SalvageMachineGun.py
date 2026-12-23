"""SalvageMachineGun

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_salvage import MAT, SEG, V, adapter, donor, flange, ratchet, strap, twin_bracket

GRADE = "Salvage"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {"Primary": "#cf6a22", "Secondary": "#d6d2c4", "Accent": "#2f7f78", "Hardware": "#17181a", "Ivory": "#a0a6ab", "Detail": "#d9dde0", "Gold": "#3b3d44"}
MESHES = {
    "Detail": [("*", ("Ivory",))],
    "Primary": [("*", ("Primary",))],
    "Hardware": [("*", ("Hardware",))],
    "Accent": [("*", ("Accent",))],
    "Secondary": [("*", ("Secondary",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (4.155, 14.134, 4.109)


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
    _curve = curve
    b = Remake("SalvageMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main
    face_ = lambda o, t, u, e: frame(o, t, u) if Vector(t).cross(Vector(u)).dot(Vector(e)) > 0 else frame(o, -Vector(t), u)
    CX, BZ = 0.25, 0.55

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

    B = lambda y, a=0.0, r=0.0: V(CX + math.cos(a) * r, y, BZ + math.sin(a) * r)

    def lathe(ch, prof, sides=32, x=CX, z=BZ):
        y0, y1 = prof[0][0], prof[-1][0]
        spun(p, ch, V(x, y0, z), V(x, y1, z), [((y - y0) / (y1 - y0), r) for y, r in prof], sides)

    def block(ch, x0, x1, y0, y1, z0, z1, c=0.3):
        p.slab(
            ch, frame(((x0 + x1) / 2, (y0 + y1) / 2, z0), X, Y), box(-(x1 - x0) / 2, -(y1 - y0) / 2, (x1 - x0) / 2, (y1 - y0) / 2, c), z1 - z0, min(0.14, c / 2)
        )

    def ringy(ch, y0, y1, r0, r1, c=0.12, sides=36):
        tube(p, ch, [(y0, r0), (y0, r1 - c), (y0 + c, r1), (y1 - c, r1), (y1, r1 - c), (y1, r0)], sides, Matrix.Translation((CX, 0, BZ)))

    # ---- six thin barrels from two guns: bare steel and dark, in turn
    for i in range(6):
        a = TAU * i / 6 + math.pi / 6
        q = B(0, a, 1.35)
        ch = "Ivory" if i % 2 == 0 else "Hardware"
        lathe(ch, [(-1.5, 0.46), (12.9, 0.41)], 14, q.x, q.z)
        lathe("Hardware" if ch == "Ivory" else "Ivory", [(12.7, 0.46), (12.85, 0.56), (13.7, 0.56), (13.9, 0.42)], 14, q.x, q.z)
        lathe("Hardware", [(13.88, 0.27), (13.96, 0.26)], 10, q.x, q.z)
    lathe("Hardware", [(-1.5, 0.7), (12.4, 0.7)], 16)
    for i, ch in ((0, "Primary"), (1, "Secondary"), (2, "Accent")):  # replacement barrels: each spliced with a sleeve in the paint of its gun
        q = B(0, TAU * 2 * i / 6 + math.pi / 6, 1.35)
        lathe(ch, [(1.6, 0.5), (1.8, 0.66), (4.2, 0.66), (4.4, 0.5)], 16, q.x, q.z)
        for y in (2.0, 3.9):
            lathe("Ivory", [(y, 0.66), (y + 0.06, 0.76), (y + 0.3, 0.76), (y + 0.36, 0.66)], 14, q.x, q.z)
    # a ratchet strap holds the bundle where one disc was lost
    strap(p, [B(8.2, TAU * i / 18, 1.9) for i in range(18)], Y, 0.8, 0.18, "Hardware")
    for i in range(6):
        a = TAU * i / 6 + math.pi / 6
        lathe("Hardware", [(7.7, 0.55), (8.7, 0.55)], 12, B(0, a, 1.35).x, B(0, a, 1.35).z)
    ratchet(p, B(8.2, 0.85, 1.98), (-math.sin(0.85), 0, math.cos(0.85)), (math.cos(0.85), 0, math.sin(0.85)), 0.62)
    # two holding discs off two machines: orange and white, each on a dark hub with new bolts
    for y, ch, ch2, r in ((5.2, "Secondary", "Accent", 2.25), (11.3, "Primary", "Secondary", 2.35)):
        ringy(ch, y - 0.45, y + 0.45, 0.6, r, 0.2)
        ringy("Hardware", y - 0.6, y + 0.6, 0.5, 1.0)
        ringy("Hardware", y - 0.12, y + 0.12, r - 0.2, r + 0.1, 0.05)
        for i in range(6):
            a = TAU * i / 6
            e = V(math.cos(a), 0, math.sin(a))
            for s in (1, -1):
                p.bolt(frame(B(y + s * 0.42, a, 1.82), e, V(0, s, 0).cross(e) * -1), 0, 0, 0, 0.2, "Detail")
    # the spin housing: a sea green collar on a bolted flange
    lathe("Accent", [(-1.6, 2.05), (-1.3, 2.3), (0.7, 2.3), (1.2, 1.95)])
    ringy("Hardware", -0.75, -0.4, 2.0, 2.42)
    ringy("Hardware", 0.2, 0.55, 2.0, 2.42)
    flange(p, B(-1.85), Y, 1.4, 2.55, 0.5, 8)
    # ---- slim receiver: dark core, plates off other machines
    block("Hardware", -1.75, 2.0, -12.4, -2.0, -1.2, 2.5, 0.5)
    # outer side: an orange cover with slots at the back, a white door skin with its number in front
    f = frame((2.0, -9.9, 0.65), Y, Z)
    donor(p, "Primary", f, box(-2.7, -1.85, 2.3, 1.85, 0.5), 0.45, holes=((-2.15, 1.3), (-2.15, -1.3), (1.75, -1.3)))
    for i in range(4):
        g = f @ Matrix.Translation((-1.3 + i * 0.68, 0, 0.4))
        p.slab("Hardware", g, box(-0.2, -1.15, 0.2, 1.15, 0.15), 0.12, 0.03)
        p.slab("Primary", g @ Matrix.Translation((0.12, 0, 0.05)) @ Matrix.Rotation(math.radians(-28), 4, "Y"), box(-0.2, -1.15, 0.14, 1.15, 0.1), 0.12, 0.03)
    f = frame((2.15, -4.4, 0.65), Y, Z)
    donor(p, "Secondary", f, [(-2.3, -1.85), (1.5, -1.85), (2.3, -1.0), (2.3, 1.85), (-2.3, 1.85)], 0.45, holes=((-1.85, 1.35), (1.8, 1.35)))
    digits(f @ Matrix.Translation((-0.85, 0.72, 0.43)), "64", 1.8)
    adapter(p, frame((2.45, -6.95, 0.65), Y, Z), 1.0, 3.2, 0.34, 0.22, 0.17, (2, 3))
    # inner side
    donor(p, "Accent", frame((-1.75, -9.6, 0.65), (0, -1, 0), Z), box(-2.5, -1.8, 2.8, 1.8, 0.5), 0.42, 3, 3.6, 0.9, ((-2.0, 1.3), (2.3, -1.3)))
    donor(p, "Secondary", frame((-1.75, -4.4, 0.65), (0, -1, 0), Z), box(-2.3, -1.8, 2.3, 1.8, 0.4), 0.42, holes=((-1.8, 1.3), (1.7, -1.3)))
    # top: a green ribbed lid, an orange feed cover, a steel joint between
    donor(p, "Accent", frame((0.1, -9.7, 2.5), X, Y), box(-1.8, -2.5, 1.8, 2.3, 0.5), 0.45, 4, 2.6, 0.95, ((-1.35, -2.0), (1.35, 1.8)))
    donor(p, "Primary", frame((0.1, -4.5, 2.5), X, Y), box(-1.8, -2.1, 1.8, 2.3, 0.5), 0.55, holes=((-1.3, -1.6), (1.3, -1.6), (1.3, 1.8)))
    adapter(p, frame((0.1, -6.85, 2.9), X, Y), 3.2, 1.1, 0.32, 0.25, 0.18, (3, 2))
    # belly plate and the collar at the front of the receiver
    donor(p, "Secondary", frame((0.1, -9.6, -1.2), X, (0, -1, 0)), box(-1.8, -2.6, 1.8, 2.6, 0.5), 0.4, holes=((-1.3, -2.0), (1.3, 2.0)))
    adapter(p, face_((CX, -2.05, BZ), X, Z, Y), 4.8, 4.6, 0.4, 1.0, 0.22, (3, 3))
    # back: a tailgate with a flange and two grips off a tractor
    adapter(p, face_((0.1, -12.35, 0.65), X, Z, (0, -1, 0)), 4.3, 4.2, 0.4, 0.8, 0.22, (3, 3))
    donor(p, "Primary", face_((0.1, -12.7, 0.65), X, Z, (0, -1, 0)), box(-1.5, -1.6, 1.5, 1.6, 0.5), 0.35)
    flange(p, (0.1, -13.15, 0.65), Y, 0.4, 1.15, 0.35, 6)
    for s in (1, -1):
        pipe(p, "Ivory", [(0.1 + s * 1.3, -12.8, 1.6), (0.1 + s * 1.5, -13.75, 1.3), (0.1 + s * 1.5, -13.75, -0.2), (0.1 + s * 1.3, -12.8, -0.5)], 0.24, 10, 3)
        spun(p, "Hardware", (0.1 + s * 1.5, -13.75, 1.0), (0.1 + s * 1.5, -13.75, 0.1), [(0, 0.28), (0.15, 0.38), (0.85, 0.38), (1, 0.28)], 12)
    # ---- ammunition: a drum from an old machine under the receiver, its face to the outer side
    DY, DZ = -7.6, -1.95

    def drum(ch, prof, sides=36):
        x0, x1 = prof[0][0], prof[-1][0]
        spun(p, ch, V(x0, DY, DZ), V(x1, DY, DZ), [((x - x0) / (x1 - x0), r * 1.1) for x, r in prof], sides)

    drum("Hardware", [(-2.1, 1.5), (3.0, 1.5)], 24)
    drum("Primary", [(-2.4, 1.45), (-2.15, 1.8), (-1.2, 1.8), (-1.0, 1.65)])
    drum("Secondary", [(-0.7, 1.65), (-0.5, 1.82), (1.3, 1.82), (1.5, 1.65)])
    drum("Accent", [(1.8, 1.65), (2.0, 1.8), (2.9, 1.8), (3.2, 1.45)])
    drum("Ivory", [(3.15, 1.0), (3.45, 0.9)], 24)
    drum("Hardware", [(3.4, 0.4), (3.75, 0.35)], 10)
    for i in range(6):
        a = TAU * i / 6 + 0.3
        p.bolt(
            face_((3.42 if i % 2 else 3.2, DY + math.cos(a) * (0.68 if i % 2 else 1.22), DZ + math.sin(a) * (0.68 if i % 2 else 1.22)), Y, Z, X),
            0,
            0,
            0,
            0.18,
            "Detail",
        )
    strap(
        p,
        [(0.4, DY + math.cos(a) * 2.08, DZ + math.sin(a) * 2.08) for a in [math.radians(180 + 22.5 * i) for i in range(9)]]
        + [(0.4, DY + 2.08, -0.9), (0.4, DY - 2.08, -0.9)],
        X,
        0.75,
        0.15,
        "Hardware",
    )
    ratchet(p, (0.4, DY + math.cos(3.6) * 2.14, DZ + math.sin(3.6) * 2.14), (0, -math.sin(3.6), math.cos(3.6)), (0, math.cos(3.6), math.sin(3.6)), 0.5)
    for s in (1, -1):
        twin_bracket(p, (2.3, DY + s * 2.6, -0.9), (2.6, DY + s * 1.35, -2.7), 0.32, X, 0.18, "Ivory", "Accent" if s > 0 else "Primary")
    # ---- the belt: shells in dark links, out of the drum, round and into a feed port on the outer side
    path = _curve(
        [V(2.55, DY + 1.3, -3.0), V(2.9, DY + 3.0, -3.3), V(3.2, DY + 4.5, -2.55), V(3.2, DY + 5.1, -1.3), V(3.0, DY + 5.0, 0.0), V(2.6, DY + 4.7, 0.5)], 10
    )
    L = [0]
    for a, c in zip(path, path[1:]):
        L.append(L[-1] + (c - a).length)
    n = int(L[-1] / 0.66)
    for k in range(n + 1):
        s = k / n * L[-1]
        i = max(j for j in range(len(path) - 1) if L[j] <= s + 1e-6)
        c = path[i].lerp(path[i + 1], (s - L[i]) / max(L[i + 1] - L[i], 1e-6))
        t = (path[i + 1] - path[i]).normalized()
        d = V(1, 0, 0)
        d = (d - t * d.dot(t)).normalized()
        w = t.cross(d).normalized()
        if w.y < 0:
            w = -w
        # a shell lies across the belt, in y and z, its tip to the muzzle
        ax = V(0, t.z, -t.y).normalized()
        if ax.y + ax.z * 0.2 < 0:
            ax = -ax
        u = V(1, 0, 0)
        spun(p, "Ivory", c - u * 0.62, c + u * 0.38, [(0, 0.25), (0.12, 0.3), (0.95, 0.3), (1, 0.26)], 12)
        spun(p, "Primary", c + u * 0.36, c + u * 0.92, [(0, 0.26), (0.35, 0.24), (1, 0.05)], 12)
        p.bent("Hardware", [c - t * 0.36 - u * 0.12, c + t * 0.36 - u * 0.12], [0.3, 0.3], 0.66, u)
    block("Hardware", 1.9, 3.3, -3.4, -1.9, 0.1, 1.5, 0.25)
    adapter(p, frame((3.25, -2.65, 0.8), Y, Z), 1.6, 1.5, 0.3, 0.25, 0.15, (2, 2))
    # ---- straps, hoses and lifting eye
    for y, lv in ((-11.7, 1), (-2.7, -1)):
        if lv > 0:
            strap(
                p,
                [(-2.35, y, -1.0), (-2.35, y, 2.4), (-1.6, y, 3.3), (1.9, y, 3.3), (2.75, y, 2.4), (2.75, y, -1.0), (1.9, y, -1.85), (-1.6, y, -1.85)],
                Y,
                0.6,
                0.16,
                "Hardware",
            )
            ratchet(p, (2.8, y, 0.9), Z, X, 0.55)
    for s, ch in ((1, "Primary"), (-1, "Accent")):
        braid(p, [(0.1 + s * 1.0, -8.6, 3.0), (0.1 + s * 1.5, -6.0, 3.75), (0.1 + s * 1.4, -3.0, 3.5), (0.1 + s * 0.9, -1.6, 2.6)], 0.2, "Ivory", "Hardware")
    p.loop("Ivory", [(0.1, -10.8 + math.cos(TAU * i / 14) * 0.42, 3.25 + math.sin(TAU * i / 14) * 0.42) for i in range(14)], 0.14, 8)
    # ---- the bearing at the mech side
    lug(p, (-3.6, -8.0, 0.4), (-2.8, -8.0, 0.4), 1.75)
    flange(p, (-2.6, -8.0, 0.4), X, 1.0, 2.15, 0.45, 8)
    adapter(p, face_((-2.3, -8.0, 0.4), Y, Z, X), 4.6, 3.8, 0.45, 0.8, 0.2, (3, 2))
    for ch, n, s in (("Primary", 22, 3), ("Secondary", 14, 5), ("Accent", 14, 8)):
        chips(p, n, s, ch, 0.55)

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
