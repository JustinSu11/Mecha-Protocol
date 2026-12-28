"""Shapes the ground of one arena map: python3 land.py <map> [draft]

A map is a file in specs/ that says where its big shapes, roads and wreck sites are. This file has the tools those files
use, and what every map shares: level ground in front of the 32 openings of the hangar, 32 level places for lifts, rock
between the roads, and cliffs that break into blocks. It grew out of the first arena's arena_land.py.

Writes <map>/ground.npz (h, road, slope, look, sites), pads.npy and lines.npy. Units are studs, the middle is (0, 0),
north is +y. One stud here is 2.5 studs in the game: the arena is 16,000 wide there. So a normal mech is 40 on this grid, the
biggest 132, and a lift place 144.
"""

import importlib, sys, time
import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline, splprep, splev
from scipy.spatial import cKDTree
import folders
import sight as ml
from looks import DRY

R = 3200  # middle to the hangar wall
CELL = 4  # a Roblox terrain cell
N = 2 * R // CELL + 1
axis = np.linspace(-R, R, N, dtype=np.float32)
X, Y = np.meshgrid(axis, axis)
RAD = np.hypot(X, Y)
WIDTH = 150  # `road` in the file is the distance to a road's edge plus this
PAD = 72  # half a lift place: the platform is 360 studs square in the game
COUNT = 32
SITE = 288  # radius of the level place under a wreck
MAIN, SIDE, RAMP = 140, 82, 165  # half widths of roads: main ones are as wide as Robocraft's, 70 cubes


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def noise(size, seed, octaves=1):
    """Smooth random field from about -1 to 1 with bumps about `size` studs wide."""
    out, amp, total = np.zeros((N, N), np.float32), 1.0, 0.0
    for o in range(octaves):
        n = max(4, int(round(2 * R / (size / 2**o))) + 4)
        g = np.random.default_rng(seed * 31 + o).uniform(-1, 1, (n, n))
        c = np.arange(N) * ((n - 4) / (N - 1)) + 1.5
        t = np.arange(n)
        out += amp * CubicSpline(t, CubicSpline(t, g, axis=0)(c), axis=1)(c).astype(np.float32)
        total += amp
        amp *= 0.5
    return out / total * 1.6


