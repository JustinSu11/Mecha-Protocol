"""Measures of a set of Roblox pictures, without a model. One row per graded set (round, map)."""
import json, re, sys, pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.color import rgb2lab
P = pathlib.Path('/mnt/project-files/arena-maps/critic'); MAPS = 'dry_dock glacier crevasse fairground watch_hill caldera slag_works'.split()
VIEWS = [f'lift{n}' for n in range(0, 32, 4)] + ['hero', 'place', 'air']
W, H = 800, 450
def grades(text):
    g = {}
    for line in text.splitlines():
        c = [x.strip(' *') for x in line.split('|')]
        if len(c) > 3 and c[1] in list('12345678') and int(c[1]) not in g:
            m = re.match(r'(\d+(\.\d+)?)', c[3]); 
            if m: g[int(c[1])] = float(m[1])
    return [g.get(i) for i in range(1, 9)]
def approved(m):
    a = np.asarray(Image.open(f'/tmp/wt14/docs/maps/approved/{m}.jpg').convert('RGB').resize((W, H)))
    return a
def sky(rgb):
    # sky and signs: from the top down until the first thing that isn't sky colored, bright and blue
    r, g, b = [rgb[..., k].astype(int) for k in range(3)]
    s = (b > 150) & (b - r > 12) & (g > 110) | ((r > 215) & (g > 225) & (b > 228))
    s[int(H * .62):] = False
    return nd.binary_opening(s, iterations=2)
def picture(rgb, hud=True):
    lab = rgb2lab(rgb); L = lab[..., 0]; land = ~sky(rgb)
    yy, xx = np.mgrid[0:H, 0:W]
    ok = land.copy()
    if hud:  # the own mech and its lift
        ok &= ~((yy > H * .55) & (abs(xx - W / 2) < W * (.12 + .45 * (yy / H - .55) / .45)))
    sat = np.hypot(lab[..., 1], lab[..., 2]); ok &= sat < 75  # signs
    f = {}; low = ok & (yy > H * .5); mid = ok & (yy > H * .22) & (yy < H * .5)
    a = rgb.astype(int)
    f['burnt'] = ((a >= 243).sum(-1) >= 2)[ok].mean()
    f['dark'] = (L[ok] < 18).mean()
    for name, m in (('ground', low), ('rock', mid)):
        if m.sum() < 500: m = ok
        w = m.astype(float)
        blur = lambda im, s: nd.gaussian_filter(im * w, s) / np.maximum(nd.gaussian_filter(w, s), 1e-3)
        b = [L, blur(L, 1.5), blur(L, 5), blur(L, 16), blur(L, 45)]
        for k, t in enumerate(('fine', 'small', 'mid', 'large')): f[f'{name}_{t}'] = np.std((b[k] - b[k + 1])[m])
        f[f'{name}_light'] = np.median(L[m]); f[f'{name}_spread'] = np.subtract(*np.percentile(L[m], [95, 5])); f[f'{name}_sat'] = np.median(sat[m])
    f['noise_share'] = f['ground_fine'] / (f['ground_mid'] + f['ground_large'] + 1e-3)
    f['rock_noise_share'] = f['rock_fine'] / (f['rock_mid'] + f['rock_large'] + 1e-3)
    A, B = lab[low] if low.sum() > 500 else lab[ok], lab[mid] if mid.sum() > 500 else lab[ok]
    f['apart'] = np.linalg.norm(np.median(A, 0) - np.median(B, 0)); f['apart_light'] = np.median(B[:, 0]) - np.median(A[:, 0])
    hue = np.histogram(np.arctan2(lab[..., 2], lab[..., 1])[ok], 24, (-np.pi, np.pi), weights=sat[ok])[0]; p = hue / hue.sum(); f['hues'] = -(p[p > 0] * np.log(p[p > 0])).sum()
    gx = np.hypot(nd.sobel(L, 0), nd.sobel(L, 1)); f['edges'] = (gx[ok] > 25).mean()
    f['haze'] = np.std(L[mid & (yy > H * .3)]) / (np.std(L[low]) + 1) if mid.sum() > 500 and low.sum() > 500 else np.nan
    # how much the ground repeats: the highest peak of its autocorrelation away from the middle
    t = (L - nd.gaussian_filter(L, 12))[int(H * .72):, :int(W * .3)]; t = (t - t.mean()) / (t.std() + 1e-6)
    c = np.fft.ifft2(abs(np.fft.fft2(t)) ** 2).real / t.size; c = np.fft.fftshift(c); cy, cx = np.array(c.shape) // 2; c[cy - 8:cy + 9, cx - 8:cx + 9] = 0; f['repeat'] = c.max()
    return f
def far(rgb, m, rng=np.random.default_rng(1)):
    ref = approved(m); D = rng.normal(size=(24, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
    q = np.linspace(.02, .98, 49); pts = [rgb2lab(im)[~sky(im)] for im in (rgb, ref)]
    return float(np.mean([abs(np.quantile(pts[0] @ d, q) - np.quantile(pts[1] @ d, q)).mean() for d in D]))
def one(job):
    r, m, files, g = job; rows = []; near = np.nan
    for v, path in files.items():
        with Image.open(path) as im: rgb = np.asarray(im.convert('RGB').resize((W, H), Image.LANCZOS))
        rows.append((v, picture(rgb, v.startswith('lift'))))
        if v == 'hero' and m in MAPS: near = far(rgb, m)
    keys = rows[0][1].keys(); play = [f for v, f in rows if v != 'air']
    out = {k: float(np.nanmean([f[k] for f in play])) for k in keys}; out['to_approved'] = near
    return dict(round=r, map=m, grades=g, f=out)
if __name__ == '__main__':
    jobs = []
    for r in range(2, 10):
        for m in MAPS:
            d = P / f'roblox-{r}/{m}' if r < 9 else pathlib.Path('/tmp/rbxlook10'); c = d / 'critique.md' if r < 9 else pathlib.Path(f'/tmp/wt14/tmp-map-look/critiques/round-9/{m}.md')
            if not c.exists(): continue
            files = {v: d / f'{m}-{v}.jpg' for v in VIEWS if (d / f'{m}-{v}.jpg').exists()}
            if len(files) > 8: jobs.append((r, m, files, grades(c.read_text())))
    with ProcessPoolExecutor(4) as pool: rows = list(pool.map(one, jobs))
    json.dump(rows, open('/tmp/lab/score/rows.json', 'w')); print(len(rows), 'sets', [(x['round'], x['map']) for x in rows if None in x['grades']])
