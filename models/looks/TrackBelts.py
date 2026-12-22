"""The belts that run around the tracks: python models/looks/TrackBelts.py <out folder>

Writes <out>/looks/TrackBelts.glb with one mesh for each piece of a belt, each a row of links. In the game every piece only moves
on by one link and then jumps back, which looks like a belt that goes all the way around. The first link sits at the origin. The
belt runs to the front (-Z in the game) and its outside is up. The origin of a bend is the middle of its wheel.

- Run7, Run9: straight, with that many links, 28.7 and 36.9 studs long. The origin is on the outside of the belt.
- Bend7: half around a wheel, 10 studs from its middle to the outside.
- Military1 to 8 and Colossus1 to 4: made for those two tracks, in the order of `sections` in kit/track.py.

models/parts/spinners.luau scales them, paints them and puts them on the tracks.
"""

import math
import os
import sys

import bpy
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from kit.build import export, paint  # noqa: E402
from kit.kit import Part  # noqa: E402
from kit.track import sections, shoe  # noqa: E402

PITCH, WIDE, THICK = 4.1, 13.0, 1.9
# (y, z, radius) as in kit/track.py: from the middle of a wheel to the outside of the belt, and for Colossus to its inside.
MILITARY = [(-18.3, 2.6, 6.3), (18.3, 2.6, 6.3), (14.8, -7.9, 2.6), (-14.8, -7.9, 2.6)]
MILITARY_WIDE = 13.6
COLOSSUS = [(-17.0, -4.6, 4.0), (5.6, -5.0, 3.6)]
COLOSSUS_PITCH = 2.5


def link(p, channel, place, pitch, wide=WIDE):
    """A plain heavy link: a plate, a bar that bites into the ground, and the pin to the next link. Its outside is at 0."""
    w, s = wide / 2, pitch * 0.4
    under = place @ Matrix.Translation((0, 0, -THICK))
    p.slab(channel, under, [(-w, -s), (w, -s), (w, s), (-w, s)], THICK * 0.62, 0.22)
    top = place @ Matrix.Translation((0, 0, -THICK * 0.42))
    p.slab(channel, top, [(-w * 0.96, -s * 0.5), (w * 0.96, -s * 0.5), (w * 0.96, s * 0.34), (-w * 0.96, s * 0.34)], THICK * 0.42, 0.16)
    a = (place @ Matrix.Translation((-w * 0.985, pitch / 2, -THICK * 0.68))).translation
    b = (place @ Matrix.Translation((w * 0.985, pitch / 2, -THICK * 0.68))).translation
    p.turned(channel, a, b, [(0, 0.34), (0.01, 0.42), (0.99, 0.42), (1, 0.34)], 10)


def main():
    out = os.path.abspath(sys.argv[-1])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = Part("TrackBelts", (14, 48, 20), seed=1)
    p.mesh = {}

    def piece(name, places, make):
        import bmesh

        p.mesh[name] = bmesh.new()
        for place in places:
            make(name, place)

    def run(count, pitch):
        return [Matrix.Translation((0, k * pitch, 0)) for k in range(count)]

    def bend(count, around, r):
        return [Matrix.Rotation(-k * around / count, 4, "X") @ Matrix.Translation((0, 0, r)) for k in range(count)]

    piece("Run7", run(7, PITCH), lambda name, place: link(p, name, place, PITCH))
    piece("Run9", run(9, PITCH), lambda name, place: link(p, name, place, PITCH))
    piece("Bend7", bend(7, math.pi, 10), lambda name, place: link(p, name, place, PITCH, WIDE - 0.12))

    def loop(track, circles, pitch, make):
        for i, (kind, _, _, _, long, r) in enumerate(sections(circles)):
            count = max(1, round(long * (r or 1) / pitch))
            places = run(count, long / count) if kind == "run" else bend(count, long, r)
            # Links of a bend and a run can touch, so a bend is a bit narrower and their sides never lie in one plane.
            wide = 0 if kind == "run" else 0.12
            piece(f"{track}{i + 1}", places, lambda name, place, wide=wide: make(name, place, pitch, wide))

    loop("Military", MILITARY, 3.8, lambda name, place, pitch, less: link(p, name, place, pitch, MILITARY_WIDE - less))

    def pair(name, place, pitch, less):
        for x in (4.0, -4.0):
            shoe(p, place @ Matrix.Translation((x, 0, 0)), 4.6 - less, pitch, name, 0.85, name)

    loop("Colossus", COLOSSUS, COLOSSUS_PITCH, pair)
    p.trim_hidden = lambda: 0
    objects, _ = p.finish()
    paint(objects, {o.name: ("#48595b", "Metal") for o in objects})
    export(out, "looks", "TrackBelts")
    for o in objects:
        print("BELT", o.name, sum(len(f.vertices) - 2 for f in o.data.polygons), [round(x, 2) for x in o.dimensions])


if __name__ == "__main__":
    main()
