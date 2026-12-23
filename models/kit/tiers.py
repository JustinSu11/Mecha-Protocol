"""What the grades 1 to 6 share. Each has a module of its own, such as `tier_junk.py`, with its colors and its signature pieces.
A part script starts with `from kit.tier_junk import *`."""

import random

from kit.specials import *  # noqa: F403
from kit.specials import Matrix, Vector, math


def look(b, **shine):
    """How metallic and how rough each color is in the preview."""
    b.shine = shine


def E2(a):
    """The direction at the angle `a` around the y axis, and the one along that circle."""
    return Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
