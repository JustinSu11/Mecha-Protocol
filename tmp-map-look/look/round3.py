"""Round 3: does the look survive as tiles? 21 ways to tile it, the look without tiles, the winner of round 2 and today's, for two critics."""

import shutil
import sys
from multiprocessing import Pool

import round1
from new_ground import *
from round1 import TASK, design, sheets
from round2 import look2

round1.F = dict(
    wide=(160, 240, 360),
    pattern=("regular", "organic"),
    mix=(0, 24, 84),
    reach=(1.0, 1.8),
    earth=(0.66, 0.42),
    crack=(1.0, 1.8),
    stones=(1.0, 1.6),
    dark=(0.85, 0.68),
    salt_share=(0.22, 0.34),
)
VIEWS = (("lift24", 31), ("lift16", 32))


def one(f):
    look = {**BASE, **look2({**json.load(open("trial.json")), "dark": f["dark"], "salt_share": f["salt_share"]})}
    look |= {key: f[key] for key in ("reach", "earth", "crack", "stones")}
    ground, _ = whole(look)
    sheet = Sheet(ground_tiles.make(look))
    q = np.array(json.load(open("fit.json")))
    plain = np.ones(ground.shape, "f4")
    out = []
    for name, _ in VIEWS:
        v = load("dry_dock", name)
        out.append(look_at(v, *tiled(v, look, sheet, ground, plain, f["wide"], f["pattern"], f["mix"]), q))
    return out


if __name__ == "__main__":
    looks = design(21, 3)
    json.dump(looks, open("round3.json", "w"))
    q = np.array(json.load(open("fit.json")))
    with Pool(4) as pool:
        made = pool.map(one, looks, chunksize=1)
    for i, (name, seed) in enumerate(VIEWS):
        v = load("dry_dock", name)
        pics = [m[i] for m in made]
        pics += [show(v, look2(json.load(open("trial.json"))), q), show(v, look2(json.load(open("round2.json"))[22]), q)]
        pics.append(np.uint8(v.now * 255 + 0.5))
        out = f"{WORK}/crit/r3-{name}"
        sheets(pics, np.random.default_rng(seed).permutation(24), out, TASK)
        shutil.copy(sys.argv[1], out + "/refs.jpg")
