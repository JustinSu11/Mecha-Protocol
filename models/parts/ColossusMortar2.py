"""Magma Pipe: an iron pipe full of fire inside cracked rock plates that stand open around it, held by two slab cheeks on a low
round crater of broken rock with a lava pool.

References on the reference sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle
(photo by aydogmus, CC BY), garrison gun on its slide (photo by vxla, CC BY). y is forward."""

import random

import bmesh

from kit.remake import *  # noqa: F403
from parts.ColossusMortar import T, TUBE, beam, bore, make
from parts.SiegeLauncher import E, V, pin, ram, ring, rivet, rod
from parts.SiegeMortar import disc, side

GRADE = "Colossus"
PAINTS = {"Primary": "#6b5446", "Secondary": "#33404d", "Accent": "#d9a032", "Hardware": "#17191c", "Detail": "#8f969e"}
MESHES = {c: [("*", (c,))] for c in (*PAINTS, "Glow")}
GLOW = "#c09a50"  # pale, so that the fire's shades can go from dark red to yellow on it
PLAIN = 9000

PIVOT = 9.4
dice = random.Random(5)


def rock(k, ch, rows, thick):
    """A slab of rock in the flat pipe. `rows` run from the breech to the mouth: (y, [(angle, radius), ...]), with as many
    points in each row. Its faces stay flat, so that it looks broken."""
    bm = k.mesh[ch]
    outer = [[bm.verts.new(E(d) * r + Vector((0, y + dy, 0))) for d, r, dy in row] for y, row in rows]
    inner = [[bm.verts.new(E(d) * (r - thick) + Vector((0, y + dy, 0))) for d, r, dy in row] for y, row in rows]
    m, n = len(rows), len(rows[0][1])
    for i in range(m - 1):
        for j in range(n - 1):
            for grid, flip in ((outer, False), (inner, True)):
                a, b, c, d = grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]
                for tri in ((a, b, c), (a, c, d)):
                    bm.faces.new(tri[::-1] if flip else tri)
    edge = [(0, j) for j in range(n)] + [(i, n - 1) for i in range(1, m)] + [(m - 1, j) for j in range(n - 2, -1, -1)] + [(i, 0) for i in range(m - 2, 0, -1)]
    for (i, j), (p, q) in zip(edge, edge[1:] + edge[:1]):
        bm.faces.new((outer[p][q], outer[i][j], inner[i][j], inner[p][q]))


def heat(at, _normal):
    """The fire is yellow in the middle of the pipe and dark red at its two ends, in soft patches. The shades multiply GLOW."""
    q = TUBE.inverted() @ Vector(at)
    way = 0.55
    if math.hypot(q.x, q.z) < 5.8 and -17 < q.y < 1:
        way = 1.12 - abs(q.y + 7.4) / 5.8 + (flicker(at, 0.55) - 0.5) * 0.45
    steps = ((0.3, 0.015, 0.0), (0.65, 0.08, 0.005), (0.9, 0.3, 0.03), (1.0, 0.62, 0.12), (1.0, 1.0, 0.55))
    way = min(max(way, 0), 1) * (len(steps) - 1)
    i = min(int(way), len(steps) - 2)
    return tuple(a + (b - a) * (way - i) for a, b in zip(steps[i], steps[i + 1]))


SHADES = {"Glow": heat}


