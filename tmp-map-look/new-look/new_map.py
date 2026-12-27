"""Gives a packed map the new ground: python3 new_map.py <look.json> <MapLook_dry_dock.rbxmx> <out.rbxmx>

Only what the ground is made of changes, in the modules Data1, Data2 ... of the plugin. Heights, rocks and everything that stands there stay
as they are, so pictures of both can be compared. The borders between two kinds of ground get narrower, because critics liked a clear
edge of the salt better than a wide mix of both (round 3)."""

import base64
import json
import pathlib
import re
import sys

import numpy as np
import zstandard

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "look"))
import new_ground  # noqa: E402
from round2 import look2  # noqa: E402

# The number of each picture's kind in arena_ground.luau: Sand, Ground, Snow, Sandstone, Cobblestone.
KIND = {new_ground.SAND: 0, new_ground.DRY: 1, new_ground.SALT: 7, new_ground.RIM: 8, new_ground.GRAVEL: 9}
LETTERS = 190_000
MIX = ("local MIX, WIND = 84, 56", "local MIX, WIND = 24, 56")


def main(look, plugin, out):
    text = pathlib.Path(plugin).read_text()
    parts = {int(n): part for n, part in re.findall(r'<string name="Name">Data(\d+)</string>.*?return "([^"]*)"', text, re.S)}
    raw = zstandard.ZstdDecompressor().decompress(base64.b64decode("".join(parts[i + 1] for i in range(len(parts)))))
    side = round((len(raw) / 3) ** 0.5)
    old = np.frombuffer(raw, "u1")[2 * side * side :].reshape(side, side)
    z = np.load(f"{new_ground.GG}/dry_dock-kinds.npz")
    same = ((old == 4) == (z["paint"] == 4)).mean()
    assert same > 0.99, f"the rock lies elsewhere: {same}"
    look = {**new_ground.BASE, **look2(json.loads(pathlib.Path(look).read_text())), "reach": 1.0}
    ground = new_ground.lay_out(old, z["high"], np.load(f"{new_ground.GG}/dry_dock-foot.npz")["far"], look)
    new = old.copy()
    keep = np.isin(old, new_ground.OLD["road"] + new_ground.OLD["shade"] + new_ground.OLD["rock"])
    for picture, kind in KIND.items():
        new[(ground == picture) & ~keep] = kind
    packed = base64.b64encode(zstandard.ZstdCompressor(level=19).compress(raw[: 2 * side * side] + new.tobytes())).decode()
    cut = [packed[i : i + LETTERS] for i in range(0, len(packed), LETTERS)]
    assert len(cut) <= len(parts), "it takes more modules than before"
    cut += [""] * (len(parts) - len(cut))
    for i, part in enumerate(cut):
        text = text.replace(f'return "{parts[i + 1]}"', f'return "{part}"')
    assert text.count(MIX[0]) == 1
    pathlib.Path(out).write_text(text.replace(*MIX))
    count = lambda a: {int(k): round(float((a == k).mean()) * 100, 1) for k in np.unique(a)}
    print("kinds in % before", count(old), "and now", count(new), "rock in the same place", round(float(same), 4))


if __name__ == "__main__":
    main(*sys.argv[1:])
