"""Decides where everything stands on a map: python3 dress.py <map>

Writes <map>/fixed.json (every piece: name, place and turn with z up in design studs, scale, kind), <map>/solids.npy
(circles x, y, radius, top of everything solid, for measure.py) and a top view <map>/top.png. In order: the landmark,
one wreck on each of the 10 sites, wreck walls where the view is longest, boulders at the feet of cliffs, groves of trees.
After every solid piece the biggest mech must still get everywhere (grid of 16 studs).
"""

import json

from PIL import Image, ImageDraw

import footing
import sight as ml
from looks import GROWN
from standing import *

# --- one wreck on each site -----------------------------------------------------------------------------------------
kinds = [k for k in W.MODULES if k not in WITHOUT[NAME]]
kinds = [kinds[i] for i in rnd.permutation(len(kinds))]
made = {}


def module(k):
    if k not in made:
        made[k] = W.MODULES[k]()
    return made[k]


pool = kinds + list(WITHOUT[NAME])
names = [None] * len(sites)
wrecks_at = []
moved, broke = [], []
for k, (x, y, z, turn) in enumerate(sites):
    q0 = int(rnd.integers(4))

    def options(kind, dx=0.0, dy=0.0, quarters=4):
        out = []
        for dq in range(quarters):
            M = place(x + dx, y + dy, ground(x + dx, y + dy), math.radians(turn) + (q0 + dq) * math.pi / 2)
            C = circles_of(module(kind), M)
            on_lift = sum(lift_gap(a, b) < r + 6 for a, b, r, _ in C)
            off = np.hypot(C[:, 0] - x, C[:, 1] - y) > 290
            on_road = int((at(road, C[off, 0], C[off, 1]) < 150).sum())
            out.append((on_lift * 100 + gaps(C) * 30 + on_road, dq, M, C))
        return sorted(out, key=lambda o: o[:2])

    def find():
        # in the middle of the site, or else off it, as little as will do; courtyards closed to the biggest mech are allowed
        for d, angles, few, quarters in ((0, 1, 4, 4), (120, 8, 2, 2), (200, 8, 3, 4), (260, 8, 2, 4)):
            for kind in pool[:few]:
                for a in range(angles):
                    dx, dy = d * math.cos(a * math.pi / 4), d * math.sin(a * math.pi / 4)
                    for o in options(kind, dx, dy, quarters):
                        if o[0] < 100 and check(o[3], pocket=600 if d == 0 else 2500):
                            return kind, o, d
        return None

    got = find()
    if got:
        kind, hit, d = got
        if d:
            moved.append((k, d, round(float(x)), round(float(y))))
    else:

        def harm(o):
            r, b, l, n = reach(raster(o[3], Now.grid))
            return (int((Now.lifts_ok & ~l).sum()), int(((n > NEAR) & (n > Now.near + 1)).sum()), o[0])

        kind, hit = min(((q, o) for q in pool[:4] for o in options(q)), key=lambda p: harm(p[1]))
        print("  WRECK BREAKS A RULE at site", k, kind, harm(hit))
        broke.append(k)
        add(hit[3])
    pool.remove(kind)
    _, _, M, C = hit
    keep(C)
    hard.append(C)
    names[k] = kind
    wrecks_at.append(C)
    fixed.append(entry(kind, M, "wreck"))
print(f"wrecks: lifts {Now.lifts_ok.sum()}, sites {(Now.near <= NEAR).sum()}  {time.time() - T0:.0f}s")

# --- wreck walls where the view is longest --------------------------------------------------------------------------
T = H.astype(np.float64).copy()
H64 = T.copy()


def stamp(C):
    for x, y, r, top in C:
        i0, i1 = max(int((y - r + R) / 4), 0), int((y + r + R) / 4) + 2
        j0, j1 = max(int((x - r + R) / 4), 0), int((x + r + R) / 4) + 2
        s = T[i0:i1, j0:j1]
        m = (X[i0:i1, j0:j1] - x) ** 2 + (Y[i0:i1, j0:j1] - y) ** 2 < r * r
        s[m] = np.maximum(s[m], top)


for C, _, _ in items:
    stamp(C)
