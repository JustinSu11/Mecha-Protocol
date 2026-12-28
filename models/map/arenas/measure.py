"""Checks one map: python3 measure.py <map> [solids]. One stud here is 2.5 in the game (see land.py). Slopes, cover, lifts, sites and drive times, as for the first arena."""

import sys, json
import folders
import numpy as np, numba as nb
from scipy import ndimage as nd

R, CELL = 3200, 4
RUN = folders.run(sys.argv[1])
f = np.load(RUN + "ground.npz")
H, road, slope, sites = f["h"], f["road"], f["slope"], f["sites"]
solids = np.load(RUN + "solids.npy") if len(sys.argv) > 2 else None  # x, y, radius, top height of props and wrecks
T = H.copy()
N = H.shape[0]
ax = np.linspace(-R, R, N)
X, Y = np.meshgrid(ax, ax)
RAD = np.hypot(X, Y)
if solids is not None:
    for x, y, r, top in solids:
        i0, i1 = int((y - r + R) / CELL), int((y + r + R) / CELL) + 1
        j0, j1 = int((x - r + R) / CELL), int((x + r + R) / CELL) + 1
        i0, j0 = max(i0, 0), max(j0, 0)
        m = np.hypot(X[i0:i1, j0:j1] - x, Y[i0:i1, j0:j1] - y) < r
        T[i0:i1, j0:j1] = np.where(m, np.maximum(T[i0:i1, j0:j1], top), T[i0:i1, j0:j1])


@nb.njit(cache=True)
def height(H, x, y):
    j = (x + 3200) / 4
    i = (y + 3200) / 4
    j0 = int(j)
    i0 = int(i)
    if i0 < 0 or j0 < 0 or i0 >= H.shape[0] - 1 or j0 >= H.shape[1] - 1:
        return -1e9
    a = j - j0
    b = i - i0
    return (H[i0, j0] * (1 - a) + H[i0, j0 + 1] * a) * (1 - b) + (H[i0 + 1, j0] * (1 - a) + H[i0 + 1, j0 + 1] * a) * b


@nb.njit(cache=True)
def clear(T, x0, y0, z0, x1, y1, z1):
    d = np.hypot(x1 - x0, y1 - y0)
    n = int(d / 6) + 1
    for k in range(1, n):
        t = k / n
        if height(T, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) > z0 + (z1 - z0) * t:
            return False
    return True


@nb.njit(parallel=True, cache=True)
def openness(H, T, P, eye, far, dirs):
    out = np.zeros(len(P), np.int64)
    for p in nb.prange(len(P)):
        x, y = P[p]
        z = height(H, x, y) + eye
        c = 0
        for k in range(dirs):
            a = 2 * np.pi * k / dirs
            ok = True
            for s in range(1, int(far / 6)):
                px, py = x + np.cos(a) * s * 6, y + np.sin(a) * s * 6
                if np.hypot(px, py) > 3150 or height(T, px, py) > z:
                    ok = False
                    break
            c += ok
        out[p] = c
    return out


@nb.njit(parallel=True, cache=True)
def seen(H, T, A, B, eye):
    """Share of pairs that see each other, cockpit to cockpit."""
    out = np.zeros((len(A), len(B)), nb.boolean)
    for i in nb.prange(len(A)):
        for j in range(len(B)):
            out[i, j] = clear(
                T,
                A[i, 0],
                A[i, 1],
                height(H, A[i, 0], A[i, 1]) + eye,
                B[j, 0],
                B[j, 1],
                height(H, B[j, 0], B[j, 1]) + eye,
            )
    return out


