# Reads the pictures and writes out/haze.csv. python measure.py <folder of the raw captures> name=timestamp ...
import glob, math, sys
from PIL import Image
DIST = [100, 800, 1600, 3200, 6400, 16000]
def points(w, h):
    f = h / 2 / math.tan(math.radians(35))
    for i, d in enumerate(DIST):
        x = w / 2 + math.tan(math.radians((i - 2.5) * 11)) * f
        yield d, x - 0.02 * f, x + 0.02 * f
def average(im, x, y):
    x, y = round(x), round(y)
    p = [im.getpixel((a, b)) for a in range(x - 2, x + 3) for b in range(y - 2, y + 3)]
    return [sum(c) / 25 for c in zip(*p)]
def light(c): return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def measure(im):
    rows, first = [], None
    for d, b, w in points(*im.size):
        black, white = average(im, b, im.size[1] / 2), average(im, w, im.size[1] / 2)
        gap = light(white) - light(black)
        first = first or gap
        rows.append((d, black, white, gap / first))
    return rows
if __name__ == "__main__":
    for a in sys.argv[2:]:
        name, t = a.split("=")
        print(name)
        for d, b, w, s in measure(Image.open(glob.glob(f"{sys.argv[1]}/*{t}*")[0]).convert("RGB")):
            print(f"  {d:6} black {b[0]:.0f},{b[1]:.0f},{b[2]:.0f} white {w[0]:.0f},{w[1]:.0f},{w[2]:.0f} left {s:.3f}")
