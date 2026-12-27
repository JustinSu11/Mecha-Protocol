"""Where every mech can stand and drive on a map, and which places the landmark already takes. dress.py puts things there one
by one and asks this again after each; mixes.py asks it for every wreck of a match. The map is the first word after the script.
"""

import folders  # noqa: F401  first, it sets where the others are found
import sys, math, time, functools, importlib, warnings

warnings.simplefilter("ignore")
import numpy as np, bpy
from mathutils import Matrix, Vector
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage.graph import MCP_Geometric

bpy.ops.wm.read_factory_settings(use_empty=True)
import wrecks as W
import giants
from looks import LOOKS, LANDMARK, HERO

giants.stand_in()

T0 = time.time()
NAME = sys.argv[1]
RUN = folders.run(NAME)
MAPS = ["dry_dock", "glacier", "crevasse", "fairground", "watch_hill", "caldera", "slag_works"]
SEED = 100 + MAPS.index(NAME)
rnd = np.random.default_rng(SEED)
# the two wrecks each map goes without: mostly the ones that look like its own landmark, and a different pair every time
WITHOUT = dict(
    dry_dock=("harbor", "refinery"),
    glacier=("antennas", "quarry"),
    crevasse=("quarry", "harbor"),
    fairground=("refinery", "power_plant"),
    watch_hill=("robot_wreck", "crushed_cars"),
    caldera=("town", "building_site"),
    slag_works=("tank_farm", "harbor"),
)
TREES = LOOKS[NAME]["trees"]
# second grounds a wreck wall or a rock can stand on
DRY = LOOKS[NAME]["second"] is None or LOOKS[NAME]["second"][0] in ("salt", "ice")

F = np.load(RUN + "ground.npz")
H, road, slope, look, sites = (F[k] for k in ("h", "road", "slope", "look", "sites"))
pads = np.load(RUN + "pads.npy")
R, N = 3200, 1601
AX = np.linspace(-R, R, N)
X, Y = np.meshgrid(AX, AX)
RAD = np.hypot(X, Y)


def ix(v):
    return np.clip(np.rint((np.asarray(v) + R) / 4).astype(int), 0, N - 1)


def at(m, x, y):
    return m[ix(y), ix(x)]


def ground(x, y):
    return float(at(H, x, y))


def lift_gap(x, y):
    return float(np.maximum(np.abs(pads[:, 0] - x), np.abs(pads[:, 1] - y)).min()) - 72  # studs outside a platform


def site_far(x, y):
    return float(np.hypot(sites[:, 0] - x, sites[:, 1] - y).min())


gy_, gx_ = np.gradient(H.astype(float), 4)
steep = np.degrees(np.arctan(np.hypot(gx_, gy_)))
CLIFF = (steep > 35) | (RAD > 3104)  # what a normal mech can't climb
cliff_far = nd.distance_transform_edt(~CLIFF).astype(np.float32) * 4

# --- where the biggest mech gets ------------------------------------------------------------------------------------
G = 16
g3 = AX[::4]
M_ = len(g3)
NEED = 70
s3 = nd.gaussian_filter(H.astype(float), 3)
a_, b_ = np.gradient(s3, 4)
bare = nd.maximum_filter((np.degrees(np.arctan(np.hypot(a_, b_))) > 30) | (RAD > 3104), 3)[::4, ::4]
START = [0]
for _ in range(7):
    START.append(int(np.argmax(np.min([np.hypot(*(pads - pads[s]).T) for s in START], 0))))


# The same on a finer grid and with a wreck filling every site: a lift and the way to a wreck have to stay open in every match.
FINE = 8
# So near to the middle of a site the biggest mech has to get: the level ground, half of the mech, and 50 to spare.
NEAR = 405
fine_bare = nd.maximum_filter((np.degrees(np.arctan(np.hypot(a_, b_))) > 30) | (RAD > 3104), 3)[::2, ::2]
worst = fine_bare.copy()
for sx, sy in sites[:, :2]:
    worst |= (X[::2, ::2] - sx) ** 2 + (Y[::2, ::2] - sy) ** 2 < 285**2


