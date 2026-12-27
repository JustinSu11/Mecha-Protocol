import sys
from round2 import *

q = np.array(json.load(open("fit.json")))
D = json.load(open("round2.json"))
L = look2(D[int(sys.argv[2])])
rows = [show(load("dry_dock", n), L, q) for n in sys.argv[1].split(",")]
Image.fromarray(np.vstack(rows)).save("big.jpg", quality=90)
