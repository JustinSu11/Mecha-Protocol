"""What the six crates share: a plane on the front, outlines that always turn the same way, and feet to stand on."""

from kit.kit import box, frame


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
