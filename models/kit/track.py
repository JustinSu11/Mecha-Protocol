"""What the tracks are made of: 14 wide, 20 high, 48 deep. A belt runs around its wheels, and nothing else may pass through it.
Tracks lie along y. A circle is (y, z, radius)."""

import math

from mathutils import Matrix, Vector

from kit.kit import box, frame


def belt_path(circles, pitch):
    """The line a tight belt takes around the wheels, as evenly spaced points, and the exact length of one link."""
    dots = [(y + math.cos(math.tau * i / 90) * r, z + math.sin(math.tau * i / 90) * r) for y, z, r in circles for i in range(90)]
    dots = sorted(set(dots))

    def half(points):
        out = []
        for q in points:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (q[1] - out[-2][1]) <= (out[-1][1] - out[-2][1]) * (q[0] - out[-2][0]):
                out.pop()
            out.append(q)
        return out[:-1]

    line = [Vector(q) for q in half(dots) + half(dots[::-1])]
    line.append(line[0])
    total = sum((b - a).length for a, b in zip(line, line[1:]))
    count = round(total / pitch)
    step, out, at, want = total / count, [], 0.0, 0.0
    for a, b in zip(line, line[1:]):
        long = (b - a).length
        while want < at + long and len(out) < count:
            out.append(a.lerp(b, (want - at) / long))
            want += step
        at += long
    return out, step


def belt(p, x, wide, circles, pitch=1.3, channel="Hardware", cleat=0.5, cleats="Hardware"):
    """One belt of separate links. The path is the inside of the shoes, so give it the outside of the wheels."""
    path, step = belt_path(circles, pitch)
    n = len(path)
    for i, q in enumerate(path):
        mid = (q + path[(i + 1) % n]) / 2
        t = (path[(i + 1) % n] - q).normalized()
        # u is right, v runs along the belt and the height goes out of it.
        place = frame((x, mid.x, mid.y), (1, 0, 0), (0, t.x, t.y))
        if (place.to_3x3() @ Vector((0, 0, 1))).dot(Vector((0, t.y, -t.x))) < 0:
            place = frame((x, mid.x, mid.y), (-1, 0, 0), (0, t.x, t.y))
        s, w = step * 0.46, wide / 2
        # The tongue in the middle reaches into the next link, so the belt hangs together.
        shoe = [(-w, -s * 0.7), (-w * 0.62, -s), (w * 0.62, -s), (w, -s * 0.7), (w, s * 0.7), (w * 0.4, s * 1.25), (-w * 0.4, s * 1.25), (-w, s * 0.7)]
        p.slab(channel, place, shoe, 0.42, 0.1)
        p.slab(cleats, place @ Matrix.Translation((0, 0, 0.36)), [(-w * 0.94, -0.2), (w * 0.94, -0.2), (w * 0.94, 0.16), (-w * 0.94, 0.16)], cleat, 0.09)
        # The horn on the inside keeps the belt between the wheels.
        p.slab(channel, place @ Matrix.Rotation(math.pi, 4, "Y"), box(-0.28, -0.3, 0.28, 0.3), 0.7, 0.1)


def wheel(p, x, wide, y, z, r, rim="Hardware", disk="Primary", bolts=8, gap=0.9):
    """A road wheel in two halves, with a groove for the horns of the belt. The disk is dished and bolted, on both faces."""
    for s in (1, -1):
        a, b = x + s * gap / 2, x + s * wide / 2
        if s * x < 0:
            # The half that faces the hull is only a shape in the dark.
            p.turned(rim, (a, y, z), (b, y, z), [(0, r * 0.94), (0.12, r), (0.86, r), (1, r * 0.9)], 24)
            continue
        p.turned(rim, (a, y, z), (b, y, z), [(0, r * 0.7), (0, r * 0.94), (0.12, r), (0.86, r), (1, r * 0.94), (1, r * 0.8), (0.75, r * 0.78), (0.75, 0.05)], 24)
        end = x + s * (wide / 2 + 0.05)
        p.turned(disk, (x, y, z), (end, y, z), [(0, r * 0.74), (0.86, r * 0.74), (0.88, r * 0.66), (0.8, r * 0.58), (0.8, r * 0.44), (0.98, r * 0.36), (1, r * 0.3), (1, 0.04)], 28)
        face = frame((x + s * wide * 0.41, y, z), (0, s, 0), (0, 0, 1))
        for i in range(bolts):
            t = math.tau * i / bolts
            p.rivet(face, math.cos(t) * r * 0.52, math.sin(t) * r * 0.52, 0, 0.15, plain=True)


def sprocket(p, x, wide, y, z, r, teeth, channel="Primary", hub="Accent"):
    """The drive wheel: two toothed rings on a ribbed drum."""
    for s in (1, -1):
        face = frame((x + s * wide * 0.3, y, z), (0, s, 0), (0, 0, 1))
        a, b = Vector((x + s * wide * 0.28, y, z)), Vector((x + s * wide * 0.46, y, z))
        p.turned(channel, a, b, [(0, r * 0.9), (0.2, r * 0.94), (0.8, r * 0.94), (1, r * 0.88), (1, r * 0.76), (0.7, r * 0.72), (0.7, 0.05)], 36)
        for i in range(teeth):
            t = face @ Matrix.Rotation(math.tau * i / teeth, 4, "Z")
            w = r * math.pi / teeth
            p.slab(channel, t, [(r * 0.86, -w * 0.62), (r * 1.06, -w * 0.3), (r * 1.06, w * 0.3), (r * 0.86, w * 0.62)], wide * 0.11, 0.06)
        for i in range(6):
            t = face @ Matrix.Rotation(math.tau * i / 6, 4, "Z") @ Matrix.Translation((0, 0, wide * 0.1))
            p.slab(channel, t, [(r * 0.24, -r * 0.13), (r * 0.8, -r * 0.09), (r * 0.8, r * 0.09), (r * 0.24, r * 0.13)], 0.35, 0.08)
            if s * x > 0:
                p.bolt(t, r * 0.6, 0, 0.35, 0.16)
        out = Vector((x + s * (wide / 2 + 0.05), y, z))
        p.turned(hub, a, out, [(0, r * 0.36), (0.6, r * 0.36), (0.68, r * 0.3), (0.9, r * 0.3), (1, r * 0.2)], 24)
    p.turned("Hardware", (x - wide * 0.3, y, z), (x + wide * 0.3, y, z), [(0, r * 0.62), (0.4, r * 0.62), (0.42, r * 0.7), (0.58, r * 0.7), (0.6, r * 0.62), (1, r * 0.62)], 20)
