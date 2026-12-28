"""The stops of the show beside the lifts: small groups of what people left on each map, so a player sees whose place it is as soon
as the lift is up. All of it are the small things that stand around the landmark, too, and a mech that runs through crushes them.

A fair, a mine or a harbor shows by a few large things with a purpose and what lies around them, as the market in SAND LAND and the
yard of stacked cars in Wreckfest 2 do. Their pictures are linked in docs/maps/arena-critique.md.
"""

import math
from importlib import import_module
from random import Random

import folders  # noqa: F401  so the landmarks are found
import numpy as np
from mathutils import Matrix

import tracks
from draw import Wreck, move, turn
from props import FLAT, MADE, made
from small import own

# For each map its stops, and each stop is a street that looks at the lift: what is tall stands behind, the houses stand wall to wall
# with their doors to the road, and in front of them is parked what is low. For each thing its name, its paint, and "flat" if a mech
# stepped on it or how many times as large it is. A second row of the same houses stands behind the first one (`quarter`): from a
# lift, one row looked like litter, and roofs behind roofs look like a town.
STOPS = {
    "dry_dock": (
        (
            (("quay_crane", "old_ochre", 0.66), ("tug", "old_orange")),
            (("cottage", "bone"), ("shop", "old_teal"), ("cottage2", "old_ochre"), ("cottage3", "bone")),
            (("boat", "old_teal"), ("boat", "old_orange", "flat"), ("truck", "bone")),
        ),
        (
            (("quay_crane", "old_orange", 0.66), ("hold", "old_teal")),
            (("house", "bone"), ("shop", "old_orange"), ("house", "old_teal"), ("cottage", "old_ochre", "flat")),
            (("tug", "old_ochre"), ("boat", "old_teal"), ("box", "old_ochre")),
        ),
    ),
    "glacier": (
        (
            (("snow_dish", "bone", 1.6), ("tall_tank", "ochre"), ("tall_tank", "teal"), ("snow_drift", "bone"), ("box", "ochre"), ("box", "teal")),
            (("snow_cabin", "red"), ("snow_cabin", "orange"), ("snow_cabin", "teal"), ("snow_drift", "bone"), ("snow_cabin", "ochre")),
            (("snow_cat", "orange"), ("snow_cat", "ochre"), ("snow_cat", "red", "flat"), ("box", "red"), ("snow_drift", "bone"), ("box", "ochre")),
        ),
        (
            (("mast", "red"), ("snow_dish", "orange"), ("snow_drift", "bone"), ("tall_tank", "bone"), ("box", "red")),
            (("snow_cabin", "teal"), ("snow_cabin", "red"), ("snow_cabin", "ochre", "flat"), ("snow_drift", "bone"), ("snow_cabin", "orange")),
            (("snow_cat", "red"), ("snow_cat", "orange"), ("truck", "teal"), ("box", "ochre"), ("snow_drift", "bone"), ("box", "teal")),
        ),
        # A camp that a mech walked through, so not every stop is the same one.
        (
            (("bent_mast", "red"), ("tall_tank", "ochre", "flat"), ("tall_tank", "bone", "flat")),
            (("snow_cabin", "orange", "flat"), ("snow_cabin", "teal"), ("snow_cabin", "red", "flat"), ("snow_cabin", "orange", "flat")),
            (("box", "teal"), ("snow_cat", "ochre", "flat"), ("box", "red"), ("box", "ochre"), ("truck", "orange")),
        ),
    ),
    "crevasse": (
        (  # the headworks of a shaft
            (("head_frame", "ochre"), ("conveyor", "ochre"), ("tall_tank", "bone")),
            (("cabin", "bone"), ("cottage", "ochre"), ("cabin", "bone", "flat"), ("cottage3", "bone")),
            (("dumper", "ochre"), ("dumper", "ochre", "flat")),
        ),
        (  # a row of miners' houses, half of it stamped flat
            (("mast", "red"), ("head_frame", "red"), ("tall_tank", "sage")),
            (("cottage", "red"), ("cottage2", "bone", "flat"), ("cottage3", "red"), ("cottage", "bone"), ("cottage2", "red", "flat")),
            (("truck", "bone"), ("wagon", "ochre"), ("wagon", "teal", "flat"), ("box", "red")),
        ),
        (  # where the ore train was loaded
            (("tall_tank", "bone"), ("bent_head_frame", "red"), ("tall_tank", "bone")),
            (("cabin", "teal"), ("cottage2", "bone"), ("cabin", "teal", "flat")),
            (("loco", "ochre"), ("wagon", "teal"), ("wagon", "teal"), ("wagon", "teal"), ("wagon", "teal", "flat"), ("wagon", "teal", "flat")),
        ),
        (  # the spoil yard
            (("broken_conveyor", "teal"), ("bent_head_frame", "ochre"), ("conveyor", "sage")),
            (("cabin", "sage"), ("cottage3", "sage", "flat"), ("cottage", "ochre")),
            (("dumper", "red"), ("dumper", "red", "flat"), ("wagon", "red")),
        ),
    ),
    "fairground": (
        (
            (("big_top", "red", 1.15), ("broken_wheel", "teal", 1.2), ("helter_skelter", "red", 1.2)),
            (("stall", "red", 1.55), ("stall", "bone", 1.55), ("stall", "teal", 1.55), ("carousel", "red", 1.4), ("stall", "ochre", 1.55), ("stall", "red", 1.55), ("stall", "teal", "flat")),
            (("fair_mast", "red", 1.25), ("caravan", "ochre", 1.35), ("truck", "teal"), ("caravan", "bone", 1.35)),
        ),
        (
            (("swing_ride", "teal", 0.62), ("big_top", "teal", 1.15), ("helter_skelter", "ochre", 1.15)),
            (("stall", "teal", 1.55), ("stall", "red", 1.55), ("stall", "ochre", 1.55), ("tent", "teal", 1.6), ("stall", "bone", 1.55), ("carousel", "ochre", 1.4), ("stall", "red", 1.55)),
            (("fair_mast", "teal", 1.25), ("caravan", "red", 1.35), ("caravan", "teal", "flat"), ("truck", "red")),
        ),
        (
            (("coaster_ride", "red"), ("broken_wheel", "red", 1.2), ("big_top", "red", 1.15)),
            (("stall", "ochre", 1.55), ("stall", "teal", 1.55), ("stall", "red", 1.55), ("carousel", "teal", 1.4), ("stall", "bone", 1.55), ("trodden_tent", "red"), ("stall", "teal", 1.55)),
            (("fair_mast", "red", 1.25), ("caravan", "ochre", 1.35), ("caravan", "bone", 1.35), ("sedan", "red")),
        ),
    ),
    "watch_hill": (
        (  # the farm at the mill
            (("windmill", "red"), ("barn", "slate")),
            (("cottage", "bone"), ("house", "sage"), ("cottage2", "bone"), ("cottage3", "slate", "flat"), ("cottage", "slate")),
            (("tractor", "red"), ("bale", "ochre"), ("bale", "ochre"), ("bale", "ochre"), ("drystone", "bone")),
        ),
        (
            (("observatory", "bone", 1.6), ("mast", "red")),
            (("house", "bone"), ("cottage", "slate"), ("house2", "sage"), ("cottage3", "bone")),
            (("drystone", "bone"), ("tractor", "ochre"), ("tractor", "red", "flat"), ("drystone", "bone")),
        ),
        (
            (("chapel_tower", "slate"), ("house", "slate")),
            (("cottage", "bone"), ("cottage2", "slate"), ("house2", "bone"), ("cottage3", "slate")),
            (("bale", "ochre"), ("drystone", "bone"), ("drystone", "bone")),
        ),
    ),
    "caldera": (
        (
            (("derrick", "red"), ("tall_tank", "rusted"), ("tall_tank", "old_sage")),
            (("shop", "old_sage"), ("cabin", "old_ochre"), ("cabin", "old_teal"), ("cottage3", "brick"), ("cottage", "old_slate", "flat"), ("cabin", "rusted")),
            (("truck", "red"), ("dumper", "old_ochre"), ("dumper", "old_teal", "flat")),
        ),
        (
            (("bent_derrick", "old_ochre"), ("derrick", "old_orange")),
            (("tall_tank", "rusted"), ("tall_tank", "old_teal"), ("cabin", "old_slate"), ("cabin", "old_ochre"), ("tall_tank", "brick", "flat"), ("cottage2", "old_sage", "flat")),
            (("truck", "old_ochre"), ("dumper", "red"), ("box", "rusted")),
        ),
        # Where the ore leaves: a crane over a short train, and no tanks.
        (
            (("mast_crane", "old_ochre"), ("transformer", "old_slate")),
            (("barn", "brick"), ("cabin", "old_slate"), ("cabin", "old_sage"), ("cottage", "brick", "flat"), ("cabin", "rusted")),
            (("engine", "rusted"), ("opencar", "brick")),
        ),
    ),
    "slag_works": (
        (
            (("tall_tank", "old_bone"), ("tall_tank", "old_sage"), ("pipe_rack", "rusted", 1.4)),
            (("pump_house", "old_teal"), ("acid_pump", "ochre"), ("acid_pump", "rusted"), ("pump_house", "old_bone"), ("cabin", "old_ochre")),
            (("pipe_stack", "rusted"), ("truck", "old_bone"), ("pipe_stack", "old_teal")),
        ),
        (
            (("derrick", "ochre"), ("tall_tank", "rusted")),
            (("house", "old_bone"), ("acid_pump", "rusted"), ("acid_pump", "ochre", "flat"), ("cottage2", "old_teal")),
            (("truck", "old_teal"), ("pipe_stack", "rusted"), ("box", "old_orange")),
        ),
        (  # the smelter: chimneys, an oven and the trains that carried the slag away
            (("stack_pipe", "rusted"), ("oven", "rusted"), ("stack_pipe", "old_slate")),
            (("engine", "old_ochre"), ("tankcar", "rusted")),
            (("dumper", "old_ochre"), ("transformer", "old_slate"), ("dumper", "rusted", "flat")),
        ),
        (  # the tank farm with its pipes
            (("silo", "old_bone"), ("tall_tank", "rusted"), ("silo", "old_sage")),
            (("pipes", "rusted"), ("cooler", "old_teal"), ("pipes", "old_bone"), ("pump", "ochre")),
            (("tankcar", "old_slate"), ("tankcar", "rusted"), ("truck", "old_ochre")),
        ),
        (  # the loading yard
            (("mast_crane", "ochre"), ("transformer", "old_slate")),
            (("barn", "brick"), ("transformer", "rusted"), ("cabin", "old_sage"), ("cooler", "old_bone")),
            (("engine", "rusted"), ("opencar", "old_slate"), ("opencar", "rusted", "flat")),
        ),
    ),
}  # fmt: skip
# In meters: between two things of a row, how wide the road between the houses and what is parked is, and how far its trodden ground
# reaches past everything.
GAP, STREET, YARD = 2.2, 9, 5
# The stalls of a fair stand close, along a narrow way: gaps of under 15 studs.
FAIR_GAP, FAIR_WAY = 0.8, 5
# A mech crushes what stands this close to the middle of its foot, in studs of the map. Its foot is 13 long.
UNDER_FOOT = 11
# How many towns of each trade a map has. All stand in the first view of some lift, and two alike in one view looked like toys.
TOWNS = 4


