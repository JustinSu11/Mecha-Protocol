"""Turns the plain parts of a wreck into modeled ones at their real size, so that bolts and seams never get stretched.

Long parts become rolled girders with splice plates, big blocks become framed and paneled boxes, cylinders become drums with
flanges, ribs and bolts. A piece stays within about a stud of its plain part, which remains the invisible solid shape.
"""

import math

from mathutils import Matrix, Vector

from scrap import Piece, turned


def girder(p, place, long, wide, thin, seed):
    up = place.to_3x3() @ Vector((0, 0, 1))
    ends = [place @ Vector((x, 0, 0)) for x in (-long / 2, long / 2)]
    if thin < 3 or wide / thin > 3:
        slab_on(p, place, long, wide, thin, "bolts", "steel")
        return
    kind = "I" if thin > 5 else "L" if seed % 2 else "O"
    p.bar([ends[0], (ends[0] + ends[1]) / 2, ends[1]], wide, thin, "bolts", kind, up=up, caps="torn")
    t = min(thin * 0.16, 1.2)
    plate = min(long * 0.12, wide * 2.2)
    for x in [-long / 2 + plate / 2 + 0.2, long / 2 - plate / 2 - 0.2] + ([0] if long > 90 else []):
        for z in (-1, 1):
            at = place @ turned(x, 0, z * thin / 2, rx=0 if z > 0 else math.pi)
            p.slab(at, plate, wide * 0.8, t, "steel", "torn", 0, 0.2)
            if thin > 8:
                for a in (-0.33, 0.33):
                    for b in (-0.25, 0.25):
                        p.bolt(at @ Matrix.Translation((a * plate, b * wide, t)), min(wide * 0.07, 0.8))


def slab_on(p, place, x, y, z, row, side, cut=0.0, c=0.4):
    p.slab(place @ Matrix.Translation((0, 0, -z / 2)), x, y, z, row, side, cut, c)


def panels(p, place, size, seed):
    """A box with corner posts, and on every side framed panels of plate, ribs and vents."""
    x, y, z = size
    k = min(1.0, min(size) * 0.06)
    slab_on(p, place, x - 2 * k, y - 2 * k, z - 2 * k, "steel", "steel", 0, k)
    post = max(min(size) * 0.09, 1.4)
    for a, b, long, turn in ((x, y, z, Matrix.Identity(4)), (z, y, x, Matrix.Rotation(math.pi / 2, 4, "Y")), (x, z, y, Matrix.Rotation(math.pi / 2, 4, "X"))):
        for i in (-1, 1):
            for j in (-1, 1):
                slab_on(p, place @ turn @ Matrix.Translation((i * (a - post) / 2, j * (b - post) / 2, 0)), post, post, long, "torn", "bolts", 0, post * 0.2)
    n = seed
    faces = ((x, y, z, Matrix.Identity(4)), (x, y, z, Matrix.Rotation(math.pi, 4, "X")), (x, z, y, Matrix.Rotation(math.pi / 2, 4, "X")), (x, z, y, Matrix.Rotation(-math.pi / 2, 4, "X")), (y, z, x, Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "Z")), (y, z, x, Matrix.Rotation(-math.pi / 2, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "Z")))
    for w, h, off, turn in faces:
        wide, high = w - 2 * post, h - 2 * post
        if min(wide, high) < 2:
            continue
        columns, rows = max(round(wide / 26), 1), max(round(high / 22), 1)
        for i in range(columns):
            for j in range(rows):
                n = (n * 73 + 41) % 1009
                if n % 9 == 0:
                    continue
                cw, ch = wide / columns, high / rows
                spot = place @ turn @ Matrix.Translation((-wide / 2 + (i + 0.5) * cw, -high / 2 + (j + 0.5) * ch, off / 2 - k * 1.2))
                row = ("plate", "plate", "ribs", "plate", "bolts")[n % 5]
                p.slab(spot, cw - k, ch - k, k * (1.5 + (n % 3) * 0.35), row, "steel", min(cw, ch) * (0.14 if n % 2 else 0), k * 0.4)
                if n % 4 == 1 and min(cw, ch) > 12:
                    p.slab(spot @ Matrix.Translation((0, 0, k * 1.5)), cw * 0.45, ch * 0.5, k, "ribs", "steel", 0, k * 0.4)


def drum(p, place, radius, long, seed):
    """A lathed drum around the x axis of `place`."""
    at = place @ turned(-long / 2, 0, 0, ry=math.pi / 2)
    lip = min(radius * 0.09, 1.4)
    edge = min(long * 0.14, radius * 0.22, 5)
    profile, rows = [(radius - lip, 0), (radius, lip * 0.5), (radius, edge), (radius - lip, edge + lip * 0.6)], ["steel", "bolts", "steel"]
    ribs = int(max((long - 2 * edge) / 14, 0))
    for i in range(ribs):
        z = edge + (long - 2 * edge) * (i + 1) / (ribs + 1)
        profile += [(radius - lip, z - 1), (radius - lip * 0.2, z - 0.6), (radius - lip * 0.2, z + 0.6), (radius - lip, z + 1)]
        rows += ["plate", "steel", "steel", "steel"]
    profile += [(radius - lip, long - edge - lip * 0.6), (radius, long - edge), (radius, long - lip * 0.5), (radius - lip, long)]
    rows += ["plate", "steel", "bolts", "steel"]
    sides = 12 if radius < 8 else 20 if radius < 30 else 32
    p.lathe(at, profile, sides, rows, "steel")
    if radius > 4:
        d = min(1.0, long * 0.08)
        for end, flip in ((0, math.pi), (long, 0)):
            face = at @ turned(0, 0, end, rx=flip)
            p.lathe(face, [(radius * 0.72, -0.3), (radius * 0.7, d), (radius * 0.4, d), (radius * 0.36, d * 0.3), (radius * 0.22, d * 0.3), (radius * 0.2, d * 1.6), (radius * 0.1, d * 1.6)], sides, ["steel", "plate", "steel", "torn", "steel", "steel"], "torn")
            for i in range(8 if radius < 20 else 14):
                a = 2 * math.pi * i / (8 if radius < 20 else 14)
                p.bolt(face @ Matrix.Translation((math.cos(a) * radius * 0.82, math.sin(a) * radius * 0.82, 0)), radius * 0.035 + 0.15)


def detail(p, kind, size, place, seed):
    """Adds one plain part. `place` has the axes of the part, `size` is along them."""
    if kind == "C":
        return drum(p, place, min(size[1], size[2]) / 2, size[0], seed)
    order = sorted(range(3), key=lambda i: -size[i])
    turn = Matrix([[1.0 if order[c] == r else 0.0 for c in range(3)] for r in range(3)])
    if turn.determinant() < 0:
        turn.col[2] = -turn.col[2]
    place = place @ turn.to_4x4()
    a, b, c = (size[i] for i in order)
    if a / b > 3.5 and b < 30:
        girder(p, place, a, b, c, seed)
    elif c > 7:
        panels(p, place, (a, b, c), seed)
    elif c > 2 and b > 12:
        slab_on(p, place, a, b, c * 0.7, "plate", "bolts", b * 0.12)
        slab_on(p, place, a * 0.7, b * 0.7, c, "ribs" if seed % 2 else "plate", "steel", b * 0.1)
    else:
        slab_on(p, place, a, b, c, "plate", "steel", 0, 0.25)