def layer(k, ch, surface, cols, low, high, lift):
    """A step of rock on a face. `surface(u, v, up)` is a point on the face, `cols` are the places across it, `low` and `high` the two
    edges along it at each place. The sides slope, so that every edge is cut."""
    bm = k.mesh[ch]
    last = len(cols) - 1
    rows = (0.0, 0.5, 1.0)

    def point(i, t, top):
        u, a, b = cols[i], low[i], high[i]
        if top:
            u += 0.14 if i == 0 else -0.14 if i == last else 0
            a, b = a + 0.1, b - 0.1
        return bm.verts.new(surface(u, a + (b - a) * t, lift if top else -0.25))

    outer = [[point(i, t, True) for i in range(last + 1)] for t in rows]
    inner = [[point(i, t, False) for i in range(last + 1)] for t in rows]
    made = []
    for i in range(len(rows) - 1):
        for j in range(last):
            for grid, flip in ((outer, False), (inner, True)):
                a, b, c, d = grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]
                for tri in ((a, b, c), (a, c, d)):
                    made.append(bm.faces.new(tri[::-1] if flip else tri))
    m, n = len(rows), last + 1
    edge = [(0, j) for j in range(n)] + [(i, n - 1) for i in range(1, m)] + [(m - 1, j) for j in range(n - 2, -1, -1)] + [(i, 0) for i in range(m - 2, 0, -1)]
    for (i, j), (p, q) in zip(edge, edge[1:] + edge[:1]):
        made.append(bm.faces.new((outer[p][q], outer[i][j], inner[i][j], inner[p][q])))
    bmesh.ops.recalc_face_normals(bm, faces=made)


def ember(k, surface, path, w):
    """A strip of fire that lies deep in the groove between two steps and ends inside it."""
    pts = [surface(u, v, 0.04) for u, v in path]
    for a, b in zip(pts, pts[1:]):
        d = (b - a).normalized()
        out = surface(*path[0], 1.0) - pts[0]
        beam(k, "Glow", a - d * 0.08, b + d * 0.08, w, 0.24, w, 0.24, out.cross(d), 0)


def plates(k, fine, count, first, wide, y0, y1, r0, r1, teeth):
    """A row of standing rock plates with ragged ends. `teeth` lifts each of the five points at the two ends."""
    low, high = teeth
    for i in range(count):
        mid = first + 360 * i / count
        ys = [y0, y0 + (y1 - y0) * 0.36, y0 + (y1 - y0) * 0.68, y1]
        rs = [r0, r0 + (r1 - r0) * 0.45 + 0.2, r0 + (r1 - r0) * 0.6 - 0.05, r1]
        shift = [dice.uniform(-0.25, 0.25) for _ in range(5)]
        rows = []
        for n, (y, r) in enumerate(zip(ys, rs)):
            row = []
            for j in range(5):
                squeeze = (0.78, 1.0, 0.94, 0.86)[n]
                d = mid + (j / 4 - 0.5) * wide * squeeze + (dice.uniform(-3, 3) if 0 < n < 3 else 0)
                bump = (0.22 if j == 2 else -0.3 if j in (0, 4) else 0) + dice.uniform(-0.14, 0.14)
                dy = low[j] + shift[j] if n == 0 else high[j] + shift[j] if n == 3 else dice.uniform(-0.25, 0.25)
                row.append((d, r + bump, dy))
            rows.append((y, row))
        rock(k, "Primary", rows, 1.05)

        def face_(u, v, up, rows=rows):
            j, n = min(int(u), 3), min(int(v), 2)
            s, t = u - j, v - n

            def mix(key):
                a = rows[n][1][j][key] + (rows[n][1][j + 1][key] - rows[n][1][j][key]) * s
                b = rows[n + 1][1][j][key] + (rows[n + 1][1][j + 1][key] - rows[n + 1][1][j][key]) * s
                return a + (b - a) * t

            y = rows[n][0] + (rows[n + 1][0] - rows[n][0]) * t + mix(2)
            return E(mix(0)) * (mix(1) + up) + Vector((0, y, 0))

        # Three steps of rock on each slab, with fire deep in the grooves between them.
        seam = (1.3, 1.7, 1.25, 1.6) if i % 2 else (1.7, 1.3, 1.75, 1.35)
        cols = (0.4, 1.45, 2.5, 3.6)
        layer(k, "Primary", face_, cols, [e + 0.17 for e in seam], (2.72, 2.85, 2.6, 2.75), 0.34)
        split = 2.3 if i % 2 else 1.75
        for a, b, lift, top in ((0.4, split - 0.14, 0.5, 0.3), (split + 0.14, 3.6, 0.3, 0.18)):
            us = (a, (a + b) / 2, b)

            def edge(u):
                j = 0 if u < cols[1] else 1 if u < cols[2] else 2
                return seam[j] + (seam[j + 1] - seam[j]) * (u - cols[j]) / (cols[j + 1] - cols[j]) - 0.17

            layer(k, "Primary", face_, us, (top, top - 0.08, top + 0.06), [edge(u) for u in us], lift)
        ember(k, face_, [(u, v) for u, v in zip((0.7, 1.45, 2.5, 3.3), (seam[0] + (seam[1] - seam[0]) * 0.29, seam[1], seam[2], seam[2] + (seam[3] - seam[2]) * 0.73))], 0.34)
        ember(k, face_, [(split, 0.55), (split - 0.06, 0.95), (split + 0.03, 1.35)], 0.22)


