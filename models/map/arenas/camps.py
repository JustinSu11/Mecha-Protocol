"""The stops of the show beside the lifts: small groups of what people left on each map, so a player sees whose place it is as soon
as the lift is up. All of it are the small things that stand around the landmark, too, and a mech that runs through crushes them.

A fair, a mine or a harbor shows by a few large things with a purpose and what lies around them, as the market in SAND LAND and the
yard of stacked cars in Wreckfest 2 do. Their pictures are linked in docs/maps/arena-critique.md.
"""

import math
from importlib import import_module

import folders  # noqa: F401  so the landmarks are found
from draw import Wreck, move, turn
from props import FLAT

# For each map its stops, and for each stop what stands there: its name, where it is in meters, which way it is turned, its paint, and
# "flat" if a mech stepped on it or how many times as large it is. The first thing stands in the middle, and the others face it.
STOPS = {
    "dry_dock": (
        (
            ("quay_crane", 0, 0, 20, "ochre"), ("tug", -17, -9, 65, "red"), ("boat", -9, -21, 110, "teal"), ("boat", 9, -18, 20, "bone", "flat"),
            ("box", 15, 7, 8, "red"), ("box", 22, 5, 12, "teal"), ("box", 17, 15, 96, "ochre"), ("truck", -4, 17, -70, "red"),
            ("shop", -23, 13, 120, "teal"), ("cottage", -31, 0, 80, "red", "flat"), ("street_lamp", 7, 11, 0, "slate"),
        ),
        (
            ("tug", 0, 0, 24, "teal"), ("tug", 20, 13, -48, "ochre"), ("boat", -17, 9, 74, "red"), ("boat", -21, -7, 95, "teal", "flat"),
            ("pier", 2, -11, 0, "bone"), ("pier", 10, -11, 0, "bone"), ("pier", 18, -12, -8, "bone", "flat"),
            ("box", -8, 21, 4, "ochre"), ("box", -1, 23, 91, "red"), ("van", 11, 25, 30, "bone"), ("mast", -28, 16, 0, "red"),
        ),
    ),
    "glacier": (
        (
            ("snow_dish", 0, 0, 40, "bone"), ("snow_cabin", -15, -7, 80, "red"), ("snow_cabin", -14, 9, 100, "orange"),
            ("snow_cabin", 14, 11, -60, "red", "flat"), ("snow_cat", 11, -11, 140, "orange"), ("snow_cat", 20, -4, 20, "ochre", "flat"),
            ("tall_tank", 3, 19, 0, "bone"), ("tall_tank", 11, 21, 0, "teal"), ("box", -3, -19, 8, "ochre"), ("box", 5, -21, 94, "red"),
        ),
        (
            ("mast", 0, 0, 0, "red"), ("snow_cabin", -11, 5, 90, "teal"), ("snow_cabin", 10, 8, -85, "red"), ("snow_cat", -7, -12, 30, "red"),
            ("snow_cat", 6, -14, 5, "orange"), ("tall_tank", 19, -5, 0, "ochre"), ("tall_tank", 24, 3, 80, "bone", "flat"),
            ("box", -20, -4, 2, "teal"), ("box", -21, 5, 88, "ochre"), ("truck", 0, 19, 76, "red"),
        ),
    ),
    "crevasse": (
        (
            ("head_frame", 0, 0, 0, "ochre"), ("conveyor", 17, -11, 30, "teal"), ("wagon", -13, -11, 14, "orange"), ("wagon", -6, -10, 14, "red"),
            ("wagon", 2, -13, 40, "teal", "flat"), ("dumper", -17, 5, 100, "ochre"), ("cabin", -9, 17, 160, "bone"),
            ("cabin", 5, 19, 190, "orange"), ("cottage", 20, 13, -120, "red", "flat"), ("street_lamp", -21, -3, 0, "slate"),
        ),
        (
            ("bent_head_frame", 0, 0, 30, "red"), ("loco", -12, -13, 20, "ochre"), ("wagon", -5, -10, 20, "teal"), ("wagon", 3, -8, 28, "orange"),
            ("dumper", 17, 1, 200, "ochre"), ("dumper", 21, 11, 170, "red", "flat"), ("tall_tank", -19, 6, 0, "sage"),
            ("cabin", 4, 19, 175, "orange"), ("sedan", -7, 15, 60, "bone"), ("mast", -23, 17, 0, "red"),
        ),
    ),
    "fairground": (
        (
            ("ferris_wheel", 0, 0, 12, "teal"), ("stall", -15, -11, 180, "red"), ("stall", -9, -12, 180, "ochre"), ("stall", -3, -12, 184, "teal"),
            ("stall", 4, -12, 178, "red", "flat"), ("tent", 17, 3, 0, "red", 1.5), ("tent", -19, 5, 0, "teal"), ("carousel", 15, -13, 0, "red"),
            ("caravan", -9, 15, 70, "ochre"), ("truck", 6, 17, 100, "teal"),
        ),
        (
            ("tent", 0, 0, 0, "red", 2.1), ("carousel", -17, -9, 0, "teal"), ("helter_skelter", 15, -11, 200, "ochre"),
            ("trodden_tent", 18, 7, 0, "ochre"), ("stall", -8, -16, 180, "teal"), ("stall", -2, -17, 176, "red"), ("stall", 5, -16, 182, "ochre"),
            ("caravan", -16, 11, 30, "red"), ("caravan", -7, 18, 100, "teal", "flat"), ("truck", 9, 19, 80, "red"),
        ),
        (
            ("coaster_ride", 0, 0, 8, "red"), ("stall", -22, -17, 170, "ochre"), ("stall", -16, -19, 176, "teal"), ("tent", 23, -16, 0, "teal", 1.3),
            ("caravan", 27, 5, 110, "ochre"), ("trodden_tent", -28, 3, 0, "red"),
        ),
    ),
    "watch_hill": (
        (
            ("windmill", 0, 0, 200, "red"), ("cottage", -17, -7, 70, "red"), ("cottage", 16, -9, -60, "slate"), ("house", -15, 12, 120, "ochre"),
            ("tractor", 7, -13, 160, "red"), ("bale", 1, -17, 20, "ochre"), ("bale", 5, -19, 70, "ochre"), ("bale", -4, -19, 120, "ochre"),
            ("bale", 13, 5, 40, "ochre"), ("cottage", 13, 16, 200, "teal", "flat"),
        ),
        (
            ("observatory", 0, 0, 180, "sage"), ("mast", 13, 7, 0, "red"), ("cottage", -18, 5, 100, "slate"), ("house", 17, -10, -40, "red"),
            ("tractor", -11, -13, 30, "ochre"), ("tractor", 8, 17, 100, "red", "flat"), ("bale", -17, -13, 10, "ochre"), ("bale", -20, -9, 60, "ochre"),
            ("bale", -16, -18, 100, "ochre"), ("dumper", 2, -17, 80, "ochre"),
        ),
    ),
    "caldera": (
        (
            ("derrick", 0, 0, 180, "red"), ("tall_tank", -15, 5, 0, "bone"), ("tall_tank", -15, -5, 0, "sage"), ("tall_tank", -25, 1, 70, "teal", "flat"),
            ("cabin", 13, 11, 215, "bone"), ("dumper", 10, -15, 100, "ochre"), ("truck", -5, -17, 85, "red"), ("cabin", 20, -3, 270, "sage", "flat"),
            ("street_lamp", 5, 14, 0, "slate"),
        ),
        (
            ("bent_derrick", 0, 0, 150, "ochre"), ("derrick", 22, 9, 200, "orange"), ("tall_tank", -13, 11, 0, "bone"), ("tall_tank", -5, 17, 0, "teal"),
            ("truck", 13, -13, 40, "ochre"), ("dumper", -14, -11, 160, "teal", "flat"), ("cabin", 5, 21, 180, "bone"), ("mast", -22, 0, 0, "red"),
        ),
    ),
    "slag_works": (
        (
            ("pump_house", 0, 0, 0, "teal"), ("acid_pump", 0, -9, 0, "ochre"), ("acid_pump", -12, -3, 90, "red"), ("pipe_rack", 14, 3, 80, "teal"),
            ("pipe_rack", 14, 11, 80, "teal"), ("pipe_stack", 7, -15, 30, "red"), ("tall_tank", -13, 11, 0, "bone"), ("tall_tank", -4, 14, 0, "sage"),
            ("truck", -10, -17, 60, "red"), ("cabin", 22, -7, 280, "ochre", "flat"),
        ),
        (
            ("derrick", 0, 0, 200, "ochre"), ("acid_pump", -14, -7, 40, "red"), ("acid_pump", -20, 3, 80, "ochre", "flat"), ("pipe_stack", 9, -13, 100, "red"),
            ("pipe_stack", 15, -9, 70, "red"), ("tall_tank", 16, 7, 0, "teal"), ("tall_tank", 24, 1, 0, "bone"), ("house", -9, 17, 170, "slate"),
            ("truck", 6, 18, 100, "teal", "flat"), ("box", -21, -14, 20, "red"),
        ),
    ),
}  # fmt: skip


def stops(name):
    """The stops of a map by their names, as wrecks without meshes or anything solid of their own."""
    import_module(name)  # it has the small things that no other map has
    made = {}
    for index, things in enumerate(STOPS[name], 1):
        stop = Wreck(f"Stop{index}", index)
        for thing, x, y, turned, paint, *more in things:
            how = more[0] if more else 1
            frame = move(x, y) @ turn(turned)
            stop.put(thing, frame @ FLAT if how == "flat" else frame @ turn(0).Scale(how, 4), paint)
        made[stop.name] = stop
    return made


def reach(stop):
    """How far its things stand from its middle, in studs of the map."""
    return max(math.hypot(*frame.translation.xy) for _, frame, _ in stop.props)
