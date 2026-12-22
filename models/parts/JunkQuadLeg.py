"""Sawhorse: a leg out of a scrapped sawmill. A saw blade is the knee's washer, and nothing on it was made for this."""

import math

from mathutils import Matrix, Vector

from kit import quadleg
from kit.kit import along, box
from kit.shell import chips

GRADE = "Junk"
COLORS = ("#a4573a", "#4f6f80", "#d79a2b", "#1f2226", "#b9b4a8")


def saw(teeth=18, r=5.6, deep=1.0):
    """The hooked teeth of a circular saw."""
    out = []
    for i in range(teeth):
        for part, far in ((0.0, r - deep), (0.45, r - deep), (0.8, r), (0.86, r - 0.15)):
            a = math.tau * (i + part) / teeth
            out.append((math.cos(a) * far, math.sin(a) * far))
    return out


def build():
    p = quadleg.new("JunkQuadLeg")
    with p.piece("Thigh"):
        quadleg.thigh(p, 1)
        p.patch("Accent", along((-6, -3.6, 14.2), (-6, -6, 14.8)), 0, 0, 3.6, 2.6, 0.2)
    with p.piece("Shin"):
        place = quadleg.shin(p, 1)
        for s in (1, -1):
            blade = along(quadleg.KNEE + Vector((0, s * 3.0, 0)), quadleg.KNEE + Vector((0, s * 6, 0)), (0, 0, 1))
            p.slab("Detail", blade, saw(), 0.4, 0.08)
        for t, s in ((0.62, 1), (0.7, -1)):
            p.patch("Accent" if s > 0 else "Primary", place(t, s) @ Matrix.Translation((0, 0, 1.0)), 0, 0, 3.0, 3.4, 0.2)
        # Rebar welded over the gap where the shell is missing.
        for x in (-1.7, 0, 1.7):
            spots = [place(t) @ Vector((x, 0, z)) for t, z in ((0.74, 0.6), (0.815, 1.6), (0.89, 0.6))]
            p.hose(spots, 0.26, "Hardware", clamps=False)
        chips(p, 60, 3, size=1.3)
        chips(p, 40, 4, "Secondary", 1.3)
    with p.piece("Foot"):
        quadleg.foot(p, 1)
    return p