class Land:
    """The ground while it is being shaped. `sd` is studs from the edge of a shape, below zero inside it."""

    def __init__(s, seed, warp=85, wild=520, flute=20, roll=16):
        s.seed = seed
        q = seed * 100
        s.warp1, s.warp2 = noise(wild, q + 1, 2) * warp, noise(wild, q + 2, 2) * warp
        s.flute = noise(95, q + 3, 2) * flute + noise(34, q + 4, 2) * flute * 0.35
        s.x, s.y = X + s.warp1, Y + s.warp2
        s.roll = noise(620, q + 5, 2) * roll + noise(210, q + 6, 2) * roll * 0.3
        s.fine = noise(48, q + 7, 2) * 1.6
        s.h = np.zeros((N, N), np.float32)
        s.look = np.zeros((N, N), np.uint8)  # look: 0 ground, 1 the map's own second ground (salt, ice, water, lava)
        s.lowland = s.h

    # --- distances
    def box(s, x, y, hw, hd, turn=0, round_=150, straight=False):
        px, py = (X, Y) if straight else (s.x, s.y)
        a = np.radians(turn)
        c, i = np.cos(a), np.sin(a)
        u, v = (px - x) * c + (py - y) * i, -(px - x) * i + (py - y) * c
        qx, qy = np.abs(u) - hw + round_, np.abs(v) - hd + round_
        return (
            np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))
            + np.minimum(np.maximum(qx, qy), 0)
            - round_
            + (0 if straight else s.flute)
        )

    def disc(s, x, y, r, straight=False):
        return np.hypot(X - x, Y - y) - r if straight else np.hypot(s.x - x, s.y - y) - r + s.flute

    def line(s, points, half, straight=False):
        """A band along a line of points. `half` may differ from point to point."""
        px, py = (X, Y) if straight else (s.x, s.y)
        half = np.broadcast_to(half, (len(points),))
        out = np.full((N, N), 9e3, np.float32)
        for (x0, y0), (x1, y1), w0, w1 in zip(points, points[1:], half, half[1:]):
            dx, dy = x1 - x0, y1 - y0
            t = np.clip(((px - x0) * dx + (py - y0) * dy) / max(dx * dx + dy * dy, 1), 0, 1)
            out = np.minimum(out, np.hypot(px - x0 - t * dx, py - y0 - t * dy) - (w0 + (w1 - w0) * t))
        return out if straight else out + s.flute

    def curve(s, points, half, closed=False, straight=False):
        """The same along a smooth curve."""
        p = np.array(points, float)
        tck, _ = splprep((np.r_[p, p[:1]] if closed else p).T, s=0, k=min(3, len(p) - (0 if closed else 1)), per=closed)
        t = np.linspace(0, 1, 60)
        q = np.array(splev(t, tck)).T
        return s.line(
            [tuple(a) for a in q],
            np.interp(t, np.linspace(0, 1, len(np.atleast_1d(half))), np.atleast_1d(half)),
            straight,
        )

    # --- what to do with them
    def base(s, level=18, edge=2860):
        """Rolling ground that settles to one level before the arena wall."""
        k = smooth((RAD - edge) / 180)
        s.h = ((level + s.roll + s.fine) * (1 - k) + k).astype(np.float32)
        s.lowland = s.h.copy()
        return s

    def up(s, sd, level, steps=None, sway=0.55, only=1):
        """Raises land with a rock side. More steps make ledges."""
        steps = steps or (1 if level < 200 else 2 if level < 400 else 3)
        t = np.clip(-sd / (26 * steps + 14), 0, 1)
        a = sum(smooth((t * steps - i) / 0.72) / steps for i in range(steps))
        top = level + s.roll * sway + s.fine
        s.h = np.where(sd < 0, np.maximum(s.h, s.h + (top - s.h) * a * only), s.h)
        return s

    def slope(s, sd, level, wide, sway=0.55):
        """Raises land with a side you can drive up: `wide` studs from its foot to its top."""
        k = smooth(-sd / wide)
        s.h = np.maximum(s.h, s.h + (level + s.roll * sway + s.fine - s.h) * k)
        return s

    def down(s, sd, level, wide=60, sway=0.25, look=None):
        """Lowers land to a level. A `wide` edge can be driven down, a narrow one is a cliff."""
        k = smooth(-sd / wide)
        s.h = s.h * (1 - k) + np.minimum(s.h, level + s.roll * sway + s.fine * 0.6) * k
        if look:
            s.look[sd < -wide * 0.8] = look
        return s

    def paint(s, sd, look=1):
        s.look[sd < 0] = look
        return s


def sample(m, x, y):
    return m[
        np.clip(((np.asarray(y) + R) / CELL + 0.5).astype(int), 0, N - 1),
        np.clip(((np.asarray(x) + R) / CELL + 0.5).astype(int), 0, N - 1),
    ]


