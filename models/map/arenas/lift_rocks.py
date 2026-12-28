"""Keeps rocks off the lifts: python3 lift_rocks.py <map>. pieces.py does it at its end, and doing it twice changes nothing.

A cliff's rocks are larger than the block that the plan has for them, so a foot of stone could reach up to 50 studs over a lift's deck
(critics saw it on two maps on 2026-12-27, and measured it was on six). Rocks slide away from the lift, loose rubble goes.

shared/rock_corners.json has the corners of the first arena's rocks, in studs, y up, on a grid of 6 studs (4 for rubble).
"""

import json
import sys

import folders
import numpy as np

# Half of a lift's deck with its frame, and the gap that stays open beside it.
DECK, GAP = 197, 4
# What stands less than this above the deck is no fault: the frame is as high.
LOW = 1.5


def over(corners, place, lift):
    """How far a rock has to go to the side to leave the lift's deck, or None if it isn't on it."""
    at, turn = np.array(place["at"][:3]), np.array(place["at"][3:]).reshape(3, 3)
    points = (corners * np.array(place.get("scale") or [1, 1, 1])) @ turn.T + at
    home, face = np.array(lift["at"][:3]), np.array(lift["at"][3:]).reshape(3, 3)
    beside = (points - home) @ face
    on = beside[(np.abs(beside[:, [0, 2]]) < DECK).all(1) & (points[:, 1] > home[1] + LOW)]
    if not len(on):
        return None
    ways = []
    for axis in (0, 2):
        for sign in (1, -1):
            ways.append((DECK + GAP - (on[:, axis] * sign).min(), axis, sign))
    far, axis, sign = min(ways)
    return face[:, axis] * sign * far


def clear(pieces):
    """The places of all things without rocks on the lifts, and how many moved and went."""
    with open(folders.HERE / "shared" / "rock_corners.json") as file:
        shapes = {name: np.array(corners, float).T for name, corners in json.load(file).items()}
    lifts = [place for place in pieces["fixed"] if place["piece"].startswith("LiftFrame")]
    homes = np.array([lift["at"][:3] for lift in lifts])
    kept, moved, gone = [], 0, 0
    for place in pieces["fixed"]:
        corners = shapes.get(place["piece"])
        if corners is None:
            kept.append(place)
            continue
        place, stays, was = {**place, "at": [*place["at"]]}, True, moved
        for _ in range(4):
            near = np.nonzero(np.hypot(*(homes - place["at"][:3])[:, [0, 2]].T) < 1200)[0]
            step = next((s for s in (over(corners, place, lifts[i]) for i in near) if s is not None), None)
            if step is None:
                break
            if place["piece"].startswith(("Rubble", "Spill")):
                stays = False
                break
            place["at"][0], place["at"][2] = round(place["at"][0] + step[0], 3), round(place["at"][2] + step[2], 3)
            moved = was + 1
        if stays:
            kept.append(place)
        gone += not stays
    return kept, moved, gone


def add(name):
    run = folders.run(name)
    with open(run + "pieces.json") as file:
        pieces = json.load(file)
    pieces["fixed"], moved, gone = clear(pieces)
    with open(run + "pieces.json", "w") as file:
        json.dump(pieces, file, separators=(",", ":"))
    print(name, moved, "rocks slid off the lifts,", gone, "strips of rubble went")


if __name__ == "__main__":
    add(sys.argv[1])
