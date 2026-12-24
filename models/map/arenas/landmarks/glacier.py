"""The Frozen Wave: a wall of blue ice eight mechs high that curls over like a breaking wave, above a research station that a mech
walked through. It follows the waves of blue ice on Antarctica's coast (https://www.snopes.com/fact-check/antarctic-wave/)."""

import math

import numpy as np

from nature import Landmark, Rock, smoothstep
from small import *


def wave(w):
    r = Rock((-330, -190, -40), (330, 230, 370), 3.0, seed=31)
    along = np.clip((r.x + 330) / 660, 0, 1)
    bend = 46 * np.sin(r.x / 210) + 24 * np.sin(r.x / 90 + 1)  # seen from above it winds
    top = 335 * smoothstep(-0.02, 0.42, along) * (1 - 0.72 * smoothstep(0.62, 1.02, along)) + 26 * np.sin(r.x / 47) * smoothstep(0.1, 0.4, along)
    y, high = r.y - bend, np.clip(r.z / np.maximum(top, 20), 0, 1)
    # The back rises evenly. The face is hollow and its lip hangs far over the station, towards -Y.
    back = 118 * (1 - high) ** 1.5 + 34 - 126 * smoothstep(0.45, 1.0, high)
    face = -34 * (1 - high) ** 2 + 62 * np.sin(np.clip(high, 0, 0.62) / 0.62 * math.pi) - 172 * smoothstep(0.52, 1.0, high)
    middle, half = (back + face) / 2, np.maximum((back - face) / 2, 13)
    r.d = np.maximum((np.abs(y - middle) - half) * 0.72, (r.z - top) * 0.6).astype(np.float32)
    # Icicles and a torn edge at the lip.
    lip = smoothstep(0.8, 1.0, high)
    r.d += lip * (r.noise.rough(r.x / 17, r.y / 60, r.z * 0, 2) - 0.42) * 24
    r.warp(120, 14)
    # Ribs that run up the face and over the lip, as wind and melting cut them.
    ribs = r.noise.rough(r.x / 26, r.y / 160, r.z / 240, 2)
    r.d += (np.abs(ribs - 0.5) * 2 - 0.3) * 15
    r.joints(85, 10, 0.0)
    r.wear(((60, 6.0), (18, 2.0)))
    w.stone(r, most=62000)


def cabin(w, frame, long=11.0, paint="red", crushed=False):
    """A station module on stilts, with a band of windows, a hatch and its ladder."""
    if crushed:
        frame = frame @ turn(7, "X") @ FLAT
    up = 0.4 if crushed else 2.6
    for x in (-long * 0.32, long * 0.32):
        for y in (-1.3, 1.3):
            w.bar("slate", "steel", frame @ Vector((x, y * 1.4, -0.6)), frame @ Vector((x, y, up + 0.4)), 0.34)
    body = frame @ move(0, 0, up + 1.7)
    w.box(paint, "calm", (long, 4.2, 1.9), body @ move(0, 0, 0.95), (0.95, 0.72), bare="b", cut=0.1)
    w.box(paint, "calm", (long, 4.2, 1.5), body @ move(0, 0, -0.75) @ turn(180, "X"), (0.95, 0.72), bare="b", cut=0.1)
    w.box("bone", "steel", (long * 1.004, 4.26, 0.24), body)
    for side in (-1, 1):
        for i in range(int(long / 2.2)):
            w.box("slate", "machine", (1.3, 0.12, 0.8), body @ move((i + 0.5) * 2.2 - long / 2 + 0.4, side * 1.98, 0.75) @ turn(side * 17, "X"))
    door(w, body @ move(long / 2 - 0.1, 0, -1.2), "slate", 1.1, 2.1)
    if not crushed:
        stair(w, "ochre", (long / 2 + 3.6, 0, 0), (long / 2 + 0.6, 0, up + 0.5), frame, 1.2)
        w.box("bone", "vents", (1.8, 1.6, 0.8), body @ move(-long * 0.26, 0, 2.2), bare="b")
        w.rod("slate", body @ Vector((long * 0.3, 0.6, 1.8)), body @ Vector((long * 0.3, 0.6, 5.4)), 0.14)


