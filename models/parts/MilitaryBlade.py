"""Military blade: a factory-made single-edged cleaver driven by a ribbed gear box. Edge below, thick back above, mount at -y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_military import FR, chevrons, eye, flush, latch, plate, ribbed, stencil

GRADE = "Military"
PAINTS = {"Primary": "#6f7a4e", "Secondary": "#454d35", "Accent": "#d8d2bd", "Hardware": "#1b1d1c", "Detail": "#d3d8da"}
MESHES = {
    "Accent": [("*", ("Accent",))],
    "Detail": [("*", ("Detail",))],
    "Secondary": [("*", ("Secondary",))],
    "Primary": [("*", ("Primary",))],
    "Hardware": [("*", ("Hardware",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (1.998, 22.004, 6.045)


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
    b = Remake("MilitaryBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main

    def curve(pts, y):
        if y <= pts[0][0]:
            return pts[0][1]
        for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
            if y <= y1:
                return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
        return pts[-1][1]

    ZE = [(-8, -4.8), (-6, -5.5), (11, -5.5), (16, -4.7), (19.5, -2.9), (22, 0.2)]  # the cutting edge
    ZB = [(-8, -2.9), (-6, -3.2), (11, -3.2), (16, -2.5), (19.5, -0.9), (22, 0.6)]  # where the grind starts
    ZT = [(-8, 3.9), (9, 3.9), (12, 4.7), (15, 4.7), (22, 0.95)]  # the back

    def stations(y0, y1):
        return sorted({y0, y1} | {y for c in (ZE, ZB, ZT) for y, _ in c if y0 < y < y1})

    def strip(ch, y0, y1, lo, hi, hx, c=0.14):
        """A piece of the blade between two curves of z, x from -hx to hx, chamfered."""
        p.loft(
            ch,
            F,
            [
                [
                    (x, y, z)
                    for x, z in (
                        (-hx + c, lo(y)),
                        (hx - c, lo(y)),
                        (hx, lo(y) + c),
                        (hx, hi(y) - c),
                        (hx - c, hi(y)),
                        (-hx + c, hi(y)),
                        (-hx, hi(y) - c),
                        (-hx, lo(y) + c),
                    )
                ]
                for y in stations(y0, y1)
            ],
            True,
        )

    # ---- the bare edge: a broad bright grind down to a thin line, one piece to the tip
    def hone(y):
        return curve(ZE, y) + (curve(ZB, y) - curve(ZE, y)) * 0.42

    p.loft(
        "Detail",
        F,
        [
            [(x, y, z) for x, z in ((-0.62, curve(ZB, y)), (0.62, curve(ZB, y)), (0.5, hone(y)), (0.05, curve(ZE, y)), (-0.05, curve(ZE, y)), (-0.5, hone(y)))]
            for y in stations(-8, 22)
        ],
        True,
    )
    # a dark groove between the grind and the armor, and the line where the honing starts
    for x in (-0.64, 0.64):
        pipe(p, "Hardware", [(x, y, curve(ZB, y) - 0.04) for y in stations(-8, 20.6)], 0.13, 6, 1)
    for x in (-0.51, 0.51):
        pipe(p, "Secondary", [(x, y, hone(y)) for y in stations(-8, 21.0)], 0.06, 6, 1)
    # ---- the dark core: a lower web, and the machinery between the plates
    strip("Hardware", -8, 20.2, lambda y: curve(ZB, y) - 0.05, lambda y: min(curve(ZB, y) + 1.5, curve(ZT, y)), 0.55)
    strip("Hardware", 13.0, 21.0, lambda y: curve(ZB, y) + 1.2, lambda y: curve(ZT, y) - 0.3, 0.5)
    # the middle: a solid web with dark olive cooling panels, slanted louvres in each
    strip("Hardware", -8, 14.0, lambda y: curve(ZB, y) + 1.2, lambda y: curve(ZT, y) - 1.2, 0.55)
    for y0, y1 in ((-7.7, -1.9), (-1.6, 4.2), (4.5, 10.3), (10.6, 16.4)):
        for s in (-1, 1):
            P = [
                (s * y, z)
                for y, z in (
                    (y0, -0.95),
                    (y0 + 0.5, -1.4),
                    (y1 - 0.5, -1.4),
                    (y1, -0.95),
                    (y1, curve(ZT, y1) - 1.9),
                    (y1 - 0.5, curve(ZT, y1) - 1.45),
                    (y0 + 0.5, curve(ZT, y0) - 1.45),
                    (y0, curve(ZT, y0) - 1.9),
                )
            ]
            p.slab("Secondary", FR((s * 0.5, 0, 0), (s, 0, 0), Z), P if s > 0 else P[::-1], 0.34, 0.1)
            ym = (y0 + y1) / 2
            for k in (-1.35, 0, 1.35):
                L = [(ym + k - 0.75, -0.75), (ym + k - 0.05, -0.75), (ym + k + 0.75, 1.45), (ym + k + 0.05, 1.45)]
                L = [(s * y, z) for y, z in L]
                p.slab("Hardware", FR((s * 0.82, 0, 0), (s, 0, 0), Z), L if s > 0 else L[::-1], 0.14, 0.04)
            for y in (y0 + 0.55, y1 - 0.55):
                for z in (-0.75, 1.5):
                    flush(p, FR((s * 0.84, y, z), (s, 0, 0), Z), 0, 0, 0, 0.19)
    # ---- the thick back: separate olive blocks with exact gaps over a dark spine
    strip("Hardware", -8, 20.4, lambda y: curve(ZT, y) - 1.8, lambda y: curve(ZT, y) - 0.45, 0.7)
    for y0, y1 in ((-7.8, -2.2), (-1.9, 3.7), (4.0, 9.6), (9.9, 15.3), (15.6, 21.2)):
        strip("Primary", y0, y1, lambda y: curve(ZT, y) - min(2.0, 0.55 + (curve(ZT, y) - curve(ZB, y)) * 0.4), lambda y: curve(ZT, y), 1.25, 0.3)
        for s in (-1, 1):
            for y in (y0 + 0.7, (y0 + y1) / 2, y1 - 0.7):
                flush(p, FR((s * 1.25, y, curve(ZT, y) - 0.75), (s, 0, 0), Z), 0, 0, 0, 0.2)
        # cooling fins cut across the top of each block
        ym = (y0 + y1) / 2
        for k in (-1.0, 0, 1.0):
            strip("Secondary", ym + k - 0.22, ym + k + 0.22, lambda y: curve(ZT, y) - 0.15, lambda y: curve(ZT, y) + 0.4, 0.95, 0.1)

    # ---- faceted plates on both flats just above the grind, exact gaps between them
    def side(s, pts):
        P = [(s * y, z) for y, z in pts]
        return P if s > 0 else P[::-1]

    for s in (-1, 1):
        f = FR((s * 0.5, 0, 0), (s, 0, 0), Z)  # u = s * y, v = z
        for y0, y1 in ((-7.7, -1.4), (-1.1, 5.2), (5.5, 11.8), (12.1, 17.4)):
            lo0, lo1 = curve(ZB, y0) + 0.12, curve(ZB, y1) + 0.12
            hi = -1.25
            h0, h1 = max(hi, lo0 + 1.5), max(hi, lo1 + 1.5)
            p.slab(
                "Primary",
                f,
                side(
                    s,
                    [
                        (y0, lo0 + 0.45),
                        (y0 + 0.45, lo0),
                        (y1 - 0.45, lo1),
                        (y1, lo1 + 0.45),
                        (y1, h1 - 0.45),
                        (y1 - 0.45, h1),
                        (y0 + 0.45, h0),
                        (y0, h0 - 0.45),
                    ],
                ),
                0.55,
                0.16,
            )
            mid = (lo0 + h0 + lo1 + h1) / 4
            o = FR((s * 1.05, (y0 + y1) / 2, mid), (s, 0, 0), Z)
            for u in (-(y1 - y0) / 2 + 0.55, -(y1 - y0) / 6, (y1 - y0) / 6, (y1 - y0) / 2 - 0.55):
                y = (y0 + y1) / 2 + u
                flush(p, FR((s * 1.05, y, curve(ZB, y) + 0.5), (s, 0, 0), Z), 0, 0, 0, 0.18)
        # the tip plate
        p.slab(
            "Secondary",
            f,
            side(
                s,
                [
                    (17.0, curve(ZB, 17.0) + 0.2),
                    (19.4, curve(ZB, 19.4) + 0.25),
                    (20.8, curve(ZB, 20.8) + 0.3),
                    (19.8, curve(ZT, 19.8) - 0.35),
                    (17.0, curve(ZT, 17.0) - 0.4),
                ],
            ),
            0.5,
            0.14,
        )
        for y, z in ((17.6, -0.6), (17.6, 2.4), (19.3, 0.5)):
            flush(p, FR((s * 1.0, y, z), (s, 0, 0), Z), 0, 0, 0, 0.17)
        # stencil and arrows on the flats
        p.slab("Secondary", f, side(s, [(0.7, -3.0), (4.9, -3.0), (4.9, -1.2), (0.7, -1.2)]), 0.66, 0.08)
        stencil(p, FR((s * 1.17, 2.8, -2.12), (s, 0, 0), Z), "5-04", 1.4)
        chevrons(p, FR((s * 1.06, 8.7, -2.0), (s, 0, 0), Z) if s > 0 else frame((s * 1.06, 8.7, -2.0), (0, 1, 0), (0, 0, -1)), 3, 1.0)
        p.slab("Accent", f, side(s, [(13.0, -1.9), (13.6, -1.95), (14.4, -1.2), (13.8, -1.2)]), 0.62, 0.03)
        p.slab("Accent", f, side(s, [(14.2, -1.95), (14.8, -2.0), (15.6, -1.2), (15.0, -1.2)]), 0.62, 0.03)
    # lifting eyes on the back
    for y in (0.9, 12.6):
        eye(p, (0, y, curve(ZT, y) + 0.2), Z, 0.7, Y)

    # ---- the drive at the root: a gear box with ribbed covers, latches, a clamp that holds the blade
    def beam(ch, y0, y1, x0, x1, z0, z1, c=0.25):
        p.loft(
            ch, F, [[(x, y, z) for x, z in box(x0 + i, z0 + i, x1 - i, z1 - i, c)] for y, i in ((y0, 0.14), (y0 + 0.14, 0), (y1 - 0.14, 0), (y1, 0.14))], True
        )

    beam("Hardware", -19.6, -10.4, -1.15, 1.15, -4.3, 4.3, 0.4)
    for s in (-1, 1):
        ribbed(p, FR((s * 1.15, -15.0, -0.2), (s, 0, 0), Z), 8.2, 6.4, "Primary", 0.42, 4)
        for y in (-17.6, -12.4):
            latch(p, FR((s * 1.56, y, 2.75), (s, 0, 0), Z), 0.6)
        p.slab("Hardware", FR((s * 1.55, -15.0, -0.3), (s, 0, 0), Z), box(-2.7, -1.25, 2.7, 1.25, 0.3), 0.34, 0.06)
        stencil(p, FR((s * 1.9, -15.0, -0.3), (s, 0, 0), Z), "705", 1.75)
    # cooling fins over and under the box
    for y in (-18.4, -17.0, -15.6, -14.2, -12.8, -11.4):
        for z in (4.55, -4.55):
            beam("Detail", y - 0.18, y + 0.18, -1.4, 1.4, z - 0.45, z + 0.45, 0.2)
    for y in (-19.0, -10.9):
        beam("Secondary", y - 0.55, y + 0.55, -1.55, 1.55, -5.1, 5.1, 0.5)
        for s in (-1, 1):
            for z in (-4.0, -2.0, 2.0, 4.0):
                flush(p, FR((s * 1.55, y, z), (s, 0, 0), Z), 0, 0, 0, 0.2)
    eye(p, (0, -19.0, 4.95), Z, 0.65, Y)
    eye(p, (0, -10.9, 4.95), Z, 0.65, Y)
    # the clamp: two faceted jaws over the blade root, big flush bolts
    beam("Hardware", -10.5, -6.6, -0.9, 0.9, -4.2, 4.2, 0.3)
    for s in (-1, 1):
        f = FR((s * 0.85, -8.2, -0.1), (s, 0, 0), Z)
        plate(p, f, 4.2, 8.4, "Secondary", 0.6, 0.9, False, False)
        for u in (-1.35, 1.35):
            for v in (-2.9, -1.0, 1.0, 2.9):
                flush(p, f, u, v, 0.6, 0.24)
        p.slab("Primary", f, box(-0.8, -2.4, 0.8, 2.4, 0.35), 0.85, 0.16)
        for v in (-1.5, 0, 1.5):
            flush(p, f, 0, v, 0.85, 0.24)
    # rams from the box to the clamp, and two armored hoses
    for z in (3.2, -3.2):
        p.piston((0, -11.0, z * 1.45), (0, -6.4, z * 1.2), 0.42, 0.5)
    for s in (-1, 1):
        braid(p, [(s * 1.2, -18.3, -3.9), (s * 1.7, -16.0, -4.7), (s * 1.65, -11.6, -4.6), (s * 1.0, -9.6, -3.9)], 0.22, "Hardware")
    # ---- the round bearing against the mech, behind
    spun(p, "Secondary", (0, -19.5, 0), (0, -20.5, 0), [(0, 1.75), (0.2, 2.0), (0.8, 2.0), (1, 1.8)], 8)
    boltring(p, (0, -20.52, 0), X, Z, 1.5, 8, 0.2, TAU / 16)
    spun(p, "Hardware", (0, -20.4, 0), (0, -22.0, 0), [(0, 1.4), (0.3, 1.15), (0.7, 1.15), (1, 1.6)], 24)
    b.shine = dict(Primary=(0.3, 0.5), Secondary=(0.3, 0.55), Accent=(0.1, 0.5), Detail=(0.85, 0.3), Hardware=(0.65, 0.45))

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