def fire(k, y0, y1, long, r, hole, sides):
    """A sleeve of fire around the bore, with points all along it for the shades. Its ends are open in the middle."""
    bm = k.mesh["Glow"]
    at = lambda i, j, q: E(360 * j / sides) * q + Vector((0, y0 + (y1 - y0) * i / long, 0))
    skin = [[bm.verts.new(at(i, j, r)) for j in range(sides)] for i in range(long + 1)]
    ends = [[bm.verts.new(at(i, j, hole)) for j in range(sides)] for i in (0, long)]
    made = []
    for j in range(sides):
        n = (j + 1) % sides
        for i in range(long):
            made.append(bm.faces.new((skin[i][j], skin[i][n], skin[i + 1][n], skin[i + 1][j])))
        made.append(bm.faces.new((skin[0][n], skin[0][j], ends[0][j], ends[0][n])))
        made.append(bm.faces.new((skin[long][j], skin[long][n], ends[1][n], ends[1][j])))
    bmesh.ops.recalc_face_normals(bm, faces=made)


def pipe_(k, fine):
    """The iron pipe in the middle: fire between its bands, a heavy mouth and a stepped breech."""
    bore(k, "Hardware", 3.85, 14)
    ring(k, "Secondary", -2.0, -1.2, 4.25, 3.0, 14, 0.2)
    rod(k, "Hardware", (0, -14.0, 0), (0, -6.3, 0), [(0, 2.9), (1, 2.9)], 12)
    fire(k, -13.4, -1.8, 12, 3.4, 2.85, 16)
    for y, r in ((-13.6, 4.0), (-9.9, 3.85), (-6.0, 3.85)):
        ring(k, "Hardware", y - 0.45, y + 0.45, r, 3.0, 14, 0.18)
        ring(k, "Accent", y - 0.15, y + 0.15, r + 0.18, r - 0.3, 14, 0.06)
        for i in range(12):
            out = E(30 * i + 15)
            rivet(fine, out * (r * 0.98) + V(0, y + 0.3, 0), out, 0.22, "Accent")
    for i in range(10):
        out = E(36 * i)
        beam(k, "Hardware", out * 3.45 + V(0, -13.6, 0), out * 3.45 + V(0, -2.0, 0), 0.42, 0.34, 0.42, 0.34, out.cross(Vector(Y)), 0)
    for i in range(8):
        rivet(fine, E(45 * i + 22) * 3.45 + V(0, -0.02, 0), (0, 1, 0), 0.26, "Accent")
    ring(k, "Secondary", -14.9, -14.0, 3.8, 0.9, 14, 0.25)
    ring(k, "Glow", -15.25, -14.85, 2.5, 0.9, 14, 0.06)
    ring(k, "Hardware", -15.9, -15.2, 2.8, 0.8, 14, 0.22)
    pin(k, "Accent", (0, -16.4, 0), (0, -15.75, 0), 1.1, 6, 0.14)
    for i in range(8):
        rivet(fine, E(45 * i) * 3.0 + V(0, -14.85, 0), (0, -1, 0), 0.34, "Accent")


