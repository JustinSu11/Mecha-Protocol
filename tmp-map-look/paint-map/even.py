"""Takes the large blotches out of the ground tiles, or a grid shows from the air: even.py <folder in> <folder out>"""
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as nd
os.makedirs(sys.argv[2], exist_ok=True)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); back = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
for t, k in dict(calm=.9, rough=.8, worn=.8, cliff=.5).items():
    a = lin(np.asarray(Image.open(f"{sys.argv[1]}/{t}.png").convert("RGB")).astype("f4") / 255); s = len(a) * .09; low = nd.gaussian_filter(a, (s, s, 0), mode="wrap")
    Image.fromarray((np.clip(back(a - (low - low.mean((0, 1))) * k), 0, 1) * 255 + .5).astype("u1")).save(f"{sys.argv[2]}/{t}.png")
