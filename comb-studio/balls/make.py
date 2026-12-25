"""Test pieces for the better shield: meshes and white pictures, read by Studio from its own folder. Nothing gets uploaded.
python3 -I make.py writes files/*.mesh, files/*.png and balls.rbxlx."""
import math, struct, numpy as np, cv2, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "files"); N = 8
def norm(v): return v / np.linalg.norm(v)
G = (1 + 5 ** .5) / 2
V = [norm(np.array(p, float)) for p in [(-1, G, 0), (1, G, 0), (-1, -G, 0), (1, -G, 0), (0, -1, G), (0, 1, G), (0, -1, -G), (0, 1, -G), (G, 0, -1), (G, 0, 1), (-G, 0, -1), (-G, 0, 1)]]
F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
def write(name, pos, nor, uv, col, faces):
    pos = np.asarray(pos, float); lo, hi = pos.min(0), pos.max(0); pos = pos - (lo + hi) / 2
    b = b"version 2.00\n" + struct.pack("<HBBII", 12, 40, 12, len(pos), len(faces))
    for p, n, t, c in zip(pos, nor, uv, col): b += struct.pack("<8f", *p, *n, *t) + struct.pack("<4b", 0, 0, -127, 127) + struct.pack("<4B", *c)
    for f in faces: b += struct.pack("<3I", *f)
    open(f"{OUT}/{name}.mesh", "wb").write(b); print(name, len(pos), "corners", len(faces), "triangles", (hi - lo).round(3)); return hi - lo
def ball(name, m, alpha):
    P, Q, U, C, T = [], [], [], [], []
    for a, b, c in F:
        at = {}
        for i in range(m + 1):
            for j in range(m + 1 - i):
                q = norm(V[a] * (m - i - j) + V[b] * i + V[c] * j); at[i, j] = len(P); P.append(q); Q.append(q); U.append((i / m, j / m)); C.append((255, 255, 255, alpha))
        for i in range(m):
            for j in range(m - i):
                T.append((at[i, j], at[i + 1, j], at[i, j + 1]))
                if i + j < m - 1: T.append((at[i + 1, j], at[i + 1, j + 1], at[i, j + 1]))
    x, y, z = [np.array(P[k]) for k in T[0]]
    if np.cross(y - x, z - x) @ x < 0: T = [(a, c, b) for a, b, c in T]
    return write(name, P, Q, U, C, T)
def cage(name, n, wide):
    """The lines between the tiles as real strips, seen from outside and from inside."""
    sides = {}
    for a, b, c in F:
        q = lambda i, j: norm(V[a] * (n - i - j) + V[b] * i + V[c] * j)
        for i in range(n):
            for j in range(n - i):
                for t in ([(i, j), (i + 1, j), (i, j + 1)],) + (([(i + 1, j), (i + 1, j + 1), (i, j + 1)],) if i + j < n - 1 else ()):
                    k = [q(*p) for p in t]; mid = norm(sum(k))
                    for x in range(3): sides.setdefault(tuple(sorted([tuple(k[x].round(5)), tuple(k[(x + 1) % 3].round(5))])), []).append(mid)
    P, Q, U, C, T = [], [], [], [], []; step = 1.107 / n * wide / 2
    for one, two in sides.values():
        along = norm(two - one); up = norm(one + two); side = norm(np.cross(up, along)) * step; ext = along * step * .58
        for s in (1, -1):
            k = len(P)
            for p, u in ((one - ext - side, (0, 0)), (one - ext + side, (0, 1)), (two + ext + side, (1, 1)), (two + ext - side, (1, 0))): P.append(p); Q.append(up * s); U.append(u); C.append((255,) * 4)
            f = [(k, k + 1, k + 2), (k, k + 2, k + 3)]; g = np.cross(P[k + 1] - P[k], P[k + 2] - P[k]) @ up * s
            T += f if g > 0 else [(a, c, b) for a, b, c in f]
    return write(name, P, Q, U, C, T)
