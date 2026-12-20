"""Bridge Girder: the Siege beam. Two riveted girders with crossed straps, gussets at every joint and a hot furnace between them."""

from mathutils import Matrix, Vector

from kit.block import BACK, BOTTOM, FRONT, TOP, on
from kit.kit import Part, box
from kit.panel import spine

GRADE = "Siege"


def build():
    p = Part("SiegeBeam", (40, 12, 8), seed=769)
    spine(p)
    posts = (-18.4, -11.04, -3.68, 3.68, 11.04, 18.4)
    for face in (FRONT, BACK):
        for s in (1, -1):
            # Two flanges, one on top of the other.
            p.slab("Primary", on(face, 2.6, 0, 0, s * 3.1), p.chipped(box(-19.5, -0.7, 19.5, 0.7, 0.2), 3), 3.2, 0.2, both=True)
            p.slab("Accent", on(face, 5.7, 0, 0, s * 3.1), box(-18.8, -0.3, 18.8, 0.3, 0.1), 0.22, 0.08)
        for x in posts:
            p.slab("Primary", on(face, 3.2, 0, x), box(-0.8, -2.8, 0.8, 2.8, 0.15), 2.1, 0.2, both=True)
        for a, b in zip(posts, posts[1:]):
            # Crossed straps, with a disc where they meet.
            for k, s in enumerate((1, -1)):
                strap = on(face, 3.6 + k * 0.45, 0, (a + b) / 2) @ Matrix.Rotation(s * 0.62, 4, "Z")
                p.slab("Primary", strap, box(-4.1, -0.5, 4.1, 0.5, 0.1), 0.5, 0.12, both=True)
            at = on(face, 4.4, 0, (a + b) / 2)
            p.turned("Accent", at.translation, at @ Vector((0, 0, 0.6)), [(0, 1.0), (0.6, 1.0), (1, 0.75)], 16)
            p.bolt(on(face, 5.0, 0, (a + b) / 2), 0, 0, 0, 0.4)
        # Gussets over the joints.
        for x in posts[1:-1]:
            for s in (1, -1):
                gusset = [(-2.0, 2.6), (-0.9, 0.9), (0.9, 0.9), (2.0, 2.6)]
                gusset = [(u, v * s) for u, v in gusset][::s]
                p.slab("Primary", on(face, 5.0, 0, x), gusset, 0.5, 0.12)
                for u in (-0.9, 0.9):
                    p.rivet(on(face, 5.5, 0, x), u, s * 2.1, 0, 0.26)
        # The glow of a furnace behind bars.
        p.caged_glow(face @ Vector((-16.2, -1.9, 4.9)), face @ Vector((-13.2, -1.9, 4.9)), 0.42, 8, "Accent")
        for x in (-16.5, -13.2):
            p.slab("Accent", on(face, 3.8, 0, x, -1.9), box(0, -0.7, 0.3, 0.7, 0.08), 1.6, 0.08, both=True)
    for x in (-18.2, -9.4, -5.4, 5.4, 9.4, 18.2):
        for face in (TOP, BOTTOM):
            p.slab("Primary", on(face, 2.3, 0, x), box(-0.8, -3.6, 0.8, 3.6, 0.2), 1.2, 0.2, both=True)
    return p
