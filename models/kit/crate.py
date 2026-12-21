"""What the six crates share: a plane on the front, outlines that always turn the same way, and feet to stand on."""

import math

from mathutils import Matrix, Vector

from kit.kit import box, frame, inset


def front(y, x=0.0, z=0.0):
    """A plane facing the front of the crate at depth y. Its u goes to the crate's left, as on a part's FRONT."""
    return frame((x, y, z), (-1, 0, 0), (0, 0, 1))


def flat(x=0.0, y=0.0, z=0.0):
    """A plane lying flat at height z, growing up."""
    return frame((x, y, z), (1, 0, 0), (0, 1, 0))


def ccw(points):
    """The outline turned counterclockwise, which the kit needs."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    return list(points) if area > 0 else list(reversed(points))


def mirrored(points):
    """An outline drawn in the crate's own x, for a front plane, whose u runs the other way."""
    return ccw([(-x, z) for x, z in points])


def feet(p, width, depth, z, height=0.5):
    """Two skids under the crate, so it stands on something and isn't a box on the floor."""
    for s in (1, -1):
        p.slab("Hardware", flat(0, s * (depth / 2 - 0.7), z), box(-width / 2, -0.55, width / 2, 0.55, 0.25), height, 0.14)



def back(y, x=0.0, z=0.0):
    """A plane facing the back of the crate at depth y. Its u goes to the crate's right."""
    return frame((x, y, z), (1, 0, 0), (0, 0, 1))


def side(x, y=0.0, z=0.0):
    """A plane facing out of the crate's right or left side at x."""
    return frame((x, y, z), (0, 1 if x > 0 else -1, 0), (0, 0, 1))


def corner(x, y, z=0.0):
    """A plane facing out of a cut corner, diagonally away from the middle."""
    a, b = (1 if x > 0 else -1), (1 if y > 0 else -1)
    return frame((x, y, z), (-b, a, 0), (0, 0, 1))


def eight(x, y, cut):
    """A block's outline from above, x and y studs from the middle, with its corners cut."""
    return box(-x, -y, x, y, cut)


def tub(p, channel, outside, wall, floor):
    """A hollow body. `outside` lists (height, outline) from the bottom to the rim, and the floor inside is at `floor`."""
    inner = inset(outside[-1][1], wall)
    rings = [(floor, inner), (outside[-1][0], inner)] + list(reversed(outside))
    p.loft(channel, flat(), [[(a[0], a[1], z) for a in ring] for z, ring in rings])


def cap(p, channel, outside, wall, ceiling):
    """A hollow lid. `outside` lists (height, outline) from the rim to the top, and the ceiling inside is at `ceiling`."""
    inner = inset(outside[0][1], wall)
    rings = [(ceiling, inner), (outside[0][0], inner)] + list(outside)
    p.loft(channel, flat(), [[(a[0], a[1], z) for a in ring] for z, ring in rings])


def strap(p, channel, x, width, path, thick, chamfer=0.1):
    """A strap across the crate, as wide as `width` around x. `path` lists its inside as (y, z), from the front to the back."""
    line = [Vector(a) for a in path]
    first = line[1] - line[0]
    outward = 1 if first.y * line[0].x > 0 else -1
    out = []
    for i, a in enumerate(line):
        n = []
        for s, t in ((i - 1, i), (i, i + 1)):
            if s >= 0 and t < len(line):
                d = (line[t] - line[s]).normalized()
                n.append(Vector((d.y, -d.x)) * outward)
        m = sum(n, Vector((0, 0)))
        out.append(a + m * (thick / max((m.dot(n[0])), 0.35)))
    place = frame((x - width / 2, 0, 0), (0, 1, 0), (0, 0, 1))
    p.slab(channel, place, ccw([tuple(a) for a in line] + [tuple(a) for a in reversed(out)]), width, chamfer, both=True)


def stripes(p, channel, place, width, height, count, lean=0.7, depth=0.08):
    """Slanted warning stripes, centered on the plane."""
    step = (width + lean * height) / count
    for i in range(count):
        a = -width / 2 - lean * height / 2 + step * (i + 0.2)
        b = a + step * 0.52
        shape = [(a, -height / 2), (b, -height / 2), (b + lean * height, height / 2), (a + lean * height, height / 2)]
        shape = clipped(shape, width / 2)
        if len(shape) > 2:
            p.slab(channel, place, shape, depth, 0.02)


def clipped(shape, x):
    """The part of an outline between -x and x."""
    for s in (1, -1):
        out = []
        for a, b in zip(shape, shape[1:] + shape[:1]):
            if a[0] * s <= x:
                out.append(a)
            if (a[0] * s - x) * (b[0] * s - x) < 0:
                t = (s * x - a[0]) / (b[0] - a[0])
                out.append((s * x, a[1] + (b[1] - a[1]) * t))
        shape = out
        if len(shape) < 3:
            return []
    return shape