def draw_roads(L, roads, sites=()):
    lines = []
    for half, road in roads:
        p = np.array([(q[0], q[1]) for q in road], float)
        closed = np.allclose(p[0], p[-1])
        given_z = [q[2] if len(q) > 2 else None for q in road]
        tck, u = splprep(p.T, s=0, k=min(3, len(p) - 1), per=closed)
        length = np.sum(np.hypot(*np.diff(p, axis=0).T))
        t = np.linspace(0, 1, int(length / 6) + 2)
        x, y = splev(t, tck)
        ground = nd.gaussian_filter1d(
            nd.map_coordinates(L.lowland, [(np.array(y) + R) / CELL, (np.array(x) + R) / CELL], order=1),
            34,
            mode="wrap" if closed else "nearest",
        )
        z = ground.copy()
        given = [(a, b) for a, b in zip(u, given_z) if b is not None]
        if given:
            ui, zi = np.array(given).T
            line = np.interp(t, ui, zi)
            for side, end in ((t < ui[0], ui[0]), (t > ui[-1], ui[-1])):
                k = smooth(np.abs(t - end) * length / 260)
                line = np.where(side, line * (1 - k) + ground * k, line)
            z = nd.gaussian_filter1d(line, 13, mode="nearest")
        # a road is level on a wreck site, and climbs to it evenly from as far away as it needs
        x, y = np.array(x), np.array(y)
        step = length / len(t)
        most = np.tan(np.radians(19)) * step
        for q in sites:
            on = np.hypot(x - q[1], y - q[2]) < SITE + 34
            if not on.any() or np.abs(z[on] - q[3]).min() > 34:
                continue
            z[on] = q[3]
            away = nd.distance_transform_edt(~on) * most
            z = np.clip(z, q[3] - away, q[3] + away)
        lines.append(np.c_[x, y, z])
        steepest = np.degrees(np.arctan(np.abs(np.diff(z)) / np.maximum(np.hypot(np.diff(x), np.diff(y)), 1))).max()
        if steepest > 23:
            i = int(np.argmax(np.abs(np.diff(z))))
            print(f"  steep road: {steepest:.0f} degrees near ({x[i]:.0f}, {y[i]:.0f})")
    return lines


def carve(h, lines, half, seed):
    """Cuts and fills the roads into the ground. Crossings blend, so no ledge where one road ends inside another."""
    allp = np.concatenate([np.c_[l, np.full(len(l), w)] for l, w in zip(lines, half)])
    q = np.c_[X.ravel(), Y.ravel()]
    best = np.full(len(q), 9e3)
    W = np.zeros(len(q))
    Z = np.zeros(len(q))
    for w0 in sorted(set(half)):
        P = allp[allp[:, 3] == w0]
        d, i = cKDTree(P[:, :2]).query(q, k=10, distance_upper_bound=560)
        ok = np.isfinite(d)
        zz = np.append(P[:, 2], 0)[i]
        near = np.maximum(d[:, :1] - w0, 0) + 8
        w = np.where(ok, 1 / (d + 6) ** 4, 0)
        z = (w * zz).sum(1) / np.maximum(w.sum(1), 1e-12)
        k = np.where(ok[:, 0], np.clip(1 - d[:, 0] / (w0 + 40), 0, 1) ** 2 + 0.05 / near[:, 0] ** 2, 0)
        W += k
        Z += k * z
        best = np.minimum(best, np.where(ok[:, 0], d[:, 0] - w0, 9e3))
    z = (Z / np.maximum(W, 1e-15)).reshape(N, N)
    edge0 = best.reshape(N, N)
    edge = edge0 + noise(120, seed * 100 + 11, 2) * 8
    diff = h - z
    span = np.where(diff > 0, 24 + diff * 0.30, 40 + np.abs(diff) * 0.62)
    k = np.where(edge0 < 8e3, 1 - smooth(edge / span), 0)
    return (h * (1 - k) + z * k).astype(np.float32), (edge0 + WIDTH).astype(np.float32)


def front():
    """How far each spot is from the level strip that the arena wall stands on."""
    return 3060 - RAD


def buttes(h, road, L, spots, clear):
    for x, y, r, z in spots:
        d = np.hypot(X + L.warp1 * 0.35 - x, Y + L.warp2 * 0.35 - y) + L.flute * 1.1
        t = np.clip((r - d) / (r * 0.55), 0, 1)
        h = np.maximum(
            h, h + z * (0.62 * smooth(t / 0.45) + 0.38 * smooth((t - 0.5) / 0.4)) * smooth((road - WIDTH - 45) / 60)
        )
    return h


