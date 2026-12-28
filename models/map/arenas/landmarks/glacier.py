"""The Frozen Wave: a wall of blue ice eight mechs high that curls over like a breaking wave, above a research station that a mech
walked through. It follows the waves of blue ice on Antarctica's coast (https://www.snopes.com/fact-check/antarctic-wave/)."""

import math

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage import measure
from mathutils.geometry import delaunay_2d_cdt

from nature import Landmark, Noise, Rock, smoothstep
from small import *
from wrecks import mound


# The wave cut across, in the middle: (y, z, how thick). It rises at the back, hangs over its hollow face and comes down again in
# a thick round lip. A thin one broke into loose slivers.
CURL = [(176, -70, 80), (132, 30, 60), (98, 110, 45), (62, 180, 36), (12, 242, 30), (-50, 284, 27), (-112, 296, 26), (-162, 280, 27), (-194, 248, 24), (-206, 218, 14)]
FLOOR = [(170, -70, 80), (70, -62, 66), (-30, -66, 56)]
HIGH = 1.38  # how much higher than the lines above it stands, on the same ground


# Clear ice in soft steps of blue: pale at the rim, darker the deeper one looks into the curl, with a rim of snow on its back.
# Long grooves run up its back, over the crest and into the hollow, and the palest lines lie in them, as frozen melt water does
# in the striped icebergs off Antarctica. Icicles hang from its lip, as at the frozen waves of Lake Michigan.
KINDS = {
    "snow": dict(code="#f2f8fc", rough=0.8, grain=0.1),
    "ice": dict(code="#96b4ce", rough=0.2, grain=0.1),
    "lip": dict(code="#b7d3e6", rough=0.25, grain=0.1),
    "layer": dict(code="#d6eaf4", rough=0.3, grain=0.1),
    "deep": dict(code="#5c84a8", rough=0.1, grain=0.1),
}
def tall_at(x):
    """How high the wave stands at `x`: it grows toward one end, where it broke off."""
    return 0.3 + 0.7 * smoothstep(-0.04, 0.74, (x + 330) / 660) + 0.03 * np.sin(x / 31) + 0.02 * np.sin(x / 13 + 2)


def back_at(x):
    return 40 * np.sin(x / 190) + 14 * np.sin(x / 74 + 1)


def solid_of(w):
    """Boxes where the ice is, for what mechs and shots touch."""
    r = Rock((-330, -258, -40), (330, 270, 480), 3.0, seed=31)
    tall = tall_at(r.x)
    y = (r.y - back_at(r.x)) / tall
    z = np.where(r.z > 0, r.z / (tall * HIGH), r.z)
    for line in (CURL, FLOOR):
        for (y0, z0, r0), (y1, z1, r1) in zip(line, line[1:]):
            t = np.clip(((y - y0) * (y1 - y0) + (z - z0) * (z1 - z0)) / ((y1 - y0) ** 2 + (z1 - z0) ** 2), 0, 1)
            d = (np.hypot(y - y0 - (y1 - y0) * t, z - z0 - (z1 - z0) * t) - r0 - (r1 - r0) * t) * tall
            r.add(d.astype(np.float32), 14)
    r.warp(160, 6)
    broken = r.x - 292 + 0.1 * r.z + (r.noise.rough(r.x * 0, r.y / 62, r.z / 62, 3) - 0.5) * 44
    r.d = np.maximum.reduce([r.d, broken, np.abs(r.x) - 324, -252 - r.y, r.y - 264]).astype(np.float32)
    for middle, size in r.boxes(18.0):
        w.solid.append({"shape": "Block", "size": [round(float(s), 2) for s in size], "frame": Matrix.Translation(middle.tolist())})


# The wave cut across, as a field over (y, z) before it is stretched: its outline and how deep each place lies inside it.
STEP = 2.0
LOW = np.array((-270.0, -48.0))


