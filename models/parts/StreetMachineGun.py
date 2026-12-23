"""Street machine gun: six chrome barrels in two drilled cobalt discs, a slim hopped-up receiver with side pipes, a striped drum and belt

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_street import V, anline, coilover, drilled, header, look3, pipetip, twin, vband

GRADE = "Street"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {
    "Primary": "#1f4fc4",
    "Secondary": "#eceef0",
    "Accent": "#c2c8d0",
    "Hardware": "#141519",
    "Detail": "#c2c8d0",
    "Copper": "#a8743e",
    "Red": "#c32a22",
    "Foam": "#5a3fa8",
    "Ivory": "#eceef0",
}
MESHES = {
    "Detail": [("*", ("Detail",))],
    "Primary": [("*", ("Primary",))],
    "Hardware": [("*", ("Hardware",))],
    "Secondary": [("*", ("Ivory",))],
    "Accent": [("*", ("Copper",))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (3.784, 14.004, 4.142)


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
    b = Remake("StreetMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main
    # the game has five paint meshes: stripes share the springs' white, chrome and steel are one, the red and violet fittings are bronze
    import bmesh

    MERGE = (("Secondary", "Ivory"), ("Accent", "Detail"), ("Foam", "Copper"), ("Red", "Copper"))
    for src, dst in MERGE:
        p.mesh[src] = p.mesh[dst]

    def prism(ch, outline, y0, y1):
        p.loft(ch, F, [[(x, y0, z) for x, z in outline], [(x, y1, z) for x, z in outline]], True)

    def octo(w, h, c, cz=0.0):
        return [(x, z + cz) for x, z in ((-w, -h + c), (-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c))]

    def vent(q, f, w, h, n):
        q.slab("Primary", f, box(-w / 2, -h / 2, w / 2, h / 2, min(w, h) * 0.14), 0.24, 0.07)
        step = (h - 0.7) / n
        x = w / 2 - 0.6
        for i in range(n):
            y = -h / 2 + 0.35 + step * (i + 0.5)
            q.slab("Hardware", f @ Matrix.Translation((0, y - step * 0.12, 0.2)), box(-x, -step * 0.3, x, step * 0.25, step * 0.2), 0.09, 0.02)
            q.slab(
                "Primary",
                f @ Matrix.Translation((0, y + step * 0.14, 0.2)) @ Matrix.Rotation(math.radians(24), 4, "X"),
                box(-x - 0.1, -step * 0.28, x + 0.1, step * 0.24, step * 0.2),
                0.14,
                0,
            )
        nn = (f.to_3x3() @ V(0, 0, 1)).normalized()
        for i in (-1, 1):
            for j in (-1, 1):
                dot(q, f @ V(i * (w / 2 - 0.34), j * (h / 2 - 0.34), 0.24), nn)

    def dot(q, at, out, r=0.17):
        at, n_ = Vector(at), Vector(out).normalized()
        spun(q, "Detail", at - n_ * 0.08, at + n_ * 0.1, [(0, r * 1.25), (0.7, r * 1.25), (1, r)], 8)
        spun(q, "Hardware", at + n_ * 0.05, at + n_ * 0.13, [(0, r * 0.55), (1, r * 0.5)], 6)

    AZ = 0.7
    # ---- six thin barrels, clear air between them, heat tint and dark mouths
    spun(p, "Hardware", (0, -1.0, AZ), (0, 12.4, AZ), [(0, 0.42), (1, 0.42)], 14)
    for k in range(6):
        a = TAU * k / 6
        x, z = math.cos(a) * 1.3, AZ + math.sin(a) * 1.3
        for y0, y1, ch, r in (
            (-1.0, 11.6, "Accent", 0.36),
            (11.6, 12.2, "Copper", 0.36),
            (12.2, 12.55, "Foam", 0.36),
            (12.55, 13.7, "Accent", 0.36),
            (13.4, 13.95, "Detail", 0.48),
        ):
            spun(p, ch, (x, y0, z), (x, y1, z), [(0, r), (1, r)], 16)
        spun(p, "Hardware", (x, 13.9, z), (x, 14.0, z), [(0, 0.26), (1, 0.26)], 12)
    # the two holding discs: cobalt, chrome rim, drilled, a white band
    for y in (5.0, 10.6):
        spun(p, "Primary", (0, y - 0.45, AZ), (0, y + 0.45, AZ), [(0, 1.95), (0.2, 2.2), (0.8, 2.2), (1, 1.95)], 36)
        vband(p, (0, y, AZ), (0, 1, 0), 2.14, 0.42)
        for k in range(6):
            a = TAU * (k + 0.5) / 6
            n = V(math.cos(a), 0, math.sin(a))
            for s in (1, -1):
                dot(p, V(0, y + s * 0.45, AZ) + n * 1.55, (0, s, 0), 0.22)
    spun(p, "Accent", (0, 12.3, AZ), (0, 13.0, AZ), [(0, 0.75), (1, 0.5)], 20)
    # front bearing of the bundle
    spun(p, "Primary", (0, -1.6, AZ), (0, 0.9, AZ), [(0, 2.25), (0.6, 2.25), (0.8, 1.95), (1, 1.75)], 36)
    vband(p, (0, -0.5, AZ), (0, 1, 0), 2.25, 0.6)
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        dot(p, (math.cos(a) * 1.82, 0.85, AZ + math.sin(a) * 1.82), (0, 1, 0), 0.16)
    # cooling fins behind the first disc, chrome rails on the receiver corners, a muzzle tie
    for k in range(4):
        spun(p, "Hardware", (0, 1.4 + k * 0.46, AZ), (0, 1.66 + k * 0.46, AZ), [(0, 1.6), (0.25, 1.85), (0.75, 1.85), (1, 1.6)], 32)
    spun(p, "Detail", (0, 12.75, AZ), (0, 13.15, AZ), [(0, 0.9), (0.2, 1.05), (0.8, 1.05), (1, 0.9)], 28)
    for sx in (1, -1):
        for sz in (1, -1):
            pipe(p, "Detail", [(sx * 1.55, -11.0, AZ + sz * 1.85), (sx * 1.6, -2.0, AZ + sz * 1.9), (sx * 1.05, -0.6, AZ + sz * 1.5)], 0.2, 14, 4)
            for y in (-9.0, -6.8, -4.6, -2.6):
                spun(
                    p,
                    "Hardware",
                    (sx * 1.57, y - 0.2, AZ + sz * 1.88),
                    (sx * 1.57, y + 0.2, AZ + sz * 1.88),
                    [(0, 0.26), (0.25, 0.34), (0.75, 0.34), (1, 0.26)],
                    14,
                )
    for s_ in (1, -1):
        coilover(p, (0, 0.6, AZ + s_ * 2.0), (0, 4.6, AZ + s_ * 1.75), 0.34)
    # ---- slim receiver
    prism("Hardware", octo(1.7, 2.0, 0.65, AZ), -10.2, -1.4)
    for y0, y1 in ((-10.6, -9.8), (-6.2, -5.6), (-2.1, -1.4)):
        prism("Hardware", octo(1.95, 2.3, 0.75, AZ), y0, y1)
    # top cover: louvred cobalt with twin stripe, and a coil-over recoil damper above it
    vent(p, frame((0, -5.9, AZ + 2.05), Y, (-1, 0, 0)), 7.4, 2.5, 3)
    for x in (0.34, -0.34):
        p.slab("Secondary", frame((x, -5.9, AZ + 2.58), Y, (-1, 0, 0)), box(-3.2, -0.18, 3.2, 0.18, 0.07), 0.12, 0.03)
    coilover(p, (0, -10.4, 3.45), (0, -0.9, 3.25), 0.42)
    for y in (-10.2, -1.2):
        p.slab("Hardware", frame((-0.35, y - 0.3, AZ + 1.9), Y, Z), box(0, 0, 0.65, 1.0, 0.12), 0.7, 0.08)
    # side covers: drilled on +x above the feed, louvred on -x
    drilled(p, frame((1.75, -5.9, AZ + 0.75), Y, Z), box(-3.6, -0.85, 3.6, 0.85, 0.4), [(-2.4, 0), (-1.2, 0), (0, 0), (1.2, 0), (2.4, 0)], 0.34)
    vent(p, frame((-1.75, -7.9, AZ), (0, -1, 0), Z), 3.4, 3.0, 3)
    # ---- side pipes: three short headers into a chrome pipe on each side, heat-tinted tips at the back
    for s in (1, -1):
        ports = [((s * 1.7, y, AZ + 0.25), (s * 2.9, y - 0.2, AZ + 0.15), (s * 2.95, y - 1.0, -0.2)) for y in (-2.2, -3.4, -4.6)]
        if s < 0:
            ports = ports[:1]
        header(p, ports, [None] * len(ports), 0.26)
        spun(p, "Accent", (s * 2.95, -2.6, -0.2), (s * 2.95, -10.0, -0.2), [(0, 0.15), (0.05, 0.46), (0.18, 0.62), (1, 0.64)], 24)
        vband(p, (s * 2.95, -9.6, -0.2), (0, -1, 0), 0.63, 0.45)
        pipetip(p, (s * 2.95, -10.0, -0.2), (0, -1, 0), 2.9, 0.62)
        for y in (-3.6, -8.4):
            p.slab("Hardware", frame((s * 1.4 - 0.0 if s > 0 else s * 2.7, y - 0.25, -0.45), X, Z), box(0, 0, 1.3, 0.5, 0.1), 0.5, 0.06)
    # ---- the drum below: cobalt, twin stripes, V-bands, drilled cap in front
    DZ = -2.25
    DR = [(-9.0, 1.25), (-8.5, 1.6), (-3.6, 1.6), (-3.1, 1.25)]
    tubeD = lambda ch, prof, n=36: p.loft(ch, F, [[(math.cos(TAU * i / n) * r, y, DZ + math.sin(TAU * i / n) * r) for i in range(n)] for y, r in prof], True)
    tubeD("Primary", DR)
    for mid in (0, 180, 270):
        twin(p, DR, mid, 0.0, 0.0, DZ, -8.4, -3.7, 12)
    for y in (-8.5, -3.6):
        vband(p, (0, y, DZ), (0, 1, 0), 1.6, 0.46)
    spun(p, "Accent", (0, -3.15, DZ), (0, -2.7, DZ), [(0, 1.1), (0.6, 1.05), (1, 0.8)], 28)
    spun(p, "Red", (0, -2.75, DZ), (0, -2.35, DZ), [(0, 0.42), (1, 0.36)], 6)
    for k in range(6):
        a = TAU * k / 6
        spun(p, "Hardware", (math.cos(a) * 0.72, -2.8, DZ + math.sin(a) * 0.72), (math.cos(a) * 0.72, -2.62, DZ + math.sin(a) * 0.72), [(0, 0.2), (1, 0.2)], 10)
    p.slab("Hardware", frame((-0.8, -7.6, -1.6), X, Y), box(0, 0, 1.6, 3.2, 0.2), 0.7, 0.1)
    # ---- the belt: brass shells with red tips climbing from the drum into the feed on +x
    PTS = [(0.7, -3.55), (1.9, -3.5), (2.75, -2.8), (3.05, -1.7), (2.85, -0.6), (2.35, 0.25), (1.7, 0.6)]
    from kit.kit import _curve

    C = _curve([V(x, 0, z) for x, z in PTS], 6)
    L = [0]
    for u, v in zip(C, C[1:]):
        L.append(L[-1] + (v - u).length)

    def at(s):
        for i in range(1, len(C)):
            if L[i] >= s:
                return C[i - 1].lerp(C[i], (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1])), (C[i] - C[i - 1]).normalized()
        return C[-1], (C[-1] - C[-2]).normalized()

    BY = -4.9
    for k in range(int(L[-1] / 0.66)):
        c, t = at(0.3 + k * 0.66)
        c = c + V(0, BY, 0)
        spun(p, "Copper", c + V(0, -1.0, 0), c + V(0, 0.55, 0), [(0, 0.24), (0.08, 0.3), (0.9, 0.3), (1, 0.22)], 12)
        spun(p, "Accent", c + V(0, 0.55, 0), c + V(0, 0.95, 0), [(0, 0.21), (1, 0.2)], 10)
        spun(p, "Red", c + V(0, 0.95, 0), c + V(0, 1.4, 0), [(0, 0.2), (0.5, 0.16), (1, 0.03)], 10)
        spun(p, "Hardware", c + V(0, -0.45, 0) - t * 0.3, c + V(0, -0.45, 0) + t * 0.3, [(0, 0.34), (1, 0.34)], 10)
    # feed throat
    p.slab("Primary", frame((1.3, -6.4, 0.35), X, Z), box(0, 0, 1.1, 1.0, 0.3), 2.9, 0.16) if False else p.slab(
        "Primary", frame((1.3, -3.5, 0.3), X, Z), box(0, 0, 1.0, 1.0, 0.25), 2.8, 0.14
    )
    for y in (-4.1, -5.8):
        dot(p, (2.34, y, 0.8), (1, 0, 0), 0.2)
    # ---- the back: drive motor with fins, air horn with a mesh of bars, drilled plate, hoses
    prism("Primary", octo(2.1, 2.45, 0.8, AZ), -11.1, -10.5)
    prism("Accent", octo(1.75, 2.1, 0.7, AZ), -11.35, -11.05)
    spun(p, "Hardware", (0, -11.2, AZ), (0, -12.6, AZ), [(0, 1.3), (1, 1.3)], 28)
    for k in range(3):
        hoop_y = -11.6 - k * 0.36
        spun(p, "Detail", (0, hoop_y, AZ), (0, hoop_y - 0.18, AZ), [(0, 1.45), (0.2, 1.62), (0.8, 1.62), (1, 1.45)], 28)
    spun(p, "Accent", (0, -12.5, AZ), (0, -13.95, AZ), [(0, 1.1), (0.4, 1.05), (0.7, 1.35), (0.93, 1.75), (1, 1.7), (1, 1.45), (0.5, 0.95)], 32)
    spun(p, "Hardware", (0, -13.0, AZ), (0, -13.3, AZ), [(0, 1.0), (1, 1.0)], 24)
    for x in (-0.7, -0.23, 0.23, 0.7):
        h = math.sqrt(2.1 - x * x)
        pipe(p, "Detail", [(x, -13.85, AZ - h), (x, -13.85, AZ + h)], 0.08, 6, 1)
    vband(p, (0, -12.35, AZ), (0, -1, 0), 1.15, 0.4)
    for x in (-1.4, 1.4):
        for z in (-1.6, 1.6):
            dot(p, (x, -11.4, AZ + z), (0, -1, 0), 0.2)
    for s in (1, -1):
        anline(p, [(s * 1.2, -10.9, AZ + 2.0), (s * 2.3, -10.4, AZ + 2.4), (s * 2.4, -7.6, AZ + 2.2), (s * 1.7, -6.0, AZ + 1.75)], 0.2)
    anline(p, [(-1.2, -10.9, -1.3), (-1.9, -10.6, -2.8), (-2.0, -9.6, -3.0), (-1.2, -8.6, -2.6)], 0.2)
    # ---- the round black bearing on -x
    spun(p, "Primary", (-1.7, -4.3, AZ), (-2.3, -4.3, AZ), [(0, 2.1), (0.6, 2.1), (1, 1.85)], 32)
    spun(p, "Hardware", (-2.2, -4.3, AZ), (-4.0, -4.3, AZ), [(0, 1.45), (0.2, 1.2), (0.55, 1.2), (0.65, 1.7), (0.95, 1.7), (1, 1.55)], 32)
    vband(p, (-2.75, -4.3, AZ), (-1, 0, 0), 1.24, 0.45)
    for k in range(6):
        a = TAU * k / 6
        dot(p, (-2.32, -4.3 + math.cos(a) * 1.72, AZ + math.sin(a) * 1.72), (-1, 0, 0), 0.15)
    chips(p, 12, 3, "Primary", 0.5)
    for src, dst in MERGE:
        p.mesh[src] = bmesh.new()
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