def grab(p, place, width, out, r=0.24):
    """A bent carry handle on two bolted pads, standing `out` from the plane."""
    for s in (-1, 1):
        p.slab("Hardware", place, box(s * width / 2 - 0.5, -0.5, s * width / 2 + 0.5, 0.5, 0.16), 0.28, 0.08)
    points = [(-width / 2, 0, 0.1), (-width / 2, 0, out * 0.7), (-width / 2 + 0.45, 0, out), (width / 2 - 0.45, 0, out), (width / 2, 0, out * 0.7), (width / 2, 0, 0.1)]
    p.horn("Hardware", [place @ Vector(a) for a in points], [r], 10)
    a, b = place @ Vector((-width / 2 + 0.7, 0, out)), place @ Vector((width / 2 - 0.7, 0, out))
    grip = [(0, r), (0.03, r * 1.5)]
    for i in range(6):
        grip += [(0.08 + i * 0.145, r * 1.5), (0.1 + i * 0.145, r * 1.3), (0.15 + i * 0.145, r * 1.3), (0.17 + i * 0.145, r * 1.5)]
    p.turned("Accent", a, b, [g for g in grip if g[0] < 0.97] + [(0.97, r * 1.5), (1, r)], 14)


def pins(p, z, y, spans, r=0.36):
    """Hinge knuckles along x at the back, one for each (from, to)."""
    for a, b in spans:
        p.turned("Hardware", (a, y, z), (b, y, z), [(0, r * 0.8), (0.08, r), (0.44, r), (0.47, r * 0.82), (0.53, r * 0.82), (0.56, r), (0.92, r), (1, r * 0.8)], 14)


def octagon(p, channel, y0, y1, r, hole, floor):
    """An octagonal block along y, `r` studs from the middle to each side. `hole` is the radius of the round hole that goes into
    its front down to y0 + floor, or right through it when floor is None. Without a hole the block is solid."""
    def rim(k, y):
        out = []
        for i in range(48):
            a = math.pi / 24 * i
            off = (a + math.pi / 8) % (math.pi / 4) - math.pi / 8
            d = k / math.cos(off)
            out.append((-math.cos(a) * d, math.sin(a) * d, y))
        return out

    def ring(k, y):
        return [(-math.cos(math.pi / 24 * i) * k, math.sin(math.pi / 24 * i) * k, y) for i in range(48)]

    c = 0.22
    outside = [rim(r, y1 - c), rim(r, y0 + c), rim(r - c, y0)]
    rings = [rim(r - c, y1)] + outside
    if hole:
        rings = [ring(hole, y0 if floor is None else y0 + floor), ring(hole, y1)] + rings
    p.loft(channel, frame((0, 0, 0), (1, 0, 0), (0, 0, 1)) @ Matrix.Diagonal((1, 1, -1, 1)), rings, caps=floor is not None)


def panel(p, place, wide, high, fill, trim, cut=0.35, chips=0):
    """A small framed plate. A full `armor` plate is too coarse for anything under three studs."""
    outline = box(-wide / 2, -high / 2, wide / 2, high / 2, cut)
    p.slab(fill, place, p.chipped(outline, chips, 0.45), 0.22, 0.07)
    p.band(trim, place, outline, 0.1, 0.36, 0.22, 0.14)


def guards(p, channel, x, y, low, high, reach=1.3, out=0.3, bolts=True):
    """Armor around the four upright edges of a crate that reaches x and y studs from its middle."""
    for a in (1, -1):
        for b in (1, -1):
            edge = [(x - reach, y + out), (x - 0.5, y + out), (x + out, y - 0.5), (x + out, y - reach), (x - 0.4, y - reach), (x - 0.4, y - 0.4), (x - reach, y - 0.4)]
            p.slab(channel, flat(0, 0, low), ccw([(a * u, b * v) for u, v in edge]), high - low, 0.12, both=True)
            if bolts:
                for z in {low + 0.45, high - 0.45}:
                    p.bolt(front(b * (y + out - 0.02), a * (x - reach * 0.68), z) if b > 0 else back(-y - out + 0.02, a * (x - reach * 0.68), z), 0, 0, 0, 0.17)
                    p.bolt(side(a * (x + out - 0.02), b * (y - reach * 0.68), z), 0, 0, 0, 0.17)


def latch(p, x, y, seam, body, width=0.95):
    """One half of a front latch at the seam: the hook on the body, or the clamp on the lid."""
    if body:
        p.slab("Hardware", front(y, x, seam), box(-width / 2, -1.3, width / 2, -0.12, 0.14), 0.45, 0.1)
        p.turned("Detail", (x - width * 0.42, y + 0.55, seam - 0.75), (x + width * 0.42, y + 0.55, seam - 0.75), [(0, 0.2), (0.1, 0.26), (0.9, 0.26), (1, 0.2)], 14)
    else:
        p.slab("Hardware", front(y, x, seam), box(-width / 2, 0.05, width / 2, 1.15, 0.14), 0.45, 0.1)
        p.slab("Accent", front(y + 0.42, x, seam), box(-width * 0.34, -0.55, width * 0.34, 0.9, 0.12), 0.26, 0.08)
