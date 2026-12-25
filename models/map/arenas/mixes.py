"""Can every wreck stand on every site of a map, in all four quarter turns? python3 mixes.py <map>  -> <map>/mixes.json
Checked one wreck at a time next to the landmark and the map's own walls and boulders, as the game mixes them for each match."""

import json
import os
import re

from standing import *

fixed_ = []
if "bare" not in sys.argv:
    for file in ("fixed.json", "open.json"):  # what dress.py and open_ground.py put down
        fixed_ += json.load(open(RUN + file)) if os.path.exists(RUN + file) else []
grid, fine = Now.grid, fine_raster(LC, fine_bare)
for e in fixed_:
    if e["kind"] == "wall":
        a = e["at"]
        M = Matrix((a[3:6], a[6:9], a[9:12])).to_4x4()
        M.translation = Vector(a[:3])
        C = circles_of(W.FIXED[e["piece"]](), M)
        keep(C)
        grid, fine = raster(C, grid), fine_raster(C, fine)
    if e["kind"] == "boulder" and e["scale"][0] * 45 >= 13:
        C = np.array([[e["at"][0], e["at"][1], e["scale"][0] * 38, 0]])
        keep(C)
        grid, fine = raster(C, grid), fine_raster(C, fine)
room, big, lifts_ok, near = reach(grid)
way, used = ways(big)
LIMIT = np.maximum(way0 * 1.25 + 100, way + 60)
base = big.sum()
mods = {k: f() for k, f in W.MODULES.items()}
out, circles = {}, {}
t0 = time.time()
for k, (x, y, z, turn) in enumerate(sites):
    for name, w in mods.items():
        for q in range(4):
            M = place(x, y, ground(x, y), math.radians(turn) + q * math.pi / 2)
            C = circles[k, name, q] = circles_of(w, M)
            r, b, l, n = reach(raster(C, grid))
            bad = []
            if (lifts_ok & ~l).any():
                bad.append(f"lifts {int((lifts_ok & ~l).sum())}")
            if ((n > NEAR) & (n > near + 1)).any():
                bad.append("sites")
            p = int((big & r & ~b).sum())
            if p > 600:
                bad.append(f"pocket {p}")
            if (used & ~b).any() and not (lifts_ok & ~l).any():
                w_, _ = ways(b, np.maximum(LIMIT, way + 1))
                if w_ is None:
                    bad.append("way")
            if min(lift_gap(a, c) - r_ for a, c, r_, _ in C) < 6:
                bad.append("lift room")
            g = gaps(C)
            if g:
                bad.append(f"gap {g}")
            if bad:
                out.setdefault(str(k), {}).setdefault(name, {})[q] = bad
from collections import Counter

hard_ = {
    k: {n: {q: b for q, b in v.items() if any(not s.startswith("gap") for s in b)} for n, v in d.items()}
    for k, d in out.items()
}
hard_ = {k: {n: v for n, v in d.items() if v} for k, d in hard_.items()}
print(
    NAME,
    "of 480: hard",
    sum(len(v) for d in hard_.values() for v in d.values()),
    "gaps only",
    sum(len(v) for d in out.values() for v in d.values()) - sum(len(v) for d in hard_.values() for v in d.values()),
    f"{time.time() - t0:.0f}s",
)
for k, d in hard_.items():
    c = Counter(re.sub(r" \d+", "", s) for v in d.values() for b in v.values() for s in b)
    print(
        "  site",
        k,
        [round(float(v)) for v in sites[int(k)][:2]],
        "wrecks that never fit",
        [n for n, v in d.items() if len(v) == 4],
        "some turns",
        [n for n, v in d.items() if len(v) < 4],
        dict(c),
    )
json.dump(out, open(RUN + "mixes.json", "w"))

# Whole matches: ten different wrecks at once, each turned at random
MATCHES = 40
random, bad = np.random.default_rng(1), Counter()
for _ in range(MATCHES):
    m, f = grid, fine
    for site, name in enumerate(random.permutation(list(mods))[: len(sites)]):
        C = circles[site, name, int(random.integers(4))]
        m, f = raster(C, m), fine_raster(C, f)
    r, b, *_ = reach(m)
    lifts, near = np.split(fine_open(f), [len(pads)])
    if not lifts.all():
        bad[f"{int((~lifts).sum())} lifts cut off"] += 1
    if not near.all():
        bad[f"{int((~near).sum())} sites cut off"] += 1
    w, _ = ways(b)
    longer = float(np.nanmax(w / np.maximum(way, 1)))
    if not np.isfinite(longer) or longer > 1.4:
        bad["a way more than 40% longer"] += 1
print(NAME, f"{MATCHES} whole matches:", dict(bad) or "every lift and site can be reached")