def crater(k, fine):
    """The low round crater: a black sole, a ring of broken rocks with fire in the gaps, and the pool."""
    disc(k, "Hardware", [(-9.65, 7.1), (-9.45, 7.6), (-9.0, 7.6)], 18)
    disc(k, "Secondary", [(-10.0, 1.7), (-9.6, 2.1)], 8)
    for i in range(8):
        a = TAU * i / 8 + 0.2
        n, t = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        beam(k, "Secondary", n * 1.6 + V(0, 0, -9.8), n * 6.9 + V(0, 0, -9.8), 0.9, 0.4, 1.6, 0.4, t, 0.08)
        rivet(fine, n * 5.8 + V(0, 0, -9.7), (0, 0, -1), 0.28, "Accent")
    for i in range(8):
        a = TAU * (i + 0.5) / 8 + 0.2
        pin(k, "Primary", (math.cos(a) * 4.7, math.sin(a) * 4.7, -9.9), (math.cos(a) * 4.7, math.sin(a) * 4.7, -9.55), 1.05, 6, 0.1)
    disc(k, "Glow", [(-9.1, 6.0), (-7.5, 5.7)], 18)
    disc(k, "Secondary", [(-9.05, 6.5), (-8.0, 6.5)], 18)
    heights = [-5.3, -6.0, -4.6, -5.7, -6.2, -4.9, -5.5, -4.7, -6.0, -5.1, -5.8]
    n = len(heights)
    for i, top in enumerate(heights):
        a0, a1 = TAU * i / n + 0.03, TAU * (i + 1) / n - 0.03
        am = a0 + (a1 - a0) * dice.uniform(0.35, 0.65)
        loops = []
        for j, a in enumerate((a0, am, a1)):
            t = top + (0.55 if j == 1 else -0.35)
            out = 7.68 if j == 1 else 7.4
            pts = [(5.2, -9.15), (out, -9.15), (out - 0.1, -8.2), (6.7 + dice.uniform(-0.2, 0.3), (t - 8.4) / 2 - 0.1), (5.9, t), (5.0, t - 0.4)]
            loops.append([(math.cos(a) * r, math.sin(a) * r, z) for r, z in pts])
        k.loft("Primary", FLAT, loops)
        # Two steps of rock on the face, and fire deep in the groove between them.
        faces = [loop[1:5] for loop in loops]

        def slope(u, v, up, faces=faces, angles=(a0, am, a1)):
            j, n = min(int(u), 1), min(int(v), 2)
            s, t = u - j, v - n
            a, b = Vector(faces[j][n]).lerp(Vector(faces[j + 1][n]), s), Vector(faces[j][n + 1]).lerp(Vector(faces[j + 1][n + 1]), s)
            p = a.lerp(b, t)
            out = Vector((math.cos(angles[j] + (angles[j + 1] - angles[j]) * s), math.sin(angles[j] + (angles[j + 1] - angles[j]) * s), 0))
            rise, run = b.z - a.z, (b - a).dot(out)
            normal = (out * rise + Vector((0, 0, -run))).normalized()
            return p + normal * up

        cols = (0.16, 1.0, 1.84)
        mid = (1.55, 1.85, 1.4) if i % 2 else (1.8, 1.45, 1.75)
        layer(k, "Primary", slope, cols, (0.55, 0.45, 0.6), [e - 0.17 for e in mid], 0.34)
        layer(k, "Primary", slope, cols, [e + 0.17 for e in mid], (2.8, 2.9, 2.75), 0.26)
        if i % 2:
            ember(k, slope, [(0.4, mid[0] + (mid[1] - mid[0]) * 0.29), (1.0, mid[1]), (1.6, mid[1] + (mid[2] - mid[1]) * 0.71)], 0.34)
    # crust floating on the pool
    for x, y, w, turn in ((2.6, 3.4, 1.7, 0.4), (-3.0, 2.6, 1.4, 1.2), (0.3, 4.9, 1.1, 2.0), (3.6, -3.0, 1.5, 0.9), (-2.4, -4.2, 1.8, 2.6), (-4.3, -0.6, 1.0, 0.2), (4.4, 0.8, 1.1, 1.6)):
        pts = [(math.cos(turn + TAU * i / 5) * w * dice.uniform(0.6, 1), math.sin(turn + TAU * i / 5) * w * dice.uniform(0.6, 1)) for i in range(5)]
        k.loft("Hardware", FLAT, [[(x + u * f, y + v * f, z) for u, v in pts] for z, f in ((-7.8, 1), (-7.25, 0.75))])


