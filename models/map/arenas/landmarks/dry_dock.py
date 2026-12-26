"""The Needle's Eye: a rock arch eight mechs high over the last harbor of a sea that dried up. A mech has walked right through
the harbor. The arch follows Etretat in France with its needle, https://en.wikipedia.org/wiki/%C3%89tretat, and is as high as
Shipton's Arch in China, 1,200 feet: https://geology.utah.gov/map-pub/survey-notes/what-is-the-biggest-natural-arch-in-the-world/"""

import math

import bmesh
import numpy as np
from mathutils import Matrix
from nature import Landmark, Rock
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from small import *

# Pale warm chalk like at Etretat, so the arch is the only light rock on the map. Beds of ochre run through it, and the salt
# of the lost sea lies around it. Broken beds and fallen blocks as at Delicate Arch and in Arches National Park, Utah.
KINDS = {"rock": dict(code="#eabb8c"), "bed": dict(code="#bc825a")}
# The dark beds, as (height, half as thick): the same on both legs, the span and the needle. The lowest one is the dark foot.
BEDS = ((-60, 106), (86, 7), (118, 3), (164, 11), (208, 4), (258, 9), (312, 5))


def wavy(noise, x, y):
    """How far the beds rise or sink at a place, so none is ruler straight."""
    return (noise.rough(x / 130, y / 130, x * 0, 2) - 0.5) * 22 + (noise.rough(x / 40, y / 40, x * 0, 2) - 0.5) * 9 + x * 0.02


def arch(w):
    r = Rock((-350, -160, -40), (430, 160, 380), 3.0, seed=11)
    # The thick foot, the span and the thin foot, then the needle beside it.
    r.limb([(-215, 10, -60, 118), (-222, 6, 120, 100), (-205, 0, 230, 86), (-178, 0, 300, 56)], 30, 0.9)
    r.limb([(-200, 0, 235, 78), (-110, -4, 292, 50), (-20, -8, 306, 40), (66, -6, 286, 38), (132, 0, 226, 38), (166, 4, 140, 42), (182, 6, 40, 52), (192, 8, -60, 84)], 34, 1.25)
    r.limb([(352, 40, -60, 78), (346, 38, 40, 46), (338, 34, 130, 33), (330, 30, 196, 21), (326, 28, 232, 7)], 20, 1.1)
    r.warp(150, 24)
    r.joints(52, 9)
    for x, y, z, size in ((-128, -52, 340, 34), (30, 40, 344, 28), (-268, -86, 140, 30), (212, -56, 150, 24)):
        r.cut(np.sqrt((r.x - x) ** 2 + (r.y - y) ** 2 + (r.z - z) ** 2) - size, 4)
    # Hard beds stand out a little all round, soft rock between them is set back: ledges at the same heights everywhere.
    height = r.z + wavy(r.noise, r.x, r.y)
    out = np.zeros(r.d.shape, np.float32)
    for middle, half in BEDS[1:]:
        out = np.maximum(out, np.clip((half - np.abs(height - middle)) / 3 + 0.5, 0, 1))
    r.d += (2.0 - out * 6.0).astype(np.float32)
    # No thin shelf or spike is left to stick out: the rock is shaved down and grown back.
    r.d = nd.gaussian_filter(nd.minimum_filter(nd.maximum_filter(r.d, 5), 5), 0.7)
    r.veins(95, 0.035, 15, 0.22)  # upright cracks that wander and end
    r.wear(((90, 7.0), (34, 4.5), (13, 1.6)))
    bedded(w, r)
    fallen(w)


def bedded(w, r, most=44000):
    """The arch as one surface, cut along the beds, so each color lies flush in it: the dark beds, what looks down and the
    foot are the darker rock."""
    v, f = r.mesh(most)
    dark, edge = r.shade(v)
    rise = wavy(r.noise, v[:, 0], v[:, 1])
    made = bmesh.new()
    points = [made.verts.new((float(x), float(y), float(z + up))) for (x, y, z), up in zip(v, rise)]
    for face in f:
        made.faces.new([points[k] for k in face])
    for middle, half in BEDS:
        for z in (middle - half, middle + half):
            parts = [*made.verts, *made.edges, *made.faces]
            bmesh.ops.bisect_plane(made, geom=parts, plane_co=(0, 0, z), plane_no=(0, 0, 1))
    bmesh.ops.triangulate(made, faces=made.faces[:])
    made.verts.index_update()
    flat = np.array([p.co for p in made.verts], np.float32)
    faces = np.array([[p.index for p in face.verts] for face in made.faces])
    made.free()
    back = flat.copy()
    back[:, 2] -= wavy(r.noise, flat[:, 0], flat[:, 1])
    height = flat[faces, 2].mean(1)
    a, b, c = (back[faces[:, k]] for k in range(3))
    normal = np.cross(b - a, c - a)
    under = normal[:, 2] < -0.5 * np.linalg.norm(normal, axis=1)
    bed = under.copy()
    for middle, half in BEDS:
        bed |= np.abs(height - middle) < half
    for kind, chosen in (("rock", ~bed), ("bed", bed)):
        used, local = np.unique(faces[chosen], return_inverse=True)
        near = cKDTree(v).query(back[used])[1]
        w.stones.setdefault(kind, []).append((back[used], local.reshape(-1, 3), dark[near], edge[near], np.zeros(len(used))))
    for middle, size in r.boxes(18.0):
        w.solid.append({"shape": "Block", "size": [round(float(s), 2) for s in size], "frame": Matrix.Translation(middle.tolist())})


