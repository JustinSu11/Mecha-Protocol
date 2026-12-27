"""Dry Dock's far view with its new ground, painted mechs and rocks: python3 -W ignore dry_far.py <look.json> <packed map> <ground tiles>
As models/map/arenas/far.py, which runs here with the new kinds and colors of the ground."""

import json
import pathlib
import sys
import tempfile

GIVEN = sys.argv[1:]
sys.argv[1:] = ["dry_dock"]  # standing.py takes the name of the map from here

import make
import numpy as np

import arena_far
import far
import folders
import giants
import dry_wrecks


def main(look, plugin, tiles):
    run = pathlib.Path(folders.run(make.MAP))
    look = {**make.BASE, **make.look2(json.loads(pathlib.Path(look).read_text()))}
    _, _, seen, *_ = make.ground(tiles, pathlib.Path(tempfile.mkdtemp()), look)
    colors = [np.round(make.enc(np.clip(seen[material], 0, 1)) * 255).tolist() for material in make.materials(run)]
    _, kinds = make.kinds_of(plugin)

    def paint(middles, *_, **__):
        side = len(middles)
        at = ((np.arange(side) + 0.5) * len(kinds) / side).astype(int)
        return kinds[np.ix_(at, at)].copy()

    arena_far.land.paint = paint
    giants.WORN.update(dry_wrecks.WORN)
    built = arena_far.build
    # The wrecks under the names that arena_far.py knows.
    with open(run / "before-dry.json") as file:
        fixed = json.load(file)["fixed"]
    arena_far.build = lambda source, _, sheets, out, __, *more: built(source, fixed, sheets, out, colors, *more)
    far.main(make.MAP)


if __name__ == "__main__":
    main(*GIVEN)
