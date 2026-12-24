"""The modeled pieces of the yard in the middle of the hangar (docs/maps/yard-look.md): the fronts of the bays with their guard
towers, the ground, the road, the stage and the practice targets. They stand in front of the plain parts of giant_yard.luau.

`python yard_kit.py -- <folder>` writes a .glb for each piece, and yard_pieces.luau, which says where yard_look.luau puts them.

They are made of the same trim sheet and the same building blocks as the bays (bay.py), so yard and hangar look like one place.
A wall piece is written against its wall: x along it, y up and z out of it into the yard. What stands in the yard has its middle at 0.
"""

import math
import os
import random
import re
import sys

from bay import DOCK, GRAPHITE, HIGH, MACHINE, ORANGE, PLAN, RING, STEP, TURN, VENT, WALL, WHITE, WIDE, Mesh, add, export, tower, turned, unit, write_list
from bay import pieces as bay_pieces

YARD = RING + DOCK  # from the middle of the yard to the gates
FRONT = YARD * TURN  # half of the width of a bay there
TOP = 470  # the highest edge of a front
CAP = 452.5  # right over the plain roof of the bays
# Picked in Studio: under its sun, concrete as pale as in a render is almost white and hides the painted lines.
CONCRETE, WORN, ASPHALT, PLAZA = "#8a857c", "#827d74", "#43494e", "#70757a"
ROAD = tuple(map(float, re.search(r"^Plan\.ROAD, Plan\.ROAD_END = (\d+), (\d+)$", PLAN, re.M).groups()))
# The stage: how far it is from the middle to each of its eight sides, and how high its deck is.
STAGE, DECK = map(float, re.search(r"^Plan\.STAGE, Plan\.STAGE_HIGH = (\d+), (\d+)$", PLAN, re.M).groups())
# A mech's feet stand on the plain floor at 0, so what lies on it stays under a stud. What lies higher covers what lies lower, and the
# steps are large enough not to flicker from the far side of the yard.
GROUND, RINGS, PAINT, MARK = 0.1, 0.5, 0.65, 0.8
SCREEN = (520, 292, 392)  # width, height, and the height of its middle


def both(m, side):
    """The same thing on both sides of x 0. `side` gets the mesh and -1 or 1."""
    for s in (-1, 1):
        side(m, s)


def railing(m, x0, x1, y, z, high=9, step=16, rows=("plain orange", "plain graphite")):
    """A railing along x."""
    for t in (0.45, 0.72, 1):
        m.tube([(x0, y + high * t, z), (x1, y + high * t, z)], 0.55, rows[0], 6, caps=False)
    count = max(round((x1 - x0) / step), 1)
    for k in range(count + 1):
        m.block((x0 + (x1 - x0) * k / count, y + high / 2, z), (1.3, high, 1.3), rows[1], 0.2, skip="topbottom")


def wire(m, x0, x1, y, z):
    """The top of a prison wall: posts that lean inwards with three wires."""
    count = max(round((x1 - x0) / 42), 1)
    lean = lambda t: (y + 24 * t, z + 9 * t)
    for k in range(count + 1):
        x = x0 + (x1 - x0) * k / count
        m.tube([(x, y - 3, z), (x, y + 8, z), (x, y + 24, z + 9)], 1, "plain graphite", 6)
    for t in (0.45, 0.72, 1):
        a, b = lean(t)
        m.tube([(x0, a, b), (x1, a, b)], 0.45, "steel", 5, caps=False)