def section():
    y, z = np.meshgrid(np.arange(LOW[0], 280, STEP), np.arange(LOW[1], 420, STEP), indexing="ij")
    d = np.full(y.shape, 1e3)
    for line in (CURL, FLOOR):
        for (y0, z0, r0), (y1, z1, r1) in zip(line, line[1:]):
            t = np.clip(((y - y0) * (y1 - y0) + (z - z0) * (z1 - z0)) / ((y1 - y0) ** 2 + (z1 - z0) ** 2), 0, 1)
            part = np.hypot(y - y0 - (y1 - y0) * t, z - z0 - (z1 - z0) * t) - r0 - (r1 - r0) * t
            h = np.clip(0.5 + 0.5 * (part - d) / 14, 0, 1)  # one body with soft seams
            d = part * (1 - h) + d * h - 14 * h * (1 - h)
    return np.maximum(d, -40 - z)  # it ends under the ground


def outlines(d, level):
    return [c * STEP + LOW for c in measure.find_contours(d, level)]


def evenly(line, step):
    """Points every `step` along a closed line."""
    line = np.vstack([line, line[:1]])
    run = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
    at = np.linspace(0, run[-1], max(8, int(run[-1] / step)), endpoint=False)
    return np.c_[np.interp(at, run, line[:, 0]), np.interp(at, run, line[:, 1])]


def normals_of(v, f):
    out = np.zeros_like(v)
    face = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for k in range(3):
        np.add.at(out, f[:, k], face)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)


def painted(w, v, f, paint, normals=None):
    """One skin in several colors. They share their normals, so no color border shows as a crease."""
    normals = normals_of(v, f) if normals is None else normals
    for kind in KINDS:
        mine = f[paint == kind]
        if len(mine):
            used, mine = np.unique(mine, return_inverse=True)
            count = len(used)
            w.stones.setdefault(kind, []).append(
                (v[used], mine.reshape(-1, 3), np.ones(count), np.zeros(count), np.zeros(count), normals[used])
            )


