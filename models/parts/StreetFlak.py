"""Street flak gun: two short chrome-coned barrels in cobalt jackets on recoil coils, a garage-built twin receiver, two stepped clips of big shells, side pipes

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_street import V, anline, coilover, drilled, flush, header, look3, louvres, pipetip, skin, twin, vband

GRADE = "Street"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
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
    "Detail": [("*", ("Copper",))],
    "Primary": [("*", ("Primary",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (6.074, 15.004, 7.04)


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
    b = Remake("StreetFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main
    k0 = b.node("keep")

    def prism(ch, outline, y0, y1):
        p.loft(ch, F, [[(x, y0, z) for x, z in outline], [(x, y1, z) for x, z in outline]], True)

    def octa(cx, cz, hx, hz, c):
        return [
            (cx - hx + c, cz - hz),
            (cx + hx - c, cz - hz),
            (cx + hx, cz - hz + c),
            (cx + hx, cz + hz - c),
            (cx + hx - c, cz + hz),
            (cx - hx + c, cz + hz),
            (cx - hx, cz + hz - c),
            (cx - hx, cz - hz + c),
        ]

    GUNS = ((-1.0, -2.3), (2.9, 2.3))
    JACKET = [(4.3, 1.25), (4.8, 1.6), (7.8, 1.6), (8.3, 1.25)]
    for gx, gz in GUNS:
        at = lambda y: V(gx, y, gz)
        spun(p, "Hardware", at(-2), at(7.9), [(0, 1.05), (1, 1.0)], 20)
        spun(p, "Detail", at(7.9), at(11.0), [(0, 0.98), (1, 0.95)], 20)
        # breech collar and recoil spring round the barrel
        spun(p, "Accent", at(0.6), at(1.5), [(0, 1.4), (0.25, 1.75), (0.75, 1.75), (1, 1.4)], 28)
        coil(p, "Ivory", at(1.5), at(4.2), 1.38, 5, 0.25, 6, 10)
        spun(p, "Red", at(4.1), at(4.6), [(0, 1.5), (0.2, 1.8), (0.8, 1.8), (1, 1.5)], 28)
        # vented cobalt jacket with the twin stripe on top, bottom and the outer side
        for a0 in (0, 90, 180, 270):
            skin(p, "Primary", JACKET, a0 - 38, a0 + 38, 0.24, 0, gx, gz, seg=5)
        for mid in (20 if gx > 0 else 200, 90, 270):
            twin(k0, JACKET, mid, 0.27, gx, gz, 4.9, 7.7, 11)
        for k in range(4):
            a = math.radians(45 + 90 * k)
            n = V(math.cos(a), 0, math.sin(a))
            for y in (5.4, 7.2):
                spun(p, "Detail", at(y) + n * 0.95, at(y) + n * 1.45, [(0, 0.42), (0.7, 0.42), (1, 0.34)], 12)
                spun(p, "Hardware", at(y) + n * 1.4, at(y) + n * 1.48, [(0, 0.24), (1, 0.22)], 10)
        vband(p, at(9.3), (0, 1, 0), 1.05, 0.5)
        # the wide flash cone: chrome, straw, violet heat tint, rolled lip and a dark mouth
        for y0, y1, r0, r1, ch in (
            (10.6, 11.2, 1.05, 1.15, "Accent"),
            (11.2, 12.7, 1.15, 1.52, "Accent"),
            (12.7, 13.3, 1.52, 1.7, "Copper"),
            (13.3, 13.8, 1.7, 1.84, "Foam"),
            (13.8, 14.5, 1.84, 2.02, "Accent"),
        ):
            spun(p, ch, at(y0), at(y1), [(0, r0), (1, r1)], 32)
        spun(p, "Accent", at(14.4), at(15.0), [(0, 2.02), (0.35, 2.24), (0.8, 2.24), (1, 2.08), (1, 1.72), (0, 1.62)], 28)
        spun(p, "Hardware", at(14.85), at(12.0), [(0, 1.73), (1, 0.7), (1, 0.2)], 24)
        for k in range(6):
            a = TAU * k / 6
            n = V(math.cos(a), 0, math.sin(a))
            pipe(p, "Detail", [at(10.7) + n * 1.2, at(12.7) + n * 1.66, at(14.5) + n * 2.15], 0.16, 8, 2)
        # breech cap at the back
        spun(p, "Accent", at(-13.0), at(-14.3), [(0, 1.5), (0.5, 1.45), (0.8, 1.15), (1, 0.9)], 28)
        vband(p, at(-13.2), (0, -1, 0), 1.45, 0.45)
        spun(p, "Red", at(-14.2), at(-14.95), [(0, 0.6), (0.6, 0.6), (1, 0.4)], 8)
    # front bridge tying both barrels together
    pipe(p, "Accent", [V(-1.0, 9.3, -2.3), V(0.95, 9.3, 0), V(2.9, 9.3, 2.3)], 0.48, 14, 1)
    spun(p, "Hardware", (0.95, 8.7, 0), (0.95, 9.9, 0), [(0, 0.6), (0.2, 0.85), (0.8, 0.85), (1, 0.6)], 16)
    # ---- receiver: dark machinery between cobalt covers
    prism("Hardware", octa(0.7, 0, 3.9, 3.7, 1.3), -12.6, -1.4)
    for y0, y1 in ((-13.2, -12.2), (-7.6, -6.9), (-2.0, -0.9)):
        prism("Hardware", octa(0.7, 0, 4.25, 4.05, 1.45), y0, y1)
    prism("Detail", octa(0.7, 0, 4.4, 4.2, 1.55), -1.2, -0.75)
    # cradle: two heavy cobalt cheeks and the barrel face
    prism("Primary", octa(0.7, 0, 4.5, 3.6, 1.6), -0.9, 0.8)
    for k in (-1, 1):
        p.slab(
            "Primary", frame((0.7 + k * 4.45, -0.5, 0), (0, k, 0), Z), box(-0.2, -2.2, 3.4, 2.2, 1.0) if k > 0 else box(-3.4, -2.2, 0.2, 2.2, 1.0), 0.55, 0.14
        )
        for y, z in ((0, 1.4), (0, -1.4), (2.2, 0)):
            spun(p, "Detail", (0.7 + k * 4.95, -0.5 + y, z), (0.7 + k * 5.25, -0.5 + y, z), [(0, 0.36), (0.6, 0.36), (1, 0.2)], 14)
    # +x side cover, drilled, with the stripes; -x side louvred
    drilled(
        p,
        frame((4.6, -7.3, 0.7), Y, Z),
        box(-4.9, -1.9, 4.9, 2.2, 0.9),
        [(-3.0, 0.9), (-1.0, 0.9), (1.0, 0.9), (3.0, 0.9), (-2.0, -0.35), (0, -0.35), (2.0, -0.35)],
        0.52,
    )
    for v in (-1.3, 1.9):
        for u in (-4.1, 4.1):
            flush(p, (4.93, -7.3 + u, 0.7 + v), (1, 0, 0), 0.2)
    for z, h in ((-1.3, 0.55), (-2.0, 0.26)):
        p.slab("Secondary", frame((4.86, -7.3, z), Y, Z), box(-4.2, -h / 2, 4.2, h / 2, 0.05), 0.14, 0.03)
    louvres(p, frame((-3.25, -10.6, 0), (0, -1, 0), Z), 3.6, 4.8, 5)
    louvres(p, frame((-3.25, -1.9, 0.9), (0, -1, 0), Z), 2.6, 4.4, 4)
    # ---- shell clips above and below, stepped so every shell shows from the side
    for s in (1, -1):
        for i, x in enumerate((-2.3, -0.6, 1.1, 2.8)):
            z = s * (6.15 - i * 0.42)
            spun(p, "Detail", (x, -11.9, z), (x, -11.4, z), [(0, 0.66), (0.3, 0.84), (1, 0.84)], 20)
            spun(p, "Copper", (x, -11.4, z), (x, -5.0, z), [(0, 0.76), (0.04, 0.68), (0.08, 0.76), (0.82, 0.74), (1, 0.58)], 16)
            spun(p, "Accent", (x, -5.05, z), (x, -4.0, z), [(0, 0.6), (1, 0.62)], 20)
            spun(p, "Red" if i % 2 == 0 else "Foam", (x, -4.0, z), (x, -1.4, z), [(0, 0.62), (0.3, 0.58), (0.65, 0.42), (0.9, 0.2), (1, 0.08)], 16)
        for y in (-10.2, -6.4):
            pts = (
                [(-3.3, y, s * 5.9)]
                + [(x, y, s * (6.15 - i * 0.42 + 0.62)) for i, x in enumerate((-2.3, -0.6, 1.1, 2.8))]
                + [(3.9, y, s * 4.6), (4.2, y, s * 3.5)]
            )
            pipe(p, "Accent", pts, 0.27, 14, 1)
            for i, x in enumerate((-2.3, -0.6, 1.1, 2.8)):
                z = s * (6.15 - i * 0.42)
                spun(p, "Hardware", (x, y - 0.35, z), (x, y + 0.35, z), [(0, 0.76), (0.2, 0.86), (0.8, 0.86), (1, 0.76)], 16)
                p.slab("Primary", frame((x - 0.8, y - 0.5, min(s * 3.4, z - s * 0.5)), X, Y), box(0, 0, 1.6, 1.0, 0.15), abs(z - s * 0.5 - s * 3.4), 0.1)
        # feed tray under each clip, with the stripes
        f = frame((0.6, -6.4, s * 3.6), X, Y) if s > 0 else frame((0.6, -6.4, s * 3.6), Y, X)
        p.slab("Primary", f, box(-3.7, -6.0, 3.7, 6.0, 1.0) if s > 0 else box(-6.0, -3.7, 6.0, 3.7, 1.0), 0.5, 0.12)
        for dx in (-0.4, 0.4):
            p.slab(
                "Secondary",
                frame((1.0 + dx - 0.25, -0.9, s * 3.95 + s * 0.0), X, Y) if False else frame((0.7 + dx - 0.25, -1.2, min(s * 4.0, s * 4.28)), X, Y),
                box(0, 0, 0.5, 2.4, 0.08),
                0.28,
                0.03,
            )
        spun(p, "Hardware", (-3.2, -0.4, s * 4.2), (4.4, -0.4, s * 4.2), [(0, 0.55), (1, 0.55)], 16)
        for x in (-3.3, 4.5):
            spun(p, "Accent", (x - 0.3, -0.4, s * 4.2), (x + 0.3, -0.4, s * 4.2), [(0, 0.6), (0.2, 0.82), (0.8, 0.82), (1, 0.6)], 16)
    # ---- side pipe on +x, low, with headers out of the receiver
    PX, PZ = 4.9, -3.2
    header(p, [((4.0, y, -1.5), (5.2, y - 0.4, -1.7), (PX, y - 1.3, PZ + 0.5)) for y in (-2.6, -4.3, -6.0)], [None] * 3, 0.42)
    spun(p, "Accent", (PX, -1.6, PZ), (PX, -9.4, PZ), [(0, 0.25), (0.05, 0.7), (0.18, 0.95), (1, 0.97)], 28)
    vband(p, (PX, -9.2, PZ), (0, -1, 0), 0.97)
    pipetip(p, (PX, -9.4, PZ), (0, -1, 0), 4.8, 0.97)
    for y in (-4.8, -8.0):
        p.slab("Hardware", frame((3.4, y - 0.3, PZ - 0.2), X, Z), box(0, 0, 1.6, 0.5, 0.1), 0.6, 0.08)
    # ---- the back: drilled plate, coil-overs, hoses
    BP = [(-2.9, -2.9), (-1.0, -3.7), (2.6, -1.0), (2.9, 2.9), (1.0, 3.7), (-2.6, 1.0)]
    drilled(p, frame((0.95, -13.2, 0), X, Z), BP, [(-1.6, 1.0), (0, 0), (1.6, -1.0)], 0.48)
    for x, z in BP:
        spun(p, "Detail", (0.95 + x * 0.84, -13.45, z * 0.84), (0.95 + x * 0.84, -13.75, z * 0.84), [(0, 0.34), (0.6, 0.34), (1, 0.2)], 14)
    coilover(p, (-2.2, -13.9, 2.4), (-2.2, -13.9, -3.4), 0.55)
    coilover(p, (4.1, -13.9, 3.4), (4.1, -13.9, -2.4), 0.55)
    for a in ((-2.2, 2.4), (-2.2, -3.4), (4.1, 3.4), (4.1, -2.4)):
        spun(p, "Detail", (a[0], -14.0, a[1]), (a[0], -12.8, a[1]), [(0, 0.4), (1, 0.4)], 12)
    # ---- mount
    lug(p, (-6, -5.6, 0), (-4.2, -5.6, 0), 3.0)
    spun(p, "Hardware", (-4.3, -5.6, 0), (-3.0, -5.6, 0), [(0, 2.2), (1, 2.4)], 24)
    for s in (1, -1):
        anline(p, [(-3.2, -3.4, s * 1.8), (-4.4, -1.8, s * 2.6), (-3.4, 0.0, s * 2.6), (-2.6, 1.0, s * 1.6)], 0.24)
        anline(p, [(-2.9, -12.6, s * 2.6), (-4.3, -11.0, s * 2.9), (-4.4, -8.6, s * 2.6), (-3.2, -7.6, s * 2.9)], 0.24)
    # rows of flush bolts on the receiver bands and round the recoil collars
    for y in (-12.7, -7.25, -1.45):
        for z in (-2.2, -0.75, 0.75, 2.2):
            for x, k in ((4.95, 1), (-3.55, -1)):
                flush(p, (x, y, z), (k, 0, 0), 0.18)
    for gx, gz in GUNS:
        for i in range(10):
            a = TAU * i / 10
            n = V(math.cos(a), 0, math.sin(a))
            flush(p, V(gx, 1.05, gz) + n * 1.72, n, 0.15)
            flush(p, V(gx, -13.55, gz) + n * 1.45, n, 0.13)
    chips(p, 14, 5, "Primary", 0.5)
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