def extent(name):
    """From where to where a small thing reaches: left, front, right and back of its middle, in meters."""
    thing = MADE.setdefault(name, made(name))
    points = np.array([vertex for vertices, *_ in thing.meshes.values() for vertex in vertices]) / thing.base[0][0]
    return (*points[:, :2].min(0), *points[:, :2].max(0))


def quarter(houses):
    """The second row: the same houses in another order, each in the paint of another one, and none that a mech stepped on."""
    names, paints = [name for name, *_ in houses], [paint for _, paint, *_ in houses]
    return [(name, paint) for name, paint in zip(names[2:] + names[:2] + names[2:3], paints[1:] + paints[:2])]


def another(rows, random, is_short):
    """The same trade in another town: its things in another order and in each other's paints, and every second one is smaller."""
    behind, houses, parked = (random.sample(row, len(row)) for row in rows)
    paints = random.sample([paint for _, paint, *_ in houses], len(houses))
    houses = [(name, paint, *more) for (name, _, *more), paint in zip(houses, paints)]
    if is_short:
        behind, houses = behind[: max(1, len(behind) - 1)], houses[: max(3, len(houses) - 1)]
    return behind, houses, parked


def bent(placed, radius):
    """The same street in a bend, in meters. What people built follows the ground, and nothing else in an arena is dead straight."""
    out = []
    for name, at, paint in placed:
        x = at.translation.x
        out.append((name, move(0, radius) @ turn(math.degrees(x / radius)) @ move(-x, -radius) @ at, paint))
    return out