def skin(w):
    """The wave as long strips along its own curve, so that its grooves and every border between two colors are smooth."""
    d = section()
    loop = max(outlines(d, 0.0), key=len)[:-1]
    loop = nd.gaussian_filter1d(loop, 2.0, axis=0, mode="wrap")
    # One way around: up the back, over the crest to the lip, then down the hollow face and out along the floor.
    nearest = lambda p: int(np.argmin(np.hypot(*(loop - p).T)))
    loop = np.roll(loop, -nearest((262, -30)), axis=0)
    if nearest((-20, 340)) > nearest((-214, 208)):
        loop = np.roll(loop[::-1], 1, axis=0)
    run = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([loop, loop[:1]]), axis=0).T))]
    total = run[-1]
    closed = np.vstack([loop, loop[:1]])
    s_at = lambda p: run[nearest(p)]
    # Where the colors change along the way, how many strips each part takes, its color and how deep its border swings in tongues.
    marks = [
        (0.0, 20, "ice", 0),
        (s_at((150, 165)), 34, "snow", 26),
        (s_at((-188, 300)), 14, "lip", 30),
        (s_at((-192, 222)) + 8, 14, "ice", 14),
        (s_at((-30, 250)), 34, "deep", 24),
        (s_at((-40, 70)), 14, "ice", 22),
        (s_at((-90, 20)), 24, "lip", 14),
    ]
    columns = 192
    share = np.linspace(0, 1, columns)
    rows = sum(m[1] for m in marks)
    paint_row, v = [], np.zeros((columns, rows, 3))
    for _, count, kind, _ in marks:
        paint_row += [kind] * count
    paint_row = np.array(paint_row, dtype="<U5")
    noise = Noise(5)
    y_z = np.zeros((columns, rows, 2))
    end_loop = []
    for i, t in enumerate(share):
        x0 = -324 + t * 616
        cuts = []
        for k, (s, _, _, swing) in enumerate(marks):
            flow = x0 / 72
            tongue = swing * (0.7 * np.sin(np.pi * flow) ** 2 + 0.3 * np.sin(x0 / 23 + k * 2) - 0.45)
            cuts.append(s + (tongue if k else 0))
        cuts.append(total)
        s = np.concatenate([np.linspace(cuts[k], cuts[k + 1], marks[k][1], endpoint=False) for k in range(len(marks))])
        y_z[i] = np.c_[np.interp(s, run, closed[:, 0]), np.interp(s, run, closed[:, 1])]
    for i, t in enumerate(share):
        line = y_z[i]
        way = np.roll(line, -1, axis=0) - np.roll(line, 1, axis=0)
        way = nd.gaussian_filter1d(way, 2.0, axis=0, mode="wrap")
        way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
        out = np.c_[way[:, 1], -way[:, 0]]
        if (out * (line - line.mean(0)))[np.argmax(line[:, 0])].sum() < 0:
            out = -out
        # The broken end leans back as it goes up.
        x = np.full(rows, -324 + t * 616)
        high = np.where(line[:, 1] > 0, line[:, 1] * HIGH, line[:, 1])
        for _ in range(3):
            end = 292 - 0.1 * np.maximum(high * tall_at(x), 0) + 9 * np.sin(high / 37) + 6 * np.sin(line[:, 0] / 41)
            x = -324 + t * (end + 324)
            tall = tall_at(x)
        flow = (-324 + t * 616) / 72
        ridge = np.abs(np.sin(np.pi * flow)) ** 0.6 - 0.6
        fine = np.abs(np.sin(np.pi * flow * 3 + 1)) ** 0.6 - 0.6
        lies = smoothstep(5, 70, line[:, 1])
        off = (ridge * 15 + fine * 4.5) * lies
        # Snow lies on the ice as a rounded layer, thick and knobby at the crest.
        mine = np.flatnonzero(paint_row == "snow")
        along = np.linspace(0, 1, len(mine))
        thick = np.sqrt(np.clip(np.minimum(along, 1 - along) * 6, 0, 1))
        knob = 7 + 9 * abs(np.sin(x[0] / 29)) * (0.6 + 0.4 * np.sin(x[0] / 11)) * np.clip((along - 0.45) * 2.4, 0, 1)
        off[mine] = off[mine] * 0.55 + knob * thick
        # The edge at the broken end is rounded.
        near = np.clip((t - 0.975) / 0.025, 0, 1)
        off -= 7 * near**2
        moved = line + out * off[:, None]
        wander = 16 * np.sin(np.arange(rows) / rows * 9.0)
        xx = x + wander * min(1, (1 - t) * 8, t * 8)
        tall = tall_at(xx)
        v[i, :, 0] = xx
        v[i, :, 1] = moved[:, 0] * tall + back_at(xx)
        v[i, :, 2] = np.where(moved[:, 1] > 0, moved[:, 1] * tall * HIGH, moved[:, 1] * tall)
    index = np.arange(columns * rows).reshape(columns, rows)
    a, b = index[:-1], index[1:]
    f = np.stack([np.stack([a, b, np.roll(b, -1, 1)], -1), np.stack([a, np.roll(b, -1, 1), np.roll(a, -1, 1)], -1)], 2).reshape(-1, 3)
    # A pale line lies in every other trough, and a shorter one on some ridges between them.
    paint = np.broadcast_to(paint_row, (columns - 1, rows)).copy()
    for i in range(columns - 1):
        x0 = -324 + (share[i] + share[i + 1]) / 2 * 616
        flow = x0 / 72
        line = abs((flow % 1) - 0.5) < 0.045 or (flow % 2) < 0.05 or (flow % 2) > 1.95
        if line:
            for kind, pale in (("ice", "lip"), ("deep", "ice"), ("lip", "layer")):
                paint[i, paint_row == kind] = pale
    paint = np.repeat(paint.reshape(-1), 2)
    v = v.reshape(-1, 3).astype(np.float32)
    flip = (np.einsum("ij,ij->i", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]]))).sum() < 0
    if flip:
        f = f[:, ::-1]
    painted(w, v, f, paint)
    cap(w, v.reshape(columns, rows, 3)[-1], y_z[-1], d, 1)
    cap(w, v.reshape(columns, rows, 3)[0], y_z[0], d, -1)