WALLS = dict(
    plate_wall=(86, 14), giant_hand=(46, 38), scrap_heap=(84, 32), giant_leg=(120, 40)
)  # half length, half width
wall_made = {k: getattr(W, k)() for k in WALLS}
# The biggest mech, 132 studs wide, always gets around a wreck: no wall or boulder comes closer to the middle of a site than this.
BESIDE = 285 + 132 + 24
WANT_WALLS = 26
g0 = np.arange(-2880, 2881, 45.0)
P = np.array([(x, y) for y in g0 for x in g0])
side = len(g0)
inside = np.hypot(P[:, 0], P[:, 1]) < 2860
ok0 = (
    inside
    & (at(road, P[:, 0], P[:, 1]) > 175)
    & (at(steep, P[:, 0], P[:, 1]) < 20)
    & (np.array([lift_gap(*p) for p in P]) > 90)
    & (np.array([site_far(*p) for p in P]) > BESIDE)
)
if not DRY:
    ok0 &= at(look, P[:, 0], P[:, 1]) == 0
roadside = np.clip(1 - (at(road, P[:, 0], P[:, 1]) - 260) / 250, 0, 1)
# inside the ring road (the strip behind it is out of the fight), and only on ground a big mech drives by
drive_far = nd.distance_transform_edt(~Now.big) * G


def to_drive(x, y):
    return drive_far[
        np.clip(((np.asarray(y) + R) / G).astype(int), 0, M_ - 1),
        np.clip(((np.asarray(x) + R) / G).astype(int), 0, M_ - 1),
    ]


outer = ok0 & (np.hypot(P[:, 0], P[:, 1]) < 2900) & (to_drive(P[:, 0], P[:, 1]) <= 100)
ok0 = outer & (np.hypot(P[:, 0], P[:, 1]) < 2520)
walls, dead = [], np.zeros(len(P), bool)
from collections import Counter

why = Counter()


def try_wall(kind, x, y, t):
    hl, hw = WALLS[kind]
    c, s = math.cos(t), math.sin(t)
    u, v = np.meshgrid(np.linspace(-hl, hl, int(hl / 8) + 2), np.linspace(-hw, hw, int(hw / 8) + 2))
    px, py = x + u * c - v * s, y + u * s + v * c
    g = at(H, px, py)
    if at(road, px, py).min() < 156 or at(steep, px, py).max() > 20 or np.ptp(g) > 46 or np.hypot(px, py).max() > 2960:
        why["ground"] += 1
        return False
    if min(lift_gap(a, b) for a, b in zip(px.ravel(), py.ravel())) < 60:
        why["lift"] += 1
        return False
    if min(np.hypot(sites[:, 0] - a, sites[:, 1] - b).min() for a, b in zip(px.ravel(), py.ravel())) < BESIDE:
        why["site"] += 1
        return False
    if not DRY and at(look, px, py).max():
        return False
    # The landmark and the town at its foot stay in full view.
    if TOWN.query(np.c_[px.ravel(), py.ravel()])[0].min() < 90:
        why["town"] += 1
        return False
    hx, hy = HERO[NAME][:2]
    along = np.clip(((px - hx) * (lx - hx) + (py - hy) * (ly - hy)) / ((lx - hx) ** 2 + (ly - hy) ** 2), 0, 1)
    if np.hypot(px - hx - along * (lx - hx), py - hy - along * (ly - hy)).min() < 130 * along[0, 0] + 20:
        why["view"] += 1
        return False
    M = footing.steadier(kind, place(x, y, float(g.min()) - 2, t), H)
    if footing.drop(kind, M, H) > footing.HIGHEST:
        why["foot"] += 1
        return False
    C = circles_of(wall_made[kind], M)
    if not clear_of(C):
        why["near"] += 1
        return False
    if gaps(C):
        why["gap"] += 1
        return False
    if not check(C):
        why["way"] += 1
        return False
    keep(C)
    hard.append(C)
    stamp(C)
    fixed.append(entry(kind, M, "wall"))
    walls.append((x, y))
    return True