def street(rows, random, gap=GAP, road=STREET):
    """Where everything of a stop stands: its name, its frame in meters and its paint."""
    behind, houses, parked = rows
    placed, deep = [], 0
    for things, line in ((parked, -road), (houses, 0), (quarter(houses), None), (behind, None)):
        sizes = [more[0] if more and more[0] != "flat" else 1 for _, _, *more in things]
        ends = [[v * size for v in extent(name)] for (name, *_), size in zip(things, sizes)]
        long = sum(right - left for left, _, right, _ in ends) + gap * (len(things) - 1)
        x = -long / 2
        for (name, paint, *more), size, (left, front, right, back) in zip(things, sizes, ends):
            # What is parked ends at the road, the houses begin there, and what is tall stands behind the deepest one.
            y = line - back if things is parked else (deep + gap if line is None else line) - front
            frame = move(x - left, y) @ turn(random.uniform(-4, 4))
            if name in ("boat", "tug") and things is parked and not more:  # aground, so it lies on its side
                frame = frame @ turn(random.choice((-1, 1)) * random.uniform(9, 16), "X") @ move(0, 0, -0.4)
            placed.append((name, frame @ FLAT if more == ["flat"] else frame @ turn(0).Scale(size, 4), paint))
            x += right - left + gap
        if things is not parked:
            deep = max(at.translation.y + extent(name)[3] for name, at, _ in placed)
    return placed


