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
KIND = {new_ground.SAND: 0, new_ground.DRY: 1, new_ground.SALT: 7, new_ground.RIM: 8, new_ground.GRAVEL: 9, new_ground.ROAD: 2, new_ground.YARD: 13}
LETTERS = 190_000
# The border of loose ground as smooth as that of a road: a place takes the kind that counts most among the four cells around it, not the nearest
# cell, which made steps of 10 studs.
SMOOTH = [
    ("local MIX, WIND = 84, 56", "local MIX, WIND = 0, 36"),
    (
        """	local column = math.clamp((across + east) // Map.step, 0, last)
	local row = math.clamp((along + south) // Map.step, 0, last)
	local near = buffer.readu8(kinds, (last - row) * Map.side + column) + 1
""",
        """	local a, b = (across + east) / Map.step - 0.5, (along + south) / Map.step - 0.5
	local shares, near, most = {}, kind, 0
	for i = 0, 3 do
		for j = 0, 3 do
			local column, row = math.floor(a) - 1 + i, math.floor(b) - 1 + j
			local at = (last - math.clamp(row, 0, last)) * Map.side + math.clamp(column, 0, last)
			local name = buffer.readu8(kinds, at) + 1
			local share = math.max(2 - math.abs(column - a), 0) * math.max(2 - math.abs(row - b), 0)
			shares[name] = (shares[name] or 0) + share
			if shares[name] > most then
				near, most = name, shares[name]
			end
		end
	end
""",
    ),
]


def main(look, plugin, out):
    text = pathlib.Path(plugin).read_text()
    parts = {int(n): part for n, part in re.findall(r'<string name="Name">Data(\d+)</string>.*?return "([^"]*)"', text, re.S)}
    raw = zstandard.ZstdDecompressor().decompress(base64.b64decode("".join(parts[i + 1] for i in range(len(parts)))))
    side = round((len(raw) / 3) ** 0.5)
    old = np.frombuffer(raw, "u1")[2 * side * side :].reshape(side, side)
    z = np.load(f"{new_ground.GG}/dry_dock-kinds.npz")
    same = ((old == 4) == (z["paint"] == 4)).mean()
    assert same > 0.99, f"the rock lies elsewhere: {same}"
    look = {**new_ground.BASE, **look2(json.loads(pathlib.Path(look).read_text())), "reach": 0.75, "yards": True}
    ground = new_ground.lay_out(old, z["high"], np.load(f"{new_ground.GG}/dry_dock-foot.npz")["far"], look)
    new = old.copy()
    # The painted shade stays on open ground. On a road it was a round pink spot.
    keep = np.isin(old, new_ground.OLD["rock"]) | (np.isin(old, new_ground.OLD["shade"]) & ~np.isin(ground, (new_ground.ROAD, new_ground.YARD)))
    for picture, kind in KIND.items():
        new[(ground == picture) & ~keep] = kind
    packed = base64.b64encode(zstandard.ZstdCompressor(level=19).compress(raw[: 2 * side * side] + new.tobytes())).decode()
    cut = [packed[i : i + LETTERS] for i in range(0, len(packed), LETTERS)]
    assert len(cut) <= len(parts), "it takes more modules than before"
    cut += [""] * (len(parts) - len(cut))
    for i, part in enumerate(cut):
        text = text.replace(f'return "{parts[i + 1]}"', f'return "{part}"')
    for was, now in SMOOTH:
        assert text.count(was) == 1, was
        text = text.replace(was, now)
    pathlib.Path(out).write_text(text)
    count = lambda a: {int(k): round(float((a == k).mean()) * 100, 1) for k in np.unique(a)}
    print("kinds in % before", count(old), "and now", count(new), "rock in the same place", round(float(same), 4))


if __name__ == "__main__":
    main(*sys.argv[1:])
