"""The Needle's Eye: a rock arch eight mechs high over the last harbor of a sea that dried up. A mech has walked right through
the harbor. The arch follows Etretat in France with its needle, https://en.wikipedia.org/wiki/%C3%89tretat, and is as high as
Shipton's Arch in China, 1,200 feet: https://geology.utah.gov/map-pub/survey-notes/what-is-the-biggest-natural-arch-in-the-world/"""

import math

from nature import Landmark, Rock
from small import *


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
        paint, roof = ("bone", "sage", "bone", "ochre")[k % 4], ("red", "slate", "teal")[k % 3]
        (flat_house if k in (2, 3, 6) else house)(w, f, pick.choice((10, 12, 14)), 8, *(() if k in (2, 3, 6) else (pick.choice((1, 2, 2)),)), paint, roof)
    for k in range(6):
        x, y = -150 + k * 22, -240 - k * 3
        f = w.at(x, y, -8, 5)
        truck(w, f, ("ochre", "teal", "red")[k % 3], ("box", "tank", "earth")[k % 3]) if k not in (1, 4) else truck(w, f @ PRESSED, "red")
    # The pier, with boats that lie on the dry ground on both sides.
    jetty(w, w.at(74, -196, 62, 6), 64, 4.5, 2.6, 0.55)
    for x, y, t, long, paint, heel in ((44, -170, 80, 17, "teal", 14), (62, -146, 50, 13, "red", -16), (104, -226, 74, 20, "sage", 12), (122, -196, 40, 15, "ochre", -13), (136, -170, 95, 18, "teal", 15)):
        boat(w, w.at(x, y, t, 5) @ turn(heel, "X") @ move(0, 0, -0.4), long, paint)
    # Two freighters: one stepped on in the middle, one still whole.
    coaster(w, w.at(-6, -112, 14, 20), 60, "teal", 0.52)
    coaster(w, w.at(96, 74, 116, 16) @ turn(7, "X") @ move(0, 0, -0.8), 54, "red")
    dock_crane(w, w.at(40, -218, 20, 6))
    dock_crane(w, w.at(140, -236, 130, 6), "ochre", True)
    for i, (x, y, t) in enumerate(((-64, -160, 10), (-52, -150, 34), (-70, -146, 80), (150, -210, 15), (158, -198, 70), (10, -240, 5))):
        container(w, ("ochre", "teal", "red", "bone")[i % 4], w.at(x, y, t, 6) @ move(0, 0, 1.3))
    mast(w, w.at(-92, -176, 200, 2), 24, "red", 118)
    crates(w, w.at(24, -196, 0, 3), 12, 9)
    crates(w, w.at(-30, -188, 0, 3), 12, 10)
    w.tracks([(-150, -330, 0), (-96, -214, 0), (-6, -112, 0), (30, 10, 0), (40, 230, 0)], 20, 11)
    w.tracks([(210, -300, 0), (150, -236, 0), (72, -196, 0), (-36, -232, 0), (-90, -300, 0)], 20, 11)


def landmark():
    w = Landmark("NeedlesEye", "dry_dock", 11)
    arch(w)
    harbor(w)
    return w