def quay(placed, random):
    """A harbor's floor: a quay under the houses, with its edge along the road, and the boats below it. Some slabs broke away."""
    ends = [at.translation.x for _, at, _ in placed]
    deep = max(at.translation.y for _, at, _ in placed) + 3
    count = max(1, round((max(ends) - min(ends) + 6) / 8))
    first = (max(ends) + min(ends)) / 2 - (count - 1) * 4
    tiles = []
    for i in range(count):
        x = first + i * 8
        tiles.append(("quay_edge", move(x, -STREET + 1.6), "slate"))
        rows = math.ceil((deep + STREET - 2.2) / 6)
        for j in range(rows):
            if j == rows - 1 and random.random() < 0.4:
                continue
            tiles.append(("quay", move(x, -STREET + 5.2 + j * 6), "slate"))
    return tiles


def harbor(placed, random, number):
    """A harbor left to the sand, as a small dense town on its quay: four rows of houses with two lanes between them, mostly
    slate roofs, and a church on a square in the middle. Some houses are crushed or lean, and slabs of the quay sank under the
    drifts."""
    homes = ("house", "cottage", "shop")
    others = [thing for thing in placed if not thing[0].startswith(homes)]
    half = max(abs(frame.translation.x) for _, frame, _ in placed) + 4
    houses = []
    # For each row how far back it stands, and which way its doors look: two rows face each other across a lane.
    for row, (line, way) in enumerate(((0, 0), (19, 180), (29.5, 0), (48.5, 180))):
        things, long = [], 0.0
        while True:
            name = random.choice(("cottage",) * 5 + ("house3",) * 3 + ("cottage3",) * 2 + ("house", "cottage2"))
            size = random.uniform(0.78, 1.12)
            left, _, right, _ = (v * size for v in extent(name))
            if long + right - left > half * 2:
                break
            things.append((name, size, left, right))
            long += right - left + 1.3
        x = -long / 2
        for name, size, left, right in things:
            middle = x + (right - left) / 2
            x += right - left + 1.3
            if row in (1, 2) and abs(middle) < 15:  # the square around the church
                continue
            paint = random.choice(("bone",) * 6 + ("old_ochre", "old_teal"))
            frame = move(middle, line + random.uniform(-0.6, 0.6)) @ turn(way + random.uniform(-4, 4))
            houses.append((name, frame @ turn(0).Scale(size, 4), paint))
    houses.append(("church", move(3, 24.2) @ turn(random.uniform(-3, 3)) @ turn(0).Scale(0.95, 4), "bone"))
    # What is tall stands behind the last row.
    back = lambda n, f: move(0, 55 - extent(n)[1] - f.translation.y) @ f if f.translation.y > 10 else f
    placed = [(n, back(n, f), p) for n, f, p in others] + houses
    count = round(half * 2 / 8)
    for line in (9.5, 39):
        for i in range(count):
            x = -half + (i + 0.5) * half * 2 / count
            placed.append(("lane", move(x, line), "faded"))
            if i % 3 == 1:
                placed.append(("street_lamp", move(x, line + 3.6) @ turn(90), "slate"))
    out = []
    for name, frame, paint in placed:
        fate = random.random()
        if name.startswith(homes) and frame.to_scale()[2] > 0.5:
            if fate < 0.08:
                frame = frame @ FLAT
            elif fate < 0.16:
                frame = frame @ turn(random.choice((-1, 1)) * random.uniform(6, 11), "X") @ move(0, 0, -0.15)
        out.append((name, frame, paint))
    for name, frame, paint in quay(placed, random):
        if random.random() > 0.05:
            out.append((name, move(0, 0, -random.uniform(0, 0.3)) @ frame @ turn(random.uniform(-2, 2)), paint))
    return out