def cap(w, rim, rim2, d, side):
    """An end of the wave, where it broke off: its beds lie one inside the other, and it bulges a little."""
    rows = len(rim)
    points = [Vector((float(y), float(z))) for y, z in rim2]
    edges = [(k, (k + 1) % rows) for k in range(rows)]
    for level in (-6.0, -13.0, -27.0, -34.0, -48.0):
        for line in outlines(d, level):
            if len(line) < 12 or np.hypot(*(line[0] - line[-1])) > 3:
                continue
            line = evenly(nd.gaussian_filter1d(line, 2.0, axis=0, mode="wrap"), 7.0)
            start = len(points)
            points += [Vector((float(y), float(z))) for y, z in line]
            edges += [(start + k, start + (k + 1) % len(line)) for k in range(len(line))]
    flat, _, tris, was, _, _ = delaunay_2d_cdt(points, edges, [list(range(rows))], 1, 0.01)
    flat = np.array([tuple(p) for p in flat])
    f = np.array(tris)
    deep = -nd.map_coordinates(d, ((flat - LOW) / STEP).T, order=1, mode="nearest")
    v = np.zeros((len(flat), 3), np.float32)
    from_rim = cKDTree(rim2)
    far, near = from_rim.query(flat, k=4)
    weight = 1 / np.maximum(far, 1e-4) ** 3
    weight /= weight.sum(1, keepdims=True)
    end_x = (rim[near, 0] * weight).sum(1)
    tall = tall_at(end_x)
    v[:, 0] = end_x + side * np.clip(far[:, 0], 0, 26) * 0.55 * tall
    v[:, 1] = flat[:, 0] * tall + back_at(end_x)
    v[:, 2] = np.where(flat[:, 1] > 0, flat[:, 1] * tall * HIGH, flat[:, 1] * tall)
    for k, (old,) in enumerate((o[:1] if o else [-1]) for o in was):
        if 0 <= old < rows:
            v[k] = rim[old]
    a, b, c = (v[f[:, k]] for k in range(3))
    wrong = np.cross(b - a, c - a)[:, 0] * side < 0
    f[wrong] = f[wrong][:, ::-1]
    mid = nd.map_coordinates(d, ((flat[f].mean(1) - LOW) / STEP).T, order=1, mode="nearest") * -1
    paint = np.full(len(f), "deep", dtype="<U5")
    for limit, kind in ((48, "ice"), (34, "lip"), (27, "ice"), (13, "layer"), (6, "lip")):
        paint[mid < limit] = kind
    painted(w, v, f, paint)


def icicle(w, top, long, wide, kind, lean):
    """One icicle: round, a little bent, with a swelling or two, thin at its end."""
    sides, rings = 9, 10
    v = []
    for j in range(rings):
        t = j / (rings - 1)
        r = wide * (1 - t) ** 0.8 * (1 + 0.14 * math.sin(t * 11 + lean * 9)) + 0.5
        for k in range(sides):
            a = 2 * math.pi * k / sides
            v.append((top[0] + lean * 5 * t * t + r * math.cos(a), top[1] - 5 * t + r * math.sin(a), top[2] - long * t))
    f = []
    for j in range(rings - 1):
        for k in range(sides):
            a, b = j * sides + k, j * sides + (k + 1) % sides
            f += [(a, a + sides, b + sides), (a, b + sides, b)]
    tip = len(v)
    v.append((top[0] + lean * 5, top[1] - 5, top[2] - long - 2))
    f += [((rings - 1) * sides + k, tip, (rings - 1) * sides + (k + 1) % sides) for k in range(sides)]
    painted(w, np.array(v, np.float32), np.array(f), np.full(len(f), kind))


