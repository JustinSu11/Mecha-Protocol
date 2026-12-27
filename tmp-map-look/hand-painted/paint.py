"""Three looks of the same rock and the same ground, as gray pictures that tile and get tinted: paint.py <out>. B keeps the relief and
paints light, cool shade and bright edges over it with a brush. C is painted from scratch: fewer and larger planes, no relief."""
import os, sys, time
import numpy as np
from scipy import ndimage
from PIL import Image
sys.path[:0] = ["/tmp/wt14/models/map/arenas", "/tmp/wt14/models/map", "/tmp/wt14/models/kit"]
import pictures as P
S = P.SIDE
N = 1024

def small(a):
    h = a.reshape(N, S // N, N, S // N, *a.shape[2:]); return h.mean((1, 3))

def ramp(t, colors):
    c = np.array(colors, float); t = np.clip(t, 0, 1) * (len(c) - 1); i = np.minimum(t.astype(int), len(c) - 2)
    return c[i] * (1 - (t - i)[..., None]) + c[i + 1] * (t - i)[..., None]

def dabs(value, colors, count, long, wide, angle, spread, seed, jitter=0.05, start=None):
    """Paints a field again with brush dabs. Each dab has one color, taken from the field at its middle. `angle` can be a field."""
    pick = np.random.default_rng(seed); out = (ramp(value, colors) if start is None else start).copy()
    m = int(long) + 2; yy, xx = np.mgrid[-m : m + 1, -m : m + 1].astype(float)
    bristle = ndimage.gaussian_filter1d(pick.normal(0, 1, (64, 2 * m + 1)), 1.0, axis=1)
    for k in range(count):
        x, y = pick.integers(0, N, 2)
        a = (angle[y, x] if isinstance(angle, np.ndarray) else angle) + pick.normal(0, spread)
        big = pick.uniform(0.5, 1.0)
        u = (xx * np.cos(a) + yy * np.sin(a)) / (long * big); v = (-xx * np.sin(a) + yy * np.cos(a)) / (wide * big) + 0.3 * u * u
        hair = bristle[k % 64][np.clip((v * m * 0.5 + m).astype(int), 0, 2 * m)]
        cover = np.clip((1 - np.maximum(np.abs(u) ** 2.5, np.abs(v) ** 3)) * 5 + hair * 0.5, 0, 1)[..., None] * pick.uniform(0.6, 0.95)
        c = ramp(np.array(value[y, x] + pick.normal(0, jitter)), colors) + hair[..., None] * 0.012
        q = np.ix_((np.arange(-m, m + 1) + y) % N, (np.arange(-m, m + 1) + x) % N)
        out[q] = out[q] * (1 - cover) + c * cover
    return out

def save(folder, name, color, mean):
    light = np.clip(color, 0, 1)
    lin = np.where(light <= 0.04045, light / 12.92, ((light + 0.055) / 1.055) ** 2.4)
    print(name, "mean light", lin.mean((0, 1)).round(3))
    out = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    Image.fromarray(np.uint8(out * 255 + 0.5)).save(os.path.join(folder, name + ".png"))

def g(a, s): return ndimage.gaussian_filter(a, s, mode="wrap")
# shade is a cool violet, the light is warm: as light on gray, so the tint of a map still decides the color
ROCK = [(0.27, 0.25, 0.37), (0.45, 0.44, 0.55), (0.63, 0.62, 0.68), (0.76, 0.74, 0.74), (0.87, 0.83, 0.77)]
EARTH = [(0.50, 0.46, 0.56), (0.64, 0.61, 0.66), (0.76, 0.74, 0.74), (0.87, 0.84, 0.79)]

def edges(height, near, far, strong):
    """Bright where an edge sticks out, 1 at the sharpest."""
    e = g(height, near) - g(height, far)
    return np.clip(e / (np.percentile(e, 97.5) + 1e-9), 0, 1) ** strong

def flow(height, size):
    """The way a brush goes: along the ledges."""
    h = g(height, size); dy, dx = np.gradient(h); a = np.arctan2(dy, dx) + np.pi / 2
    return np.where(np.hypot(dx, dy) > np.percentile(np.hypot(dx, dy), 35), a, 0.0)

def over(out, mask, color): return out * (1 - mask[..., None]) + np.array(color) * mask[..., None]

def over_field(out, mask, other): return out * (1 - mask[..., None]) + other * mask[..., None]

def cliff_b():
    light, height, _ = P.cliff(); light, height = small(light), small(height)
    v = g(light, 1.6); lo, hi = np.percentile(v, [2, 98]); v = np.clip((v - lo) / (hi - lo), 0, 1) ** 0.9
    v = 0.86 * v + 0.05
    way = flow(height, 5)
    out = dabs(v, ROCK, 5200, 34, 13, way, 0.25, 1, 0.07)
    out = dabs(v, ROCK, 15000, 15, 5, way, 0.3, 2, 0.05, out)
    out = dabs(v, ROCK, 26000, 7, 2.6, way, 0.35, 3, 0.03, out)
    up = np.roll(height, 3, 0) - height  # what faces up catches the light
    top = edges(height, 1.0, 7, 1.4) * np.clip(0.35 + (np.gradient(g(height, 1.5), axis=0) > 0) * 0.9, 0, 1)
    out = over(out, 0.75 * g(top, 0.6), (0.98, 0.94, 0.84))
    dark = edges(-height, 1.0, 6, 1.6)
    out = over(out, 0.6 * g(dark, 0.7), (0.17, 0.15, 0.27))
    return out, height

def planes(seed=11):
    """Few, large broken faces: what a painter would keep of the rock."""
    h = P.soft(0.2, 30, (1, 0.6)) * 0.020 + P.soft(0.09, 31, (1, 0.5)) * 0.008
    h = np.maximum(h, np.percentile(h, 30))
    h = P.chisel(h, 46, 0.26, 0.14, 41, 0.02, 0.16, 1.7)
    h = P.chisel(h, 16, 0.20, 0.12, 45, 0.03, 0.10, 4.0, tall=0)
    h = P.chisel(h, 12, 0.18, 0.10, 46, 0.03, 0.12, 0.25, tall=0)
    return P.chisel(h, 150, 0.13, 0.05, 42, 0.022, 0.18, 1.8)

def cliff_c():
    height = planes(); light, _ = P.sky_light(height); light, height = small(light), small(height)
    # each face is one tone, lighter toward its upper edge
    v = g(light, 2.5); lo, hi = np.percentile(v, [2, 98]); v = np.clip((v - lo) / (hi - lo), 0, 1)
    v = 0.80 * v + 0.10
    way = flow(height, 7)
    out = dabs(v, ROCK, 4200, 46, 17, way, 0.35, 21, 0.10)
    out = dabs(v, ROCK, 9000, 24, 8, way, 0.4, 22, 0.08, out)
    out = dabs(v, ROCK, 7000, 12, 4, way, 0.45, 23, 0.06, out)
    dark = edges(-height, 1.6, 10, 1.3); out = over(out, 0.85 * g(dark, 1.0), (0.18, 0.15, 0.30))
    top = edges(height, 1.4, 9, 1.2) * np.clip(0.3 + (np.gradient(g(height, 2), axis=0) > 0) * 0.9, 0, 1)
    out = over(out, np.clip(0.95 * g(top, 0.8), 0, 1), (0.99, 0.94, 0.82))
    return out, height

def earth_b():
    light, height, warm = P.earth(); light, height = small(light), small(height)
    v = g(light, 1.3); lo, hi = np.percentile(v, [2, 98]); v = np.clip((v - lo) / (hi - lo), 0, 1) * 0.8 + 0.12
    way = small(P.soft(0.2, 77)) * 1.2
    out = dabs(v, EARTH, 5200, 30, 11, way, 0.4, 31, 0.08)
    out = dabs(v, EARTH, 16000, 12, 4.5, way, 0.5, 32, 0.05, out)
    out = dabs(v, EARTH, 24000, 6, 2.6, way, 0.6, 33, 0.03, out)
    out = over(out, 0.7 * g(edges(height, 0.8, 5, 1.6), 0.6), (1.0, 0.98, 0.9))
    out = over(out, 0.5 * g(edges(-height, 0.8, 5, 1.6), 0.6), (0.30, 0.25, 0.38))
    return out, height

def earth_c():
    bend = P.bender(1.0, 200)
    swell = small(bend(P.soft(0.11, 203) + 0.5 * P.soft(0.05, 204))); worn = P.smooth(-0.7, 0.9, small(bend(P.soft(0.14, 205))))
    clumps = np.clip(P.smooth(0.4, 1.6, P.soft(0.06, 211)), 0, 1)
    high, bright = P.stones(150, 0.010, 0.034, 218, clumps + 0.04); high, bright = small(high), small(bright)
    v = np.clip(0.52 + 0.12 * swell + 0.22 * (worn - 0.5), 0.05, 0.95)
    way = small(P.soft(0.2, 77)) * 1.2
    out = dabs(v, EARTH, 4200, 44, 16, way, 0.5, 41, 0.12)
    out = dabs(v, EARTH, 9000, 22, 7, way, 0.5, 42, 0.08, out)
    # stones, painted with the same brush: a face, a bright upper edge and a cool shadow below
    on = np.clip(high / np.percentile(high[high > 0], 40), 0, 1)
    bumpy = small(P.soft(0.012, 219)) * 5 + small(P.soft(0.004, 220)) * 2
    y, x = np.mgrid[0:N, 0:N]; on = ndimage.map_coordinates(on, [y + bumpy, x + np.roll(bumpy, 300, 1)], order=1, mode="grid-wrap")
    under = np.clip(np.roll(on, 6, 0) - on, 0, 1); out = over(out, 0.6 * g(under, 2.0), (0.38, 0.33, 0.47))
    tone = np.where(on > 0.3, np.clip(0.45 + (bright - bright.min()) * 0.7 + small(P.soft(0.02, 221)) * 0.12, 0, 1), v)
    stone = dabs(tone, EARTH, 26000, 9, 3.6, way + 0.5, 0.6, 44, 0.07, out)
    out = over_field(out, g((on > 0.35).astype(float), 0.8), stone)
    lit = np.clip(on - np.roll(on, 3, 0), 0, 1); out = over(out, 0.6 * g(lit, 0.9), (0.97, 0.93, 0.84))
    return out, small(bend(P.soft(0.11, 203))) * 0.003 + high * 0.5

if __name__ == "__main__":
    folder, which = sys.argv[1], sys.argv[2]
    t = time.time(); draw = globals()[which]; out, height = draw(); save(folder, which, out, 0.564 if "cliff" in which else 0.6); print(which, round(time.time() - t, 1), "s")