def walls(placed, random):
    """The dry stone walls of a village on the chalk hills, at its two sides and behind it, so it sits in a field of its own.
    Here and there a wall has a gap or fell down. One of its houses is a ruin, and two lean."""
    houses = [
        i
        for i, (name, frame, _) in enumerate(placed)
        if name.startswith(("house", "cottage")) and frame.to_scale()[2] > 0.5
    ]
    for number, i in enumerate(random.sample(houses, min(3, len(houses)))):
        name, frame, paint = placed[i]
        if number == 0:
            placed[i] = "ruin", frame, "bone"
        else:
            lean = random.choice((-1, 1)) * random.uniform(8, 14)
            placed[i] = name, frame @ move(0, 0, -0.4) @ turn(lean, "X"), paint
    ends = [at.translation.x for _, at, _ in placed]
    left, right = min(ends) - 3, max(ends) + 3
    front, back = -STREET, max(at.translation.y for _, at, _ in placed) + 4
    # No farther out than the village itself reaches, or fewer places would have room for a stop. So the corners stay open.
    far = max(math.hypot(*at.translation.xy) for _, at, _ in placed) + 1
    stones = []
    for start, end in (((left, front), (left, back)), ((left, back), (right, back)), ((right, back), (right, front))):
        count = max(1, round(math.dist(start, end) / 6))
        turned = math.degrees(math.atan2(end[1] - start[1], end[0] - start[0]))
        for i in range(count):
            x, y = (a + (b - a) * (i + 0.5) / count for a, b in zip(start, end))
            if math.hypot(x, y) <= far and random.random() < 0.92:
                frame = move(x, y) @ turn(turned + random.uniform(-4, 4))
                stones.append(("drystone", frame @ FLAT if random.random() < 0.1 else frame, "bone"))
    return stones


