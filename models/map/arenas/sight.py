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


@nb.njit(parallel=True, cache=True)
def walls(H, x, y, yaws, back, up, reach):
    """For each way to look, the share of a lift's first view that is a wall nearer to the camera than `reach`: ground that stands
    16 studs of the drawing (40 of the game) or more over the lift, or the stadium. The camera is that of a match's start, `back`
    behind the lift and `up` over its ground, 12 degrees down and 70 degrees high at 16 to 9."""
    floor = height(H, x, y)
    cos, sin = np.cos(np.radians(12)), np.sin(np.radians(12))
    tall = np.tan(np.radians(35))
    out = np.zeros(len(yaws))
    for k in nb.prange(len(yaws)):
        fx, fy = np.cos(yaws[k]), np.sin(yaws[k])
        hit = 0
        for column in range(48):
            a = ((column + 0.5) / 24 - 1) * tall * 16 / 9
            for row in range(27):
                b = (1 - (row + 0.5) / 13.5) * tall
                dx = fx * (cos + b * sin) + fy * a
                dy = fy * (cos + b * sin) - fx * a
                dz = b * cos - sin
                flat = np.hypot(dx, dy)
                s = 4.0
                while s < reach:
                    t = s / flat
                    px, py, pz = x - back * fx + dx * t, y - back * fy + dy * t, floor + up + dz * t
                    if np.hypot(px, py) > 3150:
                        hit += pz < floor + 250
                        break
                    ground = height(H, px, py)
                    if ground > pz:
                        hit += ground > floor + 16
                        break
                    s += 4.0
        out[k] = hit / (48 * 27)
    return out