def snow_cat(w, frame, paint="orange", pressed=False):
    """A tracked snow truck of 6 m."""
    f = frame @ FLAT if pressed else frame
    for y in (-1.25, 1.25):
        w.box("slate", "machine", (5.4, 0.8, 1.1), f @ move(0, y, 0.6), (0.82, 1), cut=0.12)
    w.box(paint, "calm", (3.2, 2.2, 1.0), f @ move(-0.9, 0, 1.6), bare="b")
    w.box(paint, "calm", (1.9, 2.2, 1.9), f @ move(1.5, 0, 2.0), (0.8, 0.9), bare="b", cut=0.08)
    w.box("slate", "machine", (1.95, 2.24, 0.7), f @ move(1.5, 0, 2.3), (0.9, 0.95), bare="tb")
    w.box("ochre", "hazard", (0.3, 3.4, 1.0), f @ move(3.4, 0, 0.7) @ turn(-12, "Y"))


def dish(w, frame, wide=7.0, fallen=False):
    """An antenna dish on a round base, 8 m high. Mechs carry them away on their feet."""
    f = frame @ move(0, 0, 1.2) @ turn(74, "Y") if fallen else frame @ move(0, 0, 3.4)
    if not fallen:
        w.tube("bone", "calm", [(1.5, -0.6), (1.2, 3.4)], frame, 3, 5, caps="steel")
    w.box("slate", "machine", (1.6, 1.6, 1.4), f @ move(0, 0, 0.4), cut=0.1)
    bowl = f @ move(0, 0, 1.6) @ turn(38, "Y")
    rings = [(0.3, 0.0), (wide * 0.28, 0.35), (wide * 0.42, 0.95), (wide * 0.5, 1.6)]
    w.tube("bone", "calm", rings[::-1], bowl, 6, 4, inside=True)
    w.tube("bone", "steel", rings, bowl, 6, 4, inside=True)
    for k in range(3):
        a = k * 2.094
        w.rod("slate", bowl @ Vector((math.cos(a) * wide * 0.45, math.sin(a) * wide * 0.45, 1.4)), bowl @ Vector((0, 0, 3.4)), 0.12)
    w.box("ochre", "calm", (0.6, 0.6, 0.7), bowl @ move(0, 0, 3.5))


def station(w):
    pick = w.random
    # Two rows of cabins in the bay under the lip, a yard for the snow trucks and a field of antennas.
    for k, (x, y, t, long) in enumerate(((-150, -96, 8, 12), (-128, -112, 84, 10), (-108, -92, 4, 13), (-84, -104, 12, 11), (-60, -90, -6, 12), (-34, -104, 88, 10), (-12, -92, 3, 13), (14, -106, -10, 11), (40, -96, 6, 12))):
        cabin(w, w.at(x, y, t, long), long, ("red", "orange", "red", "teal")[k % 4], k in (2, 3, 6))
    for k in range(9):
        x, y = -150 + k * 22 + pick.uniform(-5, 5), -134 - (k % 3) * 9
        snow_cat(w, w.at(x, y, pick.uniform(0, 360), 6, True), ("orange", "red", "ochre")[k % 3], k in (3, 4, 7))
    for k in range(6):
        dish(w, w.at(72 + k * 17, -120 - (k % 2) * 22, pick.uniform(150, 260), 6), 7, k in (1, 4))
    for k, (x, y) in enumerate(((66, -84), (76, -80), (86, -86), (-168, -120), (-176, -112))):
        w.put("tall_tank", w.at(x, y, k * 50, 7) @ (FLAT if k in (1, 3) else Matrix()), ("bone", "ochre", "teal")[k % 3])
    for k in range(12):
        x, y = -170 + k * 9, -160 + (k % 2) * 4
        w.put("box", w.at(x, y, pick.uniform(-12, 12) + (90 if k % 5 == 2 else 0), 8, True), ("teal", "red", "ochre", "bone")[k % 4])
    mast(w, w.at(-100, -148, 30, 2), 26, "red")
    mast(w, w.at(56, -140, 200, 2), 24, "red", 112)
    for x, y in ((-90, -124), (0, -124), (60, -100), (-140, -146)):
        crates(w, w.at(x, y, 0, 3), 9, 8)
    w.tracks([(-230, -210, 0), (-110, -112, 0), (-40, -128, 0), (22, -100, 0), (100, -132, 0), (230, -170, 0)], 20, 11)
    w.tracks([(-60, -300, 0), (-46, -170, 0), (-96, -98, 0), (-110, -20, 0)], 20, 11)


def landmark():
    w = Landmark("FrozenWave", "glacier", 31)
    wave(w)
    station(w)
    return w