def vent(k, fine, deg):
    """A short iron chimney on the crater that lets the heat out: a collar, a neck with fins and a grate over the fire."""
    a = math.radians(deg)
    n = V(math.cos(a), math.sin(a), 0)

    def at(z, r=6.0):
        return n * r + V(0, 0, z)

    pin(k, "Secondary", at(-6.6), at(-4.9), 1.15, 8, 0.2)
    pin(k, "Hardware", at(-5.0), at(-3.5), 0.8, 8)
    for z in (-4.45, -3.95):
        pin(k, "Secondary", at(z), at(z + 0.24), 1.05, 8, 0.06)
    pin(k, "Accent", at(-3.6), at(-3.15), 1.15, 8, 0.12)
    pin(k, "Glow", at(-3.2), at(-3.05), 0.8, 8, 0.03)
    for u in (-0.32, 0.32):
        beam(k, "Hardware", at(-2.98) + V(u, -0.95, 0), at(-2.98) + V(u, 0.95, 0), 0.3, 0.3, 0.3, 0.3, (1, 0, 0), 0)
    for i in range(4):
        t = TAU * i / 4 + a
        out = V(math.cos(t), math.sin(t), 0)
        rivet(fine, at(-5.5) + out * 1.13, out, 0.26, "Accent")


def cheek(k, fine, s):
    """A slab cheek with a toothed arc that tilts the pipe, from a rock shoe up to the bearing."""
    p = T(0, -PIVOT, 0)
    y, z = p.y, p.z
    out = [(-4.6, -7.6), (4.8, -7.6), (4.4, -5.6), (2.4, -3.4), (y + 1.8, z + 0.6), (y + 0.9, z + 1.5), (y - 0.9, z + 1.5), (y - 1.8, z + 0.6), (-2.6, -3.4), (-4.4, -5.6)]
    side(k, "Secondary", s, 5.5, out, 0.95, 0.24)
    side(k, "Hardware", s, 6.4, [(-2.3, -6.4), (2.6, -6.4), (y + 0.9, z - 1.9), (y - 0.9, z - 1.9)], 0.16, 0.04)
    for a, b in (((-4.0, -7.0), (y - 1.2, z - 0.4)), ((4.2, -7.0), (y + 1.2, z - 0.4))):
        beam(k, "Secondary", (s * 6.65, a[0], a[1]), (s * 6.65, b[0], b[1]), 0.6, 1.0, 0.6, 0.85, (1, 0, 0), 0.14)
        for t in (0.15, 0.5, 0.85):
            rivet(fine, (s * 6.95, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), (s, 0, 0), 0.26, "Accent")
    beam(k, "Hardware", (s * 6.65, -4.3, -7.0), (s * 6.65, 4.5, -7.0), 0.55, 1.0, 0.55, 1.0, (1, 0, 0), 0.14)
    for v in (-2.6, -0.9, 0.9, 2.6):
        rivet(fine, (s * 6.92, v, -7.0), (s, 0, 0), 0.34, "Accent")

    def A(deg, r):
        a = math.radians(deg)
        return (y + math.cos(a) * r, z + math.sin(a) * r)

    degs = [222 + i * 16 for i in range(7)]
    side(k, "Accent", s, 6.55, [A(d, 4.1) for d in degs] + [A(d, 3.35) for d in degs[::-1]], 0.55, 0.1)
    for d in degs[:-1]:
        side(k, "Accent", s, 6.62, [A(d + 3, 4.0), A(d + 5, 4.6), A(d + 11, 4.6), A(d + 13, 4.0)], 0.4, 0.05)
    g = A(270, 5.35)
    pin(k, "Hardware", (s * 5.6, g[0], g[1]), (s * 7.35, g[0], g[1]), 0.85, 10)
    pin(k, "Accent", (s * 7.3, g[0], g[1]), (s * 7.6, g[0], g[1]), 0.5, 6)
    # the bearing
    pin(k, "Hardware", (s * 3.0, y, z), (s * 7.3, y, z), 1.9, 14, 0.3)
    pin(k, "Secondary", (s * 4.55, y, z), (s * 5.15, y, z), 2.1, 12, 0.16)
    pin(k, "Secondary", (s * 6.95, y, z), (s * 7.55, y, z), 1.5, 12)
    pin(k, "Glow", (s * 7.5, y, z), (s * 7.66, y, z), 1.05, 12, 0.04)
    pin(k, "Accent", (s * 7.6, y, z), (s * 7.98, y, z), 0.72, 6, 0.1)
    for i in range(6):
        t = TAU * i / 6 + 0.5
        rivet(fine, (s * 7.55, y + math.cos(t) * 1.24, z + math.sin(t) * 1.24), (s, 0, 0), 0.22, "Accent")
    # the rock shoes under the cheek
    for v in (-3.6, 3.8):
        beam(k, "Primary", (s * 6.1, v, -8.4), (s * 6.1, v, -7.2), 2.3, 2.4, 1.8, 1.9, (1, 0, 0), 0.3)


