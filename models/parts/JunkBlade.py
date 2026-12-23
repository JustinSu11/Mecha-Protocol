"""JunkBlade

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_junk import V, flat_, junk_look, patch, strap, torn, wire

GRADE = "Junk"
PAINTS = {"Primary": "#7e3b1f", "Secondary": "#48626d", "Accent": "#b3862e", "Hardware": "#201d1c", "Detail": "#b4bab8", "Red": "#5e2c17"}
MESHES = {
    "Detail": [("*", ("Detail",))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Hardware": [("*", ("Hardware",))],
    "Accent": [("*", ("Accent",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (2.004, 22.004, 6.08)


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
    def stain(q, P, u, v, ru, rv, seed, ch="Primary", lift=0.2):
        d = random.Random(seed)
        ph = [d.uniform(0, 6) for _ in range(2)]

        def Q(a, c):
            an = a * TAU
            k = c * (1 + 0.18 * math.sin(3 * an + ph[0]) + 0.14 * math.sin(7 * an + ph[1]))
            U, W = u + math.cos(an) * ru * k, v + math.sin(an) * rv * k
            x = V(P(U, W))
            n = (V(P(U + 1e-3, W)) - V(P(U - 1e-3, W))).cross(V(P(U, W + 1e-3)) - V(P(U, W - 1e-3))).normalized()
            return x + n * (lift - 0.06 * c)

        bm = q.mesh[ch]
        o = bm.verts.new(Q(0, 0))
        edge_ = [bm.verts.new(Q(i / 18, 1)) for i in range(18)]
        pn = (V(P(u + 1e-3, v)) - V(P(u - 1e-3, v))).cross(V(P(u, v + 1e-3)) - V(P(u, v - 1e-3)))
        for i in range(18):
            f = bm.faces.new([o, edge_[i], edge_[(i + 1) % 18]])
            f.normal_update()
            if f.normal.dot(pn) < 0:
                f.normal_flip()

    b = Remake("JunkBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main

    def lerp_(pts, y):
        for (a, za), (c, zc) in zip(pts, pts[1:]):
            if y <= c:
                return za + (zc - za) * max(0, y - a) / (c - a)
        return pts[-1][1]

    EDGE = [(-13, -2.9), (-10.5, -3.1), (-9, -5.2), (16, -5.8), (22, 2.6)]
    BACK = [(-13, 2.9), (-6, 3.1), (-5.2, 4.2), (2.4, 4.3), (3.4, 2.0), (8.0, 2.0), (9, 4.7), (16.5, 4.9), (17.6, 3.9), (22, 3.0)]
    ze = lambda y: lerp_(EDGE, y)
    zb = lambda y: lerp_(BACK, y)

    def side(x, y, z, s):
        return face((s * x, y, z), (0, 1, 0), (0, 0, 1), (s, 0, 0))

    def body(u, v):
        y = -13 + 34.4 * u
        lo = ze(y) + 1.25
        hi = max(zb(y), lo + 0.1)
        return (0, y, lo + (hi - lo) * v)

    # the blade: one thick welded sheet with holes right through it
    torn(p, "Primary", body, 70, 14, 0.8, holes=[(0.57, 0.62, 0.07), (0.66, 0.58, 0.06), (0.2, 0.66, 0.045)], jag=0.22, seed=4)
    for y0, y1, z0, z1 in ((5.0, 6.2, -2.4, 2.0), (7.4, 9.8, -2.2, 2.6), (10.0, 8.0, -1.6, 2.2)):
        pipe(p, "Hardware", [(0, y0, z0), (0, (y0 + y1) / 2 + 0.3, (z0 + z1) / 2), (0, y1, z1)], 0.28, 8)
    # the ground cutting edge, bright, with nicks
    bm = p.mesh["Detail"]
    d_ = random.Random(9)
    rows = []
    ys = [-13 + 35 * i / 90 for i in range(91)]
    for i, y in enumerate(ys):
        nick = d_.uniform(0.5, 1.1) if i in (26, 27, 50, 51, 52, 71) else d_.uniform(0, 0.05)
        lo = ze(y) + nick
        hi = min(ze(y) + 1.75 + 0.12 * math.sin(y * 1.7), zb(y) - 0.02)
        hi = max(hi, lo + 0.02)
        mid = lo + (hi - lo) * 0.45
        w = 0.05 if i == 90 else 1
        rows.append([bm.verts.new(V((x * w, y, z))) for x, z in ((0.5, hi), (0.36, mid), (0.03, lo), (-0.03, lo), (-0.36, mid), (-0.5, hi))])
    for a, c in zip(rows, rows[1:]):
        for k in range(6):
            bm.faces.new([a[k], a[(k + 1) % 6], c[(k + 1) % 6], c[k]])
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    # both flat sides: crooked plates of other sheets, welds, rivets, rust
    for s in (1, -1):
        k = 0 if s > 0 else 50

        def sheet(ch, y, z, w, h, seed, turn=0.0, x=0.55, holes=()):
            torn(
                p,
                ch,
                flat_(side(x, y, z, s) @ Matrix.Rotation(turn, 4, "Z"), w, h),
                max(4, int(w * 1.7)),
                max(4, int(h * 1.7)),
                0.26,
                holes=holes,
                jag=0.4,
                seed=seed + k,
            )

        sheet("Secondary", -6.0, -0.3, 8.6, 4.2, 11, 0.05, holes=[(0.68, 0.6, 0.13)])
        sheet("Accent", -0.2, 1.2, 4.4, 3.8, 12, -0.14)
        sheet("Secondary", 13.0, 0.9, 5.6, 5.4, 13, 0.06, holes=[(0.3, 0.3, 0.11)])
        sheet("Primary", 4.2, -1.9, 4.6, 2.2, 14, 0.18, x=0.68)
        sheet("Accent", 16.8, 0.2, 3.4, 3.2, 15, -0.7, x=0.72)
        patch(p, "Accent", side(0.86, -8.2, -1.0, s), 2.8, 2.3, 21 + k, 0.22)
        patch(p, "Primary", side(0.86, 12.0, 2.2, s), 3.0, 2.2, 22 + k, -0.24)
        patch(p, "Secondary", side(0.72, -0.8, -1.8, s), 2.6, 1.9, 23 + k, -0.16)
        bead(p, [V((s * 0.55, y, ze(y) + 1.75 + 0.1 * math.sin(y * 1.7))) for y in (-12.5, -10.5, -9, -5, -2, 2, 5, 8, 11, 14, 16, 19)], 0.2, "Hardware", 3)
        bead(p, [V((s * 0.62, -1.6 + 0.25 * math.sin(z * 3), z)) for z in (-2.6, -0.6, 1.4, 3.0)], 0.24, "Hardware", 3)
        bead(p, [V((s * 0.62, 14.9 + 0.2 * math.sin(z * 4), z)) for z in (-2.8, -0.8, 1.2, 3.0)], 0.22, "Hardware", 3)
        for y, z in ((-11.4, -1.6), (-10.8, 1.6), (-3.4, 1.0), (-2.8, -1.0), (5.6, -0.4), (6.8, 1.6), (13.8, -0.8), (14.0, 2.6), (18.0, 1.6), (3.0, -2.9)):
            p.bolt(side(0.55, y, z, s), 0, 0, 0.2, 0.3, "Detail")
        for i, (y, z) in enumerate(((-9.4, 1.3), (-1.0, 2.2), (6.0, -2.6), (12.4, -2.4), (17.6, 1.0), (-5.0, -2.6))):
            stain(p, flat_(side(0.62, y, z, s), 2.6, 2.0), 0.5, 0.5, 0.3, 0.32, 30 + i + k, lift=0.2)
        strap(p, [V((s * 0.8, -4.6, zb(-4.6) + 0.4)), V((s * 1.05, -3.2, 0.2)), V((s * 0.8, -4.0, ze(-4) + 2.1))], 0.9, (0, 1, 0), "Hardware", 0.24)
        strap(p, [V((s * 0.8, 12.6, zb(12.6) + 0.2)), V((s * 1.0, 13.0, 1.4)), V((s * 0.8, 12.2, -1.2))], 0.8, (0, 1, 0), "Primary", 0.24)

    # thick back: a bent bar welded on, broken in the middle and bridged with a second piece
    def spine(ys_, r, ch, dz=0.15):
        pipe(p, ch, [(0, y, zb(y) + dz) for y in ys_], r, 10)

    spine((-13, -9, -6, -5.2), 0.7, "Hardware")
    spine((-4.4, -1, 2.0), 0.6, "Primary")
    spine((9.4, 11.5, 14), 0.7, "Hardware", 0.1)
    pipe(p, "Secondary", [(0, 1.0, 4.4), (0, 3.2, 3.3), (0, 6.6, 3.0), (0, 9.8, 5.0)], 0.42, 10)
    for y in (1.4, 9.4):
        wire(p, (0, y - 0.5, zb(y) - 0.1), (0, y + 0.5, zb(y) - 0.1), 0.8, 5, 0.14)
    # old bent bar ends left standing on the back
    for y, dy, h in ((-2.6, -1.6, 0.9), (12.4, -2.0, 0.5), (17.4, -1.2, 1.0)):
        pipe(p, "Detail", [(0, y, zb(y) - 0.3), (0, y + 0.1, zb(y) + h * 0.6), (0, y + dy, zb(y) + h)], 0.24, 8)
    for y, ch in ((-10, "Accent"), (-3.4, "Secondary"), (11.0, "Accent"), (15.6, "Secondary")):
        z = zb(y) + 0.12
        spun(p, ch, (0, y - 0.5, z), (0, y + 0.5, z), ring(0.55, 1.08, 1.0, 0.15), 16)
        for s in (1, -1):
            p.bolt(side(1.05, y, z, s), 0, 0, 0, 0.25, "Detail")
    # the clamp at the root: two jaws that do not match, big bolts
    for s, ch, ch2 in ((1, "Secondary", "Accent"), (-1, "Accent", "Secondary")):
        p.slab(
            ch, side(0.55, -13.6, -0.2, s), [(-4.2, -4.2), (1.0, -3.9), (2.8, -2.4), (1.6, -1.0), (3.4, 0.4), (2.4, 2.6), (-0.4, 4.2), (-4.2, 4.0)], 0.65, 0.18
        )
        p.slab("Hardware", side(1.15, -15.2, -0.1, s), box(-2.4, -3.1, 1.7, 3.0, 0.7), 0.35, 0.1)
        patch(p, ch2, side(1.55, -15.6, 0.9, s), 2.6, 2.1, 41 + s, 0.2)
        for y, z in ((-17.0, -3.3), (-17.0, 3.0), (-12.6, 2.6), (-12.9, -3.0), (-14.0, -2.2)):
            spun(p, "Detail", (s * 1.2, y, z), (s * 1.85, y, z), [(0, 0.62), (0.3, 0.62), (0.35, 0.42), (0.85, 0.42), (1, 0.25)], 8)
        bead(p, [V((s * 1.2, -12.0 - 0.3 * (z > 0), z)) for z in (-3.6, -1.6, 0.4, 2.4)], 0.2, "Hardware", 3)
        stain(p, flat_(side(1.25, -13.4, -1.0, s), 2.4, 2.4), 0.5, 0.5, 0.3, 0.3, 60 + s, lift=0.14)
        braid(p, [(s * 1.2, -20.2, -1.6), (s * 1.35, -18.4, -3.9), (s * 1.3, -15.0, -4.7), (s * 0.6, -11.6, -3.6)], 0.24, "Primary")
        coil(p, "Hardware", (s * 1.1, -19.6, 3.9), (s * 1.1, -14.4, 4.5), 0.55, 9, 0.14)
        pipe(p, "Hardware", [(s * 1.1, -20.4, 3.0), (s * 1.1, -19.6, 3.9), (s * 1.1, -13.0, 4.6), (s * 0.4, -11.8, 3.4)], 0.26, 8)
    p.slab("Hardware", frame((-0.75, -16.0, 0), (0, 1, 0), (0, 0, 1)), box(-3.6, -3.7, 3.4, 3.7, 1.2), 1.5, 0.2)
    # tang wrapped in wire, and the bearing on the mech
    spun(p, "Hardware", (0, -21.0, 0), (0, -19.2, 0), [(0, 1.7), (1, 1.5)], 24)
    wire(p, (0, -20.6, 0), (0, -19.3, 0), 1.75, 4, 0.18)
    lug_ = [(0, 2.6), (0.08, 3.0), (0.55, 3.0), (0.6, 2.3), (1, 2.1)]
    for a0, a1, ch, prof in ((-22.0, -20.6, "Hardware", [(0, 1.7), (0.3, 2.0), (1, 2.0)]),):
        spun(p, ch, (0, a0, 0), (0, a1, 0), prof, 32)
    for k in range(8):
        a = k * TAU / 8
        p.bolt(face((math.cos(a) * 1.55, -20.55, math.sin(a) * 1.55), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 0, 0, 0, 0.22, "Detail")
    chips(p, 30, 3, "Primary", 0.7)
    chips(p, 24, 5, "Secondary", 0.7)
    chips(p, 14, 6, "Accent", 0.6)
    junk_look(b)
    b.shine = dict(Primary=(0.25, 0.85), Secondary=(0.25, 0.75), Accent=(0.25, 0.75), Hardware=(0.65, 0.5), Detail=(0.85, 0.3))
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
