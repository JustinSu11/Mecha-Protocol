"""The Frozen Wave: a wall of blue ice eight mechs high that curls over like a breaking wave, above a research station that a mech
walked through. It follows the waves of blue ice on Antarctica's coast (https://www.snopes.com/fact-check/antarctic-wave/)."""

import math

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from nature import Landmark, Rock, smoothstep
from small import *


# The wave cut across, in the middle: (y, z, how thick). It rises at the back, hangs over its hollow face and comes down again in
# a thick round lip. A thin one broke into loose slivers.
CURL = [(176, -70, 80), (132, 30, 60), (98, 110, 45), (62, 180, 36), (12, 242, 30), (-50, 284, 27), (-112, 296, 26), (-162, 280, 27), (-194, 248, 24), (-206, 218, 14)]
FLOOR = [(170, -70, 80), (70, -62, 66), (-30, -66, 56)]
HIGH = 1.38  # how much higher than the lines above it stands, on the same ground


# Banded ice as in the striped icebergs off Antarctica: dark, clear old ice with pale seams of frozen melt water that run up the
# back and over the lip, and curl one inside the other where the wave broke off. The ice gets lighter toward the lip, as where it
# is thin. Deep in the hollow it is darkest and clearest, as in the ice caves of Vatnajokull. Icicles hang from the lip, as at the
# frozen waves of Lake Michigan.
KINDS = {
    "snow": dict(code="#f2f8fc", rough=0.8, grain=0.1),
    "rock": dict(code="#3a7fb0"),
    "lip": dict(code="#5aa6c8", rough=0.25, grain=0.1),
    "layer": dict(code="#a9d8e6", rough=0.3, grain=0.1),
    "deep": dict(code="#2c689b", rough=0.1, grain=0.1),
}


def faceted(rock, wide, high, seed):
    """Breaks the skin of a field into flat facets with small steps between them, as the cliffs around it have: each piece
    about `wide` studs across stands out or back by up to `high` and leans its own way."""
    near = np.abs(rock.d) < high * 2.5 + 3
    at = np.c_[rock.x[near], rock.y[near], rock.z[near]]
    luck = np.random.default_rng(seed)
    steps = [np.arange(low - wide, up + wide, wide) for low, up in zip(at.min(0), at.max(0))]
    middles = np.stack(np.meshgrid(*steps, indexing="ij"), -1).reshape(-1, 3)
    middles = middles + luck.uniform(-0.45, 0.45, middles.shape) * wide
    which = cKDTree(middles).query(at, workers=-1)[1]
    off = luck.uniform(-1, 1, len(middles))
    lean = luck.normal(0, 1, (len(middles), 3)) * high / wide * 0.8
    rock.d[near] += (off[which] * high + ((at - middles[which]) * lean[which]).sum(1)).astype(np.float32)


def wave(w):
    r = Rock((-330, -258, -40), (330, 270, 480), 3.0, seed=31)
    along = (r.x + 330) / 660
    # It grows toward one end, where it broke off: there one looks into the hollow under it.
    tall = 0.3 + 0.7 * smoothstep(-0.04, 0.74, along) + 0.03 * np.sin(r.x / 31) + 0.02 * np.sin(r.x / 13 + 2)
    y = (r.y - 40 * np.sin(r.x / 190) - 14 * np.sin(r.x / 74 + 1)) / tall
    z = np.where(r.z > 0, r.z / (tall * HIGH), r.z)
    done = np.zeros(r.d.shape, np.float32)  # how far along the curl the nearest part of it is, 1 at its tip
    for line in (CURL, FLOOR):
        for k, ((y0, z0, r0), (y1, z1, r1)) in enumerate(zip(line, line[1:])):
            t = np.clip(((y - y0) * (y1 - y0) + (z - z0) * (z1 - z0)) / ((y1 - y0) ** 2 + (z1 - z0) ** 2), 0, 1)
            d = (np.hypot(y - y0 - (y1 - y0) * t, z - z0 - (z1 - z0) * t) - r0 - (r1 - r0) * t) * tall
            done = np.where(d < r.d, (k + t) / (len(CURL) - 1) if line is CURL else 0, done)
            r.add(d.astype(np.float32), 14)
    # It froze as it ran: long round ridges with sharp troughs run up the face and over the lip, and finer ones between them.
    flow = (r.x + 16 * np.sin(r.z / 95) + 40 * r.noise.rough(r.x / 150, r.y * 0 + 9, r.z / 400, 2)) / 72
    ridge = np.abs(np.sin(np.pi * flow)) ** 0.6
    fine = np.abs(np.sin(np.pi * flow * 3.1 + 1)) ** 0.6
    r.d -= ((ridge - 0.6) * 15 + (fine - 0.6) * 4) * smoothstep(30, 100, r.z)
    r.warp(160, 6)
    # Icicles hang from its lip, long and short ones in groups.
    x = -296.0
    while x < 286:
        high = 0.3 + 0.7 * float(smoothstep(-0.04, 0.74, (x + 330) / 660))
        back = 40 * math.sin(x / 190) + 14 * math.sin(x / 74 + 1)
        long = high * (20 + 80 * abs(math.sin(x / 41)) ** 3 + r.random.uniform(0, 26))
        long = min(long * HIGH, 232 * high * HIGH - 20 - 125)  # a mech walks under them
        wide = 6 + max(long, 0) / 11
        top = -200 * high + back + r.random.uniform(-6, 6), 236 * high * HIGH
        if long > 12:
            r.limb([(x, *top, wide), (x + 1, top[0] - 1, top[1] - 16 - long * 0.5, wide * 0.6), (x + 2, top[0] - 2, top[1] - 16 - long, 2.6)], 8)
        x += wide * r.random.uniform(1.5, 2.6)
    # Foam on the crest: knots of unlike sizes along the top of the lip, each with a smaller one that falls forward.
    x = -286.0
    while x < 270:
        high = 0.3 + 0.7 * float(smoothstep(-0.04, 0.74, (x + 330) / 660))
        back = 40 * math.sin(x / 190) + 14 * math.sin(x / 74 + 1)
        size = high * r.random.uniform(9, 21)
        y, top = -150 * high + back, 318 * high * HIGH
        r.limb([(x, y + 14, top - 8, size * 0.8), (x + 6, y - 18, top + size * 0.25, size), (x + 10, y - 46, top - 22, size * 0.35)], 9)
        x += size * r.random.uniform(1.6, 2.6)
    faceted(r, 30, 2.2, 77)
    r.wear(((60, 2.0),))
    broken = r.x - 292 + 0.1 * r.z + (r.noise.rough(r.x * 0, r.y / 62, r.z / 62, 3) - 0.5) * 44
    # Closed also where the field ends.
    ends = np.maximum.reduce([broken, np.abs(r.x) - 324, -252 - r.y, r.y - 264])
    r.d = np.maximum(r.d, ends).astype(np.float32)
    # Nothing hangs loose: only the one largest body stays.
    parts, _ = nd.label(r.d < 0)
    sizes = np.bincount(parts.ravel())
    sizes[0] = 0
    r.d[(r.d < 0) & (parts != sizes.argmax())] = 1.0
    ice(w, r, done, flow)