def magma(k, fine):
    crater(k, fine)
    with k.placed(TUBE), fine.placed(TUBE):
        pipe_(k, fine)
        # Two rows that stand open: wide gaps between them show the fire.
        plates(k, fine, 5, 54, 56, -6.0, -0.7, 4.55, 5.1, ((0.3, -0.5, 0.2, -0.7, 0.4), (-0.5, 0.25, -0.1, 0.2, -0.6)))
        plates(k, fine, 5, 90, 54, -13.2, -7.0, 4.35, 4.7, ((0.5, -0.4, 0.1, -0.6, 0.3), (-0.3, 0.5, -0.5, 0.4, -0.4)))
        # the iron clamps that hold each plate on the pipe
        for i in range(5):
            for d, y, r in ((54 + 72 * i + 36, -4.0, 5.0), (90 + 72 * i + 36, -10.0, 4.5)):
                out = E(d)
                t = out.cross(Vector(Y))
                beam(k, "Secondary", out * 3.3 + V(0, y, 0), out * (r - 0.55) + V(0, y, 0), 0.75, 0.75, 0.75, 0.75, t, 0.12)
                beam(k, "Secondary", out * (r - 0.65) + V(0, y, 0) - t * 1.3, out * (r - 0.65) + V(0, y, 0) + t * 1.3, 0.9, 0.55, 0.9, 0.55, Y, 0.12)
                rivet(fine, out * (r - 0.38) + V(0, y, 0), out, 0.3, "Accent")
    for deg in (58, 122, 270):
        vent(k, fine, deg)
    for s in (-1, 1):
        cheek(k, fine, s)
        top, base = T(s * 2.2, -11.6, -3.6), V(s * 2.6, 5.2, -7.4)
        ram(k, base, top, 0.75)
        pin(k, "Secondary", base + V(-0.9, 0, -0.55), base + V(0.9, 0, -0.55), 0.7, 8)
        beam(k, "Hardware", base + V(0, 0, -0.6), (s * 2.6, 5.2, -9.0), 1.2, 1.2, 1.4, 1.4, (1, 0, 0), 0.15)
        rod(k, "Secondary", T(s * 2.2, -11.6, -2.4), top, [(0, 0.8), (1, 0.7)], 8)
    # the tie between the cheeks, with the drive shaft of the pinions
    p = T(0, -PIVOT, 0)
    gy, gz = p.y, p.z - 5.35
    pin(k, "Detail", (-5.8, gy, gz), (5.8, gy, gz), 0.45, 8)
    for x in (-3.2, 0, 3.2):
        pin(k, "Secondary", (x - 0.5, gy, gz), (x + 0.5, gy, gz), 0.75, 8)
    for v in (-3.6, 3.8):
        beam(k, "Hardware", (-5.6, v, -7.3), (5.6, v, -7.3), 1.0, 0.8, 1.0, 0.8, (0, 1, 0), 0.14)
        for x in (-2.2, 2.2):
            beam(k, "Secondary", (x, v, -8.0), (x, v, -6.8), 1.0, 1.4, 1.0, 1.4, (1, 0, 0), 0.16)
            rivet(fine, (x, v, -6.8), (0, 0, 1), 0.34, "Accent")


def build():
    return make("ColossusMortar2", PAINTS, MESHES, magma, (0, 0, -9.5))