def icicles(w):
    """They hang from the lip in groups, long and short ones."""
    luck = np.random.default_rng(31)
    x = -296.0
    while x < 270:
        high = float(0.3 + 0.7 * smoothstep(-0.04, 0.74, (x + 330) / 660))
        tall = float(tall_at(x))
        long = high * (20 + 80 * abs(math.sin(x / 41)) ** 3 + luck.uniform(0, 26))
        long = min(long * HIGH, 232 * high * HIGH - 20 - 125)  # a mech walks under them
        wide = 6 + max(long, 0) / 10
        if long > 12:
            top = (x, -201 * tall + float(back_at(x)) + luck.uniform(-5, 5), 214 * tall * HIGH)
            icicle(w, top, long, wide, ("lip", "layer", "lip")[int(luck.integers(3))], luck.uniform(-1, 1))
        x += wide * luck.uniform(1.5, 2.6)


def wave(w):
    solid_of(w)
    skin(w)
    icicles(w)


def snow_cabin(w, long=11.0):
    """A station module on stilts, with a band of windows, a hatch and its ladder."""
    for x in (-long * 0.32, long * 0.32):
        for y in (-1.3, 1.3):
            w.bar("slate", "steel", (x, y * 1.4, -0.6), (x, y, 3), 0.34)
    body = move(0, 0, 4.3)
    w.box("any", "calm", (long, 4.2, 1.9), body @ move(0, 0, 0.95), (0.95, 0.72), bare="b", cut=0.1)
    w.box("any", "calm", (long, 4.2, 1.5), body @ move(0, 0, -0.75) @ turn(180, "X"), (0.95, 0.72), bare="b", cut=0.1)
    w.box("bone", "steel", (long * 1.004, 4.26, 0.24), body)
    for side in (-1, 1):
        for i in range(int(long / 2.2)):
            w.box("slate", "machine", (1.3, 0.12, 0.8), body @ move((i + 0.5) * 2.2 - long / 2 + 0.4, side * 1.98, 0.75) @ turn(side * 17, "X"))
    door(w, body @ move(long / 2 - 0.1, 0, -1.2), "slate", 1.1, 2.1)
    stair(w, "ochre", (long / 2 + 3.6, 0, 0), (long / 2 + 0.6, 0, 3.1), Matrix(), 1.2)
    w.box("bone", "vents", (1.8, 1.6, 0.8), body @ move(-long * 0.26, 0, 2.2), bare="b")
    w.rod("slate", body @ Vector((long * 0.3, 0.6, 1.8)), body @ Vector((long * 0.3, 0.6, 5.4)), 0.14)
    # Snow lies thick on the roof, and the wind packed it against the back and one end.
    w.box("chalk", "calm", (long * 0.97, 3.9, 0.45), body @ move(0, 0, 2.05), (0.92, 0.7), cut=0.18)
    w.box("chalk", "calm", (long * 0.5, 2.6, 0.5), body @ move(-long * 0.12, 0.2, 2.45), (0.75, 0.55), cut=0.2)
    mound(w, "chalk", -long * 0.1, 2.5, 0, long * 0.55, 1.9, 2.2)
    mound(w, "chalk", -long / 2 - 0.4, 0.3, 0, 2.2, 2.6, 1.6)


def snow_drift(w):
    """Snow that the wind heaped up behind something, with a smaller tail."""
    mound(w, "chalk", 0, 0, 0, 4.2, 2.0, 1.7)
    mound(w, "chalk", 3.4, 0.5, 14, 2.6, 1.1, 0.9)