def fine_raster(cs, into):
    m = into.copy()
    for x, y, r, _ in cs:
        i0, i1 = max(int((y - r + R) / FINE), 0), int((y + r + R) / FINE) + 2
        j0, j1 = max(int((x - r + R) / FINE), 0), int((x + r + R) / FINE) + 2
        w = np.s_[i0:i1, j0:j1]
        m[w] |= (X[::2, ::2][w] - x) ** 2 + (Y[::2, ::2][w] - y) ** 2 <= max(r, 5) ** 2
    return m


def fine_open(m, need=70):
    """Which lifts the biggest mech can leave, and then which sites it gets to. It needs 66; the rest is for the size of a cell."""
    l, _ = nd.label(nd.distance_transform_edt(~m) * FINE > need, np.ones((3, 3)))
    z = np.bincount(l.ravel())
    z[0] = 0
    big = l == z.argmax()
    c = [[int((v + s + R) / FINE) for v in p for s in (-48, 48)] for p in pads]
    lifts = [bool(big[y0 : y1 + 1, x0 : x1 + 1].any()) for x0, x1, y0, y1 in c]
    fx, fy = X[::2, ::2][big], Y[::2, ::2][big]
    return np.array(lifts + [bool((np.hypot(fx - x, fy - y) <= NEAR).any()) for x, y in sites[:, :2]])


def raster(cs, into):
    m = into.copy()
    for x, y, r, _ in cs:
        i0, i1 = max(int((y - r + R) / G), 0), min(int((y + r + R) / G) + 2, M_)
        j0, j1 = max(int((x - r + R) / G), 0), min(int((x + r + R) / G) + 2, M_)
        m[i0:i1, j0:j1] |= (g3[None, j0:j1] - x) ** 2 + (g3[i0:i1, None] - y) ** 2 <= max(r, 9) ** 2
    return m


def reach(m):
    room = nd.distance_transform_edt(~m) * G > NEED
    l, _ = nd.label(room, np.ones((3, 3)))
    z = np.bincount(l.ravel())
    z[0] = 0
    big = l == z.argmax()
    lifts = [
        bool(
            big[
                max(int((y - 48 + R) / G), 0) : int((y + 48 + R) / G) + 1,
                max(int((x - 48 + R) / G), 0) : int((x + 48 + R) / G) + 1,
            ].any()
        )
        for x, y in pads
    ]
    by, bx = np.nonzero(big)
    P = np.c_[g3[bx], g3[by]]
    near = cKDTree(P).query(sites[:, :2])[0]
    return room, big, np.array(lifts), near


def ways(big, most=None):
    """Shortest way between the eight sample lifts, and the cells those ways use. None as soon as one is longer than `most`."""
    cost = np.where(big, 1.0, -1.0)
    where = np.argwhere(big)
    tree = cKDTree(where)
    P = [tuple(where[tree.query([(pads[s][1] + R) / G, (pads[s][0] + R) / G])[1]]) for s in START]
    D = np.zeros((8, 8))
    used = np.zeros(big.shape, bool)
    for i, p in enumerate(P[:-1]):
        m = MCP_Geometric(cost)
        c, _ = m.find_costs([p], P[i + 1 :])
        for j in range(i + 1, 8):
            D[i, j] = D[j, i] = c[P[j]] * G
            if most is not None and D[i, j] > most[i, j]:
                return None, None
            if np.isfinite(D[i, j]):
                for q in m.traceback(P[j]):
                    used[q] = True
    return D, nd.binary_dilation(used, np.ones((3, 3)))


class Now:
    """What stands on the map so far, and where the biggest mech gets with it. check() and add() keep it up to date."""

    grid = bare.copy()
    worst = worst
    open_ = fine_open(worst)
    room, big, lifts_ok, near = reach(grid)
    way, used = ways(big)


way0 = Now.way.copy()
LIMIT = way0 * 1.25 + 100
if not Now.open_.all():
    print("SHUT IN BY WRECKS", np.r_[pads, sites[:, :2]][~Now.open_].tolist())
