"""Puts the newest colors and materials of the ground into a map that is packed already: python3 kinds.py <map>, with ARENAS_OUT as for pack.py."""

import json
import pathlib
import re
import sys

MAPS = pathlib.Path(__file__).resolve().parents[1] / "models/map"
sys.path[:0] = [str(MAPS / "arenas"), str(MAPS), str(MAPS.parent / "kit")]
import folders
import pack

name = sys.argv[1]
looks = pathlib.Path(folders.run(name)) / "looks.json"
packed = json.loads(looks.read_text())
fresh = pack.looks(name)
# Where the pools lie comes from pack.py's own run and stays.
pool, new_pool = packed.get("pool"), fresh.get("pool")
LOOK = ("material", "color", "hot", "crust")
fresh["pool"] = pool | {key: new_pool[key] for key in LOOK if key in new_pool} if pool and new_pool else pool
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
    text, count = re.subn(
        r"color = Color3\.fromRGB\([^)]*\), material = Enum\.Material\.\w+ \},\n\}", lambda _: look, text
    )
    assert count == 1, f"no pool in {script}"
elif pool:
    # Acid and lava lie as tiles, with a crust on them and a bright line along the shore.
    def painted(key, color):
        global text
        text, count = re.subn(
            r"(\bpool = \{[^\n]*\n?[^\n]*?\b%s = (?:\{ color = )?)Color3\.fromRGB\([^)]*\)" % key,
            lambda found: found[1] + "Color3.fromRGB(%d, %d, %d)" % tuple(color),
            text,
        )
        assert count == 1, f"no {key} of the pool in {script}"

    painted("color", pool["color"])
    if "hot" in pool:
        painted("hot", pool["hot"])
    if "crust" in pool:
        painted("crust", pool["crust"]["color"])
        text = re.sub(
            r"(crust = \{ color = [^)]*\), clear = )[\d.]+", lambda found: f"{found[1]}{pool['crust']['clear']:g}", text
        )
script.write_text(text)