def snow_cat(w):
    """A tracked snow truck of 6 m."""
    for y in (-1.25, 1.25):
        w.box("slate", "machine", (5.4, 0.8, 1.1), move(0, y, 0.6), (0.82, 1), cut=0.12)
    w.box("any", "calm", (3.2, 2.2, 1.0), move(-0.9, 0, 1.6), bare="b")
    w.box("any", "calm", (1.9, 2.2, 1.9), move(1.5, 0, 2.0), (0.8, 0.9), bare="b", cut=0.08)
    w.box("slate", "machine", (1.95, 2.24, 0.7), move(1.5, 0, 2.3), (0.9, 0.95), bare="tb")
    w.box("ochre", "hazard", (0.3, 3.4, 1.0), move(3.4, 0, 0.7) @ turn(-12, "Y"))


def snow_dish(w, wide=7.0):
    """An antenna dish on a round base, 8 m high."""
    w.tube("bone", "calm", [(1.5, -0.6), (1.2, 3.4)], Matrix(), 3, 5, caps="steel")
    w.box("slate", "machine", (1.6, 1.6, 1.4), move(0, 0, 3.8), cut=0.1)
    bowl = move(0, 0, 5) @ turn(38, "Y")
    rings = [(0.3, 0.0), (wide * 0.28, 0.35), (wide * 0.42, 0.95), (wide * 0.5, 1.6)]
    w.tube("bone", "calm", rings[::-1], bowl, 6, 4, inside=True)
    w.tube("bone", "steel", rings, bowl, 6, 4, inside=True)
    for k in range(3):
        a = k * 2.094
        w.rod("slate", bowl @ Vector((math.cos(a) * wide * 0.45, math.sin(a) * wide * 0.45, 1.4)), bowl @ Vector((0, 0, 3.4)), 0.12)
    w.box("ochre", "calm", (0.6, 0.6, 0.7), bowl @ move(0, 0, 3.5))


own(snow_cabin, snow_cat, snow_drift, falls=(snow_dish,))


def station(w):
    pick = w.random
    # Two rows of cabins in the bay under the lip, a yard for the snow trucks and a field of antennas.
    for k, (x, y, t) in enumerate(((-150, -96, 8), (-128, -112, 84), (-108, -92, 4), (-84, -104, 12), (-60, -90, -6), (-34, -104, 88), (-12, -92, 3), (14, -106, -10), (40, -96, 6))):
        f = w.at(x, y, t, 11)
        w.put("snow_cabin", f @ turn(7, "X") @ FLAT if k in (2, 3, 6) else f, ("red", "orange", "red", "teal")[k % 4])
    for k in range(9):
        x, y = -150 + k * 22 + pick.uniform(-5, 5), -134 - (k % 3) * 9
        f = w.at(x, y, pick.uniform(0, 360), 6, True)
        w.put("snow_cat", f @ FLAT if k in (3, 4, 7) else f, ("orange", "red", "ochre")[k % 3])
    for k in range(6):
        f = w.at(72 + k * 17, -120 - (k % 2) * 22, pick.uniform(150, 260), 6)
        w.put("snow_dish", f @ move(0, 0, 1) @ turn(80, "Y") if k in (1, 4) else f, "bone")
    for k, (x, y) in enumerate(((66, -84), (76, -80), (86, -86), (-168, -120), (-176, -112))):
        w.put("tall_tank", w.at(x, y, k * 50, 7) @ (FLAT if k in (1, 3) else Matrix()), ("bone", "ochre", "teal")[k % 3])
    for k in range(12):
        x, y = -170 + k * 9, -160 + (k % 2) * 4
        w.put("box", w.at(x, y, pick.uniform(-12, 12) + (90 if k % 5 == 2 else 0), 8, True), ("teal", "red", "ochre", "bone")[k % 4])
    w.put("mast", w.at(-100, -148, 30, 2), "red")
    w.put("bent_mast", w.at(56, -140, 200, 2), "red")
    for x, y in ((-90, -124), (0, -124), (60, -100), (-140, -146)):
        crates(w, w.at(x, y, 0, 3), 9, 8)


def landmark():
    w = Landmark("FrozenWave", "glacier", 31)
    wave(w)
    station(w)
    return w