order = ["giant_leg", "scrap_heap", "giant_hand", "plate_wall"]
used = Counter()
# a second round, closer together and turned any way, on maps with little open ground
for apart, enough in ((340, WANT_WALLS), (250, 20), (200, 16), (330, 14)):
    if apart == 330:
        ok0 = outer  # a map with too little open ground inside the ring also gets walls behind it
    tries = 0
    dead[:] = False
    for a, b in walls:
        dead |= np.hypot(P[:, 0] - a, P[:, 1] - b) < apart
    while len(walls) < enough and tries < 450:
        if tries == 0 or len(walls) % 3 == 0:
            o, far = ml.openness(H64, T, P, 50.0, 800.0, 16)
            sc = nd.uniform_filter(o.reshape(side, side).astype(float), 5).ravel() + 1.2 * roadside + far.mean(1) / 600
        s = np.where(ok0 & ~dead, sc, -1e9)
        for a, b in walls:
            s = np.where(np.hypot(P[:, 0] - a, P[:, 1] - b) < apart, -1e9, s)
        i = int(np.argmax(s))
        if s[i] < -1e8:
            break
        tries += 1
        k = max(range(8), key=lambda k: min(far[i][k], 1600) + min(far[i][k + 8], 1600))
        t = k * math.pi / 8 + math.pi / 2 + rnd.uniform(-0.2, 0.2)
        done = False
        before = why["way"]
        moves = [(0, 0, 0), (0, 0, 0.5), (0, 0, -0.5), (60, 30, 0), (-60, -30, 0), (30, -60, 0), (-30, 60, 0)]
        if apart < 380:
            moves += [
                (0, 0, 1.57),
                (0, 0, 1.0),
                (0, 0, -1.0),
                (100, 0, 1.57),
                (-100, 0, 1.57),
                (0, 100, 0),
                (0, -100, 0),
            ]
        # The kind that stands on the map the fewest times goes first, and none more than eight times. Hands fit nearly anywhere.
        for kind in sorted((n for n in order if used[n] < 8), key=lambda n: used[n]):
            for dx, dy, dt in moves:
                if why["way"] - before >= 3:
                    break
                if try_wall(kind, P[i, 0] + dx, P[i, 1] + dy, t + dt):
                    done = True
                    used[kind] += 1
                    break
            if done:
                break
        if not done:
            dead |= np.hypot(P[:, 0] - P[i, 0], P[:, 1] - P[i, 1]) < 90
        else:
            dead[i] = True
print(f"walls: {len(walls)} {dict(used)} {dict(why)} of {int(ok0.sum())} spots  {time.time() - T0:.0f}s")

# --- boulders at the feet of cliffs ---------------------------------------------------------------------------------
smooth_h = nd.gaussian_filter(H.astype(float), 8)
uy, ux = np.gradient(smooth_h, 4)
rise = nd.maximum_filter(H, 41) - H  # how far the rock goes up within 80 studs
foot = (cliff_far > 4) & (cliff_far < 40) & (rise > 45) & (steep < 28) & (road > 195) & (RAD < 2990)
if not DRY:
    foot &= look == 0
cand = np.argwhere(foot[::3, ::3]) * 3
cand = cand[to_drive(AX[cand[:, 1]], AX[cand[:, 0]]) <= 130]  # along the canyons people see, not up on the mesas


def unit(x, y):
    g = np.array([at(ux, x, y), at(uy, x, y)])
    n = np.linalg.norm(g)
    return g / n if n > 1e-3 else np.array([1.0, 0])


def rock_ok(x, y, r):
    a = np.linspace(0, 6.28, 12, endpoint=False)
    return (
        np.hypot(x, y) + r < 3055
        and lift_gap(x, y) > r + 60
        and TOWN.query((x, y))[0] > r + 14
        and site_far(x, y) > BESIDE + r
        and at(road, x, y) - 150 > r + 14
        and at(road, x + r * np.cos(a), y + r * np.sin(a)).min() > 158
        and (DRY or not at(look, x, y))
    )


def rock(x, y, r):
    """A boulder of radius r: its entry and circle."""
    a = np.linspace(0, 6.28, 8, endpoint=False)
    z0 = ground(x, y)
    low = float(at(H, x + r * 0.6 * np.cos(a), y + r * 0.6 * np.sin(a)).min())
    tall = rnd.uniform(0.7, 1.0)
    z = min(z0 + r * 0.25, max(low, z0 - r * 0.5) + r * tall * 0.6)
    M = place(x, y, z, rnd.uniform(0, 6.28)) @ Matrix.Rotation(float(rnd.uniform(-0.35, 0.35)), 4, "X")
    return entry(
        f"Boulder{rnd.integers(1, 7)}", M, "boulder", (r / 45, r / 45 * rnd.uniform(0.75, 0.95), r / 45 * tall)
    ), (x, y, r * 0.85, z + r * tall)


