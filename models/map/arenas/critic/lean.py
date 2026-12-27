"""The sheets for the lean critic, which steers the rounds: python3 lean.py <new folder> <pictures> [<other pictures>]

With one folder of pictures (named <map>-<view>.jpg) it makes the sheets for grades. With two it puts both states of the same views side by
side as A and B, by chance on either side, and writes which is which into which.txt, next to the folder, where the critic doesn't look. The
brief is LEAN.md. What it can and can't show is in docs/maps/arena-workflow.md."""

import pathlib
import random
import re
import shutil
import sys

import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
REFERENCES = ("wot-07", "wot-10", "wf-04", "wot-02", "mm-02", "sl-05")
VIEWS = (
    "lift0",
    "lift8",
    "lift16",
    "lift24",
    "hero",
    "place",
    "lift20",
    "air",
    "lift12",
    "landmark",
    "lift4",
    "lift28",
)


def sheet(files, across, wide, out):
    tall = wide * 9 // 16
    page = Image.new("RGB", (across * wide, -(-len(files) // across) * tall))
    for index, file in enumerate(files):
        with Image.open(file) as picture:
            page.paste(picture.convert("RGB").resize((wide, tall)), (index % across * wide, index // across * tall))
    page.save(out, quality=88)


def views(folder):
    found = {re.split(r"[-/]", str(path))[-1][:-4]: path for path in pathlib.Path(folder).glob("*.jpg")}
    return {view: found[view] for view in VIEWS if view in found}


def glare(files):
    """How much of the lower part of the pictures burns out to white, in percent, and how bright it is from 0 to 255. Sunlit ground that
    burnt out was the first thing critics saw on the painted Dry Dock: 0.08 and 156 before, 0.57 and 186
    painted."""
    burnt, bright = [], []
    for file in files:
        with Image.open(file) as picture:
            low = np.asarray(picture.convert("RGB"))[picture.height * 2 // 5 : picture.height * 3 // 4]
        burnt.append(((low >= 243).sum(-1) >= 2).mean() * 100)
        bright.append(np.median(low.mean(-1)))
    return f"{np.mean(burnt):.2f} % burnt out, brightness {np.mean(bright):.0f}"


def main(out, now, other=None):
    out = pathlib.Path(out)
    out.mkdir(parents=True)
    references = HERE.parents[3] / "build/critic/refs"
    sheet([references / f"{name}.jpg" for name in REFERENCES], 3, 640, out / "refs.jpg")
    shutil.copy(HERE / "LEAN.md", out / "TASK.md")
    sets = [views(now)] + ([views(other)] if other else [])
    if other:
        random.shuffle(sets)
        first = "A = the first folder" if sets[0] == views(now) else "A = the second folder"
        out.with_name(out.name + "-which.txt").write_text(first + "\n")
    shown = [view for view in sets[0] if all(view in each for each in sets)][:8]
    pictures = [each[view] for view in shown for each in sets]
    step, wide = (8, 800) if other else (4, 960)
    for start in range(0, len(pictures), step):
        sheet(pictures[start : start + step], 2, wide, out / f"map-{start // step + 1}.jpg")
    print(out, len(shown), "views:", *shown)
    for folder in filter(None, (now, other)):
        print(folder, glare([path for view, path in views(folder).items() if view != "air"]))


if __name__ == "__main__":
    main(*sys.argv[1:])
