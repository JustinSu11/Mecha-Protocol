"""Street blade: a polished cleaver edge under drilled and louvred cobalt cheeks with a twin stripe, a chrome pipe along the thick back, driven by a garage-built engine box with side pipes and coil-overs

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_street import V, anline, coilover, drilled, flush, header, look3, louvres, pipetip, rad, skin, vband

GRADE = "Street"
PAINTS = {
    "Primary": "#1f4fc4",
    "Secondary": "#eceef0",
    "Accent": "#c2c8d0",
    "Hardware": "#141519",
    "Detail": "#646a73",
    "Copper": "#a8743e",
    "Red": "#c32a22",
    "Foam": "#5a3fa8",
    "Ivory": "#eceef0",
}
MESHES = {
    "Hardware": [("*", ("Hardware",))],
    "Accent": [("*", ("Accent",))],
    "Secondary": [("*", ("Secondary",))],
    "Primary": [("*", ("Primary",))],
    "Detail": [("*", ("Copper",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (2.064, 22.224, 5.829)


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
    b = Remake("StreetBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main

    def plate(ch, pts, x0, x1):
        p.loft(ch, F, [[(x0, y, z) for y, z in pts], [(x1, y, z) for y, z in pts]], True)

    EDGE = [(-10, -3.7), (-4, -4.3), (3, -5.0), (10, -5.4), (14, -4.9), (17.5, -3.2), (20, -0.8), (22, 2.9)]
    GRIND = [(-10, -1.8), (-4, -2.3), (3, -2.9), (10, -3.2), (14, -2.8), (17.5, -1.3), (20, 0.7), (22, 2.9)]
    BACK = [(-10, 3.2), (-4, 3.3), (3, 3.45), (10, 3.6), (14, 3.7), (17.5, 4.9), (20, 4.0), (22, 2.9)]
    # ---- the one cutting edge: a wide polished grind down to a thin bright line
    for (y0, e0), (y1, e1), (_, g0), (_, g1) in zip(EDGE, EDGE[1:], GRIND, GRIND[1:]):
        sect = lambda y, e, g: [(0.52, y, g + 0.02), (0.04, y, e), (-0.04, y, e), (-0.52, y, g + 0.02), (-0.3, y, g + 0.15), (0.3, y, g + 0.15)]
        p.loft("Accent", F, [sect(y0, e0, g0), sect(y1, e1, min(g1, 2.88) if y1 == 22 else g1)], True)
    # the honed line itself: a second, steeper bevel that catches the light
    for (y0, e0), (y1, e1), (_, g0), (_, g1) in zip(EDGE, EDGE[1:], GRIND, GRIND[1:]):
        for k in (1, -1):
            hone = lambda y, e, g: [(k * 0.02, y, e - 0.02), (k * 0.06, y, e - 0.02), (k * 0.26, y, e + (g - e) * 0.34), (k * 0.2, y, e + (g - e) * 0.34)]
            p.loft("Secondary", F, [hone(y0, e0, g0), hone(y1, e1, g1)], True)
    # ---- the dark body, with a bright ridge above the grind
    plate("Hardware", GRIND + BACK[::-1][1:], -0.36, 0.36)
    for s in (1, -1):
        pipe(p, "Detail", [(s * 0.45, y, z + 0.12) for y, z in GRIND[:-1]], 0.17, 14, 1)
    # ---- the thick back: a dark bar, chrome pipe on top of it, V-band clamps
    for (y0, z0), (y1, z1) in zip(BACK[:-1], BACK[1:]):
        if y1 <= 14:
            plate("Hardware", [(y0, z0 - 1.0), (y1, z1 - 1.0), (y1, z1 + 0.15), (y0, z0 + 0.15)], -0.95, 0.95)
    pipe(p, "Accent", [(0, -13.0, 3.3), (0, -11.0, 4.3), (0, -7, 4.25), (0, 3, 4.35), (0, 11.5, 4.45)], 0.7, 28, 3)
    for y0, y1, r0, r1, ch in (
        (11.5, 12.1, 0.72, 0.72, "Copper"),
        (12.1, 12.6, 0.72, 0.72, "Foam"),
        (12.6, 14.0, 0.76, 0.7, "Accent"),
        (14.0, 15.0, 0.7, 0.25, "Accent"),
    ):
        spun(p, ch, (0, y0, 4.45 + (y0 - 11.5) * 0.02), (0, y1, 4.45 + (y1 - 11.5) * 0.02), [(0, r0), (1, r1)], 20)
    for y in (-6.5, -0.5, 5.5, 10.8):
        vband(p, (0, y, 4.32), (0, 1, 0), 0.74, 0.36)
    # bolts in a row along the back, and a braided hose on each side of it, clipped on
    for s in (1, -1):
        for y in (-7.8, -5.2, -3.6, -2.0, 1.4, 3.0, 4.6, 7.0, 8.6, 12.4):
            z = rad(BACK, y) - 0.45
            spun(p, "Detail", (s * 0.9, y, z), (s * 1.2, y, z), [(0, 0.34), (0.6, 0.34), (1, 0.24)], 14)
            spun(p, "Hardware", (s * 1.15, y, z), (s * 1.26, y, z), [(0, 0.17), (1, 0.15)], 8)
        anline(p, [(s * 1.0, -9.0, 4.0), (s * 1.45, -5.0, 3.55), (s * 1.35, -0.5, 3.95), (s * 1.45, 4.5, 3.6), (s * 1.3, 9.0, 4.1), (s * 0.7, 11.8, 3.9)], 0.2)
    # cobalt heat shields on the pipe, drilled through to the chrome
    for y0, y1 in ((-5.7, -1.3), (0.3, 4.7), (6.3, 10.0)):
        skin(p, "Primary", [(y0, 0.72), (y1, 0.72)], 15, 165, 0.22, 0.04, 0, 4.32, seg=12)
        for y in (y0, y1 - 0.25):
            skin(p, "Accent", [(y, 0.72), (y + 0.25, 0.72)], 12, 168, 0.14, 0.24, 0, 4.32, seg=12)
        for a in (40, 90, 140):
            n = V(math.cos(math.radians(a)), 0, math.sin(math.radians(a)))
            for i in range(4):
                o = V(0, y0 + 0.75 + (y1 - y0 - 1.5) * i / 3, 4.32) + n * 0.98
                spun(p, "Detail", o - n * 0.06, o + n * 0.07, [(0, 0.3), (1, 0.26), (1, 0.18), (0, 0.16)], 14)
                spun(p, "Hardware", o - n * 0.04, o + n * 0.02, [(0, 0.19), (1, 0.19)], 14)
    # the clip point behind the tip, ground bright too
    plate("Accent", [(14.5, 3.4), (17.4, 4.75), (19.9, 3.9), (21.4, 3.05), (17.5, 3.5)], -0.45, 0.45)
    # ---- cheeks on both flat sides: drilled, louvred, drilled, with the twin white stripe over them
    for s in (1, -1):
        fr = frame((s * 0.34, 0, 0), (0, s, 0), Z)

        def side(pts):
            return [(s * y, z) for y, z in (pts if s > 0 else pts[::-1])]

        drilled(
            p,
            fr,
            side([(-8.6, -1.2), (-2.4, -1.7), (-1.6, -0.9), (-1.6, 1.3), (-2.4, 2.0), (-8.6, 1.9)]),
            [(s * y, z) for y, z in ((-7.3, -0.1), (-5.4, 0.5), (-5.4, -0.8), (-3.4, -0.1), (-3.3, 1.0))],
            0.46,
            "Primary",
            0.42,
        )
        louvres(p, frame((s * 0.34, 2.6, 0.0), (0, s, 0), Z), 7.2, 3.6, 3)
        drilled(
            p,
            fr,
            side([(6.8, -2.2), (13.4, -2.0), (17.0, -0.6), (19.6, 1.9), (17.0, 2.6), (7.6, 2.0), (6.8, 1.2)]),
            [(s * y, z) for y, z in ((8.6, -0.4), (10.9, -0.45), (13.2, -0.25), (15.5, 0.35), (17.4, 1.2))],
            0.62,
            "Primary",
            0.42,
        )
        for y, z in ((-8.0, 1.3), (-8.0, -0.7), (-2.3, -1.0), (7.5, -1.55), (7.5, 1.35), (18.5, 1.8), (13.4, -1.45)):
            flush(p, (s * 0.8, y, z), (s, 0, 0), 0.2)
        # twin stripe
        for dz, h in ((2.55, 0.46), (2.0, 0.2)):
            plate(
                "Secondary",
                [
                    (-9.0, dz - h / 2),
                    (14.2, dz + 0.25 - h / 2),
                    (16.6, dz + 0.8 - h / 2),
                    (16.0, dz + 0.8 + h / 2),
                    (14.2, dz + 0.25 + h / 2),
                    (-9.0, dz + h / 2),
                ],
                s * 0.34,
                s * 0.9,
            )
        # bolts along the grind
        for y in (-8, -5, -2, 1, 4, 7, 10, 13, 16):
            z = rad(GRIND, y) + 0.72
            flush(p, (s * 0.4, y, z), (s, 0, 0), 0.24)
    # ---- the root clamp: two cobalt jaws with bolts
    for y0, y1, d in ((-10.6, -9.2, 0), (-9.3, -8.6, -0.25)):
        for z0, z1 in ((1.2, 4.0), (-4.3, -1.2)):
            plate(
                "Primary",
                [(y0, z0 + 0.4), (y0 + 0.4, z0), (y1 - 0.4, z0), (y1, z0 + 0.4), (y1, z1 - 0.4), (y1 - 0.4, z1), (y0 + 0.4, z1), (y0, z1 - 0.4)],
                -1.35 - d,
                1.35 + d,
            )
    for s in (1, -1):
        for z in (3.0, 2.0, -2.0, -3.2):
            flush(p, (s * 1.38, -9.9, z), (s, 0, 0), 0.34)
        spun(p, "Accent", (s * 0.9, -9.9, 0.0), (s * 1.6, -9.9, 0.0), [(0, 1.2), (0.6, 1.2), (1, 0.95)], 28)
        spun(p, "Hardware", (s * 1.55, -9.9, 0), (s * 1.72, -9.9, 0), [(0, 0.6), (1, 0.55)], 14)
    # ---- the engine box
    core = [(-19.6, -2.6), (-18.4, -3.8), (-11.6, -3.8), (-10.2, -2.4), (-10.2, 2.4), (-11.6, 3.4), (-18.4, 3.4), (-19.6, 2.2)]
    plate("Hardware", core, -1.1, 1.1)
    for y in (-19.0, -12.0):
        plate("Hardware", [(y, -4.1), (y + 0.7, -4.1), (y + 0.7, 3.7), (y, 3.7)], -1.25, 1.25)
    for s in (1, -1):
        louvres(p, frame((s * 1.12, -15.1, 0.9), (0, s, 0), Z), 6.0, 4.0, 4)
        for dz, h in ((-1.55, 0.4), (-2.05, 0.18)):
            plate("Secondary", [(-18.0, dz - h / 2), (-12.2, dz - h / 2), (-12.2, dz + h / 2), (-18.0, dz + h / 2)], s * 1.05, s * 1.34)
        # headers into a polished side pipe that leaves towards the back
        header(p, [((s * 1.05, y, -2.0), (s * 1.55, y - 0.3, -2.5), (s * 1.3, y - 1.1, -3.45)) for y in (-11.0, -12.5, -14.0)], [None] * 3, 0.28)
        spun(p, "Accent", (s * 1.3, -11.6, -3.5), (s * 1.3, -16.6, -3.5), [(0, 0.2), (0.06, 0.48), (0.2, 0.62), (1, 0.64)], 24)
        vband(p, (s * 1.3, -16.4, -3.5), (0, -1, 0), 0.56, 0.3)
        pipetip(p, (s * 1.3, -16.6, -3.5), (0, -1, -0.12), 4.4, 0.6)
        anline(p, [(s * 1.0, -18.6, 2.6), (s * 1.6, -17.0, 4.2), (s * 1.5, -13.0, 4.4), (s * 0.7, -11.0, 3.8)], 0.22)
    # cooling fins across the back of the engine, and a filler cap on each side of them
    for i in range(7):
        y = -18.6 + i * 1.15
        plate("Detail", [(y, -3.0), (y + 0.3, -3.0), (y + 0.3, 3.95), (y, 3.95)], -1.18, 1.18)
    # ---- coil-overs above and below: they drive the blade
    coilover(p, (0, -19.2, 4.2), (0, -10.4, 5.0), 0.72)
    coilover(p, (0, -18.6, -4.9), (0, -8.8, -4.7), 0.72)
    for y, z0, z1 in ((-19.2, 2.8, 4.2), (-10.4, 3.0, 5.0), (-18.6, -4.9, -3.4), (-8.8, -4.7, -3.6)):
        plate("Accent", [(y - 0.4, z0), (y + 0.4, z0), (y + 0.4, z1), (y - 0.4, z1)], -0.3, 0.3)
    for s in (1, -1):
        for y in (-18.65, -11.65):
            for z in (-3.5, -1.8, 0.2, 1.8, 3.2):
                spun(p, "Accent", (s * 1.2, y, z), (s * 1.42, y, z), [(0, 0.33), (0.5, 0.33), (1, 0.26)], 14)
                spun(p, "Detail", (s * 1.4, y, z), (s * 1.55, y, z), [(0, 0.18), (1, 0.16)], 6)
    # ---- mount: a flange and the round black bearing
    plate("Hardware", [(-20.2, -3.6), (-19.3, -3.6), (-19.3, 3.6), (-20.2, 3.6)], -1.6, 1.6)
    for s in (1, -1):
        for z in (-3.0, 3.0):
            flush(p, (s * 1.62, -19.75, z), (s, 0, 0), 0.26)
    lug(p, (0, -21.8, 0), (0, -20.1, 0), 1.85)
    chips(p, 12, 7, "Primary", 0.5)
    # The game has six meshes and five paint names for a still part, so the small colours share the five big ones.
    for _n, part, _a, _t in b.nodes:
        part.bevel = 0  # sharp edges, as the game builds it: soft ones cost three times the triangles
        for src, dst in (("Red", "Copper"), ("Foam", "Primary"), ("Ivory", "Secondary"), ("Detail", "Hardware")):
            moved = bpy.data.meshes.new("m")
            part.mesh[src].to_mesh(moved)
            part.mesh[dst].from_mesh(moved)
            part.mesh[src].clear()
            bpy.data.meshes.remove(moved)
    look3(b)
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
