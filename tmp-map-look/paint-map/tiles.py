"""tiles.py <folder>: the painted pictures of the maps' ground and of the rock in it, gray with a little warm and cool, so each map gives them its color.
calm (open sand), rough (earth with stones), worn (ways), cliff (blocks in courses, level, 240 studs)."""
import sys, os, math, numpy as np
from multiprocessing import Pool
from scipy import ndimage
from PIL import Image
OUT = sys.argv[1]; sys.path.insert(0, "/tmp/lab/paint/fit"); os.makedirs(OUT, exist_ok=True); sys.argv = ["ground.py", OUT]
import ground as g
MEAN = 0.6
def save(name, a):
    a = a / a.mean() * MEAN; Image.fromarray(np.uint8(np.clip(g.enc(np.clip(a, 0, 1)), 0, 1) * 255 + .5)).save(f"{OUT}/{name}.png"); print(name, a.min().round(2), a.max().round(2), a.std().round(3))
def cliff():
    M, S = 1024, 240; px = M / S; r = np.random.default_rng(11); v = np.zeros((M, M)); hue = np.zeros((M, M)); edge = np.zeros((M, M)); y0 = 0; tops = np.cumsum([0, 46, 30, 62, 38, 64]); assert tops[-1] == S; yy, xx = np.mgrid[0:M, 0:M] / px
    wave = ndimage.gaussian_filter1d(r.normal(size=M), 18 * px, mode="wrap"); wave = wave / wave.std() * 3.4; box = np.zeros((M, M), int); count = 0; share = np.zeros((M, M)); tone = []
    for lo, hi in zip(tops, tops[1:]):
        cuts = [r.uniform(0, 40)]; 
        while cuts[-1] - cuts[0] < S - 34: cuts.append(cuts[-1] + r.uniform(24, 110))
        cuts = np.array([c for c in cuts if c - cuts[0] < S - 22]); y = (yy + wave[None]) % S; here = (y >= lo) & (y < hi); lean = (y - (lo + hi) / 2) * r.uniform(-.3, .3); x = (xx + lean - cuts[0]) % S; k = np.searchsorted(cuts - cuts[0], x, side="right") - 1; box[here] = (count + k)[here]; share[here] = ((y - lo) / (hi - lo))[here]; count += len(cuts); tone += list(np.clip(r.normal(0, .12, len(cuts)), -.17, .17))
    tone = np.array(tone); same = np.ones((M, M), bool)
    for ax in (0, 1): same &= (box == np.roll(box, 1, ax)) & (box == np.roll(box, -1, ax))
    big = np.pad(same, M // 4, mode="wrap"); d = ndimage.distance_transform_edt(big)[M // 4:-M // 4, M // 4:-M // 4] / px
    base = 1 + tone[box] - .20 * (share - .45) ; out = base.copy(); hair = ndimage.gaussian_filter1d(r.normal(size=(48, 900)), 1.4, axis=1)
    for long, wide, n in ((60, 16, 700), (34, 6, 800)):
        for i in range(n):
            y, x = r.integers(0, M, 2); b = box[y, x]; a = r.normal(0 if (b % 3) else math.pi / 2, .07); L, W = long * px / 2 * r.uniform(.5, 1.1), wide * px / 2 * r.uniform(.5, 1.1); m = int(L * 1.1) + 2; gy, gx = np.mgrid[-m:m + 1, -m:m + 1]; u = (gx * math.cos(a) + gy * math.sin(a)) / L; w = (gy * math.cos(a) - gx * math.sin(a)) / W + .2 * u * u
            h = hair[i % 48][np.clip((w * W * 1.2 + 450).astype(int), 0, 899)]; q = np.ix_((np.arange(-m, m + 1) + y) % M, (np.arange(-m, m + 1) + x) % M); mask = np.clip((1 - np.maximum(np.abs(u) ** 2.5, np.abs(w) ** 3)) * 4 + h * .6, 0, 1) * (box[q] == b) * .75; out[q] += (base[y, x] + r.normal(0, .03) + h * .02 - out[q]) * mask
    rough = ndimage.gaussian_filter(r.normal(size=(M, M)), 4 * px, mode="wrap"); rough = np.clip(.6 + .4 * rough / rough.std(), .1, 1.6)
    # no joint runs all around a block: most planes only differ in tone, and here and there one steps back and throws a shadow
    part = ndimage.gaussian_filter(r.normal(size=(M, M)), 14 * px, mode="wrap"); part = np.clip(part / part.std() * 1.1 - .35, 0, 1); level = np.minimum(share, 1 - share) * 48 < d + 1.5
    out *= 1 - .5 * np.exp(-(d / (1.6 * rough + .2)) ** 1.3) * part * np.where(level, 1, .45) - .16 * np.exp(-d / 7) * (share > .5) * (.4 + part); out *= 1 + .26 * np.exp(-(d / (2.6 * rough + .4)) ** 2) * (share < .3) * level * (1 - part) * (rough > .55)
    warm = np.clip(out - 1, -1, 1)[..., None] * np.array([.05, 0, -.10]); save("cliff", np.clip(out[..., None] + warm, .15, 2))
def job(k):
    if k == "cliff": return cliff()
    seed, contrast, calm, stones = {"calm": (1, .05, True, 0), "rough": (11, .12, False, 260), "worn": (21, .05, True, 0)}[k]; save(k, g.tile(seed, contrast, calm, stones))
ORDER = os.environ.get("TILES", "calm,rough,worn,cliff").split(",")
if __name__ == "__main__":
    with Pool(2) as p: p.map(job, ORDER)