def over_edge(E, r):
    """Whether a boulder reaches out over an edge, with air under a fifth of it."""
    x, y, z = E["at"][:3]
    a, b = np.mgrid[-0.8:0.81:0.2, -0.8:0.81:0.2].reshape(2, -1) * r
    inside = np.hypot(a, b) < 0.8 * r
    return np.mean(z - 45 * E["scale"][2] * 0.9 - at(H, x + a[inside], y + b[inside]) > 3) > 0.2


WANT_GROUPS = 40
groups = []
for i, j in cand[rnd.permutation(len(cand))]:
    if len(groups) >= WANT_GROUPS:
        break
    x, y = AX[j], AX[i]
    if any((x - a) ** 2 + (y - b) ** 2 < 300**2 for a, b in groups):
        continue
    big_r = float(rnd.uniform(27, 58))
    up = unit(x, y)
    # push it into the cliff until its far side is in the rock
    for _ in range(12):
        if at(cliff_far, x, y) <= big_r * 0.6:
            break
        x, y = x + up[0] * 6, y + up[1] * 6
    while big_r > 25 and not rock_ok(x, y, big_r):
        big_r -= 6
    if not rock_ok(x, y, big_r):
        continue
    E, c = rock(x, y, big_r)
    C = np.array([c])
    if over_edge(E, big_r) or not clear_of(C) or gaps(C) or not check(C):
        continue
    mine = [(E, c)]
    along = np.array([-up[1], up[0]])
    want = int(rnd.integers(2, 6))
    for q in range(40):
        if len(mine) > want:
            break
        r = float(rnd.uniform(11, max(16, big_r * 0.6)))
        host = mine[int(rnd.integers(len(mine)))][1]
        v = along * rnd.choice((-1, 1)) + rnd.normal(0, 0.45, 2)
        v /= np.linalg.norm(v)
        px, py = np.array(host[:2]) + v * (host[2] + r * rnd.uniform(0.5, 1.1))
        u = unit(px, py)
        for _ in range(10):
            if at(cliff_far, px, py) <= r + 14:
                break
            px, py = px + u[0] * 5, py + u[1] * 5
        if (
            not rock_ok(px, py, r)
            or at(cliff_far, px, py) < r * 0.15
            or any(math.hypot(px - m[1][0], py - m[1][1]) < 0.65 * (r + m[1][2]) for m in mine)
        ):
            continue
        E2, c2 = rock(px, py, r)
        if over_edge(E2, r) or not clear_of(np.array([c2])):
            continue
        if r >= 16:
            C2 = np.array([c2])
            if not clear_of(C2) or gaps(C2) or not check(C2):
                continue
        elif r >= 13 and shuts_in(np.array([c2])):
            continue
        mine.append((E2, c2))
    if len(mine) < 3:
        pass
    solid = np.array([c for _, c in mine if c[2] >= 13])
    keep(solid)
    fixed += [E for E, _ in mine]
    groups.append((x, y))
print(f"boulder groups: {len(groups)}  {time.time() - T0:.0f}s")