def plate(name, thick=.10, bevel=.10, ring=False):
    """One glass tile with a corner up: flat faces with a slanted edge. `ring` is only its glowing edge."""
    P, Q, U, C, T = [], [], [], [], []; a = np.radians(np.arange(6) * 60 + 90)
    hexa = lambda r, z: [np.array([math.cos(t) * r, math.sin(t) * r, z]) for t in a]
    def quad(p, col=((255,) * 4,) * 4):
        k = len(P); n = norm(np.cross(p[1] - p[0], p[2] - p[0])); mid = sum(p) / len(p)
        if n @ mid < 0 and not ring or ring and n @ (mid - np.array([*(mid[:2] / max(np.linalg.norm(mid[:2]), 1e-6) * .93), 0])) < 0: p, col, n = p[::-1], col[::-1], -n
        for q, c in zip(p, col): P.append(q); Q.append(n); U.append((q[0] / 2 + .5, .5 - q[1] / 2)); C.append(c)
        for i in range(1, len(p) - 1): T.append((k, k + i, k + i + 1))
    W, D = (255,) * 4, (70, 70, 70, 255)
    if ring:
        o, i = hexa(1, 0), None
        for s in (1, -1):
            A, B, C2 = hexa(1, 0), hexa(.95, s * thick / 2 * 1.3), hexa(.86, s * thick / 2 * 1.3)
            E = hexa(.86, 0)
            for x in range(6):
                y = (x + 1) % 6; quad([A[x], A[y], B[y], B[x]]); quad([B[x], B[y], C2[y], C2[x]])
    else:
        for s in (1, -1):
            A, B = hexa(1, 0), hexa(1 - bevel, s * thick / 2); M = np.array([0, 0, s * thick / 2])
            for x in range(6):
                y = (x + 1) % 6; quad([A[x], A[y], B[y], B[x]]); quad([M, B[x], B[y]], (D, W, W))
    return write(name, P, Q, U, C, T)
def lattice(size=1024, n=4, seed=3):
    """How far each spot is from the line between two tiles, and the number of its tile. The picture holds n tiles a side."""
    v, u = np.mgrid[0:size, 0:size].astype(np.float32); i, j = (u + .5) / size * n, (v + .5) / size * n
    x, y = i + j / 2, j * .8660254; best = np.full(x.shape, 9., np.float32); a = np.zeros_like(x); b = np.zeros_like(x)
    fi, fj = np.floor(i), np.floor(j)
    for di in (0, 1):
        for dj in (0, 1):
            ci, cj = fi + di, fj + dj; d = (x - ci - cj / 2) ** 2 + (y - cj * .8660254) ** 2; k = d < best; best[k] = d[k]; a[k] = ci[k]; b[k] = cj[k]
    px, py = x - a - b / 2, y - b * .8660254; far = np.full(x.shape, -9., np.float32)
    for t in np.radians(np.arange(6) * 60): far = np.maximum(far, px * math.cos(t) + py * math.sin(t))
    return .5 - far, a.astype(int), b.astype(int), np.hypot(px, py)
def save(name, rgb, alpha=None):
    q = lambda k: (np.clip(k, 0, 1) * 255 + .5).astype(np.uint8); m = [q(rgb)] * 3 + ([q(alpha)] if alpha is not None else []); cv2.imwrite(f"{OUT}/{name}.png", np.dstack(m))
def pictures():
    e, a, b, r = lattice(); line = np.exp(-(np.clip(e - .012, 0, 9) / .012) ** 2); soft = np.exp(-e / .07); edge = np.exp(-e / .16)
    save("lines", np.clip(line + .35 * soft, 0, 1)); save("linesA", np.ones_like(e), np.clip(line + .35 * soft, 0, 1))
    f, a, b, r = lattice(1024, N); ln = np.exp(-(np.clip(f - .014, 0, 9) / .014) ** 2); rnd = np.random.default_rng(5).uniform(.1, 1, (N + 2, N + 2)); rnd[0], rnd[:, 0] = .5, .5
    k = rnd[a, b]; k = np.where((a == 0) | (b == 0) | (a + b >= N), .5, k); g = np.exp(-f / .16); save("cells", np.clip(ln * .8 + k * (.25 + .5 * g), 0, 1), np.clip(ln + .25 + .35 * g, 0, 1))
    s = 256; y, x = np.mgrid[0:s, 0:s].astype(np.float32); x, y = (x + .5) / s * 2 - 1, (y + .5) / s * 2 - 1
    d = np.max([x * math.cos(t) + y * math.sin(t) for t in np.radians(np.arange(6) * 60)], 0) / .866; gl = np.clip(np.exp((d - 1) / .06) + .45 * np.exp((d - 1) / .3) + .08, 0, 1); save("tile", gl); save("tileA", np.ones_like(gl), gl)
if __name__ == "__main__":
    size = dict(ball=ball("ball", 16, 255), ballZero=ball("ballZero", 16, 0), cage=cage("cage", N, .10), plate=plate("plate"), ring=plate("ring", ring=True)); pictures()
    import json; json.dump({k: list(map(float, v)) for k, v in size.items()}, open(f"{OUT}/../sizes.json", "w"))
