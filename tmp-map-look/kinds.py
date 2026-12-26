"""Puts the newest colors and materials of the ground into a map that is packed already: python3 kinds.py <map>, with ARENAS_OUT as for pack.py."""

import json
import pathlib
import re
import sys

MAPS = pathlib.Path(__file__).resolve().parents[1] / "models/map"
sys.path[:0] = [str(MAPS / "arenas"), str(MAPS), str(MAPS.parent / "kit")]
import folders  # noqa: E402
import pack  # noqa: E402

name = sys.argv[1]
looks = pathlib.Path(folders.run(name)) / "looks.json"
packed = json.loads(looks.read_text())
fresh = pack.looks(name)
# Where the pools lie comes from pack.py's own run and stays.
pool, new_pool = packed.get("pool"), fresh.get("pool")
fresh["pool"] = pool | {key: new_pool[key] for key in ("material", "color")} if pool and new_pool else pool
fresh = {key: value for key, value in fresh.items() if value is not None}
looks.write_text(json.dumps(fresh, indent=1))

script = pathlib.Path(folders.run(name)) / "studio/Map.luau"
rows = "".join(
    f"\t\t{{ material = Enum.Material.{material}, color = Color3.fromRGB({', '.join(str(round(v)) for v in color)}) }},\n"
    for material, color in fresh["kinds"]
)
text, count = re.subn(
    r"\tkinds = \{\n(?:\t\t\{ material[^\n]*\n)+\t\},\n",
    lambda _: "\tkinds = {\n" + rows + "\t},\n",
    script.read_text(),
)
assert count == 1, f"no list of kinds in {script}"
pool = fresh.get("pool")
if pool and "tiles" not in pool:
    look = "color = Color3.fromRGB(%d, %d, %d), material = Enum.Material.%s },\n}" % (*pool["color"], pool["material"])
    text, count = re.subn(r"color = Color3\.fromRGB\([^)]*\), material = Enum\.Material\.\w+ \},\n\}", lambda _: look, text)
    assert count == 1, f"no pool in {script}"
script.write_text(text)
