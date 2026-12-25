"""Where the arena scripts find each other, and where their results go: $ARENAS_OUT, or build/arenas in the repo."""

import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = pathlib.Path(os.environ.get("ARENAS_OUT", HERE.parents[2] / "build" / "arenas"))
# wrecks.py, stadium.py and crowd.py are the first arena's and lie one folder up.
sys.path[:0] = [str(HERE), str(HERE / "landmarks"), str(HERE.parent)]


def run(name):
    """The folder with everything that was made for one map, with a slash at the end."""
    folder = OUT / name
    folder.mkdir(parents=True, exist_ok=True)
    return f"{folder}/"