print(NAME, f"bare: biggest mech reaches {Now.lifts_ok.sum()} lifts, {(Now.near <= NEAR).sum()} sites")


def check(cs, apply=True, pocket=120):
    """True if the biggest mech loses nothing when these circles are added; then they are."""
    m = raster(cs, Now.grid)
    r, b, l, n = reach(m)
    if (Now.lifts_ok & ~l).any() or ((n > NEAR) & (n > Now.near + 1)).any():
        return False
    if (Now.big & r & ~b).sum() > pocket:
        return False  # ground with room on it that would be cut off
    worst = fine_raster(cs, Now.worst)
    open_ = fine_open(worst)
    if (Now.open_ & ~open_).any():
        return False  # a lift or a site that some match would shut in
    if (Now.used & ~b).any():
        w, u = ways(b, np.maximum(LIMIT, Now.way + 1))
        if w is None:
            return False
    else:
        w, u = Now.way, Now.used
    if apply:
        Now.grid, Now.room, Now.big, Now.lifts_ok, Now.near, Now.way, Now.used = m, r, b, l, n, w, u
        Now.worst, Now.open_ = worst, open_
    return True


def shuts_in(cs):
    """True if these circles, too small for check(), would shut in a lift or a site. Otherwise they count from now on."""
    worst = fine_raster(cs, Now.worst)
    if (Now.open_ & ~fine_open(worst)).any():
        return True
    Now.worst = worst
    return False


def add(cs):
    """Puts these circles on the map, whatever they block."""
    Now.grid = raster(cs, Now.grid)
    Now.worst = fine_raster(cs, Now.worst)
    Now.open_ = fine_open(Now.worst)
    Now.room, Now.big, Now.lifts_ok, Now.near = reach(Now.grid)
    Now.way, Now.used = ways(Now.big)


# --- solids ---------------------------------------------------------------------------------------------------------
def circles_of(w, M):
    """Circles that cover each solid box, so the measures know what blocks a view or a mech. What hangs high blocks neither."""
    return circles_in(W.shapes(w), M)


def circles_in(shapes, M):
    """The same for boxes that stand at the frame M."""
    boxes = []
    for b in shapes:
        m, size = M @ b["frame"], b["size"]
        sides = [m.to_3x3() @ Vector(v) for v in ((size[0], 0, 0), (0, size[1], 0), (0, 0, size[2]))]
        boxes.append((m @ Vector([-v / 2 for v in size]), sides, b["shape"] == "Cylinder"))
    return covering(boxes)


@functools.cache
def boxes_of(piece):
    """The solid boxes of a wall or a dead mech in its own frame. One takes seconds to build, and a map has the same one several times."""
    return W.shapes(W.FIXED[piece]())


def solid_things(placed):
    """The circles of each thing in fixed.json or open.json that a mech can't step over: walls, dead mechs and large boulders."""
    for thing in placed:
        at_ = thing["at"]
        if thing["kind"] == "wall":
            M = Matrix((at_[3:6], at_[6:9], at_[9:12])).to_4x4()
            M.translation = Vector(at_[:3])
            yield circles_in(boxes_of(thing["piece"]), M)
        elif thing["piece"] in (
            "Fin",
            "Arch",
        ):  # long ones: a circle would shut the way along them or leave their ends out
            M = Matrix((at_[3:6], at_[6:9], at_[9:12])).to_4x4()
            M.translation = Vector(at_[:3])
            yield circles_in(W.solids(thing["piece"], Matrix(), thing["scale"]), M)
        elif thing["kind"] == "boulder" and thing["scale"][0] * 45 >= 13:
            yield np.array([[at_[0], at_[1], thing["scale"][0] * 38, 0]])


