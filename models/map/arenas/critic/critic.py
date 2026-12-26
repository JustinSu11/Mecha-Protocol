"""Sets up the folder that a fresh critic judges a map from: python3 critic.py <map> <folder with its Roblox pictures> <new folder>

The pictures are called <map>-<view>.jpg, as the job in ../../../../tmp-map-look/PICTURES.md takes them. The references are other games'
pictures, so they are not in the repo: they get loaded once from the addresses in SOURCES.txt into build/critic. How the critic works, and
what it must never hear, is in docs/maps/arena-workflow.md.
"""

import pathlib
import shutil
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ABOUT = {
    "slag_works": "Slag Works: grey ground, canals of green acid, a geyser of acid in the middle, burnt trees",
    "dry_dock": "Dry Dock: a dried-out sea of pink sand with white salt, coral, a giant rock arch in the middle",
    "fairground": "Old Fairground: lavender meadows, tents of an old fair, a giant autumn tree in the middle",
    "glacier": "Glacier Steps: snow and blue ice, a giant frozen wave in the middle",
    "watch_hill": "Watch Hill: green hills with pale chalk rock, a sitting one-eyed stone giant in the middle",
    "crevasse": "The Crevasse: teal ground between violet cliffs, giant crystals in the middle",
    "caldera": "The Caldera: dark lava rock and gray ash, a needle of rock with glowing lava in the middle",
}
VIEWS = {**{f"lift{n}": f"lift{n}" for n in range(0, 32, 4)}, "hero": "landmark", "place": "place", "air": "air"}


def references():
    kept = ROOT / "build/critic"
    for line in (HERE / "SOURCES.txt").read_text().splitlines():
        name, _, address = line.split("\t")
        picture = kept / (name if "/" in name else f"refs/{name}")
        if not picture.exists():
            picture.parent.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(address, timeout=60) as found:
                picture.write_bytes(found.read())
    return kept


def main(map_, pictures, out):
    out = pathlib.Path(out).resolve()
    out.mkdir(parents=True)
    kept = references()
    for part in ("refs", "robocraft"):
        shutil.copytree(kept / part, out / part)
    shutil.copy(HERE / "SOURCES.txt", out / "refs")
    shutil.copy(ROOT / "docs/maps/arena-scale.md", out)
    (out / "pictures").mkdir()
    for view, name in VIEWS.items():
        shutil.copy(pathlib.Path(pictures) / f"{map_}-{view}.jpg", out / f"pictures/{name}.jpg")
    for page in ("BRIEF.md", "TASK.md"):
        text = (HERE / page).read_text().replace("{about}", ABOUT[map_]).replace("{folder}", out.as_posix())
        (out / page).write_text(text)


if __name__ == "__main__":
    main(*sys.argv[1:])