res = {}
wide = nd.gaussian_filter(H, 3)
gy, gx = np.gradient(wide, CELL)
wslope = np.degrees(np.arctan(np.hypot(gx, gy)))  # slope a 100-stud mech feels
inside = RAD < 3000
drive = (wslope < 30) & inside
lab, n = nd.label(drive)
sizes = nd.sum(drive, lab, range(1, n + 1))
big = lab == (1 + int(np.argmax(sizes)))
res["drivable % of arena"] = 100 * drive.sum() / inside.sum()
res["of that, joined up %"] = 100 * big.sum() / drive.sum()
res["level ground (<8 deg) %"] = 100 * ((wslope < 8) & inside).sum() / inside.sum()
g = np.arange(-2950, 2951, 100.0)
P = np.array([(x, y) for x in g for y in g if np.hypot(x, y) < 2950])
idx = ((P + R) / CELL).astype(int)
on = big[idx[:, 1], idx[:, 0]]
o = openness(H, T, P, 20.0, 800.0, 16)
res["open share (800+ studs in 8+ of 16 directions), all spots %"] = 100 * (o >= 8).mean()
res["open share, drivable spots %"] = 100 * (o[on] >= 8).mean()
res["wide open (14+ of 16) %"] = 100 * (o >= 14).mean()
blocked = (wslope > 32) | (RAD > 3104)
if solids is not None:
    for x, y, rr, top in solids:
        i0, j0 = max(int((y - rr + R) / CELL), 0), max(int((x - rr + R) / CELL), 0)
        w_ = np.s_[i0 : int((y + rr + R) / CELL) + 2, j0 : int((x + rr + R) / CELL) + 2]
        blocked[w_] |= np.hypot(X[w_] - x, Y[w_] - y) < rr
room = nd.distance_transform_edt(~blocked[::2, ::2]) * CELL * 2
for name, need in (("a typical 100-stud mech", 24), ("the biggest mech, 330 studs", 66)):
    l2, _ = nd.label(room > need)
    sz = np.bincount(l2.ravel())
    sz[0] = 0
    big2 = l2 == sz.argmax()
    pads_ = np.load(RUN + "pads.npy")
    H2, X2, Y2 = H[::2, ::2], X[::2, ::2], Y[::2, ::2]
    lifts_ok = [bool((big2 & (np.maximum(abs(X2 - x), abs(Y2 - y)) < 30)).any()) for x, y in pads_]
    sites_ok = [
        bool((big2 & (np.maximum(abs(X2 - x), abs(Y2 - y)) < 150) & (abs(H2 - z) < 20)).any())
        for x, y, z, *_ in np.c_[sites[:, :2], sites[:, 2]]
    ]
    res[f"ground {name} can stand on %"] = 100 * (big2 & (RAD[::2, ::2] < 3000)).sum() / (RAD[::2, ::2] < 3000).sum()
    res[f"lifts {name} can use, of 32"] = sum(lifts_ok)
    res[f"wreck sites {name} can reach, of 10"] = sum(sites_ok)
    print(name, "misses sites", [q for q in range(10) if not sites_ok[q]])


def hides(size, eye):
    """Share of drivable spots with a place within 400 studs where a mech this tall is out of sight of a rival 700 to 1,500 away."""
    good = tot = 0
    for _ in range(4000):
        p, q = P[on][r.integers(on.sum())], P[on][r.integers(on.sum())]
        d = np.hypot(*(p - q))
        if not 700 < d < 1500:
            continue
        zq = height(H, *q) + eye
        if not clear(T, *q, zq, *p, height(H, *p) + size * 0.5):
            continue
        tot += 1
        good += any(
            not clear(
                T,
                *q,
                zq,
                *(p + d2 * np.array([np.cos(a), np.sin(a)])),
                height(H, *(p + d2 * np.array([np.cos(a), np.sin(a)]))) + size,
            )
            for d2 in (100, 200, 300, 400)
            for a in np.linspace(0, 6.28, 12, endpoint=False)
        )
    return 100 * good / tot


r = np.random.default_rng(0)
Q = P[on]
res["a seen 100-stud mech finds full cover within 400 studs %"] = hides(40, 20)
res["a seen 330-stud mech finds full cover within 400 studs %"] = hides(132, 66)


def pairs(lo, hi, n=20000):
    a, b = Q[r.integers(0, len(Q), n)], Q[r.integers(0, len(Q), n)]
    d = np.hypot(*(a - b).T)
    m = (d > lo) & (d < hi)
    a, b = a[m], b[m]
    s = np.array([clear(T, *p, height(H, *p) + 20, *q, height(H, *q) + 20) for p, q in zip(a, b)])
    return 100 * s.mean()