WALL = 3104  # where the arena wall's inner foot stands
BIG = 66  # half the biggest mech, 33 cubes wide


def standing(h, margin=10):
    """Where the biggest mech can stand and drive to, on a grid of 16 studs: room on all sides, and joined up with the rest."""
    s = nd.gaussian_filter(h, 3)[::2, ::2]
    gy, gx = np.gradient(s, 2 * CELL)
    bad = (np.degrees(np.arctan(np.hypot(gx, gy))) > 30) | (RAD[::2, ::2] > WALL)
    room = nd.distance_transform_edt(~bad) * 2 * CELL
    lab, _ = nd.label(room > BIG + margin)
    n = np.bincount(lab.ravel())
    n[0] = 0
    return (lab == n.argmax())[::2, ::2]


def around_wrecks(h, spec):
    """Like standing(), when a wreck fills every site: what the biggest mech reaches in any match."""
    ok = standing(h, 4)
    for s in spec.SITES:
        ok &= np.hypot(X - s[1], Y - s[2])[::4, ::4] > SITE + BIG
    lab, _ = nd.label(ok, np.ones((3, 3)))
    n = np.bincount(lab.ravel())
    n[0] = 0
    return lab == n.argmax()


def beside(ok, places):
    """Which places have ground of `ok` on the lift itself."""
    far = nd.distance_transform_edt(~ok) * 4 * CELL
    return np.array([far[int(round((y + R) / 16)), int(round((x + R) / 16))] <= 48 for x, y in places])


def ways(h, road, places, ok=None):
    """The shortest way for the biggest mech from each place to a road, so that no rock is put on it."""
    from skimage.graph import MCP_Geometric

    ok = standing(h, 4) if ok is None else ok
    step = 4 * CELL
    cost = np.where(ok, 1.0, -1)
    start = np.argwhere(ok & (road[::4, ::4] < WIDTH - 60))
    if not len(start):
        return np.full((N, N), 9e3, np.float32)
    m = MCP_Geometric(cost)
    m.find_costs([tuple(a) for a in start])
    mark = np.ones(ok.shape, bool)
    lost = []
    for x, y in places:
        i, j = int(round((y + R) / step)), int(round((x + R) / step))
        w = [
            (a, b)
            for a in range(i - 7, i + 8)
            for b in range(j - 7, j + 8)
            if 0 <= a < ok.shape[0] and 0 <= b < ok.shape[1] and ok[a, b]
        ]
        if not w:
            lost.append((round(float(x)), round(float(y))))
            continue
        for a, b in m.traceback(min(w, key=lambda q: (q[0] - i) ** 2 + (q[1] - j) ** 2)):
            mark[a, b] = False
    if lost:
        print("  no way for the biggest mech to", lost)
    d = nd.distance_transform_edt(mark).astype(np.float32) * step
    return nd.zoom(d, N / d.shape[0], order=1)[:N, :N]