def fallen(w):
    """Blocks that came off the arch and lie at its feet: a few big ones and many small ones around them."""
    pick = np.random.default_rng(17)
    feet = ((-220, 0, 130, 100), (188, 8, 95, 70), (350, 40, 90, 65))
    for heap, (fx, fy, out_x, out_y) in enumerate(feet):
        spots = []
        for n in range(16):
            way = math.tau * n / 16 + pick.uniform(-0.2, 0.2)
            far = pick.uniform(1.0, 1.45)
            size = pick.uniform(17, 25) if n % 5 == heap else pick.uniform(6, 13)
            spots.append((fx + math.cos(way) * out_x * far, fy + math.sin(way) * out_y * far, size))
        low, high = np.min(spots, 0)[:2] - 50, np.max(spots, 0)[:2] + 50
        grounds = [w.ground_at(float(x), float(y)) for x, y, _ in spots]
        r = Rock((low[0], low[1], min(grounds) - 30), (high[0], high[1], max(grounds) + 60), 2.5, seed=20 + heap)
        for (x, y, size), ground in zip(spots, grounds):
            # A slab with flat broken faces, sunk a third into the ground.
            half = np.array((size, size * pick.uniform(0.6, 0.85), size * pick.uniform(0.45, 0.65)))
            c, s = math.cos(a := pick.uniform(0, math.tau)), math.sin(a)
            px, py, pz = r.x - x, r.y - y, r.z - (ground + half[2] * 0.35)
            u, v = px * c + py * s, py * c - px * s
            d = np.maximum.reduce([np.abs(u) - half[0], np.abs(v) - half[1], np.abs(pz + u * pick.uniform(-0.3, 0.3)) - half[2]])
            for _ in range(3):
                n = pick.normal(size=3)
                n /= np.linalg.norm(n)
                d = np.maximum(d, px * n[0] + py * n[1] + pz * n[2] - size * 0.75)
            r.add(d.astype(np.float32), 1.0)
        r.wear(((30, 1.8), (11, 0.8)))
        w.stone(r, "bed", most=5000, solid=14.0)


def harbor(w):
    pick = w.random
    # A street of houses. The mech came through its middle.
    for k in range(9):
        x, y = -152 + k * 19, -214 - k * 3 + (k % 2) * 3
        f = w.at(x, y, -9 + pick.uniform(-4, 4), 14)
        w.put(pick.choice(("house", "cottage", "shop")), f @ FLAT if k in (2, 3, 6) else f, ("red", "slate", "teal")[k % 3])
    for k in range(6):
        x, y = -150 + k * 22, -240 - k * 3
        f = w.at(x, y, -8, 5)
        w.put(("truck", "van", "dumper")[k % 3], f @ FLAT if k in (1, 4) else f, ("ochre", "teal", "red")[k % 3])
    # The pier, with boats that lie on the dry ground on both sides.
    for k in range(8):
        f = w.at(74, -196, 62, 6) @ move(k * 8 - 28)
        w.put("pier", f @ FLAT if k == 4 else f, "bone")
    for x, y, t, name, paint, heel in ((44, -170, 80, "boat", "teal", 14), (62, -146, 50, "boat", "red", -16), (104, -226, 74, "tug", "sage", 12), (122, -196, 40, "boat", "ochre", -13), (136, -170, 95, "tug", "teal", 15)):
        w.put(name, w.at(x, y, t, 5) @ turn(heel, "X") @ move(0, 0, -0.4), paint)
    # Two freighters: one stepped on in the middle, one still whole.
    coaster(w, w.at(-6, -112, 14, 20), "teal", True)
    coaster(w, w.at(96, 74, 116, 16) @ turn(7, "X") @ move(0, 0, -0.8), "red")
    w.put("quay_crane", w.at(40, -218, 20, 6), "ochre")
    w.put("quay_crane", w.at(140, -236, 130, 6) @ move(0, 0, 3.4) @ turn(90, "X"), "ochre")
    for i, (x, y, t) in enumerate(((-64, -160, 10), (-52, -150, 34), (-70, -146, 80), (150, -210, 15), (158, -198, 70), (10, -240, 5))):
        w.put("box", w.at(x, y, t, 6), ("ochre", "teal", "red", "bone")[i % 4])
    w.put("bent_mast", w.at(-92, -176, 200, 2), "red")
    crates(w, w.at(24, -196, 0, 3), 12, 9)
    crates(w, w.at(-30, -188, 0, 3), 12, 10)
    w.tracks([(-150, -330, 0), (-96, -214, 0), (-6, -112, 0), (30, 10, 0), (40, 230, 0)], 20, 11)
    w.tracks([(210, -300, 0), (150, -236, 0), (72, -196, 0), (-36, -232, 0), (-90, -300, 0)], 20, 11)


def quay(w):
    """A slab of the harbor's quay, 8 by 6 meters, with the seam to the next one. It goes far into the ground, so no gap shows
    where the ground falls."""
    w.box("paving", "slab", (7.9, 5.9, 1.9), move(0, 0, -0.6), cut=0.22, bare="b")


def quay_edge(w):
    """The wall of the quay toward the water that is gone: a lip of dark stone with two posts that the boats were tied to."""
    w.box("slate", "calm", (7.9, 1.3, 2.4), move(0, 0, -0.55), (1.0, 0.8), cut=0.28, bare="b")
    for x in (-2.4, 2.4):
        w.box("slate", "steel", (0.55, 0.55, 0.7), move(x, 0, 0.95), (0.8, 0.8), cut=0.12, bare="b")
        w.box("ochre", "steel", (0.8, 0.8, 0.25), move(x, 0, 1.42), (0.75, 0.75), cut=0.08, bare="b")


own(quay, quay_edge)


def landmark():
    w = Landmark("NeedlesEye", "dry_dock", 11)
    arch(w)
    harbor(w)
    return w
