"""Siege punching arm: layered slab armor, thick keyed bands, huge oxblood rivets. Mech at -x, +y front, arm hangs

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_siege import LOOK, V, absorber, buttress, hugerivet, keyblock, keyring, scars, stack

GRADE = "Siege"
PAINTS = {"Primary": "#3b4046", "Secondary": "#6a7077", "Accent": "#7c2a22", "Hardware": "#121315", "Detail": "#8b8c8a"}
MESHES = {
    "Primary.Upper": [("upper", ("Accent", "Primary"))],
    "Hardware.Upper": [("upper", ("Hardware", "Detail", "Secondary"))],
    "Primary.Fore": [("fore", ("Detail", "Primary", "Secondary"))],
    "Accent.Fore": [("fore", ("Accent",))],
    "Hardware.Fore": [("fore", ("Hardware",))],
    "Primary.Hand": [("hand", ("Hardware", "Primary", "Secondary"))],
    "Hardware.Hand": [("hand", ("Accent", "Detail"))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (12.268, 14.848, 37.791)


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
    b = Remake("SiegeFist", (24, 30, 76), PAINTS, MESHES)
    up = b.node("upper", (0, 0, 0))
    fo = b.node("fore", (0, 0, 0))
    ha = b.node("hand", (0, 0, 0))
    for q in (b.main, up, fo, ha):
        q.bevel = 0
    S, E, T = V(0, -3, 28), V(0, -8.44, 7.72), V(0, 0.35, -17.81)
    XV = V(1, 0, 0)

    def frameset(a, c):
        d = (c - a).normalized()
        n = XV.cross(d).normalized()
        if n.y < 0:
            n = -n
        return d, n, lambda s, x=0.0, f=0.0: a + d * s + XV * x + n * f

    def octa(P, s, w, h, c=0.34):
        return [
            P(s, x, f)
            for x, f in ((-w + w * c, -h), (w - w * c, -h), (w, -h + h * c), (w, h - h * c), (w - w * c, h), (-w + w * c, h), (-w, h - h * c), (-w, -h + h * c))
        ]

    def beam(q, ch, P, rows):
        q.loft(ch, F, [octa(P, s, w, h) for s, w, h in rows], True)

    def plate(q, o, u, v, out, outline, layers=("Primary", "Secondary"), th=0.6, step=0.45, rivet=0.36, spots=None):
        fr = face(o, u, v, out)
        return fr, stack(q, fr, outline, layers, th, step, rivet, spots)

    # ======== UPPER: shoulder drum, pauldron, slim arm with two pistons
    ud, un, U = frameset(S, E)
    UL = (E - S).length
    lug(up, (-10.4, S.y, S.z), (-6.5, S.y, S.z), 3.6)
    spun(up, "Hardware", (-6.8, S.y, S.z), (7.5, S.y, S.z), [(0, 4.6), (1, 4.6)], 32)
    for x in (-6.2, -3.4):
        keyring(up, (x, S.y, S.z), X, 5.6, 1.6, 1.3, 8, "Primary", TAU / 16)
    spun(up, "Detail", (-5.0, S.y, S.z), (-4.6, S.y, S.z), [(0, 5.2), (1, 5.2)], 32)
    # roof: five thick lames on an arc over the drum
    for i, ang in enumerate((-70, -35, 0, 35, 70)):
        a = math.radians(ang)
        out = V(0, math.sin(a), math.cos(a))
        t = V(0, math.cos(a), -math.sin(a))
        r = 7.0 + (0 if i % 2 == 0 else 0.25)
        w = 7.2 if abs(ang) < 50 else 6.6
        fr, z = plate(
            up,
            S + out * r + XV * 3.2,
            XV,
            t,
            out,
            box(-w - 0.2, -2.55, w + 0.9, 2.55, 0.7),
            ("Primary", "Secondary"),
            0.75,
            0.55,
            0.42,
            [(-w + 1.0, -1.1), (w - 0.2, -1.1), (-w + 1.0, 1.1), (w - 0.2, 1.1)],
        )
        if ang in (0, -35):
            scars(up, fr, 2, w - 2, 0.9, z, 4 + i)
    # a thick ridge band along the crown
    for i, ang in enumerate((-35, 0, 35)):
        a = math.radians(ang)
        out = V(0, math.sin(a), math.cos(a))
        t = V(0, math.cos(a), -math.sin(a))
        up.slab("Primary", face(S + out * 8.6 + XV * 3.6, XV, t, out), box(-1.1, -2.3, 1.1, 2.3, 0.4), 0.75, 0.18)
        for v in (-1.3, 1.3):
            hugerivet(up, S + out * 9.35 + XV * 3.6 + t * v, out, 0.46)
    # outer cheek: half disc of two slabs and a keyed hub
    o = [(9.6, -2.0), (8.4, 3.4), (5.0, 6.8), (0, 8.1), (-5.0, 6.8), (-8.4, 3.4), (-9.6, -2.0), (-6.5, -5.8), (6.5, -5.8)]
    fr, z = plate(
        up,
        (8.6, S.y, S.z),
        Y,
        Z,
        X,
        o,
        ("Primary", "Secondary"),
        0.8,
        0.7,
        0.48,
        [(5.9, -1.4), (4.6, 2.9), (0, 5.0), (-4.6, 2.9), (-5.9, -1.4), (-3.6, -3.0), (3.6, -3.0)],
    )
    up.slab("Hardware", face((6.8, S.y, S.z), Y, Z, X), [(v[0] * 0.93, v[1] * 0.93) for v in o], 1.9, 0.2)
    keyring(up, (10.9, S.y, S.z), X, 3.7, 0.9, 1.4, 6, "Primary")
    spun(up, "Detail", (10.2, S.y, S.z), (11.0, S.y, S.z), [(0, 2.3), (0.6, 2.3), (1, 1.6)], 24)
    hugerivet(up, (11.0, S.y, S.z), X, 0.9, "Accent")
    for k in (-1, 1):  # front and back skirt slabs under the outer cheek
        plate(
            up,
            (6.6, S.y + k * 8.9, S.z - 2.6),
            X,
            Z,
            (0, k, 0),
            [(-4.4, -2.6), (-2.6, -4.0), (3.0, -4.0), (4.4, -2.6), (4.4, 3.4), (-4.4, 3.4)],
            ("Primary", "Secondary"),
            0.7,
            0.55,
            0.5,
            [(-2.7, -1.9), (2.7, -1.9), (-2.7, 1.8), (2.7, 1.8)],
        )
        keyblock(up, face((6.6, S.y + k * 10.4, S.z + 0.2), X, Z, (0, k, 0)), 2.6, 2.0, 0.7)

    # the upper arm: a thick dark core under stepped slab armor on front, sides and back
    def lame(q, s0, s1, w, f, k, spots=None, band=False):  # a slab on the front (k 1) or back (k -1), its base at f
        o = U((s0 + s1) / 2, 0, f)
        L = (s1 - s0) / 2
        fr, z = plate(
            q,
            o,
            XV,
            ud,
            un * k,
            [(-w + 0.9, -L), (w - 0.9, -L), (w, -L + 0.9), (w, L - 0.7), (w - 0.7, L), (-w + 0.7, L), (-w, L - 0.7), (-w, -L + 0.9)],
            ("Primary", "Secondary"),
            0.8,
            0.55,
            0.55,
            spots if spots is not None else [(-w + 1.5, -L + 1.4), (w - 1.5, -L + 1.4), (-w + 1.5, L - 1.4), (w - 1.5, L - 1.4)],
        )
        if band:
            q.slab("Accent", fr @ Matrix.Translation((0, 0, z - 0.08)), box(-w * 0.5, -0.34, w * 0.5, 0.34, 0.15), 0.3, 0.06)
        return fr, z

    def flank(q, k, x0, prof, spots, th=0.8):  # a slab on a side wall: prof in (s, f), counterclockwise
        o = U(0, k * x0, 0)
        if k > 0:
            return plate(q, o, ud, un, X, prof, ("Primary", "Secondary"), th, 0.55, 0.55, spots)
        return plate(q, o, un, ud, (-1, 0, 0), [(f, s) for s, f in reversed(prof)], ("Primary", "Secondary"), th, 0.55, 0.55, [(f, s) for s, f in spots])

    up.slab("Hardware", face(U(0, -6.0, 0), ud, un, X), [(4.0, -7.6), (15.0, -6.4), (17.6, -3.6), (17.6, -0.6), (13.0, 1.6), (9.0, 3.4), (4.0, 3.8)], 12.0, 0.4)
    for s0, s1, w, f in ((4.4, 9.4, 6.5, 3.7), (8.9, 13.0, 6.1, 2.2), (12.5, 15.9, 5.6, 0.5)):
        lame(up, s0, s1, w, f, 1, band=s0 < 12)
    for s0, s1, w, f in ((4.4, 10.4, 6.3, 7.2), (9.9, 16.2, 5.9, 5.9)):
        fr, z = lame(up, s0, s1, w, -f, -1)
        keyblock(up, fr @ Matrix.Translation((0, 0, z - 0.1)), 2.6, 2.2, 0.7)
    for k in (-1, 1):
        fr, z = flank(
            up, k, 6.5, [(4.6, -4.2), (10.2, -4.2), (11.2, -3.0), (11.2, 3.2), (9.8, 4.6), (4.6, 5.0)], [(5.9, -2.9), (5.9, 3.5), (9.6, -2.9), (9.6, 3.0)]
        )
        flank(up, k, 6.1, [(10.7, -3.8), (15.4, -3.8), (16.4, -2.4), (16.4, 0.6), (14.6, 2.4), (10.7, 3.0)], [(12.3, -2.5), (12.3, 1.6), (14.8, -2.5)])
        up.slab("Accent", face(U(0, k * 8.24 - 0.11, 0), ud, un, X), [(7.35, -3.6), (8.25, -3.6), (8.25, 4.0), (7.35, 4.0)], 0.22, 0.05)
        scars(up, face(U(7.6, k * 6.5, 0.4), ud, un, (k, 0, 0)), 3, 1.6, 2.6, 1.74, 8 + k)
        absorber(up, U(4.4, k * 7.5, -6.4), U(UL - 3.6, k * 7.5, -5.8), 1.15)
        for s, f in ((4.4, -6.4), (UL - 3.6, -5.8)):
            spun(up, "Primary", U(s, k * 5.6, f), U(s, k * 7.5, f), [(0, 0.95), (1, 0.95)], 14)
    # elbow: fork, and on both sides a massive cap ringed with huge rivets
    for k in (-1, 1):
        up.slab(
            "Primary",
            face((k * 4.6, E.y, E.z), Y, Z, (k, 0, 0)),
            [(-2.8, -2.0), (-0.9, -3.2), (1.4, -2.8), (2.6, -0.4), (2.4, 4.8), (-1.6, 5.8), (-3.4, 2.0)],
            1.4,
            0.25,
        )
        spun(up, "Primary", E + XV * k * 5.4, E + XV * k * 7.8, [(0, 4.6), (0.15, 5.2), (1, 5.2)], 32)
        keyring(up, E + XV * k * 7.6, XV * k, 5.6, 1.1, 1.3, 8, "Secondary", TAU / 16, 32)
        spun(up, "Secondary", E + XV * k * 7.7, E + XV * k * 8.7, [(0, 3.9), (0.55, 3.9), (1, 3.3)], 32)
        spun(up, "Hardware", E + XV * k * 8.6, E + XV * k * 9.0, [(0, 2.2), (1, 2.2)], 24)
        spun(up, "Accent", E + XV * k * 8.7, E + XV * k * 9.15, [(0, 1.95), (1, 1.8)], 24)
        hugerivet(up, E + XV * k * 9.15, (k, 0, 0), 1.45, "Detail")
        for i in range(6):
            t = TAU * i / 6
            hugerivet(up, E + XV * k * 8.65 + V(0, math.cos(t), math.sin(t)) * 2.85, (k, 0, 0), 0.62, "Detail")
    braid(up, [U(4.0, -2.0, -8.2), U(7.5, -3.0, -9.3), U(12.0, -2.6, -8.4), U(UL - 3.4, -1.6, -5.6)], 0.55, "Accent")

    # ======== FORE: elbow drum, then wider and wider to the wrist
    fd, fn, P = frameset(E, T)
    FL = (T - E).length
    spun(fo, "Hardware", E - XV * 4.2, E + XV * 4.2, [(0, 2.9), (0.06, 3.2), (0.94, 3.2), (1, 2.9)], 32)
    for x in (-2.4, 0, 2.4):
        spun(fo, "Detail", E + XV * (x - 0.35), E + XV * (x + 0.35), [(0, 3.3), (0.3, 3.55), (0.7, 3.55), (1, 3.3)], 32)
    beam(fo, "Hardware", P, [(2.0, 2.7, 2.2), (5.0, 3.6, 2.6), (9, 5.4, 3.6), (19, 8.9, 7.4), (FL - 2.4, 9.4, 8.0), (FL - 1.0, 6.4, 5.6)])
    # elbow guard behind
    plate(
        fo,
        P(4.6, 0, -3.2),
        XV,
        fd,
        -fn,
        [(-2.4, -2.6), (2.4, -2.6), (3.6, 0.2), (2.6, 3.0), (-2.6, 3.0), (-3.6, 0.2)],
        ("Primary", "Secondary"),
        0.65,
        0.5,
        0.38,
    )

    # four armored faces in layers
    def side(x0, x1, s0, s1):  # the outer and inner walls
        for k in (-1, 1):
            A, B = P(s0, k * x0, 0), P(s1, k * x1, 0)
            t = (B - A).normalized()
            out = t.cross(fn).normalized()
            if out.x * k < 0:
                out = -out
            L = (B - A).length / 2
            o = [(-3.8, -L), (3.8, -L), (8.4, L - 1.6), (7.2, L), (-7.2, L), (-8.4, L - 1.6)]
            fr, z = plate(
                fo,
                (A + B) / 2,
                fn,
                t,
                out,
                o,
                ("Primary", "Secondary"),
                0.75,
                0.6,
                0.42,
                [(-1.3, -L + 1.3), (1.3, -L + 1.3), (-3.6, L - 2.1), (3.6, L - 2.1), (-2.2, 0), (2.2, 0)],
            )
            # a thick oxblood band and a third slab near the wrist
            fo.slab("Accent", fr @ Matrix.Translation((0, 0, z - 0.08)), [(-2.6, -1.9), (2.6, -1.9), (2.8, -1.2), (-2.8, -1.2)], 0.22, 0.05)
            stack(
                fo,
                fr @ Matrix.Translation((0, 0, z - 0.06)),
                [(-2.6, 0.4), (2.6, 0.4), (3.2, L - 1.9), (2.4, L - 1.1), (-2.4, L - 1.1), (-3.2, L - 1.9)],
                ("Primary",),
                0.65,
                0.4,
                0.42,
            )
            if k > 0:
                scars(fo, fr, 4, 3.0, L - 2.5, z, 11)

    side(4.4, 9.6, 6.2, FL - 2.6)
    # front: three stepped lames, each on top of the next
    for i, (s0, s1, w, f) in enumerate(((8.0, 13.6, 3.0, 3.7), (13.2, 18.8, 4.6, 6.1), (18.4, FL - 2.2, 6.0, 7.9))):
        A, B = P(s0, 0, f - 0.2), P(s1, 0, f + 0.9 if i < 2 else f + 0.1)
        t = (B - A).normalized()
        out = t.cross(XV).normalized()
        if out.dot(fn) < 0:
            out = -out
        L = (B - A).length / 2
        plate(
            fo,
            (A + B) / 2,
            XV,
            t,
            out,
            [(-w + 0.7, -L), (w - 0.7, -L), (w + 0.7, L - 0.9), (w - 0.2, L), (-w + 0.2, L), (-w - 0.7, L - 0.9)],
            ("Primary", "Secondary"),
            0.6,
            0.48,
            0.42,
            [(-w + 1.2, -L + 1.3), (w - 1.2, -L + 1.3), (-w + 0.8, L - 1.3), (w - 0.8, L - 1.3)],
        )
    # back: two slabs, keyed together, with two shock absorbers beside them
    for s0, s1, w, f in ((8.4, 15.6, 2.6, 4.2), (16.2, FL - 2.4, 4.2, 7.0)):
        plate(fo, P((s0 + s1) / 2, 0, -f), XV, fd, -fn, box(-w, -(s1 - s0) / 2, w, (s1 - s0) / 2, 0.9), ("Primary", "Secondary"), 0.65, 0.5, 0.42)
    keyblock(fo, face(P(15.9, 0, -7.3), XV, fd, -fn), 2.6, 2.4, 1.1)
    for k in (-1, 1):
        absorber(fo, P(6.0, k * 4.6, -3.6), P(FL - 3.4, k * 7.6, -7.6), 1.15)
        for s, x, f in ((6.0, 4.6, -3.6), (FL - 3.4, 7.6, -7.6)):
            spun(fo, "Primary", P(s, k * x * 0.6, f * 0.6), P(s, k * x, f), [(0, 0.9), (1, 0.9)], 14)
        buttress(fo, P(FL - 2.0, k * 10.2, 3.6), P(FL - 10, k * 7.4, 3.6), (k, 0, 0), 1.7, 1.2)
        braid(fo, [P(4.4, k * 3.0, 1.0), P(8.0, k * 5.4, 3.6), P(13.0, k * 6.6, 3.6), P(17.0, k * 6.6, 3.0)], 0.55, "Accent")
    # the wrist band: thick, keyed
    beam(fo, "Primary", P, [(FL - 3.2, 10.3, 8.4), (FL - 2.8, 11.0, 9.3), (FL - 0.9, 11.0, 9.3), (FL - 0.5, 10.3, 8.4)])
    for x in (-7.2, -2.4, 2.4, 7.2):
        for k in (-1, 1):
            hugerivet(fo, P(FL - 1.85, x, k * 9.3), fn * k, 0.6)
    for k in (-1, 1):
        keyblock(fo, face(P(FL - 1.85, k * 10.9, 0), fn, fd, (k, 0, 0)), 3.4, 2.6, 0.7)
        for f in (-4.0, 4.0):
            hugerivet(fo, P(FL - 1.85, k * 11.0, f), (k, 0, 0), 0.6)

    # ======== HAND: a huge fist, four fingers and a thumb
    spun(ha, "Hardware", T + fd * 0.2, T + fd * 3.2, [(0, 4.6), (1, 5.4)], 32)
    keyring(ha, T + fd * 1.4, fd, 6.8, 1.5, 1.8, 10, "Primary")
    # palm block under the wrist
    XS = (-9.2, -4.65, -0.1, 4.4)  # finger centres

    def prism(q, ch, x0, x1, prof, c=0.35):  # a slab seen from the side: prof in (y, z)
        q.slab(ch, face((x0, 0, 0), Y, Z, X), prof, x1 - x0, c)

    prism(ha, "Hardware", -11.0, 6.0, [(-7.6, -22), (-5.8, -20), (5.0, -20), (7.2, -23), (7.2, -28), (-4.0, -30.5), (-7.6, -27)], 0.5)
    # back of the hand: two layers of slab, buttresses, keys
    fr, z = plate(
        ha,
        (-2.4, -7.3, -24.6),
        X,
        Z,
        (0, -1, 0),
        [(-8.8, -2.6), (-7.0, -4.0), (7.0, -4.0), (8.8, -2.6), (8.8, 2.2), (6.8, 4.2), (-6.8, 4.2), (-8.8, 2.2)],
        ("Primary", "Secondary"),
        0.8,
        0.65,
        0.55,
        [(-7.0, -2.1), (-7.0, 1.8), (7.0, -2.1), (7.0, 1.8), (-2.4, 2.4), (2.4, 2.4), (-2.4, -2.4), (2.4, -2.4)],
    )
    for x in (-7.1, -2.4, 2.3):
        keyblock(ha, face((x, -9.2, -24.6), X, Z, (0, -1, 0)), 2.2, 2.0, 0.9)
    ha.slab("Accent", face((-2.4, -8.8, -27.4), X, Z, (0, -1, 0)), box(-5.6, -0.35, 5.6, 0.35, 0.15), 0.7, 0.1)
    # knuckle roof: one thick slab per finger across the top front
    for i, x in enumerate(XS):
        plate(
            ha,
            (x, 4.6, -21.0),
            X,
            (0, 0.77, -0.64),
            (0, 0.64, 0.77),
            box(-1.9, -3.4, 1.9, 3.0, 0.6),
            ("Primary", "Secondary"),
            0.65,
            0.42,
            0.42,
            [(0, -1.8), (0, 1.4)],
        )

    def seg(q, A, B, x, w, th, C, rv=0.46, cap=True):  # one finger bone with its armor, from A to B (y, z)
        A, B = V(x, *A), V(x, *B)
        d = (B - A).normalized()
        L = (B - A).length
        n = XV.cross(d).normalized()
        if n.dot((A + B) / 2 - V(x, *C)) < 0:
            n = -n
        fr = face((A + B) / 2 - XV * w / 2, d, n, X)
        q.slab(
            "Primary",
            fr,
            [
                (-L / 2 + 0.15, -th / 2),
                (L / 2 - 0.15, -th / 2),
                (L / 2 + 0.25, -th * 0.22),
                (L / 2 + 0.25, th * 0.22),
                (L / 2 - 0.35, th / 2),
                (-L / 2 + 0.35, th / 2),
                (-L / 2 - 0.25, th * 0.22),
                (-L / 2 - 0.25, -th * 0.22),
            ],
            w,
            0.35,
        )
        if cap:
            hw = w / 2 - 0.12
            plate(
                q,
                (A + B) / 2 + n * (th / 2 - 0.05),
                XV,
                d,
                n,
                box(-hw, -L / 2 + 0.7, hw, L / 2 - 0.7, 0.55),
                ("Secondary",),
                0.75,
                0.4,
                rv,
                [(0, -L / 2 + 1.7), (0, L / 2 - 1.7)],
            )

    def knuckle(q, x, at, w, r):  # the pin of a joint
        c = V(x, *at)
        spun(q, "Hardware", c - XV * (w / 2 + 0.12), c + XV * (w / 2 + 0.12), [(0, r * 0.7), (0.06, r), (0.94, r), (1, r * 0.7)], 20)
        for k in (-1, 1):
            hugerivet(q, c + XV * k * (w / 2 + 0.12), XV * k, r * 0.5, "Detail")

    C = (1.0, -28.5)
    for i, x in enumerate(XS):
        drop = (1.1, 0, 0.3, 1.5)[i]
        A, B, D, G = (6.6, -24.6), (10.0, -32.2 + drop), (3.0, -35.6 + drop), (-3.6, -32.4 + drop)
        seg(ha, A, B, x, 3.75, 4.2, C)
        seg(ha, B, D, x, 3.6, 3.9, C)
        seg(ha, D, G, x, 3.35, 3.3, C, 0.4)
        knuckle(ha, x, A, 3.55, 2.0)
        knuckle(ha, x, B, 3.4, 1.9)
        knuckle(ha, x, D, 3.15, 1.6)
        # the striking block on each knuckle
        out = V(0, 0.9, -0.44).normalized()
        c = V(x, *B) + out * 1.5
        ha.slab("Primary", face(c, X, out.cross(XV), out), box(-1.6, -1.8, 1.6, 1.8, 0.6), 1.2, 0.3)
        hugerivet(ha, c + out * 1.2, out, 1.15)
    # thick slabs on both flanks of the palm
    for x0, k in ((6.0, 1), (-9.95, -1)):
        fr, z = plate(
            ha,
            (x0, -2.3, -24.6),
            Y,
            Z,
            (k, 0, 0),
            [(-5.0, -2.8), (-3.6, -4.2), (3.4, -4.2), (5.0, -2.4), (5.0, 2.8), (3.4, 4.2), (-3.6, 4.2), (-5.0, 2.8)],
            ("Primary",) if k > 0 else ("Primary", "Secondary"),
            0.65,
            0.5,
            0.55,
            [(-3.3, -2.5), (3.3, -2.5), (-3.3, 2.5), (3.3, 2.5)],
        )
    # thumb on the outer side
    tx = 8.7
    TH = ((-2.4, -22.4), (7.2, -26.6), (11.0, -33.2))

    def tseg(A, B, w, th):
        seg(ha, A, B, tx, w, th, (-1.0, -31.0))
        a, b2 = V(tx + w / 2 - 0.05, *A), V(tx + w / 2 - 0.05, *B)
        d = (b2 - a).normalized()
        L = (b2 - a).length
        plate(
            ha,
            (a + b2) / 2,
            d,
            XV.cross(d),
            X,
            box(-L / 2 + 0.8, -th / 2 + 0.5, L / 2 - 0.8, th / 2 - 0.5, 0.6),
            ("Primary",),
            0.55,
            0.3,
            0.5,
            [(-L / 2 + 1.9, 0), (L / 2 - 1.9, 0)],
        )

    tseg(TH[0], TH[1], 4.5, 4.5)
    tseg(TH[1], TH[2], 4.1, 3.8)
    for p_, r in zip(TH[:2], (2.4, 2.0)):
        knuckle(ha, tx, p_, 4.2, r)
    ha.slab("Hardware", face((5.6, 0, 0), Y, Z, X), [(-4.5, -21), (1.5, -21), (4.0, -24.5), (-0.5, -27.5), (-4.5, -25)], 2.4, 0.4)

    chips(up, 24, 6, "Secondary", 0.8)
    chips(fo, 30, 3, "Secondary", 0.8)
    chips(ha, 24, 5, "Secondary", 0.7)
    b.shine = dict(**LOOK)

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