def lift_pads(h, lines, spec, shut):
    """Level places for lifts, as far apart as the map allows, on ground that is nearly level already."""
    S = np.array([(s[1], s[2]) for s in spec.SITES])
    a = np.arange(-2600, 2601, 40.0)
    relief = nd.maximum_filter(h, 2 * (PAD + 5) // CELL) - nd.minimum_filter(h, 2 * (PAD + 5) // CELL)
    ramp = [np.array([[9e4, 9e4, 0]])]
    for l, (w, _) in zip(lines, spec.ROADS):
        q = l[np.abs(np.gradient(l[:, 2])) / 6 > 0.15]
        ramp.append(np.c_[q[:, :2], np.full(len(q), PAD + w * 0.6)])
    ramp = np.concatenate(ramp)
    off = lambda x, y: (np.maximum(np.abs(ramp[:, 0] - x), np.abs(ramp[:, 1] - y)) > ramp[:, 2]).all()
    can = nd.binary_dilation(standing(h), iterations=2)
    most = getattr(spec, "LIFT_RELIEF", 46)
    keep_off = getattr(spec, "KEEP_LIFTS_OFF", lambda x, y, z: False)
    C = np.array(
        [
            (x, y)
            for x in a
            for y in a
            if np.hypot(abs(x) + PAD, abs(y) + PAD) <= 2900
            and (np.hypot(S[:, 0] - x, S[:, 1] - y) > SITE + PAD * 1.42 + 8).all()
            and sample(relief, x, y) < most
            and can[int(round((y + R) / 16)), int(round((x + R) / 16))]
            and not keep_off(x, y, float(sample(h, x, y)))
            and off(x, y)
        ]
    )
    g, best, keep = np.random.default_rng(1), 0, None
    for _ in range(900):
        p = [g.integers(len(C))]
        far = lambda i: np.maximum(np.abs(C - C[i]).max(1), 0.9 * np.hypot(*(C - C[i]).T))
        d = far(p[0])
        while len(p) < COUNT:
            i = int(np.argmax(d + g.uniform(0, 30, len(d))))
            p.append(i)
            d = np.minimum(d, far(i))
        P = C[p]
        D = np.abs(P[:, None] - P[None]).max(2) + np.eye(COUNT) * 1e9
        if D.min() > best:
            best, keep = D.min(), P
    print("lift places to choose from", len(C), "least gap between two platforms", round(best) - 2 * PAD)
    if shut:
        C = C[beside(around_wrecks(h, spec), C)]
    for i in shut:  # to the emptiest other place that no wreck can close
        others = np.delete(keep, i, 0)
        to = C[np.argmax(np.abs(C[:, None] - others[None]).max(2).min(1))]
        print("  lift", keep[i], "goes to", to)
        keep[i] = to
    return keep


def ridge(h, x, y, turn, long, high, wide, L, room):
    i, j = int((y + R) / CELL), int((x + R) / CELL)
    c, s_ = np.cos(turn), np.sin(turn)
    reach = int((long + wide + 160) / CELL)
    w = np.s_[max(i - reach, 0) : i + reach, max(j - reach, 0) : j + reach]
    w1, w2 = L.warp1[w] * 0.25 - L.warp1[i, j] * 0.25, L.warp2[w] * 0.25 - L.warp2[i, j] * 0.25
    u = (X[w] + w1 - x) * c + (Y[w] + w2 - y) * s_
    v = -(X[w] + w1 - x) * s_ + (Y[w] + w2 - y) * c
    d = np.hypot(np.maximum(np.abs(u) - long, 0), v) + L.flute[w] * 0.9
    t = np.clip((wide * (1 - 0.35 * np.clip(u / long, -1, 1)) + 14 - d) / wide, 0, 1)
    h[w] = np.maximum(
        h[w],
        h[w]
        + high
        * (0.62 * smooth(t / 0.26) + 0.38 * smooth((t - 0.30) / 0.26))
        * (0.78 + 0.22 * np.cos(u / long * 2.2))
        * smooth(room[w] / 40),
    )
    return h


def fill(h, road, L, pads, shut, spec, clear):
    """Rock in the room between roads, lifts and sites: banks, then ridges between lifts that see each other, then across the longest views."""
    f = dict(bank=92, patch=0.75, ridges=12, high=(90, 190), tall=280, gap=300, mounds=60)
    f.update(getattr(spec, "FILL", {}))
    g = np.random.default_rng(L.seed + 3)
    placed = []
    taken = (road < WIDTH + 18) | (RAD > 3000) | (clear < 8)
    for i, s in enumerate(spec.SITES):
        taken |= np.hypot(X - s[1], Y - s[2]) < SITE + 12 + ROOMY.get(spec.__name__.split(".")[-1], {}).get(i, 0)
    for x, y in pads:
        taken |= np.maximum(np.abs(X - x), np.abs(Y - y)) < PAD + 14
    taken |= ways(h, road, [*pads, *[s[1:3] for s in spec.SITES]]) < BIG + 22
    if shut:
        taken |= ways(h, road, pads[shut], around_wrecks(h, spec)) < BIG + 22
    if hasattr(spec, "KEEP_CLEAR"):
        taken |= spec.KEEP_CLEAR(X, Y)
    free = nd.distance_transform_edt(~taken).astype(np.float32) * CELL
    room0 = free.copy()
    q = L.seed * 100
    if f["bank"]:
        bank = smooth((room0 + L.flute * 0.5 - 14) / 42) * smooth((noise(380, q + 21, 2) + f["patch"]) / 0.22)
        h = h + bank * (f["bank"] + 26 * noise(260, q + 22, 2)) * np.where(h > 130, 0.8, 1)
    # smooth mounds you can drive over: they hide a normal mech without closing the map
    spots, a = [], np.argwhere(room0[::8, ::8] > 60) * 8
    for i, j in a[g.permutation(len(a))]:
        x, y, r = axis[j], axis[i], float(min(room0[i, j] + 70, g.uniform(170, 330)))
        if len(spots) >= f["mounds"]:
            break
        if any(np.hypot(x - p, y - q) < (r + t) * 0.62 for p, q, t in spots):
            continue
        spots.append((x, y, r))
        n = int(r / CELL) + 2
        w = np.s_[max(i - n, 0) : i + n, max(j - n, 0) : j + n]
        d = np.hypot(
            X[w] + L.warp1[w] * 0.4 - L.warp1[i, j] * 0.4 - x, Y[w] + L.warp2[w] * 0.4 - L.warp2[i, j] * 0.4 - y
        )
        h[w] += r * g.uniform(0.17, 0.27) * smooth(1 - d / r) * smooth(room0[w] / 90)
    h = h.astype(np.float64)
    at = lambda m, x, y: float(sample(m, x, y))

    def fit(x, y, turn, wide, most):
        n = 0
        while n < most and all(
            at(free, x + k * (n + 15) * np.cos(turn), y + k * (n + 15) * np.sin(turn)) > wide * 0.8 for k in (-1, 1)
        ):
            n += 15
        return n

    def put(x, y, turn, spread, tall):
        room = at(free, x, y)
        wide = min(room - 6, g.uniform(62, 105))
        if wide < 34:
            return False
        long, t = max((fit(x, y, turn + a, wide, 230), turn + a) for a in np.linspace(-spread, spread, 7))
        if long < 45 and wide < 60:
            return False
        ridge(h, x, y, t, max(long, 30), min(wide * 3.0, tall) * (0.62 if at(h, x, y) > 150 else 1), wide, L, room0)
        taken[np.hypot(X - x, Y - y) < 40] = True
        placed.append((x, y))
        return True

    D = np.hypot(pads[:, None, 0] - pads[None, :, 0], pads[:, None, 1] - pads[None, :, 1])
    for dist, i, j in sorted((D[i, j], i, j) for i in range(len(pads)) for j in range(i) if D[i, j] < 1300):
        p, r = pads[i], pads[j]
        if not ml.sees(h, p[0], p[1], r[0], r[1], 24.0):
            continue
        side = np.array([-(r - p)[1], (r - p)[0]]) / dist
        spots = [p + (r - p) * t + side * o for t in np.linspace(0.25, 0.75, 9) for o in (0, 40, -40, 80, -80)]
        spots = [c for c in spots if all(np.hypot(c[0] - a[0], c[1] - a[1]) > 170 for a in placed)]
        if spots:
            c = max(spots, key=lambda c: min(at(free, *c), 90))
            put(c[0], c[1], np.arctan2(*side[::-1]), 0.5, g.uniform(*f["high"]))
    first = len(placed)
    a = np.arange(-2920, 2921, 80.0)
    P = np.array([(x, y) for x in a for y in a if np.hypot(x, y) < 2920])
    near = cKDTree(P).query_ball_point(P, 260)
    F = sample(free, P[:, 0], P[:, 1])
    dead = np.zeros(len(P), bool)
    for _ in range(f["ridges"]):
        o, far = ml.openness(h, h, P, 20.0, 800.0, 16)
        score = np.array([o[b].mean() for b in near]) + np.minimum(F, 110) / 60
        score[dead | (F < 36)] = -1
        for x, y in placed:
            score[np.hypot(P[:, 0] - x, P[:, 1] - y) < f["gap"]] = -1
        for _ in range(4):
            i = int(np.argmax(score))
            if score[i] < 3.0:
                break
            x, y = P[i]
            look = far[i]
            best = max(range(8), key=lambda k: min(look[k], 1500) + min(look[k + 8], 1500))
            done = put(
                x, y, best * np.pi / 8 + np.pi / 2, 0.9, f["tall"] if len(placed) % 2 == 0 else g.uniform(170, 290)
            )
            if not done:
                dead[i] = True
            score[np.hypot(P[:, 0] - x, P[:, 1] - y) < (560 if done else 60)] = -1
    print("ridges between lifts", first, "and in all", len(placed))
    return h


def broken(h, L, draft):
    """Rock breaks into blocks: on steep ground each cell slides out or in a little."""
    g = np.random.default_rng(L.seed + 12)
    h0 = nd.gaussian_filter(h, 0.7)
    gy, gx = np.gradient(nd.gaussian_filter(h, 3), CELL)
    steep = smooth((np.degrees(np.arctan(np.hypot(gx, gy))) - 33) / 14).astype(np.float32)
    on = steep > 0
    for size, push in ((74, 17), (34, 7)):
        m = int(2 * R / size) + 2
        i, j = np.meshgrid(np.arange(m), np.arange(m))
        c = np.c_[
            (i.ravel() + g.uniform(-0.45, 0.45, m * m)) * size - R,
            (j.ravel() + g.uniform(-0.45, 0.45, m * m)) * size - R,
        ]
        off = g.uniform(-push, push, (m * m, 2)).astype(np.float32)
        ii, jj = np.nonzero(on)
        cell = cKDTree(c).query(np.c_[X[on], Y[on]])[1]
        k = steep[on] / CELL
        out = h0.copy()
        out[on] = nd.map_coordinates(h0, [ii + off[cell, 1] * k, jj + off[cell, 0] * k], order=1, mode="nearest")
        h0 = out
    return nd.gaussian_filter(h0, 0.35)


# Wreck sites in canyons and on plates get this much open ground around the wreck, so the biggest mech passes whichever wreck
# stands there: site number -> studs beyond the site.
ROOMY = dict(
    glacier={0: 160, 1: 160, 2: 160, 3: 160, 4: 160, 5: 160},
    crevasse={i: 210 for i in range(6)} | {6: 160, 7: 160},
    fairground={0: 160, 2: 160, 4: 160, 5: 160},
    watch_hill={7: 160, 8: 160},
    caldera={1: 160, 2: 160, 3: 160, 5: 160, 6: 160, 7: 160},
)


def make(name, draft=False, shut=()):
    """`shut`: numbers of the lifts that the biggest mech couldn't leave in earlier tries, because wrecks close the only way."""
    t0 = time.time()
    spec = importlib.import_module(f"specs.{name}")
    out = folders.run(name)
    say = lambda *a: print(*a, round(time.time() - t0, 1))
    L = spec.shape()
    h = L.h
    for i, extra in ROOMY.get(name, {}).items():
        s = spec.SITES[i]
        k = smooth(1 - (np.hypot(X - s[1], Y - s[2]) + L.flute * 0.3 - SITE - extra) / 60)
        h = h * (1 - k) + (s[3] + L.fine * 0.5) * k
    for s in spec.SITES:  # wreck sites are level
        k = smooth(1 - (np.hypot(X - s[1], Y - s[2]) - SITE - 4) / 80)
        h = h * (1 - k) + (s[3] + L.fine * 0.5) * k
    half = [w for w, _ in spec.ROADS]
    lines = draw_roads(L, spec.ROADS, spec.SITES)
    h, road = carve(h, lines, half, spec.SEED)
    say("shapes and roads")
    clear = front()
    h = buttes(h, road, L, getattr(spec, "BUTTES", []), clear)
    pads = lift_pads(h, lines, spec, shut)
    say("lifts")

    def level(h):
        # the strip under the arena wall is dead level all around
        k = smooth(1 - (clear - 2) / 130)
        h = h * (1 - k) + 1 * k
        core = 1 - smooth(1 - (clear - 2) / 10)
        for x, y in pads:
            i, j = int((y + R) / CELL), int((x + R) / CELL)
            w = np.s_[max(i - 40, 0) : i + 41, max(j - 40, 0) : j + 41]
            d = np.maximum(np.abs(X[w] - x), np.abs(Y[w] - y))
            z = float(np.median(h[w][d < 50]))
            z = 1 + (z - 1) * 0.3 if clear[w][d < PAD + 40].min() < 12 else z
            z = max(z, DRY.get(name, z))
            k = (1 - smooth((d - PAD - 4) / 40)) * core[w]
            h[w] = h[w] * (1 - k) + z * k
        return h

    for x, y in pads:
        d = np.maximum(np.maximum(np.abs(X - x), np.abs(Y - y)), np.hypot(X - x, Y - y) * 0.78)
        z = float(np.median(h[d < 60]))
        k = 1 - smooth((d - PAD - 6) / 60)
        h = h * (1 - k) + z * k
    h = fill(h, road, L, pads, shut, spec, clear)
    say("rock")
    h = broken(h, L, draft)
    say("blocks")
    sites = np.array([s[1:5] for s in spec.SITES], float)
    sites[:, 2] = np.maximum(sites[:, 2], DRY.get(name, -np.inf))
    for x, y, z, _ in sites:
        k = smooth(1 - (np.hypot(X - x, Y - y) - SITE) / 40)
        h = h * (1 - k) + z * k
    if hasattr(spec, "after"):
        h = spec.after(h, road, L)
    h = level(h)
    for _ in range(
        3 if draft else 10
    ):  # low steps where two shapes meet look like cracks: spread them into a slope, and leave the real cliffs alone
        gy, gx = np.gradient(h, CELL)
        rise = nd.maximum_filter(h, 17) - nd.minimum_filter(h, 17)
        k = nd.binary_dilation((np.hypot(gx, gy) > 0.27) & (rise < 38) & (RAD < 3190), iterations=6).astype(np.float32)
        k = nd.gaussian_filter(k, 4)
        h = level(h * (1 - k) + nd.gaussian_filter(h, 9) * k)
    gy, gx = np.gradient(h, CELL)
    slope = np.degrees(np.arctan(np.hypot(gx, gy))).astype(np.float32)
    np.savez(
        f"{out}ground.npz",
        h=h.astype(np.float32),
        road=road,
        slope=slope,
        look=L.look,
        sites=sites,
    )
    np.save(f"{out}pads.npy", pads)
    np.save(f"{out}lines.npy", np.array(lines, dtype=object), allow_pickle=True)
    closed = [int(i) for i in np.nonzero(~beside(around_wrecks(h, spec), pads))[0]]
    if closed and not set(closed) & set(shut):  # a lift that moved can change the ground around another one
        print("  wrecks can shut in the lifts", pads[closed].tolist(), "- once more, with those elsewhere")
        return make(name, draft, [*shut, *closed])
    assert not closed, f"wrecks can shut in the lifts {pads[closed].tolist()}: move them or a site"
    say("saved. Height", round(float(h[RAD < R].min())), "to", round(float(h[RAD < R].max())))


if __name__ == "__main__":
    make(sys.argv[1], "draft" in sys.argv[2:])
