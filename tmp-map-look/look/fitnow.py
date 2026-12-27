import sys
from stage import *

names = sys.argv[1].split(",")
vs = [load("dry_dock", n) for n in names]
q = fit(vs)
json.dump([round(float(x), 5) for x in q], open("fit.json", "w"))
rows = []
for v in vs:
    D = v.D
    x = enc(np.clip(curve(q, v.D, v.S, v.A, v.far), 0, 1))
    m = (v.mask("ground", "landmark", "loose", "bed", "rock", "top") & ~v.over)[..., None]
    print(v.name, "over", v.over.mean().round(3))
    rows.append(np.hstack([v.now, np.where(m, x, v.now * 0.0 + 0.5)]))
Image.fromarray(np.uint8(np.vstack(rows) * 255)).resize((1600, 450 * len(rows))).save("fit.jpg", quality=88)