def ice(w, r, done, flow):
    """One skin, painted face by face. Seams as shells of their own cut through the ice and showed as torn slivers."""
    v, f = r.mesh(70000)
    dark, edge = r.shade(v)
    a, b, c = (v[f[:, k]] for k in range(3))
    out = np.cross(b - a, c - a)
    out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-6)
    mid = (a + b + c) / 3
    at = ((mid - r.low) / r.step).T
    far, run, smooth = (nd.map_coordinates(g, at, order=1, mode="nearest") for g in (done, flow, r.d))
    x, y, z = mid.T
    speck = r.noise.rough(x / 26, y / 26, z / 26, 2) - 0.5
    part = (run + speck * 0.05) % 1
    seam = ((np.abs(part - 0.34) < 0.075 + speck * 0.08) | (np.abs(part - 0.78) < 0.035)) & (z > 30)
    paint = np.full(len(f), "rock", dtype="<U5")
    paint[far + speck * 0.25 > 0.52] = "lip"
    paint[seam] = "layer"
    # The broken end shows the beds of the wave one inside the other.
    end = (out[:, 0] > 0.6) & (x > 240)
    if end.any():
        inner = nd.distance_transform_edt(r.d < 0) * r.step
        depth = nd.map_coordinates(inner, at, order=1, mode="nearest")
        broad = nd.map_coordinates(nd.distance_transform_edt(np.maximum(r.d, r.x - 270) < 0) * r.step, at, order=1, mode="nearest")
        paint[end] = "rock"
        paint[end & (((broad + speck * 8) % 21 < 6) & (depth < 60))] = "layer"
    # Deep inside the hollow, on what faces into it.
    into = (-60 - y) * out[:, 1] + (95 * HIGH - z) * out[:, 2]
    hollow = (np.hypot(y + 60, z / HIGH - 95) + speck * 80 < 165) & (into > 0) & ~end
    paint[hollow] = "deep"
    # Three pale beds run through the hollow, as the layers of old ice do.
    bed = z / HIGH + 16 * np.sin(x / 80) + 0.12 * y + speck * 16
    for low, wide, kind in ((34, 17, "lip"), (100, 19, "layer"), (170, 17, "lip")):
        paint[hollow & (bed > low) & (bed < low + wide)] = kind
    # Snow lies where the ice is flat enough, and as foam along the lip. It hangs over in tongues between the ridges.
    lies = (out[:, 2] + speck * 0.5 > 0.82) & (z > 90 * HIGH)
    foam = (far + speck * 0.3 > 0.76) & (z > 150 * HIGH) & (out[:, 2] > -0.05)
    paint[(lies & (far > 0.2)) | foam] = "snow"
    for kind in KINDS:
        mine = f[paint == kind]
        if len(mine):
            used, mine = np.unique(mine, return_inverse=True)
            w.stones.setdefault(kind, []).append((v[used], mine.reshape(-1, 3), dark[used], edge[used], np.zeros(len(used))))
    for middle, size in r.boxes(18.0):
        w.solid.append({"shape": "Block", "size": [round(float(s), 2) for s in size], "frame": Matrix.Translation(middle.tolist())})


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


own(snow_cabin, snow_cat, falls=(snow_dish,))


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
