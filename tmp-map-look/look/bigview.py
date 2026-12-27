"""bigview.py <views> <number of a look in round2.json, or trial>: draws today's look on the left and this look on the right into big.jpg"""

import sys

from round2 import *

q = np.array(json.load(open("fit.json")))
f = json.load(open("trial.json")) if sys.argv[2] == "trial" else json.load(open("round2.json"))[int(sys.argv[2])]
rows = []
for n in sys.argv[1].split(","):
    v = load("dry_dock", n)
    rows.append(np.hstack([np.uint8(v.now * 255 + 0.5), np.full((v.now.shape[0], 12, 3), 255, "u1"), show(v, look2(f), q)]))
Image.fromarray(np.vstack(rows)).save("big.jpg", quality=90)