def midway(placed, random):
    """What makes a fair of a street: strings of lamps over it, and at its two ends tents and stalls that close it in."""
    # The stalls of the second row are as large as those of the first.
    placed[:] = [
        (name, at @ turn(0).Scale(1.3, 4) if name == "stall" and 0.9 < at.to_scale()[2] < 1.1 else at, paint)
        for name, at, paint in placed
    ]
    ends = [at.translation.x for name, at, _ in placed if name in ("stall", "carousel", "tent", "trodden_tent")]
    left, right = min(ends), max(ends)
    count = max(2, round((right - left) / 8))
    more = [
        (
            "garland",
            move(left + (right - left) * (i + 0.5) / count, -FAIR_WAY * 0.5 + 1.2 * (i % 2))
            @ turn(random.uniform(-6, 6)),
            paint,
        )
        for i, paint in zip(range(count), ("red", "ochre", "teal") * 4)
    ]
    for side, x in ((-1, left), (1, right)):
        quarter_turn = turn(-90 * side + random.uniform(-10, 10))  # its front looks into the fair
        more += [
            (
                "tent",
                move(x + side * 5, 8) @ turn(0).Scale(random.uniform(1.4, 1.8), 4),
                random.choice(("red", "teal")),
            ),
            ("stall", move(x + side * 4, -3) @ quarter_turn, random.choice(("red", "ochre", "teal"))),
            ("garland", move(x + side * 2, 2) @ turn(90), "ochre"),
        ]
    # What says old fair from a lift, around the street: two masts with flags, the great sign before the way in, a coaster
    # that half fell down behind, and tents far out, some of them flat.
    mid, back = (left + right) / 2, max(at.translation.y for _, at, _ in placed)
    lead, other = random.sample(("red", "teal", "ochre"), 2)
    more += [
        ("fair_mast", move(left - 8, 13), lead),
        ("fair_mast", move(right + 8, -2), other),
        ("fair_sign", move(mid + random.uniform(-8, 8), -FAIR_WAY - 27) @ turn(random.uniform(-12, 12)), lead),
        ("fallen_coaster", move(mid + random.uniform(-10, 10), back + 11) @ turn(random.uniform(-15, 15)), other),
    ]
    for i, (x, y) in enumerate(
        (
            (left - 15, -6),
            (left - 4, back + 5),
            (right + 4, back + 8),
            (right + 16, 12),
            (mid - 20, -FAIR_WAY - 26),
            (mid + 22, -FAIR_WAY - 27),
        )
    ):
        x, y = x + random.uniform(-3, 3), y + random.uniform(-3, 3)
        size = random.uniform(1.25, 1.75)
        kind = "trodden_tent" if i in (0, 4) else "tent"
        more.append((kind, move(x, y) @ turn(random.uniform(0, 360)) @ turn(0).Scale(size, 4), (lead, other)[i % 2]))
    for i in range(3):  # carts that were left
        at = move(mid + random.uniform(-30, 30), random.choice((-FAIR_WAY - 24, back + 3))) @ turn(
            random.uniform(0, 360)
        )
        more.append(("caravan", at @ FLAT if i == 2 else at, ("bone", "ochre", "red")[i]))
    # A second street in front of the first one: stalls that face each other under their lamps, and a fence with a gap
    # around the whole.
    near, far = -FAIR_WAY - 9, -FAIR_WAY - 16.5
    stalls = max(4, int((right - left) / 6.2))
    for i in range(stalls):
        x = left + (right - left) * (i + 0.5) / stalls
        for y, turned in ((near, 0), (far, 180)):
            at = move(x + random.uniform(-0.4, 0.4), y) @ turn(turned + random.uniform(-6, 6))
            fate = FLAT if random.random() < 0.15 else turn(0).Scale(random.uniform(1.35, 1.6), 4)
            more.append(("stall", at @ fate, ("red", "orange", "teal", "ochre")[(i * 3 + turned // 180) % 4]))
    for i in range(count):
        x = left + (right - left) * (i + 0.5) / count
        more.append(
            ("garland", move(x, (near + far) / 2) @ turn(random.uniform(-6, 6)), ("ochre", "red", "teal")[i % 3])
        )
    for x in (left - 9, right + 9):
        for y in (-FAIR_WAY - 16, -6, 6):
            if random.random() < 0.8:
                more.append(("fence", move(x, y) @ turn(90 + random.uniform(-10, 10)), "rusted"))
    # The floor of the fair is trodden dark, under both streets and the rows of stalls.
    deep = 8 - far
    columns, rows = max(2, round((right - left + 8) / 12)), max(2, round(deep / 12))
    floor = [
        (
            "fair_floor",
            move(left - 4 + (right - left + 8) * (i + 0.5) / columns, far - 1 + deep * (j + 0.5) / rows)
            @ move(0, 0, 0.012 * ((i + 2 * j) % 5))
            @ turn(random.uniform(0, 360))
            @ turn(0).Scale(1.4, 4),
            "rusted",
        )
        for i in range(columns)
        for j in range(rows)
    ]
    return more + floor


def weathered(placed, random):
    """A station that the winter and the fights had their way with: nothing stands in a neat row. Each thing is moved and turned
    a little, and some are gone, snowed in up to their windows, tipped over or burnt out."""
    out = []
    # All but the red of the huts is faded, and the camp stands close: far apart in bright paints, it looked like confetti.
    faded = {"orange": "old_orange", "ochre": "old_ochre", "teal": "old_teal"}
    for name, at, paint in placed:
        at, paint = at.copy(), faded.get(paint, paint)
        at.translation.x *= 0.92
        at.translation.y *= 0.66
        fate = random.random()
        if fate < 0.12:
            continue
        at = move(random.uniform(-0.6, 0.6), random.uniform(-1.2, 1.2)) @ at @ turn(random.uniform(-16, 16))
        if fate < 0.34:  # snowed in, deeper at one end
            low = 1.9 if name == "snow_cabin" else 0.9
            at = move(0, 0, -low * random.uniform(0.7, 1.2)) @ at @ turn(random.uniform(-9, 9), "Y")
        elif fate < 0.50:  # tipped over onto its side
            at = move(0, 0, 0.6) @ at @ turn(random.choice((-1, 1)) * random.uniform(55, 85), "X")
        elif fate < 0.66:  # burnt out
            paint = "slate"
        out.append((name, at, paint))
    return out


def sprawl(placed, random):
    """The works' towns are wider than one street: more rows of sheds, pumps and tanks behind it and across its road, and a
    mast over it all, so a town reads from a lift. They reach no farther out than the street does, or fewer places would have
    room for a town."""
    built = [thing for thing in placed if thing[0] not in ("lane", "street_lamp", "fence")]
    far = max(math.hypot(*at.translation.xy) for _, at, _ in placed) - 5
    deep = max(at.translation.y + extent(name)[3] for name, at, _ in built)
    near = min(at.translation.y + extent(name)[1] for name, at, _ in built)
    small = [thing for thing in built if extent(thing[0])[2] - extent(thing[0])[0] < 11]
    more = []
    for line, facing in ((deep + 1.5, 0), (near - 1.5, 180), (deep + 10, 0), (near - 10, 180)):
        x = -far
        while x < far:
            name, _, paint = random.choice(small)
            left, front, right, back = extent(name)
            y = line - front if facing == 0 else line + front
            middle = x + (right - left) / 2
            if math.hypot(middle, y) <= far:
                more.append((name, move(middle, y) @ turn(facing + random.uniform(-12, 12)), paint))
            x += right - left + 1.8
    more.append(("mast", move(random.uniform(-8, 8), min(deep + 12, far)), "red"))
    return more


def village(placed, random):
    """The village on the chalk hills: more houses and barns behind the first street and across from it, in a ring of dry stone walls. With
    one street of eight houses, critics saw a few loose toy houses."""
    homes = [thing for thing in placed if thing[0].startswith(("house", "cottage", "barn", "bale", "tractor"))]
    more = [thing for thing in sprawl(homes, random) if thing[0] != "mast"]
    placed += more
    stones = walls(placed, random)

    def is_inside(spot):
        for name, at, _ in placed:
            left, front, right, back = extent(name)
            x, y, _ = at.inverted() @ spot
            if left - 3 < x < right + 3 and front - 3 < y < back + 3:
                return True
        return False

    return [stone for stone in stones if not is_inside(stone[1].translation)]


def lane(w):
    """Eight meters of the street through a town: the two ruts that its trucks left, and curbstones on both sides, some gone or
    knocked aside. Most of it lies under the ground, so a gentle slope shows no gap."""
    r = Random(3)
    for y in (-1.5, 1.5):
        for k in range(4):
            at = move(-3 + 2 * k, y + r.uniform(-0.15, 0.15), -0.2) @ turn(r.uniform(-3, 3))
            w.box("dark", "calm", (2.1, r.uniform(0.8, 1.1), 0.5), at, (0.9, 0.7), cut=0.1, bare="b")
    for y in (-3.8, 3.8):
        for k in range(5):
            if r.random() < 0.8:
                at = move(-3.2 + 1.6 * k, y + r.uniform(-0.2, 0.2), 0.1) @ turn(r.uniform(-9, 9))
                w.box("any", "calm", (1.45, 0.6, 0.6), at, (0.82, 0.7), cut=0.14, bare="b")


def breakage(w):
    """What is left beside a house that a mech stepped on: a broken end of its wall, and planks and stones thrown about."""
    r = Random(9)
    for k, high in enumerate((2.6, 2.0, 2.3, 1.1, 0.6)):
        at = (
            move(-3 + 1.25 * k, r.uniform(-0.15, 0.15), high / 2 - 0.15)
            @ turn(r.uniform(-5, 5))
            @ turn(r.uniform(-7, 7), "Y")
        )
        w.box("any", "calm", (1.3, 0.55, high), at, (r.uniform(0.6, 0.9), 0.8), (r.uniform(-0.2, 0.2), 0), cut=0.14)
    for k in range(9):
        at = move(r.uniform(-4, 4), r.uniform(-4, -0.5), 0.2) @ turn(r.uniform(0, 180)) @ turn(r.uniform(-14, 14), "Y")
        if k % 3:
            w.box("rusted", "rust", (r.uniform(2.0, 3.6), 0.35, 0.18), at, (0.9, 0.7), cut=0.05)
        else:
            w.box("any", "calm", (1.1, 0.8, 0.6), at, (0.6, 0.55), cut=0.16)


own(lane, breakage)


def furnished(placed, fenced):
    """The street between the houses and what is parked, with lamps along it, and broken fences behind the town."""
    random = Random(len(placed))
    ends = [at.translation.x for _, at, _ in placed]
    left, right = min(ends) - 2, max(ends) + 2
    count = max(2, round((right - left) / 8))
    more = []
    for i in range(count):
        x = left + (right - left) * (i + 0.5) / count
        more.append(("lane", move(x, -STREET / 2), "faded"))
        if i % 2:
            more.append(("street_lamp", move(x, -STREET / 2 + (4.6 if i % 4 == 1 else -4.6)) @ turn(90), "slate"))
    if fenced:
        back = max(at.translation.y for _, at, _ in placed) + 6
        wide = extent("fence")[2] - extent("fence")[0]
        for i in range(int((right - left) / wide)):
            if random.random() < 0.7:
                at = move(left + wide * (i + 0.5), back + random.uniform(-0.6, 0.6)) @ turn(random.uniform(-8, 8))
                more.append(("fence", at, "rusted"))
    return placed + more


def walk(index):
    """Where a mech walked through a stop, from the road between its houses to its back: a place on its way and the way it went, in
    studs of the map from the middle of the stop."""
    side = 1 if index % 2 else -1
    return side * -4, 10, math.radians(90 - side * 40)


def feet(x, y, way):
    """The two feet of one piece of a trail (prints_of in arena_places.py), as far as a stop needs them."""
    ahead, aside = np.array((math.cos(way), math.sin(way))), np.array((-math.sin(way), math.cos(way)))
    return [np.array((x, y)) + side * (ahead * tracks.STEP / 2 + aside * tracks.BESIDE) for side in (1, -1)]


def trampled(stop, trail):
    """What a mech stepped on lies flat, and what is taller than wide fell over."""
    x, y, way = trail
    steps = [
        foot
        for step in range(-2, 3)
        for foot in feet(x + step * 2 * tracks.STEP * math.cos(way), y + step * 2 * tracks.STEP * math.sin(way), way)
    ]
    for index, (name, frame, paint) in enumerate(stop.props):
        left, front, right, back = extent(name)
        middle = (frame @ move((left + right) / 2, (front + back) / 2)).translation
        if (
            min(math.dist(middle[:2], foot) for foot in steps) > UNDER_FOOT
            or frame.to_scale()[2] < 0.5
            or name == "fair_floor"
        ):
            continue
        tall = (
            max(vertex[2] for vertices, *_ in MADE[name].meshes.values() for vertex in vertices) / MADE[name].base[0][0]
        )
        fallen = move((left + right) / 2, (front + back) / 2) @ turn(84, "X") @ move(-(left + right) / 2, 0)
        stop.props[index] = name, frame @ (fallen if tall > 1.4 * max(right - left, back - front) else FLAT), paint


def stops(name):
    """The stops of a map by their names, as wrecks without meshes or anything solid of their own. Their front looks along -Y."""
    import_module(name)  # it has the small things that no other map has
    stops = {}
    for index in range(1, len(STOPS[name]) * TOWNS + 1):
        town, trade = divmod(index - 1, len(STOPS[name]))
        rows = STOPS[name][trade]
        stop, random = Wreck(f"Stop{index}", index), Random(index)
        rows = another(rows, random, town % 2) if town else rows
        # On the volcano the huts crowd together.
        tight = {"caldera": (0.8, 7), "fairground": (FAIR_GAP, FAIR_WAY)}.get(name, (GAP, STREET))
        placed = street(rows, random, *tight)
        if name == "glacier":
            placed = weathered(placed, Random(index + 500))
        placed = furnished(placed, name != "watch_hill")
        if (
            name == "fairground"
        ):  # its narrow way has a floor of trodden earth and strings of lamps, no ruts or street lamps
            placed = [thing for thing in placed if thing[0] not in ("lane", "street_lamp")]
        if name == "dry_dock":
            placed = harbor(placed, random, index)
        else:  # a harbor breaks instead: the slabs of a quay would run into each other in a bend
            around = {
                "fairground": midway,
                "watch_hill": village,
                "slag_works": sprawl,
                "crevasse": sprawl,
                "caldera": sprawl,
            }.get(name)
            placed += around(placed, random) if around else []
            # A fair is long, and in a tight bend its rows would run into each other.
            least, most = (85, 160) if name == "fairground" else (38, 90)
            placed = bent(placed, random.choice((-1, 1)) * random.uniform(least, most))
        for number, (thing, frame, paint) in enumerate(placed):
            # The shaking ground left some huts and tanks leaning, on the volcano and at the mines.
            if name in ("caldera", "crevasse") and number % 4 == 1 and frame.to_scale()[2] > 0.5:
                frame = frame @ turn(random.choice((-1, 1)) * random.uniform(8, 16), "Y") @ move(0, 0, -0.1)
            stop.props.append((thing, stop.base @ frame, paint))
        reach_ = [stop.base.inverted() @ frame.translation for _, frame, _ in stop.props]
        ends = max(abs(at.x) for at in reach_) + 7
        for x in (-ends, ends):
            stop.props.append(("street_lamp", stop.base @ move(x, -1) @ turn(90), "slate"))
        trampled(stop, walk(index))
        for thing, frame, paint in list(stop.props):
            if (
                thing.startswith(
                    ("house", "cottage", "shop", "cabin", "snow_cabin", "stall", "barn", "pump", "acid_pump")
                )
                and frame.to_scale()[2] < 0.5
            ):
                beside = Matrix.Translation(frame.translation) @ stop.base.to_3x3().to_4x4()
                stop.props.append(("breakage", beside @ turn(random.uniform(-40, 40)) @ move(0, -3), paint))
        stops[stop.name] = stop
    return stops


def yard(stop):
    """The trodden ground of a stop, in studs of the map: from where to where it reaches, left, front, right and back of its middle."""
    ends = []
    for name, frame, _ in stop.props:
        left, front, right, back = extent(name)
        at = frame.translation
        size = max(abs(v) for v in frame.to_scale()[:2])
        half = max(-left, -front, right, back) * size * 0.6
        ends.append((at.x - half, at.y - half, at.x + half, at.y + half))
    ends, more = np.array(ends), YARD * stop.base[0][0]
    return (*(ends[:, :2].min(0) - more), *(ends[:, 2:].max(0) + more))


def reach(stop):
    """How far its things stand from its middle, in studs of the map."""
    return max(math.hypot(*frame.translation.xy) for _, frame, _ in stop.props)
