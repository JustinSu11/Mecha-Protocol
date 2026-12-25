import numpy as np, numba as nb


@nb.njit(cache=True)
def height(H, x, y):
    j = (x + 3200) / 4
    i = (y + 3200) / 4
    j0 = int(j)
    i0 = int(i)
    if i0 < 0 or j0 < 0 or i0 >= H.shape[0] - 1 or j0 >= H.shape[1] - 1:
        return -1e9
    return H[int(i + 0.5), int(j + 0.5)]


@nb.njit(parallel=True, cache=True)
def openness(H, T, P, eye, far, dirs):
    out = np.zeros(len(P), np.int64)
    reach = np.zeros((len(P), dirs))
    for p in nb.prange(len(P)):
        x, y = P[p]
        z = height(H, x, y) + eye
        c = 0
        for k in range(dirs):
            a = 2 * np.pi * k / dirs
            s = 0
            while s < 2400:
                s += 10
                px, py = x + np.cos(a) * s, y + np.sin(a) * s
                if np.hypot(px, py) > 3150 or height(T, px, py) > z:
                    break
            reach[p, k] = s
            c += s >= far
        out[p] = c
    return out, reach


@nb.njit(cache=True)
def sees(H, x0, y0, x1, y1, eye):
    z0 = height(H, x0, y0) + eye
    z1 = height(H, x1, y1) + eye
    n = int(np.hypot(x1 - x0, y1 - y0) / 6) + 1
    for k in range(1, n):
        t = k / n
        if height(H, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) > z0 + (z1 - z0) * t:
            return False
    return True