def flood(m, middle, wide, rows, tilt=28, lamp=11):
    """A rack of floodlights that leans down to the ground."""
    q = math.radians(tilt)
    lean = lambda v: (v[0], v[1] * math.cos(q) - v[2] * math.sin(q), v[1] * math.sin(q) + v[2] * math.cos(q))
    at = lambda x, y, z: add(middle, lean((x, y, z)))
    pitch = lamp * 2.7
    high = rows * pitch
    m.block(at(0, 0, 0), (wide, high + 6, 6), {"front": "beam", "back": "graphite", "all": "plain graphite"}, 1.4, lean)
    for side in (-1, 1):
        m.block(at(side * (wide / 2 + 2), 0, 2), (6, high + 12, 14), "plain orange", 1.4, lean)
    m.block(at(0, high / 2 + 5, 6), (wide, 3, 20), "plain graphite", 0.8, lean)
    count = int((wide - 8) // pitch)
    for i in range(rows):
        for k in range(count):
            x, y = (k - (count - 1) / 2) * (wide - 8) / count, (i - (rows - 1) / 2) * pitch
            m.drum(at(x, y, 3), at(x, y, 12), lamp, "plain graphite", 16, "warm")
    return at


# ---- the front of a bay


def gate_front():
    """What the yard sees of one bay, from pier to pier: the frame of its gate and the armor beside it. Its middle is the middle of the
    gate."""
    m = Mesh("YardGate")
    far, half = FRONT + 3, WIDE / 2

    def side(m, s):
        # The frame: a deep white jamb with a dark channel, orange clamps and a strip of light on the edge of the way.
        outline = [(0, -16), (0, 30), (9, 44), (32, 44), (44, 30), (44, 0)]
        rows = ["hazard", "steel", "plain white", "beam", "graphite", None]
        if s < 0:
            outline, rows = outline[::-1], rows[-2::-1] + [None]
        m.sweep([(-s * p, q) for p, q in outline], (s * half, 0, 0), (0, 1, 0), 372, (-1, 0, 0), (0, 0, 1), rows, caps=False)
        for k in range(6):
            m.plate(s * (half + 20.5) - 5, 62 + k * 52, 10, 38, 44, 1.6, face="cool", bevel=0.4)
            if k:
                m.block((s * (half + 21), 55 + k * 52, 40), (34, 9, 12), "plain orange", 1.2)
        m.block((s * (half + 26), 27, 28), (62, 54, 60), "plain orange", 5)
        m.plate(s * (half + 26) - 26, 6, 52, 13, 58, 1, face="hazard", bevel=0.3)
        m.slab((s * (half + 26), 34, 58), (1, 0, 0), (0, 1, 0), 48, 18, 1, side="plain orange", bevel=0.3, cell=ORANGE[3])
        for t in (-1, 1):
            m.slab((s * (half + 26) + t * 31, 27, 28), (0, 0, -t), (0, 1, 0), 48, 24, 1, side="plain orange", bevel=0.3, cell=ORANGE[1])
        # The armor beside it, up to the pier.
        x0, w = (half + 44, far - half - 44) if s > 0 else (-far, far - half - 44)
        m.plate(x0, 0, w, 440, 0, 1.6, face="plain graphite", bevel=0.1)
        m.sweep([(0, 0), (26, 0), (26, 8), (20, 14), (18, 40), (23, 45), (23, 51), (0, 51)], (x0 + w, 0, 0), (-1, 0, 0), w, (0, 0, 1), (0, 1, 0), [None, "dark", "plain graphite", "graphite", "plain graphite", "hazard", "grate", None], caps=False)
        m.packed(x0, 53, w, 74, GRAPHITE, (4, 8))
        m.sweep([(0, 129), (15, 129), (17, 132), (17, 141), (15, 144), (0, 144)], (x0 + w, 0, 0), (-1, 0, 0), w, (0, 0, 1), (0, 1, 0), ["dark", "steel", "pipes", "steel", "plain graphite", None], caps=False)
        m.packed(x0, 146, w, 96, WHITE, (6, 10))
        m.packed(x0, 244, w, 26, VENT[:1] + GRAPHITE, (3, 5))
        m.packed(x0, 272, w, 86, WHITE[1:], (6, 10))
        m.plate(x0, 360, w, 30, 1.6, 2, face="cell", bevel=0.4, scale=2)
        m.tube([(x0, 375, 13), (x0 + w, 375, 13)], 8, "plain white", 14, caps=False)

    both(m, side)
    return m


def gate_over():
    """What hangs over the gate: a beam with a sign for the bay's number, a walkway for the guards on top, and wire over that. The game
    hides it for a pilot whose mech is so tall that this comes between the two."""
    m = Mesh("YardGateOver")
    far, half = FRONT + 3, WIDE / 2
    for s in (-1, 1):
        # A round beacon beside the sign.
        m.drum((s * 128, 410, 40), (s * 128, 410, 49), 15, "plain graphite", 24, "plain orange")
        m.drum((s * 128, 410, 49), (s * 128, 410, 53), 10, "plain graphite", 20, "warm")
    # The beam over the gate, with a lamp under its lip and the sign for the number in its middle.
    m.sweep([(-16, 350), (44, 350), (50, 357), (50, 376), (40, 384), (40, 436), (-16, 436)], (far, 0, 0), (-1, 0, 0), 2 * far, (0, 0, 1), (0, 1, 0), ["plain graphite", "steel", "beam", "plain graphite", "graphite", "plain graphite", None], caps=False)
    m.plate(-half + 6, 349, WIDE - 12, 5, 50, 1.2, face="warm", bevel=0.3)
    m.packed(-half + 2, 386, 58, 48, GRAPHITE, (4, 7), z=40)
    m.packed(half - 60, 386, 58, 48, GRAPHITE, (4, 7), z=40)
    m.block((0, 412, 46), (206, 84, 26), {"front": "plain graphite", "left": "beam", "right": "beam", "top": "beam", "bottom": "warm", "all": "plain graphite"}, 3)
    m.block((0, 458, 50), (222, 9, 40), {"front": "beam", "bottom": "cool", "all": "plain graphite"}, 1.6)
    for s in (-1, 1):
        m.block((s * 98, 412, 60), (7, 72, 4), "cool", 0.8)
        m.block((s * 107, 412, 50), (9, 92, 34), "plain orange", 1.6)
    # The walkway of the guards.
    m.block((0, 440, 14), (2 * far, 7, 60), {"top": "grate", "front": "hazard", "bottom": "plain graphite", "all": "beam"}, 0.8, skip="leftright")
    for s in (-1, 1):
        a, b = sorted((s * 112, s * far))
        railing(m, a, b, 443, 42)
    m.sweep([(0, 443), (4, 443), (4, TOP), (0, TOP)], (far, 0, -14), (-1, 0, 0), 2 * far, (0, 0, 1), (0, 1, 0), [None, "graphite", "plain graphite", None], caps=False)
    wire(m, -far, far, TOP, -12)
    return m


def guard_tower():
    """A guard tower on the pier between two bays: a tapered shaft, a cabin with windows all around that hangs over the yard, two
    searchlights, loudspeakers and a mast."""
    m = Mesh("YardTower")
    m.sweep([(-52, -20), (52, -20), (46, 34), (26, 62), (-26, 62), (-46, 34)], (0, 0, 0), (0, 1, 0), 452, (-1, 0, 0), (0, 0, 1), [None, "graphite", "graphite", "plain white", "graphite", "graphite"], caps=False)
    m.block((0, 30, 30), (112, 60, 84), {"front": "graphite", "left": "graphite", "right": "graphite", "all": "plain graphite"}, 5)
    m.plate(-44, 8, 88, 15, 72, 1.2, face="hazard", bevel=0.3)
    m.plate(-14, 24, 28, 32, 72, 2, face="plain orange", bevel=1.2, cut=4)
    # Its front: plates between bands, with a strip of light down the middle.
    for k, y in enumerate((64, 190, 316)):
        m.packed(-25, y, 50, 112, WHITE, (3, 6), z=62)
        m.plate(-4, y + 5, 8, 102, 68, 1.6, face="cool", bevel=0.4)
        m.block((0, y + 119, 38), (100, 11, 62), "plain orange" if k == 0 else {"front": "beam", "left": "beam", "right": "beam", "all": "plain graphite"}, 1.8)
    for s in (-1, 1):
        m.tube([(s * 42, 60, 46), (s * 42, 250, 46), (s * 42, 438, 46)], 4.4, "plain white" if s > 0 else "plain orange", 12, collar=70)
    # The cabin.
    for s in (-1, 1):
        for z in (28, 78):
            q = 1 if z > 50 else 0
            m.sweep([(-4, 0), (4, 0), (4, 6), (-4, 6)], (s * 40, 420, 34 + 24 * q), unit((s * 0.25, 1, 0.9 * q)), 44, (-1, 0, 0), (0, 0, 1), ["beam"] * 4)
    m.block((0, 460, 42), (136, 12, 128), {"top": "grate", "bottom": "plain graphite", "all": "hazard"}, 2)
    m.block((0, 478, 38), (104, 26, 92), {"front": "white", "left": "white", "right": "white", "back": "white", "all": "plain white"}, 4)
    m.block((0, 506, 38), (96, 32, 84), {"all": "dark"}, 1)
    m.block((0, 528, 38), (124, 14, 112), {"front": "graphite", "left": "graphite", "right": "graphite", "back": "graphite", "bottom": "plain graphite", "all": "plain graphite"}, 5)
    m.block((0, 540, 30), (70, 14, 60), {"all": "vent", "top": "plain graphite"}, 3)
    for x in (-48, -16, 16, 48):
        m.block((x, 506, 80.5), (4, 32, 3), "plain white", 0.6)
    for s in (-1, 1):
        for z in (-4, 24, 52, 80):
            m.block((s * 48.5, 506, z), (3, 32, 4), "plain white", 0.6)
    for x in (-34, 34):
        m.block((x, 520.5, 88), (44, 2, 5), "warm", 0.4)
        m.block((x, 453.4, 84), (30, 2, 12), {"bottom": "warm", "all": "plain orange"}, 0.5)
    railing(m, -66, 66, 466, 103, 10, 22)
    for s in (-1, 1):
        for t in (0.45, 0.72, 1):
            m.tube([(s * 66, 466 + 10 * t, 103), (s * 66, 466 + 10 * t, -18)], 0.55, "plain orange", 6, caps=False)
        # A searchlight on each corner, turned to the yard.
        a, b = (s * 56, 548, 78), (s * 66, 541, 108)
        m.block((s * 52, 538, 72), (16, 8, 16), "plain graphite", 1.4)
        m.drum(a, b, 13, "white", 24, "plain graphite", 0.1)
        d = unit(add(b, a, -1))
        m.drum(b, add(b, d, 1.4), 11, "steel", 24, "cool")
        # Loudspeakers under the cabin.
        m.block((s * 58, 440, 84), (24, 20, 20), {"front": "vent", "all": "plain orange"}, 2)
    # The mast.
    m.drum((0, 546, 20), (0, 556, 20), 12, "plain orange", 20)
    m.tube([(0, 550, 20), (0, 664, 20)], 2.6, "plain white", 10)
    for y, w in ((590, 42), (616, 30), (640, 18)):
        m.block((0, y, 20), (w, 2.6, 2.6), "plain graphite", 0.5)
        for s in (-1, 1):
            m.block((s * w / 2, y + 5, 20), (1.6, 14, 1.6), "plain graphite", 0.3)
    m.drum((0, 662, 20), (0, 670, 20), 4, "plain orange", 14, "warm")
    return m


def cabin_glass():
    """The windows of a guard tower, lit from inside."""
    m = Mesh("YardTowerGlass", "screens")
    box = [(0, 0.27), (0.62, 0.27), (0.62, 0.495), (0, 0.495)]
    m.quad((0, 506, 80.4), (1, 0, 0), (0, 1, 0), 96, 32, box)
    for s in (-1, 1):
        m.quad((s * 48.4, 506, 38), (0, 0, -s), (0, 1, 0), 84, 32, box)
    return m


def light_mast():
    """The pier between two other bays: a buttress with pipes, and a steel mast with floodlights over the wall."""
    m = Mesh("YardMast")
    m.sweep([(-44, -20), (44, -20), (38, 28), (22, 46), (-22, 46), (-38, 28)], (0, 0, 0), (0, 1, 0), 446, (-1, 0, 0), (0, 0, 1), [None, "graphite", "graphite", "graphite", "graphite", "graphite"], caps=False)
    m.block((0, 26, 24), (96, 52, 66), {"front": "graphite", "left": "graphite", "right": "graphite", "all": "plain graphite"}, 5)
    m.plate(-38, 7, 76, 13, 57, 1.2, face="hazard", bevel=0.3)
    for x, r, row in ((-14, 7, "plain white"), (3, 5, "plain orange"), (16, 5, "plain white")):
        m.tube([(x, 50, 52), (x, 250, 52), (x, 440, 52)], r, row, 14, collar=66)
    for y in (96, 214, 332):
        m.block((0, y, 34), (86, 13, 52), {"front": "beam", "left": "beam", "right": "beam", "all": "plain graphite"}, 1.8)
    m.block((0, 398, 40), (70, 60, 40), {"front": "vent", "left": "graphite", "right": "graphite", "all": "plain graphite"}, 3)
    m.block((0, 446, 18), (104, 14, 86), {"top": "grate", "front": "hazard", "all": "beam"}, 2)
    # The mast: two posts with a zigzag of braces, and the rack.
    for s in (-1, 1):
        m.block((s * 24, 545, 6), (8, 190, 12), {"front": "beam", "back": "beam", "left": "beam", "right": "beam", "all": "plain graphite"}, 1)
    for k in range(5):
        y = 462 + k * 32
        m.block((0, y, 6), (44, 4, 8), "plain graphite", 0.6)
        m.slab((0, y + 16, 5), unit((1, (0.74 if k % 2 else -0.74), 0)), unit((-(0.74 if k % 2 else -0.74), 1, 0)), 52, 3.6, 3, "plain graphite", bevel=0.4, back=True)
    m.block((0, 632, 8), (66, 14, 20), "plain orange", 2)
    flood(m, (0, 664, 24), 196, 3)
    for s in (-1, 1):
        m.tube([(s * 24, 636, 8), (s * 40, 664, 14)], 3, "plain graphite", 8)
    return m


def roof_top():
    """The roof of a bay from above, for mechs that fly over it: plates, two bands of lit skylights, vents and ducts. Its middle is that
    of the gate, and z goes to the back of the bay."""
    m = Mesh("YardRoof")
    long = WALL - RING
    half = lambda z: (YARD + z) * TURN
    lay = lambda x, z, wide, deep, y, thick, **more: m.slab((x, y, z), (1, 0, 0), (0, 0, -1), wide, deep, thick, **more)
    m.face([(-half(-16), CAP, -16), (half(-16), CAP, -16), (half(long), CAP, long), (-half(long), CAP, long)], m.row_uv("plain graphite", 100, 100), [(0, 1, 0)] * 4)
    for k in range(8):
        z = 70 + k * 160
        w = half(z) * 2
        m.block((0, CAP + 5, z - 74), (w, 12, 14), {"top": "beam", "front": "beam", "back": "beam", "all": "plain graphite"}, 1.6, skip="leftright")
        for s in (-1, 1):
            lay(s * w * 0.42, z, w * 0.15, 130, CAP, 5, face="plain white", bevel=1.4)
            # A band of skylights over the hall.
            for i in range(3):
                lay(s * w * 0.21, z - 44 + i * 44, w * 0.2, 34, CAP, 6, face="cool", bevel=1.6)
        lay(0, z, w * 0.17, 130, CAP, 9, face="plain graphite", bevel=2, cut=8)
        if k % 2:
            for x in (-30, 30):
                m.drum((x, CAP + 8, z), (x, CAP + 22, z), 24, "plain white", 28, "dark")
                for i in range(3):
                    q = math.pi * i / 3
                    m.slab((x, CAP + 21.6, z), (math.cos(q), 0, math.sin(q)), (math.sin(q), 0, -math.cos(q)), 42, 4, 1, "plain graphite", bevel=0.2)
        else:
            m.block((0, CAP + 20, z), (88, 26, 74), {"left": "vent", "right": "vent", "front": "vent", "back": "vent", "all": "plain white"}, 4)
    for s in (-1, 1):
        m.sweep([(-9, CAP), (9, CAP), (9, CAP + 16), (4, CAP + 22), (-4, CAP + 22), (-9, CAP + 16)], (s * half(0) * 0.62, 0, 0), unit((s * TURN * 0.62, 0, 1)), long * 1.002, (1, 0, 0), (0, 1, 0), [None, "plain orange", "plain orange", "plain orange", "plain orange", "plain orange"], caps=False)
    return m


# ---- the ground


def ground(name, near, far, tint, turn=512):
    """The ground of one bay between two distances from the middle of the yard. Its picture is `turn` studs wide."""
    m = Mesh(name, "yard")
    m.tint = tint
    count = max(round((far - near) / 520), 1)
    for k in range(count):
        a, b = (near + (far - near) * t / count for t in (k, k + 1))
        c = [(-b * TURN, -b), (b * TURN, -b), (a * TURN, -a), (-a * TURN, -a)]
        m.face([(x, GROUND, z) for x, z in c], [(x / turn, -z / turn) for x, z in c], [(0, 1, 0)] * 4)
    return m


def line(m, x, z, wide, deep, row, y=PAINT):
    """A painted line, `z` from the middle of the yard."""
    c = [(x - wide / 2, z - deep / 2), (x + wide / 2, z - deep / 2), (x + wide / 2, z + deep / 2), (x - wide / 2, z + deep / 2)]
    m.face([(a, y, -b) for a, b in c], m.row_uv(row, 4, 1.4), [(0, 1, 0)] * 4)


def arc(m, r, thick, row):
    """The part of a painted ring around the yard that lies in front of one bay."""
    a, b = r - thick / 2, r + thick / 2
    c = [(-b * TURN, b), (b * TURN, b), (a * TURN, a), (-a * TURN, a)]
    m.face([(x, RINGS, -z) for x, z in c], m.row_uv(row, 4, 1.4), [(0, 1, 0)] * 4)


def paint_lane():
    """The lines in front of one gate, as on an airfield: a yellow line leads to the road, four yellow lines across say where a mech
    leaves its bay, and two white lines ring the yard."""
    m = Mesh("YardPaintLane")
    m.tint = MACHINE
    line(m, 0, (YARD - 120 + ROAD[1] + 60) / 2, 7, YARD - 180 - ROAD[1], "plain orange")
    for s in (-1, 1):
        for k in range(14):
            line(m, s * 13, YARD - 190 - k * 40, 3, 22, "plain orange")
        # The lane keeps the width of the gate for a while.
        line(m, s * 180, YARD - 330, 6, 560, "plain white")
        for k in range(9):
            line(m, s * 180, YARD - 680 - k * 90, 6, 46, "plain white")
    # The line where a mech leaves its bay: two unbroken and two broken lines.
    for z in (70, 84):
        line(m, 0, YARD - z, 360, 7, "plain orange")
    for z in (98, 112):
        for k in range(9):
            line(m, (k - 4) * 40, YARD - z, 24, 7, "plain orange")
    arc(m, ROAD[1] + 330, 7, "plain white")
    arc(m, YARD - 640, 7, "plain white")
    return m


def paint_road():
    """The lines of the road in front of one bay: white edges and two yellow dashes down the middle."""
    m = Mesh("YardPaintRoad")
    m.tint = MACHINE
    for r in (ROAD[0] + 32, ROAD[1] - 32):
        arc(m, r, 8, "plain white")
    dash = Mesh("Dash")
    line(dash, 0, sum(ROAD) / 2, 54, 10, "plain orange")
    for s in (-1, 1):
        m.take(dash, {"at": (0, 0, 0), "turn": s * STEP / 4})
    return m


def drain(r, name):
    """A trench with a grating across one bay, at `r` from the middle."""
    m = Mesh(name)
    w = r * TURN
    m.sweep([(-13, 0), (-13, 0.4), (-9, 0.5), (9, 0.5), (13, 0.4), (13, 0)][::-1], (-w, 0, -r), (1, 0, 0), 2 * w, (0, 0, -1), (0, 1, 0), [None, "steel", "grate", "steel", None, None], caps=False, u0=0.0)
    return m


def curb(r, name):
    """The edge of the road: a flat strip of yellow and black with lamps in it."""
    m = Mesh(name)
    w = r * TURN + 0.5
    m.sweep([(-18, 0), (18, 0), (16, 0.6), (-16, 0.6)], (-w, 0, -r), (1, 0, 0), 2 * w, (0, 0, -1), (0, 1, 0), [None, "steel", "hazard", "steel"], caps=False, u0=0.0)
    for k in (-1, 0, 1):
        m.slab((k * w * 0.62, 0.6, -r), (1, 0, 0), (0, 0, -1), 26, 7, 0.3, "cool", bevel=0.1)
    return m


# ---- the stage


def stage_deck():
    """One of the eight sides of the stage: a battered wall of armor with vents, light under its edge, a railing and the deck of plates."""
    m = Mesh("StageDeck")
    w = 2 * STAGE * math.tan(math.pi / 8)
    m.sweep([(0, 0), (34, 0), (34, 9), (24, 18), (14, 44), (20, 50), (20, DECK), (0, DECK)], (w / 2, 0, STAGE - 20), (-1, 0, 0), w, (0, 0, 1), (0, 1, 0), [None, "dark", "hazard", "graphite", "warm", "beam", "plain white", None], caps=False)
    for k in range(5):
        x = (k - 2) * w / 5
        m.block((x, 30, STAGE - 2), (w / 5 - 16, 24, 12), {"front": "vent" if k % 2 else "white", "all": "plain graphite"}, 1.6)
    for s in (-1, 1):
        m.block((s * w / 2, 31, STAGE - 4), (26, 62, 44), "plain orange", 4)
        m.plate(s * w / 2 - 4, 14, 8, 42, STAGE + 18, 1.4, face="cool", bevel=0.4)
    railing(m, -w / 2 + 14, w / 2 - 14, DECK, STAGE - 5, 6, 12)
    # The deck, a wedge to the middle: bands of plates.
    t = math.tan(math.pi / 8)
    for a, b, row in ((STAGE - 12, 262, "plain graphite"), (262, 254, "warm"), (254, 176, "plain white"), (176, 168, "cool"), (168, 1, "plain graphite")):
        c = [(-a * t, a), (a * t, a), (b * t, b), (-b * t, b)]
        m.face([(x, DECK + 0.2, z) for x, z in c], m.row_uv(row, 2 * a * t, 1.6 if row in ("warm", "cool") else 8), [(0, 1, 0)] * 4)
    for k in range(3):
        x = (k - 1) * 82
        m.slab((x, DECK + 0.2, 286), (1, 0, 0), (0, 0, -1), 76, 36, 0.4, cell=GRAPHITE[k + 1], bevel=0.1)
        m.slab((x * 0.72, DECK + 0.2, 215), (1, 0, 0), (0, 0, -1), 54, 60, 0.4, cell=WHITE[k], bevel=0.1)
    return m


def stage_tower():
    """A corner of the steel that carries the screens: the white posts of the bays' lift, with hoses and a stack of loudspeakers. It
    stands on the deck and goes up into the screens."""
    m = Mesh("StageTower")
    high = 172
    tower(m, high, 24, foot=True)
    for k in range(5):
        lean = turned(x=-4 - k * 5)
        m.block((0, high - 26 - k * 17, 40 - k * k * 0.9), (44, 15.6, 20), {"front": "vent", "left": "graphite", "right": "graphite", "all": "plain graphite"}, 1.4, lean)
    m.tube([(0, high - 6, 24), (0, high - 14, 38)], 2.4, "plain orange", 8)
    m.tube([(-9, 8, 14), (-9, high / 2, 14), (-9, high - 2, 14)], 3, "plain orange", 10, collar=60)
    m.tube([(9, 8, 14), (9, high / 2, 14), (9, high - 2, 14)], 2.4, "plain graphite", 10, collar=60)
    return m


def screen_wall():
    """One of the four sides around the screens, written against x and y with its screen left free: a frame of armor with cut corners,
    a band of light, a smaller strip for text below, and a crown of floodlights."""
    m = Mesh("StageScreen")
    w, h, y = SCREEN
    z = w / 2 + 6
    side = w / 2 + 34
    for s in (-1, 1):
        m.block((0, y + s * (h / 2 + 13), z), (w + 40, 26, 40), {"front": "graphite", "bottom": "warm" if s > 0 else "plain graphite", "all": "plain graphite"}, 4, lamps="middle")
        m.block((s * (w / 2 + 12), y, z), (24, h + 52, 44), {"front": "white", "left": "white", "right": "white", "all": "plain white"}, 5)
        m.block((s * (w / 2 + 12), y, z + 22), (7, h - 30, 4), "cool", 0.8)
        for t in (-1, 1):
            m.block((s * (w / 2 + 8), y + t * (h / 2 + 8), z + 6), (54, 50, 46), "plain orange", 8)
            m.slab((s * (w / 2 + 8), y + t * (h / 2 + 8), z + 29), (1, 0, 0), (0, 1, 0), 42, 21, 1, side="plain orange", bevel=0.3, cell=ORANGE[1])
            m.drum((s * (w / 2 + 8), y + t * (h / 2 + 8), z + 29), (s * (w / 2 + 8), y + t * (h / 2 + 8), z + 33), 9, "steel", 20, "plain graphite")
    # The strip below, tilted down to the pilots on the ground.
    m.block((0, y - h / 2 - 52, z - 12), (w - 40, 44, 26), {"all": "plain graphite", "bottom": "warm"}, 4, lamps="middle")
    for s in (-1, 1):
        m.block((s * (w / 2 - 14), y - h / 2 - 44, z - 14), (24, 70, 34), "plain orange", 4)
    # The crown.
    top = y + h / 2 + 26
    m.sweep([(-30, 0), (18, 0), (24, 8), (24, 22), (8, 34), (-30, 34)], (side, top, z), (-1, 0, 0), 2 * side, (0, 0, 1), (0, 1, 0), [None, "steel", "beam", "graphite", "plain graphite", None], caps=False)
    flood(m, (0, top + 76, z - 4), 330, 2, 24, 12)
    for x in (-120, 0, 120):
        m.block((x, top + 44, z - 12), (12, 40, 12), "plain graphite", 1)
    railing(m, -side, side, top + 34, z - 16, 9, 24)
    return m


def stage_roof():
    """What closes the block of screens above and below, with a mast and dishes on top."""
    m = Mesh("StageRoof")
    w, h, y = SCREEN
    top, low = y + h / 2 + 50, y - h / 2 - 26
    m.block((0, top, 0), (w + 20, 16, w + 20), {"top": "grate", "bottom": "plain graphite", "all": "beam"}, 2)
    m.block((0, low, 0), (w, 14, w), {"bottom": "cell", "top": "plain graphite", "all": "beam"}, 2)
    for s in (-1, 1):
        for t in (-1, 1):
            m.block((s * w / 4, low - 12, t * w / 4), (90, 12, 90), {"bottom": "warm", "all": "plain orange"}, 3)
    m.block((0, top + 26, 0), (150, 40, 150), {"left": "vent", "right": "vent", "front": "vent", "back": "vent", "all": "plain white"}, 8)
    m.tube([(0, top + 40, 0), (0, top + 230, 0)], 7, "plain white", 14)
    for k, r in ((90, 34), (140, 24), (180, 15)):
        m.drum((0, top + k, 0), (0, top + k + 6, 0), r, "plain orange" if k == 140 else "plain graphite", 24)
    m.drum((0, top + 226, 0), (0, top + 238, 0), 10, "plain orange", 16, "warm")
    for s in (-1, 1):
        m.drum((s * 130, top + 40, s * 60), (s * 146, top + 56, s * 76), 46, "plain white", 28, "white", 0.03)
        m.tube([(s * 120, top, s * 50), (s * 128, top + 40, s * 58)], 6, "plain graphite", 10)
    return m


# ---- practice


def target_base(m):
    """A sled that holds a target: skids, a housing and two rams."""
    m.block((0, 14, 0), (150, 24, 70), {"front": "graphite", "back": "graphite", "left": "graphite", "right": "graphite", "all": "plain graphite"}, 4)
    for s in (-1, 1):
        m.block((0, 5, s * 38), (190, 10, 18), {"all": "hazard", "top": "plain graphite"}, 3)
        m.block((s * 52, 60, -8), (14, 96, 26), {"front": "beam", "back": "beam", "left": "beam", "right": "beam", "all": "plain graphite"}, 2)
        m.block((s * 52, 26, 0), (30, 20, 50), "plain orange", 3)
        m.tube([(s * 34, 24, -28), (s * 34, 92, -10)], 5, "plain white", 12)
        m.tube([(s * 34, 60, -18), (s * 34, 118, -4)], 3, "steel", 10)
    for x in (-24, 24):
        m.plate(x - 14, 9, 28, 9, 35, 1, face="cool", bevel=0.3)


def target_round():
    """A round target on its sled, as large as the plain one behind it: 156 across with its middle 140 up. Five steps of thick steel, so
    hits have something to break."""
    m = Mesh("TargetRound")
    target_base(m)
    for s in (-1, 1):
        m.block((s * 50, 168, -6), (13, 126, 13), {"front": "beam", "left": "beam", "right": "beam", "all": "plain graphite"}, 1.4)
        m.block((s * 50, 228, -6), (17, 9, 17), "plain orange", 2)
    for y in (84, 200):
        m.block((0, y, -6), (112, 12, 9), "plain graphite", 1.4)
    for k, (r, row) in enumerate(((78, "graphite"), (70, "white"), (53, "orange"), (37, "white"), (20, "orange"))):
        m.drum((0, 140, -1 + 3 * k), (0, 140, 3 + 3 * k), r, "plain graphite", 48, f"plain {row}")
    for k in range(8):
        q = math.pi * (k + 0.5) / 4
        m.drum((74 * math.cos(q), 140 + 74 * math.sin(q), 3), (74 * math.cos(q), 140 + 74 * math.sin(q), 5.4), 3, "steel", 10, "steel")
    m.drum((0, 140, 15), (0, 140, 18), 7, "plain graphite", 20, "warm")
    return m


def target_spot():
    """The painted ground under a target mech: a white ring with four yellow corners around it."""
    m = Mesh("TargetSpot")
    m.tint = MACHINE
    steps = 48
    at = lambda r, k: (r * math.cos(2 * math.pi * k / steps), PAINT, r * math.sin(2 * math.pi * k / steps))
    for k in range(steps):
        m.face([at(84, k), at(84, k + 1), at(76, k + 1), at(76, k)], m.row_uv("plain white", 4, 1.4), [(0, 1, 0)] * 4)
    for s in (-1, 1):
        for t in (-1, 1):
            line(m, s * 86, t * 104, 36, 7, "plain orange")
            line(m, s * 100.5, t * 86, 7, 29, "plain orange")
    return m


def cover(name, wide, high, deep):
    """What a mech can hide behind: armor on all four sides, a plinth, a lit seam, a cap with a grating, clamps at the corners."""
    m = Mesh(name)
    for turn, long, far in ((0, wide, deep / 2), (90, deep, wide / 2), (180, wide, deep / 2), (270, deep, wide / 2)):
        side = Mesh(f"{name}{turn}")
        side.sweep([(0, 0), (13, 0), (13, 6), (8, 22), (0, 22)], (long / 2, 0, 0), (-1, 0, 0), long, (0, 0, 1), (0, 1, 0), [None, "dark", "hazard", "plain graphite", None], caps=False)
        side.packed(-long / 2, 23, long, high * 0.32, GRAPHITE, (3, 6))
        side.plate(-long / 2 + 2, high * 0.32 + 25, long - 4, 5, 0, 1.6, face="cool", bevel=0.3)
        side.packed(-long / 2, high * 0.32 + 32, long, high * 0.68 - 44, WHITE, (3, 6))
        q = math.radians(turn)
        m.take(side, {"at": (math.sin(q) * far, 0, math.cos(q) * far), "turn": turn})
    m.block((0, high - 5, 0), (wide + 14, 14, deep + 14), {"top": "grate", "bottom": "plain graphite", "all": "beam"}, 2)
    for x in (-1, 1):
        for z in (-1, 1):
            m.block((x * wide / 2, high / 2, z * deep / 2), (13, high - 10, 13), "plain orange", 2.4, skip="topbottom")
            m.block((x * wide / 2, high * 0.33 + 20, z * deep / 2), (19, 16, 19), {"all": "plain graphite"}, 2)
    return m


def loudspeaker():
    """A pole with four horns and a lamp, 120 high, for the voice of the show."""
    m = Mesh("YardSpeaker")
    m.block((0, 8, 0), (30, 16, 30), {"all": "hazard", "top": "plain graphite"}, 3)
    m.tube([(0, 12, 0), (0, 116, 0)], 3.6, "plain white", 12, collar=50)
    for k in range(4):
        q = math.pi / 2 * k + math.pi / 4
        d = (math.sin(q), 0, math.cos(q))
        a = (d[0] * 6, 104, d[2] * 6)
        m.drum(a, add(a, d, 7), 4, "plain graphite", 14)
        m.drum(add(a, d, 7), add(a, d, 20), 11, "plain orange", 20, "dark")
    m.drum((0, 116, 0), (0, 124, 0), 7, "plain graphite", 16, "warm")
    return m


def pieces():
    made = [gate_front(), gate_over(), guard_tower(), cabin_glass(), light_mast(), roof_top()]
    made += [ground("YardGroundA", ROAD[1], 2140, CONCRETE), ground("YardGroundB", 2140, YARD, WORN), ground("YardRoad", *ROAD, ASPHALT), ground("YardPlaza", 300, ROAD[0], PLAZA)]
    made += [paint_lane(), paint_road(), drain(1900, "YardDrainInner"), drain(2700, "YardDrainOuter"), curb(ROAD[0], "YardCurbInner"), curb(ROAD[1], "YardCurbOuter")]
    made += [stage_deck(), stage_tower(), screen_wall(), stage_roof(), target_round(), target_spot(), cover("CoverBlock", 130, 200, 60), cover("CoverWall", 40, 140, 160), loudspeaker()]
    return made


# ---- where everything goes


def layout():
    """Where each piece goes: in the axes of bay `first` and of every `every`th one after it, x along the ring, y up and z from the
    middle of the yard to that bay. `seam` is for what stands on the line between a bay and the next one. The rest is as in bay.py,
    and `over` says that the game may hide it for the pilot of a mech that is taller than the gate."""
    put = []

    def at(name, x, y, z, turn=0.0, first=1, every=1, **more):
        put.append({"piece": name, "first": first, "every": every, "at": (x, y, z), "turn": turn, **more})

    at("YardGate", 0, 0, YARD, 180)
    at("YardGateOver", 0, 0, YARD, 180, over=True)
    at("YardRoof", 0, 0, YARD, over=True)
    for k in (1, 2):
        s = 3 - 2 * k
        at(f"Mark#{k}", s * 33, 412, YARD - 59.6, 180, scale=0.82, over=True)
        at(f"Mark#{k}", s * 62, MARK, YARD - 420, 180, scale=2.2, flat=True)
    for name, first in (("YardTower", 1), ("YardTowerGlass", 1), ("YardMast", 2)):
        at(name, 0, 0, YARD, 180, first, 2, seam=True)
    for name in ("YardGroundA", "YardGroundB", "YardRoad", "YardPlaza", "YardPaintLane", "YardPaintRoad", "YardDrainInner", "YardDrainOuter", "YardCurbInner", "YardCurbOuter"):
        at(name, 0, 0, 0, 180)
    # The stage has eight sides, and its screens look at every eighth bay.
    at("StageDeck", 0, 0, 0, 0, 1, 4, shadow=True)
    at("StageScreen", 0, 0, 0, 0, 1, 8, shadow=True)
    at("StageTower", 0, DECK, 185, 0, 5, 8, shadow=True)
    at("StageRoof", 0, 0, 0, 0, 1, 32, shadow=True)
    at("MarkCrest", 0, DECK + 0.7, 0, 0, 1, 32, scale=1.4, flat=True)
    # A group of targets, as in giant_yard.luau. What stands in the middle of the painted ring is a real mech.
    group = {"first": 3, "every": 4, "seam": True}
    at("TargetRound", 0, 0, 1400, **group, shadow=True)
    at("TargetSpot", -180, 0, 1430, **group)
    # Read by a mech that comes out of its bay.
    at("MarkPractice", -180, MARK, 1560, 0, **group, flat=True)
    at("CoverBlock", 190, 0, 1470, math.degrees(0.2), **group, shadow=True)
    at("CoverWall", -330, 0, 1500, math.degrees(-0.3), **group, shadow=True)
    # Between the group and the road.
    at("YardSpeaker", 0, 0, 1235, **group, shadow=True)
    for x in (-90, -40, 40, 90):
        at("PropBarrier", x, 0, 1245, **group, shadow=True)
    # Rubber and scorch marks, more of them where mechs fight.
    pick = random.Random(4)
    for k in range(30):
        r = pick.uniform(*pick.choice(((1200, 2100), (420, 3050))))
        turn = math.radians(pick.uniform(0, 8 * STEP))
        at(pick.choice(("MarkScuff", "MarkTracks")), r * math.sin(turn), 0.7 + k * 0.003, r * math.cos(turn), pick.uniform(0, 360), 1, 8, scale=pick.uniform(2.2, 5), flat=True)
    return put


def placed():
    """Every mesh that the yard needs, once. Some of them come from the bays."""
    import yard_far

    names = {f"Mark{digit}" for digit in range(10)} | {item["piece"] for item in layout()}
    return {m.name: m for m in [*pieces(), *bay_pieces()] if m.name in names} | {m.name: m for m in yard_far.meshes()}


if __name__ == "__main__":
    import yard_far

    write_list("yard", placed(), {"Yard": layout(), "Far": yard_far.layout()})
    total = export(placed(), sys.argv[sys.argv.index("--") + 1])
    count = sum(len(range(item["first"], 33, item["every"])) * total.get(item["piece"], 2) for item in [*layout(), *yard_far.layout()])
    for name, triangles in total.items():
        print(f"{name:18} {triangles:6} triangles")
    print(len(total), "different meshes,", sum(len(range(i["first"], 33, i["every"])) for i in layout()), "pieces,", count, "triangles in the yard")
