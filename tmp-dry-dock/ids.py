"""Puts the IDs of an upload into models/assets.json: python3 ids.py <ids.txt> <names file> <folder of pictures>, and stops if one is missing or there twice."""

import json
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parents[1] / "models/assets.json"


def main(ids, names, pictures):
    lines = [line.split() for line in pathlib.Path(ids).read_text().splitlines() if line.strip()]
    want = {("MESH", name) for name in pathlib.Path(names).read_text().split()}
    want |= {("PICTURE", file.name.removesuffix(".png")) for file in pathlib.Path(pictures).glob("*.png")}
    found = {(kind, name): int(id_) for kind, name, id_ in lines}
    assert len(found) == len(lines), "a name is there twice"
    assert not want - set(found), f"no ID for {sorted(want - set(found))}"
    text = ASSETS.read_text()
    known = json.loads(text)
    new = {name: found[kind, name] for kind, name in want}
    assert not set(new) & set(known), f"known already: {sorted(set(new) & set(known))}"
    taken = list(known.values()) + list(new.values())
    assert len(set(new.values())) == len(new) and not set(new.values()) & set(known.values()), f"an ID is there twice, of {len(taken)}"
    known |= new
    indent = len(text.split("\n")[1]) - len(text.split("\n")[1].lstrip()) if "\n" in text.strip() else None
    ASSETS.write_text(json.dumps(dict(sorted(known.items())), indent="\t" if "\n\t" in text else indent) + "\n")
    print(len(new), "new IDs")


if __name__ == "__main__":
    main(*sys.argv[1:])
