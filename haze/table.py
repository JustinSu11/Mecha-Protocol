# python table.py <folder of raw captures> <file with name=timestamp lines>: writes out/*.png and out/haze.csv
import glob, os, sys
from PIL import Image
from measure import measure, light
os.makedirs("out", exist_ok=True)
shots = {}
for line in open(sys.argv[2]).read().split():
    name, stamp = line.split("=")
    im = Image.open(glob.glob(f"{sys.argv[1]}/*{stamp}*")[0]).convert("RGB")
    im.save(f"out/{name}.png", optimize=True)
    shots[name] = measure(im)
with open("out/haze.csv", "w", newline="\n") as f:
    f.write("sky,density,exposure,distance,black_r,black_g,black_b,white_r,white_g,white_b,left_vs_100,left_vs_density_0\n")
    for name, rows in shots.items():
        dark = name.startswith("dark-")
        sky, density = name.replace("dark-", "").rsplit("-", 1)
        base = None if dark else shots.get(f"{sky}-0")
        for i, (d, b, w, left) in enumerate(rows):
            clean = ""
            if base:
                clean = f"{(light(w) - light(b)) / (light(base[i][2]) - light(base[i][1])):.3f}"
            f.write(f"{sky},{density},{-1 if dark else 0.5},{d}," + ",".join(f"{c:.1f}" for c in b + w) + f",{left:.3f},{clean}\n")
