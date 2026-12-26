"""The Needle's Eye: a rock arch eight mechs high over the last harbor of a sea that dried up. A mech has walked right through
the harbor. The arch follows Etretat in France with its needle, https://en.wikipedia.org/wiki/%C3%89tretat, and is as high as
Shipton's Arch in China, 1,200 feet: https://geology.utah.gov/map-pub/survey-notes/what-is-the-biggest-natural-arch-in-the-world/"""

import math

from nature import Landmark, Rock
from small import *

# Pale chalk like at Etretat, so the arch is the only light rock on the map.
KINDS = {"rock": dict(code="#e0bf9f")}


def arch(w):
    r = Rock((-350, -160, -40), (430, 160, 380), 3.0, seed=11)
    # The thick foot, the span and the thin foot, then the needle beside it.
    r.limb([(-215, 10, -60, 118), (-222, 6, 120, 100), (-205, 0, 230, 86), (-178, 0, 300, 56)], 30, 0.9)
    r.limb([(-200, 0, 235, 78), (-110, -4, 292, 50), (-20, -8, 306, 40), (66, -6, 286, 38), (132, 0, 226, 38), (166, 4, 140, 42), (182, 6, 40, 52), (192, 8, -60, 84)], 34, 1.25)
    r.limb([(352, 40, -60, 78), (346, 38, 40, 46), (338, 34, 130, 33), (330, 30, 196, 21), (326, 28, 232, 7)], 20, 1.1)
    r.warp(150, 24)
    r.joints(52, 13)
    r.layers((10, 34), 7.5)
    r.wear(((90, 9.0), (30, 3.0), (11, 1.2)))
    w.stone(r, most=52000)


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
