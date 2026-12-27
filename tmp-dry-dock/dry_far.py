"""Dry Dock's far view with its new ground, painted mechs and rocks: python3 -W ignore dry_far.py <look.json> <packed map> <ground tiles>
With one more word at the end it only measures the ground, which takes as long as the rest and can run at the same time.
Run pillar.py after it, which closes a gap in the pillar beside the arch.
As models/map/arenas/far.py, which runs here with the new kinds and colors of the ground."""

import json
import pathlib
import shutil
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


def main(look, plugin, tiles, ground_only=False):
    assert shutil.which("lune"), "lune isn't on the path"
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
    if ground_only:
        source = np.load(run / "land.npz")
        arena_far.real(source, arena_far.heights(source))
        return
    giants.WORN.update(dry_wrecks.WORN)
    # The landmark's own stone looks like the other rocks now, with the same difference between its layers as before.
    old = {kind: make.lin(np.array(far.seen(material, [int(code[i : i + 2], 16) for i in (1, 3, 5)])) / 255) for kind, (material, code) in far.stones(make.MAP).items()}
    stone = {kind: make.enc(np.clip(seen["Rock"] * color / old["rock"], 0, 1)) * 255 for kind, color in old.items()}
    far.stones = lambda _: {kind: ("Plastic", "#" + "".join(f"{round(v):02x}" for v in color)) for kind, color in stone.items()}
    built = arena_far.build
    # The wrecks under the names that arena_far.py knows.
    with open(run / "before-dry.json") as file:
        fixed = json.load(file)["fixed"]
    arena_far.build = lambda source, _, sheets, out, __, *more: built(source, fixed, sheets, out, colors, *more)
    far.main(make.MAP)


if __name__ == "__main__":
    main(*GIVEN)