def covering(boxes):
    """The same for boxes that are given as a corner, the three sides that start there, and whether it is round."""
    cell = {}
    for o, e, is_round in boxes:
        n = [max(1, math.ceil(np.linalg.norm(v) / 14)) for v in e]
        I = np.stack(np.meshgrid(*[(np.arange(k) + 0.5) / k for k in n], indexing="ij"), -1).reshape(-1, 3)
        if is_round:
            I = I[np.hypot(I[:, 0] - 0.5, I[:, 1] - 0.5) <= 0.52]
        P = np.array(o) + I @ np.array(e)
        if not len(P):
            continue
        gz = at(H, P[:, 0], P[:, 1])
        P = P[(P[:, 2] - gz < 95) & (P[:, 2] - gz > -30)]
        for x, y, z in P:
            q = (round(x / 14), round(y / 14))
            if q not in cell or z + 7 > cell[q][3]:
                cell[q] = (x, y, 11.0, z + 7)
    return np.array(list(cell.values())).reshape(-1, 4)


items = []  # the circles of each solid piece, for the gaps between them


def gaps(C):
    """Narrow places these circles would make, where a normal mech gets stuck: with another piece or with a cliff."""
    if not len(C):
        return 0
    bad = 0
    lo, hi = C[:, :2].min(0) - 90, C[:, :2].max(0) + 90
    tree = cKDTree(C[:, :2])
    for P, plo, phi in items:
        if (plo > hi).any() or (phi < lo).any():
            continue
        d, i = tree.query(P[:, :2], k=min(6, len(C)))
        d = d.reshape(len(P), -1)
        i = i.reshape(len(P), -1)
        g = float((d - C[i, 2] - P[:, None, 2]).min())
        bad += 22 < g < 62
    g = float((at(cliff_far, C[:, 0], C[:, 1]) - C[:, 2]).min())
    return bad + (22 < g < 62)


def keep(C):
    if len(C):
        items.append((C, C[:, :2].min(0), C[:, :2].max(0)))


hard = []  # landmark, wrecks and walls: nothing else comes within 64 studs, so no piece pokes into another


def clear_of(C):
    return all(
        (cKDTree(P[:, :2]).query(C[:, :2], k=min(4, len(P)))[0].reshape(len(C), -1) - 11 - C[:, 2:3]).min() > 64
        for P in hard
        if len(P)
    )


def entry(piece, M, kind, scale=None):
    R3 = M.to_3x3().normalized()
    e = dict(
        piece=piece,
        at=[round(float(v), 2) for v in M.translation]
        + [round(float(R3[i][j]), 4) for i in range(3) for j in range(3)],
        kind=kind,
    )
    if scale is not None:
        e["scale"] = [round(float(v), 3) for v in scale]
    return e


def place(x, y, z, turn):
    return Matrix.Translation((float(x), float(y), float(z))) @ Matrix.Rotation(float(turn), 4, "Z")


fixed = []

# --- the landmark ---------------------------------------------------------------------------------------------------
if LANDMARK[NAME] is None:
    c, s = math.cos(math.radians(17)), math.sin(math.radians(17))
    lx, ly, lt, lz = 70 * c + 45 * s, 70 * s - 45 * c, 17, None
else:
    lx, ly, lt, lz = LANDMARK[NAME]
lm = importlib.import_module(NAME).landmark()
LM = place(lx, ly, ground(lx, ly) if lz is None else lz, math.radians(lt))
LC = circles_of(lm, LM)
# What people left around it, which nothing else may stand on: every point of its small things.
town = [LM @ frame.translation for _, frame, _ in lm.props]
town += [LM @ v for verts, *_ in lm.meshes.values() for v in verts[::4]]
TOWN = cKDTree(np.array(town)[:, :2])
keep(LC)
hard.append(LC)
fixed.append(entry(NAME, LM, "landmark"))
add(LC)
print(f"landmark over the limit by {max(0, np.nanmax(Now.way - LIMIT)):.0f} studs")
LIMIT = np.maximum(LIMIT, Now.way + 60)  # ways the landmark alone makes too long: nothing else may add much to them
print(
    f"landmark: {len(LC)} circles, lifts {Now.lifts_ok.sum()}, longest detour {np.nanmax((Now.way - way0) / np.maximum(way0, 1)) * 100:.0f}%"
)
