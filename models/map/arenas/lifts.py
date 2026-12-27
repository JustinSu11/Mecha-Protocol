"""Moves the lifts that see mostly rock and stadium wall: python3 -W ignore lifts.py <map>, after dress.py.

The first thing a player sees is what their lift looks at. Where no direction is open, the lift goes to a level place nearby that has
an open one. Changes pads.npy and the ground under the lift in ground.npz, so a second run finds nothing to move.
"""

import json
import sys

import folders
import numpy as np
from scipy import ndimage

import arena_places
import footing
import open_ground
import standing as S
from land import PAD, SITE, smooth
from looks import DRY

# A direction is open if the land goes on for this many studs of the drawing, and closed where it ends at the stands. On average the
# best view of a lift is at least so open.
DEEP, OPEN = 900, 0.5
# Two lifts stay this far apart, from middle to middle. land.py leaves 720 to 760.
APART = 600
# From the middle of a lift to the end of the slope around its level ground, on a diagonal.
SLOPE = 170
# Half of what a player sees, in steps of View.
HALF = 11


def main(name):
    run = folders.run(name)
    solids = np.load(run + "solids.npy")
    with open(run + "fixed.json") as file:
        things = open_ground.around(json.load(file), solids)
    hides = footing.raised(S.H.astype(float), solids)
    land = type("Land", (), dict(road=S.road, inward=0.0, aside=70, at=staticmethod(S.ground)))()

    def openness(x, y):
        """How much of the best view from a place is open."""
        view = arena_places.View(land, hides, x, y)
        free = ndimage.uniform_filter1d(np.clip(view.seen / DEEP, 0, 1) * ~view.wall, 2 * HALF + 1, mode="wrap")
        return float(np.where(view.wall, 0, free).max())

    pads = np.load(run + "pads.npy")
    # Wrecks on every site could also shut in a lift, and then it goes in any case.
    now = np.array([openness(*pad) for pad in pads]) * S.Now.open_[: len(pads)]
    # Level places on the way of the biggest mech, also with a wreck on every site, where nothing stands yet.
    size = 2 * (PAD + 5) // 4
    relief = ndimage.maximum_filter(S.H, size) - ndimage.minimum_filter(S.H, size)
    ways, _ = ndimage.label(
        ndimage.distance_transform_edt(~S.fine_raster(solids, S.worst)) * S.FINE > 70, np.ones((3, 3))
    )
    ways = ways == np.bincount(ways[ways > 0]).argmax()
    empty = ndimage.distance_transform_edt(~open_ground.disks(things)) * 4
    axis = np.arange(-2760, 2761, 40.0)
    places = [
        (x, y)
        for x in axis
        for y in axis
        if np.hypot(abs(x) + PAD, abs(y) + PAD) <= 2900
        and S.at(relief, x, y) < 46
        and S.at(empty, x, y) > SLOPE
        and S.site_far(x, y) > SITE + PAD * 1.42 + 8
        and ways[int(round((y + S.R) / S.FINE)), int(round((x + S.R) / S.FINE))]
    ]
    worth = np.array([openness(*place) for place in places])
    places = np.array(places)
    height = S.H.astype(float)
    for lift in np.argsort(now):
        if now[lift] >= OPEN:
            break
        others = np.delete(pads, lift, 0)
        apart = np.abs(places[:, None] - others[None]).max(2).min(1) >= APART
        gone = np.hypot(*(places - pads[lift]).T)
        to = int((np.minimum(worth, 0.9) - gone / 4000 - 9 * ~apart).argmax())
        if not apart[to] or worth[to] < now[lift] + 0.2:
            print(f"  lift {lift} sees {now[lift]:.2f} and stays")
            continue
        print(f"  lift {lift} sees {now[lift]:.2f}, {gone[to]:.0f} studs away it sees {worth[to]:.2f}")
        x, y = pads[lift] = places[to]
        away = np.maximum(np.maximum(np.abs(S.X - x), np.abs(S.Y - y)), np.hypot(S.X - x, S.Y - y) * 0.78)
        level = 1 - smooth((away - PAD - 6) / 60)
        middle = float(np.median(height[away < 60]))
        height = height * (1 - level) + max(middle, DRY.get(name, middle)) * level
    slope = np.degrees(np.arctan(np.hypot(*np.gradient(height, 4))))
    ground = dict(S.F, h=height.astype(np.float32), slope=np.where(height != S.H, slope, S.slope).astype(np.float32))
    np.savez(run + "ground.npz", **ground)
    np.save(run + "pads.npy", pads)


if __name__ == "__main__":
    main(sys.argv[1])