for lo, hi in ((300, 600), (600, 1200), (1200, 2000), (2000, 3500)):
    res[f"two mechs {lo}-{hi} studs apart see each other %"] = pairs(lo, hi)


# drive to cover: nearest place where a chosen enemy 900 studs away can't see you
def cover_time():
    out = []
    ring = np.array([(np.cos(a), np.sin(a)) for a in np.linspace(0, 2 * np.pi, 12, endpoint=False)])
    for _ in range(1500):
        p = Q[r.integers(len(Q))]
        q = Q[r.integers(len(Q))]
        d = np.hypot(*(p - q))
        if not 400 < d < 1500:
            continue
        zq = height(H, *q) + 20
        if not clear(T, *q, zq, *p, height(H, *p) + 20):
            continue
        for dist in range(40, 1201, 40):
            if any(not clear(T, *q, zq, *(p + v * dist), height(H, *(p + v * dist)) + 20) for v in ring):
                break
        out.append(dist)
    return np.percentile(out, [50, 90]) / 80


c = cover_time()
res["seconds to break line of sight, half of cases"] = c[0]
res["seconds to break line of sight, 9 of 10 cases"] = c[1]
# lifts: level 200-stud squares away from the wall and the module sites
L = np.load(RUN + "pads.npy")
D = np.hypot(L[:, None, 0] - L[None, :, 0], L[:, None, 1] - L[None, :, 1]) + np.eye(len(L)) * 1e9
rough = [np.ptp(H[(np.abs(X - x) < 72) & (np.abs(Y - y) < 72)]) for x, y in L]
res["unevenness of a lift place, worst, studs"] = max(rough)
res["closest two lifts, studs"] = D.min()
Q2 = np.abs(L[:, None] - L[None]).max(2) + np.eye(len(L)) * 1e9
res["least gap between two lift platforms, studs"] = Q2.min() - 144
res["farthest lift from the middle, studs"] = np.hypot(*L.T).max()
worst = 0
for q in range(32):
    a_ = 2 * np.pi * q / 32
    u, v = X * np.cos(a_) + Y * np.sin(a_), -X * np.sin(a_) + Y * np.cos(a_)
    worst = max(worst, np.ptp(H[(u > 3060) & (u < 3195) & (abs(v) < 72)]))
res["unevenness in front of an opening, 360 x 350, worst, studs"] = worst
S = seen(H, T, L, L, 20.0)
near = D.argmin(1)
res["lifts whose nearest rival is in sight at the start %"] = 100 * S[np.arange(len(L)), near].mean()
res["rivals in sight at the start with 32 mechs, average"] = S.sum() / len(L)
# drive times between module sites along drivable ground, 80 studs a second
from skimage.graph import MCP_Geometric

k = 6
cost = np.where(big, 1 + np.clip(wslope - 12, 0, 30) / 25, 60)[::k, ::k]
m = MCP_Geometric(cost, fully_connected=True)
st = [(int((y + R) / CELL / k), int((x + R) / CELL / k)) for x, y, *_ in sites]
tt = np.zeros((len(sites),) * 2)
for i, s0 in enumerate(st):
    cc, _ = MCP_Geometric(cost).find_costs([s0])
    tt[i] = [cc[s] * k * CELL / 80 for s in st]
near3 = np.sort(tt + np.eye(len(sites)) * 1e9, 1)[:, :3]
res["seconds to the nearest other site, min/median/max"] = [
    round(float(v), 1) for v in (near3[:, 0].min(), np.median(near3[:, 0]), near3[:, 0].max())
]
names = [str(i) for i in range(len(sites))]
print({n: round(float(np.median(t)), 1) for n, t in zip(names, tt)})
res["seconds across the whole arena"] = float(tt.max())
for a, b in res.items():
    print(f"{a:62s} {b if isinstance(b, list) else round(float(b), 1)}")
json.dump(
    {a: b if isinstance(b, list) else float(b) for a, b in res.items()}, open(RUN + "measure.json", "w"), indent=1
)
np.save(RUN + "open.npy", np.c_[P, o])
