"""The Spine: a needle of lava eleven mechs high, pushed out of the crater's lake and still hot in its cracks. Drill crews came
for its heat and lie flat around it. It follows the spine that grew 1,000 feet out of Mount Pelee in 1903:
https://www.usgs.gov/media/images/volcanic-spine-mt-pelee"""

import math

from nature import Landmark, Rock, smoothstep
from small import *

# Fresh rock is nearly black, so it stands out from the old gray cliffs around the crater.
KINDS = {"lava": None, "rock": dict(code="#443a3c")}


def spine(w):
    r = Rock((-240, -240, -50), (240, 240, 590), 3.0, seed=23)
    r.limb([(0, 0, -60, 150), (-6, 4, 10, 114), (-12, 6, 104, 92), (-6, 8, 248, 70), (8, 4, 364, 50), (22, -1, 452, 30), (33, -5, 507, 18), (43, -10, 570, 3)], 24, 0.8, 0.5)
    r.limb([(-92, 60, -60, 70), (-96, 58, 60, 40), (-92, 52, 176, 26), (-84, 46, 248, 6)], 22)
    r.limb([(104, -58, -60, 66), (104, -60, 40, 40), (98, -62, 135, 24), (92, -60, 190, 6)], 22)
    r.warp(150, 13)
    smooth = r.d.copy()
    r.joints(48, 13)
    r.layers((26, 70), 3.5, (0.2, 0.1))
    r.wear(((80, 9.0), (28, 3.0), (10, 1.2)))
    r.veins(95, 0.03, 26, 0.35)
    w.stone(r, most=54000)
    # The melt inside shows where the cracks are deepest.
    core = Rock((-240, -240, -50), (240, 240, 590), 4.0, seed=23)
    core.limb([(0, 0, -60, 138), (-6, 4, 10, 103), (-12, 6, 104, 82), (-6, 8, 248, 60), (8, 4, 364, 39), (20, -1, 437, 14)], 24, 0.8, 0.5)
    core.limb([(-92, 60, -60, 58), (-96, 58, 60, 29), (-92, 52, 150, 14)], 22)
    core.limb([(104, -58, -60, 54), (104, -60, 40, 29), (98, -62, 108, 12)], 22)
    core.warp(150, 13)
    w.stone(core, "lava", 6000, 0, crust=1.0)


def camp(w):
    pick = w.random
    # The road runs around the lake at 300 to 480 studs. The crews stand between it and the lava.
    around = lambda a, far: (math.cos(math.radians(a)) * far, math.sin(math.radians(a)) * far)
    for k, a in enumerate(range(-140, 220, 40)):
        x, y = around(a, 272)
        w.put("bent_derrick" if k % 5 in (1, 4) else "derrick", w.at(x, y, a + 180, 12), ("red", "ochre", "orange")[k % 3])
        for j, (da, far, gone) in enumerate(((6, 268, 0), (9.5, 270, 1), (13, 276, 0))):
            p = around(a + da, far)
            w.put("tall_tank", w.at(*p, a, 9) @ (FLAT if (j + k) % 4 == 1 else Matrix()), ("bone", "sage", "teal")[(j + k) % 3])
        p = around(a - 7, 276)
        w.put(("truck", "dumper")[k % 2], w.at(*p, a + 80 + pick.uniform(-20, 20), 6) @ (FLAT if k % 3 == 1 else Matrix()), ("ochre", "teal", "red")[k % 3])
        p = around(a - 11, 268)
        if k % 3 == 2:
            w.put("cottage", w.at(*p, a + 90, 8) @ FLAT, "slate")
        else:
            w.put("cabin", w.at(*p, a + 90, 7), ("bone", "sage")[k % 2])
        crates(w, w.at(*around(a + 3, 284), 0, 2), 9, 7)
    w.put("bent_mast", w.at(*around(-122, 280), 0, 2), "red")
    w.put("mast", w.at(*around(20, 280), 0, 2), "red")
    w.tracks([(*around(a, 262 + 22 * math.sin(math.radians(a * 5))), 0) for a in range(-150, 170, 12)], 20, 11)


def landmark():
    w = Landmark("Spine", "caldera", 23)
    spine(w)
    camp(w)
    return w
