"""JunkFlak

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_junk import V, flat_, junk_look, patch, strap, torn, weld, wire

GRADE = "Junk"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {"Primary": "#7e3b1f", "Secondary": "#48626d", "Accent": "#b3862e", "Hardware": "#201d1c", "Detail": "#6b625a", "Red": "#5e2c17"}
MESHES = {
    "Detail": [("*", ("Detail",))],
    "Accent": [("*", ("Accent",))],
    "Primary": [("*", ("Primary",))],
    "Hardware": [("*", ("Hardware",))],
    "Secondary": [("*", ("Secondary",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (5.954, 15.004, 6.854)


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

    b = Remake("JunkFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main
    kp = b.node("keep")

    def side(x, y, z, s=1):
        return face((x, y, z), (0, 1, 0), (0, 0, 1), (s, 0, 0))

    def roof(x, y, z, s=1):
        return face((x, y, z), (0, 1, 0), (1, 0, 0), (0, 0, s))

    def tubesheet(cx, cz, r0, r1, y0, y1, a0=0, a1=360, wob=0.02):
        def P(u, v):
            a = math.radians(a0 + (a1 - a0) * u)
            r = r0 + (r1 - r0) * v + wob * math.sin(u * 9 + v * 7)
            return (cx + math.cos(-a) * r, y0 + (y1 - y0) * v, cz + math.sin(-a) * r)

        return P

    def barrel(cx, cz, end, ch, ch2, odd):
        A = lambda y: V((cx, y, cz))
        spun(p, "Hardware", A(-1.5), A(end - 3.0), [(0, 1.0), (0.05, 1.1), (0.95, 0.95), (1, 0.9)], 28)
        # sleeve at the root: a rolled sheet
        torn(p, ch, tubesheet(cx, cz, 1.72, 1.65, -0.6, 3.6), 22, 4, 0.28, holes=[(0.3 + 0.4 * odd, 0.55, 0.09)], jag=0.3, seed=3 + odd)
        for y in (-0.3, 3.3):
            spun(p, "Hardware", A(y), A(y + 0.6), ring(1.3, 2.05, 0.6, 0.12), 28)
            for d in (20, 100, 200, 290):
                p.bolt(
                    face(
                        V((cx + math.cos(math.radians(d)) * 2.05, y + 0.3, cz + math.sin(math.radians(d)) * 2.05)),
                        (0, 1, 0),
                        (-math.sin(math.radians(d)), 0, math.cos(math.radians(d))),
                        (math.cos(math.radians(d)), 0, math.sin(math.radians(d))),
                    ),
                    0,
                    0,
                    0,
                    0.2,
                    "Detail",
                )
        # recoil spring
        if odd:
            coil(p, "Detail", A(4.2), A(8.6), 1.3, 7, 0.2, 6, 16)
            spun(p, "Accent", A(8.6), A(9.4), ring(1.0, 1.65, 0.8, 0.15), 24)
        else:
            coil(p, "Accent", A(4.2), A(7.6), 1.3, 5, 0.24, 6, 16)
            spun(kp, "Secondary", A(7.6), A(8.6), ring(1.0, 1.65, 1.0, 0.15), 18)
            wire(p, (cx, 9.0, cz), (cx, 10.0, cz), 1.1, 5, 0.12)
        spun(p, "Detail", A(10.2), A(10.6), ring(1.0, 1.45, 0.4, 0.08), 24)
        # flash cone: dented sheet funnel, dark inside, rim hoop
        y0, y1 = end - 3.6, end
        torn(p, ch2, tubesheet(cx, cz, 1.45, 2.75, y0, y1 - 0.25, wob=0.04), 28, 4, 0.28, jag=0.16, seed=20 + odd)
        spun(p, "Hardware", A(y0 - 0.2), A(y1 - 0.5), [(0, 1.3), (0.1, 1.4), (1, 2.45), (1.0, 2.2), (0.25, 0.9), (0.25, 0.05)], 32)
        spun(p, "Hardware", A(y1 - 0.45), A(y1), ring(2.4, 2.95, 0.45, 0.1), 32)
        spun(p, "Hardware", A(y0 - 0.5), A(y0 + 0.35), ring(1.0, 1.75, 0.85, 0.15), 24)
        for k in range(4):
            a = math.radians(45 + 90 * k + 17 * odd)
            e = V((math.cos(a), 0, math.sin(a)))
            strap(p, [A(y0 - 0.1) + e * 1.75, A(y0 + 1.6) + e * 2.3, A(y1 - 0.5) + e * 2.85], 0.5, V((-e.z, 0, e.x)), "Primary" if k % 2 else "Hardware", 0.18)
        patch(
            p,
            "Accent" if odd else "Secondary",
            face((cx + (2.3 if cx > 0 else -2.3), y0 + 1.9, cz), (0, 1, 0), (0, 0, 1), (1 if cx > 0 else -1, 0, 0)),
            1.8,
            1.5,
            60 + odd,
            0.25,
        )
        weld(
            p, [(cx + math.cos(math.radians(70)) * (1.6 + 1.1 * t), y0 + t * 3.2, cz + math.sin(math.radians(70)) * (1.6 + 1.1 * t)) for t in (0, 0.5, 1)], 0.15
        )

    barrel(-2.65, -2.2, 13.6, "Primary", "Secondary", 0)
    barrel(2.7, 2.2, 15.0, "Secondary", "Primary", 1)
    # short heavy cradle: dark core with guts, skinned in odd sheets
    p.slab("Hardware", side(-3.9, -6.2, 0), box(-6.3, -2.6, 5.6, 2.6, 1.0), 7.8, 0.3)
    for cx, cz in ((-2.65, -2.2), (2.7, 2.2)):
        p.slab("Hardware", face((cx, -0.4, cz * 0.55), (1, 0, 0), (0, 0, 1), (0, 1, 0)), box(-2.0, -1.9, 2.0, 1.9, 0.8), 1.0, 0.2)
    # +x side: two plates, a gap with the breech works
    torn(p, "Primary", flat_(side(4.25, -9.3, -0.1), 5.4, 5.6), 11, 11, 0.32, holes=[(0.3, 0.72, 0.1)], jag=0.4, seed=31)
    torn(p, "Secondary", flat_(side(4.3, -2.9, -0.9), 5.4, 3.8), 11, 8, 0.32, jag=0.5, seed=32)
    for z, ch in ((1.5, "Detail"), (2.3, "Accent")):
        pipe(p, ch, [(4.0, -6.4, z - 0.2), (4.6, -4.4, z), (4.6, -1.6, z + 0.1), (3.9, -0.2, z - 0.3)], 0.3, 8)
    spun(p, "Detail", (4.0, -4.2, 0.9), (5.1, -4.2, 0.9), [(0, 1.0), (0.5, 1.0), (0.6, 0.55), (1, 0.5)], 16)
    for k in range(8):
        a = k * TAU / 8
        p.bolt(side(4.55, -4.2, 0.9), math.cos(a) * 0.75, math.sin(a) * 0.75, 0, 0.16, "Hardware")
    pipe(p, "Accent", [(5.1, -4.2, 0.9), (5.5, -3.4, -0.2), (5.5, -2.7, -0.6)], 0.26, 8)
    spun(p, "Primary", (5.1, -2.6, -0.65), (5.95, -2.6, -0.65), [(0, 0.35), (0.2, 0.48), (0.8, 0.48), (1, 0.3)], 12)
    patch(p, "Accent", side(4.55, -9.9, -1.1), 2.8, 2.3, 33, 0.2)
    patch(p, "Secondary", side(4.55, -8.4, 1.4), 2.1, 1.5, 34, -0.3)
    patch(p, "Primary", side(4.62, -2.0, -1.4), 2.2, 1.8, 35, 0.16)
    weld(p, [(4.45, -6.45, z) for z in (-2.6, -0.8, 0.9, 2.4)], 0.2)
    for y, z in ((-11.4, 2.3), (-11.5, -2.4), (-7.2, -2.5), (-0.7, -2.3), (-5.6, -2.5)):
        p.bolt(side(4.5, y, z), 0, 0, 0, 0.28, "Detail")
    # -x side: mech bearing and two sheets
    torn(p, "Secondary", flat_(side(-4.1, -9.2, 0.2, -1), 5.6, 5.0), 10, 9, 0.32, holes=[(0.7, 0.7, 0.09)], jag=0.45, seed=36)
    torn(p, "Accent", flat_(side(-4.15, -2.8, -0.2, -1), 5.6, 4.6), 10, 9, 0.32, jag=0.5, seed=37)
    lug(p, (-6.0, -6.2, -0.3), (-4.0, -6.2, -0.3), 2.5)
    # top and bottom skins
    torn(p, "Accent", flat_(roof(-1.6, -8.6, 2.85), 6.8, 4.6), 12, 8, 0.3, jag=0.45, seed=38)
    torn(p, "Primary", flat_(roof(1.6, -3.0, 2.95), 6.6, 4.8), 12, 9, 0.3, holes=[(0.7, 0.3, 0.1)], jag=0.45, seed=39)
    torn(p, "Primary", flat_(roof(-1.0, -8.0, -2.85, -1), 6.6, 5.8), 12, 10, 0.3, jag=0.45, seed=40)
    torn(p, "Secondary", flat_(roof(1.0, -2.4, -2.95, -1), 6.4, 4.6), 12, 9, 0.3, holes=[(0.3, 0.6, 0.11)], jag=0.45, seed=41)
    patch(p, "Secondary", roof(1.8, -8.6, 3.1), 2.6, 2.0, 42, 0.3)
    patch(p, "Accent", roof(-1.9, -2.6, 3.15), 2.6, 2.2, 43, -0.2)
    patch(p, "Accent", roof(1.6, -8.0, -3.1, -1), 2.6, 2.0, 44, 0.2)

    # clips of big shells, above points down into the breech, below points up
    def shell_(x, y, s, short=0):
        Z = lambda h: V((x, y, s * h))
        spun(p, "Accent", Z(3.1), Z(5.0), [(0, 0.72), (0.08, 0.82), (0.12, 0.66), (0.18, 0.74), (0.75, 0.72), (1, 0.52)], 16)
        spun(p, "Detail" if short else "Primary", Z(5.0), Z(6.85 - short), [(0, 0.52), (0.1, 0.6), (0.4, 0.54), (0.75, 0.32), (1, 0.06)], 16)
        spun(p, "Hardware", Z(5.0), Z(5.22), ring(0.45, 0.68, 0.22, 0.06), 16)
        spun(p, "Primary", Z(2.7), Z(3.1), [(0, 0.4), (1, 0.72)], 16)

    def clip(s, x, ys, seed):
        for i, y in enumerate(ys):
            if y is not None:
                shell_(x + 0.18 * math.sin(i * 2.6 + seed), y, s, 0.22 * (i % 2))
        ya, yb = -11.0, -2.6
        strap(
            p,
            [
                (x + 0.85, ya, s * 3.0),
                (x + 0.85, ya + 0.1, s * 4.8),
                (x + 0.85, (ya + yb) / 2, s * 4.6),
                (x + 0.85, yb, s * 4.9),
                (x + 0.85, yb + 0.2, s * 3.0),
            ],
            0.55,
            (1, 0, 0),
            "Hardware",
            0.2,
        )
        strap(p, [(x - 0.85, ya, s * 3.0), (x - 0.85, ya, s * 4.3), (x - 0.85, yb, s * 4.4), (x - 0.85, yb, s * 3.0)], 0.55, (1, 0, 0), "Primary", 0.2)
        for y in (ya, yb):
            pipe(p, "Hardware", [(x - 1.0, y, s * 4.5), (x + 1.0, y, s * 4.8)], 0.2, 6)
        wire(p, (x + 0.85, yb, s * 3.5), (x + 0.85, yb, s * 4.3), 0.42, 4, 0.1)
        # feed mouth
        for xx in (x - 1.15, x + 1.15):
            p.slab("Hardware", side(xx - 0.15, -6.8, s * 3.3), box(-4.6, -0.45, 4.6, 0.45, 0.25), 0.3, 0.08)

    clip(1, 1.3, (-9.9, -8.1, -6.3, -4.5, -2.9), 1)
    clip(-1, 0.2, (-9.9, -8.1, None, -4.5, -2.9), 4)
    # back: blast sheet, buffers, a crank wheel
    bk = face((0, -12.6, 0), (1, 0, 0.05), (-0.05, 0, 1), (0, -1, 0))
    p.slab("Hardware", face((0, -12.0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), box(-3.6, -2.8, 3.6, 2.8, 1.0), 0.6, 0.15)
    torn(p, "Secondary", flat_(bk @ Matrix.Translation((-2.0, 0.2, 0.1)), 4.2, 6.0), 8, 11, 0.34, holes=[(0.3, 0.75, 0.1)], jag=0.45, seed=45)
    torn(p, "Accent", flat_(bk @ Matrix.Translation((2.0, -0.3, 0.3)), 4.4, 5.4), 8, 10, 0.34, jag=0.55, seed=46)
    weld(p, [bk @ V((0.05, z, 0.5)) for z in (-2.6, -0.8, 0.9, 2.6)], 0.24)
    patch(p, "Primary", bk @ Matrix.Translation((-1.7, -1.2, 0.4)), 2.4, 2.0, 47, -0.25)
    for x, z in ((-3.5, 2.5), (-3.4, -2.3), (3.5, 2.0), (3.6, -2.4), (0.7, 2.3)):
        p.bolt(bk, x, z, 0.55, 0.3, "Detail")
    for x in (-2.2, 2.2):
        p.piston((x, -12.8, 1.0 if x < 0 else -1.0), (x, -14.6, 1.0 if x < 0 else -1.0), 0.55)
        spun(p, "Hardware", (x, -15.0, 1.0 if x < 0 else -1.0), (x, -14.4, 1.0 if x < 0 else -1.0), [(0, 0.8), (0.2, 1.05), (0.8, 1.05), (1, 0.7)], 14)
    braid(p, [(3.4, -11.8, -2.4), (5.2, -12.6, -3.4), (5.3, -9.0, -3.9), (3.6, -7.0, -3.2)], 0.25, "Primary")
    braid(p, [(-3.2, -11.8, 2.4), (-4.9, -12.4, 3.4), (-4.6, -8.0, 3.8), (-3.0, -6.0, 3.0)], 0.25, "Primary")
    # front face of the cradle and the yoke under the barrels
    p.slab("Primary", face((0, -0.3, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), box(-4.4, -2.9, 4.4, 2.9, 1.2), 0.7, 0.15)
    for x, z in ((-3.9, 2.3), (3.9, -2.3), (-3.8, -2.4), (0, 2.3), (0, -2.3)):
        p.bolt(face((x, 0.45, z), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 0, 0, 0, 0.3, "Detail")
    pipe(p, "Primary", [(-2.6, -1.0, -3.4), (-2.6, 3.0, -3.6), (-2.6, 4.0, -2.6)], 0.5, 8)
    pipe(p, "Secondary", [(2.6, -1.0, -2.6), (2.6, 2.6, -2.2), (2.6, 3.6, -1.0)], 0.5, 8)
    pipe(p, "Hardware", [(-2.6, 2.4, -3.3), (0, 2.8, -2.0), (2.6, 2.2, -2.2)], 0.35, 8)
    p.piston((0, -0.2, 1.6), (0, 4.4, 0.4), 0.45)
    spun(p, "Accent", (-1.2, 4.4, 0.35), (1.3, 4.4, 0.45), [(0, 0.4), (0.1, 0.55), (0.9, 0.55), (1, 0.4)], 10)
    for k, (y, z) in enumerate(((-10.6, 0.8), (-8.0, -2.0), (-1.6, 0.1), (-9.0, 2.2))):
        stain(p, flat_(side(4.3 + 0.2 * (y > -5), y, z), 2.4, 2.0), 0.5, 0.5, 0.3, 0.3, 70 + k)
    for k, (x, y) in enumerate(((-3, -9.5), (2.8, -1.8), (0, -5))):
        stain(p, flat_(roof(x, y, 3.05), 2.4, 2.4), 0.5, 0.5, 0.28, 0.3, 80 + k)
    chips(p, 26, 3, "Primary", 0.9)
    chips(p, 24, 5, "Secondary", 0.9)
    chips(p, 12, 6, "Accent", 0.8)
    junk_look(b)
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