solids = np.concatenate([C for C, _, _ in items])
# --- trees ----------------------------------------------------------------------------------------------------------
trees = []
if TREES:
    near_solid = np.zeros((N, N), bool)
    for x, y, r, _ in solids:
        r += 12
        i0, i1 = max(int((y - r + R) / 4), 0), int((y + r + R) / 4) + 2
        j0, j1 = max(int((x - r + R) / 4), 0), int((x + r + R) / 4) + 2
        near_solid[i0:i1, j0:j1] |= (X[i0:i1, j0:j1] - x) ** 2 + (Y[i0:i1, j0:j1] - y) ** 2 < r * r
    second = look == 1
    water_far = nd.distance_transform_edt(~second) * 4 if second.any() else np.full((N, N), 9e3)
    free = (steep < 24) & (road > 176) & (water_far > 14) & (RAD < 3040) & ~near_solid
    for x, y in pads:
        free &= np.maximum(np.abs(X - x), np.abs(Y - y)) > 88
    for x, y, *_ in sites:
        free &= np.hypot(X - x, Y - y) > 300
    if TREES == "crystal":  # never on a ledge or a plate's edge, where a cluster seems to hang in the air
        free &= H - nd.minimum_filter(H, 41) < 20
    free &= np.hypot(X - lx, Y - ly) > (360 if NAME != "slag_works" else 300)
    # the bluffs' feet, the shoulders above them, and the banks of water
    drop = H - nd.minimum_filter(H, 41)
    want_ = 0.12 + 1.0 * ((rise > 40) & (cliff_far < 90)) + 0.9 * ((drop > 40) & (cliff_far < 100))
    if NAME not in ("caldera",):
        want_ = want_ + 1.0 * (water_far < 140)
    if NAME == "caldera":  # only above the lava
        level = np.percentile(H[RAD < 2900], 55)
        want_ = want_ * np.where(H > level, 1.0, 0.04)
    # What grows here says which map this is, so it has to be in the first view: most of it around the lifts, at about their height.
    lift_far, near = cKDTree(pads).query(np.stack([X, Y], -1))
    seen = (lift_far > 130) & (lift_far < 430) & (np.abs(H - at(H, *np.array(pads).T)[near]) < 40)
    want_ = want_ * np.where(seen, 4.0, 0.25) * np.where(RAD < 2900, 1.0, 0.1)
    ij = np.argwhere(free[::4, ::4]) * 4
    p = want_[ij[:, 0], ij[:, 1]]
    p = p / p.sum()
    total = {"burnt": 240, "crusted": 240, "crystal": 300, "coral": 280}.get(TREES) or int(rnd.integers(420, 480))
    loners = total // 12
    top = 1 if TREES in ("snow", "burnt", "crusted") else 2
    bins = {}
    TALL = GROWN.get(TREES, 0.2)

    def clear(x, y, d):
        k = (int(x // 60), int(y // 60))
        return all(
            (x - a) ** 2 + (y - b) ** 2 >= d * d
            for i in (-1, 0, 1)
            for j in (-1, 0, 1)
            for a, b in bins.get((k[0] + i, k[1] + j), ())
        )

    def plant(x, y, scale, index):
        scale *= TALL
        bins.setdefault((int(x // 60), int(y // 60)), []).append((x, y))
        trees.append(
            entry(f"Tree:{TREES}:{index}", place(x, y, ground(x, y) - 2, rnd.uniform(0, 6.28)), "tree", (scale,) * 3)
        )

    centres = []
    tries = 0
    while len(trees) < total - loners and tries < 6000:
        tries += 1
        i, j = ij[rnd.choice(len(ij), p=p)]
        x, y = AX[j], AX[i]
        if any((x - a) ** 2 + (y - b) ** 2 < 150**2 for a, b in centres) and tries < 2500:
            continue
        size = int(min(rnd.integers(6, 15), total - loners - len(trees)))
        main = int(rnd.integers(top + 1))
        grove = [(x, y)]
        for _ in range(size * 14):
            if len(grove) >= size:
                break
            a, b = grove[int(rnd.integers(len(grove)))]
            th = rnd.uniform(0, 6.28)
            d = rnd.uniform(13, 36)
            u, v = a + d * math.cos(th), b + d * math.sin(th)
            if (
                at(free, u, v)
                and clear(u, v, 13)
                and all(math.hypot(u - s, v - t) >= 13 for s, t in grove)
                and rnd.random() < 0.25 + 0.75 * min(1, at(want_, u, v))
            ):
                grove.append((u, v))
        if len(grove) < 5 or not clear(x, y, 40):
            continue
        centres.append((x, y))
        wide = max(math.hypot(a - x, b - y) for a, b in grove) + 1
        for a, b in grove:
            plant(
                a,
                b,
                float(np.clip(1.25 - 0.5 * math.hypot(a - x, b - y) / wide + rnd.normal(0, 0.12), 0.7, 1.35)),
                main if rnd.random() < 0.7 else int(rnd.integers(top + 1)),
            )
    ij = np.argwhere(free[::6, ::6]) * 6
    p = want_[ij[:, 0], ij[:, 1]] + 0.15
    p /= p.sum()
    tries = 0
    while len(trees) < total and tries < 2000:
        tries += 1
        i, j = ij[rnd.choice(len(ij), p=p)]
        x, y = AX[j] + rnd.uniform(-9, 9), AX[i] + rnd.uniform(-9, 9)
        if at(free, x, y) and clear(x, y, 70):
            plant(x, y, float(rnd.uniform(0.7, 1.1)), int(rnd.integers(top + 1)))
    # Right at an edge the ground in Roblox can lie much lower than here, and the tree would stand in the air.
    edge = nd.maximum_filter(H, 5) - nd.minimum_filter(H, 5) > 14
    trees = [tree for tree in trees if not at(edge, *tree["at"][:2])]
    fixed += trees

# --- out ------------------------------------------------------------------------------------------------------------
json.dump(fixed, open(RUN + "fixed.json", "w"), separators=(",", ":"))
np.save(RUN + "solids.npy", solids)
detour = (Now.way - way0) / np.maximum(way0, 1)
over = Now.way - LIMIT
stuck = 0
done_ = []
for C, lo, hi in items:
    items_, items = items, done_
    stuck += gaps(C)
    items = items_
    done_.append((C, lo, hi))
count = {k: sum(e["kind"] == k for e in fixed) for k in ("landmark", "wreck", "wall", "boulder", "tree")}
summary = dict(
    map=NAME,
    **count,
    groups=len(groups),
    lifts=int(Now.lifts_ok.sum()),
    sites=int((Now.near <= NEAR).sum()),
    detour_pct=round(float(np.nanmax(detour) * 100), 1),
    over_limit_studs=round(float(max(np.nanmax(over), 0))),
    narrow_gaps=int(stuck),
    moved=moved,
    broke=broke,
    left_out=[k for k in W.MODULES if k not in names],
    seconds=round(time.time() - T0),
)
print("SUMMARY", json.dumps(summary))


# --- top view -------------------------------------------------------------------------------------------------------
def rgb(code):
    return np.array([int(code[i : i + 2], 16) for i in (1, 3, 5)], float)


L = LOOKS[NAME]
S = 1600
im = np.zeros((N, N, 3)) + rgb(L["ground"][0])
im[road < 150] = rgb(L["road"][1])
if L["second"]:
    im[look == 1] = rgb(L["second"][1])
im[steep > 35] = rgb(L["rock"][1])
light = np.clip(0.95 + (gx_ * 0.5 - gy_ * 0.5) * 0.35 + (H - 60) / 900, 0.45, 1.3)
im = Image.fromarray(np.clip(im * light[..., None], 0, 255).astype(np.uint8)[::-1]).resize((S, S), Image.BILINEAR)
d = ImageDraw.Draw(im)


def px(x, y):
    return ((x + R) / (2 * R) * S, (R - y) / (2 * R) * S)


def disc(x, y, r, **k):
    a, b = px(x, y)
    r = r / 4
    d.ellipse([a - r, b - r, a + r, b + r], **k)


for x, y in pads:
    d.rectangle([px(x - 72, y + 72), px(x + 72, y - 72)], outline=(0, 60, 220), width=2)
for x, y, *_ in sites:
    disc(x, y, 285, outline=(255, 255, 255))
for e in trees:
    x, y = e["at"][:2]
    disc(
        x,
        y,
        17 * e["scale"][0],
        fill=dict(
            autumn=(200, 80, 20),
            green=(25, 95, 30),
            snow=(30, 90, 80),
            burnt=(10, 10, 10),
            crusted=(10, 10, 10),
            crystal=(200, 90, 230),
            coral=(240, 140, 60),
        )[TREES],
        outline=(20, 20, 20),
    )
colors = dict(landmark=(150, 0, 170), wreck=(90, 90, 100), wall=(220, 30, 30), boulder=(120, 70, 40))
for x, y, r, _ in LC:
    disc(x, y, r, fill=colors["landmark"])
for C in wrecks_at:
    for x, y, r, _ in C:
        disc(x, y, r, fill=colors["wreck"])
for e in fixed:
    if e["kind"] == "boulder":
        disc(*e["at"][:2], e["scale"][0] * 45, fill=colors["boulder"], outline=(40, 20, 10))
    if e["kind"] == "wall":
        x, y = e["at"][:2]
        hl, hw = WALLS[e["piece"]]
        c, s = e["at"][3], e["at"][6]
        d.polygon(
            [px(x + a * c - b * s, y + a * s + b * c) for a, b in ((-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw))],
            fill=colors["wall"],
        )
for k, (x, y, *_) in enumerate(sites):
    a, b = px(x, y)
    d.rectangle([a - 38, b - 7, a + 42, b + 7], fill=(255, 255, 255))
    d.text((a - 36, b - 6), names[k], fill=(0, 0, 0))
d.text((10, 10), f"{NAME}  {count}  groups {len(groups)}", fill=(0, 0, 0))
im.save(f"{RUN}top.png")
