"""SalvageBlade

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_salvage import MAT, SEG, adapter, donor, flange, ratchet, strap, twin_bracket

GRADE = "Salvage"
PAINTS = {"Primary": "#cf6a22", "Secondary": "#d6d2c4", "Accent": "#2f7f78", "Hardware": "#17181a", "Ivory": "#868c90", "Detail": "#b9bfc4", "Gold": "#3b3d44"}
MESHES = {
    "Detail": [("*", ("Detail",))],
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (2.155, 22.117, 6.234)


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
    b = Remake("SalvageBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main
    face_ = lambda o, t, u, e: frame(o, t, u) if Vector(t).cross(Vector(u)).dot(Vector(e)) > 0 else frame(o, -Vector(t), u)

    def solid_digits(q, f, text, h, ch):
        """A number from plain unbroken bars, for a keep node: it stays whole in the plain model."""
        w = h * 0.6
        t = h * 0.16
        x = -(len(text) * (w + t * 1.6) - t * 1.6) / 2
        P = dict(
            a=(0, h / 2 - t, w, h / 2),
            g=(0, -t / 2, w, t / 2),
            d=(0, -h / 2, w, -h / 2 + t),
            b=(w - t, 0, w, h / 2),
            c=(w - t, -h / 2, w, 0),
            e=(0, -h / 2, t, 0),
            f=(0, 0, t, h / 2),
        )
        for c in text:
            s = SEG[c]
            bars = [P[k] for k in "agd" if k in s]
            for up, low, x0 in (("b", "c", w - t), ("f", "e", 0)):
                if up in s and low in s:
                    bars.append((x0, -h / 2, x0 + t, h / 2))
                else:
                    bars += [P[k] for k in (up, low) if k in s]
            for i, (x0, y0, x1, y1) in enumerate(bars):
                q.slab(ch, f @ Matrix.Translation((0, 0, -0.08)), box(x + x0, y0, x + x1, y1), 0.36 if i < 3 else 0.33, 0.04)
            x += w + t * 1.6

    keep = b.node("keep")

    def side(s, y, z, x):
        return frame((s * x, y, z), (0, s, 0), Z)  # a frame on one flank, looking out

    def mid(ch, pts, th, ch_=0.14):
        p.slab(ch, frame((-th / 2, 0, 0), Y, Z), pts, th, ch_)

    def block(ch, x0, x1, y0, y1, z0, z1, c=0.3):
        p.slab(
            ch, frame(((x0 + x1) / 2, (y0 + y1) / 2, z0), X, Y), box(-(x1 - x0) / 2, -(y1 - y0) / 2, (x1 - x0) / 2, (y1 - y0) / 2, c), z1 - z0, min(0.16, c / 2)
        )

    # ---- one long cutting edge of bare new steel: (y, edge, top of the bevel)
    EDGE = [
        (-14.0, -2.5, -0.6),
        (-9.0, -2.9, -0.8),
        (-2.0, -3.4, -1.2),
        (4.0, -4.3, -1.9),
        (10.0, -5.5, -2.8),
        (14.5, -5.7, -2.8),
        (17.8, -4.5, -1.5),
        (20.2, -1.8, 0.7),
        (22.0, 3.5, 3.9),
    ]
    p.loft("Detail", F, [[(0.62, y, t), (0.07, y, e), (-0.07, y, e), (-0.62, y, t), (-0.3, y, t + 0.3), (0.3, y, t + 0.3)] for y, e, t in EDGE], True)
    top = lambda y: next(t0 + (t1 - t0) * (y - y0) / (y1 - y0) for (y0, _, t0), (y1, _, t1) in zip(EDGE, EDGE[1:]) if y0 <= y <= y1) + 0.12

    def under(y0, y1):
        return [(y0, top(y0))] + [(y, t + 0.12) for y, e, t in EDGE if y0 < y < y1] + [(y1, top(y1))]

    # ---- the body: three plates cut from three machines, each a little different in thickness
    mid("Primary", under(-14.0, -2.1) + [(-2.1, 3.3), (-14.0, 3.3)], 1.25)
    mid("Secondary", under(-1.9, 10.4) + [(10.4, 3.5), (-1.9, 3.5)], 1.05)
    mid("Accent", under(10.6, 22.0) + [(18.6, 5.6), (15.0, 4.0), (10.6, 4.0)], 0.9)
    # a dark seam and a bare steel strip part the bevel from the painted plates
    p.bent("Hardware", [(0, y, t + 0.3) for y, e, t in EDGE], [1.45] * 8 + [0.7], 0.26, X)
    # ---- the thick back: a beam off a crane, doubled towards the root
    block("Accent", -1.05, 1.05, -14.5, 10.6, 3.05, 4.7, 0.35)
    block("Hardware", -0.7, 0.7, -14.0, 9.0, 4.6, 5.1, 0.2)
    block("Secondary", -1.15, 1.15, -13.6, -4.0, 4.9, 5.85, 0.35)
    mid("Primary", [(9.0, 3.3), (15.0, 3.5), (18.0, 4.9), (18.6, 5.9), (15.2, 5.4), (9.0, 5.0)], 1.7, 0.25)
    for y in (-12.4, -9.9, -7.4, -5.0):
        p.bolt(face_((0, y, 5.82), Y, X, Z), 0, 0, 0, 0.3, "Detail")
    for y in (-1.6, 0.9, 3.4, 5.9):
        for s in (1, -1):
            p.bolt(face_((s * 1.03, y, 3.9), Y, Z, (s, 0, 0)), 0, 0, 0, 0.27, "Detail")
    for y in (10.4, 12.6, 14.8):
        for s in (1, -1):
            p.bolt(face_((s * 0.84, y, 4.45), Y, Z, (s, 0, 0)), 0, 0, 0, 0.27, "Detail")
    for s in (1, -1):
        # pressed ribs and old holes of each donor
        donor(p, "Primary", side(s, -9.0, 1.2, 0.55), box(-2.8, -1.5, 2.8, 1.6, 0.5), 0.32, 3, 4.0, 0.85, ((-2.3, 1.0), (2.3, -1.0)))
        donor(p, "Secondary", side(s, 4.0, 0.8, 0.45), box(-3.7, -1.9, 3.7, 2.0, 0.5), 0.28, holes=((-3.0, -1.3), (3.0, -1.3), (-3.0, 1.4), (3.0, 1.4)))
        solid_digits(keep, side(s, 4.0, 0.8, 0.73), "38", 2.9, "Hardware")
        donor(
            p,
            "Accent",
            side(s, 13.6, 0.8, 0.4),
            [(-2.2, -2.3), (1.8, -2.0), (3.4, 1.4), (1.6, 1.9), (-2.2, 1.9)] if s > 0 else [(2.2, -2.3), (2.2, 1.9), (-1.6, 1.9), (-3.4, 1.4), (-1.8, -2.0)],
            0.26,
            holes=((-1.4, 0.9), (1.0, -0.6)),
        )
        # SIGNATURE adapter plates over both joins
        adapter(p, side(s, -2.0, 0.9, 0.62), 2.5, 4.2, 0.42, 0.5, 0.28, (2, 3))
        adapter(p, side(s, 9.8, 0.5, 0.52), 2.3, 5.0, 0.42, 0.5, 0.27, (2, 3))
        # doubled brackets that tie the plates to the back
        twin_bracket(p, (s * 0.95, -8.0, 2.3), (s * 0.95, -12.6, 4.2), 0.22, X, 0.26, "Ivory", "Primary")
        twin_bracket(p, (s * 0.8, 6.0, 2.6), (s * 0.8, 8.6, 4.0), 0.2, X, 0.23, "Ivory", "Secondary")
    # ratchet straps round the blade
    for y, hw, z0, z1, ch in ((-5.0, 1.15, -1.0, 6.15, 1), (7.6, 1.25, -2.7, 5.3, 0)):
        strap(p, [(-hw, y, z0), (hw, y, z0), (hw + 0.1, y, z1 - 1.0), (hw - 0.4, y, z1), (-hw + 0.4, y, z1), (-hw - 0.1, y, z1 - 1.0)], Y, 0.7, 0.18)
        for s in (1, -1):
            ratchet(p, (s * (hw + 0.2), y, 0.4 + ch), Z, (s, 0, 0), 0.55)
    # new bolts along the seam, a hydraulic ram and two hoses on the back
    for y in (-11.6, -9.2, -6.8, -0.4, 1.9, 4.2, 6.5, 12.0, 14.2, 16.4):
        z = top(y) + 0.95
        for s in (1, -1):
            p.bolt(face_((s * (0.63 if y < -2 else 0.53 if y < 10.4 else 0.46), y, z), Y, Z, (s, 0, 0)), 0, 0, 0, 0.25, "Detail")
    p.piston((0, -3.8, 5.55), (0, 8.8, 5.35), 0.45, 0.28)
    for y in (-3.8, 2.4, 8.8):
        spun(p, "Ivory", (-0.8, y, 5.35), (0.8, y, 5.35), [(0, 0.3), (0.1, 0.55), (0.9, 0.55), (1, 0.3)], 16)
        block("Hardware", -0.45, 0.45, y - 0.4, y + 0.4, 4.6, 5.4, 0.15)
    for s in (1, -1):
        braid(p, [(s * 0.9, -12.8, 5.2), (s * 1.5, -9.0, 4.6), (s * 1.45, -3.0, 4.5), (s * 1.3, 2.0, 2.9), (s * 0.75, 2.6, 2.4)], 0.24, "Ivory", "Hardware")
    # ---- the clamp at the root: a bearing flange and two jaws bolted through the plate
    flange(p, (0, -21.4, 0), Y, 1.0, 1.95, 0.8, 8)
    block("Hardware", -1.2, 1.2, -21.6, -13.2, -3.4, 3.6, 0.5)
    spun(p, "Hardware", (0, -21.9, 0), (0, -20.6, 0), [(0, 1.0), (0.2, 1.5), (1, 1.5)], 24)
    for s in (1, -1):
        donor(p, "Primary", side(s, -16.6, 1.9, 1.05), box(-3.9, -0.2, 3.9, 3.5, 1.0), 0.62, holes=((-3.0, 2.7), (3.0, 2.7)))
        donor(p, "Secondary", side(s, -16.6, -1.7, 1.05), box(-3.9, -3.2, 3.9, 0.2, 1.0), 0.62, holes=((-3.0, -2.4), (3.0, -2.4)))
        adapter(p, side(s, -15.4, 0.1, 1.45), 5.6, 2.5, 0.38, 0.6, 0.27, (4, 2))
        p.piston((s * 1.75, -20.4, -3.3), (s * 0.95, -10.6, 0.3), 0.42, 0.26)
        flange(p, (s * 1.7, -18.7, 2.0), X, 0.55, 1.4, 0.5, 8)
        spun(p, "Accent", (s * 1.7, -18.7, 2.0), (s * 2.05, -18.7, 2.0), [(0, 0.75), (0.6, 0.7), (1, 0.4)], 20)
        braid(p, [(s * 1.2, -20.8, 3.6), (s * 1.6, -19.0, 5.3), (s * 1.6, -16.0, 5.6), (s * 1.25, -13.9, 5.2)], 0.26, "Ivory", "Hardware")
    for y in (-19.8, -14.6):
        spun(p, "Ivory", (-1.8, y, -3.9), (1.8, y, -3.9), [(0, 0.5), (0.1, 0.75), (0.9, 0.75), (1, 0.5)], 16)
        spun(p, "Ivory", (-1.85, y, 4.6), (1.85, y, 4.6), [(0, 0.45), (0.1, 0.65), (0.9, 0.65), (1, 0.45)], 14)
        block("Hardware", -0.9, 0.9, y - 0.6, y + 0.6, -4.0, -3.0, 0.2)
        block("Hardware", -0.9, 0.9, y - 0.6, y + 0.6, 3.2, 4.7, 0.2)
        for s in (1, -1):
            for z in (-3.9, 4.6):
                spun(p, "Detail", (s * 1.75, y, z), (s * 1.98, y, z), [(0, 0.45), (0.7, 0.42), (1, 0.26)], 6)
    block("Accent", -1.5, 1.5, -13.9, -12.7, -4.4, 4.9, 0.5)
    for z in (-3.0, -1.0, 1.0, 3.0):
        for s in (1, -1):
            p.bolt(face_((s * 1.48, -13.3, z), Y, Z, (s, 0, 0)), 0, 0, 0, 0.27, "Detail")
    for ch, n, s in (("Primary", 34, 3), ("Secondary", 22, 5), ("Accent", 24, 8)):
        chips(p, n, s, ch, 0.6)

    def fold_in(src, dst):  # the game model takes five paints: one channel goes into another
        m = bpy.data.meshes.new("m")
        p.mesh[src].to_mesh(m)
        p.mesh[dst].from_mesh(m)
        bpy.data.meshes.remove(m)
        p.mesh[src].clear()

    fold_in("Gold", "Hardware")
    fold_in("Ivory", "Detail")
    b.shine = dict(**dict(MAT, Detail=(0.75, 0.48)))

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
